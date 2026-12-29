# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "geopandas>=1.0",
#   "pandas>=2.2",
#   "pyarrow>=17",
#   "pyogrio>=0.10",
#   "pyproj>=3.6",
#   "shapely>=2.0",
#   "requests>=2.32",
#   "python-calamine>=0.3",
# ]
# ///
"""Constroi as tabelas canonicas de territorio de Fortaleza (Sprint 2, PROVISORIO).

Uso:
    uv run scripts/sprint2/build_territorio.py             # usa brutos ja coletados; baixa o que faltar
    uv run scripts/sprint2/build_territorio.py --refresh   # recoleta tudo nas fontes oficiais

Brutos de ate 5 MB ficam em data/sprint2/raw. Os maiores ficam em cache fora do
repositorio (variavel S2_CACHE_DIR ou pasta temporaria) e entram apenas no manifesto.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import time
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

import geopandas as gpd
import pandas as pd
import requests
from pyproj import Geod
from shapely import make_valid
from shapely.geometry import MultiPolygon, Polygon

RAIZ = Path(__file__).resolve().parents[2]
DADOS = RAIZ / "data" / "sprint2"
RAW, CANON, VALID = DADOS / "raw", DADOS / "canonico", DADOS / "validacao"
CACHE = Path(os.environ.get("S2_CACHE_DIR", Path(tempfile.gettempdir()) / "s2_territorio_cache"))
MANIFESTO = DADOS / "manifesto_fontes.json"

EPSG_GEO, EPSG_AREA = 4674, 31984
LIMITE_REPO = 5 * 1024 * 1024
UA = {"User-Agent": "Mozilla/5.0 (compatible; data-client/1.0)"}

FM = "https://mapas.fortaleza.ce.gov.br/api/v1/geojson?id="
CKAN = "https://dados.fortaleza.ce.gov.br/dataset/"
IBGE = "https://geoftp.ibge.gov.br/organizacao_do_territorio/"
FONTES = {
    "fm_bairros.geojson": (FM + "21", "Fortaleza em Mapas, mapa 21 (Iplanfor)"),
    "fm_territorios.geojson": (FM + "110", "Fortaleza em Mapas, mapa 110 (Iplanfor)"),
    "fm_ser_atuais.geojson": (FM + "17", "Fortaleza em Mapas, mapa 17 (Iplanfor)"),
    "fm_ser_antigas.geojson": (FM + "15", "Fortaleza em Mapas, mapa 15 (Iplanfor)"),
    "fm_limite.geojson": (FM + "12", "Fortaleza em Mapas, mapa 12 (Ipece, Lei Estadual 16.821/2019)"),
    "ckan_bairros_2025.kmz": (
        CKAN + "a90409b9-4c2c-4ad0-bcc0-3e24a381c531/resource/08c58502-965e-4f28-bb6e-b08dab04b788/download/bairros_2025.kmz",
        "Dados Abertos Fortaleza, conjunto bairros"),
    "ckan_regionais_ate_2019-12-27.kml": (
        CKAN + "5818f355-6fa6-46da-830d-ad2a923ae970/resource/0981db29-aaee-4ea5-9254-27e8717d53ee/download/regionais-ate-27-12-2019.kml",
        "Dados Abertos Fortaleza, conjunto reginais-antigas"),
    "ibge_areas_2025.xls": (
        IBGE + "estrutura_territorial/areas_territoriais/2025/AR_BR_RG_UF_RGINT_RGI_MUN_2025.xls",
        "IBGE, Areas Territoriais 2025"),
    "ibge_municipios_ce_2022.zip": (
        IBGE + "malhas_territoriais/malhas_municipais/municipio_2022/UFs/CE/CE_Municipios_2022.zip",
        "IBGE, Malha Municipal 2022"),
    "ibge_setores_ce_2022.gpkg": (
        IBGE + "malhas_territoriais/malhas_de_setores_censitarios__divisoes_intramunicipais/censo_2022/setores/gpkg/UF/CE/CE_setores_CD2022.gpkg",
        "IBGE, Malha de Setores Censitarios 2022"),
}

# --- Atos normativos lidos no texto oficial (coleta 2026-12-29) -----------------
# "vigencia" so e preenchida quando o texto do ato E a data de publicacao foram confirmados.
ACERVO = "https://acervo.fortaleza.ce.gov.br/download-file/documentById?id="
SAPL = "https://sapl.fortaleza.ce.leg.br/media/sapl/public/normajuridica/"
ATOS = [
    dict(normative_act_id="DEC-14498-2019", ato="Decreto 14.498", assinatura="2019-09-18", publicacao=None, vigencia=None,
         url=ACERVO + "b5e2403a-982b-47f4-ae8b-9b89c9fd5d07", sha256=None,
         determina="Regulamenta a base cartografica; lista 121 bairros (art. 2); anexos com 39 subdistritos e 12 distritos (art. 3).",
         clausula_vigencia="Art. 4: entra em vigor na data de sua publicacao.",
         observacao="Copia do Acervo sem cabecalho do Diario Oficial: data de publicacao nao confirmada. Download interrompido pelo servidor "
                    "em ~88 MB de 215.196.900 bytes nas 2 tentativas; paginas iniciais lidas, sem SHA-256 do arquivo integral."),
    dict(normative_act_id="LC-278-2019", ato="Lei Complementar 278", assinatura="2019-12-23", publicacao="2019-12-27", vigencia="2019-12-27",
         url=SAPL + "2019/12861/lc_278-2019.pdf", sha256="96219dfb5d174967582c784b5f4567ac6475047962488bc5563f0d00948a2dd2",
         determina="Art. 92-E da LC 176/2014: 12 regioes administrativas compostas de Territorios (Anexo III: 39). Extingue as 7 Secretarias Regionais (art. 92-B).",
         clausula_vigencia="Art. 18: vigor na publicacao, ressalvada a condicao suspensiva do art. 15, paragrafo unico (orgaos seguem funcionando ate decreto).",
         observacao="URL e SHA-256 da digitalizacao original (SAPL). Texto pesquisavel lido na copia compilada da Seuma, ja com a redacao da LC 295/2020: "
                    "https://urbanismoemeioambiente.fortaleza.ce.gov.br/images/urbanismo-e-meio-ambiente/infocidade/Plano_Diretor/LEI_COMPLEMENTAR_N_2782019_-_NOVA_TERRITORIALIZACAO_DE_FORTALEZA.pdf "
                    "(SHA-256 b45e0df3410b80ac6c0dd744b6b12cf04962a8a312588c38655172888a4eb6fb). DOM 16.658 e data de publicacao conforme metadados do SAPL. "
                    "PENDENTE_LEGAL_GATE: alcance da condicao suspensiva do art. 15 sobre a divisao territorial."),
    dict(normative_act_id="DEC-14590-2020", ato="Decreto 14.590", assinatura="2020-02-06", publicacao="2020-02-12", vigencia="2020-02-12",
         url=ACERVO + "2c1180b9-a818-4d54-8262-9e947c22da5b", sha256="0f7d98b28a1c75c8285db8dcd794c14ccc19bbd6b2e3b7ee0aab7394b57c6e8d",
         determina="Art. 1: denomina as 12 regioes administrativas (Secretaria Executiva Regional 1 a 12) e repete territorios e bairros.",
         clausula_vigencia="Art. 3: entra em vigor na data de sua publicacao.",
         observacao="DOM 16.689. A linha da SER 9 traz 'XI' no lugar de 'IX' (XI aparece duas vezes); corrigido aqui para IX, como no Anexo III da LC 278/2019, no mapa oficial e no IBGE."),
    dict(normative_act_id="LC-295-2020", ato="Lei Complementar 295", assinatura="2020-12-21", publicacao="2020-12-21", vigencia="2020-12-21",
         url=SAPL + "2020/13023/lc_295.pdf", sha256="c22d21e48c6fc9dc728379ba6c141c23f2935cb1ee0e816190ec8607bafa1aab",
         determina="Amplia de 12 para 18 meses o prazo de implantacao da LC 278/2019.",
         clausula_vigencia="Art. 2: entra em vigor na data de sua publicacao.", observacao="DOM 16.932, conforme metadados do SAPL."),
    dict(normative_act_id="DEC-14899-2020", ato="Decreto 14.899", assinatura="2020-12-31", publicacao="2020-12-31", vigencia="2021-01-01",
         url=ACERVO + "7ac98219-4da9-4fd3-80a5-512828607a80", sha256="ea135c274fb8f38b5d355603b2a5c6694785224e1c3ecb3ec95b7b29bb4d7bea",
         determina="Altera o Decreto 14.600/2020 (transicao): implanta as 12 Secretarias Executivas Regionais e extingue a direcao superior das 7 antigas em 2021-01-01.",
         clausula_vigencia="Art. 5: entra em vigor em 1 de janeiro de 2021.",
         observacao="NAO define limites nem composicao territorial. Art. 1, II: durante a transicao as 7 Secretarias Regionais atuam com as atribuicoes anteriores, "
                    "ressalvado o art. 2-B (estrutura superior extinta). Art. 1, III: preve novo decreto para a extincao efetiva (nao localizado)."),
    dict(normative_act_id="DEC-14900-2020", ato="Decreto 14.900", assinatura="2020-12-31", publicacao="2020-12-31", vigencia="2021-01-01",
         url=ACERVO + "7ac98219-4da9-4fd3-80a5-512828607a80", sha256="ea135c274fb8f38b5d355603b2a5c6694785224e1c3ecb3ec95b7b29bb4d7bea",
         determina="Art. 1: fixa a estrutura organizacional das Secretarias Regionais I a VI e do Centro, sem a direcao superior. Revoga o Decreto 14.704/2020.",
         clausula_vigencia="Art. 5: entra em vigor em 1 de janeiro de 2021.",
         observacao="Mesmo PDF do Decreto 14.899/2020 (paginas 76 a 78 do Diario). Mostra que as 7 secretarias seguiam estruturadas em 2021-01-01."),
    dict(normative_act_id="DLEG-903-2019", ato="Decreto Legislativo 903", assinatura="2019-11-14", publicacao="2019-11-20", vigencia="2019-11-20",
         url=SAPL + "2019/12843/dec_903-mesclado.pdf", sha256="39ad3f9e2092bd165fe048cbb498c6ed8c5cad4bc1751993e650454ff9913656",
         determina="Oficializa o bairro Novo Itaperi, 'constituindo-se em um novo bairro de Fortaleza'.",
         clausula_vigencia="Art. 2: entra em vigor na data de sua publicacao.",
         observacao="Nao consta no Decreto 14.498/2019, na LC 278/2019, no mapa oficial nem no IBGE. Nao carregado em dim_bairro; revisao juridica pendente."),
    dict(normative_act_id="DLEG-1089-2023", ato="Decreto Legislativo 1.089", assinatura="2023-03-08", publicacao="2023-03-14", vigencia="2023-03-14",
         url=SAPL + "2023/13603/dec_1089-2023.pdf", sha256="7050153e4cba6183afadf27e6478c5bf7049ea885ddc79eac0e179cbee53d904",
         determina="Denomina Rachel de Queiroz o bairro antes conhecido como Dende.",
         clausula_vigencia="Art. 2: entra em vigor na data de sua publicacao.", observacao="Data de publicacao conforme metadados do SAPL."),
    dict(normative_act_id="LC-422-2025", ato="Lei Complementar 422", assinatura="2025-03-20", publicacao="2025-03-20", vigencia="2025-03-20",
         url="https://www.sefin.fortaleza.ce.gov.br/anexoCT/26/fgm03xe1a.2sw1227/pdf/LEI%20COMPLEMENTAR%20N%C2%BA%20422,%20DE%2020%20DE%20MAR%C3%87O%20DE%202025",
         sha256="602683d836dfcacf5cb25c8153a4f2e9a0740556dc777ed3ec5381105c8fb4b9",
         determina="Art. 7: as 12 Secretarias Executivas Regionais passam a ser denominadas Secretarias Regionais (SER). Extingue a SEGER.",
         clausula_vigencia="Art. 45: vigor na publicacao; art. 23: implantacao gradativa em ate 120 dias.",
         observacao="DOM 18.032. Renomeia o orgao; nao altera territorios nem bairros."),
]
VIGENCIA = {a["normative_act_id"]: a["vigencia"] for a in ATOS}
# As datas legais que dependem do art. 15 da LC 278/2019 seguem a publicacao da lei so por convencao.
PENDENTE_LEGAL = "PENDENTE_LEGAL_GATE"

# Anexo III da LC 278/2019 e art. 1 do Decreto 14.590/2020 (transcricao manual do texto oficial).
# territorio: (regiao administrativa, numero da SER, bairros como escritos no ato)
COMPOSICAO = {
    1: ("I", 12, "Centro|Moura Brasil|Praia de Iracema"),
    2: ("II", 1, "Vila Velha|Jardim Guanabara"),
    3: ("II", 1, "Barra do Ceará"),
    4: ("II", 1, "Cristo Redentor|Pirambu"),
    5: ("II", 1, "Carlito Pamplona|Jacarecanga"),
    6: ("II", 1, "Jardim Iracema|Alvaro Weyne|Floresta"),
    7: ("III", 2, "Aldeota|Meireles"),
    8: ("III", 2, "Papicu|Varjota|De Lourdes"),
    9: ("III", 2, "Vicente Pinzon|Cais do Porto|Mucuripe"),
    10: ("III", 2, "São João do Tauape|Dionísio Torres|Joaquim Távora"),
    11: ("IV", 3, "Antônio Bezerra|Olavo Oliveira|Quintino Cunha"),
    12: ("IV", 3, "Padre Andrade|Presidente Kennedy"),
    13: ("IV", 3, "Bairro Ellery|Monte Castelo|Farias Brito|São Gerardo"),
    14: ("IV", 3, "Amadeu Furtado|Parque Araxá|Parquelândia|Rodolfo Teófilo"),
    15: ("V", 4, "Benfica|Fátima|José Bonifácio"),
    16: ("V", 4, "Montese|Damas|Jardim América|Bom Futuro"),
    17: ("V", 4, "Parangaba|Itaoca|Vila Peri"),
    18: ("V", 4, "Aeroporto|Vila União|Parreão"),
    19: ("VI", 8, "Serrinha|Itaperi|Dendê"),
    20: ("VI", 8, "Parque Dois Irmãos|Dias Macedo|Boa Vista|Passaré"),
    21: ("VI", 8, "José Walter|Planalto Ayrton Senna"),
    22: ("VII", 7, "Praia do Futuro I|Praia do Futuro II"),
    23: ("VII", 7, "Cocó|Cidade 2000|Manuel Dias Branco"),
    24: ("VII", 7, "Salinas|Guararapes|Luciano Cavalcante"),
    25: ("VII", 7, "Edson Queiroz|Sapiranga|Sabiaguaba"),
    26: ("VIII", 6, "Aerolândia|Alto da Balança"),
    27: ("VIII", 6, "Cidade dos Funcionários|Jardins das Oliveiras|Parque Manibura"),
    28: ("VIII", 6, "Messejana|Cambeba|Parque Iracema"),
    29: ("VIII", 6, "Lagoa Redonda|Curió|Guajerú|José de Alencar"),
    30: ("VIII", 6, "Paupina|São Bento|Coaçu"),
    31: ("IX", 9, "Barroso|Cajazeiras"),
    32: ("IX", 9, "Conjunto Palmeiras|Jangurussu"),
    33: ("IX", 9, "Ancuri|Pedras|Santa Maria"),
    34: ("X", 10, "Canindezinho|Parque Santa Rosa|Presidente Vargas|Conjunto Esperança|Parque São José|Novo Mondubim|Aracapé"),
    35: ("X", 10, "Maraponga|Vila Manuel Sátiro|Jardim Cearense|Mondubim"),
    36: ("XI", 11, "Bela Vista|Couto Fernandes|Demócrito Rocha|Panamericano|Pici"),
    37: ("XI", 11, "Autran Nunes|Dom Lustosa|Henrique Jorge|João XXIII|Jóquei Clube"),
    38: ("XI", 11, "Genibaú|Conjunto Ceará 1|Conjunto Ceará 2"),
    39: ("XII", 5, "Bom Jardim|Bonsucesso|Siqueira|Granja Portugal|Granja Lisboa"),
}
# Grafia usada na LC 278/2019 -> nome no Decreto 14.498/2019 (ambos normalizados).
EQUIVALENCIA_LC = {
    "sao joao do tauape": "tauape", "bairro ellery": "ellery", "boa vista": "boa vista castelao",
    "jose walter": "prefeito jose walter", "luciano cavalcante": "engenheiro luciano cavalcante",
    "sapiranga": "sapiranga coite", "jardins das oliveiras": "jardim das oliveiras",
    "santa maria": "parque santa maria", "presidente vargas": "parque presidente vargas",
    "vila manuel satiro": "manoel satiro", "conjunto ceara 1": "conjunto ceara i", "conjunto ceara 2": "conjunto ceara ii",
}
ANTIGAS = {"SER I": "SR-I", "SER II": "SR-II", "SER III": "SR-III", "SER IV": "SR-IV", "SER V": "SR-V",
           "SER VI": "SR-VI", "SERCE": "SR-CENTRO", "SERCEFOR": "SR-CENTRO"}


def normaliza(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return " ".join(re.sub(r"[^a-z0-9]+", " ", s).split())


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_conteudo(caminho: Path, dados: bytes) -> str | None:
    """Hash so de geometry e properties: a API muda timeStamp e feature.id a cada resposta."""
    if caminho.suffix != ".geojson":
        return None
    linhas = sorted(json.dumps({"geometry": f["geometry"], "properties": f["properties"]}, sort_keys=True, ensure_ascii=False)
                    for f in json.loads(dados)["features"])
    return sha("\n".join(linhas).encode("utf-8"))


_ultimo: dict[str, float] = {}


def baixa(url: str) -> bytes:
    host = url.split("/")[2]
    for tentativa in range(3):
        espera = 1.2 - (time.monotonic() - _ultimo.get(host, -9))
        if espera > 0:
            time.sleep(espera)
        try:
            r = requests.get(url, headers=UA, timeout=(15, 90))
            _ultimo[host] = time.monotonic()
            if r.status_code in (401, 403):
                raise SystemExit(f"Acesso recusado ({r.status_code}) em {url}: registrar, nao contornar.")
            r.raise_for_status()
            esperado = r.headers.get("Content-Length")
            if esperado and "Content-Encoding" not in r.headers and int(esperado) != len(r.content):
                raise requests.ConnectionError("resposta incompleta")
            return r.content
        except requests.RequestException as e:
            _ultimo[host] = time.monotonic()
            if tentativa == 2:
                raise SystemExit(f"Falha apos 3 tentativas em {url}: {e}")
            time.sleep(2 ** (tentativa + 1))
    raise AssertionError


def coleta(refresh: bool) -> dict[str, Path]:
    antes = {f["arquivo"]: f for f in json.loads(MANIFESTO.read_text("utf-8"))["fontes"]} if MANIFESTO.exists() else {}
    caminhos, regs = {}, []
    for nome, (url, desc) in FONTES.items():
        achado = next((p for p in (RAW / nome, CACHE / nome) if p.exists()), None)
        if achado and not refresh and nome in antes:
            dados, reg = achado.read_bytes(), dict(antes[nome])
            if sha(dados) != reg["sha256"]:
                raise SystemExit(f"{nome}: SHA-256 difere do manifesto. Rode com --refresh para recoletar.")
            reg["sha256_feicoes"] = sha_conteudo(achado, dados)
        else:
            print(f"baixando {nome}", flush=True)
            dados = baixa(url)
            pasta = RAW if len(dados) <= LIMITE_REPO else CACHE
            pasta.mkdir(parents=True, exist_ok=True)
            achado = pasta / nome
            achado.write_bytes(dados)
            reg = dict(arquivo=nome, descricao=desc, url=url, bytes=len(dados), sha256=sha(dados),
                       sha256_feicoes=sha_conteudo(achado, dados), no_repositorio=pasta == RAW,
                       coletado_em=datetime.now(timezone.utc).isoformat(timespec="seconds"))
            velho = antes.get(nome)
            if velho and not refresh and velho["sha256"] == reg["sha256"]:
                reg["coletado_em"] = velho["coletado_em"]  # so repos o cache: a coleta registrada continua a mesma
            chave = "sha256_feicoes" if reg["sha256_feicoes"] else "sha256"
            if velho and velho[chave] != reg[chave]:
                print(f"AVISO: o conteudo de {nome} mudou na fonte desde {velho['coletado_em']}", file=sys.stderr)
        caminhos[nome] = achado
        regs.append(reg)
    MANIFESTO.write_text(json.dumps({"fontes": regs}, ensure_ascii=False, indent=2) + "\n", "utf-8")
    return caminhos


# --- Geometria -------------------------------------------------------------------
def so_poligonos(g):
    partes = [p for p in getattr(g, "geoms", [g]) for p in getattr(p, "geoms", [p]) if isinstance(p, Polygon)]
    return MultiPolygon(partes)


def prepara(g: gpd.GeoDataFrame, camada: str, correcoes: list) -> gpd.GeoDataFrame:
    """Corrige geometrias invalidas e rotula em EPSG:4674.

    A API declara EPSG:4326, mas o atributo epsg_codif informa origem SIRGAS 2000. A
    transformacao PROJ usual entre os dois datums e nula, entao as coordenadas nao mudam.
    """
    g = g.to_crs(EPSG_GEO)
    ruins = ~g.is_valid
    for i in g.index[ruins]:
        antes = g.geometry[i]
        depois = so_poligonos(make_valid(antes))
        par = gpd.GeoSeries([antes, depois], crs=EPSG_GEO).to_crs(EPSG_AREA).area
        correcoes.append(dict(camada=camada, registro=str(i), correcao="shapely.make_valid",
                              area_antes_m2=round(par[0], 3), area_depois_m2=round(par[1], 3)))
        g.loc[[i], "geometry"] = gpd.GeoSeries([depois], index=[i], crs=EPSG_GEO)
    g["geometry"] = [so_poligonos(x) for x in g.geometry]
    g["area_m2"] = g.to_crs(EPSG_AREA).area.round(2)
    return g


def topologia(g: gpd.GeoDataFrame, id_col: str, limite) -> dict:
    """Sobreposicoes, buracos internos e diferenca contra o limite municipal (m2, EPSG:31984)."""
    m = g[[id_col, "geometry"]].to_crs(EPSG_AREA).reset_index(drop=True)
    a, b = m.sindex.query(m.geometry, predicate="intersects")
    k = a < b
    areas = m.geometry.iloc[a[k]].reset_index(drop=True).intersection(m.geometry.iloc[b[k]].reset_index(drop=True)).area
    pares = [(m[id_col].iloc[x], m[id_col].iloc[y], round(float(s), 2)) for x, y, s in zip(a[k], b[k], areas) if s > 1]
    uniao = m.union_all()
    buracos = [Polygon(r).area for p in getattr(uniao, "geoms", [uniao]) for r in p.interiors]
    return dict(registros=len(m), invalidas=int((~g.is_valid).sum()), soma_areas_km2=round(m.area.sum() / 1e6, 6),
                area_uniao_km2=round(uniao.area / 1e6, 6), sobreposicao_total_m2=round(float(areas.sum()), 6),
                pares_sobrepostos_acima_1m2=sorted(pares, key=lambda x: -x[2])[:20], buracos=len(buracos),
                area_buracos_m2=round(sum(buracos), 6),
                fora_do_limite_m2=round(uniao.difference(limite).area, 2),
                limite_nao_coberto_m2=round(limite.difference(uniao).area, 2))


def grava(df: pd.DataFrame, nome: str) -> None:
    """CSV sem geometria para todos; GeoParquet quando houver geometria."""
    if isinstance(df, gpd.GeoDataFrame):
        df.to_parquet(CANON / f"{nome}.parquet", index=False, compression="zstd")
        df = pd.DataFrame(df.drop(columns="geometry"))
    df.to_csv(CANON / f"{nome}.csv", index=False, encoding="utf-8", lineterminator="\n")


def versao(ident, n):
    return f"{ident}@v{n}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true", help="recoleta todas as fontes")
    arq = coleta(ap.parse_args().refresh)
    for p in (CANON, VALID):
        p.mkdir(parents=True, exist_ok=True)
    corr: list[dict] = []
    ler = lambda n, **k: gpd.read_file(arq[n], **k)

    bairros = prepara(ler("fm_bairros.geojson").set_index("Código do  IBGE", drop=False), "bairro", corr)
    terr = prepara(ler("fm_territorios.geojson").set_index("nome", drop=False), "territorio", corr)
    ser = prepara(ler("fm_ser_atuais.geojson").set_index("regiao_adm", drop=False), "regional_atual", corr)
    ant = prepara(ler("fm_ser_antigas.geojson").set_index("regionais", drop=False), "regional_antiga", corr)
    lim_pmf = prepara(ler("fm_limite.geojson"), "limite_ipece", corr)
    lim_ibge = prepara(ler("ibge_municipios_ce_2022.zip", where="CD_MUN='2304400'"), "limite_ibge", corr)
    setores = prepara(ler("ibge_setores_ce_2022.gpkg", where="CD_MUN='2304400'").set_index("CD_SETOR", drop=False), "setor", corr)
    pd.DataFrame(ATOS).to_csv(CANON / "ato_normativo.csv", index=False, encoding="utf-8", lineterminator="\n")

    # municipio: duas delimitacoes oficiais, mantidas lado a lado
    mun = pd.concat([
        lim_ibge.assign(limite_id="IBGE-2022", fonte="IBGE, Malha Municipal 2022")[["limite_id", "fonte", "area_m2", "geometry"]],
        lim_pmf.assign(limite_id="IPECE-2019", fonte="Ipece, via Fortaleza em Mapas (Lei Estadual 16.821/2019)")[["limite_id", "fonte", "area_m2", "geometry"]],
    ], ignore_index=True)
    grava(gpd.GeoDataFrame(mun.assign(municipio_id="2304400"), crs=EPSG_GEO), "dim_municipio_limite")

    # bairro
    decreto = pd.read_csv(DADOS / "referencia" / "bairros_decreto_14498_2019.csv")
    decreto["norm"] = decreto.nome_no_decreto.map(normaliza)
    ibge_nome = setores.drop_duplicates("CD_BAIRRO").set_index("CD_BAIRRO").NM_BAIRRO
    linhas = []
    for _, r in bairros.iterrows():
        bid = str(r["Código do  IBGE"])
        base = dict(bairro_id=bid, codigo_municipal=int(r["Código do  Bairro"]), nome_ibge_2022=ibge_nome.get(bid),
                    area_m2=r.area_m2, geometry=r.geometry)
        v1 = dict(base, versao=1, nome_oficial=r["Nome"], valid_from=VIGENCIA["DEC-14498-2019"], valid_to=None,
                  opening_act_id="DEC-14498-2019", closing_act_id=None, valid_from_status="PENDENTE_VERIFICACAO",
                  observacao="Decreto assinado em 2019-09-18; vigor na publicacao, cuja data nao foi confirmada em fonte oficial.")
        if r["Nome"] == "Rachel de Queiroz":
            troca = VIGENCIA["DLEG-1089-2023"]
            linhas += [dict(v1, nome_oficial="Dendê", valid_to=troca, closing_act_id="DLEG-1089-2023"),
                       dict(base, versao=2, nome_oficial="Rachel de Queiroz", valid_from=troca, valid_to=None,
                            opening_act_id="DLEG-1089-2023", closing_act_id=None, valid_from_status="ATO_CONFIRMADO",
                            observacao="Mudanca de nome; codigo e geometria inalterados.")]
        else:
            linhas.append(v1)
    db = gpd.GeoDataFrame(linhas, crs=EPSG_GEO)
    db["bairro_sk"] = [versao(b, v) for b, v in zip(db.bairro_id, db.versao)]
    db["nome_normalizado"] = db.nome_oficial.map(normaliza)
    db["is_current"] = db.valid_to.isna()
    db = db[["bairro_sk", "bairro_id", "codigo_municipal", "versao", "nome_oficial", "nome_normalizado", "nome_ibge_2022", "valid_from",
             "valid_to", "is_current", "valid_from_status", "opening_act_id", "closing_act_id", "area_m2", "observacao", "geometry"]].sort_values(["bairro_id", "versao"])
    grava(db, "dim_bairro")

    # relacao bairro -> territorio -> regiao, a partir do TEXTO dos atos (nao do atributo do mapa)
    v1 = db[db.versao == 1].set_index("nome_normalizado").bairro_id
    rel, alias = [], []
    for t, (ra, num, nomes) in COMPOSICAO.items():
        for nome in nomes.split("|"):
            n = normaliza(nome)
            bid = v1[EQUIVALENCIA_LC.get(n, n)]
            rel.append(dict(bairro_id=bid, nome_no_ato=nome, territorio_id=f"TA-{t:02d}", regional_id=f"RA-{ra}",
                            valid_from=VIGENCIA["LC-278-2019"], valid_to=None, is_current=True, opening_act_id="LC-278-2019", closing_act_id=None,
                            vigencia_legal_status=PENDENTE_LEGAL))
            alias.append((bid, nome, "LC-278-2019"))
    rel = pd.DataFrame(rel).sort_values("bairro_id")
    grava(rel, "rel_bairro_territorio_regional")

    # A primeira grafia de cada nome normalizado e a exibida: vigente, versoes anteriores, lei, IBGE.
    atual = db[db.is_current]
    alias = ([(b, n, "Fortaleza em Mapas 21") for b, n in zip(atual.bairro_id, atual.nome_oficial)]
             + [(b, n, ato) for b, n, ato in zip(db.bairro_id, db.nome_oficial, db.opening_act_id)]
             + alias + [(b, n, "IBGE 2022") for b, n in ibge_nome.items()])
    al = pd.DataFrame(alias, columns=["bairro_id", "nome", "origem"])
    al["nome_normalizado"] = al.nome.map(normaliza)
    al = al.groupby(["bairro_id", "nome_normalizado"], as_index=False).agg(nome=("nome", "first"), origem=("origem", lambda s: "; ".join(sorted(set(s)))))
    grava(al, "bairro_alias")

    # territorio
    dt = terr.assign(numero=terr["nome"].astype(int)).sort_values("numero")
    dt["territorio_id"] = [f"TA-{n:02d}" for n in dt.numero]
    dt["regional_id"] = [f"RA-{COMPOSICAO[n][0]}" for n in dt.numero]
    dt = dt.assign(territorio_sk=[versao(i, 1) for i in dt.territorio_id], versao=1, nome_oficial=[f"Território {n:02d}" for n in dt.numero],
                   valid_from=VIGENCIA["LC-278-2019"], valid_to=None, is_current=True, opening_act_id="LC-278-2019", closing_act_id=None,
                   vigencia_legal_status=PENDENTE_LEGAL)
    dt["nome_normalizado"] = dt.nome_oficial.map(normaliza)
    dt = dt[["territorio_sk", "territorio_id", "numero", "versao", "nome_oficial", "nome_normalizado", "regional_id", "valid_from", "valid_to",
             "is_current", "opening_act_id", "closing_act_id", "vigencia_legal_status", "area_m2", "geometry"]]
    grava(dt, "dim_territorio")

    # regional: 7 antigas + 12 regioes (3 versoes de nome). valid_* e a vigencia legal da divisao;
    # operacao_* e o funcionamento do orgao. As duas leituras divergem entre 2019-12-27 e 2021-01-01.
    numero = {ra: num for ra, num, _ in COMPOSICAO.values()}
    implantacao, renome = VIGENCIA["DEC-14899-2020"], VIGENCIA["LC-422-2025"]
    reg = []
    for _, r in ant.iterrows():
        rid = ANTIGAS[r["regionais"]]
        reg.append(dict(regional_id=rid, esquema="7_REGIONAIS", versao=1, ser_numero=None,
                        nome_oficial="Secretaria Regional do Centro" if rid == "SR-CENTRO" else f"Secretaria Regional {rid[3:]}",
                        valid_from=None, valid_to=VIGENCIA["LC-278-2019"], opening_act_id=None, closing_act_id="LC-278-2019",
                        vigencia_legal_status=PENDENTE_LEGAL, operacao_situacao="OPEROU_FIM_NAO_LOCALIZADO", operacao_de=None, operacao_ate=None,
                        operacao_opening_act_id=None, operacao_closing_act_id=None, operacao_incerta_desde=implantacao,
                        area_m2=r.area_m2, geometry=r.geometry,
                        observacao="Ato de criacao nao pesquisado. Em 2021-01-01 perdeu a direcao superior (Decreto 14.899/2020, art. 2-B), mas manteve estrutura "
                                   "propria (Decreto 14.900/2020). O decreto de extincao efetiva nao foi localizado: operacao_ate nulo significa fim desconhecido."))
    cortes = [("LC-278-2019", lambda ra, n: f"Região Administrativa {ra}",
               dict(ser_numero=None, vigencia_legal_status=PENDENTE_LEGAL, operacao_situacao="SEM_OPERACAO",
                    observacao="A lei criou a regiao sem numero de SER; nenhum orgao funcionou sob esta versao.")),
              ("DEC-14590-2020", lambda ra, n: f"Secretaria Executiva Regional {n}",
               dict(vigencia_legal_status=PENDENTE_LEGAL, operacao_situacao="OPEROU", operacao_de=implantacao, operacao_ate=renome,
                    operacao_opening_act_id="DEC-14899-2020", operacao_closing_act_id="LC-422-2025",
                    observacao="Nome dado em 2020-02-12; orgao implantado em 2021-01-01 (Decreto 14.899/2020, art. 2-C).")),
              ("LC-422-2025", lambda ra, n: f"Secretaria Regional {n}",
               dict(vigencia_legal_status="ATO_CONFIRMADO", operacao_situacao="OPERA", operacao_de=renome, operacao_opening_act_id="LC-422-2025",
                    observacao="LC 422/2025 renomeia o orgao; implantacao gradativa em ate 120 dias."))]
    for ra, num in numero.items():
        g = ser.loc[f"SER {num}"]
        for i, (ato, nome, extra) in enumerate(cortes):
            prox = cortes[i + 1][0] if i < 2 else None
            reg.append(dict(dict(regional_id=f"RA-{ra}", esquema="12_REGIOES", versao=i + 1, ser_numero=num, nome_oficial=nome(ra, num),
                                 valid_from=VIGENCIA[ato], valid_to=VIGENCIA.get(prox), opening_act_id=ato, closing_act_id=prox,
                                 area_m2=g.area_m2, geometry=g.geometry), **extra))
    dr = gpd.GeoDataFrame(reg, crs=EPSG_GEO)
    dr["ser_numero"] = dr.ser_numero.astype("Int64")
    dr["regional_sk"] = [versao(i, v) for i, v in zip(dr.regional_id, dr.versao)]
    dr["nome_normalizado"] = dr.nome_oficial.map(normaliza)
    dr["is_current"] = dr.valid_to.isna()
    dr = dr[["regional_sk", "regional_id", "esquema", "versao", "ser_numero", "nome_oficial", "nome_normalizado", "valid_from", "valid_to",
             "is_current", "opening_act_id", "closing_act_id", "vigencia_legal_status", "operacao_situacao", "operacao_de", "operacao_ate",
             "operacao_opening_act_id", "operacao_closing_act_id", "operacao_incerta_desde", "area_m2", "observacao", "geometry"]].sort_values(["esquema", "regional_id", "versao"])
    grava(dr, "dim_regional")

    # setor censitario
    ds = setores.rename(columns={"CD_SETOR": "setor_id", "CD_BAIRRO": "bairro_id", "NM_SUBDIST": "subdistrito_ibge", "SITUACAO": "situacao",
                                 "CD_SIT": "codigo_situacao", "CD_TIPO": "codigo_tipo"})
    ds["regional_id"] = "RA-" + ds.subdistrito_ibge.str.replace("Região administrativa ", "", regex=False)
    ds["area_km2_ibge"] = ds.AREA_KM2.astype(float)
    ds = ds.assign(edicao="Censo 2022", valid_from=None, valid_to=None, opening_act_id=None, closing_act_id=None)
    ds = ds[["setor_id", "bairro_id", "regional_id", "situacao", "codigo_situacao", "codigo_tipo", "edicao", "valid_from", "valid_to",
             "opening_act_id", "closing_act_id", "area_km2_ibge", "area_m2", "geometry"]].sort_values("setor_id")
    grava(ds, "dim_setor_censitario")

    # bairro x regional antiga: atributo oficial e proporcao de area nos poligonos antigos
    bm, am = bairros.to_crs(EPSG_AREA), ant.to_crs(EPSG_AREA)
    ponte = []
    for _, b in bm.iterrows():
        dentro = am.geometry.intersection(b.geometry).area
        attr = ANTIGAS[b["Regional Antiga"]]
        for nome, a in dentro.items():
            if a / b.geometry.area >= 0.001 or ANTIGAS[nome] == attr:
                ponte.append(dict(bairro_id=str(b["Código do  IBGE"]), regional_id=ANTIGAS[nome], atributo_oficial=ANTIGAS[nome] == attr,
                                  area_intersecao_m2=round(a, 2), proporcao_area_bairro=round(a / b.geometry.area, 6),
                                  valid_from=None, valid_to=VIGENCIA["LC-278-2019"], opening_act_id=None, closing_act_id="LC-278-2019",
                                  vigencia_legal_status=PENDENTE_LEGAL))
    ponte = pd.DataFrame(ponte).sort_values(["bairro_id", "proporcao_area_bairro"], ascending=[True, False])
    grava(ponte, "rel_bairro_regional_antiga")

    # correspondencia 7 -> 12 por area
    nova = ser.to_crs(EPSG_AREA)
    ra_de = {n: f"RA-{ra}" for ra, n in numero.items()}
    corr712 = []
    for a_nome, a in am.iterrows():
        for n_nome, n in nova.iterrows():
            x = a.geometry.intersection(n.geometry).area
            if x > 1000:
                num = int(n_nome.split()[1])
                corr712.append(dict(regional_antiga=ANTIGAS[a_nome], regional_nova=ra_de[num], ser_numero_atual=num, area_km2=round(x / 1e6, 4),
                                    prop_da_antiga=round(x / a.geometry.area, 4), prop_da_nova=round(x / n.geometry.area, 4)))
    corr712 = pd.DataFrame(corr712).sort_values(["regional_antiga", "area_km2"], ascending=[True, False])
    grava(corr712, "correspondencia_regional_7_12")

    # --- Validacao -----------------------------------------------------------------
    lp = lim_pmf.to_crs(EPSG_AREA).union_all()
    li = lim_ibge.to_crs(EPSG_AREA).union_all()
    tab = pd.read_excel(arq["ibge_areas_2025.xls"], sheet_name="AR_BR_MUN_2025", dtype=str, engine="calamine")
    area_oficial = float(tab.loc[tab.CD_MUN == "2304400", "AR_MUN_2025"].iloc[0])
    geod = Geod(ellps="GRS80")
    geodesica = lambda g: round(sum(abs(geod.geometry_area_perimeter(x)[0]) for x in g.geometry) / 1e6, 6)

    base_nome = db[db.versao == 1].set_index("bairro_id")
    no_mapa = {str(r["Código do  IBGE"]): (f"TA-{int(r['Território']):02d}", f"RA-{r['Código da  Região']}", int(r["Regional Atual"].split()[-1])) for _, r in bairros.iterrows()}
    no_ibge = ds.groupby("bairro_id").regional_id.agg(lambda s: "/".join(sorted(set(s))))
    kmz = gpd.read_file(f"/vsizip/{arq['ckan_bairros_2025.kmz'].as_posix()}/doc.kml", layer="NOMES")
    kmz_rel = {normaliza(r["bairro"]): (f"TA-{int(r['territorios']):02d}", f"RA-{r['novas_regionais']}") for _, r in kmz.iterrows() if r["bairro"]}

    cobertura = {}
    bg = bm.set_index(bm["Código do  IBGE"].astype(str)).geometry
    sm = ds.to_crs(EPSG_AREA)
    dentro = sm.geometry.intersection(gpd.GeoSeries(bg.reindex(sm.bairro_id).values, index=sm.index, crs=EPSG_AREA)).area / sm.geometry.area
    for lim in (0.99, 0.95, 0.5):
        cobertura[f"abaixo_de_{lim}"] = int((dentro < lim).sum())

    diss_t = bm.dissolve("Território").geometry
    diss_s = bm.assign(n=bm["Regional Atual"].str.split().str[-1].astype(int)).dissolve("n").geometry
    dif = lambda a, b: a.symmetric_difference(b).area
    tm = dt.set_index("numero").to_crs(EPSG_AREA).geometry
    ckan_ant = gpd.read_file(arq["ckan_regionais_ate_2019-12-27.kml"], layer="Regionais").to_crs(EPSG_AREA).set_index("Name")
    ckan_ant.index = ckan_ant.index.map(ANTIGAS)
    ckan_ant["geometry"] = [so_poligonos(make_valid(x)) for x in ckan_ant.geometry]
    ckan_corte = []
    for _, b in bm.iterrows():
        for rid, a in (ckan_ant.geometry.intersection(b.geometry).area / b.geometry.area).items():
            if rid != ANTIGAS[b["Regional Antiga"]] and a >= 0.05:
                ckan_corte.append(dict(bairro=b["Nome"], regional_poligono=rid, proporcao=round(a, 6)))
    kmz_pol = gpd.read_file(f"/vsizip/{arq['ckan_bairros_2025.kmz'].as_posix()}/doc.kml", layer="POLIGONAIS").to_crs(EPSG_AREA)
    kmz_u = gpd.GeoSeries([so_poligonos(make_valid(x)) for x in kmz_pol.geometry], crs=EPSG_AREA)
    kmz_uniao = kmz_u.union_all()
    sab = kmz[kmz["bairro"].map(lambda x: normaliza(x or "")) == "sabiaguaba"].iloc[0]
    malha = {"geodesica_grs80": geodesica(bairros), "epsg31984": round(bm.area.sum() / 1e6, 6)}
    div = ponte[(~ponte.atributo_oficial) & (ponte.proporcao_area_bairro >= 0.05)]
    relat = {
        "status": "PROVISORIO - aguarda Audit Gate e Legal Gate",
        "contagens": {
            "bairros": {"referencia": 121, "encontrado": int(db.bairro_id.nunique())},
            "territorios": {"referencia": 39, "encontrado": int(dt.territorio_id.nunique())},
            "regionais_atuais": {"referencia": 12, "encontrado": int(dr[dr.is_current].regional_id.nunique())},
            "regionais_antigas": {"referencia": 7, "encontrado": int(dr[dr.esquema == "7_REGIONAIS"].regional_id.nunique())},
            "setores": {"referencia": 4408, "encontrado": int(ds.setor_id.nunique())}},
        "geometrias_corrigidas": corr,
        "topologia_contra_limite_ipece": {n: topologia(g, c, lp) for n, g, c in (
            ("bairro", db[db.is_current], "bairro_id"), ("territorio", dt, "territorio_id"),
            ("regional_atual", dr[dr.is_current], "regional_id"), ("regional_antiga", dr[dr.esquema == "7_REGIONAIS"], "regional_id"))},
        "topologia_contra_limite_ibge": {"setor": topologia(ds, "setor_id", li)},
        "areas_km2": {
            "oficial_ibge_2025": area_oficial, "soma_AREA_KM2_setores_ibge": round(float(ds.area_km2_ibge.sum()), 6),
            "limite_ibge_epsg31984": round(li.area / 1e6, 6), "limite_ibge_geodesica_grs80": geodesica(lim_ibge),
            "limite_ipece_epsg31984": round(lp.area / 1e6, 6), "limite_ipece_geodesica_grs80": geodesica(lim_pmf),
            "limite_ipece_atributo_area_km2": float(lim_pmf.area_km2.iloc[0]),
            "ibge_fora_do_ipece": round(li.difference(lp).area / 1e6, 6), "ipece_fora_do_ibge": round(lp.difference(li).area / 1e6, 6),
            "malha_bairros": malha,
            "malha_bairros_menos_limite_ibge_mesmo_metodo": {
                "geodesica_grs80": round(malha["geodesica_grs80"] - geodesica(lim_ibge), 6), "epsg31984": round(malha["epsg31984"] - li.area / 1e6, 6)}},
        "ckan": {
            "bairros_2025_sabiaguaba_nomes": {"novas_regionais": sab["novas_regionais"], "territorios": sab["territorios"],
                                               "contradicao": "o territorio 26 pertence a RA-VIII, nao a RA-VII"},
            "bairros_2025_poligonais": {"registros": len(kmz_pol), "soma_km2_epsg31984": round(kmz_u.area.sum() / 1e6, 6),
                                         "fora_do_limite_ipece_km2": round(kmz_uniao.difference(lp).area / 1e6, 6),
                                         "limite_ipece_nao_coberto_km2": round(lp.difference(kmz_uniao).area / 1e6, 6)},
            "regionais_antigas": {"soma_km2_epsg31984": round(ckan_ant.area.sum() / 1e6, 6),
                                   "bairros_com_5pct_ou_mais_fora_da_regional_do_atributo": ckan_corte}},
        "consistencia": {
            "nomes_do_mapa_fora_do_decreto_14498": sorted(set(db[db.versao == 1].nome_normalizado) - set(decreto.norm)),
            "nomes_do_decreto_14498_fora_do_mapa": sorted(set(decreto.norm) - set(db[db.versao == 1].nome_normalizado)),
            "relacao_ato_x_mapa_divergentes": [r.bairro_id for r in rel.itertuples() if no_mapa[r.bairro_id] != (r.territorio_id, r.regional_id, numero[r.regional_id[3:]])],
            "relacao_ato_x_ibge_divergentes": [r.bairro_id for r in rel.itertuples() if no_ibge.get(r.bairro_id) != r.regional_id],
            "relacao_ato_x_ckan_kmz_divergentes": sorted(
                base_nome.nome_oficial[r.bairro_id] for r in rel.itertuples()
                if (k := next((kmz_rel[a] for a in al[al.bairro_id == r.bairro_id].nome_normalizado if a in kmz_rel), None)) != (r.territorio_id, r.regional_id)),
            "nomes_ibge_diferentes_do_vigente": [f"{r.nome_oficial} / IBGE: {r.nome_ibge_2022}" for r in db[db.is_current].itertuples() if normaliza(r.nome_ibge_2022) != r.nome_normalizado],
            "max_dif_territorio_x_uniao_bairros_m2": round(max(dif(tm[int(t)], g) for t, g in diss_t.items()), 2),
            "max_dif_regional_x_uniao_bairros_m2": round(max(dif(nova.geometry[f"SER {n}"], g) for n, g in diss_s.items()), 2),
            "max_dif_regional_antiga_fm_x_ckan_m2": round(max(dif(am.geometry[n], ckan_ant.geometry[ANTIGAS[n]]) for n in am.index), 2),
            "setores_por_proporcao_dentro_do_bairro_municipal": cobertura},
        "bairros_com_5pct_ou_mais_fora_da_regional_antiga_do_atributo": [
            dict(bairro=base_nome.nome_oficial[r.bairro_id], regional_poligono=r.regional_id, proporcao=r.proporcao_area_bairro) for r in div.itertuples()],
    }
    (VALID / "validacao.json").write_text(json.dumps(relat, ensure_ascii=False, indent=2) + "\n", "utf-8")
    print(json.dumps(relat, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())

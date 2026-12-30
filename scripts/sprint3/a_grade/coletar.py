# /// script
# requires-python = ">=3.11"
# dependencies = ["requests==2.32.5"]
# ///
"""Coleta os brutos da frente S3-A (IBGE) e registra o manifesto.

    uv run scripts/sprint3/a_grade/coletar.py             # baixa o que faltar
    uv run scripts/sprint3/a_grade/coletar.py --refresh   # nova coleta, sem apagar a anterior

- Cada coleta grava em raw/<id da coleta>/. Nada e sobrescrito.
- Bruto acima de 50 MB nao fica no repositorio: vai para cache fora dele e so o
  extrato de Fortaleza (colunas usadas) fica em raw/. O manifesto guarda URL,
  tamanho e SHA-256 do arquivo original e do extrato.
- O CNEFE entra pelo arquivo "Coordenadas_enderecos" (especie, ponto e nivel de
  geocodificacao). Ele nao traz logradouro, numero nem complemento.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import sys
import tempfile
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

import requests

BASE = Path(__file__).resolve().parents[3] / "data" / "sprint3" / "a_grade"
MANIFESTO = BASE / "manifesto_coleta.json"
CACHE = Path(os.environ.get("S3A_CACHE_DIR", Path(tempfile.gettempdir()) / "fed_s3a_cache"))
LIMITE = 50 * 1024 * 1024
UA = {"User-Agent": "Mozilla/5.0 (compatible; python-requests)"}
MUN = "2304400"

FTP = "https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/"
AGR = FTP + "Agregados_por_Setores_Censitarios/"
SET = AGR + "Agregados_por_Setor_csv/"
BAI = AGR + "Agregados_por_Bairro_csv/"
REN = FTP + "Agregados_por_Setores_Censitarios_Rendimento_do_Responsavel/"
ENT = FTP + "Agregados_por_Setores_Censitarios_Caracteristicas_urbanisticas_do_entorno_dos_domicilios/"
CNE = "https://ftp.ibge.gov.br/Cadastro_Nacional_de_Enderecos_para_Fins_Estatisticos/Censo_Demografico_2022/Coordenadas_enderecos/"
GEO = "https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/"
SID = "https://servicodados.ibge.gov.br/api/v3/agregados/"
LOC = f"?localidades=N6%5B{MUN}%5D"

# id: (url, colunas do extrato quando o bruto passa de 50 MB)
FONTES: dict[str, tuple[str, list[str] | None]] = {
    "malha_municipal_ce": (GEO + "malhas_municipais/municipio_2022/UFs/CE/CE_Municipios_2022.zip", None),
    "setores_ce": (GEO + "malhas_de_setores_censitarios__divisoes_intramunicipais/censo_2022/setores/gpkg/UF/CE/CE_setores_CD2022.gpkg", None),
    "coordenadas_enderecos": (CNE + "Municipio/23_CE/2304400.zip", None),
    "coordenadas_dicionario": (CNE + "Dicionario_Coordenadas_Censo2022.xls", None),
    "dicionario_agregados": (AGR + "dicionario_de_dados_agregados_por_setores_censitarios_20261113.xlsx", None),
    "dicionario_renda": (REN + "dicionario_de_dados_renda_responsavel_20260508.xlsx", None),
    "dicionario_entorno": (ENT + "dicionarios_de_dados_entorno.zip", None),
    "setor_basico": (SET + "Agregados_por_setores_basico_BR_20260520.zip", None),
    "setor_demografia": (SET + "Agregados_por_setores_demografia_BR.zip", None),
    "setor_domicilio1": (SET + "Agregados_por_setores_caracteristicas_domicilio1_BR_20261021.zip", None),
    "setor_renda": (REN + "Agregados_por_setores_renda_responsavel_BR_20260508_csv.zip", None),
    "setor_entorno_moradores": (ENT + "Agregados_por_Setor_csv/Agregados_por_setores_entorno_moradores_BR.zip", None),
    "bairro_basico": (BAI + "Agregados_por_bairros_basico_BR_20260520.zip", None),
    "bairro_demografia": (BAI + "Agregados_por_bairros_demografia_BR.zip", None),
    "bairro_domicilio2": (BAI + "Agregados_por_bairros_caracteristicas_domicilio2_BR_20250417.zip", None),
    "bairro_alfabetizacao": (BAI + "Agregados_por_bairros_alfabetizacao_BR.zip", None),
    "municipio_renda": (REN + "Agregados_por_municipios_renda_responsavel_BR_20260508_csv.zip", None),
    "sidra_idade": (SID + "9514/periodos/2022/variaveis/93" + LOC + "&classificacao=2%5B6794%5D%7C287%5Ball%5D%7C286%5B113635%5D", None),
    "sidra_populacao": (SID + "4714/periodos/2022/variaveis/93" + LOC, None),
    "sidra_entorno_moradores_meta": (SID + "6591/metadados", None),
    # acima de 50 MB: so o extrato fica em raw/
    "setor_domicilio2": (SET + "Agregados_por_setores_caracteristicas_domicilio2_BR_20250417.zip",
                         ["V00111", "V00199", "V00200", "V00201"]),
    "setor_alfabetizacao": (SET + "Agregados_por_setores_alfabetizacao_BR.zip",
                            ["V00652", "V00653", "V00654", "V00655", "V00656"]),
}

_ultimo: dict[str, float] = {}


def agora() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def baixar(url: str, destino: Path) -> dict:
    """Uma requisicao por vez, >= 1 s por host, ate 3 tentativas com espera crescente."""
    host = urlsplit(url).netloc
    for tentativa in range(1, 4):
        espera = 1.2 - (time.monotonic() - _ultimo.get(host, -9))
        if espera > 0:
            time.sleep(espera)
        try:
            with requests.get(url, headers=UA, stream=True, timeout=(20, 120)) as r:
                r.raise_for_status()
                parcial = destino.with_suffix(destino.suffix + ".part")
                with parcial.open("wb") as f:
                    for b in r.iter_content(1 << 20):
                        f.write(b)
                esperado = r.headers.get("Content-Length")
                if esperado and "Content-Encoding" not in r.headers and int(esperado) != parcial.stat().st_size:
                    raise OSError(f"download incompleto: {parcial.stat().st_size} de {esperado}")
                parcial.replace(destino)
                return {"last_modified": r.headers.get("Last-Modified"), "http_status": r.status_code}
        except (requests.RequestException, OSError) as e:
            print(f"  tentativa {tentativa}: {e}", flush=True)
            if tentativa == 3:
                raise
            time.sleep(4 * tentativa)
        finally:
            _ultimo[host] = time.monotonic()
    raise AssertionError


def extrair_fortaleza(zp: Path, colunas: list[str], destino: Path) -> int:
    """Extrai as linhas de Fortaleza e as colunas pedidas, com o texto original (inclusive 'X')."""
    with zipfile.ZipFile(zp) as z:
        nomes = [n for n in z.namelist() if n.lower().endswith(".csv")]
        assert len(nomes) == 1, nomes
        with z.open(nomes[0]) as f, destino.open("w", encoding="utf-8", newline="") as s:
            r = csv.reader(io.TextIOWrapper(f, "latin-1", newline=""), delimiter=";")
            cab = [c.strip().strip('"').upper().lstrip("ï»¿") for c in next(r)]
            chave = next(i for i, c in enumerate(cab) if c in ("CD_SETOR", "SETOR"))
            idx = [cab.index(c) for c in colunas]
            w = csv.writer(s, delimiter=";")
            w.writerow(["CD_SETOR", *colunas])
            n = 0
            for linha in r:
                if linha and linha[chave].startswith(MUN):
                    w.writerow([linha[chave], *(linha[i] for i in idx)])
                    n += 1
    return n


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("--so", nargs="*", help="ids a coletar")
    a = ap.parse_args()
    man = json.loads(MANIFESTO.read_text("utf-8")) if MANIFESTO.exists() else {"coletas": []}
    ja = {e["id"] for e in man["coletas"]}
    run = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    falhas = 0
    for fid, (url, cols) in FONTES.items():
        if (a.so and fid not in a.so) or (fid in ja and not a.refresh):
            continue
        nome = fid + ".json" if "servicodados" in url else url.rsplit("/", 1)[1].replace("%c3%ad", "i")
        pasta = (CACHE if cols else BASE / "raw") / run
        pasta.mkdir(parents=True, exist_ok=True)
        destino = pasta / nome
        print(fid, flush=True)
        try:
            meta = baixar(url, destino)
        except Exception as e:  # registra e segue: uma fonte fora do ar nao perde as demais
            print(f"  FALHOU {fid}: {e}", flush=True)
            falhas += 1
            continue
        e = {"id": fid, "url": url, "coletado_em_utc": agora(), **meta,
             "bytes": destino.stat().st_size, "sha256": sha256(destino),
             "licenca": "Pagina de termos do IBGE respondeu HTTP 403 (nao lida). Termo do produto nao localizado no diretorio. PENDENTE_VERIFICACAO.",
             "arquivo": None if cols else destino.relative_to(BASE).as_posix()}
        if not cols and e["bytes"] > LIMITE:
            raise SystemExit(f"{fid}: {e['bytes']} bytes passa de 50 MB; defina colunas de extrato")
        if cols:
            ex = BASE / "raw" / run / f"extrato_fortaleza_{fid}.csv"
            ex.parent.mkdir(parents=True, exist_ok=True)
            e["bruto_guardado"] = False
            e["extrato_linhas"] = extrair_fortaleza(destino, cols, ex)
            e["extrato_colunas"] = cols
            e["arquivo"] = ex.relative_to(BASE).as_posix()
            e["extrato_sha256"] = sha256(ex)
            destino.unlink()
        man["coletas"].append(e)
        MANIFESTO.write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", "utf-8")
        print(f"  {e['bytes']} bytes {e['sha256'][:12]}", flush=True)
    man["dependencias"] = [{
        "id": "area_urbanizada_sprint1", "arquivo": "data/sprint1/recalc/fortaleza_areas_urbanizadas_2022.geojson",
        "sha256": "4817773d3bb5783feae784fb2e134bdc1358e424960c07beaa076d8e3832929f", "no_git": False,
        "gerar_com": "uv run scripts/sprint1/recalc_facts.py",
        "uso": "so a conferencia da area urbanizada do FACT-004 em grade.py; sem ele a grade sai igual"}]
    MANIFESTO.write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", "utf-8")
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())

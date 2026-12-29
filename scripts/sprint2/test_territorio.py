# /// script
# requires-python = ">=3.11"
# dependencies = ["pytest>=8", "geopandas>=1.0", "pandas>=2.2", "pyarrow>=17", "shapely>=2.0", "pyogrio>=0.10", "pyproj>=3.6", "duckdb>=1.1", "requests>=2.32"]
# ///
"""Testes das tabelas canonicas de territorio.

    uv run scripts/sprint2/test_territorio.py

Os testes leem os produtos gravados e recalculam as conferencias. So os testes de coleta e
de hash importam o build, porque testam as funcoes dele.
Cada divergencia conhecida tem dois testes: um xfail(strict=True), que a mantem visivel, e um
teste comum que trava o conjunto exato, para que uma divergencia nova quebre a suite.
"""
import copy
import hashlib
import importlib.util
import json
import re
import sys
import unicodedata
from pathlib import Path

import duckdb
import geopandas as gpd
import pandas as pd
import pytest
from pyproj import Geod
from shapely import make_valid

RAIZ = Path(__file__).resolve().parents[2]
D = RAIZ / "data" / "sprint2"
AREA_IBGE_KM2 = 312.353  # IBGE, Areas Territoriais 2025


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return " ".join(re.sub(r"[^a-z0-9]+", " ", s).split())


def csv(nome):
    return pd.read_csv(D / "canonico" / f"{nome}.csv", dtype=str, keep_default_na=False)


def geo(nome):
    return gpd.read_parquet(D / "canonico" / f"{nome}.parquet")


def geodesica_km2(g):
    """Mesmo metodo da area oficial do IBGE: elipsoide GRS80."""
    geod = Geod(ellps="GRS80")
    return sum(abs(geod.geometry_area_perimeter(x)[0]) for x in g.to_crs(4674).geometry) / 1e6


def utm_km2(g):
    return g.to_crs(31984).area.sum() / 1e6


@pytest.fixture(scope="module")
def t():
    nomes = ("dim_bairro", "dim_territorio", "dim_regional", "dim_setor_censitario", "dim_municipio_limite")
    return {n: geo(n) for n in nomes}


@pytest.fixture(scope="module")
def rel():
    return csv("rel_bairro_territorio_regional")


# --- contagens (FACT-002) ---
@pytest.mark.parametrize("tabela,chave,n", [
    ("dim_bairro", "bairro_id", 121), ("dim_territorio", "territorio_id", 39), ("dim_setor_censitario", "setor_id", 4408)])
def test_contagem(t, tabela, chave, n):
    assert t[tabela][chave].nunique() == n


def test_contagem_regionais(t):
    r = t["dim_regional"]
    assert r[r.is_current].regional_id.nunique() == 12
    assert r[r.esquema == "7_REGIONAIS"].regional_id.nunique() == 7


# --- chaves e SCD2 ---
@pytest.mark.parametrize("tabela,chave", [
    ("dim_bairro", "bairro_sk"), ("dim_territorio", "territorio_sk"), ("dim_regional", "regional_sk"), ("dim_setor_censitario", "setor_id")])
def test_chave_unica(t, tabela, chave):
    assert t[tabela][chave].notna().all() and t[tabela][chave].is_unique


@pytest.mark.parametrize("tabela,chave", [("dim_bairro", "bairro_id"), ("dim_territorio", "territorio_id"), ("dim_regional", "regional_id")])
def test_scd2_sem_lacuna_nem_sobreposicao(tabela, chave):
    d = csv(tabela)
    for _, g in d.groupby(chave):
        g = g.sort_values("versao", key=lambda s: s.astype(int))
        assert list(g.valid_to[:-1]) == list(g.valid_from[1:])
        assert (g.valid_to[:-1] != "").all()
        assert all(a == "" or b == "" or a < b for a, b in zip(g.valid_from, g.valid_to))
        assert (g.is_current == "True").sum() == (g.valid_to == "").sum() <= 1


VERSIONADAS = ("dim_bairro", "dim_territorio", "dim_regional", "dim_setor_censitario", "rel_bairro_territorio_regional", "rel_bairro_regional_antiga")


def test_toda_vigencia_tem_ato_que_a_sustenta():
    """opening_act_id explica valid_from e closing_act_id explica valid_to, sem trocar os papeis."""
    vig = csv("ato_normativo").set_index("normative_act_id").vigencia
    for tabela in VERSIONADAS:
        d = csv(tabela)
        assert "normative_act_id" not in d
        pares = [("opening_act_id", "valid_from"), ("closing_act_id", "valid_to")]
        if tabela == "dim_regional":
            pares += [("operacao_opening_act_id", "operacao_de"), ("operacao_closing_act_id", "operacao_ate")]
        for ato, data in pares:
            assert set(d[ato]) - {""} <= set(vig.index), (tabela, ato)
            assert (d[ato].map(vig).fillna("") == d[data]).all(), (tabela, ato, data)


# --- vigencia legal x operacao do orgao (o SQL testado e o publicado no MDM) ---
SETE = {"SR-I", "SR-II", "SR-III", "SR-IV", "SR-V", "SR-VI", "SR-CENTRO"}
DOZE = {f"RA-{x}" for x in "I II III IV V VI VII VIII IX X XI XII".split()}


def consulta(leitura, data):
    md = (RAIZ / "docs" / "data" / "MDM_TERRITORIAL.md").read_text("utf-8")
    sql = re.search(r"```sql\n(-- leitura: " + leitura + r"\n.*?)```", md, re.S).group(1)
    assert "2020-06-01" in sql
    sql = sql.replace("2020-06-01", data).replace("data/sprint2/", D.as_posix() + "/")
    return duckdb.sql(sql).df()


def test_consulta_legal_em_2020_06_01():
    q = consulta("legal", "2020-06-01")
    assert len(q) == 12 and set(q.regional_id) == DOZE
    assert set(q.nome_oficial) == {f"Secretaria Executiva Regional {n}" for n in range(1, 13)}
    assert set(q.vigencia_legal_status) == {"PENDENTE_LEGAL_GATE"}


def test_consulta_operacional_em_2020_06_01():
    q = consulta("operacional", "2020-06-01")
    assert len(q) == 7 and set(q.regional_id) == SETE and set(q.certeza) == {"DOCUMENTADA"}


@pytest.mark.parametrize("data,legal", [("2019-12-26", SETE), ("2019-12-27", DOZE), ("2020-02-12", DOZE), ("2025-03-20", DOZE)])
def test_consulta_legal_nas_viradas(data, legal):
    q = consulta("legal", data)
    assert set(q.regional_id) == legal and q.regional_id.is_unique


@pytest.mark.parametrize("data", ["2021-01-01", "2022-08-01", "2025-03-20"])
def test_consulta_operacional_apos_implantacao(data):
    """As 7 antigas continuam na resposta, marcadas, porque o fim delas nao foi localizado."""
    q = consulta("operacional", data)
    assert q.regional_id.is_unique
    assert set(q[q.certeza == "DOCUMENTADA"].regional_id) == DOZE
    assert set(q[q.certeza == "FIM_NAO_LOCALIZADO"].regional_id) == SETE
    assert len(consulta("operacional", "2020-12-31")) == 7


def test_ser_numero_so_existe_a_partir_do_decreto_14590():
    d = csv("dim_regional")
    sem = (d.esquema == "7_REGIONAIS") | (d.valid_from < "2020-02-12")
    assert sem.sum() == 7 + 12 and (d[sem].ser_numero == "").all()
    assert (d[~sem].ser_numero != "").all()
    assert "ser_numero" not in csv("rel_bairro_territorio_regional")  # vinculo da LC 278/2019, anterior ao numero


def test_versao_anterior_ao_orgao_nao_tem_operacao():
    d = csv("dim_regional")
    v1 = d[(d.esquema == "12_REGIOES") & (d.versao == "1")]
    assert (v1.operacao_situacao == "SEM_OPERACAO").all() and (v1[["operacao_de", "operacao_ate"]] == "").all().all()
    assert ((d.operacao_situacao == "SEM_OPERACAO") == d.index.isin(v1.index)).all()


def test_interpretacao_do_art_15_fica_pendente():
    d = csv("dim_regional")
    depende = d.valid_from.eq("2019-12-27") | d.valid_to.eq("2019-12-27") | d.valid_from.eq("2020-02-12")
    assert (d[depende].vigencia_legal_status == "PENDENTE_LEGAL_GATE").all()
    for tabela in ("dim_territorio", "rel_bairro_territorio_regional", "rel_bairro_regional_antiga"):
        assert set(csv(tabela).vigencia_legal_status) == {"PENDENTE_LEGAL_GATE"}


def test_data_do_decreto_14498_continua_nula():
    b = csv("dim_bairro")
    v1 = b[b.opening_act_id == "DEC-14498-2019"]
    assert len(v1) == 121 and (v1.valid_from == "").all() and (v1.valid_from_status == "PENDENTE_VERIFICACAO").all()


# --- relacao bairro -> territorio -> SER ---
def test_relacao_completa_e_hierarquica(t, rel):
    assert len(rel) == 121 and rel.bairro_id.is_unique
    assert set(rel.bairro_id) == set(t["dim_bairro"].bairro_id)
    assert rel.groupby("territorio_id").regional_id.nunique().max() == 1
    assert rel.territorio_id.nunique() == 39 and rel.regional_id.nunique() == 12


def test_relacao_do_ato_confere_com_mapa_oficial(rel):
    fs = json.loads((D / "raw" / "fm_bairros.geojson").read_text("utf-8"))["features"]
    mapa = {str(p["Código do  IBGE"]): (f"TA-{p['Território']:02d}", "RA-" + p["Código da  Região"], p["Regional Atual"].split()[-1])
            for p in (f["properties"] for f in fs)}
    num = csv("dim_regional").query("is_current == 'True'").set_index("regional_id").ser_numero
    assert {r.bairro_id: (r.territorio_id, r.regional_id, num[r.regional_id]) for r in rel.itertuples()} == mapa


def test_relacao_do_ato_confere_com_ibge(t, rel):
    """O IBGE usou as 12 regioes administrativas como subdistritos em 2022."""
    ibge = t["dim_setor_censitario"].groupby("bairro_id").regional_id.agg(set).to_dict()
    assert {r.bairro_id: {r.regional_id} for r in rel.itertuples()} == ibge


def test_nomes_conferem_com_lista_do_decreto_14498():
    dec = pd.read_csv(D / "referencia" / "bairros_decreto_14498_2019.csv")
    b = csv("dim_bairro")
    assert len(dec) == 121
    assert set(dec.nome_no_decreto.map(norm)) == set(b[b.versao == "1"].nome_normalizado)


def test_alias_cita_a_origem_certa():
    a = csv("bairro_alias")
    b = csv("dim_bairro")
    origem = {(r.bairro_id, r.nome_normalizado): set(r.origem.split("; ")) for r in a.itertuples()}
    for r in b.itertuples():
        atos = {o for o in origem[r.bairro_id, r.nome_normalizado] if o.startswith(("DEC-", "DLEG-"))}
        assert atos == {r.opening_act_id}
        assert ("Fortaleza em Mapas 21" in origem[r.bairro_id, r.nome_normalizado]) == (r.is_current == "True")
    assert origem["2304400077", "rachel de queiroz"] == {"DLEG-1089-2023", "Fortaleza em Mapas 21"}


def test_alias_exibe_a_grafia_da_dim_bairro():
    m = csv("bairro_alias").merge(csv("dim_bairro"), on=["bairro_id", "nome_normalizado"])
    assert len(m) == 122 and (m.nome == m.nome_oficial).all()


# --- geometria ---
@pytest.mark.parametrize("tabela", ["dim_bairro", "dim_territorio", "dim_regional", "dim_setor_censitario", "dim_municipio_limite"])
def test_crs_validade_e_area(t, tabela):
    g = t[tabela]
    assert g.crs.to_epsg() == 4674
    assert g.is_valid.all() and not g.is_empty.any()
    assert ((g.to_crs(31984).area - g.area_m2).abs() < 0.02).all()


@pytest.mark.parametrize("tabela,limite", [
    ("dim_bairro", "IPECE-2019"), ("dim_territorio", "IPECE-2019"), ("dim_regional", "IPECE-2019"), ("dim_setor_censitario", "IBGE-2022")])
def test_particao_sem_sobreposicao_nem_buraco(t, tabela, limite):
    g = t[tabela]
    g = (g[g.is_current] if "is_current" in g else g).to_crs(31984)
    m = t["dim_municipio_limite"].set_index("limite_id").to_crs(31984).geometry[limite]
    u = g.union_all()
    assert abs(g.area.sum() - u.area) < 1  # sobreposicao, m2
    assert u.symmetric_difference(m).area < 500  # buraco ou sobra contra o limite de origem, m2


def test_topologia_das_7_regionais_antigas(t):
    """Desenho antigo: nao fecha com o limite Ipece. Tolerancias e valores documentados no MDM."""
    d = t["dim_regional"]
    g = d[d.esquema == "7_REGIONAIS"].to_crs(31984)
    m = t["dim_municipio_limite"].set_index("limite_id").to_crs(31984).geometry["IPECE-2019"]
    u = g.union_all()
    vaos = [make_valid(type(p)(a)).area for p in getattr(u, "geoms", [u]) for a in p.interiors]
    assert len(g) == 7 and abs(g.area.sum() - u.area) < 0.01  # sobreposicao, m2
    assert len(vaos) <= 1 and sum(vaos) < 0.01  # buraco, m2
    assert u.difference(m).area == pytest.approx(7634.85, abs=1)
    assert m.difference(u).area == pytest.approx(10112.85, abs=1)


def test_territorio_e_regional_sao_uniao_dos_bairros(t, rel):
    b = t["dim_bairro"].query("is_current").merge(rel[["bairro_id", "territorio_id", "regional_id"]], on="bairro_id").to_crs(31984)
    for tabela, chave in (("dim_territorio", "territorio_id"), ("dim_regional", "regional_id")):
        alvo = t[tabela].query("is_current").set_index(chave).to_crs(31984).geometry
        for k, g in b.dissolve(chave).geometry.items():
            assert g.symmetric_difference(alvo[k]).area < 1


def test_area_dos_setores_publicada_pelo_ibge_confere(t):
    assert abs(t["dim_setor_censitario"].area_km2_ibge.sum() - AREA_IBGE_KM2) < 0.001


# --- divergencias reais: xfail mostra, teste comum trava o conjunto exato ---
@pytest.mark.xfail(strict=True, reason="malha municipal (limite Ipece) tem 312,441 km2 contra 312,353 km2 do IBGE, ambos geodesicos")
def test_soma_dos_bairros_igual_area_oficial(t):
    assert geodesica_km2(t["dim_bairro"].query("is_current")) == pytest.approx(AREA_IBGE_KM2, abs=0.001)


def test_diferenca_de_area_exata_no_mesmo_metodo(t):
    b = t["dim_bairro"].query("is_current")
    ibge = t["dim_municipio_limite"].query("limite_id == 'IBGE-2022'")
    assert geodesica_km2(ibge) == pytest.approx(AREA_IBGE_KM2, abs=0.001)  # confirma o metodo do valor oficial
    assert geodesica_km2(b) - geodesica_km2(ibge) == pytest.approx(0.088412, abs=5e-5)
    assert utm_km2(b) - utm_km2(ibge) == pytest.approx(0.088349, abs=5e-5)


def test_areas_da_validacao_usam_o_metodo_declarado(t):
    a = json.loads((D / "validacao" / "validacao.json").read_text("utf-8"))["areas_km2"]
    b = t["dim_bairro"].query("is_current")
    lim = t["dim_municipio_limite"].set_index("limite_id", drop=False)
    for chave, metodo in (("geodesica_grs80", geodesica_km2), ("epsg31984", utm_km2)):
        assert a["malha_bairros"][chave] == pytest.approx(metodo(b), abs=2e-6)
        assert a["malha_bairros_menos_limite_ibge_mesmo_metodo"][chave] == pytest.approx(metodo(b) - metodo(lim.loc[["IBGE-2022"]]), abs=3e-6)
        for nome, ident in (("ibge", "IBGE-2022"), ("ipece", "IPECE-2019")):
            assert a[f"limite_{nome}_{chave}"] == pytest.approx(metodo(lim.loc[[ident]]), abs=2e-6)


@pytest.mark.xfail(strict=True, reason="IBGE 2022 ainda usa Dende; IBGE usa Sao Joao do Tauape onde o municipio usa Tauape")
def test_nomes_vigentes_iguais_aos_do_ibge():
    b = csv("dim_bairro").query("is_current == 'True'")
    assert (b.nome_normalizado == b.nome_ibge_2022.map(norm)).all()


def test_nomes_divergentes_do_ibge_sao_so_os_conhecidos(t):
    b = csv("dim_bairro").query("is_current == 'True'")
    dif = {(r.bairro_id, r.nome_oficial, r.nome_ibge_2022) for r in b.itertuples() if r.nome_normalizado != norm(r.nome_ibge_2022)}
    assert dif == {("2304400035", "Tauape", "São João do Tauape"), ("2304400077", "Rachel de Queiroz", "Dendê")}


CORTES = {("Moura Brasil", "SR-CENTRO"), ("Benfica", "SR-CENTRO"), ("Farias Brito", "SR-CENTRO"), ("Joaquim Távora", "SR-CENTRO"),
          ("José Bonifácio", "SR-CENTRO"), ("Praia de Iracema", "SR-CENTRO"), ("Conjunto Palmeiras", "SR-V")}


def cortes(antigas, t):
    """Recalcula, direto da geometria, quais bairros tem 5% ou mais fora da regional do atributo oficial."""
    p = csv("rel_bairro_regional_antiga").query("atributo_oficial == 'True'").set_index("bairro_id").regional_id
    b = t["dim_bairro"].query("is_current").to_crs(31984)
    return {(r.nome_oficial, rid) for r in b.itertuples() for rid, g in antigas.items()
            if rid != p[r.bairro_id] and r.geometry.intersection(g).area / r.geometry.area >= 0.05}


@pytest.mark.xfail(strict=True, reason="os poligonos das 7 regionais antigas cortam bairros atuais")
def test_regionais_antigas_seguem_limites_de_bairro():
    p = csv("rel_bairro_regional_antiga")
    assert p[(p.atributo_oficial == "False") & (p.proporcao_area_bairro.astype(float) >= 0.05)].empty


def test_cortes_das_regionais_antigas_sao_so_os_conhecidos(t):
    p = csv("rel_bairro_regional_antiga")
    nome = csv("dim_bairro").query("is_current == 'True'").set_index("bairro_id").nome_oficial
    fora = p[(p.atributo_oficial == "False") & (p.proporcao_area_bairro.astype(float) >= 0.05)]
    assert {(nome[r.bairro_id], r.regional_id) for r in fora.itertuples()} == CORTES
    d = t["dim_regional"]
    assert cortes(d[d.esquema == "7_REGIONAIS"].to_crs(31984).set_index("regional_id").geometry, t) == CORTES


def test_ckan_regionais_antigas(t):
    k = gpd.read_file(D / "raw" / "ckan_regionais_ate_2019-12-27.kml", layer="Regionais").to_crs(31984)
    k["geometry"] = k.geometry.map(make_valid)
    k.index = ["SR-CENTRO" if n == "SERCEFOR" else n.replace("SER ", "SR-") for n in k.Name]
    assert set(k.index) == SETE and k.area.sum() / 1e6 == pytest.approx(316.081411, abs=1e-4)
    assert cortes(k.geometry, t) == CORTES


@pytest.fixture(scope="module")
def ckan():
    """Atributos lidos do KMZ bruto, nao do relatorio gerado pelo build."""
    k = gpd.read_file(f"/vsizip/{(D / 'raw' / 'ckan_bairros_2025.kmz').as_posix()}/doc.kml", layer="NOMES")
    k = k[k["bairro"].fillna("") != ""]
    ident = csv("bairro_alias").set_index("nome_normalizado").bairro_id
    assert ident.index.is_unique
    d = {ident[norm(r["bairro"])]: (f"TA-{int(r['territorios']):02d}", "RA-" + r["novas_regionais"]) for _, r in k.iterrows()}
    assert len(k) == len(d) == 121
    return d


@pytest.mark.xfail(strict=True, reason="KMZ do CKAN poe Sabiaguaba no Territorio 26; a LC 278/2019 diz 25")
def test_ckan_confere_com_o_ato(ckan, rel):
    assert ckan == {r.bairro_id: (r.territorio_id, r.regional_id) for r in rel.itertuples()}


def test_ckan_diverge_so_em_sabiaguaba(ckan, rel):
    nome = csv("dim_bairro").query("is_current == 'True'").set_index("bairro_id").nome_oficial
    dif = {nome[r.bairro_id]: (ckan[r.bairro_id], (r.territorio_id, r.regional_id)) for r in rel.itertuples()
           if ckan[r.bairro_id] != (r.territorio_id, r.regional_id)}
    assert dif == {"Sabiaguaba": (("TA-26", "RA-VII"), ("TA-25", "RA-VII"))}


# --- linhagem ---
def test_manifesto_confere_com_brutos():
    fontes = json.loads((D / "manifesto_fontes.json").read_text("utf-8"))["fontes"]
    for f in fontes:
        assert f["url"].startswith("https://") and len(f["sha256"]) == 64 and f["coletado_em"]
        p = D / "raw" / f["arquivo"]
        assert p.exists() == f["no_repositorio"]
        if p.exists():
            assert p.stat().st_size <= 5 * 1024 * 1024
            assert hashlib.sha256(p.read_bytes()).hexdigest() == f["sha256"]


@pytest.fixture(scope="module")
def build():
    spec = importlib.util.spec_from_file_location("build_territorio", Path(__file__).with_name("build_territorio.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


FM_GEOJSON = ["fm_bairros", "fm_territorios", "fm_ser_atuais", "fm_ser_antigas", "fm_limite"]


@pytest.mark.parametrize("nome", FM_GEOJSON)
def test_hash_de_conteudo_estavel(build, nome):
    p = D / "raw" / f"{nome}.geojson"
    d = json.loads(p.read_text("utf-8"))
    h = lambda x: build.sha_conteudo(p, json.dumps(x).encode())
    original = h(d)
    manifesto = {f["arquivo"]: f for f in json.loads((D / "manifesto_fontes.json").read_text("utf-8"))["fontes"]}
    assert manifesto[p.name]["sha256_feicoes"] == original

    outra = copy.deepcopy(d)  # nova resposta da API: hora, ids e ordem mudam
    outra["timeStamp"] = "2030-01-01T00:00:00Z"
    for i, f in enumerate(outra["features"]):
        f["id"] = f"camada.fid-{i}"
    outra["features"].reverse()
    assert h(outra) == original

    atributo, vertice = copy.deepcopy(d), copy.deepcopy(d)
    k = next(iter(atributo["features"][0]["properties"]))
    atributo["features"][0]["properties"][k] = "alterado"
    c = vertice["features"][0]["geometry"]["coordinates"]
    while isinstance(c[0], list):
        c = c[0]
    c[0] += 1e-7
    assert h(atributo) != original and h(vertice) != original


def test_coletado_em_so_muda_com_refresh_ou_conteudo_novo(build, tmp_path, monkeypatch):
    nome, velha = "x.xls", "2026-01-01T00:00:00+00:00"
    resposta = {"b": b"conteudo"}
    monkeypatch.setattr(build, "RAW", tmp_path / "raw")
    monkeypatch.setattr(build, "CACHE", tmp_path / "cache")
    monkeypatch.setattr(build, "MANIFESTO", tmp_path / "m.json")
    monkeypatch.setattr(build, "FONTES", {nome: ("https://exemplo.invalid/x", "teste")})
    monkeypatch.setattr(build, "baixa", lambda url: resposta["b"])

    def roda(refresh, apaga=True):
        build.MANIFESTO.write_text(json.dumps({"fontes": [dict(arquivo=nome, sha256=hashlib.sha256(b"conteudo").hexdigest(),
                                                               sha256_feicoes=None, coletado_em=velha)]}), "utf-8")
        if apaga:
            (build.RAW / nome).unlink(missing_ok=True)
        build.coleta(refresh)
        return json.loads(build.MANIFESTO.read_text("utf-8"))["fontes"][0]["coletado_em"]

    assert roda(False) == velha  # cache apagado, mesmo conteudo
    assert roda(False, apaga=False) == velha  # arquivo ja presente
    assert roda(True) != velha
    resposta["b"] = b"outro"
    assert roda(False) != velha


if __name__ == "__main__":
    sys.dont_write_bytecode = True  # nao deixa __pycache__ no repositorio
    sys.exit(pytest.main([__file__, "-v", "-rx", "--tb=short", "-p", "no:cacheprovider"]))

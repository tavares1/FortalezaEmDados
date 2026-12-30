# /// script
# requires-python = ">=3.11"
# dependencies = ["geopandas==1.1.3", "pandas==2.3.3", "pyarrow==25.0.1", "shapely==2.2.0", "pyproj==3.8.0", "h3==4.5.1", "numpy==2.4.6", "pytest==9.1.1"]
# ///
"""Testes da frente S3-A.

    uv run scripts/sprint3/a_grade/testar.py

S3A_DIR aponta para outra pasta de dados (usado por plantar_erros.py). As ancoras sao
totais publicados pelo IBGE, escritos aqui de proposito, e nao lidos dos resultados.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from pathlib import Path

import geopandas as gpd
import h3
import numpy as np
import pandas as pd
import pytest
import shapely
from pyproj import Geod

RAIZ = Path(__file__).resolve().parents[3]
D = Path(os.environ.get("S3A_DIR", RAIZ / "data" / "sprint3" / "a_grade"))
DOC = RAIZ / "docs" / "data" / "GRADE_H3.md"
INS = D / "raw" / "insumos"
POP, POP60, POP70, POP80, POP04 = 2_428_708, 365_976, 163_662, 54_683, 138_704  # SIDRA 4714 e 9514, Censo 2022
AREA_IBGE_KM2 = 312.353
tem_bruto = pytest.mark.skipif(not INS.exists(), reason="brutos ausentes: rode coletar.py e preparar.py")


@pytest.fixture(scope="module")
def x():
    return pd.read_parquet(D / "exposicao_h3_r9.parquet")


@pytest.fixture(scope="module")
def g9():
    return gpd.read_parquet(D / "grade_h3_r9.parquet")


@pytest.mark.parametrize("res,centro,toca", [(8, 356, 419), (9, 2479, 2661), (10, 17376, 17868)])
def test_grade_contagem_resolucao_e_area(res, centro, toca):
    g = gpd.read_parquet(D / f"grade_h3_r{res}.parquet")
    k = g[f"h3_r{res}"]
    assert len(g) == toca and k.is_unique and int(g["centro_contido"].sum()) == centro
    assert all(h3.is_valid_cell(c) and h3.get_resolution(c) == res for c in k)
    assert g["area_municipio_m2"].sum() / 1e6 == pytest.approx(AREA_IBGE_KM2, abs=0.01)
    assert (g["area_municipio_m2"] <= g["area_m2"] * 1.000001).all()
    geod = Geod(ellps="GRS80")
    for c, a in list(zip(k, g["area_m2"]))[::97]:
        viz = [(o, la) for la, o in h3.cell_to_boundary(c)]
        assert abs(geod.polygon_area_perimeter(*zip(*viz))[0]) == pytest.approx(a, rel=1e-5)


def test_grade_bairros_fracoes():
    r = pd.read_parquet(D / "rel_h3_bairro.parquet")
    assert np.allclose(r.groupby(["res", "h3"])["frac"].sum(), 1, atol=1e-4)
    assert r["bairro_id"].nunique() == 121 and r["ser"].nunique() == 12
    # area de cada bairro refeita pela soma dos pedacos
    b = pd.read_csv(RAIZ / "data/sprint2/canonico/dim_bairro.csv", dtype={"bairro_id": str})
    b = b[b["is_current"]].set_index("bairro_id")["area_m2"]
    for res in (8, 9, 10):
        s = r[r["res"] == res].groupby("bairro_id")["area_utm_m2"].sum()
        assert ((s / b - 1).abs() < 0.02).all(), res  # limite Ipece e IBGE diferem na borda
    assert r[r["res"] == 9].groupby("h3")["ser"].nunique().max() >= 3


@pytest.mark.parametrize("res", [8, 9, 10])
def test_grade_csv_igual_ao_parquet(res):
    g = pd.DataFrame(gpd.read_parquet(D / f"grade_h3_r{res}.parquet").drop(columns="geometry"))
    c = pd.read_csv(D / f"grade_h3_r{res}.csv", dtype={f"h3_r{res}": str, "bairro_id": str})
    assert list(c.columns) == list(g.columns) and len(c) == len(g)
    for col in g:
        if pd.api.types.is_numeric_dtype(g[col]) and not pd.api.types.is_bool_dtype(g[col]):
            assert np.allclose(c[col].astype(float), g[col].astype(float), equal_nan=True, atol=1e-6), col
        else:
            assert (c[col].fillna("").astype(str) == g[col].fillna("").astype(str)).all(), col


def test_chave_e_mesma_grade(x, g9):
    assert x["h3_r9"].map(type).eq(str).all() and x["h3_r9"].is_unique
    m = x.merge(g9, on="h3_r9", suffixes=("", "_g"), validate="1:1")
    assert len(m) == len(x) == 2661
    for c in ("area_m2", "bairro_id", "centro_contido", "h3_pai"):
        assert (m[c].fillna("") == m[c + "_g"].fillna("")).all(), c


def test_csv_igual_ao_parquet(x):
    c = pd.read_csv(D / "exposicao_h3_r9.csv", dtype={"h3_r9": str, "bairro_id": str})
    assert list(c.columns) == list(x.columns) and len(c) == len(x)
    for col in x.select_dtypes("number"):
        assert np.allclose(c[col].astype(float), x[col].astype(float), equal_nan=True, atol=1e-6), col
    assert (c["h3_r9"] == x["h3_r9"]).all()


@pytest.mark.parametrize("col,total", [("pop_dasimetrica", POP), ("pop_rateio_area", POP), ("pop_rateio_bairro", POP),
                                       ("idosos_60", POP60), ("idosos_70", POP70), ("idosos_80", POP80), ("criancas_0_4", POP04)])
def test_conserva_total_publicado(x, col, total):
    assert x[col].sum() == pytest.approx(total, abs=0.5)


def test_coerencia_entre_colunas(x):
    e = 1e-3
    assert (x["idosos_80"] <= x["idosos_70"] + e).all()
    assert (x["idosos_70"] <= x["idosos_60"] + e).all()
    assert (x["idosos_60"] + x["criancas_0_4"] <= x["pop_dasimetrica"] + e).all()
    assert (x["pop_sens_min"] <= x["pop_dasimetrica"] + e).all() and (x["pop_dasimetrica"] <= x["pop_sens_max"] + e).all()
    pct = [c for c in x if c.startswith("pct_")]
    assert x[pct].min().min() >= 0 and x[pct].max().max() <= 100
    assert np.allclose(x["densidade_hab_km2"], x["pop_dasimetrica"] / x["area_municipio_m2"] * 1e6, atol=0.06, rtol=1e-3)
    ok = ~x["amostra_pequena"]
    assert (x["amostra_pequena"] == (x["domicilios_ocupados"] < 10)).all()
    assert x.loc[~ok, pct + ["renda_resp_media"]].isna().all().all()
    assert np.allclose(x.loc[ok, "pct_idosos_60"], (x["idosos_60"] / x["pop_dasimetrica"] * 100)[ok], atol=0.02)
    assert np.allclose(x.loc[ok, "pct_idosos_80"], (x["idosos_80"] / x["pop_dasimetrica"] * 100)[ok], atol=0.02)
    assert np.allclose(x.loc[ok, "pct_criancas_0_4"], (x["criancas_0_4"] / x["pop_dasimetrica"] * 100)[ok], atol=0.02)


def test_populacao_segue_enderecos(x):
    vazio = x["enderecos_residenciais"] == 0
    assert (x.loc[vazio, "pop_dasimetrica"] <= x.loc[vazio, "populacao_sem_endereco"] + 1e-3).all()
    assert x["populacao_sem_endereco"].sum() <= 0.01 * POP
    r = lambda c: np.corrcoef(x["enderecos_residenciais"], x[c])[0, 1]
    assert r("pop_dasimetrica") > 0.95 and r("pop_dasimetrica") > r("pop_rateio_area") > r("pop_rateio_bairro")


def test_indicadores_batem_com_o_municipio(x):
    """Medias municipais publicadas: renda 3.084,07; sem arvore 974.085 de 2.419.456 declarados."""
    k = x[~x["amostra_pequena"]]
    pond = lambda c, p: float((k[c] * k[p]).sum() / k.loc[k[c].notna(), p].sum())
    assert pond("renda_resp_media", "domicilios_ocupados") == pytest.approx(3084.07, rel=0.01)
    assert pond("pct_moradores_sem_arvore", "pop_dasimetrica") == pytest.approx(974_085 / 2_419_456 * 100, abs=0.3)
    assert x["moradores_sem_arvore"].sum() == pytest.approx(974_085, rel=0.001)
    assert 95 < pond("pct_agua_encanada_dentro", "domicilios_ocupados") <= 100
    assert k["renda_resp_media"].between(500, 40_000).all()


def test_dicionario_cobre_todas_as_colunas(x):
    doc = set(re.findall(r"`([a-z0-9_]+)`", DOC.read_text("utf-8")))
    falta = [c for c in x.columns if c not in doc]
    assert not falta, falta


def test_sem_dado_individual(x, g9):
    proibido = re.compile(r"lograd|endereco_|cep|latitude|longitude|numero_end|nome_mor|cpf", re.I)
    for t in (x, g9, pd.read_parquet(D / "rel_h3_bairro.parquet")):
        assert not [c for c in t.columns if proibido.search(c)]
    assert not [c for c in x if "indice" in c or "score" in c]  # sem indice composto


def test_validacoes_gravadas():
    p, v = (json.loads((D / f).read_text("utf-8")) for f in ("piloto_ser7.json", "validacao_cidade.json"))
    assert p["aprovado"] and all(v["aprovado_por_criterio"].values())
    assert v["resultado"]["populacao"] == POP


@tem_bruto
def test_manifesto_confere_com_os_brutos():
    man = json.loads((D / "manifesto_coleta.json").read_text("utf-8"))["coletas"]
    for e in man:
        assert {"url", "coletado_em_utc", "bytes", "sha256", "licenca"} <= set(e)
        assert hashlib.sha256((D / e["arquivo"]).read_bytes()).hexdigest() == e.get("extrato_sha256", e["sha256"]), e["id"]
        assert e["bytes"] <= 50 * 1024 * 1024 or e["bruto_guardado"] is False


def idades_por_setor(s: pd.DataFrame) -> dict[str, pd.Series]:
    """Regra do sigilo escrita de novo, direto da descricao em GRADE_H3.md."""
    alvo = {"V01031": POP04, "V01040": POP60 - POP70, "V01041": POP70, "V00656": POP80}
    inteiro = s["V01006"].isna()
    out = {}
    for c, total in alvo.items():
        v = s[c].copy()
        isolado = v.isna() & ~inteiro
        v[inteiro] = s.loc[inteiro, "V0001"] * total / POP
        cada = (total - v.sum()) / isolado.sum()
        assert 1 <= cada <= 2, c  # X isolado esconde 1 ou 2 pessoas
        v[isolado] = cada
        out[c] = v
    assert (out["V00656"] <= out["V01041"] + 1e-9).all()
    assert (out["V01031"] + out["V01040"] + out["V01041"] <= s["V0001"] + 1e-9).all()
    return out


@pytest.fixture(scope="module")
def refeito(g9):
    """Refaz o rateio por outro caminho (STRtree e tabelas cruzadas, sem overlay nem sjoin),
    a partir dos setores, para todas as colunas estimadas e todos os hexagonos."""
    s = pd.read_parquet(INS / "setor.parquet").set_index("id")
    geo = gpd.read_parquet(INS / "setor_geo.parquet").set_index("id").loc[s.index]
    e = pd.read_parquet(INS / "enderecos.parquet")
    assert len(e) == 1_193_529 and s["V0001"].sum() == POP
    e = e[(e["COD_ESPECIE"] == 1) & e["NV_GEO_COORD"].isin([1, 2, 3])]
    ip, iz = shapely.STRtree(geo.geometry.to_numpy()).query(
        shapely.points(e["LONGITUDE"].to_numpy(), e["LATITUDE"].to_numpy()), predicate="within")
    o = np.argsort(ip, kind="stable")
    ip, iz = ip[o], iz[o]
    assert len(np.unique(ip)) == len(ip)
    lat, lon, nv = (e[c].to_numpy()[ip] for c in ("LATITUDE", "LONGITUDE", "NV_GEO_COORD"))
    hexs = pd.Index(g9["h3_r9"])

    # area de cada setor em cada hexagono
    zs, hs = geo.to_crs(31984).geometry.to_numpy(), g9.to_crs(31984).geometry.to_numpy()
    i, j = shapely.STRtree(hs).query(zs, predicate="intersects")
    A = pd.DataFrame({"z": i, "h": j, "a": shapely.area(shapely.intersection(zs[i], hs[j]))})
    A["w"] = A["a"] / A.groupby("z")["a"].transform("sum")

    def pesos(z, celulas):
        k = pd.DataFrame({"z": z, "h": hexs.get_indexer(celulas)})
        k = k.groupby(["z", "h"]).size().rename("n").reset_index()
        k["w"] = k["n"] / k.groupby("z")["n"].transform("sum")
        return pd.concat([k[["z", "h", "w"]], A.loc[~A["z"].isin(k["z"]), ["z", "h", "w"]]])

    def soma(w, valor):
        v = np.nan_to_num(np.asarray(valor, dtype=float))
        return np.bincount(w["h"], weights=w["w"].to_numpy() * v[w["z"].to_numpy()], minlength=len(hexs) + 0)[: len(hexs)]

    cel = np.array([h3.latlng_to_cell(a, b, 9) for a, b in zip(lat, lon)])
    w = pesos(iz, cel)
    id_ = idades_por_setor(s)
    R = lambda v: soma(w, v)
    pop, dom = R(s["V0001"]), R(s["V0007"])
    dppo = s["V00001"]
    arv = s[["V05230", "V05231", "V05232", "V05233"]].sum(axis=1, min_count=4)
    q = {"pop_dasimetrica": pop, "domicilios_ocupados": dom, "idosos_60": R(id_["V01040"] + id_["V01041"]), "idosos_70": R(id_["V01041"]),
         "idosos_80": R(id_["V00656"]), "criancas_0_4": R(id_["V01031"]), "moradores_sem_arvore": R(s["V05230"]),
         "domicilios_sem_agua_encanada_dentro": R(dppo - s["V00199"]), "pop_rateio_area": soma(A, s["V0001"]),
         "enderecos_residenciais": np.bincount(hexs.get_indexer(cel), minlength=len(hexs))}
    bairro = s["CD_BAIRRO"]
    az = A.groupby("z")["a"].sum()
    dens_b = (s["V0001"].groupby(bairro).sum() / pd.Series(az.to_numpy(), index=s.index[az.index]).groupby(bairro).sum())
    q["pop_rateio_bairro"] = np.bincount(A["h"], weights=A["a"].to_numpy() * bairro.map(dens_b).to_numpy()[A["z"]], minlength=len(hexs))
    tem = set(iz)
    b = A[~A["z"].isin(tem)]
    q["populacao_sem_endereco"] = soma(b, s["V0001"])
    with np.errstate(divide="ignore", invalid="ignore"):
        for c in ("idosos_60", "idosos_80", "criancas_0_4"):
            q["pct_" + c] = q[c] / pop * 100
        q["renda_resp_media"] = R(s["V06004"] * s["V06001"]) / R(s["V06001"].where(s["V06004"].notna()))
        q["pct_agua_encanada_dentro"] = R(s["V00199"]) / R(dppo.where(s["V00199"].notna())) * 100
        q["pct_agua_rede_geral"] = R(s["V00111"]) / R(dppo.where(s["V00111"].notna())) * 100
        q["pct_moradores_sem_arvore"] = R(s["V05230"]) / R(arv) * 100
        for nome, tem_dado in (("idosos_60", s["V01040"].notna() & s["V01041"].notna()), ("idosos_80", s["V00656"].notna()),
                               ("criancas_0_4", s["V01031"].notna()), ("renda", s["V06004"].notna()), ("arvore", arv.notna())):
            q["cobertura_" + nome] = R(s["V0001"].where(tem_dado)) / pop
    # sensibilidade: base, so nivel 1 e tres ruidos de 20 m com as sementes documentadas
    var = [pop, soma(pesos(iz[nv == 1], cel[nv == 1]), s["V0001"])]
    for k in range(3):
        g = np.random.default_rng(20261229 + k)
        la = lat + g.normal(0, 20, len(lat)) / 110_600
        lo = lon + g.normal(0, 20, len(lon)) / (111_320 * np.cos(np.radians(3.8)))
        wk = pesos(iz, np.array([h3.latlng_to_cell(a, b, 9) for a, b in zip(la, lo)]))
        var.append(soma(wk[wk["h"] >= 0], s["V0001"]))
    q["pop_sens_min"], q["pop_sens_max"] = np.min(var, axis=0), np.max(var, axis=0)
    return pd.DataFrame(q, index=hexs)


ESTIMADAS = ["enderecos_residenciais", "pop_dasimetrica", "pop_rateio_area", "pop_rateio_bairro", "pop_sens_min", "pop_sens_max",
             "populacao_sem_endereco", "idosos_60", "idosos_70", "idosos_80", "criancas_0_4", "domicilios_ocupados", "moradores_sem_arvore",
             "domicilios_sem_agua_encanada_dentro", "pct_idosos_60", "pct_idosos_80", "pct_criancas_0_4", "renda_resp_media",
             "pct_agua_encanada_dentro", "pct_agua_rede_geral", "pct_moradores_sem_arvore", "cobertura_idosos_60", "cobertura_idosos_80",
             "cobertura_criancas_0_4", "cobertura_renda", "cobertura_arvore"]


@tem_bruto
@pytest.mark.parametrize("col", ESTIMADAS)
def test_recalculo_independente(x, refeito, col):
    a, b = x.set_index("h3_r9")[col].astype(float), refeito[col].astype(float)
    if col.startswith("pct_") or col == "renda_resp_media":
        b = b.where(refeito["domicilios_ocupados"] >= 10)
    tol = 0.0051 if col.startswith("pct_") or col == "renda_resp_media" else 0.001
    b = b.reindex(a.index)
    assert (a.isna() == b.isna()).all()  # vale tambem para cobertura_*: vazio so onde nao ha populacao
    m = a.notna() & b.notna()
    assert np.allclose(a[m], b[m], atol=tol, rtol=1e-6)


def test_toda_coluna_numerica_tem_recalculo_ou_grade(x, g9):
    livres = set(x.columns) - set(ESTIMADAS) - set(g9.columns) - {"densidade_hab_km2", "amostra_pequena"}
    assert not livres, livres


# --- visao publica ---------------------------------------------------------------------------
SUB = {"idosos_60": "pct_idosos_60", "idosos_80": "pct_idosos_80", "criancas_0_4": "pct_criancas_0_4",
       "moradores_sem_arvore": "pct_moradores_sem_arvore", "domicilios_sem_agua_encanada_dentro": "pct_agua_encanada_dentro"}


@pytest.fixture(scope="module")
def pub():
    return pd.read_parquet(D / "exposicao_h3_r9_publica.parquet")


def test_publica_formato_e_paridade(x, pub):
    c = pd.read_csv(D / "exposicao_h3_r9_publica.csv", dtype={"h3_r9": str, "bairro_id": str})
    assert list(c.columns) == list(pub.columns) and (c["h3_r9"] == pub["h3_r9"]).all() and (pub["h3_r9"] == x["h3_r9"]).all()
    for col in pub.columns:
        if pd.api.types.is_numeric_dtype(pub[col]) and col != "centro_contido":
            assert np.allclose(c[col].astype(float), pub[col].astype("float64"), equal_nan=True, atol=1e-6), col
        else:
            assert (c[col].fillna("").astype(str) == pub[col].fillna("").astype(str)).all(), col
    for col in ["enderecos_residenciais", "pop_dasimetrica", "domicilios_ocupados", *SUB]:
        assert str(pub[col].dtype) == "Int64", col
    # nada que so exista para uso interno
    assert not {"idosos_70", "pop_sens_min", "pop_sens_max", "pop_rateio_area", "pop_rateio_bairro", "ser_frac",
                "populacao_sem_endereco", "cobertura_idosos_80"} & set(pub.columns)
    doc = set(re.findall(r"`([a-z0-9_]+)`", DOC.read_text("utf-8")))
    assert not [c for c in pub.columns if c not in doc]


def test_publica_suprime_toda_celula_pequena(x, pub):
    hab = (x["pop_dasimetrica"] > 0) | (x["enderecos_residenciais"] > 0)
    dev = hab & ((x["domicilios_ocupados"] < 10) | x["enderecos_residenciais"].between(1, 9))
    assert (pub.loc[dev, "publicacao"] == "suprimido").all()
    valores = ["enderecos_residenciais", "pop_dasimetrica", "domicilios_ocupados", *SUB, *SUB.values(), "pct_agua_rede_geral",
               "renda_resp_media", "densidade_hab_km2"]
    assert pub.loc[pub["publicacao"] == "suprimido", valores].isna().all().all()
    vis = pub["publicacao"] == "publicado"
    assert pub.loc[vis, "domicilios_ocupados"].min() >= 10
    for c in SUB:
        assert not (pub.loc[vis, c] < 5).any(), c
        assert (pub.loc[vis & pub[c].isna(), c + "_marca"] != "").all()
        m = pub[c].notna()
        assert (pub.loc[m, c].astype(float) - x.loc[m, c]).abs().max() <= 0.5 + 1e-6, c
    d = (pub["idosos_60"] - pub["idosos_80"])[vis].dropna()
    assert (d >= 5).all()


def test_publica_nao_reconstroi_por_divisao(pub):
    """Onde a contagem some, a taxa some junto; onde o total some, a densidade tambem."""
    for c, taxa in SUB.items():
        assert pub.loc[pub[c].isna(), taxa].isna().all(), c
    s = pub["pop_dasimetrica"].isna()
    assert pub.loc[s, "densidade_hab_km2"].isna().all()
    # os dois lados de agua e arvore: nem o grupo nem o resto dele pode ficar abaixo de 5
    pub = pub[pub["publicacao"] == "publicado"]
    dom, pop = pub["domicilios_ocupados"].astype("float64"), pub["pop_dasimetrica"].astype("float64")
    rede = pub["pct_agua_rede_geral"] / 100
    assert (dom * rede).min() >= 5 and (dom * (1 - rede)).min() >= 5
    for total, c, outro in ((dom, "domicilios_sem_agua_encanada_dentro", pub["pct_agua_encanada_dentro"] / 100),
                            (pop, "moradores_sem_arvore", 1 - pub["pct_moradores_sem_arvore"] / 100)):
        n = pub[c].astype("float64")
        assert (total - n).min() >= 5, c          # total menos contagem
        assert (total * outro).min() >= 5, c      # total vezes taxa
        assert (n / (1 - outro) - n).min() >= 5, c  # contagem dividida pela taxa, menos a contagem


def test_publica_valores_iguais_aos_da_interna(x, pub):
    """Toda coluna numerica visivel e a interna arredondada, na mesma linha; SER e a do bairro."""
    casas = {c: 1 for c in pub if c.startswith("pct_")}
    casas |= dict.fromkeys(["enderecos_residenciais", "pop_dasimetrica", "domicilios_ocupados", *SUB, "renda_resp_media", "densidade_hab_km2"], 0)
    fixas = ["centro_contido", "area_m2", "area_municipio_m2", "frac_municipio", "bairro_id", "bairro_nome", "bairro_id_frac", "h3_pai"]
    marcas = [c + "_marca" for c in SUB]
    assert set(pub.columns) == {"h3_r9", "ser", "publicacao", *casas, *fixas, *marcas}  # coluna nova exige regra nova
    for c, n in casas.items():
        m = pub[c].notna()
        assert m.sum() > 400, c
        assert np.allclose(pub.loc[m, c].astype("float64"), x.loc[m, c].astype("float64").round(n), atol=1e-9), c
    for c in fixas:
        assert (pub[c] == x[c]).all(), c
    r = pd.read_parquet(D / "rel_h3_bairro.parquet")[["bairro_id", "ser"]].drop_duplicates()
    assert r["bairro_id"].is_unique
    assert (pub["ser"].astype(int) == pub["bairro_id"].map(r.set_index("bairro_id")["ser"])).all()
    # so some o que tem motivo: linha publicada sempre traz os totais, a renda e a densidade
    vis = pub["publicacao"] == "publicado"
    assert pub.loc[vis, ["enderecos_residenciais", "pop_dasimetrica", "domicilios_ocupados", "renda_resp_media", "densidade_hab_km2"]].notna().all().all()
    for c in SUB:
        assert (pub.loc[vis, c + "_marca"].eq("") == pub.loc[vis, c].notna()).all(), c


@pytest.mark.parametrize("col", ["pop_dasimetrica", "domicilios_ocupados", "enderecos_residenciais", *SUB])
def test_publica_nao_reconstroi_por_subtracao(pub, col):
    """Supoe que alguem conheca a soma exata de cada bairro, de cada SER e do municipio.
    Resolve o sistema por eliminacao, sem usar o codigo de publica.py."""
    from fractions import Fraction
    oc = pub[pub[col].isna()]
    # celulas do mesmo bairro e SER entram iguais no sistema: duas ou mais nao se separam
    n = oc.groupby(["bairro_id", "ser"]).size()
    tipos = list(n.index)
    eq = [[Fraction(1)] * len(tipos)]
    eq += [[Fraction(int(t[k] == v)) for t in tipos] for k in (0, 1) for v in sorted({t[k] for t in tipos})]
    lin = 0
    for c in range(len(tipos)):
        piv = next((r for r in range(lin, len(eq)) if eq[r][c]), None)
        if piv is None:
            continue
        eq[lin], eq[piv] = eq[piv], eq[lin]
        d = eq[lin][c]
        eq[lin] = [v / d for v in eq[lin]]
        for r in range(len(eq)):
            if r != lin and eq[r][c]:
                f = eq[r][c]
                eq[r] = [a - f * b for a, b in zip(eq[r], eq[lin])]
        lin += 1
    for r in eq[:lin]:
        nz = [t for t, v in zip(tipos, r) if v]
        assert not (len(nz) == 1 and n[nz[0]] == 1), nz


@pytest.fixture(scope="module")
def val():
    return json.loads((D / "validacao_cidade.json").read_text("utf-8"))


def test_json_bate_com_as_tabelas(x, pub, val):
    """Refaz os agregados de validacao_cidade.json a partir das tabelas por hexagono."""
    R, k = val["retrato"], x[~x["amostra_pequena"]]
    mil, cem = (lambda v: round(v / 1000) * 1000), (lambda v: round(v / 100) * 100)
    for c in (45, 50, 55):
        z, j = k[k["pct_moradores_sem_arvore"] >= c], R["sensibilidade_maioria_sem_arvore"][f"corte_{c}pct"]
        assert abs(j["hexagonos"] - len(z)) <= 1  # taxa arredondada a 2 casas na tabela
        assert abs(j["populacao"] - z["pop_dasimetrica"].sum()) <= 1500 and abs(j["idosos_60"] - z["idosos_60"].sum()) <= 200
    # faixas de renda, por um caminho proprio: ordena, acumula e corta em quintos da populacao
    z = k.dropna(subset=["renda_resp_media"]).sort_values("renda_resp_media")
    f = np.minimum(np.ceil(z["pop_dasimetrica"].cumsum() / z["pop_dasimetrica"].sum() * 5), 5)
    assert len(R["faixas_de_renda_hexagonos"]) == 5
    for j in R["faixas_de_renda_hexagonos"]:
        g = z[f == j["faixa"]]
        assert j["populacao"] == mil(g["pop_dasimetrica"].sum()) and j["idosos_60"] == cem(g["idosos_60"].sum())
        for c in ("idosos_60", "idosos_80", "criancas_0_4"):
            assert j["pct_" + c] == pytest.approx(g[c].sum() / g["pop_dasimetrica"].sum() * 100, abs=0.011)
        assert (j["renda_de"], j["renda_ate"]) == (round(g["renda_resp_media"].min()), round(g["renda_resp_media"].max()))
    b, i = z[f <= 2], R["idosos_em_areas_de_renda_menor"]
    assert i["idosos_60_nas_duas_faixas_de_menor_renda"] == cem(b["idosos_60"].sum())
    assert i["idosos_80_nas_duas_faixas_de_menor_renda"] == cem(b["idosos_80"].sum())
    assert i["pct_dos_idosos_60"] == pytest.approx(b["idosos_60"].sum() / POP60 * 100, abs=0.06)
    assert i["idosos_60_nelas_e_com_maioria_sem_arvore"] == cem(b.loc[b["pct_moradores_sem_arvore"] >= 50, "idosos_60"].sum())
    # diferenca entre metodos
    p = x["pop_dasimetrica"]
    for nome, c in (("area_do_setor", "pop_rateio_area"), ("densidade_do_bairro", "pop_rateio_bairro")):
        j, dif, h = val["distorcao_populacao"][nome], x[c] - p, p >= 100
        rel = (dif / p)[h].abs()
        assert j["pessoas_realocadas_vs_dasimetrico"] == pytest.approx(dif.abs().sum() / 2, abs=1)
        assert j["pct_da_populacao"] == pytest.approx(dif.abs().sum() / 2 / POP * 100, abs=0.006)
        assert j["diferenca_relativa_mediana_pct"] == pytest.approx(rel.median() * 100, abs=0.06)
        assert j["hexagonos_com_100_ou_mais_pessoas"] == h.sum()
        assert (j["hexagonos_com_diferenca_acima_de_25pct"], j["hexagonos_com_diferenca_acima_de_50pct"]) == ((rel > .25).sum(), (rel > .5).sum())
        assert j["pessoas_postas_em_hexagono_sem_domicilio"] == pytest.approx(x.loc[(p == 0) & (x["enderecos_residenciais"] == 0), c].sum(), abs=1)
        assert (j["maior_excesso"], j["maior_falta"]) == (round(dif.max()), round(-dif.min()))
    # visao publica
    v, st = R["visao_publica"], pub["publicacao"].value_counts()
    assert (v["linhas"], v["linhas_suprimidas"], v["sem_moradores"]) == (len(pub), st["suprimido"], st["sem_moradores"])
    for c in SUB:
        m = pub[c + "_marca"].value_counts()
        assert v["subgrupos"][c] == {"menor_que_5": m.get("< 5", 0), "resto_menor_que_5": m.get("resto < 5", 0),
                                     "por_complemento": m.get("suprimido por complemento", 0)}


@tem_bruto
def test_json_bate_com_os_setores(val):
    s = pd.read_parquet(INS / "setor.parquet").set_index("id")
    w, i60 = s["V06001"].where(s["V06004"].notna()), idades_por_setor(s)
    i60 = i60["V01040"] + i60["V01041"]
    r = val["renda"]
    m = (s["V06004"] * w).sum() / w.sum()
    assert r["media_ponderada_dos_setores"] == pytest.approx(m, abs=0.006)
    assert (r["media_municipal_publicada"], r["mediana_municipal_publicada_V06006"]) == (3084.07, 1224.0)  # IBGE, municipio
    assert r["diferenca_pct"] == pytest.approx((m / 3084.07 - 1) * 100, abs=0.006)
    dois = i60[s["V06004"] <= 2 * 1212].sum()
    i = val["retrato"]["idosos_em_areas_de_renda_menor"]
    assert i["idosos_60_em_setores_com_renda_media_ate_2_salarios_minimos"] == pytest.approx(dois, abs=1)
    assert i["pct_dos_idosos_60_ate_2_salarios_minimos"] == pytest.approx(dois / POP60 * 100, abs=0.06)


def test_json_nao_isola_celula_suprimida(x, pub, val):
    """Repete o ataque R2-1: soma do JSON menos soma da visao publica, em cada corte e entre cortes.
    Alem disso, exige o arredondamento em toda soma de hexagonos."""
    R = val["retrato"]
    S = {c: R["sensibilidade_maioria_sem_arvore"][f"corte_{c}pct"] for c in (45, 50, 55)}
    for j in S.values():
        assert j["populacao"] % 1000 == 0 and j["idosos_60"] % 100 == 0
    assert R["populacao_neles"] % 1000 == 0 and R["idosos_60_neles"] % 100 == 0 and R["criancas_0_4_neles"] % 100 == 0
    assert all(j["populacao"] % 1000 == 0 and j["idosos_60"] % 100 == 0 for j in R["faixas_de_renda_hexagonos"])
    i = R["idosos_em_areas_de_renda_menor"]
    assert all(i[c] % 100 == 0 for c in i if c.startswith("idosos_") and "setores" not in c)
    assert R["visao_publica"]["moradores_nas_linhas_suprimidas"] % 1000 == 0
    oculto = pub["publicacao"] == "suprimido"
    taxa = x["pct_moradores_sem_arvore"]
    for a, b in ((45, 50), (50, 55), (45, 55), (45, 101), (50, 101), (55, 101)):
        cel = x[oculto & (taxa >= a) & (taxa < b)]
        if len(cel) == 1:  # a unica celula tem de ser menor que a incerteza do arredondamento
            assert cel["pop_dasimetrica"].iloc[0] < 500 and cel["idosos_60"].iloc[0] < 50


def test_textos_sem_hexagono_suprimido(pub):
    """Nenhum JSON da pasta nem os textos desta frente citam o codigo de um hexagono suprimido."""
    sup = set(pub.loc[pub["publicacao"] == "suprimido", "h3_r9"])
    textos = [*D.glob("*.json"), DOC, RAIZ / "reports/004-grade-e-exposicao.md", RAIZ / "reports/facts/propostas/S3A.md"]
    for t in textos:
        achados = set(re.findall(r"\b89[0-9a-f]{13}\b", t.read_text("utf-8"))) & sup
        assert not achados, (t.name, achados)


def test_tabela_interna_fora_do_git():
    ig = (D / ".gitignore").read_text("utf-8").split()
    assert {"/exposicao_h3_r9.parquet", "/exposicao_h3_r9.csv"} <= set(ig)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(pytest.main([__file__, "-q", "-p", "no:cacheprovider", "--tb=line", *sys.argv[1:]]))

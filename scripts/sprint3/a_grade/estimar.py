# /// script
# requires-python = ">=3.11"
# dependencies = ["geopandas==1.1.3", "pandas==2.3.3", "pyarrow==25.0.1", "shapely==2.2.0", "pyogrio==0.13.0", "pyproj==3.8.0", "h3==4.5.1", "numpy==2.4.6"]
# ///
"""Populacao e vulnerabilidade ao calor por hexagono H3 res 9 (Censo 2022).

    uv run scripts/sprint3/a_grade/estimar.py --piloto   # so a SER 7; grava piloto.json
    uv run scripts/sprint3/a_grade/estimar.py            # cidade; exige piloto aprovado

Metodo dasimetrico: a populacao de cada setor vai para os hexagonos na proporcao dos
enderecos de domicilio particular (especie 1, NV_GEO_COORD 1 a 3) que caem dentro do setor.
Setor habitado sem nenhum endereco usa a area. Comparacao: rateio por area do setor e
rateio pela densidade media do bairro.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import sys
import zipfile
from pathlib import Path

import geopandas as gpd
import h3
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from publica import publicar  # noqa: E402
from preparar import BASE, INS, RAIZ_CANON, fonte  # noqa: E402

PILOTO = "RA-VII"
SALARIO_MINIMO_2022 = 1212.0
SEMENTE = 20261229
# Criterios da piloto. Nao ha pre-registro verificavel: nenhum commit guarda estes limiares
# antes da execucao, e a correlacao da cidade (0,97) ja tinha sido vista.
CRIT = {
    "residuo_max_pessoas": 0.5,         # conservacao do total
    "r_min_enderecos_x_domicilios": 0.95,   # enderecos no poligono x domicilios do Censo (V0003)
    "razao_max_erro_endereco_sobre_area": 0.70,  # teste cego: erro do endereco / erro da area
    "pop_max_sem_endereco": 0.01,       # populacao que cai no plano B (area)
    "realocacao_max_ruido_20m": 0.05,   # estabilidade com ruido de 20 m nas coordenadas
}
IDADES = {"60": ["V01040", "V01041"], "70": ["V01041"], "80": ["V00656"], "0_4": ["V01031"]}


def sidra_idades() -> dict[str, int]:
    """Totais municipais publicados (SIDRA 9514), usados para calibrar as celulas com sigilo."""
    d = json.loads(fonte("sidra_idade").read_text("utf-8"))
    v = {}
    for r in d[0]["resultados"]:
        cat = next(c["categoria"] for c in r["classificacoes"] if c["id"] == "287")
        v[next(iter(cat.values()))] = int(r["series"][0]["serie"]["2022"])
    s = lambda *n: sum(v[x] for x in n)
    q80 = ["80 a 84 anos", "85 a 89 anos", "90 a 94 anos", "95 a 99 anos", "100 anos ou mais"]
    return {"V01031": v["0 a 4 anos"], "V01040": s("60 a 64 anos", "65 a 69 anos"),
            "V01041": s("70 a 74 anos", "75 a 79 anos", *q80), "V00656": s(*q80), "total": v["Total"]}


FAIXAS = ("V01031", "V01040", "V01041", "V00656")  # 0 a 4, 60 a 69, 70+, 80+ (nesta ordem: 80+ depende de 70+)


def repartir(falta: float, piso: pd.Series, teto: pd.Series) -> pd.Series:
    """Divide 'falta' por igual, respeitando piso e teto de cada setor."""
    if not piso.sum() - 1e-9 <= falta <= teto.sum() + 1e-9:
        raise ValueError(f"nao ha solucao: faltam {falta}, limites {piso.sum()} a {teto.sum()}")
    lo, hi = 0.0, float(teto.max())
    for _ in range(100):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if np.clip(m, piso, teto).sum() < falta else (lo, m)
    return pd.Series(np.clip(hi, piso, teto), index=piso.index)


def calibrar(s: pd.DataFrame, alvo: dict[str, int]) -> dict:
    """Preenche as celulas de idade com 'X', em duas etapas, e conserva o total municipal.

    1. Setor inteiro oculto (26, ate 17 moradores): V0001 vezes a estrutura etaria municipal.
    2. 'X' isolado: o que ainda falta, por igual, entre 1 e 2 pessoas. O teto de 80+ e o 70+ do setor.
    """
    inteiro = s["V01006"].isna() & (s["V0001"] > 0)
    rel = {"setores_inteiros_ocultos": int(inteiro.sum()), "populacao_neles": int(s.loc[inteiro, "V0001"].sum())}
    for c in FAIXAS:
        isolado = s[c].isna() & s["V01006"].notna()
        falta = float(alvo[c] - s[c].sum())
        cheio = s.loc[inteiro, "V0001"] * alvo[c] / alvo["total"]
        teto = pd.Series(2.0, index=s.index[isolado])
        if c == "V00656":
            teto = np.minimum(teto, s.loc[isolado, "V01041"])
        parte = repartir(falta - cheio.sum(), pd.Series(1.0, index=teto.index), teto)
        rel[c] = {"publicado": int(s[c].sum()), "total_municipal": alvo[c], "ocultos": int(falta),
                  "setores_com_X": int(isolado.sum() + inteiro.sum()), "X_isolados": int(isolado.sum()),
                  "imputado_nos_inteiros": round(float(cheio.sum()), 3), "media_por_X_isolado": round(float(parte.mean()), 3)}
        s[c + "_pub"] = s[c]
        s[c] = s[c].fillna(0).add(cheio, fill_value=0).add(parte, fill_value=0)
    e = 1e-9
    assert (s["V00656"] <= s["V01041"] + e).all(), "80+ maior que 70+"
    assert (s["V01031"] + s["V01040"] + s["V01041"] <= s["V0001"] + e).all(), "idades maiores que a populacao"
    return rel


def sensibilidade_sigilo(s: pd.DataFrame, w: pd.DataFrame, alvo: dict[str, int]) -> dict:
    """Compara a calibracao com a da primeira versao (tudo por igual) e com X = 0."""
    out = {}
    for nome, c in (("idosos_60", ["V01040", "V01041"]), ("idosos_70", ["V01041"]), ("idosos_80", ["V00656"]), ("criancas_0_4", ["V01031"])):
        t = s[["id"]].assign(atual=s[c].sum(axis=1), igual=0.0, zero=s[[i + "_pub" for i in c]].fillna(0).sum(axis=1))
        for i in c:
            x = s[i + "_pub"].isna() & (s["V0001"] > 0)
            t["igual"] += s[i + "_pub"].fillna(0) + x * (alvo[i] - s[i + "_pub"].sum()) / x.sum()
        r = ratear(w, t, ["atual", "igual", "zero"])
        out[nome] = {"pessoas_realocadas_vs_versao_anterior": round(realocado(r["atual"], r["igual"]), 1),
                     "maior_mudanca_em_um_hexagono_vs_versao_anterior": round(float((r["atual"] - r["igual"]).abs().max()), 2),
                     "maior_diferenca_em_um_hexagono_vs_X_igual_a_zero": round(float((r["atual"] - r["zero"]).abs().max()), 2)}
    return out


def carregar():
    s = pd.read_parquet(INS / "setor.parquet")
    d = pd.read_csv(RAIZ_CANON / "dim_setor_censitario.csv", dtype=str).set_index("setor_id")
    s["ser_ra"] = s["id"].map(d["regional_id"])
    assert s["ser_ra"].notna().all()
    alvo = sidra_idades()
    assert alvo["total"] == s["V0001"].sum() == 2428708
    sig = calibrar(s, alvo)
    sig["_alvo"] = alvo
    geo = gpd.read_parquet(INS / "setor_geo.parquet").merge(s[["id", "CD_BAIRRO", "ser_ra"]], on="id", validate="1:1")
    e = pd.read_parquet(INS / "enderecos.parquet")
    e = e[(e["COD_ESPECIE"] == 1) & (e["NV_GEO_COORD"] <= 3)].reset_index(drop=True)
    p = gpd.GeoDataFrame(e[["NV_GEO_COORD"]], geometry=gpd.points_from_xy(e["LONGITUDE"], e["LATITUDE"]), crs=4674)
    j = gpd.sjoin(p, geo[["id", "geometry"]], predicate="within", how="left")
    j = j[~j.index.duplicated()]
    e["id"] = j["id"]
    fora = int(e["id"].isna().sum())
    e = e.dropna(subset=["id"]).reset_index(drop=True)
    e["h3"] = [h3.latlng_to_cell(a, o, 9) for a, o in zip(e["LATITUDE"], e["LONGITUDE"])]
    grade = gpd.read_parquet(BASE / "grade_h3_r9.parquet").rename(columns={"h3_r9": "h3"})
    return s, sig, geo, e, fora, grade


def pesos_area(geo: gpd.GeoDataFrame, grade: gpd.GeoDataFrame, chave: str = "id") -> pd.DataFrame:
    """Parcela da area de cada zona em cada hexagono; soma 1 por zona."""
    o = gpd.overlay(geo[[chave, "geometry"]].to_crs(31984), grade[["h3", "geometry"]].to_crs(31984),
                    how="intersection", keep_geom_type=True)
    o["w"] = o.geometry.area
    w = o.groupby([chave, "h3"], as_index=False)["w"].sum()
    w["w"] /= w.groupby(chave)["w"].transform("sum")
    return w


def pesos_endereco(e: pd.DataFrame, reserva: pd.DataFrame, ids: pd.Series) -> tuple[pd.DataFrame, set[str]]:
    """Parcela dos enderecos de cada setor em cada hexagono; sem endereco, usa a area."""
    w = e.groupby(["id", "h3"], as_index=False).size().rename(columns={"size": "w"})
    w["w"] = w["w"] / w.groupby("id")["w"].transform("sum")
    faltam = set(ids) - set(w["id"])
    return pd.concat([w, reserva[reserva["id"].isin(faltam)]], ignore_index=True), faltam


def ratear(w: pd.DataFrame, s: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    m = w.merge(s[["id", *cols]], on="id", how="inner")
    for c in cols:
        m[c] = m[c] * m["w"]
    return m.groupby("h3")[cols].sum(min_count=1)


def realocado(a: pd.Series, b: pd.Series) -> float:
    """Pessoas que mudam de lugar entre dois rateios: metade da soma das diferencas."""
    a, b = a.align(b, fill_value=0)
    return float((a - b).abs().sum() / 2)


def teste_cego(s, geo, e, zona: pd.Series) -> dict:
    """Junta setores em zonas maiores, reparte a populacao da zona de volta aos setores e
    compara com a populacao real de cada setor, que o metodo nao usa."""
    t = s[["id", "V0001"]].assign(z=zona.values, n=s["id"].map(e.groupby("id").size()).fillna(0).values,
                                 a=s["id"].map(geo.to_crs(31984).set_index("id").geometry.area).values)
    P = t.groupby("z")["V0001"].transform("sum")
    n, a = t.groupby("z")["n"].transform("sum"), t.groupby("z")["a"].transform("sum")
    pa = P * t["a"] / a
    pe = np.where(n > 0, P * t["n"] / n.where(n > 0, 1), pa)
    err = lambda x: float(np.abs(x - t["V0001"]).sum() / 2 / t["V0001"].sum())
    return {"zonas": int(t["z"].nunique()), "setores": len(t), "erro_area": round(err(pa), 4),
            "erro_endereco": round(err(pe), 4), "razao": round(err(pe) / err(pa), 4)}


def ruido(e: pd.DataFrame, metros: float, semente: int) -> pd.DataFrame:
    r = np.random.default_rng(semente)
    lat = e["LATITUDE"] + r.normal(0, metros, len(e)) / 110_600
    lon = e["LONGITUDE"] + r.normal(0, metros, len(e)) / (111_320 * np.cos(np.radians(3.8)))
    return pd.DataFrame({"id": e["id"], "h3": [h3.latlng_to_cell(a, o, 9) for a, o in zip(lat, lon)]})


def avaliar(s, geo, e, grade) -> tuple[dict, dict]:
    """Roda os rateios e as validacoes sobre os setores recebidos."""
    w_area = pesos_area(geo, grade)
    w_end, faltam = pesos_endereco(e, w_area, s["id"])
    pop = float(s["V0001"].sum())
    dasi, area = ratear(w_end, s, ["V0001"])["V0001"], ratear(w_area, s, ["V0001"])["V0001"]
    n = s["id"].map(e.groupby("id").size()).fillna(0)
    ruidos = [ratear(pesos_endereco(ruido(e, 20, SEMENTE + k), w_area, s["id"])[0], s, ["V0001"])["V0001"] for k in range(3)]
    nv1 = ratear(pesos_endereco(e[e["NV_GEO_COORD"] == 1], w_area, s["id"])[0], s, ["V0001"])["V0001"]
    nv12 = ratear(pesos_endereco(e[e["NV_GEO_COORD"] <= 2], w_area, s["id"])[0], s, ["V0001"])["V0001"]
    centros = geo.set_index("id").geometry.representative_point()
    z8 = s["id"].map({i: h3.latlng_to_cell(p.y, p.x, 8) for i, p in centros.items()})
    maior = w_end.groupby("id")["w"].max()
    v = {
        "populacao": int(pop), "setores": len(s), "hexagonos_com_populacao": int((dasi > 0).sum()),
        "residuo_dasimetrico": round(dasi.sum() - pop, 6), "residuo_area": round(area.sum() - pop, 6),
        "enderecos_usados": len(e), "domicilios_censo_V0003": int(s["V0003"].sum()),
        "r_enderecos_x_domicilios": round(float(np.corrcoef(n, s["V0003"])[0, 1]), 4),
        "enderecos_em_setor_vizinho_pct": round(float((n - s["V0003"]).abs().sum() / 2 / s["V0003"].sum() * 100), 2),
        "setores_habitados_sem_endereco": int(((n == 0) & (s["V0001"] > 0)).sum()),
        "populacao_sem_endereco": int(s.loc[n == 0, "V0001"].sum()),
        "populacao_em_setor_todo_dentro_de_um_hexagono_pct": round(float(s.loc[s["id"].map(maior).ge(0.99).values, "V0001"].sum() / pop * 100), 2),
        "teste_cego_bairro_para_setor": teste_cego(s, geo, e, s["CD_BAIRRO"]),
        "teste_cego_h3r8_para_setor": teste_cego(s, geo, e, z8),
        "realocacao_area_x_dasimetrico_pct": round(realocado(area, dasi) / pop * 100, 2),
        "realocacao_ruido_20m_pct": round(float(np.mean([realocado(r, dasi) for r in ruidos])) / pop * 100, 2),
        "realocacao_nv1_a_2_pct": round(realocado(nv12, dasi) / pop * 100, 2),
        "realocacao_so_nv1_pct": round(realocado(nv1, dasi) / pop * 100, 2),
    }
    return v, {"w_area": w_area, "w_end": w_end, "dasi": dasi, "area": area, "nv1": nv1, "ruidos": ruidos, "faltam": faltam}


def julgar(v: dict) -> dict:
    return {
        "conserva_o_total": abs(v["residuo_dasimetrico"]) < CRIT["residuo_max_pessoas"] and abs(v["residuo_area"]) < CRIT["residuo_max_pessoas"],
        "endereco_acompanha_o_censo": v["r_enderecos_x_domicilios"] >= CRIT["r_min_enderecos_x_domicilios"],
        "teste_cego_bairro": v["teste_cego_bairro_para_setor"]["razao"] <= CRIT["razao_max_erro_endereco_sobre_area"],
        "teste_cego_h3r8": v["teste_cego_h3r8_para_setor"]["razao"] <= CRIT["razao_max_erro_endereco_sobre_area"],
        "pouca_populacao_sem_endereco": v["populacao_sem_endereco"] / v["populacao"] <= CRIT["pop_max_sem_endereco"],
        "estavel_com_ruido_20m": v["realocacao_ruido_20m_pct"] / 100 <= CRIT["realocacao_max_ruido_20m"],
    }


def gravar(nome: str, d: dict) -> None:
    (BASE / nome).write_text(json.dumps(d, ensure_ascii=False, indent=2, default=lambda o: o.item()) + "\n", "utf-8")


def renda_municipal_publicada() -> tuple[float, float]:
    z = zipfile.ZipFile(fonte("municipio_renda"))
    f = io.TextIOWrapper(z.open(next(n for n in z.namelist() if n.lower().endswith(".csv"))), "latin-1", newline="")
    r = csv.DictReader(f, delimiter=";")
    return next((float(x["V06004"].replace(",", ".")), float(x["V06006"].replace(",", "."))) for x in r if x["CD_MUN"] == "2304400")


def distorcao(x: pd.DataFrame, pop: float) -> dict:
    """Quanto cada atalho muda o retrato, em relacao ao dasimetrico."""
    d, out = x["pop_dasimetrica"], {}
    for nome, c in (("area_do_setor", "pop_rateio_area"), ("densidade_do_bairro", "pop_rateio_bairro")):
        dif = x[c] - d
        hab = d >= 100
        erel = (dif[hab] / d[hab]).abs()
        out[nome] = {
            "pessoas_realocadas_vs_dasimetrico": round(realocado(x[c], d)), "pct_da_populacao": round(realocado(x[c], d) / pop * 100, 2),
            "diferenca_relativa_mediana_pct": round(float(erel.median() * 100), 1),
            "hexagonos_com_100_ou_mais_pessoas": int(hab.sum()),
            "hexagonos_com_diferenca_acima_de_25pct": int((erel > .25).sum()), "hexagonos_com_diferenca_acima_de_50pct": int((erel > .5).sum()),
            "pessoas_postas_em_hexagono_sem_domicilio": round(float(x.loc[(x["enderecos_residenciais"] == 0) & (d == 0), c].sum())),
            "hexagonos_sem_domicilio_que_ganham_populacao": int(((x["enderecos_residenciais"] == 0) & (d == 0) & (x[c] >= 1)).sum()),
            "maior_excesso": round(float(dif.max())), "maior_falta": round(float(-dif.min()))}
    return out


def por_nome_de_bairro(x: pd.DataFrame, s: pd.DataFrame) -> dict:
    """Diferenca de dar a cada hexagono o indicador medio do bairro que o nomeia."""
    b = s.groupby("CD_BAIRRO")
    ok = s["V06004"].notna()
    med = pd.DataFrame({
        "pct_idosos_60": b[["V01040", "V01041"]].sum().sum(axis=1) / b["V0001"].sum() * 100,
        "pct_criancas_0_4": b["V01031"].sum() / b["V0001"].sum() * 100,
        "pct_moradores_sem_arvore": b["V05230"].sum() / b[["V05230", "V05231", "V05232", "V05233"]].sum().sum(axis=1) * 100,
        "renda_resp_media": (s["V06004"] * s["V06001"]).groupby(s["CD_BAIRRO"]).sum() / s["V06001"].where(ok).groupby(s["CD_BAIRRO"]).sum()})
    out = {}
    for c in med:
        v = x["bairro_id"].map(med[c])
        m = x[c].notna() & v.notna()
        p, dif = x.loc[m, "pop_dasimetrica"], (v - x[c])[m].abs()
        if c == "renda_resp_media":
            dif = dif / x.loc[m, c] * 100
        out[c] = {"unidade": "% da renda do hexagono" if c.startswith("renda") else "pontos percentuais",
                  "diferenca_absoluta_media_ponderada_pela_populacao": round(float((dif * p).sum() / p.sum()), 2),
                  "p90": round(float(dif.quantile(.9)), 2), "hexagonos": int(m.sum())}
    return out


# Somas da tabela interna que vao para JSON versionado saem arredondadas: pessoas em milhar,
# idosos e criancas em centena. Exatas, permitiam isolar celulas suprimidas (AUDIT_S3A_R2, R2-1).
MIL, CEM = 1000, 100


def arred(v: float, unidade: int) -> int:
    return int(round(float(v) / unidade) * unidade)


def por_faixa_de_renda(t: pd.DataFrame, renda: str, p: str, i60: str, i80: str, c04: str, sem: pd.Series, decl: pd.Series,
                       un_p: int = 1, un_i: int = 1) -> list[dict]:
    """Cinco faixas com populacao parecida, da menor para a maior renda media do responsavel."""
    q = t.assign(sem=sem, decl=decl).dropna(subset=[renda]).sort_values(renda)
    f = np.ceil(q[p].cumsum() / q[p].sum() * 5).clip(1, 5).astype(int)
    pct = lambda g, a, b: round(float(g[a].sum() / g[b].sum() * 100), 2)
    return [{"faixa": int(k), "renda_de": round(float(g[renda].min())), "renda_ate": round(float(g[renda].max())), "_corte": float(g[renda].max()),
             "populacao": arred(g[p].sum(), un_p), "idosos_60": arred(g[i60].sum(), un_i), "pct_idosos_60": pct(g, i60, p),
             "pct_idosos_80": pct(g, i80, p), "pct_criancas_0_4": pct(g, c04, p), "pct_sem_arvore": pct(g, "sem", "decl")}
            for k, g in q.groupby(f)]


def cidade(s, sig, geo, e, fora, grade) -> None:
    v, r = avaliar(s, geo, e, grade)
    crit = julgar(v)
    pop = float(s["V0001"].sum())
    x = grade.drop(columns="geometry").set_index("h3")
    n = e.groupby("h3").size()
    x["enderecos_residenciais"] = n.reindex(x.index).fillna(0).astype(int)
    x["pop_dasimetrica"], x["pop_rateio_area"] = r["dasi"], r["area"]
    # densidade media do bairro aplicada a area (bairros do IBGE = uniao dos setores)
    gb = geo[["CD_BAIRRO", "geometry"]].dissolve("CD_BAIRRO").reset_index()
    wb = pesos_area(gb, grade, "CD_BAIRRO").rename(columns={"CD_BAIRRO": "id"})
    sb = s.groupby("CD_BAIRRO", as_index=False)["V0001"].sum().rename(columns={"CD_BAIRRO": "id"})
    x["pop_rateio_bairro"] = ratear(wb, sb, ["V0001"])["V0001"]
    var = pd.concat([r["dasi"], r["nv1"], *r["ruidos"]], axis=1).reindex(x.index).fillna(0)
    x["pop_sens_min"], x["pop_sens_max"] = var.min(axis=1), var.max(axis=1)

    # contagens por setor que serao repartidas com o mesmo peso
    t = s[["id", "V0001", "V0007", "V01031", "V01041", "V00656"]].copy()
    t["i60"] = s["V01040"] + s["V01041"]
    t["dppo_agua"] = s["V00001"].where(s["V00199"].notna())
    t["agua_dentro"] = s["V00199"]
    t["dppo_rede"] = s["V00001"].where(s["V00111"].notna())
    t["agua_rede"] = s["V00111"]
    t["arv_decl"] = s[["V05230", "V05231", "V05232", "V05233"]].sum(axis=1, min_count=4)
    t["arv_sem"] = s["V05230"]
    t["resp"] = s["V06001"].where(s["V06004"].notna())
    t["renda"] = s["V06004"] * s["V06001"]
    t["pop_pub_80"] = s["V0001"].where(s["V00656_pub"].notna())
    t["pop_pub_60"] = s["V0001"].where(s["V01040_pub"].notna() & s["V01041_pub"].notna())
    t["pop_pub_04"] = s["V0001"].where(s["V01031_pub"].notna())
    t["pop_arv"] = s["V0001"].where(t["arv_decl"].notna())
    t["pop_renda"] = s["V0001"].where(t["resp"].notna())
    cols = [c for c in t.columns if c != "id"]
    q = ratear(r["w_end"], t, cols).reindex(x.index)
    alvo = sig.pop("_alvo")
    x["populacao_sem_endereco"] = ratear(r["w_end"][r["w_end"]["id"].isin(r["faltam"])], t, ["V0001"])["V0001"].reindex(x.index).fillna(0)
    x["idosos_60"], x["idosos_70"], x["idosos_80"], x["criancas_0_4"] = q["i60"], q["V01041"], q["V00656"], q["V01031"]
    x["domicilios_ocupados"] = q["V0007"]
    x["moradores_sem_arvore"] = q["arv_sem"]
    x["domicilios_sem_agua_encanada_dentro"] = q["dppo_agua"] - q["agua_dentro"]
    cont = ["pop_dasimetrica", "pop_rateio_area", "pop_rateio_bairro", "idosos_60", "idosos_70", "idosos_80", "criancas_0_4",
            "domicilios_ocupados", "moradores_sem_arvore", "domicilios_sem_agua_encanada_dentro"]
    x[cont] = x[cont].fillna(0)
    x["densidade_hab_km2"] = x["pop_dasimetrica"] / (x["area_municipio_m2"] / 1e6)
    x["amostra_pequena"] = x["domicilios_ocupados"] < 10
    ok = ~x["amostra_pequena"]
    P = q["V0001"]
    x["pct_idosos_60"] = (q["i60"] / P * 100).where(ok)
    x["pct_idosos_80"] = (q["V00656"] / P * 100).where(ok)
    x["pct_criancas_0_4"] = (q["V01031"] / P * 100).where(ok)
    x["renda_resp_media"] = (q["renda"] / q["resp"]).where(ok)
    x["pct_agua_encanada_dentro"] = (q["agua_dentro"] / q["dppo_agua"] * 100).where(ok)
    x["pct_agua_rede_geral"] = (q["agua_rede"] / q["dppo_rede"] * 100).where(ok)
    x["pct_moradores_sem_arvore"] = (q["arv_sem"] / q["arv_decl"] * 100).where(ok)
    for nome, c in (("idosos_60", "pop_pub_60"), ("idosos_80", "pop_pub_80"), ("criancas_0_4", "pop_pub_04"),
                    ("renda", "pop_renda"), ("arvore", "pop_arv")):
        x["cobertura_" + nome] = (q[c].fillna(0) / P).clip(upper=1)

    nomes = {"60+": ("idosos_60", ["V01040", "V01041"]), "70+": ("idosos_70", ["V01041"]),
             "80+": ("idosos_80", ["V00656"]), "0 a 4": ("criancas_0_4", ["V01031"])}
    resid = {k: {"soma_hexagonos": round(float(x[c].sum()), 3), "total_sidra": sum(sig[i]["total_municipal"] for i in vs)}
             for k, (c, vs) in nomes.items()}
    arv = float(q["arv_sem"].sum() / q["arv_decl"].sum() * 100)
    dens = x.sort_values("densidade_hab_km2", ascending=False)
    acum = dens["pop_dasimetrica"].cumsum() / pop
    hab = x[ok]
    sem = hab["pct_moradores_sem_arvore"] >= 50
    ambos = {
        "arredondamento": "somas de hexagonos: pessoas em milhar; idosos e criancas em centena; faixas por hexagono com 1 casa",
        "hexagonos_com_populacao": int((x["pop_dasimetrica"] >= 1).sum()), "hexagonos_sem_domicilio": int((x["enderecos_residenciais"] == 0).sum()),
        "hexagonos_que_somam_metade_da_populacao": int((acum < .5).sum() + 1),
        "area_km2_dessa_metade": round(float(dens["area_municipio_m2"].iloc[: int((acum < .5).sum() + 1)].sum() / 1e6), 2),
        "hexagonos_com_maioria_sem_arvore": int(sem.sum()), "populacao_neles": arred(hab.loc[sem, "pop_dasimetrica"].sum(), MIL),
        "idosos_60_neles": arred(hab.loc[sem, "idosos_60"].sum(), CEM), "criancas_0_4_neles": arred(hab.loc[sem, "criancas_0_4"].sum(), CEM),
        "pct_sem_arvore_municipio_calculado": round(arv, 3),
        "faixas_ponderadas_pela_populacao": {}}
    for c in ("pct_idosos_60", "pct_idosos_80", "pct_criancas_0_4", "renda_resp_media", "pct_moradores_sem_arvore", "pct_agua_encanada_dentro", "densidade_hab_km2"):
        z = hab[[c, "pop_dasimetrica"]].dropna().sort_values(c)
        k = z["pop_dasimetrica"].cumsum() / z["pop_dasimetrica"].sum()
        ambos["faixas_ponderadas_pela_populacao"][c] = {f"p{int(a*100)}": round(float(z[c][k >= a].iloc[0]), 1 if c.startswith("pct_") else None) for a in (.1, .5, .9)}
    ran = lambda c: hab[c].rank()
    ambos["correlacao_de_ordem_renda_x"] = {c: round(float(np.corrcoef(ran("renda_resp_media")[hab[c].notna()], ran(c)[hab[c].notna()])[0, 1]), 2)
                                           for c in ("pct_idosos_60", "pct_criancas_0_4", "densidade_hab_km2", "pct_moradores_sem_arvore")}

    # sensibilidade dos numeros de manchete: corte de 45% e 55%, e outros pesos
    ambos["sensibilidade_maioria_sem_arvore"] = {
        f"corte_{c}pct": {"hexagonos": int((hab["pct_moradores_sem_arvore"] >= c).sum()),
                          "populacao": arred(hab.loc[hab["pct_moradores_sem_arvore"] >= c, "pop_dasimetrica"].sum(), MIL),
                          "idosos_60": arred(hab.loc[hab["pct_moradores_sem_arvore"] >= c, "idosos_60"].sum(), CEM)} for c in (45, 50, 55)}
    ambos["sensibilidade_metade_da_populacao"] = {}
    for nome, serie in (("enderecos_nv1_a_3", r["dasi"]), ("so_nv1", r["nv1"]), ("area_do_setor", r["area"])):
        z = pd.DataFrame({"p": serie.reindex(x.index).fillna(0), "a": x["area_municipio_m2"]})
        z = z.assign(d=z["p"] / z["a"]).sort_values("d", ascending=False)
        k = int((z["p"].cumsum() < pop / 2).sum() + 1)
        ambos["sensibilidade_metade_da_populacao"][nome] = {"hexagonos": k, "area_km2": round(float(z["a"].iloc[:k].sum() / 1e6), 2)}
    ambos["faixas_de_renda_hexagonos"] = por_faixa_de_renda(x, "renda_resp_media", "pop_dasimetrica", "idosos_60", "idosos_80",
                                                            "criancas_0_4", q["arv_sem"], q["arv_decl"], MIL, CEM)
    ambos["faixas_de_renda_setores_sem_rateio"] = por_faixa_de_renda(s.assign(i60=t["i60"]), "V06004", "V0001", "i60", "V00656",
                                                                     "V01031", t["arv_sem"], t["arv_decl"])
    ambos["faixas_de_mediana_da_renda_setores_sem_rateio"] = por_faixa_de_renda(s.assign(i60=t["i60"]), "V06006", "V0001", "i60", "V00656",
                                                                               "V01031", t["arv_sem"], t["arv_decl"])
    baixa = hab["renda_resp_media"] <= ambos["faixas_de_renda_hexagonos"][1]["_corte"]
    dois_sm = s["V06004"] <= 2 * SALARIO_MINIMO_2022
    ambos["idosos_em_areas_de_renda_menor"] = {
        "unidade": "idosos que moram em areas de renda menor; a renda e do lugar, nao da pessoa",
        "idosos_60_nas_duas_faixas_de_menor_renda": arred(hab.loc[baixa, "idosos_60"].sum(), CEM),
        "pct_dos_idosos_60": round(float(hab.loc[baixa, "idosos_60"].sum() / x["idosos_60"].sum() * 100), 1),
        "idosos_80_nas_duas_faixas_de_menor_renda": arred(hab.loc[baixa, "idosos_80"].sum(), CEM),
        "idosos_60_nelas_e_com_maioria_sem_arvore": arred(hab.loc[baixa & sem, "idosos_60"].sum(), CEM),
        "idosos_60_em_setores_com_renda_media_ate_2_salarios_minimos": round(float(t.loc[dois_sm, "i60"].sum())),
        "pct_dos_idosos_60_ate_2_salarios_minimos": round(float(t.loc[dois_sm, "i60"].sum() / t["i60"].sum() * 100), 1)}
    for f in ("faixas_de_renda_hexagonos", "faixas_de_renda_setores_sem_rateio", "faixas_de_mediana_da_renda_setores_sem_rateio"):
        for d in ambos[f]:
            del d["_corte"]
    e3 = 1e-3
    ambos["hexagonos_com_idades_incoerentes"] = int(((x["idosos_80"] > x["idosos_70"] + e3) | (x["idosos_70"] > x["idosos_60"] + e3)
                                                     | (x["idosos_60"] + x["criancas_0_4"] > x["pop_dasimetrica"] + e3)).sum())
    dist = distorcao(x, pop)
    nome_b = por_nome_de_bairro(x, s)
    x = x.reset_index().rename(columns={"h3": "h3_r9"})
    dec = {"densidade_hab_km2": 1, "renda_resp_media": 2, **{c: 2 for c in x if c.startswith("pct_")}, **{c: 4 for c in x if c.startswith("cobertura_")},
           **{c: 4 for c in [*cont, "pop_sens_min", "pop_sens_max", "populacao_sem_endereco"]}}
    x = x.round(dec)
    x.to_parquet(BASE / "exposicao_h3_r9.parquet", index=False)
    x.to_csv(BASE / "exposicao_h3_r9.csv", index=False, encoding="utf-8", lineterminator="\n")
    ambos["visao_publica"] = publicar(x)
    renda_c = float((s["V06004"] * s["V06001"]).sum() / s.loc[s["V06004"].notna(), "V06001"].sum())
    renda_p, mediana_p = renda_municipal_publicada()
    gravar("validacao_cidade.json", {
        "criterios": CRIT, "resultado": v, "aprovado_por_criterio": crit, "enderecos_fora_de_todo_setor": fora,
        "sigilo_idades": sig, "sensibilidade_do_sigilo": sensibilidade_sigilo(s, r["w_end"], alvo), "residuo_idades": resid,
        "renda": {"media_ponderada_dos_setores": round(renda_c, 2), "media_municipal_publicada": renda_p, "mediana_municipal_publicada_V06006": mediana_p,
                  "diferenca_pct": round((renda_c / renda_p - 1) * 100, 2)},
        "distorcao_populacao": dist, "distorcao_por_nome_de_bairro": nome_b, "retrato": ambos})
    if not all(crit.values()):
        raise SystemExit(f"cidade reprovada: {crit}")


def main() -> int:
    a = argparse.ArgumentParser()
    a.add_argument("--piloto", action="store_true")
    a = a.parse_args()
    s, sig, geo, e, fora, grade = carregar()
    if a.piloto:
        ids = set(s.loc[s["ser_ra"] == PILOTO, "id"])
        v, _ = avaliar(s[s["id"].isin(ids)].reset_index(drop=True), geo[geo["id"].isin(ids)], e[e["id"].isin(ids)].reset_index(drop=True), grade)
        c = julgar(v)
        gravar("piloto_ser7.json", {"regional": "SER 7 (RA-VII)", "criterios": CRIT, "resultado": v, "aprovado_por_criterio": c, "aprovado": all(c.values())})
        print((BASE / "piloto_ser7.json").read_text("utf-8"))
        return 0 if all(c.values()) else 1
    p = BASE / "piloto_ser7.json"
    if not p.exists() or not json.loads(p.read_text("utf-8"))["aprovado"]:
        raise SystemExit("rode --piloto antes; a cidade so sai com a piloto aprovada")
    cidade(s, sig, geo, e, fora, grade)
    print((BASE / "validacao_cidade.json").read_text("utf-8"))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())

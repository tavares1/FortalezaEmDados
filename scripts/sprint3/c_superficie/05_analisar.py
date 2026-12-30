# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy==2.6.0", "pandas==3.1.2", "pyarrow==25.0.1", "scipy==1.18.1", "h3==4.5.1"]
# ///
"""Composicao por hexagono, associacoes com cobertura do solo, contraste entre lugares e comparacao de anos.

    uv run scripts/sprint3/c_superficie/05_analisar.py

Tudo aqui descreve diferencas ENTRE LUGARES. Nenhum numero preve o que aconteceria ao plantar ou construir.
Saidas: lst_h3_r9.parquet/.csv, cenas_por_mes_ano.csv, cenas_usadas.csv, resultados.json
"""
import json
import sys
import warnings
from pathlib import Path

import h3
import numpy as np
import pandas as pd
from scipy import stats

BASE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3] / "data" / "sprint3" / "c_superficie"
MESES = (7, 12)        # segundo semestre: periodo menos chuvoso, onde ha cenas em numero suficiente
FRAC_CENA = 0.50       # parte minima do municipio com pixel valido na cena
MIN_OBS = 5            # abaixo disso o hexagono fica sinalizado e fora das associacoes
BLOCO_KM = 5.0         # o indice de Moran dos residuos so zera perto de 5 km
REPS = 1000
CORTES_MAPA = [-20, -6, -4, -2, -0.5, 0.5, 1, 1.5, 20]
SEMENTE = 20261229
np.seterr(all="ignore")
warnings.simplefilter("ignore", RuntimeWarning)


def sorteio(k: int = 0):
    return np.random.default_rng(SEMENTE + k)  # cada conta tem sorteio proprio: mudar uma nao muda as outras


cenas = pd.read_csv(BASE / "cenas.csv")
obs = pd.read_parquet(BASE / "observacoes_h3_cena.parquet")
cam = pd.read_parquet(BASE / "camadas_h3_r9.parquet")
cenas["ano"], cenas["mes"] = cenas["data"].str[:4].astype(int), cenas["data"].str[5:7].astype(int)
cenas["suspeita_nuvem"] = cenas["suspeita_nuvem"].astype(bool)
cenas["valida"] = (cenas["frac_valida"].fillna(0) >= FRAC_CENA) & ~cenas["suspeita_nuvem"]
cenas["na_estacao"] = cenas["mes"].between(*MESES)
R: dict = {"leia": "Associacoes entre lugares, em uma regressao observacional. Nao sao efeito causal nem previsao de plantio ou obra. "
                   "Temperatura de superficie por volta das 9h45, nao temperatura do ar.",
           "parametros": {"meses": MESES, "fracao_minima_cena": FRAC_CENA, "min_obs": MIN_OBS, "bloco_km": BLOCO_KM, "reamostragens": REPS, "faixas_do_mapa_C": CORTES_MAPA}}

tab = cenas.pivot_table(index="ano", columns="mes", values="valida", aggfunc="sum").reindex(columns=range(1, 13)).fillna(0).astype(int)
lid = cenas.pivot_table(index="ano", columns="mes", values="valida", aggfunc="size").reindex(columns=range(1, 13)).fillna(0).astype(int)
pd.concat({"validas": tab, "passagens": lid}).rename_axis(["contagem", "ano"]).to_csv(BASE / "cenas_por_mes_ano.csv")
recusadas = cenas[(cenas["frac_valida"].fillna(0) >= FRAC_CENA) & cenas["suspeita_nuvem"]]
R["cenas"] = {"passagens": len(cenas), "com_40pct_sem_nuvem": int(cenas["frac_valida"].notna().sum()), "validas": int(cenas["valida"].sum()),
              "recusadas_por_suspeita_de_nuvem": recusadas["data"].tolist(), "p05_mais_alto_das_recusadas_C": round(float(recusadas["lst_p05_C"].max()), 1),
              "p05_mais_baixo_das_validas_C": round(float(cenas.loc[cenas["valida"], "lst_p05_C"].min()), 1),
              "validas_na_estacao": int((cenas["valida"] & cenas["na_estacao"]).sum()),
              "validas_por_mes": tab.sum().to_dict(), "validas_por_ano": tab.sum(axis=1).to_dict()}


def matriz(ids, tabela=None, colunas=("dif_cidade_C", "lst_C", "ndvi_landsat")) -> list[np.ndarray]:
    o = obs if tabela is None else tabela
    o = o[o["id"].isin(ids)]
    return [o.pivot(index="h3_r9", columns="id", values=v).reindex(index=cam["h3_r9"], columns=list(ids)).to_numpy(float) for v in colunas]


sel = cenas[cenas["valida"] & cenas["na_estacao"]].reset_index(drop=True)
D, L, N = matriz(sel["id"])
g0 = sorteio()
boot = np.stack([np.nanmedian(D[:, g0.integers(0, D.shape[1], D.shape[1])], axis=1) for _ in range(REPS)])
q = lambda a, p, eixo=0: np.nanpercentile(a, p, axis=eixo)
outras = pd.read_parquet(BASE / "observacoes_outras_mascaras.parquet")


def variante(nome: str) -> tuple[np.ndarray, np.ndarray, int]:
    """Mapa com outra mascara. A cena precisa ter metade do municipio valida COM ESSA mascara."""
    ids = cenas[(cenas[f"frac_valida_{nome}"].fillna(0) >= FRAC_CENA) & ~cenas["suspeita_nuvem"] & cenas["na_estacao"]]["id"]
    M = matriz(ids, outras[outras["variante"] == nome], ("dif_cidade_C",))[0]
    return np.nanmedian(M, axis=1), np.isfinite(M).sum(axis=1), len(ids)


V = {k: variante(k) for k in ("corte_5K", "sem_corte", "sem_agua", "sem_agua_nem_nuvem_media")}
t = cam.copy()
t["n_observacoes"] = np.isfinite(D).sum(axis=1)
t["lst_mediana_C"] = np.nanmedian(L, axis=1)
t["dif_cidade_C"] = np.nanmedian(D, axis=1)
t["dif_ic95_inf_C"], t["dif_ic95_sup_C"] = q(boot, 2.5), q(boot, 97.5)
t["dif_iqr_entre_cenas_C"] = q(D, 75, 1) - q(D, 25, 1)
t["dif_sem_pixels_de_agua_C"] = V["sem_agua"][0]
t["st_qa_mediana_K"] = obs[obs["id"].isin(sel["id"])].groupby("h3_r9")["st_qa_K"].median().reindex(t["h3_r9"]).to_numpy()
t["ndvi_landsat"] = np.nanmedian(N, axis=1)
t["poucas_observacoes"] = t["n_observacoes"] < MIN_OBS
t["tem_agua"] = t["frac_agua"] > 0.05
t["emissividade_baixa"] = t["emissividade"] < 0.94
t["primeira_cena"], t["ultima_cena"] = sel["data"].min(), sel["data"].max()
ordem = ["h3_r9", "n_observacoes", "lst_mediana_C", "dif_cidade_C", "dif_ic95_inf_C", "dif_ic95_sup_C", "dif_iqr_entre_cenas_C", "st_qa_mediana_K",
         "poucas_observacoes", "tem_agua", "dif_sem_pixels_de_agua_C", "emissividade", "emissividade_baixa", "dif_3_cenas_C", "dif_3_cenas_emissividade_unica_C",
         "n_pixels", "frac_arvore", "frac_mangue", "frac_construido", "frac_agua", "frac_herbacea_arbusto", "frac_solo_exposto",
         "ndvi_landsat", "ndvi_s2", "dist_mar_km", "altitude_m", "primeira_cena", "ultima_cena"]
t = t[ordem].sort_values("h3_r9").reset_index(drop=True)
num = t.select_dtypes("number").columns.difference(["n_observacoes", "n_pixels"])
t[num] = t[num].astype(float).round(4)
t.to_parquet(BASE / "lst_h3_r9.parquet", index=False)
t.to_csv(BASE / "lst_h3_r9.csv", index=False)
celulas = cam["h3_r9"].tolist()
t = t.set_index("h3_r9").loc[celulas].reset_index()  # mesma ordem das matrizes
bom = (~t["poucas_observacoes"]).to_numpy()
base = t["dif_cidade_C"].to_numpy()
larg = t["dif_ic95_sup_C"] - t["dif_ic95_inf_C"]
R["cobertura"] = {"hexagonos": len(t), "sem_observacao": int((t["n_observacoes"] == 0).sum()), "poucas_observacoes": int((~bom).sum()),
                  "observacoes_por_hexagono": q(t["n_observacoes"], [0, 5, 50, 95, 100]).tolist(), "largura_ic95_mediana_C": round(float(larg[bom].median()), 2),
                  "st_qa_mediana_K": round(float(t["st_qa_mediana_K"].median()), 1)}
R["distribuicao"] = {"lst_mediana_das_cenas_C": q(sel["lst_mediana_cidade_C"], [0, 25, 50, 75, 100]).round(2).tolist(),
                     "dif_p05_p50_p95_C": q(base[bom], [5, 50, 95]).round(2).tolist(), "hora_utc": [sel["datetime_utc"].str[11:19].min(), sel["datetime_utc"].str[11:19].max()]}

# --- o hexagono mais quente e o peso da emissividade nele
i = int(np.argmax(base))
s2 = np.argsort(base)[-2]
R["hexagono_mais_quente"] = {"h3_r9": t.loc[i, "h3_r9"], "dif_cidade_C": round(base[i], 2), "ic95_C": [round(t.loc[i, "dif_ic95_inf_C"], 2), round(t.loc[i, "dif_ic95_sup_C"], 2)],
                             "observacoes": int(t.loc[i, "n_observacoes"]), "emissividade_no_calculo": round(t.loc[i, "emissividade"], 3),
                             "emissividade_mediana_da_cidade": round(float(t["emissividade"].median()), 3), "dif_3_cenas_C": round(t.loc[i, "dif_3_cenas_C"], 2),
                             "dif_3_cenas_emissividade_unica_C": round(t.loc[i, "dif_3_cenas_emissividade_unica_C"], 2), "segundo_mais_quente_C": round(base[s2], 2),
                             "hexagonos_com_emissividade_abaixo_de_0,94": int(t["emissividade_baixa"].sum())}


# --- sensibilidade do mapa
def comparar(x: np.ndarray) -> dict:
    m = np.isfinite(x) & np.isfinite(base) & bom
    if m.sum() < 50:
        return {"hexagonos": int(m.sum())}
    d = np.abs(x[m] - base[m])
    return {"correlacao": round(float(np.corrcoef(x[m], base[m])[0, 1]), 4), "dif_abs_mediana_C": round(float(np.median(d)), 3), "dif_abs_p95_C": round(float(np.percentile(d, 95)), 3),
            "dif_abs_max_C": round(float(d.max()), 2), "hexagonos": int(m.sum()), "mudam_de_faixa_no_mapa": int((np.digitize(x[m], CORTES_MAPA) != np.digitize(base[m], CORTES_MAPA)).sum())}


def polir(A: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Separa nivel do hexagono e nivel da cena: corrige o vies de ver so parte da cidade."""
    h, c = np.zeros(A.shape[0]), np.zeros(A.shape[1])
    for _ in range(30):
        c = np.nanmedian(A - h[:, None], axis=0)
        h = np.nanmedian(A - c[None, :], axis=1)
        h -= np.nanmedian(h)
    return h, c


hp, cp = polir(L)
S = {"nivel_da_cena_removido": comparar(hp)}
for f in (0.3, 0.7):
    ids = cenas[(cenas["frac_valida"].fillna(0) >= f) & ~cenas["suspeita_nuvem"] & cenas["na_estacao"]]["id"]
    S[f"cena_com_{int(f * 100)}pct_ou_mais"] = comparar(np.nanmedian(matriz(ids)[0], axis=1)) | {"cenas": len(ids)}
PER = {"so_2013_2019": sel["ano"] <= 2019, "so_2020_2026": sel["ano"] >= 2020, "ate_2023": sel["ano"] <= 2023, "desde_2024": sel["ano"] >= 2024}
porper = {k: np.nanmedian(D[:, m.to_numpy()], axis=1) for k, m in PER.items()}
for k, m in PER.items():
    S[k] = comparar(porper[k]) | {"cenas": int(m.sum())}
for k, (x, nob, nc) in V.items():
    pouco = nob < MIN_OBS
    S[k] = comparar(np.where(pouco, np.nan, x)) | {"cenas": nc, "hexagonos_com_menos_de_5_obs": int(pouco.sum()), "destes_ate_1_km_do_mar": int((pouco & (t["dist_mar_km"] <= 1)).sum())}
R["sensibilidade_do_mapa"] = S
mud = np.abs(V["sem_agua"][0] - base)
R["pixels_mistos"] = {"hexagonos_com_mais_de_5pct_de_agua": int(t["tem_agua"].sum()), "mudam_mais_de_0,5_C_sem_agua": int((mud > 0.5).sum()), "maior_mudanca_C": round(float(np.nanmax(mud)), 2)}

# --- associacoes: camadas independentes do Landsat, em blocos espaciais
lat, lon = np.array([h3.cell_to_latlng(c) for c in celulas]).T
xk, yk = lon * 111.32 * np.cos(np.radians(3.8)), lat * 110.57


def bloco(km: float) -> np.ndarray:
    return pd.factorize(pd.Series(np.floor(xk / km).astype(int).astype(str)) + "_" + pd.Series(np.floor(yk / km).astype(int).astype(str)))[0]


for novo, col, f in (("arvore10", "frac_arvore", 10), ("construido10", "frac_construido", 10), ("agua10", "frac_agua", 10), ("solo10", "frac_solo_exposto", 10),
                     ("capim10", "frac_herbacea_arbusto", 10), ("altitude10", "altitude_m", 0.1), ("ndvi_s2_01", "ndvi_s2", 10)):
    t[novo] = t[col] * f
GEO = ["dist_mar_km", "altitude10"]
COB = ["arvore10", "construido10", "agua10"]


def ols(X, y):
    return np.linalg.lstsq(X, y, rcond=None)[0]


pos = {c: k for k, c in enumerate(celulas)}


def aneis(k: int) -> list[list[int]]:
    return [[pos[c] for c in h3.grid_ring(x, k) if c in pos] for x in celulas]


VIZ = aneis(1)


def moran(z, viz=None):
    z = z - np.nanmean(z)
    p = [(z[a], np.nanmean(z[v])) for a, v in enumerate(viz or VIZ) if v and np.isfinite(z[a]) and np.isfinite(z[v]).any()]
    a, b = np.array(p).T
    return float((a * b).mean() / (a**2).mean())


def ajustar(cols, masc, y=None, km=BLOCO_KM, completo=False) -> dict:
    y = base if y is None else y
    m = masc & np.isfinite(y) & np.isfinite(t[cols].to_numpy(float)).all(axis=1)
    X, v, g = np.column_stack([np.ones(m.sum()), t.loc[m, cols].to_numpy(float)]), y[m], pd.factorize(bloco(km)[m])[0]
    b, nb = ols(X, v), g.max() + 1
    grup = [np.flatnonzero(g == u) for u in range(nb)]
    A, B = np.stack([X[k].T @ X[k] for k in grup]), np.stack([X[k].T @ v[k] for k in grup])
    r1, r2 = sorteio(1), sorteio(2)
    bs = np.stack([ols(A[i].sum(0), B[i].sum(0)) for i in (r1.integers(0, nb, nb) for _ in range(REPS))])
    cv = []
    for _ in range(20):  # media de 20 sorteios de blocos em 10 partes
        f = (r2.permutation(nb) % 10)[g]
        p = np.empty(len(v))
        for k in range(10):
            p[f == k] = X[f == k] @ ols(X[f != k], v[f != k])
        cv.append((1 - ((v - p) ** 2).sum() / ((v - v.mean()) ** 2).sum(), np.sqrt(((v - p) ** 2).mean())))
    r = v - X @ b
    rz = np.full(len(t), np.nan)
    rz[m] = r
    s = {"n": int(m.sum()), "blocos": int(nb), "bloco_km": km, "intercepto": round(float(b[0]), 3),
         "associacoes_C": {c: [round(float(b[k + 1]), 3)] + np.percentile(bs[:, k + 1], [2.5, 97.5]).round(3).tolist() for k, c in enumerate(cols)},
         "r2_amostra": round(float(1 - (r**2).sum() / ((v - v.mean()) ** 2).sum()), 3), "r2_blocos": round(float(np.mean(cv, axis=0)[0]), 3), "erro_tipico_blocos_C": round(float(np.mean(cv, axis=0)[1]), 2),
         "moran_residuo": round(moran(rz), 3)}
    if completo:
        s["moran_residuo_por_anel"] = {str(k): round(moran(rz, aneis(k)), 3) for k in (1, 2, 3, 4, 6, 8, 10, 12, 15)}
    return s


urb = bom & (t["frac_construido"] >= 0.5).to_numpy()
longe = bom & (t["dist_mar_km"] > 1).to_numpy()
M = {"unidade": "diferenca media em C entre lugares, para +10 pontos percentuais de cobertura, +1 km do mar ou +10 m de altitude",
     "referencia": "area sem arvore, sem construcao e sem agua: capim, arbusto, lavoura, area umida e solo exposto",
     "moran_da_diferenca": round(moran(np.where(bom, base, np.nan)), 3), "correlacao_arvore_construido": round(float(np.corrcoef(t.loc[bom, "arvore10"], t.loc[bom, "construido10"])[0, 1]), 2),
     "principal": ajustar(COB + GEO, bom, completo=True), "blocos_3km": ajustar(COB + GEO, bom, km=3.0), "blocos_8km": ajustar(COB + GEO, bom, km=8.0),
     "solo_exposto_separado": ajustar(COB + ["solo10"] + GEO, bom), "referencia_arvore": ajustar(["construido10", "agua10", "solo10", "capim10"] + GEO, bom),
     "so_arvore_e_agua": ajustar(["arvore10", "agua10"], bom), "so_arvore": ajustar(["arvore10"], bom), "so_construido": ajustar(["construido10"], bom),
     "so_mar_e_altitude": ajustar(GEO, bom), "so_cidade_construida": ajustar(COB + GEO, urb), "so_cidade_construida_3km": ajustar(COB + GEO, urb, km=3.0), "a_mais_de_1_km_do_mar": ajustar(COB + GEO, longe),
     "sem_pixels_de_agua": ajustar(COB + GEO, bom, y=t["dif_sem_pixels_de_agua_C"].to_numpy()),
     "tres_cenas_emissividade_oficial": ajustar(COB + GEO, bom, y=t["dif_3_cenas_C"].to_numpy()), "tres_cenas_emissividade_unica": ajustar(COB + GEO, bom, y=t["dif_3_cenas_emissividade_unica_C"].to_numpy())}
par = np.arange(D.shape[1]) % 2 == 0
dif_par = np.nanmedian(D[:, par], axis=1)
t["ndvi_mesmas"], t["ndvi_outras"] = np.nanmedian(N[:, par], axis=1) * 10, np.nanmedian(N[:, ~par], axis=1) * 10
M["ndvi_por_0,1"] = {k: ajustar([c, "agua10"] + GEO, bom, y=dif_par) for k, c in (("landsat_mesmas_cenas", "ndvi_mesmas"), ("landsat_outras_cenas", "ndvi_outras"), ("sentinel2", "ndvi_s2_01"))}
R["associacoes"] = M

# --- contraste entre grupos de lugares
ar, co, nv, ma, ag = (t[c].to_numpy() for c in ("frac_arvore", "frac_construido", "ndvi_s2", "frac_mangue", "frac_agua"))
seca = bom & (ag < 0.05)
SV = seca & (ar < .05) & (co >= .8)
TXT_SV = "agua < 5%, arvore < 5%, construido >= 80%"


def contraste(a, filtros, y=base, b=SV, km=BLOCO_KM) -> dict:
    a, b = a & np.isfinite(y), b & np.isfinite(y)
    m = a | b
    g = bloco(km)
    X = np.column_stack([np.ones(len(t)), a.astype(float), t[GEO].to_numpy(float)])
    us = np.unique(g[m])
    grup = {u: np.flatnonzero(m & (g == u)) for u in us}
    est = lambda k: (np.median(y[k][a[k]]) - np.median(y[k][b[k]]), ols(X[k], y[k])[1])
    p, r = est(np.flatnonzero(m)), sorteio(3)
    bs = np.array([est(k) for k in (np.concatenate([grup[u] for u in r.choice(us, len(us))]) for _ in range(REPS)) if a[k].any() and b[k].any()])
    ic = np.percentile(bs, [2.5, 97.5], axis=0)
    return {"filtros": filtros, "referencia": TXT_SV, "n_grupo": int(a.sum()), "n_referencia": int(b.sum()), "blocos": len(us), "lst_mediana_grupo_C": round(float(np.median(t["lst_mediana_C"][a])), 1),
            "lst_mediana_referencia_C": round(float(np.median(t["lst_mediana_C"][b])), 1), "diferenca_C": np.round([p[0], *ic[:, 0]], 3).tolist(), "com_mar_e_altitude_C": np.round([p[1], *ic[:, 1]], 3).tolist()}


A50, U = seca & (ar >= .5), seca & (ar >= .2) & (ar < .5)
R["contraste"] = {
    "arvore_50": contraste(A50, "agua < 5%, arvore (com manguezal) >= 50%"),
    "arvore_50_sem_mangue": contraste(A50 & (ma < .05), "agua < 5%, arvore >= 50%, manguezal < 5%"),
    "arvore_20_a_50_urbano": contraste(U & (co >= .4), "agua < 5%, arvore 20% a 50%, construido >= 40%"),
    "arvore_20_a_50_sem_filtro_de_construido": contraste(U, "agua < 5%, arvore 20% a 50%"),
    "arvore_20_a_50_construido_60": contraste(U & (co >= .6), "agua < 5%, arvore 20% a 50%, construido >= 60%"),
    "arvore_40": contraste(seca & (ar >= .4), "agua < 5%, arvore >= 40%"), "arvore_70": contraste(seca & (ar >= .7), "agua < 5%, arvore >= 70%"),
    "arvore_50_so_2013_2019": contraste(A50, "como arvore_50, cenas de 2013 a 2019", y=porper["so_2013_2019"]), "arvore_50_so_2020_2026": contraste(A50, "como arvore_50, cenas de 2020 a 2026", y=porper["so_2020_2026"]),
    "arvore_50_tres_cenas_emissividade_oficial": contraste(A50, "como arvore_50, 3 cenas", y=t["dif_3_cenas_C"].to_numpy()),
    "arvore_50_tres_cenas_emissividade_unica": contraste(A50, "como arvore_50, 3 cenas, emissividade 0,97 em toda a cidade", y=t["dif_3_cenas_emissividade_unica_C"].to_numpy()),
    "arvore_50_sem_pixels_de_agua": contraste(A50, "como arvore_50, sem pixels de agua", y=t["dif_sem_pixels_de_agua_C"].to_numpy())}
R["emissividade_por_grupo"] = {"arvore_50": round(float(np.nanmedian(t["emissividade"][A50])), 3), "sem_verde": round(float(np.nanmedian(t["emissividade"][SV])), 3)}
dom = np.select([ag >= .5, ar >= .5, co >= .8, t["frac_solo_exposto"] >= .3, t["frac_herbacea_arbusto"] >= .5], ["agua", "arvore", "construido", "solo_exposto", "herbacea_arbusto"], "misto")
R["por_cobertura_predominante"] = {k: {"hexagonos": len(g), "dif_mediana_C": round(float(g.median()), 2), "p25_p75": g.quantile([.25, .75]).round(2).tolist()} for k, g in t.loc[bom, "dif_cidade_C"].groupby(dom[bom])}


# --- anos: nivel da cidade por cena, com epoca, troca de dados do USGS em 2024 e satelite no mesmo modelo
def regressao(tb: pd.DataFrame, termos: list[str]) -> dict:
    d = pd.to_datetime(tb["data"]).dt.day_of_year.to_numpy(float)
    z = (d - 240) / 45
    col = {"dia": z, "dia2": z**2, "desde_2024": (tb["ano"] >= 2024).to_numpy(float), "landsat9": (tb["satelite"] == "landsat-9").to_numpy(float), "ano_2026": (tb["ano"] == 2026).to_numpy(float)}
    X = np.column_stack([np.ones(len(tb))] + [col[c] for c in termos])
    y = tb["nivel_C"].to_numpy(float)
    b = ols(X, y)
    gl = len(y) - X.shape[1]
    r = y - X @ b
    ep = np.sqrt(np.diag(np.linalg.inv(X.T @ X)) * (r @ r) / gl)
    tc = stats.t.ppf(.975, gl)
    s = {c: {"C": round(float(b[k + 1]), 3), "ic95_C": [round(float(b[k + 1] - tc * ep[k + 1]), 3), round(float(b[k + 1] + tc * ep[k + 1]), 3)], "p": round(float(2 * stats.t.sf(abs(b[k + 1] / ep[k + 1]), gl)), 3)}
         for k, c in enumerate(termos) if c in ("desde_2024", "landsat9", "ano_2026")}
    return s | {"cenas": len(tb), "cenas_2026": int((tb["ano"] == 2026).sum()), "desvio_entre_cenas_C": round(float(np.sqrt(r @ r / gl)), 2), "controles": [c for c in termos if c != "ano_2026"]}


sel["nivel_C"] = cp
TODOS = ["dia", "dia2", "desde_2024", "landsat9", "ano_2026"]
s35 = cenas[(cenas["frac_valida"].fillna(0) >= 0.35) & ~cenas["suspeita_nuvem"] & cenas["na_estacao"]].reset_index(drop=True)
s35["nivel_C"] = polir(matriz(s35["id"])[1])[1]
fria = sel.loc[sel["ano"] == 2026, "nivel_C"].idxmin()
R["anos"] = {"conclusao": "nao da para dizer se 2026 foi diferente",
             "principal_controlada": regressao(sel, TODOS),
             "so_2024_a_2026_jul_a_set": regressao(sel[(sel["ano"] >= 2024) & (sel["mes"] <= 9)], ["dia", "landsat9", "ano_2026"]),
             "sem_a_cena_mais_fria_de_2026": regressao(sel.drop(index=fria), TODOS) | {"cena_retirada": sel.loc[fria, "data"]},
             "cenas_com_35pct_ou_mais": regressao(s35, TODOS) | {"cenas_out_dez_2026": s35.loc[(s35["ano"] == 2026) & (s35["mes"] >= 10), "data"].tolist()},
             "sem_controle_NAO_USAR": regressao(sel, ["dia", "dia2", "ano_2026"]),
             "cenas_por_ano": sel["ano"].value_counts().sort_index().to_dict(), "cenas_por_satelite": sel["satelite"].value_counts().to_dict()}
sel[["id", "data", "ano", "mes", "satelite", "frac_valida", "lst_mediana_cidade_C", "nivel_C"]].round(4).to_csv(BASE / "cenas_usadas.csv", index=False)
(BASE / "resultados.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=lambda v: v.item() if hasattr(v, "item") else str(v)), encoding="utf-8")
print(json.dumps({k: R[k] for k in ("cenas", "hexagono_mais_quente", "contraste", "anos")}, ensure_ascii=False, default=str))

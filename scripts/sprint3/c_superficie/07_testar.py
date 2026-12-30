# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy==2.6.0", "pandas==3.1.2", "pyarrow==25.0.1", "scipy==1.18.1", "h3==4.5.1", "pyproj==3.8.0", "shapely==2.2.0", "pyshp==2.3.1"]
# ///
"""Testes da frente S3-C. Refaz as contas por codigo proprio, do bruto ao report; nao importa comum.py.

    uv run scripts/sprint3/c_superficie/07_testar.py [pasta] [report.md] [fatos.md] [--guardar PASTA]

1. bruto -> cenas.csv, observacoes_*, camadas_h3_r9 (todas as cenas e todos os hexagonos, com os de borda)
2. observacoes e camadas -> lst_h3_r9 e cenas_usadas
3. tabelas -> resultados.json: todo numero do arquivo tem de ser refeito; numero sem conferencia e falha
4. resultados.json -> report e tabela de fatos: tabelas, texto corrido e cada fato; algarismo sem conferencia e falha

--guardar reaproveita o passo 1 quando o SHA-256 de TODOS os brutos e o deste script sao os mesmos, e as contas do passo 3
quando o SHA-256 das quatro tabelas de entrada e o deste script sao os mesmos. As comparacoes sao sempre refeitas. So o 08 usa.
Sai com codigo 1 se algo falhar.
"""
import hashlib
import io
import json
import os
import pickle
import re
import subprocess
import sys
import time
import warnings
import zipfile
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import h3
import numpy as np
import pandas as pd

np.seterr(all="ignore")
warnings.simplefilter("ignore", RuntimeWarning)
RAIZ = Path(__file__).resolve().parents[3]
X0, Y1, H, W = 538680, -406590, 847, 977
MALHA = RAIZ / "data/sprint3/a_grade/raw/20261229T185311Z/CE_Municipios_2022.zip"
VARIANTES = ("corte_5K", "sem_corte", "sem_agua", "sem_agua_nem_nuvem_media")
CORTES = [-20, -6, -4, -2, -0.5, 0.5, 1, 1.5, 20]


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


# ---------------------------------------------------------------- 1. do bruto
G: dict = {}


def malha():
    """Poligono de Fortaleza lido direto do shapefile, sem geopandas."""
    import shapefile
    import shapely
    z = zipfile.ZipFile(MALHA)
    a = {e: io.BytesIO(z.read(next(n for n in z.namelist() if n.lower().endswith(e)))) for e in (".shp", ".dbf", ".shx")}
    r = shapefile.Reader(shp=a[".shp"], dbf=a[".dbf"], shx=a[".shx"], encoding="utf-8")
    return shapely.geometry.shape(next(s.shape.__geo_interface__ for s in r.iterShapeRecords() if str(s.record["CD_MUN"]) == "2304400"))


def grade() -> dict:
    """Hexagonos com centro no municipio e, para cada um, a lista dos seus pixels de 30 m."""
    import shapely
    from pyproj import Transformer
    pol = malha()
    ii, jj = np.mgrid[0:H, 0:W]
    lon, lat = Transformer.from_crs(32624, 4326, always_xy=True).transform(X0 + 30 * jj + 15, Y1 - 30 * ii - 15)
    den = shapely.contains_xy(pol, lon, lat)
    cel = np.array([h3.latlng_to_cell(a, o, 9) for a, o in zip(lat[den], lon[den])])
    cand = np.unique(cel)
    cen = np.array([h3.cell_to_latlng(c) for c in cand])
    hexes = cand[shapely.contains_xy(pol, cen[:, 1], cen[:, 0])]
    p = pd.Series(np.flatnonzero(den.ravel())).groupby(cel).apply(np.array)
    p = [p[c] for c in hexes]
    P = np.full((len(hexes), max(map(len, p))), -1)
    for k, v in enumerate(p):
        P[k, : len(v)] = v
    return {"hexes": hexes, "P": P, "n_pix": (P >= 0).sum(1), "den": den, "lon": lon, "lat": lat, "fora": int(den.sum() - (P >= 0).sum())}


def iniciar(g: dict) -> None:
    G.update(g)


def mediana(v: np.ndarray, ok: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Mediana por hexagono ordenando a matriz hexagono x pixel."""
    P = G["P"]
    a = np.where((P >= 0) & ok.ravel()[P], v.ravel()[P], np.inf)
    c = np.isfinite(a).sum(1)
    a.sort(axis=1)
    k = np.arange(len(a))
    return np.where(c > 0, (a[k, np.maximum(c - 1, 0) // 2] + a[k, np.minimum(c // 2, a.shape[1] - 1)]) / 2, np.nan), c


def media(v: np.ndarray, ok=None) -> np.ndarray:
    P = G["P"]
    a = np.where(P >= 0, v.ravel()[P], np.nan)
    if ok is not None:
        a = np.where(ok.ravel()[P], a, np.nan)
    return np.nanmean(a, axis=1)


def refazer_cena(arqs: dict[str, str]) -> dict:
    z = {k: np.load(v)["m"] for k, v in arqs.items()}
    qa, den = z["qa_pixel"].astype(int), G["den"]
    ceu = ~np.any([(qa >> b) & 1 for b in (0, 1, 2, 3, 4)], axis=0)
    r = {"frac_limpa": ceu[den].mean()}
    if not {"st", "st_qa", "red", "nir"} <= set(z):
        return r
    st = z["st"] * 0.00341802 + 149.0 - 273.15
    sq = z["st_qa"].astype(int)
    ok = ceu & (z["st"] > 0) & den
    val = ok & (sq >= 0) & (sq <= 600)
    terra, conf = (qa >> 7) & 1 == 0, (qa >> 8) & 3
    r |= {"frac_valida": val.sum() / den.sum()}
    if not val.any():
        return r
    red, nir = (np.where(z[b] == 0, np.nan, z[b] * 0.0000275 - 0.2) for b in ("red", "nir"))
    nd = np.where(red + nir > 0.02, np.clip((nir - red) / (nir + red), -1, 1), np.nan)
    q, c = mediana(st, val)
    r |= {"lst_mediana_cidade_C": np.median(st[val]), "lst_p05_C": np.percentile(st[val], 5), "lst_p95_C": np.percentile(st[val], 95), "usa": c >= G["n_pix"] / 2,
          "lst_C": q, "st_qa_K": mediana(sq / 100, val)[0], "ndvi_landsat": media(nd, val), "n_pixels_validos": c}
    for nome, v in zip(VARIANTES, (ok & (sq >= 0) & (sq <= 500), ok, val & terra, val & terra & (conf < 2))):
        r["frac_valida_" + nome] = v.sum() / den.sum()
        if v.any():
            a, b = mediana(st, v)
            r[nome] = np.where(b >= G["n_pix"] / 2, a - np.median(st[v]), np.nan)
    return r


def refazer_cobertura(wc_arq: str, dem_arq: str) -> dict:
    from pyproj import Transformer
    from scipy import ndimage
    from scipy.spatial import cKDTree
    geo = Transformer.from_crs(32624, 4326, always_xy=True)
    z = np.load(wc_arq)
    m, (gx, gy, passo) = z["m"], z["geo"]

    def ler(x, y):
        lo, la = geo.transform(x, y)
        i, j = np.floor((gy - la) / passo).astype(int), np.floor((lo - gx) / passo).astype(int)
        ok = (i >= 0) & (j >= 0) & (i < m.shape[0]) & (j < m.shape[1])
        return np.where(ok, m[i.clip(0, m.shape[0] - 1), j.clip(0, m.shape[1] - 1)], 0)

    ii, jj = np.mgrid[0:H, 0:W]
    xs, ys = X0 + 30 * jj + 15, Y1 - 30 * ii - 15
    cl = np.stack([ler(xs + a, ys + b) for a in (-10, 0, 10) for b in (-10, 0, 10)])
    s = {"frac_" + k: media(np.isin(cl, v).mean(0)) for k, v in
         {"arvore": [10, 95], "mangue": [95], "construido": [50], "agua": [80], "herbacea_arbusto": [20, 30, 40, 90], "solo_exposto": [60]}.items()}
    # mar: maior mancha de agua em que cabe um circulo de 300 m; distancia por arvore de vizinhos
    xx, yy = np.meshgrid(np.arange(X0 - 9000, X0 + W * 30 + 9000, 60.0), np.arange(Y1 + 4500, Y1 - H * 30, -60.0))
    ag = np.isin(ler(xx, yy), (0, 80))
    larga = ndimage.distance_transform_edt(np.pad(ag, 1)) [1:-1, 1:-1] > 5
    rot, _ = ndimage.label(larga)
    mar = ag & (ndimage.distance_transform_edt(rot != np.bincount(rot[rot > 0]).argmax()) <= 5)
    d, _ = cKDTree(np.column_stack([xx[mar], yy[mar]])).query(np.column_stack([xs[G["den"]], ys[G["den"]]]))
    dm = np.full((H, W), np.nan)
    dm[G["den"]] = d / 1000
    s["dist_mar_km"] = media(dm)
    z = np.load(dem_arq)
    a, (gx, gy, passo) = z["m"], z["geo"]
    alt = a[np.floor((gy - G["lat"]) / passo).astype(int).clip(0, a.shape[0] - 1), np.floor((G["lon"] - gx) / passo).astype(int).clip(0, a.shape[1] - 1)].astype(float)
    return s | {"altitude_m": media(np.where(alt < -5, np.nan, alt))}


def refazer_s2(cenas: list[dict[str, str]]) -> dict:
    p = []
    for c in cenas:
        r, v = (np.load(c[b])["m"].astype(float) for b in ("B04", "B08"))
        nd = np.where((r > 0) & (v > 0) & (r + v - 2000 > 200), (v - r) / (r + v - 2000), np.nan).clip(-1, 1)
        z = np.load(c["SCL"])
        gx, gy, _ = z["geo"]
        li = np.floor((gy - (Y1 + 1e7 - 5 - 10 * np.arange(3 * H))) / 20).astype(int)
        co = np.floor((X0 + 5 + 10 * np.arange(3 * W) - gx) / 20).astype(int)
        nd[~np.isin(z["m"][li][:, co], (4, 5, 6, 7))] = np.nan
        p.append(np.nanmean(np.stack([nd[a::3, b::3] for a in range(3) for b in range(3)]), axis=0))
    return {"ndvi_s2": media(np.nanmedian(p, axis=0))}


def refazer_emissividade(cenas: list[dict[str, str]]) -> dict:
    """Refaz a temperatura das 3 cenas pela lei de Planck: com a emissividade oficial e com 0,97 em tudo."""
    e, a, b = [], [], []
    for c in cenas:
        z = {k: np.load(v)["m"].astype(float) for k, v in c.items() if k != "sat"}
        k1, k2 = (774.8853, 1321.0789) if c["sat"] == "LC08" else (799.0284, 1329.2405)
        qa = z["qa_pixel"].astype(int)
        ok = (qa & 31 == 0) & (z["st"] > 0) & (z["st_qa"] >= 0) & (z["st_qa"] <= 600) & G["den"] & (z["emis"] > 0) & (z["trad"] > 0)
        em = z["emis"] / 1e4
        sai = (z["trad"] - z["urad"]) / 1e3 / (z["atran"] / 1e4)  # radiancia que sai do chao
        for lista, x in ((a, em), (b, np.full(em.shape, 0.97))):
            t = k2 / np.log1p(k1 * x / (sai - (1 - x) * z["drad"] / 1e3))
            lista.append(mediana(t, ok)[0] - np.median(t[ok]))
        e.append(media(em, ok))
    return {"por_cena": [a, b], "emissividade": np.nanmedian(e, 0), "dif_3_cenas_C": np.nanmedian(a, 0), "dif_3_cenas_emissividade_unica_C": np.nanmedian(b, 0)}


# ---------------------------------------------------------------- 3. das tabelas ao resultado
A: dict = {}


def abrir_tabelas(base: str) -> None:
    """Monta, por conta propria, o que as contas de resultados.json precisam."""
    if A.get("base") == base:
        return
    d = Path(base)
    t = pd.read_parquet(d / "lst_h3_r9.parquet").sort_values("h3_r9").reset_index(drop=True)
    obs, ce = pd.read_parquet(d / "observacoes_h3_cena.parquet"), pd.read_csv(d / "cenas.csv")
    dt = pd.to_datetime(ce["data"])
    ce["ano"], ce["mes"], ce["dia"] = dt.dt.year, dt.dt.month, dt.dt.dayofyear
    ce["boa"] = (ce["lst_p05_C"] >= 22) & (ce["mes"] >= 7)
    ce = ce.sort_values("datetime_utc").reset_index(drop=True)
    pv = {c: obs.pivot(index="h3_r9", columns="id", values=c).reindex(t["h3_r9"]).astype(float) for c in ("dif_cidade_C", "lst_C", "ndvi_landsat")}
    la, lo = np.array([h3.cell_to_latlng(c) for c in t["h3_r9"]]).T
    A.update(base=base, t=t, obs=obs, ce=ce, pv=pv, usa=ce[ce["boa"] & (ce["frac_valida"] >= .5)], x=lo * 111.32 * np.cos(np.radians(3.8)), y=la * 110.57, bom=(t["n_observacoes"] >= 5).to_numpy())
    A["dif"] = pv["dif_cidade_C"][A["usa"]["id"]].median(axis=1).to_numpy()


def blocos(km: float, dx: float = 0, dy: float = 0) -> np.ndarray:
    return np.unique(np.floor(A["x"] / km + dx) * 1e5 + np.floor(A["y"] / km + dy), return_inverse=True)[1]


def pares(k: int) -> tuple[np.ndarray, np.ndarray]:
    if ("anel", k) not in A:
        pos = {c: i for i, c in enumerate(A["t"]["h3_r9"])}
        e = [(i, pos[v]) for c, i in pos.items() for v in h3.grid_ring(c, k) if v in pos]
        A["anel", k] = tuple(np.array(e).T)
    return A["anel", k]


def moran(z: np.ndarray, k: int = 1) -> float:
    z = z - np.nanmean(z)
    i, j = pares(k)
    m = np.isfinite(z[i]) & np.isfinite(z[j])
    s, c = np.bincount(i[m], z[j[m]], len(z)), np.bincount(i[m], minlength=len(z))
    u = c > 0
    return float(np.sum(z[u] * s[u] / c[u]) / np.sum(z[u] ** 2))


def modelo(nome: str, cols: list[str], filtro: str = "todos", y: str = "dif", km: float = 5.0, aneis: bool = False, desloc: tuple = (0, 0)) -> tuple[str, dict]:
    t = A["t"]
    par = A["usa"]["id"].iloc[::2], A["usa"]["id"].iloc[1::2]
    f = {"arvore10": t["frac_arvore"] * 10, "construido10": t["frac_construido"] * 10, "agua10": t["frac_agua"] * 10, "solo10": t["frac_solo_exposto"] * 10,
         "capim10": t["frac_herbacea_arbusto"] * 10, "dist_mar_km": t["dist_mar_km"], "altitude10": t["altitude_m"] / 10, "ndvi_s2_01": t["ndvi_s2"] * 10}
    if y == "par":
        f |= {"ndvi_mesmas": A["pv"]["ndvi_landsat"][par[0]].median(axis=1).to_numpy() * 10, "ndvi_outras": A["pv"]["ndvi_landsat"][par[1]].median(axis=1).to_numpy() * 10}
    v = A["dif"] if y == "dif" else A["pv"]["dif_cidade_C"][par[0]].median(axis=1).to_numpy() if y == "par" else t[y].to_numpy(float)
    m = A["bom"] & {"todos": True, "urbano": t["frac_construido"] >= .5, "longe": t["dist_mar_km"] > 1}[filtro]
    X = np.column_stack([np.ones(len(t))] + [np.asarray(f[c], float) for c in cols])
    m = np.asarray(m) & np.isfinite(v) & np.isfinite(X).all(1)
    X, v = X[m], v[m]
    g = np.unique(blocos(km, *desloc)[m], return_inverse=True)[1]
    nb = g.max() + 1
    XX = np.stack([X[g == u].T @ X[g == u] for u in range(nb)])
    Xy = np.stack([X[g == u].T @ v[g == u] for u in range(nb)])
    b = np.linalg.solve(XX.sum(0), Xy.sum(0))
    res = v - X @ b
    rng = np.random.default_rng(7)
    w = rng.multinomial(nb, np.full(nb, 1 / nb), 3000).astype(float)
    bs = np.linalg.solve(np.tensordot(w, XX, 1) + 1e-9 * np.eye(X.shape[1]), (w @ Xy)[..., None])[..., 0]
    ic = np.percentile(bs, [2.5, 97.5], axis=0)
    r2, er = [], []
    for _ in range(40):
        f10 = rng.permutation(nb) % 10
        p = np.empty(len(v))
        for k in range(10):
            fora = f10 == k
            p[fora[g]] = X[fora[g]] @ np.linalg.solve(XX[~fora].sum(0), Xy[~fora].sum(0))
        e2 = np.mean((v - p) ** 2)
        r2.append(1 - e2 / v.var())
        er.append(e2**.5)
    z = np.full(len(t), np.nan)
    z[m] = res
    s = {"n": int(m.sum()), "blocos": int(nb), "bloco_km": km, "intercepto": b[0], "associacoes_C": {c: [b[i + 1], ic[0, i + 1], ic[1, i + 1]] for i, c in enumerate(cols)},
         "r2_amostra": 1 - res.var() / v.var(), "r2_blocos": np.mean(r2), "erro_tipico_blocos_C": np.mean(er), "moran_residuo": moran(z)}
    if aneis:
        s["moran_residuo_por_anel"] = {str(k): moran(z, k) for k in (1, 2, 3, 4, 6, 8, 10, 12, 15)}
    return nome, s


def posicoes(cols: list[str]) -> tuple[str, dict]:
    """Repete o modelo com os blocos de 5 km em 9 posicoes."""
    ds = [(a / 3, b / 3) for a in range(3) for b in range(3)]
    return "posicoes", {"r2_urbano": [modelo("", cols, "urbano", desloc=d)[1]["r2_blocos"] for d in ds], "construido_inf": [modelo("", cols, desloc=d)[1]["associacoes_C"]["construido10"][1] for d in ds]}


def contraste(nome: str, y: str = "dif") -> tuple[str, dict]:
    t = A["t"]
    ar, co, ma = (t[c].to_numpy() for c in ("frac_arvore", "frac_construido", "frac_mangue"))
    seca = A["bom"] & (t["frac_agua"] < .05).to_numpy()
    meio = (ar >= .2) & (ar < .5)
    grupo = {"arvore_50_sem_mangue": (ar >= .5) & (ma < .05), "arvore_20_a_50_urbano": meio & (co >= .4), "arvore_20_a_50_sem_filtro_de_construido": meio,
             "arvore_20_a_50_construido_60": meio & (co >= .6), "arvore_40": ar >= .4, "arvore_70": ar >= .7}.get(nome, ar >= .5)
    an, u = A["usa"]["ano"], A["usa"]["id"]
    v = {"dif": A["dif"]}.get(y)
    if v is None:
        v = A["pv"]["dif_cidade_C"][u[an <= 2019] if y == "antes" else u[an >= 2020]].median(axis=1).to_numpy() if y in ("antes", "depois") else t[y].to_numpy(float)
    a, b = seca & grupo & np.isfinite(v), seca & (ar < .05) & (co >= .8) & np.isfinite(v)
    Z = np.column_stack([np.ones(len(t)), a, t["dist_mar_km"], t["altitude_m"] / 10]).astype(float)

    def conta(k):
        return np.median(v[k[a[k]]]) - np.median(v[k[b[k]]]), np.linalg.solve(Z[k].T @ Z[k], Z[k].T @ v[k])[1]

    q = np.flatnonzero(a | b)
    g = np.unique(blocos(5.0)[q], return_inverse=True)[1]
    gr = [q[g == i] for i in range(g.max() + 1)]
    rng = np.random.default_rng(11)
    bs = []
    while len(bs) < 1500:
        k = np.concatenate([gr[i] for i in rng.integers(0, len(gr), len(gr))])
        if a[k].any() and b[k].any():
            bs.append(conta(k))
    p, ic = conta(q), np.percentile(bs, [2.5, 97.5], axis=0)
    return nome, {"n_grupo": int(a.sum()), "n_referencia": int(b.sum()), "blocos": len(gr), "lst_mediana_grupo_C": np.median(t["lst_mediana_C"][a]), "lst_mediana_referencia_C": np.median(t["lst_mediana_C"][b]),
                  "diferenca_C": [p[0], *ic[:, 0]], "com_mar_e_altitude_C": [p[1], *ic[:, 1]]}


def polir(M: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    h, c = np.zeros(len(M)), None
    for _ in range(30):
        c = np.nanmedian(M - h[:, None], axis=0)
        h = np.nanmedian(M - c, axis=1)
        h = h - np.nanmedian(h)
    return h, c


def demais() -> tuple[str, dict]:
    """Tudo o que nao e regressao espacial nem contraste."""
    from scipy import stats
    t, ce, usa, dif, bom, pv = A["t"], A["ce"], A["usa"], A["dif"], A["bom"], A["pv"]["dif_cidade_C"]
    v5 = ce[ce["frac_valida"] >= .5]
    ok = v5[v5["lst_p05_C"] >= 22]
    ruim = v5[v5["lst_p05_C"] < 22]
    p = lambda a, q: np.nanpercentile(np.asarray(a, float), q).tolist()
    R = {"cenas": {"passagens": len(ce), "com_40pct_sem_nuvem": int(ce["frac_valida"].notna().sum()), "validas": len(ok), "recusadas_por_suspeita_de_nuvem": ruim["data"].tolist(),
                   "p05_mais_alto_das_recusadas_C": ruim["lst_p05_C"].max(), "p05_mais_baixo_das_validas_C": ok["lst_p05_C"].min(), "validas_na_estacao": len(usa),
                   "validas_por_mes": {str(m): int((ok["mes"] == m).sum()) for m in range(1, 13)}, "validas_por_ano": {str(a): int((ok["ano"] == a).sum()) for a in range(2013, 2027)}}}
    n = t["n_observacoes"]
    R["cobertura"] = {"hexagonos": len(t), "sem_observacao": int((n == 0).sum()), "poucas_observacoes": int((n < 5).sum()), "observacoes_por_hexagono": p(n, [0, 5, 50, 95, 100]),
                      "largura_ic95_mediana_C": (t["dif_ic95_sup_C"] - t["dif_ic95_inf_C"])[bom].median(), "st_qa_mediana_K": t["st_qa_mediana_K"].median()}
    hora = usa["datetime_utc"].str[11:19]
    R["distribuicao"] = {"lst_mediana_das_cenas_C": p(usa["lst_mediana_cidade_C"], [0, 25, 50, 75, 100]), "dif_p05_p50_p95_C": p(dif[bom], [5, 50, 95]), "hora_utc": [hora.min(), hora.max()]}
    o = t.sort_values("dif_cidade_C", ascending=False)
    q = o.iloc[0]
    R["hexagono_mais_quente"] = {"h3_r9": q["h3_r9"], "dif_cidade_C": q["dif_cidade_C"], "ic95_C": [q["dif_ic95_inf_C"], q["dif_ic95_sup_C"]], "observacoes": q["n_observacoes"], "emissividade_no_calculo": q["emissividade"],
                                 "emissividade_mediana_da_cidade": t["emissividade"].median(), "dif_3_cenas_C": q["dif_3_cenas_C"], "dif_3_cenas_emissividade_unica_C": q["dif_3_cenas_emissividade_unica_C"],
                                 "segundo_mais_quente_C": o["dif_cidade_C"].iloc[1], "hexagonos_com_emissividade_abaixo_de_0,94": int((t["emissividade"] < .94).sum())}

    def cmp(x, **mais):
        m = bom & np.isfinite(x)
        d = abs(x - dif)[m]
        return {"correlacao": np.corrcoef(x[m], dif[m])[0, 1], "dif_abs_mediana_C": np.median(d), "dif_abs_p95_C": np.percentile(d, 95), "dif_abs_max_C": d.max(), "hexagonos": int(m.sum()),
                "mudam_de_faixa_no_mapa": int((np.searchsorted(CORTES, x[m], "right") != np.searchsorted(CORTES, dif[m], "right")).sum())} | mais

    lst = A["pv"]["lst_C"]
    hp, nivel = polir(lst[usa["id"]].to_numpy())
    S = {"nivel_da_cena_removido": cmp(hp)}
    for f in (30, 70):
        i = ce.loc[ce["boa"] & (ce["frac_valida"] >= f / 100), "id"]
        S[f"cena_com_{f}pct_ou_mais"] = cmp(pv[i].median(axis=1).to_numpy(), cenas=len(i))
    for k, m in {"so_2013_2019": usa["ano"] <= 2019, "so_2020_2026": usa["ano"] >= 2020, "ate_2023": usa["ano"] <= 2023, "desde_2024": usa["ano"] >= 2024}.items():
        S[k] = cmp(pv[usa.loc[m, "id"]].median(axis=1).to_numpy(), cenas=int(m.sum()))
    out = pd.read_parquet(Path(A["base"]) / "observacoes_outras_mascaras.parquet")
    for k in VARIANTES:
        i = ce.loc[ce["boa"] & (ce["frac_valida_" + k] >= .5), "id"]
        g = out[(out["variante"] == k) & out["id"].isin(i)].groupby("h3_r9")["dif_cidade_C"].agg(["median", "size"]).reindex(t["h3_r9"])
        x, c = g["median"].to_numpy(float), g["size"].fillna(0).to_numpy()
        S[k] = cmp(np.where(c >= 5, x, np.nan), cenas=len(i), hexagonos_com_menos_de_5_obs=int((c < 5).sum()), destes_ate_1_km_do_mar=int(((c < 5) & (t["dist_mar_km"] <= 1)).sum()))
        if k == "sem_agua":
            sem = x
    R["sensibilidade_do_mapa"] = S
    R["pixels_mistos"] = {"hexagonos_com_mais_de_5pct_de_agua": int((t["frac_agua"] > .05).sum()), "mudam_mais_de_0,5_C_sem_agua": int((abs(sem - dif) > .5).sum()), "maior_mudanca_C": np.nanmax(abs(sem - dif))}
    ar, co, ag = t["frac_arvore"], t["frac_construido"], t["frac_agua"]
    seca = bom & (ag < .05)
    R["emissividade_por_grupo"] = {"arvore_50": t.loc[seca & (ar >= .5), "emissividade"].median(), "sem_verde": t.loc[seca & (ar < .05) & (co >= .8), "emissividade"].median()}
    dom = pd.Series("misto", t.index)
    for k, m in (("herbacea_arbusto", t["frac_herbacea_arbusto"] >= .5), ("solo_exposto", t["frac_solo_exposto"] >= .3), ("construido", co >= .8), ("arvore", ar >= .5), ("agua", ag >= .5)):
        dom[m] = k
    R["por_cobertura_predominante"] = {k: {"hexagonos": len(g), "dif_mediana_C": np.median(g), "p25_p75": p(g, [25, 75])} for k, g in pd.Series(dif)[bom].groupby(dom[bom])}
    R["associacoes"] = {"moran_da_diferenca": moran(np.where(bom, dif, np.nan)), "correlacao_arvore_construido": np.corrcoef(ar[bom], co[bom])[0, 1]}

    def anos(tb, termos, y):
        z = (tb["dia"].to_numpy(float) - 240) / 45
        c = {"dia": z, "dia2": z * z, "desde_2024": tb["ano"].to_numpy() >= 2024, "landsat9": tb["id"].str[:4].to_numpy() == "LC09", "ano_2026": tb["ano"].to_numpy() == 2026}
        X = np.column_stack([np.ones(len(tb))] + [c[k].astype(float) for k in termos])
        inv = np.linalg.inv(X.T @ X)
        b = inv @ X.T @ y
        gl = len(y) - len(b)
        s2 = np.sum((y - X @ b) ** 2) / gl
        r = {}
        for k, nome in enumerate(termos, 1):
            if nome[:3] != "dia":
                ep = (s2 * inv[k, k]) ** .5
                r[nome] = {"C": b[k], "ic95_C": [b[k] - stats.t.ppf(.975, gl) * ep, b[k] + stats.t.ppf(.975, gl) * ep], "p": 2 * stats.t.sf(abs(b[k]) / ep, gl)}
        return r | {"cenas": len(tb), "cenas_2026": int((tb["ano"] == 2026).sum()), "desvio_entre_cenas_C": s2**.5}


    T = ["dia", "dia2", "desde_2024", "landsat9", "ano_2026"]
    n26 = np.where(usa["ano"] == 2026, nivel, np.inf).argmin()
    r24 = ((usa["ano"] >= 2024) & (usa["mes"] <= 9)).to_numpy()
    s35 = ce[ce["boa"] & (ce["frac_valida"] >= .35)]
    fica = np.arange(len(usa)) != n26
    R["anos"] = {"principal_controlada": anos(usa, T, nivel), "so_2024_a_2026_jul_a_set": anos(usa[r24], ["dia", "landsat9", "ano_2026"], nivel[r24]),
                 "sem_a_cena_mais_fria_de_2026": anos(usa[fica], T, nivel[fica]) | {"cena_retirada": usa["data"].iloc[n26]},
                 "cenas_com_35pct_ou_mais": anos(s35, T, polir(lst[s35["id"]].to_numpy())[1]) | {"cenas_out_dez_2026": s35.loc[(s35["ano"] == 2026) & (s35["mes"] >= 10), "data"].tolist()},
                 "sem_controle_NAO_USAR": anos(usa, ["dia", "dia2", "ano_2026"], nivel), "cenas_por_ano": {str(k): int(v) for k, v in usa["ano"].value_counts().items()},
                 "cenas_por_satelite": {"landsat-" + k[3]: int(v) for k, v in usa["id"].str[:4].value_counts().items()}}
    R["anos"]["conclusao"] = "nao da para dizer se 2026 foi diferente"
    sem_epoca = anos(usa[r24], ["landsat9", "ano_2026"], nivel[r24])["ano_2026"]["ic95_C"]
    return "demais", {"R": R, "nivel": dict(zip(usa["id"], nivel)), "sem_epoca": sem_epoca}


def tarefa(base: str, f: str, args: tuple, kw: dict):
    abrir_tabelas(base)
    return globals()[f](*args, **kw)


# ---------------------------------------------------------------- conferencia
def folhas(v, cam=()):
    if isinstance(v, dict):
        for k, x in v.items():
            yield from folhas(x, cam + (str(k),))
    elif isinstance(v, (list, tuple)):
        for k, x in enumerate(v):
            yield from folhas(x, cam + (k,))
    else:
        yield cam, v


def confere_folhas(esperado: dict, lido: dict) -> tuple[list[str], int]:
    """Compara numero a numero. Os limites de reamostragem tem sorteio proprio aqui e, por isso, folga de 15% da largura."""
    L, E = dict(folhas(lido)), dict(folhas(esperado))
    ruins = []
    for c, v in L.items():
        nome = "/".join(map(str, c))
        if c not in E:
            if v is not None and not re.search(r"(^|/)(filtros|referencia|unidade|controles/\d+)$", nome):
                ruins.append(f"{nome}: valor sem conferencia")
            continue
        e = E[c]
        if isinstance(e, str) or e is None:
            certo = e == v
        else:
            tol = 0.006
            if "mudam" in nome:
                tol = 2.5  # arredondamento na divisa das faixas
            elif isinstance(v, int):
                tol = 0
            elif c[-1] in (1, 2) and c[-2] in ("diferenca_C", "com_mar_e_altitude_C") or "associacoes_C" in c and c[-1] in (1, 2):
                tol = 0.15 * abs(L[c[:-1] + (2,)] - L[c[:-1] + (1,)]) + 0.01
            elif c[-1] in ("r2_blocos", "erro_tipico_blocos_C"):
                tol = 0.03
            elif c[-1] in ("lst_mediana_grupo_C", "lst_mediana_referencia_C", "p05_mais_alto_das_recusadas_C", "p05_mais_baixo_das_validas_C") or nome == "st_qa_mediana_K":
                tol = 0.051  # gravado com uma casa
            elif c[-1] == "correlacao" or "associacoes_C" in c:
                tol = 0.0015
            certo = v is not None and abs(v - e) <= tol
        if not certo:
            ruins.append(f"{nome}: {v} (refeito {e if isinstance(e, str) else round(float(e), 4)})")
    ruins += ["/".join(map(str, c)) + ": falta no arquivo" for c in E if c not in L]
    return ruins, len(L)


def br(v: float, d: int = 1, sinal: bool = False) -> str:
    s = f"{v:+.{d}f}" if sinal else f"{v:.{d}f}"
    return ("0," + "0" * d if float(s) == 0 and d else s).replace(".", ",")


def faixa(t, d: int = 1, sinal: bool = False) -> str:
    return f"{br(t[0], d, sinal)} °C ({br(t[1], d, sinal)} a {br(t[2], d, sinal)})"


def linhas_do_report(R: dict) -> dict[str, list[str]]:
    """Celulas finais que cada linha de tabela do report tem de ter, a partir de resultados.json."""
    C, M, S, Y = R["contraste"], R["associacoes"], R["sensibilidade_do_mapa"], R["anos"]
    t = {}
    for nome, k in {"Árvores em metade da área ou mais": "arvore_50", "O mesmo, sem manguezal": "arvore_50_sem_mangue", "Cidade construída com 20% a 50% de árvores": "arvore_20_a_50_urbano",
                    "O mesmo, sem piso de construção": "arvore_20_a_50_sem_filtro_de_construido", "O mesmo, com mais construção": "arvore_20_a_50_construido_60",
                    "Árvores em 40% ou mais": "arvore_40", "Árvores em 70% ou mais": "arvore_70", "Metade ou mais, só cenas de 2013 a 2019": "arvore_50_so_2013_2019", "Metade ou mais, só cenas de 2020 a 2026": "arvore_50_so_2020_2026",
                    "Metade ou mais, sem pixels de água": "arvore_50_sem_pixels_de_agua", "Metade ou mais, 3 cenas, emissividade oficial": "arvore_50_tres_cenas_emissividade_oficial",
                    "Metade ou mais, 3 cenas, emissividade única": "arvore_50_tres_cenas_emissividade_unica"}.items():
        t[nome] = [str(C[k]["n_grupo"]), faixa(C[k]["diferenca_C"])]
    P, Q, Z = M["principal"]["associacoes_C"], M["solo_exposto_separado"]["associacoes_C"], M["referencia_arvore"]["associacoes_C"]
    for nome, k in {"Árvore, +10 pontos": "arvore10", "Construção, +10 pontos": "construido10", "Água, +10 pontos": "agua10", "Solo exposto, +10 pontos": "solo10", "Capim e arbusto, +10 pontos": "capim10",
                    "Distância do mar, +1 km": "dist_mar_km", "Altitude, +10 m": "altitude10"}.items():
        t[nome] = [faixa(m[k], 2, True) if k in m else "referência" if k in ("solo10", "capim10") and m is not Z or k == "arvore10" else "?" for m in (P, Q, Z)]
    for nome, k in {"Modelo principal, cidade inteira": "principal", "Só árvore e água": "so_arvore_e_agua", "Só árvore": "so_arvore", "Só construção": "so_construido", "Só cidade construída, blocos de 5 km": "so_cidade_construida",
                    "Só cidade construída, blocos de 3 km": "so_cidade_construida_3km"}.items():
        t[nome] = [br(M[k]["n"], 0), br(100 * M[k]["r2_blocos"], 0) + "%"]
    for nome, k in {"Limite de incerteza em 5 K": "corte_5K", "Sem limite de incerteza": "sem_corte", "Sem pixels de água": "sem_agua", "Sem água e sem nuvem de confiança média": "sem_agua_nem_nuvem_media",
                    "Só cenas com 70% da cidade visível": "cena_com_70pct_ou_mais", "Só 2013 a 2019": "so_2013_2019", "Só 2020 a 2026": "so_2020_2026", "Só até 2023": "ate_2023", "Só desde 2024": "desde_2024"}.items():
        s = S[k]
        t[nome] = [str(s["cenas"]), br(s["correlacao"], 3), br(s["dif_abs_mediana_C"], 2) + " °C", br(s["dif_abs_max_C"], 2) + " °C", str(s["mudam_de_faixa_no_mapa"])]
    for nome, k in {"Principal: época, dados desde 2024 e satélite descontados": "principal_controlada", "Só julho a setembro de 2024 a 2026": "so_2024_a_2026_jul_a_set", "Sem a cena mais fria de 2026": "sem_a_cena_mais_fria_de_2026",
                    "Cenas com 35% ou mais da cidade visível": "cenas_com_35pct_ou_mais"}.items():
        s = Y[k]
        t[nome] = [f"{s['cenas_2026']} de {s['cenas']}", faixa([s["ano_2026"]["C"], *s["ano_2026"]["ic95_C"]], 1, True)]
    return t


def inteiro(v: float) -> str:
    return f"{int(v):,}".replace(",", ".")


def frases_do_report(R: dict, rp: dict) -> list[str]:
    """Trechos do texto corrido que trazem numero calculado, montados a partir de resultados.json."""
    C, M, S, Y, HQ, N = R["contraste"], R["associacoes"], R["sensibilidade_do_mapa"], R["anos"]["principal_controlada"], R["hexagono_mais_quente"], R["cenas"]
    nd, k5, px, co = M["ndvi_por_0,1"], S["corte_5K"], R["pixels_mistos"], R["cobertura"]
    ic = lambda d: faixa([d["C"], *d["ic95_C"]], 1, True)
    dia = lambda d: "/".join(reversed(d.split("-")))
    num = {2: "duas", 3: "três", 4: "quatro", 5: "cinco", 6: "seis"}
    rec = [dia(d) for d in N["recusadas_por_suspeita_de_nuvem"]]
    obs = co["observacoes_por_hexagono"]
    fora = rp["pixels_usados_fora_da_faixa_oficial"]
    a, b = (C["arvore_50_tres_cenas_emissividade_" + x]["diferenca_C"][0] for x in ("oficial", "unica"))
    nov = R["anos"]["cenas_com_35pct_ou_mais"]["cenas_out_dez_2026"]
    return [
        f"a superfície é cerca de {br(-C['arvore_50']['diferenca_C'][0], 0)} °C mais fria", f"com alguma árvore, a diferença é de cerca de {br(-C['arvore_20_a_50_urbano']['diferenca_C'][0])} °C",
        f"Só {num.get(Y['cenas_2026'], '?')} imagens de 2026 servem, a última de {int(R['ultima'][8:])} de setembro", f"solo exposto ficam {br(R['por_cobertura_predominante']['solo_exposto']['dif_mediana_C'])} °C acima",
        f"Lemos as {N['passagens']} passagens", f"{num.get(len(rec), '?').capitalize()} cenas passavam nesse corte", ", ".join(rec[:-1]) + f" e {rec[-1]}", f"Só a de {[r for r in rec if int(r[3:5]) >= 7][0]} é de julho a dezembro",
        f"as recusadas vão até {br(N['p05_mais_alto_das_recusadas_C'])} °C e a mais fria das mantidas tem {br(N['p05_mais_baixo_das_validas_C'])} °C", f"{N['validas_na_estacao']} cenas de julho a dezembro",
        f"inclusive {br(100 * rp['pixels_do_municipio_fora_da_grade'] / rp['pixels_municipio'], 2)}% que caem", f"{inteiro(co['hexagonos'])} hexágonos H3",
        f"Das {N['passagens']} passagens, sobraram **{N['validas']} cenas válidas** ({br(100 * N['validas'] / N['passagens'], 0)}%)", f"de {obs[0]:.0f} a {obs[4]:.0f} observações, com mediana de {obs[2]:.0f}",
        f"com 5 K, {k5['mudam_de_faixa_no_mapa']} de {inteiro(k5['hexagonos'])} hexágonos", f"sobram {k5['cenas']} cenas em vez de {N['validas_na_estacao']}, e {k5['hexagonos_com_menos_de_5_obs']} hexágonos ficam com menos de 5 observações, {k5['destes_ate_1_km_do_mar']} deles a até 1 km do mar",
        f"São {C['arvore_50']['n_referencia']} hexágonos, com {br(C['arvore_50']['lst_mediana_referencia_C'])} °C", f"o valor vai de {br(C['arvore_40']['diferenca_C'][0])} °C a {br(C['arvore_70']['diferenca_C'][0])} °C",
        f"tendem a ser {br(-M['principal']['associacoes_C']['arvore10'][0], 2)} °C mais frios", f"correlação de {br(M['correlacao_arvore_construido'], 2)}",
        f"cerca de {br(100 * M['so_cidade_construida_3km']['r2_blocos'], 0)}% com blocos de 3 km e {br(100 * M['so_cidade_construida']['r2_blocos'], 0)}% com blocos de 5 km", f"Moran do resíduo: {br(M['principal']['moran_residuo'], 2)}",
        f"encolhe cerca de {br(b - a)} °C, perto de " + ("um décimo" if .08 <= (b - a) / -a <= .125 else "?"),
        *(f"| {n} | {faixa(nd[k]['associacoes_C'][c], 2)} |" for n, k, c in (("Landsat, mesmas cenas", "landsat_mesmas_cenas", "ndvi_mesmas"), ("Landsat, outras cenas", "landsat_outras_cenas", "ndvi_outras"), ("Sentinel-2, outro satélite", "sentinel2", "ndvi_s2_01"))),
        f"`{HQ['h3_r9']}` aparece {faixa([HQ['dif_cidade_C'], *HQ['ic95_C']], 2, True)} em relação à mediana da cidade, em {HQ['observacoes']} observações", f"segundo mais quente tem {br(HQ['segundo_mais_quente_C'], 2, True)} °C",
        f"{br(100 * R['quente']['frac_construido'], 0)}% de construção e {br(100 * R['quente']['frac_herbacea_arbusto'], 0)}% de capim ou arbusto", f"emissividade de {br(HQ['emissividade_no_calculo'], 3)}, contra {br(HQ['emissividade_mediana_da_cidade'], 3)} na mediana",
        "É o único hexágono abaixo de 0,94" if HQ["hexagonos_com_emissividade_abaixo_de_0,94"] == 1 else "?", f"cai de {br(HQ['dif_3_cenas_C'], 2, True)} °C para {br(HQ['dif_3_cenas_emissividade_unica_C'], 2, True)} °C",
        f"dali em diante estão {ic(Y['desde_2024'])}", f"o 9 fica {ic(Y['landsat9'])} em relação ao 8", f"São só {R['anos']['so_2024_a_2026_jul_a_set']['cenas']} cenas", f"uma única cena ({dia(R['anos']['sem_a_cena_mais_fria_de_2026']['cena_retirada'])})",
        f"varia cerca de {br(Y['desvio_entre_cenas_C'], 0)} °C de uma cena", f"com {num.get(len(nov), '?')} cenas de novembro" if {d[5:7] for d in nov} == {"11"} else "?",
        f"Há {px['hexagonos_com_mais_de_5pct_de_agua']} hexágonos com mais de 5% de água", f"{px['mudam_mais_de_0,5_C_sem_agua']} hexágonos mudam mais de 0,5 °C, até {br(px['maior_mudanca_C'])} °C",
        f"faixa de 1 km da orla: {faixa(M['a_mais_de_1_km_do_mar']['associacoes_C']['dist_mar_km'], 2, True)} por km", f"(ST_QA) é de {br(co['st_qa_mediana_K'])} K", f"largura mediana de {br(co['largura_ic95_mediana_C'], 2)} °C",
        "menos de 1% dos pixels" if max(fora["red"], fora["nir"]) < .01 * fora["pixels"] and fora["st"] == 0 else "?"]


# numeros que nao saem das contas: regras do metodo, datas de versao, citacoes. Valem so com estas palavras exatas.
FIXAS = [r"Report #006", r"S3-C", r"Landsat 8 e 9", r"2013 a 2026", r"29/12/2026", r"S3C\.md", r"rodada [12]", r"9h45( e 9h49)?", r"calor de 2026", r"mostram 2026", r"\*\*2026 não aparece", r"[Óó]rbita 217", r"vizinha \(216\)", r"0,00341802 \+ 149,0",
         r"acima de 6 K", r"5% mais frios da cidade abaixo de 22 °C", r"de resolução 9", r"FACT-004", r"2014 e 2015, só uma cena", r"mínimo de 5\b", r"Com 5 K", r"era 5 K", r"para 6 K", r"limite de 6 K", r"entre 5 e 6 K",
         r"água abaixo de 5%, árvores abaixo de 5% e construção em 80%", r"intervalo de 95%, sorteando blocos de 5 km", r"21,9% \(± 18,6%\)", r"imagem de 10 m", r"é de 2021 e as cenas", r"WorldCover 2021", r"\+10 pontos percentuais de árvores, e 10 a menos",
         r"blocos de 5 km", r"cerca de 100 m", r"3 cenas \(26/08/2016, 09/09/2021 e 28/09/2025\)", r"emissividade, 0,97,", r"[Ss]ão só 3 cenas", r"mesmas 3 cenas", r"testamos \+0,1 de NDVI", r"mapa de 2021", r"Sentinel-2", r"\*\*Desde 01/01/2024", r"mudança de 2024", r"se 2026 foi",
         r"## 2026", r"Cenas de 2026 e total", r"Diferença de 2026", r"fim de 2026", r"Landsat 9 e Landsat 8", r"report 00[45]", r"260 pares em só 11 estações", r"sensação térmica \(0,039\)", r"vem em 30 m", r"em cerca de um minuto, com os passos 4 a 6", r"passo 1\b", r"os 3 da auditoria", r"aviso abaixo de 0,94",
         r"Intervalo de 95%", r"\(3 cenas\)", r"SHA-256"]


def sobras(texto: str, contas: list[str], fixas: list[str]) -> list[str]:
    """Tira do texto o que foi conferido e devolve o que ainda tem algarismo."""
    texto = re.sub(r"\]\([^)]*\)", "]", texto)
    for x in sorted(contas, key=len, reverse=True):
        texto = texto.replace(x, " ¤ ")
    texto = re.sub(r"`[^`]*`", " ", texto)
    for x in fixas:
        texto = re.sub(x, " ", texto)
    texto = re.sub(r"(?m)^\d+\. ", "", texto)
    return [texto[max(0, m.start() - 30): m.end() + 20].replace("\n", " ") for m in re.finditer(r"\d[\d.,]*", texto)]


def valores_dos_fatos(R: dict, nome_hex: str) -> dict[str, tuple[str, list[str]]]:
    """Por fato: a celula de valor inteira e os trechos da observacao que trazem numero calculado."""
    C, M, S, Y, HQ, N = R["contraste"], R["associacoes"], R["sensibilidade_do_mapa"], R["anos"]["principal_controlada"], R["hexagono_mais_quente"], R["cenas"]
    P, nd, d = M["principal"]["associacoes_C"], M["ndvi_por_0,1"], R["distribuicao"]["dif_p05_p50_p95_C"]
    c, o = lambda k: faixa(C[k]["diferenca_C"]), R["cobertura"]["observacoes_por_hexagono"]
    p = lambda k: faixa(P[k], 2, True)
    ic = lambda x: faixa([x["C"], *x["ic95_C"]], 1, True)
    r2 = lambda k: br(100 * M[k]["r2_blocos"], 0) + "%"
    return {
        "01": ("9h45 a 9h49, hora local (12h45 a 12h49 UTC), órbita 217", ["cerca de 10h"]),
        "02": (f"{N['validas']} de {N['passagens']} passagens ({br(100 * N['validas'] / N['passagens'], 0)}%); {N['validas_na_estacao']} de julho a dezembro; nenhuma de outubro a dezembro de 2026" if not any(x[:4] == "2026" and x[5:7] > "09" for x in R["datas"]) else "?",
               ["em 6 K", f"com 5 K seriam {S['corte_5K']['cenas']} cenas", f"{len(N['recusadas_por_suspeita_de_nuvem'])} cenas recusadas"]),
        "03": (f"{c('arvore_50')}; sem manguezal, {c('arvore_50_sem_mangue')}", ["água < 5%, árvore (com manguezal) ≥ 50%", "manguezal < 5%", "água < 5%, árvore < 5%, construção ≥ 80%", "9h45"]),
        "04": (c("arvore_20_a_50_urbano"), ["água < 5%, árvore 20% a 50%, construção ≥ 40%", "água < 5%, árvore < 5%, construção ≥ 80%", f"Sem o piso de construção: {c('arvore_20_a_50_sem_filtro_de_construido')}"]),
        "05": (f"Árvore {p('arvore10')}; água {p('agua10')}; construção {p('construido10')}", [f"construção fica em {faixa(M['referencia_arvore']['associacoes_C']['construido10'], 2, True)}", f"correlação de {br(M['correlacao_arvore_construido'], 2)}", "Blocos de 5 km",
               f"só {r2('so_cidade_construida')} ({r2('so_cidade_construida_3km')} com blocos de 3 km)", f"Moran do resíduo: {br(M['principal']['moran_residuo'], 2)}"]),
        "06": (f"{p('dist_mar_km')} por km", ["blocos de 5 km", f"A mais de 1 km do mar: {faixa(M['a_mais_de_1_km_do_mar']['associacoes_C']['dist_mar_km'], 2, True)}"]),
        "07": (f"{ic(Y['ano_2026'])}, {Y['cenas_2026']} cenas de 2026 em {Y['cenas']}", ["desde 2024", f"julho a setembro de 2024 a 2026: {ic(R['anos']['so_2024_a_2026_jul_a_set']['ano_2026'])}"]),
        "08": (f"Por +0,1 de NDVI: {faixa(nd['sentinel2']['associacoes_C']['ndvi_s2_01'], 2)} com Sentinel-2; {faixa(nd['landsat_mesmas_cenas']['associacoes_C']['ndvi_mesmas'], 2)} com Landsat", []),
        "09": ("K = valor × 0,00341802 + 149,0", []),
        "10": (f"{inteiro(R['cobertura']['hexagonos'])} hexágonos; 5% a 95%: {br(d[0])} a {br(d[2], 1, True)} °C; {o[0]:.0f} a {o[4]:.0f} observações cada", ["item 13"]),
        "11": (f"Desde 2024: {ic(Y['desde_2024'])}; Landsat 9 menos Landsat 8: {ic(Y['landsat9'])}", ["01/01/2024"]),
        "12": (f"Oficial: {c('arvore_50_tres_cenas_emissividade_oficial')}; emissividade única de 0,97: {c('arvore_50_tres_cenas_emissividade_unica')}",
               ["Só 3 cenas", f"cerca de {br(C['arvore_50_tres_cenas_emissividade_unica']['diferenca_C'][0] - C['arvore_50_tres_cenas_emissividade_oficial']['diferenca_C'][0])} °C", "item 03"]),
        "13": (f"{faixa([HQ['dif_cidade_C'], *HQ['ic95_C']], 2, True)}, hexágono `{nome_hex}`", [f"Emissividade de {br(HQ['emissividade_no_calculo'], 3)} no cálculo, contra {br(HQ['emissividade_mediana_da_cidade'], 3)} na mediana",
               f"em 3 cenas, cai de {br(HQ['dif_3_cenas_C'], 2, True)} °C para {br(HQ['dif_3_cenas_emissividade_unica_C'], 2, True)} °C"])}


def main() -> int:
    t0 = time.time()
    arg = sys.argv[1:]
    guardar = Path(arg.pop(arg.index("--guardar") + 1)) if "--guardar" in arg else None
    arg = [a for a in arg if a != "--guardar"]
    BASE = Path(arg[0]) if arg else RAIZ / "data" / "sprint3" / "c_superficie"
    REP = Path(arg[1]) if len(arg) > 1 else RAIZ / "reports" / "006-onde-a-cidade-esquenta.md"
    FAT = Path(arg[2]) if len(arg) > 2 else RAIZ / "reports" / "facts" / "propostas" / "S3C.md"
    falhas, total = [], 0

    def teste(nome: str, ok, detalhe="") -> None:
        nonlocal total
        total += 1
        if not ok:
            falhas.append(nome)
        print(("OK    " if ok else "FALHA ") + nome, "" if ok else f"[{str(detalhe)[:600]}]", flush=True)

    def perto(nome: str, a, b, tol: float) -> None:
        a, b = np.asarray(a, float), np.asarray(b, float)
        if a.shape != b.shape:
            return teste(nome, False, f"tamanhos {a.shape} e {b.shape}")
        d = np.where(np.isnan(a) & np.isnan(b), 0, abs(a - b))
        teste(nome, not (np.isnan(d).any() or d.max() > tol), f"maior diferenca {np.nanmax(d):.4f}, vazios diferentes {int(np.isnan(d).sum())}")

    # --- integridade do bruto
    ult = lambda p: sorted(BASE.glob(p))[-1]
    man = [json.loads(l) for l in ult("manifesto_landsat_*.jsonl").read_text(encoding="utf-8").splitlines()]
    aux = {p: json.loads(ult(f"manifesto_{p}_*.json").read_text(encoding="utf-8")) for p in ("worldcover", "dem", "s2", "emissividade", "mtl")}
    regs = man + [r for v in aux.values() for r in v]
    with ThreadPoolExecutor(8) as ex:
        somas = list(ex.map(lambda r: sha(BASE / r["arquivo"]), regs))
    ruins = [r["arquivo"] for r, s in zip(regs, somas) if s != r["sha256"]]
    teste(f"SHA-256 dos {len(regs)} arquivos brutos", not ruins, ruins[:3])
    mtl = json.loads(next((BASE / "raw").glob("mtl_*/*_MTL.json")).read_text(encoding="utf-8"))["LANDSAT_METADATA_FILE"]
    sp = mtl["LEVEL2_SURFACE_TEMPERATURE_PARAMETERS"]
    teste("escala oficial da temperatura no metadado do USGS", (float(sp["TEMPERATURE_MULT_BAND_ST_B10"]), float(sp["TEMPERATURE_ADD_BAND_ST_B10"])) == (0.00341802, 149.0), sp)

    # --- 1. refazer do bruto
    arq = {}
    for r in man:
        arq.setdefault(r["id"], {})[r["banda"]] = str(BASE / r["arquivo"])
    s2, em = {}, {}
    for r in aux["s2"]:
        s2.setdefault(r["id"][:26], {})[r["id"][27:]] = str(BASE / r["arquivo"])
    for r in aux["emissividade"]:
        em.setdefault(r["item"], {})[r["id"].rsplit("_", 1)[1]] = str(BASE / r["arquivo"])
    em = [v | {b: arq[k][b] for b in ("qa_pixel", "st", "st_qa")} | {"sat": k[:4]} for k, v in em.items()]
    chave = hashlib.sha256("".join([*somas, *(r["arquivo"] for r in regs), sha(MALHA), sha(Path(__file__))]).encode()).hexdigest()[:24]
    pronto = guardar / f"bruto_{chave}.pkl" if guardar else None
    procs = int(os.environ.get("S3C_PROCESSOS", max(2, min(8, (os.cpu_count() or 4) - 3))))
    base = str(BASE)
    g5 = ["dist_mar_km", "altitude10"]
    c5 = ["arvore10", "construido10", "agua10"] + g5
    tarefas = [("demais", (), {})]
    tarefas += [("posicoes", (c5,), {})]
    tarefas += [("modelo", a, k) for a, k in [
        (("principal", c5), {"aneis": True}), (("blocos_3km", c5), {"km": 3.0}), (("blocos_8km", c5), {"km": 8.0}), (("solo_exposto_separado", c5[:3] + ["solo10"] + g5), {}),
        (("referencia_arvore", ["construido10", "agua10", "solo10", "capim10"] + g5), {}), (("so_arvore_e_agua", ["arvore10", "agua10"]), {}), (("so_arvore", ["arvore10"]), {}), (("so_construido", ["construido10"]), {}),
        (("so_mar_e_altitude", g5), {}), (("so_cidade_construida", c5), {"filtro": "urbano"}), (("so_cidade_construida_3km", c5), {"filtro": "urbano", "km": 3.0}), (("a_mais_de_1_km_do_mar", c5), {"filtro": "longe"}),
        (("sem_pixels_de_agua", c5), {"y": "dif_sem_pixels_de_agua_C"}), (("tres_cenas_emissividade_oficial", c5), {"y": "dif_3_cenas_C"}), (("tres_cenas_emissividade_unica", c5), {"y": "dif_3_cenas_emissividade_unica_C"}),
        (("landsat_mesmas_cenas", ["ndvi_mesmas", "agua10"] + g5), {"y": "par"}), (("landsat_outras_cenas", ["ndvi_outras", "agua10"] + g5), {"y": "par"}), (("sentinel2", ["ndvi_s2_01", "agua10"] + g5), {"y": "par"})]]
    tarefas += [("contraste", (n,), {"y": y}) for n, y in [("arvore_50", "dif"), ("arvore_50_sem_mangue", "dif"), ("arvore_20_a_50_urbano", "dif"), ("arvore_20_a_50_sem_filtro_de_construido", "dif"), ("arvore_20_a_50_construido_60", "dif"),
                ("arvore_40", "dif"), ("arvore_70", "dif"), ("arvore_50_so_2013_2019", "antes"), ("arvore_50_so_2020_2026", "depois"), ("arvore_50_tres_cenas_emissividade_oficial", "dif_3_cenas_C"),
                ("arvore_50_tres_cenas_emissividade_unica", "dif_3_cenas_emissividade_unica_C"), ("arvore_50_sem_pixels_de_agua", "dif_sem_pixels_de_agua_C")]]
    B = pickle.loads(pronto.read_bytes()) if pronto and pronto.exists() else None
    g = {k: B[k] for k in ("hexes", "P", "n_pix", "den", "lon", "lat", "fora")} if B else grade()
    tabelas = [BASE / n for n in ("lst_h3_r9.parquet", "observacoes_h3_cena.parquet", "observacoes_outras_mascaras.parquet", "cenas.csv")]  # tudo o que abrir_tabelas e demais leem
    chave2 = hashlib.sha256("".join([*map(sha, tabelas), sha(Path(__file__))]).encode()).hexdigest()[:24]
    pronto2 = guardar / f"contas_{chave2}.pkl" if guardar else None
    contas_prontas = pickle.loads(pronto2.read_bytes()) if pronto2 and pronto2.exists() else None
    if contas_prontas:
        tarefas = []
    with ProcessPoolExecutor(procs, initializer=iniciar, initargs=(g,)) as ex:
        if B is None:
            fut = [ex.submit(refazer_cobertura, str(BASE / aux["worldcover"][0]["arquivo"]), str(BASE / aux["dem"][0]["arquivo"])), ex.submit(refazer_s2, list(s2.values())), ex.submit(refazer_emissividade, em)]
            ids = list(arq)
            feitas = ex.map(refazer_cena, [arq[i] for i in ids], chunksize=4)
        cont = [ex.submit(tarefa, base, *a) for a in tarefas]
        if B is None:
            B = g | {"cenas": dict(zip(ids, feitas)), "camadas": {k: v for f in fut for k, v in f.result().items()}}
            if pronto:
                tmp = pronto.with_suffix(f".{os.getpid()}")
                tmp.write_bytes(pickle.dumps(B))
                try:
                    tmp.replace(pronto)
                except OSError:
                    tmp.unlink()
        feito, erros = [], []
        for a, f in zip(tarefas, cont):
            try:
                feito.append((a[0], *f.result()))
            except Exception as e:  # tabela adulterada pode impedir a conta: e falha, nao quebra do teste
                erros.append(f"{a[0]} {a[1][:1]}: {type(e).__name__} {e}")
    if contas_prontas:
        feito = contas_prontas
    elif os.environ.get("S3C_GUARDAR_CONTAS") and pronto2 and not erros:
        pronto2.write_bytes(pickle.dumps(feito))
    teste("todas as contas puderam ser refeitas", not erros, erros[:3])

    # --- tabelas contra o bruto
    t = pd.read_parquet(BASE / "lst_h3_r9.parquet")
    c = pd.read_csv(BASE / "lst_h3_r9.csv", dtype={"h3_r9": str})
    cam = pd.read_parquet(BASE / "camadas_h3_r9.parquet")
    obs = pd.read_parquet(BASE / "observacoes_h3_cena.parquet")
    out = pd.read_parquet(BASE / "observacoes_outras_mascaras.parquet")
    cenas, usadas = pd.read_csv(BASE / "cenas.csv"), pd.read_csv(BASE / "cenas_usadas.csv")
    R = json.loads((BASE / "resultados.json").read_text(encoding="utf-8"))
    hx = list(B["hexes"])
    teste("2.479 hexagonos unicos, com centro no municipio (FACT-004)", len(t) == 2479 and t["h3_r9"].is_unique and set(t["h3_r9"]) == set(hx) and all(h3.get_resolution(k) == 9 for k in t["h3_r9"]), len(t))
    gr = pd.read_parquet(RAIZ / "data/sprint3/a_grade/grade_h3_r9.parquet", columns=["h3_r9", "centro_contido"])
    teste("mesmos hexagonos da frente S3-A", set(gr.loc[gr["centro_contido"], "h3_r9"]) == set(t["h3_r9"]))
    num = t.select_dtypes("number").columns
    teste("CSV igual ao parquet", list(c.columns) == list(t.columns) and (c["h3_r9"] == t["h3_r9"]).all() and np.allclose(c[num], t[num], atol=1e-6, equal_nan=True))
    t, cam = t.set_index("h3_r9").reindex(hx), cam.set_index("h3_r9").reindex(hx)
    perto("pixels por hexagono refeitos da malha do IBGE", cam["n_pixels"], B["n_pix"], 0)
    K = B["camadas"]
    for col in ("frac_arvore", "frac_mangue", "frac_construido", "frac_agua", "frac_herbacea_arbusto", "frac_solo_exposto", "altitude_m", "ndvi_s2", "emissividade", "dif_3_cenas_C", "dif_3_cenas_emissividade_unica_C"):
        perto(f"{col} refeita do bruto", cam[col], K[col], 0.002 if col != "altitude_m" else 0.01)
    perto("dist_mar_km refeita por outro metodo (folga de 200 m)", cam["dist_mar_km"], K["dist_mar_km"], 0.2)
    com = [k for k in cam.columns if k in t.columns]
    teste("camadas iguais em lst_h3_r9", len(com) == len(cam.columns) and all(np.allclose(cam[k], t[k], atol=1e-3, equal_nan=True) for k in com), [k for k in com if not np.allclose(cam[k], t[k], atol=1e-3, equal_nan=True)])
    teste("fracoes de cobertura somam 1", np.allclose(t[["frac_arvore", "frac_construido", "frac_agua", "frac_herbacea_arbusto", "frac_solo_exposto"]].sum(axis=1), 1, atol=2e-3))

    ci = cenas.set_index("id").reindex(B["cenas"])
    teste("413 passagens, as mesmas do manifesto", len(cenas) == len(B["cenas"]) == 413 and cenas["id"].is_unique and ci["data"].notna().all(), len(cenas))
    for col, tol in {"frac_limpa": 1e-3, "frac_valida": 1e-3, "lst_mediana_cidade_C": 2e-3, "lst_p05_C": 2e-3, "lst_p95_C": 2e-3, **{"frac_valida_" + v: 1e-3 for v in VARIANTES}}.items():
        perto(f"cenas.csv: {col} refeita do bruto", ci[col], [r.get(col, np.nan) for r in B["cenas"].values()], tol)
    fe = {k: r for k, r in B["cenas"].items() if "usa" in r}
    esp = pd.concat([pd.DataFrame({"h3_r9": np.array(hx)[r["usa"]], "id": i, "dif_cidade_C": (r["lst_C"] - r["lst_mediana_cidade_C"])[r["usa"]]} | {k: r[k][r["usa"]] for k in ("lst_C", "st_qa_K", "ndvi_landsat", "n_pixels_validos")})
                     for i, r in fe.items()], ignore_index=True)
    j = esp.merge(obs, on=["h3_r9", "id"], how="outer", suffixes=("", "_lido"), indicator=True)
    teste(f"observacoes: mesmos {len(esp)} pares hexagono e cena do bruto", (j["_merge"] == "both").all() and len(j) == len(obs), j["_merge"].value_counts().to_dict())
    j = j[j["_merge"] == "both"]
    for col in ("lst_C", "dif_cidade_C", "st_qa_K", "ndvi_landsat", "n_pixels_validos"):
        perto(f"observacoes: {col} refeita do bruto, com hexagonos de borda", j[col + "_lido"], j[col], 2e-3)
    e2 = pd.concat([pd.DataFrame({"h3_r9": hx, "id": i, "variante": v, "x": r[v]}).dropna() for i, r in fe.items() for v in VARIANTES if v in r], ignore_index=True)
    j2 = e2.merge(out, on=["h3_r9", "id", "variante"], how="outer")
    perto("observacoes com outras mascaras refeitas do bruto", j2["dif_cidade_C"], j2["x"], 2e-3)

    # --- 2. composicao por hexagono
    dt = pd.to_datetime(cenas["data"])
    boas = cenas[(cenas["frac_valida"] >= .5) & (cenas["lst_p05_C"] >= 22) & (dt.dt.month >= 7)]
    teste("cenas usadas: julho a dezembro, metade da cidade visivel, sem nuvem suspeita", sorted(usadas["id"]) == sorted(boas["id"]), (len(usadas), len(boas)))
    teste("data, ano, mes e satelite iguais aos do nome do arquivo USGS", all((x["id"].str.split("_").str[3] == x["data"].str.replace("-", "")).all() for x in (usadas, cenas, obs)) and
          (usadas["ano"] == usadas["id"].str[17:21].astype(int)).all() and (usadas["mes"] == usadas["id"].str[21:23].astype(int)).all() and all((x["satelite"].str[-1] == x["id"].str[3]).all() for x in (usadas, cenas)))
    teste("hora local perto de 9h45", cenas["datetime_utc"].str[11:16].between("12:40", "12:55").all())
    teste("primeira e ultima cena", set(t["primeira_cena"]) == {boas["data"].min()} and set(t["ultima_cena"]) == {boas["data"].max()})
    o = obs[obs["id"].isin(boas["id"])]
    q = o.groupby("h3_r9")
    med = q[["dif_cidade_C", "lst_C", "st_qa_K", "ndvi_landsat"]].median().reindex(hx)
    for a, b in (("dif_cidade_C",) * 2, ("lst_mediana_C", "lst_C"), ("st_qa_mediana_K", "st_qa_K"), ("ndvi_landsat",) * 2):
        perto(f"lst_h3_r9: {a} refeita das observacoes", t[a], med[b], 1e-3)
    no = q.size().reindex(hx).fillna(0)
    perto("lst_h3_r9: numero de observacoes", t["n_observacoes"], no, 0)
    iq = q["dif_cidade_C"].quantile([.25, .75]).unstack().reindex(hx)
    perto("lst_h3_r9: variacao entre cenas", t["dif_iqr_entre_cenas_C"], iq[.75] - iq[.25], 1e-3)
    sa = out[(out["variante"] == "sem_agua") & out["id"].isin(cenas.loc[(cenas["frac_valida_sem_agua"] >= .5) & (cenas["lst_p05_C"] >= 22) & (dt.dt.month >= 7), "id"])]
    perto("lst_h3_r9: diferenca sem pixels de agua", t["dif_sem_pixels_de_agua_C"], sa.groupby("h3_r9")["dif_cidade_C"].median().reindex(hx), 1e-3)
    teste("lst_h3_r9: sinalizadores", (t["poucas_observacoes"] == (no < 5)).all() and (t["tem_agua"] == (t["frac_agua"] > .05)).all() and (t["emissividade_baixa"] == (t["emissividade"] < .94)).all())
    # intervalo da mediana por formula exata (estatistica de ordem), sem sorteio
    from scipy.stats import binom
    lim = {k: np.full(len(hx), np.nan) for k in ("inf", "sup")}
    for i, v in enumerate(o.groupby("h3_r9")["dif_cidade_C"].apply(lambda s: np.sort(s.to_numpy())).reindex(hx)):
        n = len(v)
        ac = binom.sf((n - 1) // 2, n, np.arange(1, n + 1) / n)  # chance de a mediana reamostrada ficar ate o k-esimo valor
        lim["inf"][i], lim["sup"][i] = v[np.searchsorted(ac, .025)], v[min(np.searchsorted(ac, .975), n - 1)]
    for k in ("inf", "sup"):
        d = abs(t[f"dif_ic95_{k}_C"].to_numpy() - lim[k])
        teste(f"lst_h3_r9: limite {k}erior do IC95 refeito por formula", np.median(d) < 0.05 and np.percentile(d, 99) < 0.6, (np.median(d), np.percentile(d, 99), d.max()))
        q1 = int(np.argmax(t["dif_cidade_C"].to_numpy()))
        teste(f"ponto mais quente: limite {k}erior do IC95", d[q1] < 0.06, d[q1])

    # --- 3. resultados.json
    E = {"parametros": {"meses": [7, 12], "fracao_minima_cena": .5, "min_obs": 5, "bloco_km": 5.0, "reamostragens": 1000, "faixas_do_mapa_C": CORTES}, "contraste": {}}
    pos, sem_epoca = {"r2_urbano": [0], "construido_inf": [0]}, [0, 0]
    for f, nome, v in feito:
        if f == "posicoes":
            pos = v
        elif f == "demais":
            sem_epoca = v["sem_epoca"]
            ass = v["R"].pop("associacoes")
            E |= v["R"]
            E.setdefault("associacoes", {}).update(ass)
            perto("cenas_usadas: nivel da cidade em cada cena", usadas["nivel_C"], usadas["id"].map(v["nivel"]), 2e-3)
        elif f == "contraste":
            E["contraste"][nome] = v
        else:
            alvo = E.setdefault("associacoes", {})
            (alvo.setdefault("ndvi_por_0,1", {}) if nome in ("landsat_mesmas_cenas", "landsat_outras_cenas", "sentinel2") else alvo)[nome] = v
    for sec in sorted(set(E) | {k for k, v in R.items() if k != "leia"}):
        ruins, n = confere_folhas(E.get(sec, {}), R.get(sec, {}))
        teste(f"resultados.json: {sec} refeito ({n} valores)", not ruins, f"{len(ruins)}: " + "; ".join(ruins[:6]))
    pm = pd.read_csv(BASE / "cenas_por_mes_ano.csv").set_index(["contagem", "ano"])
    v = cenas[(cenas["frac_valida"] >= .5) & (cenas["lst_p05_C"] >= 22)]
    teste("cenas_por_mes_ano.csv refeito", all(int(pm.loc[(k, a), str(m)]) == int(((pd.to_datetime(x["data"]).dt.year == a) & (pd.to_datetime(x["data"]).dt.month == m)).sum())
          for k, x in (("validas", v), ("passagens", cenas)) for a in range(2013, 2027) for m in range(1, 13)))
    rp = json.loads((BASE / "resumo_processamento.json").read_text(encoding="utf-8"))
    teste("resumo_processamento.json", rp["pixels_municipio"] == int(B["den"].sum()) and rp["pixels_do_municipio_fora_da_grade"] == B["fora"] and rp["st_qa_max_K"] == 6 and rp["p05_minimo_C"] == 22, rp)
    teste("nome de coluna ou chave sem sugerir causa", not re.search(r"efeito|impacto|causa_", json.dumps({**R, "leia": ""}, ensure_ascii=False) + " ".join(t.columns)))

    # --- 4. report e fatos
    tx, fx = REP.read_text(encoding="utf-8"), FAT.read_text(encoding="utf-8")
    tab = {}
    for l in tx.splitlines():
        if l.startswith("|"):
            cel = [x.strip() for x in l.strip().strip("|").split("|")]
            tab.setdefault(cel[0], []).append(cel)
    ruins = []
    for nome, cel in linhas_do_report(R).items():
        lin = tab.get(nome, [])
        if len(lin) != 1 or lin[0][-len(cel):] != cel:
            ruins.append(f"{nome}: quer {cel}, tem {lin}")
    teste(f"report: {len(linhas_do_report(R))} linhas de tabela iguais a resultados.json", not ruins, ruins[:3])
    # texto corrido: todo algarismo vem de resultados.json, das contas abaixo ou da lista FIXAS
    HQ, C = R["hexagono_mais_quente"], R["contraste"]
    RX = R | {"ultima": boas["data"].max(), "datas": boas["data"].tolist(), "quente": t.loc[HQ["h3_r9"]] if HQ["h3_r9"] in t.index else t.iloc[0]}
    contas = frases_do_report(RX, rp)
    falta = [x for x in contas if x not in tx]
    teste(f"report: {len(contas)} trechos do texto iguais a resultados.json", not falta, falta)
    lo, hi = (br(100 * f(pos["r2_urbano"]), 0) for f in (min, max))
    seca = t["frac_agua"] < .05
    g1, g0 = (seca & (t["frac_arvore"] >= .5)).to_numpy(), (seca & (t["frac_arvore"] < .05) & (t["frac_construido"] >= .8)).to_numpy()
    dc = [[np.nanmedian(x[g1]) - np.nanmedian(x[g0]) for x in lado] for lado in K["por_cena"]]
    enc = [b - a for a, b in zip(*dc)]
    extra = [f"em outras posições, vai de {lo}% a {hi}%", "encolhe de 0,5 a 0,7 °C"]
    teste("report: faixa da cidade construida com os blocos em 9 posicoes", extra[0] in tx, (extra[0], pos["r2_urbano"]))
    teste("report: intervalo da construcao chega a incluir zero em outra posicao", min(pos["construido_inf"]) < 0 < max(pos["construido_inf"]), pos["construido_inf"])
    teste("report: peso da emissividade em cada cena", len(enc) == 3 and min(enc) >= .5 and max(enc) <= .7 and extra[1] in tx, enc)
    ia = R["anos"]["so_2024_a_2026_jul_a_set"]["ano_2026"]["ic95_C"]
    teste("report: segunda comparacao de 2026 fica mais larga sem a epoca", sem_epoca[1] - sem_epoca[0] > ia[1] - ia[0] and sem_epoca[0] < 0 < sem_epoca[1], sem_epoca)
    # tabela de cenas por mes, linha por linha
    dv = pd.to_datetime(v["data"])
    quer = {}
    for a in [*range(2013, 2027), None]:
        x, y = dv if a is None else dv[dv.dt.year == a], dt if a is None else dt[dt.dt.year == a]
        m = [int((x.dt.month == k).sum()) for k in range(1, 13)]
        quer["**Total**" if a is None else str(a)] = [str(k) if k else "·" for k in m] + ([f"**{len(x)}**", f"**{len(y)}**"] if a is None else [str(len(x)), str(len(y))])
    ruins = [f"{a}: quer {q}, tem {tab.get(a)}" for a, q in quer.items() if [l[1:] for l in tab.get(a, [])] != [q]]
    teste("report: tabela de cenas por mes, 14 anos e total", not ruins, ruins[:2])
    prontas = set(linhas_do_report(R)) | set(quer) | {"O que difere entre os lugares", "Tipo"}
    corrido = "\n".join(l for l in re.sub(r"(?s)```.*?```", "", tx.split("## Fontes e atribuição")[0]).splitlines() if not (l.startswith("|") and l.strip("| ").split("|")[0].strip() in prontas))
    corrido = re.sub(r"\*\*Testes:\*\*.*", "", corrido)
    solto = sobras(corrido, contas + extra, FIXAS)
    teste("report: nenhum numero do texto sem conferencia", not solto, solto)
    # tabela de fatos: valor inteiro e numeros da observacao, fato por fato
    lin = {m[1]: [x.strip() for x in m[0].strip("| ").split(" | ")] for m in re.finditer(r"(?m)^\| `NOVO-S3C-(\d\d)`.*$", fx)}
    ruins = [] if len(lin) == 13 else [f"{len(lin)} fatos"]
    for k, (val, ob) in valores_dos_fatos(RX, HQ["h3_r9"]).items():
        l = lin.get(k, [""] * 8)
        if l[2] != val:
            ruins.append(f"{k}: quer {val}, tem {l[2]}")
        ruins += [f"{k}: falta {x}" for x in ob if x not in l[7]] + [f"{k}: sem conferencia {x}" for x in sobras(l[7], ob, [])]
    teste("tabela de fatos: valor e observacao dos 13 fatos iguais a resultados.json", not ruins, ruins[:4])
    res = tx.split("## Em resumo")[1].split("\n## ")[0] if "## Em resumo" in tx else ""
    it = [re.sub(r"\*\*.*?\*\*", "", x) for x in re.split(r"\n\d\. ", res)[1:]]
    fr = [len(re.findall(r"[.!?](?:\s|$)", x)) for x in it]
    teste("resumo: 5 respostas de ate 4 frases, sem sigla nem termo tecnico", len(it) == 5 and max(fr, default=9) <= 4 and not re.search(r"\b[A-Z]{2,}\b|hex[aá]gono|mediana|emissividade|regress|intervalo|Landsat|modelo|pixel", res), fr)
    teste("resumo: avisa que nao e o ar e nao da numero para 2026", "não do ar" in res and not re.search(r"\d+,\d+", next((x for x in it if "2026" in x), "0,0")))
    ruins = [x.strip()[:90] for x in re.split(r"(?<=[.!?:|])\s", tx + "\n" + fx) if re.search(r"\b(reduz\w*|aumenta\w*|trocar\w*|provoca\w*|impactos?|efeitos?|causa[mr]?|graças a|resfria\w*|esfria\w*)\b", x, re.I) and not re.search(r"\bnão\b|\bnem\b", x, re.I)]
    teste("report e fatos: sem linguagem de causa", not ruins, ruins)
    teste("report marcado RASCUNHO", "RASCUNHO" in tx[:600])
    teste("report: CC BY 4.0 com link e alteracoes", "https://creativecommons.org/licenses/by/4.0/" in tx and "alteraç" in tx.lower())
    cit = dict(re.findall(r"`(?:data/sprint3/c_superficie/)?([\w.]+)` \(SHA-256 `([0-9a-f]{64})`\)", fx))
    ruins = [k for k, v in cit.items() if not (BASE / k).exists() or sha(BASE / k) != v]
    ruins += [v[:12] for v in re.findall(r"`([0-9a-f]{64})`", fx) if v not in set(cit.values()) | set(somas)]
    teste(f"SHA-256 citados na tabela de fatos ({len(cit)})", cit and not ruins, ruins)
    # --- git: nada de derivado com licenca pendente
    git = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "data/sprint3/c_superficie"], cwd=RAIZ, capture_output=True, text=True).stdout.split()
    ruins = [a for a in git if re.search(r"\.(parquet|png|npz)$|/raw/|lst_h3_r9|camadas_h3|/observacoes_", a)]
    teste("git: derivados com licenca pendente ficam de fora", git and not ruins, ruins or "git nao respondeu")
    alvos = [p for d in (RAIZ / "data/sprint3/c_superficie", Path(__file__).parent) for p in d.glob("*") if p.suffix in (".py", ".json", ".jsonl", ".csv")] + [REP, FAT]
    padrao = re.compile(rb"[A-Za-z]:[\\/]+Users|/c/Users|App" + rb"Data", re.I)
    ruins = [p.name for p in alvos if p.name != "07_testar.py" and padrao.search(p.read_bytes())]
    teste("nenhum caminho local nos arquivos", not ruins, ruins)
    ult8 = (Path(__file__).parent / "08_plantar_erros.py").read_text(encoding="utf-8").split("\ncasos = [")[1].split("]")[0].count(",") + 1
    n = total + 1
    teste("report: quantidade de testes e de erros plantados", f"{n} de {n} passaram" in tx and f"Plantamos {ult8} erros" in tx and f"os {ult8} foram detectados" in tx, (n, ult8))
    print(f"\n{total - len(falhas)}/{total} testes passaram em {time.time() - t0:.0f} s")
    return bool(falhas)


if __name__ == "__main__":
    sys.exit(main())

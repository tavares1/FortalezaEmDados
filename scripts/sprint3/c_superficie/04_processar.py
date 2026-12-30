# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy==2.6.0", "pandas==3.1.2", "pyarrow==25.0.1", "scipy==1.18.1", "requests==2.32.5", "geopandas==1.1.3", "shapely==2.2.0", "pyogrio==0.13.0", "pyproj==3.8.0", "h3==4.5.1"]
# ///
"""Aplica escala e mascaras, resume cada cena por hexagono H3 r9 e calcula as camadas explicativas.

    uv run scripts/sprint3/c_superficie/04_processar.py

Saidas: cenas.csv, observacoes_h3_cena.parquet, camadas_h3_r9.parquet, resumo_processamento.json
"""
import json
import sys

import h3
import numpy as np
import pandas as pd
import shapely
from pyproj import Transformer
from scipy import ndimage

from comum import (BIT_AGUA, EPSG, PIXEL, SAIDA, STQA_ESCALA, ceu_limpo, grade_alvo, lst_celsius, municipio, refletancia, sha)

STQA_MAX = 6.0      # K; escolhido depois de ver dados parciais. O vies frio cresce aos poucos e salta acima de 6 K.
                    # Com 5 K, 9 hexagonos da orla ficam com menos de 5 observacoes.
P05_MIN = 22.0      # C; percentil 5 abaixo disso indica nuvem nao detectada. Definido depois de ver as cenas:
                    # as recusadas vao ate 8,5 C e a mais fria das mantidas tem 27,5 C
FRAC_HEX = 0.5      # parte minima do hexagono com pixel valido
N_H3 = 2479         # FACT-004, centro contido

x0, y1, H, W = grade_alvo()
xs, ys = np.meshgrid(x0 + (np.arange(W) + 0.5) * PIXEL, y1 - (np.arange(H) + 0.5) * PIXEL)
mun = municipio(EPSG)
dentro = shapely.contains_xy(mun, xs, ys)
para_geo = Transformer.from_crs(EPSG, 4326, always_xy=True)

# --- hexagonos de centro contido (mesma definicao do FACT-004)
geo = municipio()
hexes = sorted(h3.h3shape_to_cells(h3.geo_to_h3shape(shapely.geometry.mapping(geo)), 9))
if len(hexes) != N_H3:
    raise SystemExit(f"ERRO: {len(hexes)} hexagonos; o FACT-004 diz {N_H3}")
idx = {c: i for i, c in enumerate(hexes)}
lon, lat = para_geo.transform(xs[dentro], ys[dentro])
hid = np.full((H, W), -1, dtype=np.int32)
hid[dentro] = [idx.get(h3.latlng_to_cell(a, o, 9), -1) for a, o in zip(lat, lon)]
n = len(hexes)
npix = np.bincount(hid[hid >= 0], minlength=n)


def media_hex(v: np.ndarray, ok: np.ndarray | None = None) -> np.ndarray:
    m = (hid >= 0) & np.isfinite(v) & (True if ok is None else ok)
    s, c = np.bincount(hid[m], v[m], n), np.bincount(hid[m], minlength=n)
    return np.where(c > 0, s / np.maximum(c, 1), np.nan)


def mediana_hex(v: np.ndarray, ok: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    m = (hid >= 0) & ok
    s = pd.Series(v[m]).groupby(hid[m])
    q, c = np.full(n, np.nan), np.zeros(n, int)
    a, b = s.median(), s.size()
    q[a.index], c[b.index] = a.values, b.values
    return q, c


def abrir(reg: dict) -> np.lib.npyio.NpzFile:
    arq = SAIDA / reg["arquivo"]
    if sha(arq.read_bytes()) != reg["sha256"]:
        raise SystemExit(f"ERRO: SHA-256 nao confere: {arq.name}")
    return np.load(arq)


def ultimo(nome: str) -> list[dict]:
    a = sorted(SAIDA.glob(f"manifesto_{nome}_*.json"))[-1]
    return json.loads(a.read_text(encoding="utf-8"))


# --- camadas que nao vem do Landsat
wc = abrir(ultimo("worldcover")[0])
wg = wc["geo"]


def classe(x, y):
    """Classe WorldCover no ponto (vizinho mais proximo)."""
    lo, la = para_geo.transform(x, y)
    j, i = np.floor((lo - wg[0]) / wg[2]).astype(int), np.floor((wg[1] - la) / wg[2]).astype(int)
    ok = (i >= 0) & (i < wc_m.shape[0]) & (j >= 0) & (j < wc_m.shape[1])
    r = np.zeros(x.shape, np.uint8)
    r[ok] = wc_m[i[ok], j[ok]]
    return r


wc_m = wc["m"]
cam = {"h3_r9": hexes, "n_pixels": npix}
sub = np.stack([classe(xs + dx, ys + dy) for dx in (-10, 0, 10) for dy in (-10, 0, 10)])
grupos = {"arvore": (10, 95), "construido": (50,), "agua": (80,), "herbacea_arbusto": (20, 30, 40, 90), "solo_exposto": (60,)}
if not np.isin(sub[:, dentro], [c for g in grupos.values() for c in g]).all():
    raise SystemExit("ERRO: classe WorldCover fora da lista")
fr = {k: np.isin(sub, v).mean(0).astype("float32") for k, v in grupos.items()}
for k, v in fr.items():
    cam["frac_" + k] = media_hex(v)

cam["frac_mangue"] = media_hex((sub == 95).mean(0).astype("float32"))

# mar = maior mancha de agua depois de apagar canais com menos de 600 m de largura
P = 60.0
gx, gy = np.meshgrid(np.arange(x0 - 9000, x0 + W * PIXEL + 9000, P), np.arange(y1 + 4500, y1 - H * PIXEL, -P))
agua = np.isin(classe(gx, gy), (80, 0))
nucleo = ndimage.binary_opening(agua, ndimage.generate_binary_structure(2, 1), iterations=5, border_value=0)
rot, _ = ndimage.label(nucleo)
mar = rot == np.bincount(rot[rot > 0]).argmax()
dist = ndimage.distance_transform_edt(~mar) * P / 1000
cj, ci = np.round((xs - gx[0, 0]) / P).astype(int), np.round((gy[0, 0] - ys) / P).astype(int)
cam["dist_mar_km"] = media_hex(dist[ci.clip(0, dist.shape[0] - 1), cj.clip(0, dist.shape[1] - 1)])

de = abrir(ultimo("dem")[0])
dg, dm = de["geo"], de["m"]
lo, la = para_geo.transform(xs, ys)
alt = dm[np.floor((dg[1] - la) / dg[2]).astype(int).clip(0, dm.shape[0] - 1), np.floor((lo - dg[0]) / dg[2]).astype(int).clip(0, dm.shape[1] - 1)]
cam["altitude_m"] = media_hex(np.where(alt < -5, np.nan, alt).astype(float))

s2 = {}
for r in ultimo("s2"):
    s2.setdefault(r["id"][:26], {})[r["id"][27:]] = abrir(r)
pilha = []
for i, b in s2.items():
    assert tuple(b["B04"]["geo"]) == (x0, y1 + 1e7, 10.0) and b["B04"]["m"].shape == (3 * H, 3 * W), i
    r, v = (np.where(b[k]["m"] == 0, np.nan, (b[k]["m"].astype("float32") - 1000) / 10000) for k in ("B04", "B08"))
    g = b["SCL"]["geo"]
    li = np.floor((g[1] - (y1 + 1e7 - (np.arange(3 * H) + 0.5) * 10)) / 20).astype(int)
    co = np.floor((x0 + (np.arange(3 * W) + 0.5) * 10 - g[0]) / 20).astype(int)
    limpo = np.isin(b["SCL"]["m"][np.ix_(li, co)], (4, 5, 6, 7))
    nd = np.where(limpo & (r + v > 0.02), (v - r) / (v + r), np.nan)
    pilha.append(np.clip(nd, -1, 1).reshape(H, 3, W, 3).transpose(0, 2, 1, 3).reshape(H, W, 9))
with np.errstate(all="ignore"):
    import warnings
    warnings.simplefilter("ignore", RuntimeWarning)
    cam["ndvi_s2"] = media_hex(np.nanmedian(np.stack([np.nanmean(p, axis=2) for p in pilha]), axis=0))

# --- peso da emissividade: ST refeita com emissividade unica, em 3 cenas (bandas intermediarias do USGS)
K = {"LC08": (774.8853, 1321.0789), "LC09": (799.0284, 1329.2405)}  # constantes termicas da banda 10, do MTL
EMIS_UNICA = 0.97
lote: dict[str, dict] = {}
for r in ultimo("emissividade"):
    lote.setdefault(r["item"], {})[r["id"].rsplit("_", 1)[1]] = abrir(r)["m"].astype("float64")
emis_h, tres_ofi, tres_fix = [], [], []

# --- cenas Landsat
man = sorted(SAIDA.glob("manifesto_landsat_*.jsonl"))[-1]
regs: dict[str, dict] = {}
for d in map(json.loads, man.read_text(encoding="utf-8").splitlines()):
    regs.setdefault(d["id"], {})[d["banda"]] = d
cat = pd.read_csv(SAIDA / "catalogo_cenas.csv", dtype=str).set_index("id")
cenas, obs, obs2 = [], [], []
fora_faixa = dict.fromkeys(("st", "red", "nir", "pixels"), 0)  # fora da faixa valida oficial (LSDS-1619, tab. 6-1)
for i, b in sorted(regs.items(), key=lambda t: cat.loc[t[0], "datetime_utc"]):
    c = cat.loc[i]
    limpo = ceu_limpo(abrir(b["qa_pixel"])["m"])
    linha = {"id": i, "datetime_utc": c["datetime_utc"], "data": c["data"], "satelite": c["satelite"], "categoria": c["categoria"],
             "nuvem_cena_pct": c["nuvem_cena_pct"], "frac_limpa": limpo[dentro].mean()}
    if {"st", "st_qa", "red", "nir"} <= set(b):
        lst = lst_celsius(abrir(b["st"])["m"])
        qk = abrir(b["st_qa"])["m"]
        inc = np.where(qk == -9999, np.nan, qk.astype("float32") * STQA_ESCALA)
        ok = limpo & np.isfinite(lst)
        val = ok & (inc <= STQA_MAX)
        red, nir = refletancia(abrir(b["red"])["m"]), refletancia(abrir(b["nir"])["m"])
        nd = np.where(ok & (red + nir > 0.02), (nir - red) / (nir + red), np.nan)
        m = val & dentro
        if i in lote:
            z = lote[i]
            e, tr, up, dn, at = z["emis"] * 1e-4, z["trad"] * 1e-3, z["urad"] * 1e-3, z["drad"] * 1e-3, z["atran"] * 1e-4
            k1, k2 = K[i[:4]]
            bom = m & (z["emis"] > 0) & (z["trad"] > 0)
            sup = np.where(bom, (tr - up) / at, np.nan)

            def planck(em):
                return k2 / np.log(k1 / ((sup - (1 - em) * dn) / em) + 1) - 273.15

            refeita, unica = planck(np.where(bom, e, np.nan)), planck(EMIS_UNICA)
            erro = np.nanpercentile(np.abs(refeita - lst - np.nanmedian(refeita - lst)), 99)
            if erro > 0.2:
                raise SystemExit(f"ERRO: a ST refeita difere da oficial em {i}: {erro:.2f}")
            emis_h.append(media_hex(np.where(bom, e, np.nan)))
            tres_ofi.append(mediana_hex(refeita, bom)[0] - np.median(refeita[bom]))
            tres_fix.append(mediana_hex(unica, bom)[0] - np.median(unica[bom]))
        linha |= {"frac_valida": m.sum() / dentro.sum(), "st_qa_mediana_K": np.nanmedian(inc[ok & dentro]) if (ok & dentro).any() else np.nan,
                  "frac_limpa_com_st_qa_alto": 1 - m.sum() / max((ok & dentro).sum(), 1)}
        if m.any():
            med = float(np.median(lst[m]))
            linha |= {"lst_mediana_cidade_C": med, "lst_p05_C": np.percentile(lst[m], 5), "lst_p95_C": np.percentile(lst[m], 95)}
            q, cont = mediana_hex(lst, val & dentro)
            u = cont >= FRAC_HEX * npix
            qi = mediana_hex(inc, val & dentro)[0]
            ndh = media_hex(np.clip(nd, -1, 1), val & dentro)
            k = np.flatnonzero(u)
            obs.append(pd.DataFrame({"h3_r9": np.array(hexes)[k], "id": i, "data": c["data"], "lst_C": q[k], "dif_cidade_C": q[k] - med,
                                     "ndvi_landsat": ndh[k], "st_qa_K": qi[k], "n_pixels_validos": cont[k]}))
            # mesma conta com outras mascaras, para medir a sensibilidade
            qa = abrir(b["qa_pixel"])["m"]
            terra = (qa >> BIT_AGUA) & 1 == 0
            conf = (qa >> 8) & 3  # confianca de nuvem: 1 baixa, 2 media, 3 alta
            for nome, v in {"corte_5K": ok & (inc <= 5), "sem_corte": ok, "sem_agua": val & terra, "sem_agua_nem_nuvem_media": val & terra & (conf < 2)}.items():
                v2 = v & dentro
                linha[f"frac_valida_{nome}"] = v2.sum() / dentro.sum()
                if not v2.any():
                    continue
                med2 = float(np.median(lst[v2]))
                q2, c2 = mediana_hex(lst, v2)
                k = np.flatnonzero(c2 >= FRAC_HEX * npix)
                obs2.append(pd.DataFrame({"h3_r9": np.array(hexes)[k], "id": i, "variante": nome, "dif_cidade_C": (q2[k] - med2).astype("float32")}))
            fora_faixa["st"] += int(((abrir(b["st"])["m"][m] < 293) | (abrir(b["st"])["m"][m] > 61440)).sum())
            for n_b in ("red", "nir"):
                v_b = abrir(b[n_b])["m"][m]
                fora_faixa[n_b] += int(((v_b < 7273) | (v_b > 43636)).sum())
            fora_faixa["pixels"] += int(m.sum())
    cenas.append(linha)
if len(emis_h) != 3:
    raise SystemExit("ERRO: faltam cenas com banda de emissividade")
cam["emissividade"] = np.nanmedian(emis_h, axis=0)
cam["dif_3_cenas_C"], cam["dif_3_cenas_emissividade_unica_C"] = np.nanmedian(tres_ofi, axis=0), np.nanmedian(tres_fix, axis=0)
cenas, obs, cam = pd.DataFrame(cenas), pd.concat(obs, ignore_index=True), pd.DataFrame(cam)
cenas["suspeita_nuvem"] = cenas["lst_p05_C"] < P05_MIN
cenas.round(4).to_csv(SAIDA / "cenas.csv", index=False)
obs.astype({c: "float32" for c in ("lst_C", "dif_cidade_C", "ndvi_landsat", "st_qa_K")}).to_parquet(SAIDA / "observacoes_h3_cena.parquet", index=False)
pd.concat(obs2, ignore_index=True).to_parquet(SAIDA / "observacoes_outras_mascaras.parquet", index=False)
cam.to_parquet(SAIDA / "camadas_h3_r9.parquet", index=False)
json.dump({"st_qa_max_K": STQA_MAX, "p05_minimo_C": P05_MIN, "fracao_minima_hexagono": FRAC_HEX, "hexagonos": n, "pixels_municipio": int(dentro.sum()),
           "pixels_por_hexagono": [int(npix.min()), float(np.median(npix)), int(npix.max())], "passagens_lidas": len(cenas),
           "pixels_do_municipio_fora_da_grade": int((dentro & (hid < 0)).sum()), "pixels_usados_fora_da_faixa_oficial": fora_faixa, "emissividade_unica": EMIS_UNICA,
           "manifesto": man.name}, open(SAIDA / "resumo_processamento.json", "w"), indent=1)
print(cam.describe().T.round(2).to_string())
print(cenas.dropna(subset=["frac_valida"]).drop(columns=["id", "categoria"]).round(2).to_string())

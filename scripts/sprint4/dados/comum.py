"""Funções da frente `dados`: população por hexágono, quintos de renda e distância em linha reta."""
import json
from pathlib import Path
import h3
import numpy as np
import pandas as pd
from pyproj import Transformer
from scipy.spatial import cKDTree

RAIZ = Path(__file__).resolve().parents[3]
DIR = RAIZ / "data/sprint4/dados"
RAW = DIR / "raw"
T = Transformer.from_crs(4674, 31984, always_xy=True)
CORTES = (500, 800, 1000)


def populacao():
    g = pd.read_parquet(RAIZ / "data/sprint3/a_grade/exposicao_h3_r9_publica.parquet")
    g = g[g.publicacao == "publicado"].reset_index(drop=True)
    pop = g.pop_dasimetrica.astype(float).to_numpy()
    o = np.argsort(g.renda_resp_media.to_numpy(), kind="stable")
    q = np.empty(len(g), int)
    q[o] = np.clip(np.ceil(pop[o].cumsum() / pop.sum() * 5), 1, 5)  # quintos da população, por renda do lugar
    ll = np.array([h3.cell_to_latlng(c) for c in g.h3_r9])
    return g, pop, q, np.c_[T.transform(ll[:, 1], ll[:, 0])]


def camada(nome):
    fs = json.loads((RAW / nome).read_text("utf-8"))["features"]
    xy = []
    for f in fs:
        c = f["geometry"]["coordinates"]
        xy.append((c if f["geometry"]["type"] == "Point" else c[0])[:2])
    xy = np.array(xy, float)
    return [f["properties"] for f in fs], np.c_[T.transform(xy[:, 0], xy[:, 1])]


def dist(origens, pontos):
    return cKDTree(pontos).query(origens)[0]


def cobertura(d, pop, q, corte):
    """% da população com ponto até `corte` metros: total e quintos de renda 1 (menor) a 5 (maior)."""
    dentro = d <= corte
    return [100 * pop[dentro].sum() / pop.sum()] + [100 * pop[dentro & (q == j)].sum() / pop[q == j].sum() for j in range(1, 6)]

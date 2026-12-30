# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy==2.6.0", "pandas==3.1.2", "pyarrow==25.0.1", "requests==2.32.5", "matplotlib==3.11.2", "geopandas==1.1.3", "shapely==2.2.0", "pyogrio==0.13.0", "pyproj==3.8.0", "h3==4.5.1"]
# ///
"""Mapa da diferenca de temperatura de superficie (azul-cinza-vermelho, legivel por daltonicos).

    uv run scripts/sprint3/c_superficie/06_mapa.py
"""
import json

import h3
import matplotlib

matplotlib.use("Agg")
import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Patch
from shapely.geometry import Polygon

from comum import SAIDA, municipio

t = pd.read_parquet(SAIDA / "lst_h3_r9.parquet")
R = json.loads((SAIDA / "resultados.json").read_text(encoding="utf-8"))
g = gpd.GeoDataFrame(t, geometry=[Polygon([(o, a) for a, o in h3.cell_to_boundary(c)]) for c in t["h3_r9"]], crs=4326).to_crs(31984)
mun = gpd.GeoSeries([municipio()], crs=4674).to_crs(31984)
cortes = [-20, -6, -4, -2, -0.5, 0.5, 1, 1.5, 20]
cores = ["#0d366b", "#256abf", "#6da7ec", "#a6c8f4", "#e4e4e2", "#fbd0b9", "#f29a76", "#d9482b"]  # o vermelho extremo e bem mais claro que o azul extremo, e leva um ponto preto
rot = ["mais de 6 °C mais fria", "4 a 6 °C mais fria", "2 a 4 °C mais fria", "0,5 a 2 °C mais fria", "perto da mediana (±0,5 °C)",
       "0,5 a 1 °C mais quente", "1 a 1,5 °C mais quente", "mais de 1,5 °C mais quente"]
plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": "#222222"})
fig, ax = plt.subplots(figsize=(11, 9.6), dpi=170)
fig.subplots_adjust(left=0.02, right=0.98, top=0.88, bottom=0.12)
bom = ~g["poucas_observacoes"]
g[bom].plot(ax=ax, column="dif_cidade_C", cmap=ListedColormap(cores), norm=BoundaryNorm(cortes, 8), linewidth=0.15, edgecolor="white")
quente = g[bom & (g["dif_cidade_C"] >= 1.5)].geometry.centroid
ax.scatter(quente.x, quente.y, s=3.2, c="black", linewidths=0, zorder=3)
if (~bom).any():
    g[~bom].plot(ax=ax, color="white", edgecolor="#777777", hatch="////", linewidth=0.3)
mun.boundary.plot(ax=ax, color="#444444", linewidth=0.8)
n = np.histogram(g.loc[bom, "dif_cidade_C"], cortes)[0]
from matplotlib.legend_handler import HandlerTuple
from matplotlib.lines import Line2D
leg = [Patch(fc=c, ec="#999999", lw=0.4, label=f"{r}  ({k})") for c, r, k in list(zip(cores, rot, n))[::-1]]
ponto = Line2D([], [], marker="o", ls="", ms=3.2, c="black")
nomes = [p.get_label() for p in leg]
leg = [(leg[0], ponto)] + leg[1:]
if (~bom).any():
    leg.append(Patch(fc="white", ec="#777777", hatch="////"))
    nomes.append(f"menos de 5 observações  ({(~bom).sum()})")
x0, y0, x1, y1 = mun.total_bounds
ax.set_xlim(x0 - 9800, x1 + 1500)
ax.legend(leg, nomes, handler_map={tuple: HandlerTuple(ndivide=1)}, loc="upper left", bbox_to_anchor=(0.0, 0.66), frameon=False, fontsize=8.5, title="Superfície em relação à mediana\nda cidade na mesma cena\n(número de hexágonos)\nATENÇÃO: as faixas não têm a mesma\nlargura. As quentes são mais estreitas.", title_fontsize=9, alignment="left")
marcas = gpd.GeoSeries(gpd.points_from_xy([-38.4965, -38.532, -38.4965, -38.435], [-3.7585, -3.776, -3.829, -3.786]), crs=4326).to_crs(31984)
for p, nome in zip(marcas, ("Parque do Cocó", "Aeroporto", "Lagoa da Messejana", "Dunas da Sabiaguaba")):
    ax.plot(p.x, p.y, "o", ms=4, mfc="white", mec="black", mew=0.9)
    ax.annotate(nome, (p.x, p.y), xytext=(6, 5), textcoords="offset points", fontsize=8.5, bbox=dict(fc="white", ec="none", alpha=0.8, pad=1))
hm = R["hexagono_mais_quente"]["h3_r9"]
p = g.loc[g["h3_r9"] == hm].geometry.iloc[0].centroid
ax.annotate("valor em dúvida\n(ver o report 006)", (p.x, p.y), xytext=(x0 + 200, y1 - 100), fontsize=8.5, ha="center", va="center", arrowprops=dict(arrowstyle="-", color="black", lw=0.8))
ax.text(x0 + 0.72 * (x1 - x0), y1 - 1200, "Oceano Atlântico", style="italic", color="#555555", fontsize=10)
bx, by = x0 - 9000, y0 + 900
ax.plot([bx, bx + 5000], [by, by], color="#222222", lw=2)
ax.text(bx + 2500, by + 250, "5 km", ha="center", fontsize=9)
ax.annotate("N", (bx + 6800, by + 1700), (bx + 6800, by - 100), ha="center", fontsize=10, arrowprops=dict(arrowstyle="->", color="#222222"))
ax.set_axis_off()
d0, d1 = (pd.to_datetime(t[c].iloc[0]).strftime("%d/%m/%Y") for c in ("primeira_cena", "ultima_cena"))
fig.text(0.03, 0.955, "Fortaleza: onde a superfície esquenta mais numa manhã de céu limpo", fontsize=15, weight="bold")
fig.text(0.03, 0.905, f"Temperatura do chão e dos telhados vista por satélite, por volta das 9h45. NÃO é a temperatura do ar nem a sensação térmica.\n"
         f"Mediana de {R['cenas']['validas_na_estacao']} cenas de julho a dezembro, entre {d0} e {d1}. Hexágonos H3 de cerca de 0,13 km².", fontsize=9.5, color="#444444", va="center")
fig.text(0.03, 0.045, "RASCUNHO, aguardando Legal Gate. Fonte: Landsat 8/9 Collection 2 Level-2, courtesy of the U.S. Geological Survey, via Microsoft Planetary Computer. Limite: IBGE, Malha Municipal 2022.\n"
         "Grade: H3 (Uber). Cálculos: Fortaleza em Dados, 29/12/2026. Na praia, nos rios e nas lagoas, o hexágono mistura água e chão. O resultado descreve condições do lugar, não as pessoas que vivem nele.", fontsize=7.5, color="#444444", va="center")
fig.savefig(SAIDA / "mapa_lst_h3_r9.png")
print("ok", dict(zip(rot, n.tolist())))

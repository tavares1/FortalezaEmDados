# /// script
# requires-python = ">=3.11"
# dependencies = ["shapely==2.1.0", "numpy==2.1.3"]
# ///
"""Mapa base leve: contorno e bairros simplificados sem abrir buraco entre vizinhos. Limite: 60 KB."""
import json, math
from pathlib import Path
import shapely
from shapely.geometry import shape

DIR = Path(__file__).resolve().parents[3] / "data/sprint4/dados"
fs = json.loads((DIR / "raw/fm_bairros.geojson").read_text("utf-8"))["features"]
geo = shapely.set_precision([shape(f["geometry"]).buffer(0) for f in fs], 1e-6)
LARG = 1000
uni = shapely.union_all(geo); x0, y0, x1, y1 = uni.bounds
kx = LARG / (x1 - x0); ky = kx / math.cos(math.radians((y0 + y1) / 2)); alt = round((y1 - y0) * ky, 1)
tela = shapely.transform(geo, lambda a: (a - [x0, y1]) * [kx, -ky])


def caminho(g):
    s = ""
    for p in shapely.get_parts(g):
        if p.area < 1: continue
        for r in [p.exterior, *p.interiors]:
            if shapely.Polygon(r).area < 1: continue
            s += "M" + "L".join(f"{x:.1f},{y:.1f}".replace(".0,", ",").removesuffix(".0") for x, y in list(r.coords)[:-1]) + "Z"
    return s


simp = shapely.coverage_simplify(tela, 2.0)
cont = shapely.union_all(shapely.set_precision(simp, 0.01)).buffer(0.3).buffer(-0.3)
ordem = sorted(range(len(fs)), key=lambda i: fs[i]["properties"]["Nome"])
sai = {"fonte": "Prefeitura de Fortaleza, Fortaleza em Mapas (Ipplan). Contornos simplificados.", "consulta": "2026-12-29",
       "viewBox": f"0 0 {LARG} {alt}",
       "projecao": {"nota": "x=(lon-lon0)*kx; y=(lat0-lat)*ky", "lon0": x0, "lat0": y1, "kx": kx, "ky": ky},
       "contorno": caminho(cont),
       "bairros": [{"id": fs[i]["properties"]["Código do  Bairro"], "nome": fs[i]["properties"]["Nome"], "d": caminho(simp[i])} for i in ordem]}
b = json.dumps(sai, ensure_ascii=False, separators=(",", ":")).encode()
(DIR / "mapa_base.json").write_bytes(b)
print(len(b), "bytes;", len(fs), "bairros; cobertura válida:", shapely.coverage_is_valid(tela), "; área mudou %.2f%%" % (100 * (cont.area / shapely.union_all(tela).area - 1)))
assert len(b) <= 60_000 and all(x["d"] for x in sai["bairros"])

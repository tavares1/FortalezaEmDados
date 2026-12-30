# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy==2.6.0", "requests==2.32.5", "geopandas==1.1.3", "shapely==2.2.0", "pyogrio==0.13.0", "pyproj==3.8.0"]
# ///
"""Lista as cenas Landsat 8/9 C2 L2 que cobrem Fortaleza (STAC do Planetary Computer, acesso anonimo).

    uv run scripts/sprint3/c_superficie/01_catalogo.py
"""
import csv
import json
from collections import Counter, defaultdict

from shapely.geometry import shape

from comum import BRUTO, SAIDA, STAC, agora, municipio, pedir, sha

mun = municipio(4326)
corpo = {"collections": ["landsat-c2-l2"], "bbox": list(mun.bounds), "limit": 250,
         "datetime": "2013-01-01T00:00:00Z/2026-12-31T23:59:59Z",
         "query": {"platform": {"in": ["landsat-8", "landsat-9"]}}}
itens, url, paginas = [], STAC + "/search", 0
while True:
    d = json.loads(pedir(url, corpo)[0])
    itens += d["features"]
    paginas += 1
    prox = [k for k in d.get("links", []) if k["rel"] == "next"]
    if not prox or not d["features"]:
        break
    url, corpo = prox[0]["href"], prox[0].get("body", corpo)

linhas = []
for f in itens:
    p, a = f["properties"], f["assets"]
    linhas.append({"id": f["id"], "datetime_utc": p["datetime"], "data": p["datetime"][:10], "satelite": p["platform"],
                   "orbita": p["landsat:wrs_path"], "linha": p["landsat:wrs_row"], "categoria": p.get("landsat:collection_category"),
                   "nuvem_cena_pct": p.get("eo:cloud_cover"), "epsg": p.get("proj:code") or p.get("proj:epsg"),
                   "fracao_municipio": round(shape(f["geometry"]).intersection(mun).area / mun.area, 4),
                   "tem_st": "lwir11" in a and "qa" in a,
                   **{f"url_{n}": a[k]["href"] if k in a else "" for n, k in
                      (("qa_pixel", "qa_pixel"), ("st", "lwir11"), ("st_qa", "qa"), ("red", "red"), ("nir", "nir08"))}})
if len({l["id"] for l in linhas}) != len(linhas):
    raise SystemExit("ERRO: cenas repetidas no catalogo")
# Uma passagem = mesma data e mesma orbita. Fica a linha WRS que cobre o municipio; depois, categoria T1 antes de T2.
grupos = defaultdict(list)
for l in linhas:
    grupos[(l["data"], l["orbita"])].append(l)
for g in grupos.values():
    g.sort(key=lambda l: (-round(l["fracao_municipio"], 2), l["categoria"] != "T1", not l["tem_st"], l["id"]))
    for i, l in enumerate(g):
        l["escolhida"] = i == 0
linhas.sort(key=lambda l: l["datetime_utc"])
selo = agora().replace("-", "").replace(":", "")
(BRUTO / selo).mkdir(parents=True)
bruto = json.dumps(itens).encode()
(BRUTO / selo / "stac_itens.json").write_bytes(bruto)
with open(SAIDA / "catalogo_cenas.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, linhas[0].keys())
    w.writeheader()
    w.writerows(linhas)
(SAIDA / f"manifesto_catalogo_{selo}.json").write_text(json.dumps(
    {"url": STAC + "/search", "coletado_em_utc": agora(), "paginas": paginas, "licenca": "ver manifesto_landsat", "itens": len(itens),
     "arquivo": f"raw/{selo}/stac_itens.json", "bytes": len(bruto), "sha256": sha(bruto)}, indent=1), encoding="utf-8")
esc = [l for l in linhas if l["escolhida"]]
print("itens", len(itens), "passagens", len(esc), "sem ST", sum(not l["tem_st"] for l in esc))
print("orbita/linha", Counter((l["orbita"], l["linha"]) for l in esc))
print("epsg", Counter(l["epsg"] for l in esc), "categoria", Counter(l["categoria"] for l in esc))
print("fracao do municipio, minimo por orbita", {o: min(l["fracao_municipio"] for l in esc if l["orbita"] == o) for o in {l["orbita"] for l in esc}})
print("por ano", sorted(Counter(l["data"][:4] for l in esc).items()))

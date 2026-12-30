# /// script
# requires-python = ">=3.11"
# dependencies = ["geopandas==1.1.3", "pandas==2.3.3", "pyarrow==25.0.1", "shapely==2.2.0", "pyogrio==0.13.0", "pyproj==3.8.0", "h3==4.5.1"]
# ///
"""Grade H3 de Fortaleza (res 8, 9 e 10) sobre a Malha Municipal IBGE 2022.

    uv run scripts/sprint3/a_grade/grade.py

Entram todos os hexagonos que tocam o municipio; centro_contido marca os que tem o
centro dentro. Bairro, territorio e SER vem da base da Sprint 2 (malha municipal,
limite Ipece), por area.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import geopandas as gpd
import h3
import pandas as pd
import shapely
from pyproj import Geod
from shapely.geometry import Polygon

RAIZ = Path(__file__).resolve().parents[3]
BASE = RAIZ / "data" / "sprint3" / "a_grade"
CANON = RAIZ / "data" / "sprint2" / "canonico"
URB = RAIZ / "data" / "sprint1" / "recalc" / "fortaleza_areas_urbanizadas_2022.geojson"
URB_SHA256 = "4817773d3bb5783feae784fb2e134bdc1358e424960c07beaa076d8e3832929f"
GEOD = Geod(ellps="GRS80")
# FACT-004, por centro contido e por intersecao: (municipio, area urbanizada)
FACT004 = {8: ((356, 283), (419, 393)), 9: ((2479, 1972), (2661, 2388)), 10: ((17376, 13846), (17868, 15199))}


def hexagono(c: str) -> Polygon:
    return Polygon([(lng, lat) for lat, lng in h3.cell_to_boundary(c)])


def area_geodesica(g) -> float:
    return abs(GEOD.geometry_area_perimeter(g)[0])


def celulas(geom, res: int) -> tuple[set[str], set[str]]:
    forma = h3.geo_to_h3shape(shapely.geometry.mapping(geom))
    return set(h3.h3shape_to_cells(forma, res)), set(h3.h3shape_to_cells_experimental(forma, res, contain="overlap"))


def bairros() -> gpd.GeoDataFrame:
    b = gpd.read_parquet(CANON / "dim_bairro.parquet")
    b = b[b["is_current"].astype(str) == "True"][["bairro_id", "nome_oficial", "geometry"]]
    r = pd.read_csv(CANON / "rel_bairro_territorio_regional.csv", dtype=str)[["bairro_id", "territorio_id", "regional_id"]]
    s = pd.read_csv(CANON / "dim_regional.csv", dtype=str)
    s = s[s["is_current"] == "True"][["regional_id", "ser_numero"]].dropna()
    s["ser_numero"] = s["ser_numero"].astype(float).astype(int)
    b["bairro_id"] = b["bairro_id"].astype(str)
    b = b.merge(r, on="bairro_id", validate="1:1").merge(s, on="regional_id", validate="m:1")
    assert len(b) == 121 and b["ser_numero"].nunique() == 12
    return b


def predominante(rel: pd.DataFrame, col: str) -> pd.DataFrame:
    t = rel.groupby(["h3", col], as_index=False)["frac"].sum()
    t = t.sort_values(["h3", "frac", col], ascending=[True, False, True])
    n = t.groupby("h3").size()
    t = t.drop_duplicates("h3").set_index("h3")
    return pd.DataFrame({col: t[col], f"{col}_frac": t["frac"].round(6), f"{col}_n": n})


def main() -> int:
    mun = gpd.read_parquet(BASE / "raw" / "insumos" / "municipio.parquet")
    limite = mun.geometry.iloc[0]
    urb = None
    if URB.exists():
        if hashlib.sha256(URB.read_bytes()).hexdigest() != URB_SHA256:
            raise ValueError("recorte da area urbanizada (Sprint 1) com SHA-256 diferente do registrado")
        urb = gpd.read_file(URB).geometry.iloc[0]
    b = bairros()
    b_utm = b.to_crs(31984)
    resumo, rels = {}, []
    for res in (8, 9, 10):
        centro, toca = celulas(limite, res)
        g = gpd.GeoDataFrame({"h3": sorted(toca)}, geometry=[hexagono(c) for c in sorted(toca)], crs=4674)
        g["centro_contido"] = g["h3"].isin(centro)
        g["area_m2"] = [round(area_geodesica(x), 2) for x in g.geometry]
        dentro = shapely.intersection(g.geometry.values, limite)
        g["area_municipio_m2"] = [round(area_geodesica(x), 2) if x.geom_type != "GeometryCollection" else
                                  round(sum(area_geodesica(p) for p in x.geoms if p.area), 2) for x in dentro]
        g["frac_municipio"] = (g["area_municipio_m2"] / g["area_m2"]).clip(upper=1).round(6)
        contagem = {"municipio_centro": len(centro), "municipio_intersecao": len(toca)}
        esperado = {"municipio_centro": FACT004[res][0][0], "municipio_intersecao": FACT004[res][1][0]}
        if urb is not None:
            partes = [celulas(p, res) for p in getattr(urb, "geoms", [urb])]
            contagem["urbanizada_centro"] = len(set().union(*(p[0] for p in partes)))
            contagem["urbanizada_intersecao"] = len(set().union(*(p[1] for p in partes)))
            esperado["urbanizada_centro"], esperado["urbanizada_intersecao"] = FACT004[res][0][1], FACT004[res][1][1]
        if contagem != esperado:
            raise ValueError(f"res {res}: {contagem} difere do FACT-004 {esperado}")

        # fracoes por bairro sobre a area do hexagono coberta pela malha de bairros
        o = gpd.overlay(g[["h3", "geometry"]].to_crs(31984), b_utm, how="intersection", keep_geom_type=True)
        o["a"] = o.geometry.area
        rel = o.groupby(["h3", "bairro_id", "nome_oficial", "territorio_id", "regional_id", "ser_numero"], as_index=False)["a"].sum()
        rel = rel[rel["a"] > 1]  # descarta residuos de borda menores que 1 m2
        rel["frac"] = rel["a"] / rel.groupby("h3")["a"].transform("sum")
        for col in ("bairro_id", "territorio_id", "ser_numero"):
            g = g.merge(predominante(rel, col), left_on="h3", right_index=True, how="left")
        g = g.merge(b[["bairro_id", "nome_oficial"]].rename(columns={"nome_oficial": "bairro_nome"}), on="bairro_id", how="left")
        g = g.rename(columns={"h3": f"h3_r{res}", "ser_numero": "ser", "ser_numero_frac": "ser_frac", "ser_numero_n": "ser_n"})
        g["ser"] = g["ser"].astype("Int64")
        for c in ("bairro_id_n", "territorio_id_n", "ser_n"):
            g[c] = g[c].fillna(0).astype(int)
        if res > 8:
            g["h3_pai"] = [h3.cell_to_parent(c, res - 1) for c in g[f"h3_r{res}"]]
        g = g[[c for c in g.columns if c != "geometry"] + ["geometry"]]
        g.to_parquet(BASE / f"grade_h3_r{res}.parquet", index=False)
        g.drop(columns="geometry").to_csv(BASE / f"grade_h3_r{res}.csv", index=False, encoding="utf-8", lineterminator="\n")
        rel.insert(0, "res", res)
        rels.append(rel.rename(columns={"a": "area_utm_m2", "nome_oficial": "bairro_nome", "ser_numero": "ser"}))
        resumo[f"r{res}"] = {
            **contagem, "confere_fact_004": True,
            "area_municipio_somada_km2": round(g["area_municipio_m2"].sum() / 1e6, 4),
            "area_media_hexagono_m2": round(g["area_m2"].mean(), 1),
            "hexagonos_sem_bairro": int(g["bairro_id"].isna().sum()),
            "hexagonos_em_um_so_bairro": int((g["bairro_id_n"] == 1).sum()),
            "hexagonos_com_bairro_predominante_abaixo_de_80pct": int((g["bairro_id_frac"] < 0.8).sum()),
            "hexagonos_em_mais_de_uma_ser": int((g["ser_n"] > 1).sum())}
        print(res, resumo[f"r{res}"], flush=True)
    r = pd.concat(rels, ignore_index=True)
    r["frac"], r["area_utm_m2"] = r["frac"].round(6), r["area_utm_m2"].round(2)
    r.to_parquet(BASE / "rel_h3_bairro.parquet", index=False)
    resumo["area_urbanizada_conferida"] = urb is not None
    (BASE / "grade_resumo.json").write_text(json.dumps(resumo, ensure_ascii=False, indent=2) + "\n", "utf-8")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())

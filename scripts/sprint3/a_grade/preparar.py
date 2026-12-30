# /// script
# requires-python = ">=3.11"
# dependencies = ["geopandas==1.1.3", "pandas==2.3.3", "pyarrow==25.0.1", "shapely==2.2.0", "pyogrio==0.13.0", "pyproj==3.8.0"]
# ///
"""Recorta Fortaleza dos arquivos nacionais e grava insumos em raw/insumos/ (nao versionado).

    uv run scripts/sprint3/a_grade/preparar.py

Confere o SHA-256 de cada bruto com o manifesto. 'X' (sigilo do IBGE) vira nulo e e
contado: nunca vira zero.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import sys
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import geopandas as gpd
import pandas as pd

BASE = Path(__file__).resolve().parents[3] / "data" / "sprint3" / "a_grade"
MUN = "2304400"
INS = BASE / "raw" / "insumos"
RAIZ_CANON = BASE.parents[1] / "sprint2" / "canonico"

# tabela: (fonte, chave, colunas). O nome final das colunas e o codigo do IBGE.
SETOR = {
    "setor_basico": ["CD_BAIRRO", "CD_SIT", "CD_TIPO", "V0001", "V0002", "V0003", "V0004", "V0007", "V0008", "V0009"],
    "setor_demografia": ["V01006", "V01031", "V01040", "V01041"],
    "setor_domicilio1": ["V00001", "V00005", "V00006", "V00007"],
    "setor_renda": ["V06001", "V06004", "V06006"],
    "setor_entorno_moradores": ["V05230", "V05231", "V05232", "V05233", "V05234"],
    "setor_domicilio2": ["V00111", "V00199", "V00200", "V00201"],
    "setor_alfabetizacao": ["V00653", "V00654", "V00655", "V00656"],
}
BAIRRO = {
    "bairro_basico": ["NM_BAIRRO", "V0001", "V0003", "V0007"],
    "bairro_demografia": ["V01006", "V01031", "V01040", "V01041"],
    "bairro_domicilio2": ["V00111", "V00199", "V00200", "V00201"],
    "bairro_alfabetizacao": ["V00656"],
}
TEXTO = {"CD_BAIRRO", "CD_SIT", "CD_TIPO", "NM_BAIRRO"}


def fonte(fid: str) -> Path:
    """Caminho da coleta mais recente da fonte, com SHA-256 conferido."""
    man = json.loads((BASE / "manifesto_coleta.json").read_text("utf-8"))
    e = [c for c in man["coletas"] if c["id"] == fid][-1]
    p = BASE / e["arquivo"]
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    if h != e.get("extrato_sha256", e["sha256"]):
        raise ValueError(f"SHA-256 diferente do manifesto: {fid}")
    return p


def ler(fid: str, colunas: list[str]) -> tuple[str, pd.DataFrame]:
    p = fonte(fid)
    linhas = []
    if p.suffix == ".zip":
        z = zipfile.ZipFile(p)
        nome = next(n for n in z.namelist() if n.lower().endswith(".csv"))
        f = io.TextIOWrapper(z.open(nome), "latin-1", newline="")
    else:
        f = p.open(encoding="utf-8", newline="")
    with f:
        r = csv.reader(f, delimiter=";")
        cab = [c.strip().upper() for c in next(r)]
        chave = next(i for i, c in enumerate(cab) if c in ("CD_SETOR", "SETOR", "CD_BAIRRO"))
        idx = [cab.index(c) for c in colunas]
        for x in r:
            if x and x[chave].startswith(MUN):
                linhas.append([x[chave], *(x[i] for i in idx)])
    return fid, pd.DataFrame(linhas, columns=["id", *colunas])


def numero(s: pd.Series) -> pd.Series:
    """Texto do IBGE em numero. 'X' e vazio viram nulo; qualquer outro texto e erro."""
    t = s.str.strip()
    nulo = t.isin(["X", "x", "", "."])
    return pd.to_numeric(t.where(~nulo).str.replace(",", ".", regex=False), errors="raise")


def main() -> int:
    INS.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=4) as ex:
        res = dict(ex.map(ler, [*SETOR, *BAIRRO], [*SETOR.values(), *BAIRRO.values()]))
    sigilo = {}
    for alvo, grupo in (("setor", SETOR), ("bairro", BAIRRO)):
        t = None
        for fid, cols in grupo.items():
            d = res[fid]
            assert d["id"].is_unique and len(d), fid
            for c in cols:
                if c not in TEXTO:
                    sigilo[f"{alvo}.{c}"] = {"X": int(d[c].str.strip().str.upper().eq("X").sum()), "linhas": len(d),
                                             "vazio_ou_ponto": int(d[c].str.strip().isin(["", "."]).sum())}
                    d[c] = numero(d[c])
            t = d if t is None else t.merge(d, on="id", how="left", validate="1:1")
        t.to_parquet(INS / f"{alvo}.parquet", index=False)
        print(alvo, t.shape)
    (INS / "sigilo.json").write_text(json.dumps(sigilo, indent=1), "utf-8")

    g = gpd.read_file(fonte("setores_ce"), where=f"CD_MUN = '{MUN}'")[["CD_SETOR", "geometry"]]
    g.rename(columns={"CD_SETOR": "id"}).to_parquet(INS / "setor_geo.parquet", index=False)
    m = gpd.read_file("zip://" + fonte("malha_municipal_ce").as_posix())
    m = m[m["CD_MUN"] == MUN][["CD_MUN", "NM_MUN", "AREA_KM2", "geometry"]]
    assert len(m) == 1 and len(g) == 4408 and g.crs.to_epsg() == m.crs.to_epsg() == 4674
    m.to_parquet(INS / "municipio.parquet", index=False)

    with zipfile.ZipFile(fonte("coordenadas_enderecos")) as z:
        e = pd.read_csv(z.open(MUN + ".csv"), sep=";", dtype={"COD_MUN": str})
    assert e["COD_MUN"].eq(MUN).all()
    e[["COD_ESPECIE", "LATITUDE", "LONGITUDE", "NV_GEO_COORD"]].to_parquet(INS / "enderecos.parquet", index=False)
    print("setores", len(g), "enderecos", len(e))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())

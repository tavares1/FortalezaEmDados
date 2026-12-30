# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "pandas==2.2.3",
#   "numpy==2.2.1",
#   "pyarrow==18.1.0",
# ]
# ///
"""
Sprint 3-B — Construção das séries climáticas diárias de Fortaleza, auditoria de
completude anual, detecção de mudanças de coordenadas/altitude/esquema e cálculo
de viés entre fontes (sem emendar estação com reanálise).

Entradas: data/sprint3/b_clima/manifesto_fontes.json + data/sprint3/b_clima/raw/
Saídas:
  data/sprint3/b_clima/series/*.csv e *.parquet
  data/sprint3/b_clima/auditoria/completude_anual.csv
  data/sprint3/b_clima/auditoria/mudancas_metadados.csv
  data/sprint3/b_clima/auditoria/vies_entre_fontes.csv
  data/sprint3/b_clima/auditoria/vies_mensal_era5_estacoes.csv
  data/sprint3/b_clima/auditoria/resumo_series.json
"""
from __future__ import annotations

import hashlib
import json
import re
import zlib
from pathlib import Path

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = REPO_ROOT / "data" / "sprint3" / "b_clima"
MANIFEST_PATH = DATA_DIR / "manifesto_fontes.json"
SERIES_DIR = DATA_DIR / "series"
AUDIT_DIR = DATA_DIR / "auditoria"

MIN_HOURLY_OBS = 18  # critério mínimo de horas válidas por dia local (alinhado ao Protocolo PMF/WMO)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_manifest_file(rec: dict) -> Path:
    rel = rec.get("raw_relpath")
    if not rel:
        raise FileNotFoundError(f"Fonte {rec.get('id')} sem arquivo salvo.")
    p = DATA_DIR / rel
    if not p.exists():
        raise FileNotFoundError(f"Arquivo ausente: {p}")
    expected = rec.get("sha256")
    if expected:
        actual = sha256_file(p)
        if actual != expected:
            raise ValueError(f"SHA-256 divergente em {rec['id']}: esperado {expected}, obtido {actual}")
    return p


def rh_from_temp_dewp(t_c: pd.Series, td_c: pd.Series) -> pd.Series:
    """Umidade relativa (%) via aproximação de Magnus-Tetens (Alduchov & Eskridge 1996)."""
    a, b = 17.625, 243.04
    rh = 100.0 * np.exp((a * td_c) / (b + td_c) - (a * t_c) / (b + t_c))
    return rh.clip(lower=0.0, upper=100.0)


def load_openmeteo(manifest: dict, prefix: str) -> tuple[pd.DataFrame, dict]:
    frames = []
    meta = {}
    for fid, rec in sorted(manifest["fontes"].items()):
        if not fid.startswith(prefix) or not rec.get("saved"):
            continue
        p = verify_manifest_file(rec)
        js = json.loads(p.read_text(encoding="utf-8"))
        meta[fid] = {
            "latitude": js.get("latitude"),
            "longitude": js.get("longitude"),
            "elevation": js.get("elevation"),
            "timezone": js.get("timezone"),
        }
        d = js["daily"]
        df = pd.DataFrame({
            "date": pd.to_datetime(d["time"]),
            "tmax_c": d.get("temperature_2m_max"),
            "tmin_c": d.get("temperature_2m_min"),
            "tmean_c": d.get("temperature_2m_mean"),
            "rh_mean_pct": d.get("relative_humidity_2m_mean"),
            "rh_max_pct": d.get("relative_humidity_2m_max"),
            "rh_min_pct": d.get("relative_humidity_2m_min"),
            "prcp_mm": d.get("precipitation_sum"),
            "wind_kmh": d.get("wind_speed_10m_mean"),
            "rad_mj_m2": d.get("shortwave_radiation_sum"),
            "app_tmax_c": d.get("apparent_temperature_max"),
            "app_tmean_c": d.get("apparent_temperature_mean"),
        })
        frames.append(df)
    if not frames:
        return pd.DataFrame(), meta
    out = pd.concat(frames, ignore_index=True).drop_duplicates(subset=["date"]).sort_values("date").reset_index(drop=True)
    return out, meta


def load_gsod(manifest: dict, label: str) -> tuple[pd.DataFrame, list[dict]]:
    frames = []
    meta_rows = []
    prefix = f"noaa_gsod_{label}_"
    for fid, rec in sorted(manifest["fontes"].items()):
        if not fid.startswith(prefix) or not rec.get("saved"):
            continue
        p = verify_manifest_file(rec)
        df = pd.read_csv(p, dtype=str)
        if df.empty:
            continue
        yr = int(fid.split("_")[-1])
        lats = df["LATITUDE"].dropna().unique().tolist()
        lons = df["LONGITUDE"].dropna().unique().tolist()
        elevs = df["ELEVATION"].dropna().unique().tolist()
        names = df["NAME"].dropna().unique().tolist()
        meta_rows.append({
            "fonte": f"gsod_{label}",
            "ano": yr,
            "lat": lats[0] if lats else None,
            "lon": lons[0] if lons else None,
            "alt_m": elevs[0] if elevs else None,
            "nome": names[0] if names else None,
            "n_rows": len(df),
        })

        def parse_num(col: str, miss: float) -> pd.Series:
            s = pd.to_numeric(df[col].str.strip(), errors="coerce")
            return s.where(s < miss - 0.05)

        t_f = parse_num("TEMP", 9999.9)
        td_f = parse_num("DEWP", 9999.9)
        tmax_f = parse_num("MAX", 9999.9)
        tmin_f = parse_num("MIN", 9999.9)
        prcp_in = parse_num("PRCP", 99.99)
        wdsp_kt = parse_num("WDSP", 999.9)

        t_c = (t_f - 32.0) * 5.0 / 9.0
        td_c = (td_f - 32.0) * 5.0 / 9.0
        tmax_c = (tmax_f - 32.0) * 5.0 / 9.0
        tmin_c = (tmin_f - 32.0) * 5.0 / 9.0
        prcp_mm = prcp_in * 25.4
        rh_pct = rh_from_temp_dewp(t_c, td_c)
        wind_kmh = wdsp_kt * 1.852

        frames.append(pd.DataFrame({
            "date": pd.to_datetime(df["DATE"]),
            "tmax_c": tmax_c,
            "tmin_c": tmin_c,
            "tmean_c": t_c,
            "rh_mean_pct": rh_pct,
            "prcp_mm": prcp_mm,
            "wind_kmh": wind_kmh,
            "temp_obs_n": pd.to_numeric(df["TEMP_ATTRIBUTES"].str.strip(), errors="coerce"),
            "max_flag": df["MAX_ATTRIBUTES"].fillna("").str.strip(),
            "min_flag": df["MIN_ATTRIBUTES"].fillna("").str.strip(),
            "prcp_flag": df["PRCP_ATTRIBUTES"].fillna("").str.strip(),
        }))
    if not frames:
        return pd.DataFrame(), meta_rows
    out = pd.concat(frames, ignore_index=True).drop_duplicates(subset=["date"]).sort_values("date").reset_index(drop=True)
    # Sanity physical bounds for Fortaleza (coastal equatorial): 10 to 45 C
    for c in ("tmax_c", "tmin_c", "tmean_c"):
        out.loc[(out[c] < 10.0) | (out[c] > 45.0), c] = np.nan
    out.loc[out["tmax_c"] < out["tmin_c"], ["tmax_c", "tmin_c"]] = np.nan
    return out, meta_rows


def load_iem_sbfz(manifest: dict) -> pd.DataFrame:
    frames = []
    for fid, rec in sorted(manifest["fontes"].items()):
        if not fid.startswith("iem_sbfz_") or not rec.get("saved"):
            continue
        p = verify_manifest_file(rec)
        df = pd.read_csv(p, na_values=["M", "T", ""])
        if df.empty:
            continue
        frames.append(df)
    if not frames:
        return pd.DataFrame()
    raw = pd.concat(frames, ignore_index=True)
    raw["dt"] = pd.to_datetime(raw["valid"], errors="coerce")
    raw = raw.dropna(subset=["dt"]).drop_duplicates(subset=["dt"]).sort_values("dt")
    for c in ("tmpc", "dwpc", "relh", "p01m", "sknt"):
        if c in raw.columns:
            raw[c] = pd.to_numeric(raw[c], errors="coerce")
    # Physical filter on hourly METAR (Fortaleza never <14C or >44C)
    raw.loc[(raw["tmpc"] < 14.0) | (raw["tmpc"] > 44.0), "tmpc"] = np.nan
    raw.loc[(raw["relh"] < 5.0) | (raw["relh"] > 100.0), "relh"] = np.nan
    raw["date"] = raw["dt"].dt.floor("D")
    raw["hour"] = raw["dt"].dt.hour

    # Deduplicate to 1 mean per local hour so sub-hourly SPECI don't weight storms
    hourly = raw.groupby(["date", "hour"], as_index=False).agg(
        tmpc=("tmpc", "mean"),
        tmax_h=("tmpc", "max"),
        tmin_h=("tmpc", "min"),
        relh=("relh", "mean"),
        sknt=("sknt", "mean"),
        p01m=("p01m", "max"),
    )
    daily = hourly.groupby("date", as_index=False).agg(
        n_horas_t=("tmpc", "count"),
        tmean_c=("tmpc", "mean"),
        tmax_c=("tmax_h", "max"),
        tmin_c=("tmin_h", "min"),
        n_horas_rh=("relh", "count"),
        rh_mean_pct=("relh", "mean"),
        wind_kmh=("sknt", lambda s: s.mean() * 1.852),
        prcp_mm=("p01m", "sum"),
        n_horas_prcp=("p01m", "count"),
    )
    # Require >= MIN_HOURLY_OBS valid local hours for daily T and RH
    daily.loc[daily["n_horas_t"] < MIN_HOURLY_OBS, ["tmean_c", "tmax_c", "tmin_c"]] = np.nan
    daily.loc[daily["n_horas_rh"] < MIN_HOURLY_OBS, "rh_mean_pct"] = np.nan
    daily.loc[daily["n_horas_prcp"] < MIN_HOURLY_OBS, "prcp_mm"] = np.nan
    return daily.sort_values("date").reset_index(drop=True)


def _read_inmet_csv_bytes(path: Path) -> bytes:
    raw = path.read_bytes()
    if raw.startswith((b"REGI", b"Regi")):
        return raw
    return zlib.decompress(raw, -zlib.MAX_WBITS)


def load_inmet_a305(manifest: dict) -> tuple[pd.DataFrame, list[dict]]:
    hourly_frames = []
    meta_rows = []
    decomp_dir = DATA_DIR / "raw" / "inmet_a305_csv"
    decomp_dir.mkdir(parents=True, exist_ok=True)

    for fid, rec in sorted(manifest["fontes"].items()):
        if not fid.startswith("inmet_a305_") or not rec.get("saved"):
            continue
        p = verify_manifest_file(rec)
        yr = int(fid.split("_")[-1])
        csv_bytes = _read_inmet_csv_bytes(p)
        # Save decompressed CSV copy in raw/ (non-destructive) for easy audit
        out_csv = decomp_dir / f"A305_{yr}.csv"
        if not out_csv.exists():
            out_csv.write_bytes(csv_bytes)

        text = csv_bytes.decode("latin1")
        lines = text.splitlines()
        meta = {}
        for ln in lines[:8]:
            parts = ln.split(";")
            if len(parts) >= 2:
                k = parts[0].strip().upper().rstrip(":")
                meta[k] = parts[1].strip()
        meta_rows.append({
            "fonte": "inmet_a305",
            "ano": yr,
            "lat": meta.get("LATITUDE"),
            "lon": meta.get("LONGITUDE"),
            "alt_m": meta.get("ALTITUDE"),
            "nome": meta.get("ESTAÇÃO") or meta.get("ESTACAO"),
            "n_rows": max(0, len(lines) - 9),
            "csv_sha256": hashlib.sha256(csv_bytes).hexdigest(),
        })

        if len(lines) <= 9:
            continue
        header = [c.strip() for c in lines[8].split(";")]
        # Parse data lines
        rows = []
        for ln in lines[9:]:
            if not ln.strip():
                continue
            vals = ln.split(";")
            if len(vals) < 16:
                continue
            d_str = vals[0].strip().replace("/", "-")
            h_str = vals[1].strip().replace(" UTC", "").replace(":", "")
            if len(h_str) == 4:
                hh = int(h_str[:2])
            elif len(h_str) == 2:
                hh = int(h_str)
            else:
                continue
            rows.append((d_str, hh, vals[2], vals[7], vals[9], vals[10], vals[15], vals[18] if len(vals) > 18 else ""))
        if not rows:
            continue
        df = pd.DataFrame(rows, columns=["d_str", "hh", "prcp", "t_bulbo", "t_max_h", "t_min_h", "rh", "wind_ms"])
        for c in ("prcp", "t_bulbo", "t_max_h", "t_min_h", "rh", "wind_ms"):
            df[c] = pd.to_numeric(df[c].str.replace(",", ".", regex=False).str.strip(), errors="coerce")
            df.loc[df[c] <= -999, c] = np.nan
        # Physical filters
        for c in ("t_bulbo", "t_max_h", "t_min_h"):
            df.loc[(df[c] < 14.0) | (df[c] > 44.0), c] = np.nan
        df.loc[(df["rh"] < 5.0) | (df["rh"] > 100.0), "rh"] = np.nan
        df.loc[(df["prcp"] < 0.0) | (df["prcp"] > 300.0), "prcp"] = np.nan
        # Convert UTC to America/Fortaleza (UTC-3, no DST in Ceará)
        dt_utc = pd.to_datetime(df["d_str"], errors="coerce") + pd.to_timedelta(df["hh"], unit="h")
        df["dt_local"] = dt_utc - pd.Timedelta(hours=3)
        df = df.dropna(subset=["dt_local"])
        df["date"] = df["dt_local"].dt.floor("D")
        hourly_frames.append(df[["date", "t_bulbo", "t_max_h", "t_min_h", "rh", "prcp", "wind_ms"]])

    if not hourly_frames:
        return pd.DataFrame(), meta_rows
    all_h = pd.concat(hourly_frames, ignore_index=True)
    # Use max(t_max_h, t_bulbo) and min(t_min_h, t_bulbo) for hourly extremes
    all_h["tmax_use"] = all_h[["t_max_h", "t_bulbo"]].max(axis=1)
    all_h["tmin_use"] = all_h[["t_min_h", "t_bulbo"]].min(axis=1)
    daily = all_h.groupby("date", as_index=False).agg(
        n_horas_t=("t_bulbo", "count"),
        tmean_c=("t_bulbo", "mean"),
        tmax_c=("tmax_use", "max"),
        tmin_c=("tmin_use", "min"),
        n_horas_rh=("rh", "count"),
        rh_mean_pct=("rh", "mean"),
        n_horas_prcp=("prcp", "count"),
        prcp_mm=("prcp", "sum"),
        wind_kmh=("wind_ms", lambda s: s.mean() * 3.6),
    )
    daily.loc[daily["n_horas_t"] < MIN_HOURLY_OBS, ["tmean_c", "tmax_c", "tmin_c"]] = np.nan
    daily.loc[daily["n_horas_rh"] < MIN_HOURLY_OBS, "rh_mean_pct"] = np.nan
    daily.loc[daily["n_horas_prcp"] < MIN_HOURLY_OBS, "prcp_mm"] = np.nan
    return daily.sort_values("date").reset_index(drop=True), meta_rows


def load_ghcnd(manifest: dict, fid: str) -> pd.DataFrame:
    rec = manifest["fontes"].get(fid)
    if not rec or not rec.get("saved"):
        return pd.DataFrame()
    p = verify_manifest_file(rec)
    records: dict[str, dict[str, float]] = {}
    for ln in p.read_text(encoding="utf-8", errors="ignore").splitlines():
        if len(ln) < 269:
            continue
        yr = int(ln[11:15])
        mo = int(ln[15:17])
        elem = ln[17:21]
        if elem not in ("TMAX", "TMIN", "TAVG", "PRCP"):
            continue
        for day in range(1, 32):
            pos = 21 + (day - 1) * 8
            val = int(ln[pos:pos + 5])
            qflag = ln[pos + 6:pos + 7]
            if val == -9999 or qflag.strip():
                continue
            dkey = f"{yr:04d}-{mo:02d}-{day:02d}"
            records.setdefault(dkey, {})[elem] = val / 10.0
    if not records:
        return pd.DataFrame()
    rows = []
    for dkey, vals in sorted(records.items()):
        ts = pd.to_datetime(dkey, errors="coerce")
        if pd.isna(ts):
            continue
        rows.append({
            "date": ts,
            "tmax_c": vals.get("TMAX", np.nan),
            "tmin_c": vals.get("TMIN", np.nan),
            "tmean_c": vals.get("TAVG", np.nan),
            "prcp_mm": vals.get("PRCP", np.nan),
        })
    df = pd.DataFrame(rows).sort_values("date").reset_index(drop=True)
    # Physical filter
    for c in ("tmax_c", "tmin_c", "tmean_c"):
        df.loc[(df[c] < 10.0) | (df[c] > 45.0), c] = np.nan
    return df


def compute_completeness(sources: dict[str, pd.DataFrame]) -> pd.DataFrame:
    rows = []
    for name, df in sources.items():
        if df.empty:
            continue
        tmp = df.copy()
        tmp["ano"] = tmp["date"].dt.year
        for yr, g in tmp.groupby("ano"):
            days_in_yr = 362 if yr == 2026 else (366 if (yr % 4 == 0 and (yr % 100 != 0 or yr % 400 == 0)) else 365)
            row = {
                "fonte": name,
                "ano": int(yr),
                "dias_calendario": days_in_yr,
                "dias_tmean": int(g["tmean_c"].notna().sum()) if "tmean_c" in g else 0,
                "dias_tmax": int(g["tmax_c"].notna().sum()) if "tmax_c" in g else 0,
                "dias_tmin": int(g["tmin_c"].notna().sum()) if "tmin_c" in g else 0,
                "dias_rh": int(g["rh_mean_pct"].notna().sum()) if "rh_mean_pct" in g else 0,
                "dias_prcp": int(g["prcp_mm"].notna().sum()) if "prcp_mm" in g else 0,
            }
            row["pct_tmean"] = round(100.0 * row["dias_tmean"] / days_in_yr, 1)
            row["pct_tmax"] = round(100.0 * row["dias_tmax"] / days_in_yr, 1)
            row["pct_tmin"] = round(100.0 * row["dias_tmin"] / days_in_yr, 1)
            row["pct_rh"] = round(100.0 * row["dias_rh"] / days_in_yr, 1)
            row["pct_prcp"] = round(100.0 * row["dias_prcp"] / days_in_yr, 1)
            rows.append(row)
    return pd.DataFrame(rows)


def compute_bias(sources: dict[str, pd.DataFrame]) -> tuple[pd.DataFrame, pd.DataFrame]:
    pairs = [
        ("era5_sbfz", "iem_sbfz"),
        ("era5_sbfz", "gsod_sbfz"),
        ("era5_sbfz", "inmet_a305"),
        ("era5land_pici", "inmet_a305"),
        ("era5land_pici", "iem_sbfz"),
        ("era5land_pici", "gsod_sbfz"),
        ("era5_sbfz", "era5land_pici"),
        ("gsod_sbfz", "iem_sbfz"),
        ("inmet_a305", "gsod_sbfz"),
        ("inmet_a305", "iem_sbfz"),
        ("era5_sbfz", "ghcnd_82397"),
        ("era5land_pici", "ghcnd_82397"),
        ("era5_sbfz", "gsod_inmet82397"),
    ]
    vars_check = ["tmean_c", "tmax_c", "tmin_c", "rh_mean_pct", "prcp_mm"]
    rows = []
    monthly_rows = []
    for a, b in pairs:
        if a not in sources or b not in sources or sources[a].empty or sources[b].empty:
            continue
        da = sources[a]
        db = sources[b]
        merged = da.merge(db, on="date", suffixes=("_a", "_b"))
        if merged.empty:
            continue
        for v in vars_check:
            ca, cb = f"{v}_a", f"{v}_b"
            if ca not in merged.columns or cb not in merged.columns:
                continue
            sub = merged[["date", ca, cb]].dropna()
            if len(sub) < 30:
                continue
            diff = sub[ca] - sub[cb]
            r_val = float(sub[ca].corr(sub[cb])) if sub[ca].std() > 0 and sub[cb].std() > 0 else np.nan
            rows.append({
                "fonte_a": a,
                "fonte_b": b,
                "variavel": v,
                "n_dias": int(len(sub)),
                "inicio": sub["date"].min().strftime("%Y-%m-%d"),
                "fim": sub["date"].max().strftime("%Y-%m-%d"),
                "media_a": round(float(sub[ca].mean()), 3),
                "media_b": round(float(sub[cb].mean()), 3),
                "vies_medio_a_menos_b": round(float(diff.mean()), 3),
                "vies_mediano_a_menos_b": round(float(diff.median()), 3),
                "mae": round(float(diff.abs().mean()), 3),
                "rmse": round(float(np.sqrt((diff ** 2).mean())), 3),
                "pearson_r": round(r_val, 4) if not np.isnan(r_val) else None,
            })
            # Monthly bias for key ERA5 vs station comparisons
            if (a, b) in (("era5_sbfz", "iem_sbfz"), ("era5_sbfz", "inmet_a305"), ("era5land_pici", "inmet_a305"), ("era5land_pici", "iem_sbfz")) and v in ("tmean_c", "tmax_c", "tmin_c"):
                sub["mes"] = sub["date"].dt.month
                for mo, g in sub.groupby("mes"):
                    d_mo = g[ca] - g[cb]
                    monthly_rows.append({
                        "fonte_a": a,
                        "fonte_b": b,
                        "variavel": v,
                        "mes": int(mo),
                        "n_dias": int(len(g)),
                        "vies_medio": round(float(d_mo.mean()), 3),
                        "std_diff": round(float(d_mo.std()), 3),
                    })
    return pd.DataFrame(rows), pd.DataFrame(monthly_rows)


def main() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    SERIES_DIR.mkdir(parents=True, exist_ok=True)
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)

    era5, era5_meta = load_openmeteo(manifest, "openmeteo_era5_")
    era5land, era5land_meta = load_openmeteo(manifest, "openmeteo_era5land_")
    gsod_sbfz, gsod_sbfz_meta = load_gsod(manifest, "sbfz")
    gsod_82397, gsod_82397_meta = load_gsod(manifest, "inmet82397")
    iem_sbfz = load_iem_sbfz(manifest)
    inmet_a305, a305_meta = load_inmet_a305(manifest)
    ghcnd_82397 = load_ghcnd(manifest, "noaa_ghcnd_82397")
    ghcnd_escola = load_ghcnd(manifest, "noaa_ghcnd_escola_reg")

    sources = {
        "era5_sbfz": era5,
        "era5land_pici": era5land,
        "gsod_sbfz": gsod_sbfz,
        "iem_sbfz": iem_sbfz,
        "inmet_a305": inmet_a305,
        "ghcnd_82397": ghcnd_82397,
        "ghcnd_escola_reg": ghcnd_escola,
        "gsod_inmet82397": gsod_82397,
    }

    summary = {}
    for name, df in sources.items():
        if df.empty:
            print(f"[{name}] VAZIO", flush=True)
            continue
        df.to_csv(SERIES_DIR / f"{name}_diario.csv", index=False, encoding="utf-8")
        df.to_parquet(SERIES_DIR / f"{name}_diario.parquet", index=False)
        summary[name] = {
            "n_rows": int(len(df)),
            "min_date": df["date"].min().strftime("%Y-%m-%d"),
            "max_date": df["date"].max().strftime("%Y-%m-%d"),
            "valid_tmean": int(df["tmean_c"].notna().sum()) if "tmean_c" in df else 0,
            "valid_tmax": int(df["tmax_c"].notna().sum()) if "tmax_c" in df else 0,
            "valid_tmin": int(df["tmin_c"].notna().sum()) if "tmin_c" in df else 0,
            "valid_rh": int(df["rh_mean_pct"].notna().sum()) if "rh_mean_pct" in df else 0,
            "valid_prcp": int(df["prcp_mm"].notna().sum()) if "prcp_mm" in df else 0,
        }
        print(f"[{name}] rows={len(df)} {summary[name]['min_date']}..{summary[name]['max_date']} tmean={summary[name]['valid_tmean']}", flush=True)

    # Completeness
    comp = compute_completeness(sources)
    comp.to_csv(AUDIT_DIR / "completude_anual.csv", index=False, encoding="utf-8")

    # Metadata shifts (A305, GSOD SBFZ, GSOD 82397)
    meta_df = pd.DataFrame(a305_meta + gsod_sbfz_meta + gsod_82397_meta)
    meta_df.to_csv(AUDIT_DIR / "mudancas_metadados.csv", index=False, encoding="utf-8")

    # Cross-source bias
    bias_df, bias_monthly_df = compute_bias(sources)
    bias_df.to_csv(AUDIT_DIR / "vies_entre_fontes.csv", index=False, encoding="utf-8")
    bias_monthly_df.to_csv(AUDIT_DIR / "vies_mensal_era5_estacoes.csv", index=False, encoding="utf-8")

    resumo = {
        "series": summary,
        "openmeteo_grid_era5": era5_meta,
        "openmeteo_grid_era5land": era5land_meta,
    }
    (AUDIT_DIR / "resumo_series.json").write_text(json.dumps(resumo, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Auditoria de séries concluída!", flush=True)


if __name__ == "__main__":
    main()

# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "httpx==0.28.1",
# ]
# ///
"""
Sprint 3-B — Complemento polido da coleta:
- Completa blocos faltantes do Open-Meteo (ERA5 1960-1979, 1980-1999 e ERA5-Land 1950-2026)
  respeitando rigorosamente o limite por minuto do Open-Meteo (pausa >= 65 s entre chamadas).
- Completa IEM SBFZ 2000-2009 (dividido em 2000-2004 e 2005-2009 com timeout maior).
- Não apaga coletas anteriores; grava em raw/run_<UTC>/ e atualiza manifesto_fontes.json.
"""
from __future__ import annotations

import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import httpx

REPO_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = REPO_ROOT / "data" / "sprint3" / "b_clima"
RAW_ROOT = DATA_DIR / "raw"
MANIFEST_PATH = DATA_DIR / "manifesto_fontes.json"
UA = "Mozilla/5.0 (compatible; GenericHTTPClient/1.0)"


def fetch_once(url: str, timeout: float = 60.0) -> tuple[int | None, str, bytes, str | None]:
    last_err = None
    for attempt in range(1, 4):
        try:
            with httpx.Client(
                headers={"User-Agent": UA},
                follow_redirects=True,
                timeout=httpx.Timeout(timeout, connect=20.0),
            ) as client:
                r = client.get(url)
                if r.status_code == 429 and attempt < 3:
                    print(f"  429 em {url[:70]}... aguardando 65 s (tentativa {attempt}/3)", flush=True)
                    time.sleep(65.0)
                    continue
                if r.status_code in (500, 502, 503, 504) and attempt < 3:
                    time.sleep(2 ** attempt)
                    continue
                return r.status_code, str(r.url), r.content, None if r.status_code < 400 else f"HTTP {r.status_code}"
        except Exception as e:
            last_err = f"{type(e).__name__}: {e}"
            if attempt < 3:
                time.sleep(5.0 * attempt)
    return None, url, b"", last_err


def main() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_dir = RAW_ROOT / f"run_{run_id}"
    run_dir.mkdir(parents=True, exist_ok=True)
    run_entry = {"run_id": run_id, "script": "02b_completar_openmeteo_iem.py", "started_utc": datetime.now(timezone.utc).isoformat(), "items": []}

    daily_vars_full = (
        "temperature_2m_max,temperature_2m_min,temperature_2m_mean,"
        "relative_humidity_2m_mean,relative_humidity_2m_max,relative_humidity_2m_min,"
        "precipitation_sum,wind_speed_10m_mean,shortwave_radiation_sum,"
        "apparent_temperature_max,apparent_temperature_mean"
    )
    daily_vars_land = (
        "temperature_2m_max,temperature_2m_min,temperature_2m_mean,"
        "relative_humidity_2m_mean,precipitation_sum,wind_speed_10m_mean,shortwave_radiation_sum"
    )

    # First: IEM SBFZ 2000-2004 and 2005-2009 (different host from Open-Meteo)
    iem_items = [
        (
            "iem_sbfz_2000_2004",
            "iem_sbfz/SBFZ_2000_2004.csv",
            "https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station=SBFZ&data=tmpc&data=dwpc&data=relh&data=p01m&data=sknt&year1=2000&month1=1&day1=1&year2=2004&month2=12&day2=31&tz=America/Fortaleza&format=onlycomma&latlon=no&elev=no&missing=M&trace=T&direct=no&report_type=3&report_type=4",
            "Dados METAR/WMO via Iowa Environmental Mesonet (uso aberto/acadêmico; confirmar termos para produto comercial no Legal Gate)",
        ),
        (
            "iem_sbfz_2005_2009",
            "iem_sbfz/SBFZ_2005_2009.csv",
            "https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station=SBFZ&data=tmpc&data=dwpc&data=relh&data=p01m&data=sknt&year1=2005&month1=1&day1=1&year2=2009&month2=12&day2=31&tz=America/Fortaleza&format=onlycomma&latlon=no&elev=no&missing=M&trace=T&direct=no&report_type=3&report_type=4",
            "Dados METAR/WMO via Iowa Environmental Mesonet (uso aberto/acadêmico; confirmar termos para produto comercial no Legal Gate)",
        ),
    ]
    for fid, rel, url, lic in iem_items:
        ts = datetime.now(timezone.utc).isoformat()
        st, fu, body, err = fetch_once(url, timeout=90.0)
        saved = False
        sha = None
        if st == 200 and body:
            dest = run_dir / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(body)
            sha = hashlib.sha256(body).hexdigest()
            saved = True
        rec = {
            "id": fid, "run_id": run_id,
            "raw_relpath": f"raw/run_{run_id}/{rel}" if saved else None,
            "url": url, "final_url": fu, "coletado_utc": ts,
            "status": st, "bytes": len(body), "sha256": sha,
            "saved": saved, "license": lic, "error": err,
        }
        run_entry["items"].append(rec)
        if saved or fid not in manifest["fontes"]:
            manifest["fontes"][fid] = rec
        print(f"[{fid}] status={st} bytes={len(body)} err={err}", flush=True)
        time.sleep(2.0)

    # Next: Open-Meteo missing ERA5 chunks + ERA5-Land chunks, spaced cleanly
    om_items = [
        (
            "openmeteo_era5_1960_1979",
            "openmeteo/era5_sbfz_1960_1979.json",
            f"https://archive-api.open-meteo.com/v1/archive?latitude=-3.7763&longitude=-38.5326&start_date=1960-01-01&end_date=1979-12-31&daily={daily_vars_full}&models=era5&timezone=America/Fortaleza",
            "CC BY 4.0 (Copernicus Climate Change Service / ECMWF ERA5; API gratuita Open-Meteo uso não comercial)",
        ),
        (
            "openmeteo_era5_1980_1999",
            "openmeteo/era5_sbfz_1980_1999.json",
            f"https://archive-api.open-meteo.com/v1/archive?latitude=-3.7763&longitude=-38.5326&start_date=1980-01-01&end_date=1999-12-31&daily={daily_vars_full}&models=era5&timezone=America/Fortaleza",
            "CC BY 4.0 (Copernicus Climate Change Service / ECMWF ERA5; API gratuita Open-Meteo uso não comercial)",
        ),
        (
            "openmeteo_era5land_1950_1989",
            "openmeteo/era5land_pici_1950_1989.json",
            f"https://archive-api.open-meteo.com/v1/archive?latitude=-3.7670&longitude=-38.6000&start_date=1950-01-01&end_date=1989-12-31&daily={daily_vars_land}&models=era5_land&timezone=America/Fortaleza",
            "CC BY 4.0 (Copernicus Climate Change Service / ECMWF ERA5-Land; API gratuita Open-Meteo uso não comercial)",
        ),
        (
            "openmeteo_era5land_1990_2026",
            "openmeteo/era5land_pici_1990_2026.json",
            f"https://archive-api.open-meteo.com/v1/archive?latitude=-3.7670&longitude=-38.6000&start_date=1990-01-01&end_date=2026-12-28&daily={daily_vars_land}&models=era5_land&timezone=America/Fortaleza",
            "CC BY 4.0 (Copernicus Climate Change Service / ECMWF ERA5-Land; API gratuita Open-Meteo uso não comercial)",
        ),
    ]
    for idx, (fid, rel, url, lic) in enumerate(om_items):
        if idx > 0:
            time.sleep(65.0)
        ts = datetime.now(timezone.utc).isoformat()
        st, fu, body, err = fetch_once(url, timeout=60.0)
        saved = False
        sha = None
        if st == 200 and body:
            dest = run_dir / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(body)
            sha = hashlib.sha256(body).hexdigest()
            saved = True
        rec = {
            "id": fid, "run_id": run_id,
            "raw_relpath": f"raw/run_{run_id}/{rel}" if saved else None,
            "url": url, "final_url": fu, "coletado_utc": ts,
            "status": st, "bytes": len(body), "sha256": sha,
            "saved": saved, "license": lic, "error": err,
        }
        run_entry["items"].append(rec)
        if saved or fid not in manifest["fontes"]:
            manifest["fontes"][fid] = rec
        print(f"[{fid}] status={st} bytes={len(body)} err={err}", flush=True)

    run_entry["finished_utc"] = datetime.now(timezone.utc).isoformat()
    manifest["runs"].append(run_entry)
    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Manifesto atualizado!", flush=True)


if __name__ == "__main__":
    main()

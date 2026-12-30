# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "httpx==0.28.1",
#   "truststore==0.10.1",
# ]
# ///
"""
Sprint 3-B — Coleta principal (parte 1):
- Open-Meteo Archive API: ERA5 (1940-2026) e ERA5-Land (1950-2026) em Fortaleza
- NOAA CPC: ONI, RONI, ERSSTv5 Nino, ENSO Diagnostic Discussion (10/12/2026 HTML+PDF),
  RONI Outlook, Probabilities e Strengths
- NOAA GHCN-Daily: BR028724960 (INMET 82397 Fortaleza) e BR028725940 (Escola Regional)
- IEM ASOS/METAR: SBFZ (Pinto Martins) em blocos de 1973 a 2026-12-28
- INMET: Painel El Niño 2026-2027 Boletim Nº 06 (PDF)
- Observatório de Riscos Climáticos de Fortaleza (PMF/Ipplan): páginas + 2 PDFs oficiais (UTCI)

Política:
- Somente leitura, sequencial por host, >= 1,05 s entre requisições ao mesmo host,
  até 3 tentativas com backoff exponencial, User-Agent genérico.
- Não sobrescreve coletas anteriores: grava em data/sprint3/b_clima/raw/run_<UTC>/
- Arquivos > 50 MB não são salvos em disco (apenas registrados).
- Atualiza manifesto versionado em data/sprint3/b_clima/manifesto_fontes.json.
"""
from __future__ import annotations

import hashlib
import json
import ssl
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote, urlparse

import httpx
import truststore

REPO_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = REPO_ROOT / "data" / "sprint3" / "b_clima"
RAW_ROOT = DATA_DIR / "raw"
MANIFEST_PATH = DATA_DIR / "manifesto_fontes.json"

UA = "Mozilla/5.0 (compatible; GenericHTTPClient/1.0)"
MIN_INTERVAL = 1.05
MAX_RAW_BYTES = 50 * 1024 * 1024
_LAST_HOST: dict[str, float] = {}


def _cadence(request: httpx.Request) -> None:
    host = urlparse(str(request.url)).netloc.lower()
    now = time.monotonic()
    last = _LAST_HOST.get(host)
    if last is not None:
        wait = MIN_INTERVAL - (now - last)
        if wait > 0:
            time.sleep(wait)
    _LAST_HOST[host] = time.monotonic()


def download_item(
    url: str,
    dest_path: Path,
    *,
    timeout: float = 45.0,
    use_os_ssl: bool = False,
) -> dict:
    verify: bool | ssl.SSLContext = truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT) if use_os_ssl else True
    last_err = None
    for attempt in range(1, 4):
        try:
            with httpx.Client(
                headers={"User-Agent": UA},
                follow_redirects=True,
                timeout=httpx.Timeout(timeout, connect=15.0),
                verify=verify,
                event_hooks={"request": [_cadence]},
            ) as client:
                with client.stream("GET", url) as resp:
                    status = resp.status_code
                    final_url = str(resp.url)
                    if status in (429, 500, 502, 503, 504) and attempt < 3:
                        time.sleep(2 ** attempt)
                        continue
                    if status >= 400:
                        return {
                            "status": status,
                            "final_url": final_url,
                            "bytes": 0,
                            "sha256": None,
                            "saved": False,
                            "error": f"HTTP {status}",
                        }
                    h = hashlib.sha256()
                    total = 0
                    chunks = []
                    too_big = False
                    for chunk in resp.iter_bytes(chunk_size=65536):
                        h.update(chunk)
                        total += len(chunk)
                        if total <= MAX_RAW_BYTES:
                            chunks.append(chunk)
                        else:
                            too_big = True
                            chunks.clear()
                    saved = False
                    if not too_big:
                        dest_path.parent.mkdir(parents=True, exist_ok=True)
                        with dest_path.open("wb") as f:
                            for c in chunks:
                                f.write(c)
                        saved = True
                    return {
                        "status": status,
                        "final_url": final_url,
                        "bytes": total,
                        "sha256": h.hexdigest(),
                        "saved": saved,
                        "too_big_gt_50mb": too_big,
                        "error": None,
                    }
        except Exception as e:
            last_err = f"{type(e).__name__}: {e}"
            if attempt < 3:
                time.sleep(2 ** attempt)
    return {
        "status": None,
        "final_url": url,
        "bytes": 0,
        "sha256": None,
        "saved": False,
        "error": last_err,
    }


def load_manifest() -> dict:
    if MANIFEST_PATH.exists():
        return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    return {"schema_version": 1, "runs": [], "fontes": {}}


def save_manifest(m: dict) -> None:
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_PATH.write_text(json.dumps(m, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> None:
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_dir = RAW_ROOT / f"run_{run_id}"
    run_dir.mkdir(parents=True, exist_ok=True)

    daily_vars = (
        "temperature_2m_max,temperature_2m_min,temperature_2m_mean,"
        "relative_humidity_2m_mean,relative_humidity_2m_max,relative_humidity_2m_min,"
        "precipitation_sum,wind_speed_10m_mean,shortwave_radiation_sum,"
        "apparent_temperature_max,apparent_temperature_mean"
    )
    items: list[dict] = []

    # 1. Open-Meteo ERA5 (1940-2026) at SBFZ (-3.7763, -38.5326)
    for y1, y2 in [(1940, 1959), (1960, 1979), (1980, 1999), (2000, 2019), (2020, 2026)]:
        end_d = "2026-12-28" if y2 == 2026 else f"{y2}-12-31"
        items.append({
            "id": f"openmeteo_era5_{y1}_{y2}",
            "relpath": f"openmeteo/era5_sbfz_{y1}_{y2}.json",
            "url": f"https://archive-api.open-meteo.com/v1/archive?latitude=-3.7763&longitude=-38.5326&start_date={y1}-01-01&end_date={end_d}&daily={daily_vars}&models=era5&timezone=America/Fortaleza",
            "license": "CC BY 4.0 (Copernicus Climate Change Service / ECMWF ERA5; API gratuita Open-Meteo uso não comercial)",
            "use_os_ssl": False,
        })

    # 2. Open-Meteo ERA5-Land (1950-2026) at INMET 82397 / Pici (-3.7670, -38.6000)
    for y1, y2 in [(1950, 1969), (1970, 1989), (1990, 2009), (2010, 2026)]:
        end_d = "2026-12-28" if y2 == 2026 else f"{y2}-12-31"
        items.append({
            "id": f"openmeteo_era5land_{y1}_{y2}",
            "relpath": f"openmeteo/era5land_pici_{y1}_{y2}.json",
            "url": f"https://archive-api.open-meteo.com/v1/archive?latitude=-3.7670&longitude=-38.6000&start_date={y1}-01-01&end_date={end_d}&daily={daily_vars}&models=era5_land&timezone=America/Fortaleza",
            "license": "CC BY 4.0 (Copernicus Climate Change Service / ECMWF ERA5-Land; API gratuita Open-Meteo uso não comercial)",
            "use_os_ssl": False,
        })

    # 3. NOAA CPC El Niño
    items.extend([
        {
            "id": "cpc_oni_ascii",
            "relpath": "noaa_cpc/oni.ascii.txt",
            "url": "https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt",
            "license": "Domínio público (U.S. Government / NOAA NWS CPC)",
            "use_os_ssl": False,
        },
        {
            "id": "cpc_roni_ascii",
            "relpath": "noaa_cpc/RONI.ascii.txt",
            "url": "https://www.cpc.ncep.noaa.gov/data/indices/RONI.ascii.txt",
            "license": "Domínio público (U.S. Government / NOAA NWS CPC)",
            "use_os_ssl": False,
        },
        {
            "id": "cpc_ersst5_nino_mth",
            "relpath": "noaa_cpc/ersst5.nino.mth.91-20.ascii",
            "url": "https://www.cpc.ncep.noaa.gov/data/indices/ersst5.nino.mth.91-20.ascii",
            "license": "Domínio público (U.S. Government / NOAA NWS CPC)",
            "use_os_ssl": False,
        },
        {
            "id": "cpc_ensodisc_html",
            "relpath": "noaa_cpc/ensodisc_20261210.shtml",
            "url": "https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso_advisory/ensodisc.shtml",
            "license": "Domínio público (U.S. Government / NOAA NWS CPC)",
            "use_os_ssl": False,
        },
        {
            "id": "cpc_ensodisc_pdf",
            "relpath": "noaa_cpc/ensodisc_20261210.pdf",
            "url": "https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso_advisory/ensodisc.pdf",
            "license": "Domínio público (U.S. Government / NOAA NWS CPC)",
            "use_os_ssl": False,
        },
        {
            "id": "cpc_roni_outlook_html",
            "relpath": "noaa_cpc/roni_outlook_202612.html",
            "url": "https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/roni/outlook/",
            "license": "Domínio público (U.S. Government / NOAA NWS CPC)",
            "use_os_ssl": False,
        },
        {
            "id": "cpc_roni_probs_html",
            "relpath": "noaa_cpc/roni_probabilities_202612.html",
            "url": "https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/roni/probabilities/",
            "license": "Domínio público (U.S. Government / NOAA NWS CPC)",
            "use_os_ssl": False,
        },
        {
            "id": "cpc_roni_strengths_html",
            "relpath": "noaa_cpc/roni_strengths_202612.html",
            "url": "https://cpc.ncep.noaa.gov/products/analysis_monitoring/enso/roni/strengths/",
            "license": "Domínio público (U.S. Government / NOAA NWS CPC)",
            "use_os_ssl": False,
        },
    ])

    # 4. NOAA GHCN-Daily Fortaleza
    items.extend([
        {
            "id": "noaa_ghcnd_82397",
            "relpath": "noaa_ghcnd/BR028724960.dly",
            "url": "https://www.ncei.noaa.gov/pub/data/ghcn/daily/all/BR028724960.dly",
            "license": "NOAA NCEI GHCN-Daily (dado original brasileiro WMO/INMET 82397; termos de redistribuição pendentes no Legal Gate)",
            "use_os_ssl": False,
        },
        {
            "id": "noaa_ghcnd_escola_reg",
            "relpath": "noaa_ghcnd/BR028725940.dly",
            "url": "https://www.ncei.noaa.gov/pub/data/ghcn/daily/all/BR028725940.dly",
            "license": "NOAA NCEI GHCN-Daily (dado original brasileiro Fortaleza Escola Regional; termos de redistribuição pendentes no Legal Gate)",
            "use_os_ssl": False,
        },
    ])

    # 5. IEM ASOS/METAR SBFZ (Pinto Martins Airport) 1973-2026
    for y1, y2 in [(1973, 1984), (1985, 1999), (2000, 2009), (2010, 2019), (2020, 2024), (2025, 2026)]:
        m2, d2 = (12, 29) if y2 == 2026 else (12, 31)
        items.append({
            "id": f"iem_sbfz_{y1}_{y2}",
            "relpath": f"iem_sbfz/SBFZ_{y1}_{y2}.csv",
            "url": (
                "https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?"
                f"station=SBFZ&data=tmpc&data=dwpc&data=relh&data=p01m&data=sknt"
                f"&year1={y1}&month1=1&day1=1&year2={y2}&month2={m2}&day2={d2}"
                "&tz=America/Fortaleza&format=onlycomma&latlon=no&elev=no&missing=M&trace=T"
                "&direct=no&report_type=3&report_type=4"
            ),
            "license": "Dados METAR/WMO via Iowa Environmental Mesonet (uso aberto/acadêmico; confirmar termos para produto comercial no Legal Gate)",
            "use_os_ssl": False,
        })

    # 6. INMET Painel El Niño Boletim Nº 06
    pdf_painel_url = "https://portal.inmet.gov.br/uploads/notastecnicas/" + quote("Painel-El-Niño-6-Edição.pdf")
    items.append({
        "id": "inmet_painel_el_nino_ed6",
        "relpath": "inmet_inpe/Painel-El-Nino-6-Edicao.pdf",
        "url": pdf_painel_url,
        "license": "Publicação oficial federal (INMET/INPE/ANA/Cemaden/SGB/SEDEC/Censipam); sem licença explícita no PDF (citação com fonte; uso livre de atos/dados públicos a confirmar no Legal Gate)",
        "use_os_ssl": True,
    })

    # 7. Observatório de Riscos Climáticos de Fortaleza (UTCI)
    obs_license = (
        "Sem licença aberta explícita declarada (Termos de Uso v1 de 10/10/2023 + copyright PMF/Ipplan; "
        "acesso público gratuito, LAI 12.527/2011). Uso interno/análise; redistribuição/produto depende do Legal Gate."
    )
    items.extend([
        {
            "id": "pmf_obs_painel_calor",
            "relpath": "pmf_observatorio/painel-de-calor.html",
            "url": "https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/painel-de-calor",
            "license": obs_license,
            "use_os_ssl": True,
        },
        {
            "id": "pmf_obs_estacoes",
            "relpath": "pmf_observatorio/estacoes-meteorologicas.html",
            "url": "https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/estacoes-meteorologicas",
            "license": obs_license,
            "use_os_ssl": True,
        },
        {
            "id": "pmf_obs_metodologia",
            "relpath": "pmf_observatorio/metodologia.html",
            "url": "https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/metodologia",
            "license": obs_license,
            "use_os_ssl": True,
        },
        {
            "id": "pmf_obs_termos",
            "relpath": "pmf_observatorio/termos-de-uso.html",
            "url": "https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/termos-de-uso",
            "license": obs_license,
            "use_os_ssl": True,
        },
        {
            "id": "pmf_obs_protocolo_pdf",
            "relpath": "pmf_observatorio/V01_Publicacao_Protocolo.pdf",
            "url": "https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/assets/docs/publications/" + quote("V01_Publicação_Protocolo.pdf"),
            "license": obs_license,
            "use_os_ssl": True,
        },
        {
            "id": "pmf_obs_relatorio_utci_pdf",
            "relpath": "pmf_observatorio/Relatorio-Definicao_Niveis_Calor_Saude_Fortaleza_UTCI.pdf",
            "url": "https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/assets/docs/utci/Relatorio-Definicao_Niveis_Calor_Saude_Fortaleza_UTCI.pdf",
            "license": obs_license,
            "use_os_ssl": True,
        },
    ])

    manifest = load_manifest()
    run_entry = {"run_id": run_id, "script": "01_coletar_base.py", "started_utc": datetime.now(timezone.utc).isoformat(), "items": []}

    for it in items:
        dest = run_dir / it["relpath"]
        ts = datetime.now(timezone.utc).isoformat()
        res = download_item(it["url"], dest, use_os_ssl=it["use_os_ssl"])
        rec = {
            "id": it["id"],
            "run_id": run_id,
            "raw_relpath": f"raw/run_{run_id}/{it['relpath']}" if res["saved"] else None,
            "url": it["url"],
            "final_url": res["final_url"],
            "coletado_utc": ts,
            "status": res["status"],
            "bytes": res["bytes"],
            "sha256": res["sha256"],
            "saved": res["saved"],
            "license": it["license"],
            "error": res["error"],
        }
        run_entry["items"].append(rec)
        if res["saved"] or it["id"] not in manifest["fontes"]:
            manifest["fontes"][it["id"]] = rec
        print(f"[{it['id']}] status={res['status']} bytes={res['bytes']} sha={(res['sha256'] or '')[:12]} err={res['error']}", flush=True)

    run_entry["finished_utc"] = datetime.now(timezone.utc).isoformat()
    manifest["runs"].append(run_entry)
    save_manifest(manifest)
    print(f"Manifesto atualizado: {MANIFEST_PATH}", flush=True)


if __name__ == "__main__":
    main()

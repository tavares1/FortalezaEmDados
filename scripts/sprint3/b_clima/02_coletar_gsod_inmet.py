# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "httpx==0.28.1",
#   "truststore==0.10.1",
# ]
# ///
"""
Sprint 3-B — Coleta principal (parte 2):
- NOAA GSOD: SBFZ (82398099999, 1973-2025) e INMET Convencional Fortaleza (82397099999, 1973-2024)
- INMET ZIPs históricos (2003-2026): extração seletiva via HTTP Range somente do CSV da A305
  (evita baixar/guardar ZIPs > 50 MB; registra URL, tamanho do ZIP pai e SHA-256 do CSV extraído)
- FUNCEME: consulta somente leitura a metadados técnicos (sem PII) de PCDs e sensores

Política:
- Somente leitura, sequencial por host, >= 1,05 s entre requisições ao mesmo host,
  até 3 tentativas com backoff exponencial, User-Agent genérico.
- Não apaga coletas anteriores: grava em data/sprint3/b_clima/raw/run_<UTC>/.
"""
from __future__ import annotations

import hashlib
import json
import re
import ssl
import struct
import time
import zlib
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import httpx
import truststore

REPO_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = REPO_ROOT / "data" / "sprint3" / "b_clima"
RAW_ROOT = DATA_DIR / "raw"
MANIFEST_PATH = DATA_DIR / "manifesto_fontes.json"

UA = "Mozilla/5.0 (compatible; GenericHTTPClient/1.0)"
MIN_INTERVAL = 1.05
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


def request_bytes(
    url: str,
    *,
    method: str = "GET",
    headers: dict[str, str] | None = None,
    timeout: float = 35.0,
    use_os_ssl: bool = False,
) -> tuple[int | None, str, dict[str, str], bytes, str | None]:
    verify: bool | ssl.SSLContext = truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT) if use_os_ssl else True
    h = {"User-Agent": UA}
    if headers:
        h.update(headers)
    last_err = None
    for attempt in range(1, 4):
        try:
            with httpx.Client(
                headers=h,
                follow_redirects=True,
                timeout=httpx.Timeout(timeout, connect=15.0),
                verify=verify,
                event_hooks={"request": [_cadence]},
            ) as client:
                r = client.request(method, url)
                if r.status_code in (429, 500, 502, 503, 504) and attempt < 3:
                    time.sleep(2 ** attempt)
                    continue
                return r.status_code, str(r.url), {k.lower(): v for k, v in r.headers.items()}, r.content, None
        except Exception as e:
            last_err = f"{type(e).__name__}: {e}"
            if attempt < 3:
                time.sleep(2 ** attempt)
    return None, url, {}, b"", last_err


def extract_zip_member_via_range(url: str, pattern: str, use_os_ssl: bool = True) -> dict:
    """Lê EOCD + Diretório Central via HTTP Range e extrai apenas o membro que casa com pattern."""
    st, final_url, hdr, _, err = request_bytes(url, method="HEAD", use_os_ssl=use_os_ssl)
    if st != 200:
        return {"status": st, "zip_bytes": 0, "member": None, "data": None, "error": err or f"HTTP {st}"}
    zip_size = int(hdr.get("content-length", "0") or "0")
    if zip_size <= 0:
        return {"status": st, "zip_bytes": 0, "member": None, "data": None, "error": "no content-length"}

    # 1. Read last 65536 bytes to locate EOCD
    tail_len = min(65536, zip_size)
    st_e, _, _, tail, err_e = request_bytes(
        url, headers={"Range": f"bytes={zip_size - tail_len}-{zip_size - 1}"}, use_os_ssl=use_os_ssl
    )
    if st_e not in (200, 206):
        return {"status": st_e, "zip_bytes": zip_size, "member": None, "data": None, "error": err_e or f"Range EOCD HTTP {st_e}"}

    eocd_pos = tail.rfind(b"PK\x05\x06")
    if eocd_pos == -1 or eocd_pos + 22 > len(tail):
        return {"status": st_e, "zip_bytes": zip_size, "member": None, "data": None, "error": "EOCD not found"}

    _, _, _, _, _, cd_size, cd_offset, _ = struct.unpack("<4sHHHHIIH", tail[eocd_pos:eocd_pos + 22])

    # 2. Fetch Central Directory if not fully contained in tail
    tail_start = zip_size - tail_len
    if cd_offset >= tail_start and cd_offset + cd_size <= zip_size:
        cd_bytes = tail[cd_offset - tail_start:cd_offset - tail_start + cd_size]
    else:
        st_cd, _, _, cd_bytes, err_cd = request_bytes(
            url, headers={"Range": f"bytes={cd_offset}-{cd_offset + cd_size - 1}"}, use_os_ssl=use_os_ssl
        )
        if st_cd not in (200, 206):
            return {"status": st_cd, "zip_bytes": zip_size, "member": None, "data": None, "error": err_cd or f"Range CD HTTP {st_cd}"}

    # 3. Parse Central Directory entries
    pos = 0
    rx = re.compile(pattern, re.I)
    target = None
    while pos + 46 <= len(cd_bytes):
        if cd_bytes[pos:pos + 4] != b"PK\x01\x02":
            break
        fields = struct.unpack("<4sHHHHHHIIIHHHHHII", cd_bytes[pos:pos + 46])
        comp_method = fields[4]
        comp_size = fields[8]
        uncomp_size = fields[9]
        fname_len = fields[10]
        extra_len = fields[11]
        comment_len = fields[12]
        local_offset = fields[16]
        fname = cd_bytes[pos + 46:pos + 46 + fname_len].decode("latin1", "ignore")
        pos += 46 + fname_len + extra_len + comment_len
        if rx.search(fname):
            target = (fname, comp_method, comp_size, uncomp_size, local_offset)
            break

    if target is None:
        return {"status": 200, "zip_bytes": zip_size, "member": None, "data": None, "error": None}

    fname, comp_method, comp_size, uncomp_size, local_offset = target
    # 4. Fetch local header + compressed payload (+ 512 bytes buffer for extra header)
    end_byte = min(zip_size - 1, local_offset + 30 + len(fname.encode("latin1")) + 512 + comp_size)
    st_f, _, _, raw_blk, err_f = request_bytes(
        url, headers={"Range": f"bytes={local_offset}-{end_byte}"}, use_os_ssl=use_os_ssl
    )
    if st_f not in (200, 206) or raw_blk[:4] != b"PK\x03\x04":
        return {"status": st_f, "zip_bytes": zip_size, "member": fname, "data": None, "error": err_f or "Bad local header"}

    lh_fname_len, lh_extra_len = struct.unpack("<HH", raw_blk[26:30])
    data_start = 30 + lh_fname_len + lh_extra_len
    comp_data = raw_blk[data_start:data_start + comp_size]
    if len(comp_data) < comp_size:
        # Fetch exact compressed range if extra field was huge
        st_f2, _, _, comp_data, err_f2 = request_bytes(
            url,
            headers={"Range": f"bytes={local_offset + data_start}-{local_offset + data_start + comp_size - 1}"},
            use_os_ssl=use_os_ssl,
        )
        if st_f2 not in (200, 206):
            return {"status": st_f2, "zip_bytes": zip_size, "member": fname, "data": None, "error": err_f2}

    if comp_method == 0:
        out_bytes = comp_data
    elif comp_method == 8:
        out_bytes = zlib.decompress(comp_data, -zlib.MAX_WBITS)
    else:
        return {"status": 200, "zip_bytes": zip_size, "member": fname, "data": None, "error": f"Unsupported method {comp_method}"}

    return {
        "status": 200,
        "zip_bytes": zip_size,
        "member": fname,
        "data": out_bytes,
        "error": None,
        "final_url": final_url,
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

    manifest = load_manifest()
    run_entry = {"run_id": run_id, "script": "02_coletar_gsod_inmet.py", "started_utc": datetime.now(timezone.utc).isoformat(), "items": []}

    # 1. NOAA GSOD SBFZ (82398099999, 1973-2026) and INMET 82397 (82397099999, 1973-2025)
    gsod_lic = (
        "Restrito fora dos EUA (NOAA NCEI GSOD readme.txt: dados e derivados de estações fora dos EUA "
        "não devem ser fornecidos a terceiros nem reexportados para serviços comerciais; uso interno apenas; Legal Gate)"
    )
    for label, stid, y_start, y_end in [
        ("sbfz", "82398099999", 1973, 2026),
        ("inmet82397", "82397099999", 1973, 2025),
    ]:
        ok_years = 0
        for yr in range(y_start, y_end + 1):
            url = f"https://www.ncei.noaa.gov/data/global-summary-of-the-day/access/{yr}/{stid}.csv"
            ts = datetime.now(timezone.utc).isoformat()
            st, fu, _, body, err = request_bytes(url, use_os_ssl=False)
            fid = f"noaa_gsod_{label}_{yr}"
            saved = False
            rel = None
            sha = None
            if st == 200 and len(body) > 0:
                rel = f"raw/run_{run_id}/noaa_gsod/{label}/{stid}_{yr}.csv"
                dest = DATA_DIR / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(body)
                sha = hashlib.sha256(body).hexdigest()
                saved = True
                ok_years += 1
            rec = {
                "id": fid,
                "run_id": run_id,
                "raw_relpath": rel,
                "url": url,
                "final_url": fu,
                "coletado_utc": ts,
                "status": st,
                "bytes": len(body),
                "sha256": sha,
                "saved": saved,
                "license": gsod_lic,
                "error": err or (f"HTTP {st}" if st != 200 else None),
            }
            run_entry["items"].append(rec)
            if saved or fid not in manifest["fontes"]:
                manifest["fontes"][fid] = rec
        print(f"[GSOD {label}] anos salvos: {ok_years}/{y_end - y_start + 1}", flush=True)

    # 2. INMET A305 Fortaleza (2003-2026) via HTTP Range
    inmet_lic = (
        "Dados abertos governamentais federais (INMET / Decreto 8.777/2016; "
        "sem declaração CC explícita nos ZIPs; confirmar termos de redistribuição no Legal Gate)"
    )
    a305_ok = 0
    for yr in range(2003, 2027):
        url = f"https://portal.inmet.gov.br/uploads/dadoshistoricos/{yr}.zip"
        ts = datetime.now(timezone.utc).isoformat()
        res = extract_zip_member_via_range(url, r"INMET_NE_CE_A305_.*\.CSV$", use_os_ssl=True)
        fid = f"inmet_a305_{yr}"
        saved = False
        rel = None
        sha = None
        csv_bytes = 0
        if res["data"] is not None:
            rel = f"raw/run_{run_id}/inmet_a305/A305_{yr}.csv"
            dest = DATA_DIR / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(res["data"])
            sha = hashlib.sha256(res["data"]).hexdigest()
            csv_bytes = len(res["data"])
            saved = True
            a305_ok += 1
        rec = {
            "id": fid,
            "run_id": run_id,
            "raw_relpath": rel,
            "url": url,
            "final_url": res.get("final_url", url),
            "coletado_utc": ts,
            "status": res["status"],
            "zip_bytes_total": res["zip_bytes"],
            "zip_nao_guardado_regra_50mb": res["zip_bytes"] > 50 * 1024 * 1024,
            "zip_member": res["member"],
            "bytes": csv_bytes,
            "sha256": sha,
            "saved": saved,
            "license": inmet_lic,
            "error": res["error"],
        }
        run_entry["items"].append(rec)
        if saved or fid not in manifest["fontes"]:
            manifest["fontes"][fid] = rec
        print(f"[INMET A305 {yr}] zip={res['zip_bytes']} member={res['member']} csv_bytes={csv_bytes} err={res['error']}", flush=True)
    print(f"[INMET A305] total anos extraídos: {a305_ok}/24", flush=True)

    # 3. FUNCEME PCDs Fortaleza (apenas metadados técnicos, zero PII)
    funceme_lic = (
        "Sem licença aberta explícita declarada na API api1.funceme.br; uso restrito a análise interna até Legal Gate."
    )
    for fid, url in [
        ("funceme_pcd_estacoes_fortaleza", "https://api1.funceme.br/rest/pcd/estacao?municipio_id=2304400&limit=100"),
        ("funceme_rpc_temp_24h", "https://api1.funceme.br/rpc/v3/dado-sensor?sensor=2&instituicao=1&uf=CE&intervalo=1h&periodo=24h&operador=AVG"),
    ]:
        ts = datetime.now(timezone.utc).isoformat()
        st, fu, _, body, err = request_bytes(url, use_os_ssl=True)
        saved = False
        rel = None
        sha = None
        if st == 200 and len(body) > 0:
            # Verify no personal contact fields before saving
            txt = body.decode("utf-8", "ignore")
            if not any(k in txt.lower() for k in ("\"fone\"", "\"email\"", "\"observador\"", "\"cpf\"")):
                rel = f"raw/run_{run_id}/funceme/{fid}.json"
                dest = DATA_DIR / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(body)
                sha = hashlib.sha256(body).hexdigest()
                saved = True
        rec = {
            "id": fid,
            "run_id": run_id,
            "raw_relpath": rel,
            "url": url,
            "final_url": fu,
            "coletado_utc": ts,
            "status": st,
            "bytes": len(body),
            "sha256": sha,
            "saved": saved,
            "license": funceme_lic,
            "error": err,
        }
        run_entry["items"].append(rec)
        manifest["fontes"][fid] = rec
        print(f"[{fid}] status={st} bytes={len(body)} saved={saved}", flush=True)

    run_entry["finished_utc"] = datetime.now(timezone.utc).isoformat()
    manifest["runs"].append(run_entry)
    save_manifest(manifest)
    print(f"Manifesto atualizado: {MANIFEST_PATH}", flush=True)


if __name__ == "__main__":
    main()

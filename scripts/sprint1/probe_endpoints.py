# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "httpx>=0.28.0",
#   "truststore>=0.10.0",
#   "beautifulsoup4>=4.12.0",
# ]
# ///
"""
Sprint 1-A — Validação empírica de endpoints prioritários de Fortaleza.

Execução reproduzível a partir da raiz do repositório:
    uv run scripts/sprint1/probe_endpoints.py

Política de coleta e governança:
- Somente leitura (GET/HEAD); sem criação de contas, formulários ou contorno de bloqueios/CAPTCHA/WAF.
- Cadência educada: requisições sequenciais por host, intervalo mínimo de 1,05 s entre chamadas
  ao mesmo host — inclusive em redirecionamentos (event hook de requisição no httpx) —, timeout
  explícito e no máximo 3 tentativas com backoff exponencial (2 s, 4 s).
- User-Agent genérico sem identificação pessoal ou nome do projeto.
- Minimização anti-PII: nenhum registro individual de OMI/ITBI é baixado; o identificador técnico
  `creator_user_id` é removido das amostras CKAN antes de gravar em disco, registrando separadamente
  `sha256_raw` (resposta HTTP original) e `sha256_saved` (arquivo minimizado salvo).
- Arquivos brutos > 5 MB não são persistidos no repositório (apenas metadados e SHA-256 em streaming).
- Cada execução grava um snapshot datado em `data/sprint1/endpoints/runs/<YYYYMMDDTHHMMSSZ>/`
  além dos arquivos mais recentes em `data/sprint1/endpoints/`.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import ssl
import statistics
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import httpx
import truststore
from bs4 import BeautifulSoup

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "data" / "sprint1" / "endpoints"
SAMPLES_DIR = OUT_DIR / "samples"
RUNS_DIR = OUT_DIR / "runs"

USER_AGENT = "Mozilla/5.0 (compatible; GenericHTTPClient/1.0)"
MIN_HOST_INTERVAL_S = 1.05
REQUEST_TIMEOUT_S = 30.0
CONNECT_TIMEOUT_S = 15.0
MAX_RETRIES_PER_CALL = 3
LATENCY_RUNS = 3
MAX_SAVED_SAMPLE_BYTES = 5 * 1024 * 1024  # 5 MB

# Estado global de cadência por host (inclui redirecionamentos via event hook)
_LAST_HOST_REQUEST: dict[str, float] = {}
_REQUEST_SLEEP_ACCUM_S: float = 0.0


@dataclass
class ProbeSpec:
    id: str
    source_group: str
    endpoint_name: str
    url_tested: str
    url_reference: str
    method: str = "GET"
    extra_headers: dict[str, str] = field(default_factory=dict)
    use_os_truststore: bool = False
    save_sample: bool = True
    sample_ext: str = "json"
    parser_kind: str = "auto"
    stream_hash_if_large: bool = False
    strip_json_keys: tuple[str, ...] = ()
    auth_inference_note: str = ""
    notes: str = ""


def _wait_host_cadence(url: str) -> float:
    host = urlparse(url).netloc.lower()
    now = time.monotonic()
    last = _LAST_HOST_REQUEST.get(host)
    slept = 0.0
    if last is not None:
        remaining = MIN_HOST_INTERVAL_S - (now - last)
        if remaining > 0:
            t_s0 = time.perf_counter()
            time.sleep(remaining)
            slept = time.perf_counter() - t_s0
    _LAST_HOST_REQUEST[host] = time.monotonic()
    return slept


def _on_request_cadence(request: httpx.Request) -> None:
    """Event hook executado antes de cada requisição HTTP, inclusive saltos de redirect (M5)."""
    global _REQUEST_SLEEP_ACCUM_S
    _REQUEST_SLEEP_ACCUM_S += _wait_host_cadence(str(request.url))


def _make_client(use_os_truststore: bool, extra_headers: dict[str, str] | None = None) -> httpx.Client:
    headers = {"User-Agent": USER_AGENT}
    if extra_headers:
        headers.update(extra_headers)
    verify: bool | ssl.SSLContext = (
        truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT) if use_os_truststore else True
    )
    timeout = httpx.Timeout(REQUEST_TIMEOUT_S, connect=CONNECT_TIMEOUT_S)
    return httpx.Client(
        headers=headers,
        follow_redirects=True,
        timeout=timeout,
        verify=verify,
        event_hooks={"request": [_on_request_cadence]},
    )


def _single_request_with_retry(
    spec: ProbeSpec,
    run_idx: int,
) -> tuple[httpx.Response | None, float | None, str | None, list[dict[str, Any]]]:
    """Executa uma chamada com até MAX_RETRIES_PER_CALL tentativas e backoff exponencial (2s, 4s)."""
    last_error: str | None = None
    last_resp: httpx.Response | None = None
    last_ms: float | None = None
    attempts_log: list[dict[str, Any]] = []

    global _REQUEST_SLEEP_ACCUM_S
    for attempt in range(1, MAX_RETRIES_PER_CALL + 1):
        _REQUEST_SLEEP_ACCUM_S = 0.0
        t0 = time.perf_counter()
        try:
            with _make_client(spec.use_os_truststore, spec.extra_headers) as client:
                resp = client.request(spec.method, spec.url_tested)
            elapsed_ms = round(max(0.0, (time.perf_counter() - t0) - _REQUEST_SLEEP_ACCUM_S) * 1000.0, 2)
            last_resp = resp
            last_ms = elapsed_ms

            is_transient = resp.status_code in (429, 500, 502, 503, 504, 520, 522, 524)
            err_msg = f"HTTP {resp.status_code}" if resp.status_code >= 400 else None
            attempts_log.append(
                {
                    "run": run_idx,
                    "attempt": attempt,
                    "status_code": resp.status_code,
                    "final_url": str(resp.url),
                    "elapsed_ms": elapsed_ms,
                    "error": err_msg,
                }
            )
            if is_transient and attempt < MAX_RETRIES_PER_CALL:
                last_error = f"HTTP {resp.status_code} (tentativa {attempt}/{MAX_RETRIES_PER_CALL})"
                time.sleep(min(2.0 ** attempt, 8.0))  # backoff exponencial: 2s, 4s
                continue
            return resp, elapsed_ms, None, attempts_log
        except httpx.TimeoutException as exc:
            elapsed_ms = round(max(0.0, (time.perf_counter() - t0) - _REQUEST_SLEEP_ACCUM_S) * 1000.0, 2)
            last_ms = elapsed_ms
            last_error = f"{type(exc).__name__}: {exc}"
            attempts_log.append(
                {
                    "run": run_idx,
                    "attempt": attempt,
                    "status_code": None,
                    "final_url": None,
                    "elapsed_ms": elapsed_ms,
                    "error": last_error,
                }
            )
            if attempt < MAX_RETRIES_PER_CALL:
                time.sleep(min(2.0 ** attempt, 8.0))  # backoff exponencial: 2s, 4s
                continue
            return None, last_ms, last_error, attempts_log
        except Exception as exc:
            elapsed_ms = round(max(0.0, (time.perf_counter() - t0) - _REQUEST_SLEEP_ACCUM_S) * 1000.0, 2)
            last_error = f"{type(exc).__name__}: {exc}"
            attempts_log.append(
                {
                    "run": run_idx,
                    "attempt": attempt,
                    "status_code": None,
                    "final_url": None,
                    "elapsed_ms": elapsed_ms,
                    "error": last_error,
                }
            )
            return None, elapsed_ms, last_error, attempts_log

    return last_resp, last_ms, last_error, attempts_log


def _stream_sha256(url: str, use_os_truststore: bool = False) -> tuple[str | None, int | None, str | None]:
    """Calcula SHA-256 e tamanho de arquivo grande (>5 MB) em streaming sem gravá-lo em disco."""
    h = hashlib.sha256()
    total = 0
    try:
        with _make_client(use_os_truststore) as client:
            with client.stream("GET", url) as resp:
                if resp.status_code >= 400:
                    return None, None, f"HTTP {resp.status_code}"
                for chunk in resp.iter_bytes(chunk_size=65536):
                    h.update(chunk)
                    total += len(chunk)
        return h.hexdigest(), total, None
    except Exception as exc:
        return None, None, f"{type(exc).__name__}: {exc}"


def _check_zip_central_dir_pattern(url: str, size_bytes: int | None, pattern: bytes) -> list[str]:
    """Lê apenas os últimos 128 KB (diretório central) de um ZIP remoto via HTTP Range sem baixá-lo."""
    if not size_bytes or size_bytes <= 0:
        return []
    tail_start = max(0, size_bytes - 131072)
    try:
        with _make_client(False, {"Range": f"bytes={tail_start}-{size_bytes - 1}"}) as client:
            r = client.get(url)
            if r.status_code == 206:
                matches = re.findall(pattern, r.content, re.I)
                return [m.decode("latin1") for m in sorted(set(matches))]
    except Exception:
        return []
    return []


def _strip_keys_recursive(obj: Any, keys_to_strip: set[str]) -> tuple[Any, int]:
    """Remove recursivamente chaves técnicas (ex.: creator_user_id) antes de salvar amostra."""
    removed = 0
    if isinstance(obj, dict):
        out: dict[str, Any] = {}
        for k, v in obj.items():
            if k in keys_to_strip:
                removed += 1
                continue
            cleaned, n = _strip_keys_recursive(v, keys_to_strip)
            removed += n
            out[k] = cleaned
        return out, removed
    if isinstance(obj, list):
        out_list = []
        for item in obj:
            cleaned, n = _strip_keys_recursive(item, keys_to_strip)
            removed += n
            out_list.append(cleaned)
        return out_list, removed
    return obj, 0


def _extract_schema_and_count(spec: ProbeSpec, resp: httpx.Response) -> tuple[list[str], int | None, dict[str, Any]]:
    """Extrai campos do esquema, contagem de itens e metadados específicos sem armazenar PII."""
    extra: dict[str, Any] = {}
    if resp.status_code >= 400 or resp.status_code == 204 or spec.method == "HEAD":
        return [], None, extra

    ct = (resp.headers.get("content-type") or "").lower()
    kind = spec.parser_kind

    if kind == "auto":
        if "json" in ct:
            kind = "json"
        elif "xml" in ct:
            kind = "xml"
        elif "html" in ct:
            kind = "html"
        elif "text/plain" in ct:
            kind = "text"

    if kind in (
        "json",
        "ckan_package_list",
        "ckan_package_show",
        "ckan_package_search",
        "ckan_list",
        "geojson",
        "ibge_agregado",
        "stac_collections",
        "stac_search",
        "describe_feature_type",
        "querido_diario_gazettes",
    ):
        try:
            data = resp.json()
        except Exception:
            return [], None, extra

        if kind == "querido_diario_gazettes":
            total = data.get("total_gazettes") if isinstance(data, dict) else None
            fields = sorted(data.keys()) if isinstance(data, dict) else []
            extra["total_gazettes"] = total
            return fields, total, extra

        if kind == "ckan_package_list":
            res = data.get("result", []) if isinstance(data, dict) else []
            fields = list(data.keys()) if isinstance(data, dict) else []
            return fields, len(res), extra

        if kind == "ckan_list":
            res = data.get("result", []) if isinstance(data, dict) else []
            fields = list(data.keys()) if isinstance(data, dict) else []
            return fields, len(res), extra

        if kind == "ckan_package_show":
            res = data.get("result", {}) if isinstance(data, dict) else {}
            fields = sorted(k for k in res.keys() if k not in set(spec.strip_json_keys)) if isinstance(res, dict) else []
            resources = res.get("resources", []) if isinstance(res, dict) else []
            extra["package_name"] = res.get("name")
            extra["package_title"] = res.get("title")
            extra["license_id"] = res.get("license_id")
            extra["license_title"] = res.get("license_title")
            extra["organization"] = (res.get("organization") or {}).get("title")
            extra["resources"] = [
                {
                    "name": r.get("name"),
                    "format": r.get("format"),
                    "last_modified": r.get("last_modified") or r.get("created"),
                    "url": r.get("url"),
                }
                for r in resources
            ]
            return fields, len(resources), extra

        if kind == "ckan_package_search":
            res = data.get("result", {}) if isinstance(data, dict) else {}
            results = res.get("results", []) if isinstance(res, dict) else []
            fields = (
                sorted(k for k in results[0].keys() if k not in set(spec.strip_json_keys))
                if results and isinstance(results[0], dict)
                else sorted(res.keys())
            )
            extra["total_matched"] = res.get("count")
            return fields, res.get("count"), extra

        if kind == "geojson":
            feats = data.get("features", []) if isinstance(data, dict) else []
            prop_keys: list[str] = []
            if feats and isinstance(feats[0], dict):
                props = feats[0].get("properties") or {}
                if isinstance(props, dict):
                    prop_keys = sorted(props.keys())
            fields = ["type", "features[].id", "features[].geometry.type"] + [f"properties.{k}" for k in prop_keys]
            return fields, len(feats), extra

        if kind == "stac_collections":
            cols = data.get("collections", []) if isinstance(data, dict) else []
            fields = sorted(cols[0].keys()) if cols and isinstance(cols[0], dict) else sorted(data.keys())
            extra["collection_ids_sample"] = [c.get("id") for c in cols[:15]]
            return fields, len(cols), extra

        if kind == "stac_search":
            feats = data.get("features", []) if isinstance(data, dict) else []
            ctx = data.get("context", {}) if isinstance(data, dict) else {}
            fields = sorted(feats[0].keys()) if feats and isinstance(feats[0], dict) else sorted(data.keys())
            extra["matched"] = ctx.get("matched")
            extra["returned"] = ctx.get("returned", len(feats))
            if feats:
                extra["first_item_id"] = feats[0].get("id")
                extra["first_item_datetime"] = (feats[0].get("properties") or {}).get("datetime")
                extra["first_item_assets"] = sorted((feats[0].get("assets") or {}).keys())
            return fields, ctx.get("matched", len(feats)), extra

        if kind == "describe_feature_type":
            fts = data.get("featureTypes", []) if isinstance(data, dict) else []
            props = fts[0].get("properties", []) if fts else []
            fields = [f"{p.get('name')}:{p.get('localType')}" for p in props]
            extra["type_name"] = fts[0].get("typeName") if fts else None
            return fields, len(props), extra

        if kind == "ibge_agregado":
            if isinstance(data, list) and data:
                return sorted(data[0].keys()), len(data), extra
            if isinstance(data, dict):
                return sorted(data.keys()), 1, extra

        if isinstance(data, list):
            fields = sorted(data[0].keys()) if data and isinstance(data[0], dict) else []
            return fields, len(data), extra
        if isinstance(data, dict):
            return sorted(data.keys()), 1, extra

    if kind in ("wfs_capabilities", "wms_capabilities"):
        try:
            root = ET.fromstring(resp.content)
        except Exception:
            return [], None, extra

        if kind == "wfs_capabilities":
            ns_wfs = "{http://www.opengis.net/wfs/2.0}"
            fts = root.findall(f".//{ns_wfs}FeatureType")
            names = [ft.findtext(f"{ns_wfs}Name") or "" for ft in fts]
            workspaces: dict[str, int] = {}
            for n in names:
                ws = n.split(":", 1)[0] if ":" in n else "(default)"
                workspaces[ws] = workspaces.get(ws, 0) + 1
            extra["workspaces"] = dict(sorted(workspaces.items()))
            return (
                ["WFS_Capabilities", "FeatureType.Name", "FeatureType.Title", "FeatureType.Abstract", "FeatureType.DefaultCRS"],
                len(fts),
                extra,
            )

        if kind == "wms_capabilities":
            ns_wms = "{http://www.opengis.net/wms}"
            layers = [l for l in root.findall(f".//{ns_wms}Layer") if l.find(f"{ns_wms}Name") is not None]
            names = [l.findtext(f"{ns_wms}Name") or "" for l in layers]
            workspaces = {}
            for n in names:
                ws = n.split(":", 1)[0] if ":" in n else "(default)"
                workspaces[ws] = workspaces.get(ws, 0) + 1
            extra["workspaces"] = dict(sorted(workspaces.items()))
            return (
                ["WMS_Capabilities", "Layer.Name", "Layer.Title", "Layer.Abstract", "Layer.CRS"],
                len(layers),
                extra,
            )

    if kind == "html":
        soup = BeautifulSoup(resp.text, "html.parser")
        title = soup.title.get_text(strip=True) if soup.title else ""
        links = soup.find_all("a", href=True)
        extra["html_title"] = title
        return ["html.title", "a[href]"], len(links), extra

    if kind == "text":
        return ["text/plain"], 1, {"text_preview": resp.text[:200]}

    return [], None, extra


def _classify_auth(spec: ProbeSpec, resp: httpx.Response | None, raw_error: str | None) -> tuple[str, str]:
    """Separa estritamente o que foi observado via HTTP/TLS do que é inferido (R8)."""
    if resp is None:
        m = re.search(r"([A-Za-z]+Error|[A-Za-z]+Exception)", raw_error or "")
        err_kind = m.group(1) if m else "erro"
        return f"indeterminado ({err_kind})", spec.auth_inference_note

    if resp.status_code == 401:
        return "exigida (HTTP 401)", spec.auth_inference_note
    if resp.status_code == 403:
        if "volt-adc" in (resp.headers.get("server") or "").lower() or "f5 site" in resp.text.lower():
            return "bloqueio_waf_403 (F5/Volterra)", spec.auth_inference_note
        return "acesso_negado (HTTP 403)", spec.auth_inference_note
    if resp.status_code == 404:
        return "nao_encontrado (HTTP 404)", spec.auth_inference_note
    if resp.status_code == 204:
        return "resposta_vazia (HTTP 204)", spec.auth_inference_note
    if resp.status_code in (200, 206):
        return f"nenhuma_observada (HTTP {resp.status_code})", spec.auth_inference_note
    return f"status_http_{resp.status_code}", spec.auth_inference_note


def _save_sample_if_allowed(spec: ProbeSpec, raw_content: bytes) -> tuple[str | None, str, str | None, bool, str | None]:
    """
    Salva amostra <= 5 MB aplicando minimização quando configurada.
    Retorna: (sample_file, sha256_raw, sha256_saved, sample_minimized, minimization_note).
    """
    sha_raw = hashlib.sha256(raw_content).hexdigest()
    if not spec.save_sample or not raw_content:
        return None, sha_raw, None, False, None

    bytes_to_save = raw_content
    minimized = False
    min_note: str | None = None

    if spec.strip_json_keys:
        try:
            parsed = json.loads(raw_content.decode("utf-8"))
            cleaned, removed_count = _strip_keys_recursive(parsed, set(spec.strip_json_keys))
            if removed_count > 0:
                bytes_to_save = json.dumps(cleaned, ensure_ascii=False, indent=2).encode("utf-8")
                minimized = True
                keys_str = ", ".join(spec.strip_json_keys)
                min_note = f"Amostra minimizada antes de salvar: removidas {removed_count} ocorrencias de [{keys_str}]"
        except Exception:
            pass

    if len(bytes_to_save) > MAX_SAVED_SAMPLE_BYTES:
        return None, sha_raw, None, minimized, min_note

    SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    fname = f"{spec.id}.{spec.sample_ext}"
    fpath = SAMPLES_DIR / fname
    fpath.write_bytes(bytes_to_save)
    sha_saved = hashlib.sha256(bytes_to_save).hexdigest()
    return str(fpath.relative_to(REPO_ROOT)).replace("\\", "/"), sha_raw, sha_saved, minimized, min_note


def probe_endpoint(spec: ProbeSpec) -> tuple[dict[str, Any], bytes | None]:
    latencies: list[float] = []
    status_runs: list[int | None] = []
    attempts_detail: list[dict[str, Any]] = []
    final_resp: httpx.Response | None = None
    best_ok_resp: httpx.Response | None = None
    errors: list[str] = []

    for run_idx in range(1, LATENCY_RUNS + 1):
        resp, ms, err, att_log = _single_request_with_retry(spec, run_idx)
        attempts_detail.extend(att_log)
        if ms is not None:
            latencies.append(ms)
        status_runs.append(resp.status_code if resp is not None else None)
        if resp is not None:
            final_resp = resp
            if resp.status_code < 400:
                best_ok_resp = resp
        if err is not None:
            errors.append(f"run{run_idx}: {err}")

    selected_resp = best_ok_resp if best_ok_resp is not None else final_resp
    median_ms = round(statistics.median(latencies), 2) if latencies else None
    max_ms = round(max(latencies), 2) if latencies else None
    attempts_total = len(attempts_detail)
    retries_count = max(0, attempts_total - LATENCY_RUNS)

    transient_errors = [
        f"run{a['run']}.att{a['attempt']}:{a['error']}"
        for a in attempts_detail
        if a.get("error") is not None
    ]

    raw_error: str | None = None
    if selected_resp is None:
        raw_error = "; ".join(errors) if errors else "Sem resposta"
    elif selected_resp.status_code >= 400:
        snippet = re.sub(r"\s+", " ", selected_resp.text[:300]).strip()
        raw_error = f"HTTP {selected_resp.status_code}: {snippet}"
    elif any(s is None or s >= 400 for s in status_runs):
        raw_error = f"Instabilidade entre chamadas (status_runs={status_runs})" + (
            f"; {'; '.join(errors)}" if errors else ""
        )
    elif transient_errors:
        raw_error = f"Falhas transitorias superadas por retentativa: {'; '.join(transient_errors)}"

    content_bytes = selected_resp.content if selected_resp is not None else b""
    size_bytes: int | None = len(content_bytes) if selected_resp is not None else None
    if selected_resp is not None and spec.method == "HEAD":
        cl = selected_resp.headers.get("content-length")
        if cl and cl.isdigit():
            size_bytes = int(cl)

    sample_file: str | None = None
    sha256_raw: str | None = None
    sha256_saved: str | None = None
    sample_minimized = False
    minimization_note: str | None = None

    if selected_resp is not None:
        if spec.method == "HEAD" and spec.stream_hash_if_large and selected_resp.status_code == 200:
            s_sha, s_size, s_err = _stream_sha256(str(selected_resp.url), spec.use_os_truststore)
            sha256_raw = s_sha
            if s_size is not None:
                size_bytes = s_size
            if s_err:
                raw_error = f"{raw_error}; stream_hash: {s_err}" if raw_error else f"stream_hash: {s_err}"
        elif spec.method == "HEAD":
            sha256_raw = None
            sha256_saved = None
        elif content_bytes:
            sample_file, sha256_raw, sha256_saved, sample_minimized, minimization_note = _save_sample_if_allowed(
                spec, content_bytes
            )
        else:
            sha256_raw = hashlib.sha256(b"").hexdigest()
            sha256_saved = None

    schema_fields: list[str] = []
    item_count: int | None = None
    extra: dict[str, Any] = {}
    if selected_resp is not None:
        schema_fields, item_count, extra = _extract_schema_and_count(spec, selected_resp)

    auth_observed, auth_inferred = _classify_auth(spec, selected_resp, raw_error)

    record = {
        "id": spec.id,
        "source_group": spec.source_group,
        "endpoint_name": spec.endpoint_name,
        "url_reference": spec.url_reference,
        "url_tested": spec.url_tested,
        "final_url": str(selected_resp.url) if selected_resp is not None else None,
        "method": spec.method,
        "tls_mode": "os_truststore" if spec.use_os_truststore else "default_certifi",
        "http_status": selected_resp.status_code if selected_resp is not None else None,
        "http_status_runs": status_runs,
        "content_type": selected_resp.headers.get("content-type") if selected_resp is not None else None,
        "latency_ms_runs": latencies,
        "latency_ms_median": median_ms,
        "latency_ms_max": max_ms,
        "attempts_total": attempts_total,
        "retries_count": retries_count,
        "attempts_detail": attempts_detail,
        "transient_errors": transient_errors,
        "size_bytes": size_bytes,
        "auth_observed": auth_observed,
        "auth_inferred": auth_inferred,
        "item_count": item_count,
        "schema_fields": schema_fields,
        "sha256_raw": sha256_raw,
        "sha256_saved": sha256_saved,
        "sample_minimized": sample_minimized,
        "minimization_note": minimization_note,
        "sample_file": sample_file,
        "raw_error": raw_error,
        "extra": extra,
        "notes": spec.notes,
        "collected_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    return record, (content_bytes if selected_resp is not None and selected_resp.status_code < 400 else None)


def build_specs() -> list[ProbeSpec]:
    return [
        # --- 1. FORTALEZA EM MAPAS (Ipplan) ---
        ProbeSpec(
            id="fortaleza_mapas_categories",
            source_group="Fortaleza em Mapas",
            endpoint_name="API v1 — Categories",
            url_reference="https://mapas.fortaleza.ce.gov.br/api/v1/categories",
            url_tested="https://mapas.fortaleza.ce.gov.br/api/v1/categories",
            sample_ext="json",
            notes="Eixos temáticos do Fortaleza em Mapas (Ipplan).",
        ),
        ProbeSpec(
            id="fortaleza_mapas_subcategories",
            source_group="Fortaleza em Mapas",
            endpoint_name="API v1 — Subcategories",
            url_reference="https://mapas.fortaleza.ce.gov.br/api/v1/subcategories",
            url_tested="https://mapas.fortaleza.ce.gov.br/api/v1/subcategories",
            sample_ext="json",
            notes="Subcategorias temáticas.",
        ),
        ProbeSpec(
            id="fortaleza_mapas_maps",
            source_group="Fortaleza em Mapas",
            endpoint_name="API v1 — Maps (Catálogo)",
            url_reference="https://mapas.fortaleza.ce.gov.br/api/v1/maps",
            url_tested="https://mapas.fortaleza.ce.gov.br/api/v1/maps",
            sample_ext="json",
            notes="Catálogo completo de mapas publicados; audita FACT-003.",
        ),
        ProbeSpec(
            id="fortaleza_mapas_geojson_bairros",
            source_group="Fortaleza em Mapas",
            endpoint_name="API v1 — GeoJSON (id=21 Bairros)",
            url_reference="https://mapas.fortaleza.ce.gov.br/api/v1/geojson",
            url_tested="https://mapas.fortaleza.ce.gov.br/api/v1/geojson?id=21",
            sample_ext="geojson",
            parser_kind="geojson",
            notes="Parâmetro obrigatório ?id=<int>; id=21 corresponde aos 121 Bairros de Fortaleza (IDs técnicos/timeStamp podem variar entre coletas).",
        ),
        ProbeSpec(
            id="fortaleza_mapas_geoserver_wms",
            source_group="Fortaleza em Mapas",
            endpoint_name="GeoServer OWS — WMS GetCapabilities",
            url_reference="https://mapas.fortaleza.ce.gov.br/api/geoserver/ows",
            url_tested="https://mapas.fortaleza.ce.gov.br/api/geoserver/ows?service=WMS&version=1.3.0&request=GetCapabilities",
            sample_ext="xml",
            parser_kind="wms_capabilities",
            notes="Serviço OGC WMS 1.3.0 via proxy GeoServer do Ipplan.",
        ),
        ProbeSpec(
            id="fortaleza_mapas_geoserver_wfs",
            source_group="Fortaleza em Mapas",
            endpoint_name="GeoServer OWS — WFS GetCapabilities",
            url_reference="https://mapas.fortaleza.ce.gov.br/api/geoserver/ows",
            url_tested="https://mapas.fortaleza.ce.gov.br/api/geoserver/ows?service=WFS&version=2.0.0&request=GetCapabilities",
            sample_ext="xml",
            parser_kind="wfs_capabilities",
            notes="Serviço OGC WFS 2.0.0 via proxy GeoServer do Ipplan.",
        ),
        # --- 2. CKAN FORTALEZA ---
        ProbeSpec(
            id="ckan_package_list",
            source_group="CKAN Fortaleza",
            endpoint_name="CKAN API v3 — package_list",
            url_reference="https://dados.fortaleza.ce.gov.br/api/3/action/package_list",
            url_tested="https://dados.fortaleza.ce.gov.br/api/3/action/package_list",
            sample_ext="json",
            parser_kind="ckan_package_list",
            notes="Lista completa de slugs de datasets (inclui registros com nome de teste); audita FACT-003.",
        ),
        ProbeSpec(
            id="ckan_group_list",
            source_group="CKAN Fortaleza",
            endpoint_name="CKAN API v3 — group_list",
            url_reference="https://dados.fortaleza.ce.gov.br/api/3/action/",
            url_tested="https://dados.fortaleza.ce.gov.br/api/3/action/group_list",
            sample_ext="json",
            parser_kind="ckan_list",
            notes="Contagem de grupos temáticos (ref. cita 12 grupos).",
        ),
        ProbeSpec(
            id="ckan_organization_list",
            source_group="CKAN Fortaleza",
            endpoint_name="CKAN API v3 — organization_list",
            url_reference="https://dados.fortaleza.ce.gov.br/api/3/action/",
            url_tested="https://dados.fortaleza.ce.gov.br/api/3/action/organization_list",
            sample_ext="json",
            parser_kind="ckan_list",
            notes="Contagem de organizações publicadoras (inclui organizações com nome de teste).",
        ),
        ProbeSpec(
            id="ckan_package_show_gtfs",
            source_group="CKAN Fortaleza",
            endpoint_name="CKAN API v3 — package_show (GTFS)",
            url_reference="https://dados.fortaleza.ce.gov.br/api/3/action/package_show",
            url_tested="https://dados.fortaleza.ce.gov.br/api/3/action/package_show?id=especificacao-geral-feed-transito-gtfs-010-2025",
            sample_ext="json",
            parser_kind="ckan_package_show",
            strip_json_keys=("creator_user_id",),
            notes="Metadados do dataset GTFS; creator_user_id removido antes de gravar amostra (minimização).",
        ),
        ProbeSpec(
            id="ckan_package_search_gtfs",
            source_group="CKAN Fortaleza",
            endpoint_name="CKAN API v3 — package_search (q=gtfs)",
            url_reference="https://dados.fortaleza.ce.gov.br/api/3/action/",
            url_tested="https://dados.fortaleza.ce.gov.br/api/3/action/package_search?q=gtfs&rows=10",
            sample_ext="json",
            parser_kind="ckan_package_search",
            strip_json_keys=("creator_user_id",),
            notes="Verificação de GTFS no CKAN; creator_user_id removido antes de gravar amostra (minimização).",
        ),
        ProbeSpec(
            id="ckan_gtfs_zip_head",
            source_group="CKAN Fortaleza",
            endpoint_name="Recurso GTFS ZIP — HEAD + SHA-256 streaming",
            url_reference="https://dados.fortaleza.ce.gov.br/dataset/especificacao-geral-feed-transito-gtfs-010-2025",
            url_tested="https://dados.fortaleza.ce.gov.br/dataset/d6f1e64c-aca3-4867-8f39-53b7c9c2d211/resource/7058bfbe-5ba2-45f4-9a91-af1508a7c05b/download/arquivo_google.zip",
            method="HEAD",
            save_sample=False,
            stream_hash_if_large=True,
            notes="Arquivo > 5 MB não salvo no repositório; SHA-256 e tamanho coletados em streaming.",
        ),
        # --- 3. IDE-SEFIN ---
        ProbeSpec(
            id="ide_sefin_portal_home",
            source_group="IDE-SEFIN",
            endpoint_name="Portal — Página Inicial (taxa de atualização OMI)",
            url_reference="https://ide.sefin.fortaleza.ce.gov.br/",
            url_tested="https://ide.sefin.fortaleza.ce.gov.br/",
            sample_ext="html",
            parser_kind="html",
            notes="Fonte oficial citada na ref. 17; exibe taxa de atualização declarada 'Diário' para apartamentos (R2).",
        ),
        ProbeSpec(
            id="ide_sefin_noticia_2023",
            source_group="IDE-SEFIN",
            endpoint_name="Portal — Notícia 05/09/2023 (origem do número 214)",
            url_reference="https://ide.sefin.fortaleza.ce.gov.br/noticias/ide-cara-nova",
            url_tested="https://ide.sefin.fortaleza.ce.gov.br/noticias/ide-cara-nova",
            sample_ext="html",
            parser_kind="html",
            notes="Origem oficial do número 214 no catálogo de metadados em set/2023 (R1).",
        ),
        ProbeSpec(
            id="ide_sefin_licencas",
            source_group="IDE-SEFIN",
            endpoint_name="Portal — Licenças e Privacidade (CC BY 4.0 / LGPD)",
            url_reference="https://ide.sefin.fortaleza.ce.gov.br/licencas",
            url_tested="https://ide.sefin.fortaleza.ce.gov.br/licencas",
            sample_ext="html",
            parser_kind="html",
            notes="Licença CC BY 4.0 com exceções e cláusula de responsabilidade LGPD em reidentificação (R3).",
        ),
        ProbeSpec(
            id="ide_sefin_portal_geoservicos",
            source_group="IDE-SEFIN",
            endpoint_name="Portal — Página Geoserviços",
            url_reference="https://ide.sefin.fortaleza.ce.gov.br/geoservicos",
            url_tested="https://ide.sefin.fortaleza.ce.gov.br/geoservicos",
            sample_ext="html",
            parser_kind="html",
            notes="Página oficial da IDE-SEFIN que referencia os endpoints GeoServer WMS/WFS/WCS.",
        ),
        ProbeSpec(
            id="ide_sefin_wfs_capabilities",
            source_group="IDE-SEFIN",
            endpoint_name="GeoServer — WFS 2.0.0 GetCapabilities",
            url_reference="https://ide.sefin.fortaleza.ce.gov.br/geoservicos",
            url_tested="https://geoserver.sefin.fortaleza.ce.gov.br/geoserver/wfs?service=WFS&version=2.0.0&request=GetCapabilities",
            sample_ext="xml",
            parser_kind="wfs_capabilities",
            notes="Endpoint WFS oficial; audita FACT-003 e FACT-011.",
        ),
        ProbeSpec(
            id="ide_sefin_wms_capabilities",
            source_group="IDE-SEFIN",
            endpoint_name="GeoServer — WMS 1.3.0 GetCapabilities",
            url_reference="https://ide.sefin.fortaleza.ce.gov.br/geoservicos",
            url_tested="https://geoserver.sefin.fortaleza.ce.gov.br/geoserver/wms?service=WMS&version=1.3.0&request=GetCapabilities",
            sample_ext="xml",
            parser_kind="wms_capabilities",
            notes="Endpoint WMS oficial; audita FACT-003 e sobreposição com WFS.",
        ),
        ProbeSpec(
            id="ide_sefin_wcs_capabilities",
            source_group="IDE-SEFIN",
            endpoint_name="GeoServer — WCS 2.0.1 GetCapabilities",
            url_reference="https://ide.sefin.fortaleza.ce.gov.br/geoservicos",
            url_tested="https://geoserver.sefin.fortaleza.ce.gov.br/geoserver/wcs?service=WCS&version=2.0.1&request=GetCapabilities",
            sample_ext="html",
            auth_inference_note="servico_restrito_ou_bloqueado_para_este_cliente",
            notes="Serviço WCS anunciado no portal /geoservicos; verifica disponibilidade real (R7).",
        ),
        ProbeSpec(
            id="ide_sefin_geonetwork",
            source_group="IDE-SEFIN",
            endpoint_name="Catálogo de Metadados — GeoNetwork",
            url_reference="https://geonetwork.sefin.fortaleza.ce.gov.br/",
            url_tested="https://geonetwork.sefin.fortaleza.ce.gov.br/",
            sample_ext="html",
            auth_inference_note="servico_restrito_ou_bloqueado_para_este_cliente",
            notes="Catálogo GeoNetwork da IDE-SEFIN (R7).",
        ),
        ProbeSpec(
            id="ide_sefin_camada_omi_pgv",
            source_group="IDE-SEFIN",
            endpoint_name="Portal Linhagem — OMI:pgv_faces_quadra_valores",
            url_reference="https://ide.sefin.fortaleza.ce.gov.br/camadas/OMI:pgv_faces_quadra_valores",
            url_tested="https://ide.sefin.fortaleza.ce.gov.br/camadas/OMI:pgv_faces_quadra_valores",
            sample_ext="html",
            parser_kind="html",
            notes="Linhagem oficial da camada PGV (valor fiscal / IPTU / LC 033/2006 — B1). Sem registros individuais.",
        ),
        ProbeSpec(
            id="ide_sefin_camada_omi_terreno",
            source_group="IDE-SEFIN",
            endpoint_name="Portal Linhagem — OMI:ouv_preco_mercado_terreno",
            url_reference="https://ide.sefin.fortaleza.ce.gov.br/camadas/OMI:ouv_preco_mercado_terreno",
            url_tested="https://ide.sefin.fortaleza.ce.gov.br/camadas/OMI:ouv_preco_mercado_terreno",
            sample_ext="html",
            parser_kind="html",
            notes="Linhagem oficial da camada de terrenos (preço de oferta — B1). Sem registros individuais.",
        ),
        ProbeSpec(
            id="ide_sefin_camada_omi_apartamento",
            source_group="IDE-SEFIN",
            endpoint_name="Portal Linhagem — OMI:mercado_condominios_apartamento",
            url_reference="https://ide.sefin.fortaleza.ce.gov.br/camadas/OMI:mercado_condominios_apartamento",
            url_tested="https://ide.sefin.fortaleza.ce.gov.br/camadas/OMI:mercado_condominios_apartamento",
            sample_ext="html",
            parser_kind="html",
            notes="Linhagem oficial da camada de apartamentos (preço de oferta — B1). Sem registros individuais.",
        ),
        ProbeSpec(
            id="ide_sefin_camada_omi_salas",
            source_group="IDE-SEFIN",
            endpoint_name="Portal Linhagem — OMI:mercado_condominios_salas",
            url_reference="https://ide.sefin.fortaleza.ce.gov.br/camadas/OMI:mercado_condominios_salas",
            url_tested="https://ide.sefin.fortaleza.ce.gov.br/camadas/OMI:mercado_condominios_salas",
            sample_ext="html",
            parser_kind="html",
            notes="Linhagem oficial da camada de salas (preço de oferta em anúncios; resumo WFS vazio — B1). Sem registros individuais.",
        ),
        ProbeSpec(
            id="ide_sefin_camada_omi_casas",
            source_group="IDE-SEFIN",
            endpoint_name="Portal Linhagem — OMI:mercado_condominios_casas",
            url_reference="https://ide.sefin.fortaleza.ce.gov.br/camadas/OMI:mercado_condominios_casas",
            url_tested="https://ide.sefin.fortaleza.ce.gov.br/camadas/OMI:mercado_condominios_casas",
            sample_ext="html",
            parser_kind="html",
            notes="Página oficial da camada de casas (sem resumo e sem linhagem: provável oferta, não confirmada — B1). Sem registros individuais.",
        ),
        ProbeSpec(
            id="ide_sefin_camada_itbi_dados",
            source_group="IDE-SEFIN",
            endpoint_name="Portal Linhagem — TRIBUTARIO:itbi_dados",
            url_reference="https://ide.sefin.fortaleza.ce.gov.br/camadas/TRIBUTARIO:itbi_dados",
            url_tested="https://ide.sefin.fortaleza.ce.gov.br/camadas/TRIBUTARIO:itbi_dados",
            sample_ext="html",
            parser_kind="html",
            notes="Linhagem oficial de Guias de ITBI (transações declaradas com pagamento do débito extinto — R3). NAO BAIXAR REGISTROS ATE PARECER DO LEGAL GATE.",
        ),
        ProbeSpec(
            id="ide_sefin_omi_terreno_schema",
            source_group="IDE-SEFIN",
            endpoint_name="WFS DescribeFeatureType — OMI:ouv_preco_mercado_terreno",
            url_reference="https://ide.sefin.fortaleza.ce.gov.br/",
            url_tested="https://geoserver.sefin.fortaleza.ce.gov.br/geoserver/wfs?service=WFS&version=2.0.0&request=DescribeFeatureType&typeNames=OMI:ouv_preco_mercado_terreno&outputFormat=application/json",
            sample_ext="json",
            parser_kind="describe_feature_type",
            notes="Somente esquema (zero registros individuais); audita FACT-011.",
        ),
        ProbeSpec(
            id="ide_sefin_omi_apartamento_schema",
            source_group="IDE-SEFIN",
            endpoint_name="WFS DescribeFeatureType — OMI:mercado_condominios_apartamento",
            url_reference="https://ide.sefin.fortaleza.ce.gov.br/",
            url_tested="https://geoserver.sefin.fortaleza.ce.gov.br/geoserver/wfs?service=WFS&version=2.0.0&request=DescribeFeatureType&typeNames=OMI:mercado_condominios_apartamento&outputFormat=application/json",
            sample_ext="json",
            parser_kind="describe_feature_type",
            notes="Somente esquema (zero registros individuais); audita FACT-011.",
        ),
        ProbeSpec(
            id="ide_sefin_itbi_dados_schema",
            source_group="IDE-SEFIN",
            endpoint_name="WFS DescribeFeatureType — TRIBUTARIO:itbi_dados",
            url_reference="https://ide.sefin.fortaleza.ce.gov.br/",
            url_tested="https://geoserver.sefin.fortaleza.ce.gov.br/geoserver/wfs?service=WFS&version=2.0.0&request=DescribeFeatureType&typeNames=TRIBUTARIO:itbi_dados&outputFormat=application/json",
            sample_ext="json",
            parser_kind="describe_feature_type",
            notes="Somente esquema (zero registros individuais); NÃO baixar registros até parecer do Legal Gate (R3).",
        ),
        # --- 4. IBGE ---
        ProbeSpec(
            id="ibge_localidades_fortaleza",
            source_group="IBGE",
            endpoint_name="Localidades v1 — Município 2304400",
            url_reference="https://servicodados.ibge.gov.br/api/v1/localidades/municipios/2304400",
            url_tested="https://servicodados.ibge.gov.br/api/v1/localidades/municipios/2304400",
            sample_ext="json",
            notes="Metadados oficiais de localização e hierarquia geográfica de Fortaleza.",
        ),
        ProbeSpec(
            id="ibge_agregados_4714_metadados",
            source_group="IBGE",
            endpoint_name="Agregados v3 — Tabela 4714 Metadados (Censo 2022)",
            url_reference="https://servicodados.ibge.gov.br/api/v3/agregados/4714/metadados",
            url_tested="https://servicodados.ibge.gov.br/api/v3/agregados/4714/metadados",
            sample_ext="json",
            parser_kind="ibge_agregado",
            notes="Metadados da tabela 4714 (População, Área e Densidade — Censo 2022).",
        ),
        ProbeSpec(
            id="ibge_agregados_4714_fortaleza",
            source_group="IBGE",
            endpoint_name="Agregados v3 — Tabela 4714 Valores 2304400 (2022)",
            url_reference="https://servicodados.ibge.gov.br/api/v3/agregados/",
            url_tested="https://servicodados.ibge.gov.br/api/v3/agregados/4714/periodos/2022/variaveis/93|6318|614?localidades=N6[2304400]",
            sample_ext="json",
            parser_kind="ibge_agregado",
            notes="Consulta real de população residente, área territorial e densidade demográfica de Fortaleza.",
        ),
        ProbeSpec(
            id="ibge_malhas_v3_fortaleza",
            source_group="IBGE",
            endpoint_name="Malhas v3 — Município 2304400 (GeoJSON)",
            url_reference="https://servicodados.ibge.gov.br/api/v3/malhas/municipios/2304400",
            url_tested="https://servicodados.ibge.gov.br/api/v3/malhas/municipios/2304400?formato=application/vnd.geo+json",
            sample_ext="geojson",
            parser_kind="geojson",
            notes="Malha municipal oficial em GeoJSON pela API v3.",
        ),
        ProbeSpec(
            id="ibge_malhas_v4_fortaleza",
            source_group="IBGE",
            endpoint_name="Malhas v4 — Município 2304400 (GeoJSON)",
            url_reference="https://servicodados.ibge.gov.br/api/v4/malhas/municipios/2304400",
            url_tested="https://servicodados.ibge.gov.br/api/v4/malhas/municipios/2304400?formato=application/vnd.geo+json",
            sample_ext="geojson",
            parser_kind="geojson",
            notes="Malha municipal oficial em GeoJSON pela API v4.",
        ),
        # --- 5. QUERIDO DIÁRIO ---
        ProbeSpec(
            id="querido_diario_ref_cities_2304400",
            source_group="Querido Diário",
            endpoint_name="URL da Referência — /cities/2304400",
            url_reference="https://api.queridodiario.ok.org.br/cities/2304400",
            url_tested="https://api.queridodiario.ok.org.br/cities/2304400",
            sample_ext="json",
            notes="Host citado no plano mestre (api.queridodiario.ok.org.br).",
        ),
        ProbeSpec(
            id="querido_diario_atual_cities_2304400",
            source_group="Querido Diário",
            endpoint_name="URL Oficial Atual — /api/cities/2304400",
            url_reference="https://api.queridodiario.ok.org.br/cities/2304400",
            url_tested="https://queridodiario.ok.org.br/api/cities/2304400",
            sample_ext="json",
            notes="Redireciona para api.queridodiario.org.br; campo level é openness level (sem definição dos valores 0-3 na OpenAPI — R5).",
        ),
        ProbeSpec(
            id="querido_diario_atual_gazettes_2304400",
            source_group="Querido Diário",
            endpoint_name="URL Oficial Atual — /api/gazettes (2304400)",
            url_reference="https://api.queridodiario.ok.org.br/gazettes?territory_ids=2304400&size=5",
            url_tested="https://queridodiario.ok.org.br/api/gazettes?territory_ids=2304400&size=5",
            sample_ext="json",
            parser_kind="querido_diario_gazettes",
            notes="Consulta de edições indexadas de Fortaleza (2304400); redireciona para api.queridodiario.org.br.",
        ),
        ProbeSpec(
            id="querido_diario_atual_openapi",
            source_group="Querido Diário",
            endpoint_name="URL Oficial Atual — /api/openapi.json",
            url_reference="https://api.queridodiario.ok.org.br/docs",
            url_tested="https://queridodiario.ok.org.br/api/openapi.json",
            sample_ext="json",
            notes="Especificação OpenAPI 3.1.0 da API pública em queridodiario.ok.org.br/api -> api.queridodiario.org.br.",
        ),
        # --- 6. BRAZIL DATA CUBE (INPE) STAC ---
        ProbeSpec(
            id="inpe_bdc_stac_ref",
            source_group="INPE Brazil Data Cube",
            endpoint_name="URL da Referência — brazildatacube.dpi.inpe.br/stac/",
            url_reference="https://brazildatacube.dpi.inpe.br/stac/",
            url_tested="https://brazildatacube.dpi.inpe.br/stac/",
            sample_ext="html",
            notes="URL legada citada na referência; audita FACT-014.",
        ),
        ProbeSpec(
            id="inpe_bdc_stac_v1_root",
            source_group="INPE Brazil Data Cube",
            endpoint_name="URL Oficial Atual — STAC v1 Root (anônimo)",
            url_reference="https://brazildatacube.dpi.inpe.br/stac/",
            url_tested="https://data.inpe.br/bdc/stac/v1/",
            sample_ext="json",
            auth_inference_note="politica_declarada_inpe: transicao ate 2027-01-04 (aviso) / exigencia a partir de 2027-01-04 (FAQ)",
            notes="Catálogo STAC v1 atual do INPE em data.inpe.br; audita FACT-014.",
        ),
        ProbeSpec(
            id="inpe_bdc_stac_v1_collections",
            source_group="INPE Brazil Data Cube",
            endpoint_name="URL Oficial Atual — STAC v1 /collections (anônimo)",
            url_reference="https://brazildatacube.dpi.inpe.br/stac/",
            url_tested="https://data.inpe.br/bdc/stac/v1/collections",
            sample_ext="json",
            parser_kind="stac_collections",
            auth_inference_note="politica_declarada_inpe: transicao ate 2027-01-04 (aviso) / exigencia a partir de 2027-01-04 (FAQ)",
            notes="Listagem de coleções STAC sem token.",
        ),
        ProbeSpec(
            id="inpe_bdc_stac_v1_search_fortaleza",
            source_group="INPE Brazil Data Cube",
            endpoint_name="URL Oficial Atual — STAC v1 /search S2-16D-2 bbox Fortaleza (anônimo)",
            url_reference="https://brazildatacube.dpi.inpe.br/stac/",
            url_tested="https://data.inpe.br/bdc/stac/v1/search?collections=S2-16D-2&bbox=-38.65,-3.90,-38.40,-3.68&limit=2",
            sample_ext="json",
            parser_kind="stac_search",
            auth_inference_note="politica_declarada_inpe: transicao ate 2027-01-04 (aviso) / exigencia a partir de 2027-01-04 (FAQ)",
            notes="Busca de composições de 16 dias (S2-16D-2) sobre Fortaleza sem autenticação.",
        ),
        ProbeSpec(
            id="inpe_bdc_cog_range_anon",
            source_group="INPE Brazil Data Cube",
            endpoint_name="Asset COG Sentinel-2 NDVI — GET Range 0-1023 (anônimo)",
            url_reference="https://data.inpe.br/",
            url_tested="https://data.inpe.br/bdc/data/s2-16d/v2/038/010/2026/11/17/S2-16D_V2_038010_20261117_NDVI.tif",
            extra_headers={"Range": "bytes=0-1023"},
            save_sample=False,
            auth_inference_note="politica_declarada_inpe: transicao ate 2027-01-04 (aviso) / exigencia a partir de 2027-01-04 (FAQ)",
            notes="Teste de leitura parcial (1 KB) de COG sem token em 2026-12-29.",
        ),
        ProbeSpec(
            id="inpe_bdc_aviso_autenticacao",
            source_group="INPE Brazil Data Cube",
            endpoint_name="Comunicado Oficial — Autenticação BIG/BDC",
            url_reference="https://data.inpe.br/",
            url_tested="https://data.inpe.br/autenticacao-big-bdc/",
            sample_ext="html",
            parser_kind="html",
            notes="Comunicado oficial de 24/11/2026 (transição até 04/01/2027; após o prazo, obrigatória).",
        ),
        ProbeSpec(
            id="inpe_bdc_faq_autenticacao",
            source_group="INPE Brazil Data Cube",
            endpoint_name="FAQ Oficial — Autenticação BIG/BDC",
            url_reference="https://data.inpe.br/docs/faq/",
            url_tested="https://data.inpe.br/docs/faq/",
            sample_ext="html",
            parser_kind="html",
            notes="FAQ oficial informando exigência 'a partir de 04 de janeiro de 2027' (M2).",
        ),
        # --- 7. INMET (sem envio de chave fictícia — M9) ---
        ProbeSpec(
            id="inmet_estacoes_automaticas",
            source_group="INMET",
            endpoint_name="API Tempo — Estações Automáticas (/estacoes/T)",
            url_reference="https://apitempo.inmet.gov.br/estacoes/T",
            url_tested="https://apitempo.inmet.gov.br/estacoes/T",
            sample_ext="json",
            notes="Catálogo público de estações automáticas; verifica presença de estações no CE/Fortaleza.",
        ),
        ProbeSpec(
            id="inmet_estacoes_manuais",
            source_group="INMET",
            endpoint_name="API Tempo — Estações Convencionais (/estacoes/M)",
            url_reference="https://apitempo.inmet.gov.br/estacoes/M",
            url_tested="https://apitempo.inmet.gov.br/estacoes/M",
            sample_ext="json",
            notes="Catálogo público de estações convencionais; verifica presença de estações no CE/Fortaleza.",
        ),
        ProbeSpec(
            id="inmet_estacao_6m_anon",
            source_group="INMET",
            endpoint_name="API Tempo — Série 6 meses sem token (A369 Quixadá)",
            url_reference="https://apitempo.inmet.gov.br/estacao/",
            url_tested="https://apitempo.inmet.gov.br/estacao/2026-01-01/2026-06-30/A369",
            save_sample=False,
            auth_inference_note="hipotese_provavel: rota sem token voltou vazia (204); exigencia de token e a hipotese mais provavel",
            notes="Testa janela de 6 meses sem token em estação operante do CE (audita FACT-014; R8).",
        ),
        ProbeSpec(
            id="inmet_estacao_12m_anon",
            source_group="INMET",
            endpoint_name="API Tempo — Série 12 meses sem token (A369 Quixadá)",
            url_reference="https://apitempo.inmet.gov.br/estacao/",
            url_tested="https://apitempo.inmet.gov.br/estacao/2025-01-01/2025-12-31/A369",
            save_sample=False,
            auth_inference_note="hipotese_provavel: rota sem token voltou vazia (204); exigencia de token e a hipotese mais provavel",
            notes="Testa janela de 12 meses sem token em estação operante do CE (audita FACT-014; R8).",
        ),
        ProbeSpec(
            id="inmet_dados_historicos_portal",
            source_group="INMET",
            endpoint_name="Portal INMET — Página Dados Históricos Anuais (ZIP)",
            url_reference="https://portal.inmet.gov.br/dadoshistoricos",
            url_tested="https://portal.inmet.gov.br/dadoshistoricos",
            sample_ext="html",
            parser_kind="html",
            notes="Pacotes anuais ZIP sem token (série histórica inclui A305 Fortaleza até 2025 — R6).",
        ),
        ProbeSpec(
            id="inmet_dados_historicos_2025_zip_head",
            source_group="INMET",
            endpoint_name="Portal INMET — HEAD 2025.zip (Automáticas)",
            url_reference="https://portal.inmet.gov.br/dadoshistoricos",
            url_tested="https://portal.inmet.gov.br/uploads/dadoshistoricos/2025.zip",
            method="HEAD",
            save_sample=False,
            stream_hash_if_large=False,
            notes="HEAD apenas (> 5 MB, não baixado); diretório central verificado via Range para A305 (R6).",
        ),
        ProbeSpec(
            id="inmet_dados_historicos_2026_zip_head",
            source_group="INMET",
            endpoint_name="Portal INMET — HEAD 2026.zip (Automáticas)",
            url_reference="https://portal.inmet.gov.br/dadoshistoricos",
            url_tested="https://portal.inmet.gov.br/uploads/dadoshistoricos/2026.zip",
            method="HEAD",
            save_sample=False,
            stream_hash_if_large=False,
            notes="HEAD apenas (> 5 MB, não baixado); diretório central verificado via Range para A305 (R6).",
        ),
        # --- 8. SUPESP ---
        ProbeSpec(
            id="supesp_estatisticas_default_tls",
            source_group="SUPESP",
            endpoint_name="Estatísticas SSPDS — TLS padrão (certifi)",
            url_reference="https://www.ce.gov.br/supesp/estatistica-sspds/",
            url_tested="https://www.ce.gov.br/supesp/estatistica-sspds/",
            use_os_truststore=False,
            save_sample=False,
            notes="Testa com bundle CA padrão do Python/httpx (certifi).",
        ),
        ProbeSpec(
            id="supesp_estatisticas_os_tls",
            source_group="SUPESP",
            endpoint_name="Estatísticas SSPDS — TLS SO (truststore)",
            url_reference="https://www.ce.gov.br/supesp/estatistica-sspds/",
            url_tested="https://www.ce.gov.br/supesp/estatistica-sspds/",
            use_os_truststore=True,
            sample_ext="html",
            auth_inference_note="bloqueio_waf_para_este_cliente_rede_e_data",
            notes="Testa com truststore do SO (resolve CA intermediária); registra resposta bruta (WAF 403) sem contorno.",
        ),
        ProbeSpec(
            id="supesp_dominio_alternativo_os_tls",
            source_group="SUPESP",
            endpoint_name="Estatísticas SSPDS — Domínio alternativo supesp.ce.gov.br (truststore)",
            url_reference="https://www.ce.gov.br/supesp/estatistica-sspds/",
            url_tested="https://www.supesp.ce.gov.br/estatistica-sspds/",
            use_os_truststore=True,
            sample_ext="html",
            auth_inference_note="bloqueio_waf_para_este_cliente_rede_e_data",
            notes="Redireciona para ce.gov.br com cadência aplicada também no redirect (M5).",
        ),
    ]


def _extract_portal_lineage_snippet(raw_html: bytes | None) -> str:
    if not raw_html:
        return ""
    soup = BeautifulSoup(raw_html.decode("utf-8", errors="replace"), "html.parser")
    text = re.sub(r"\s+", " ", soup.get_text(" ", strip=True))
    m = re.search(r"Linhagem\s+(.*?)(?:\s+Tags\b|\s+Downloads\b|\s+Metadados\b|$)", text)
    if m:
        return m.group(1).strip()[:600]
    return ""


def build_derived_summaries(records_by_id: dict[str, dict[str, Any]], raw_payloads: dict[str, bytes]) -> dict[str, Any]:
    summaries: dict[str, Any] = {}

    # 1. FACT-003 counts + overlap + test-like records (R1, R9)
    maps_by_type: dict[str, int] = {}
    if "fortaleza_mapas_maps" in raw_payloads:
        try:
            maps_data = json.loads(raw_payloads["fortaleza_mapas_maps"].decode("utf-8"))
            for m in maps_data:
                t = str(m.get("type"))
                maps_by_type[t] = maps_by_type.get(t, 0) + 1
        except Exception:
            pass

    ckan_test_datasets: list[str] = []
    if "ckan_package_list" in raw_payloads:
        try:
            pkgs = json.loads(raw_payloads["ckan_package_list"].decode("utf-8")).get("result", [])
            ckan_test_datasets = [p for p in pkgs if any(k in p.lower() for k in ("audit-", "pentest"))]
        except Exception:
            pass

    ckan_test_orgs: list[str] = []
    if "ckan_organization_list" in raw_payloads:
        try:
            orgs = json.loads(raw_payloads["ckan_organization_list"].decode("utf-8")).get("result", [])
            ckan_test_orgs = [o for o in orgs if any(k in o.lower() for k in ("audit-", "pentest"))]
        except Exception:
            pass

    wfs_names: set[str] = set()
    wms_names: set[str] = set()
    if "ide_sefin_wfs_capabilities" in raw_payloads:
        wfs_root = ET.fromstring(raw_payloads["ide_sefin_wfs_capabilities"])
        wfs_names = {
            ft.findtext("{http://www.opengis.net/wfs/2.0}Name") or ""
            for ft in wfs_root.findall(".//{http://www.opengis.net/wfs/2.0}FeatureType")
        }
    if "ide_sefin_wms_capabilities" in raw_payloads:
        wms_root = ET.fromstring(raw_payloads["ide_sefin_wms_capabilities"])
        wms_names = {
            l.findtext("{http://www.opengis.net/wms}Name") or ""
            for l in wms_root.findall(".//{http://www.opengis.net/wms}Layer")
            if l.find("{http://www.opengis.net/wms}Name") is not None
        }

    summaries["fact_003_counts"] = {
        "ckan_datasets_count": records_by_id.get("ckan_package_list", {}).get("item_count"),
        "ckan_test_like_datasets": ckan_test_datasets,
        "ckan_groups_count": records_by_id.get("ckan_group_list", {}).get("item_count"),
        "ckan_organizations_count": records_by_id.get("ckan_organization_list", {}).get("item_count"),
        "ckan_test_like_organizations": ckan_test_orgs,
        "fortaleza_mapas_count": records_by_id.get("fortaleza_mapas_maps", {}).get("item_count"),
        "fortaleza_mapas_categories_count": records_by_id.get("fortaleza_mapas_categories", {}).get("item_count"),
        "fortaleza_mapas_subcategories_count": records_by_id.get("fortaleza_mapas_subcategories", {}).get("item_count"),
        "fortaleza_mapas_by_type": maps_by_type,
        "fortaleza_mapas_geoserver_wms_layers": records_by_id.get("fortaleza_mapas_geoserver_wms", {}).get("item_count"),
        "fortaleza_mapas_geoserver_wfs_feature_types": records_by_id.get("fortaleza_mapas_geoserver_wfs", {}).get("item_count"),
        "ide_sefin_wfs_feature_types": records_by_id.get("ide_sefin_wfs_capabilities", {}).get("item_count"),
        "ide_sefin_wms_named_layers": records_by_id.get("ide_sefin_wms_capabilities", {}).get("item_count"),
        "ide_sefin_wfs_not_in_wms_count": len(wfs_names - wms_names) if (wfs_names and wms_names) else None,
        "ide_sefin_wms_exclusive_count": len(wms_names - wfs_names) if (wfs_names and wms_names) else None,
        "ide_sefin_wcs_http_status": records_by_id.get("ide_sefin_wcs_capabilities", {}).get("http_status"),
        "ide_sefin_geonetwork_http_status": records_by_id.get("ide_sefin_geonetwork", {}).get("http_status"),
        "ide_sefin_wfs_workspaces": records_by_id.get("ide_sefin_wfs_capabilities", {}).get("extra", {}).get("workspaces"),
        "ide_sefin_wms_workspaces": records_by_id.get("ide_sefin_wms_capabilities", {}).get("extra", {}).get("workspaces"),
    }

    # 2. FACT-011 OMI layer-by-layer + ITBI (B1, R2, R3 — zero individual records downloaded)
    omi_portal_map = {
        "OMI:ouv_preco_mercado_terreno": ("ide_sefin_camada_omi_terreno", "oferta"),
        "OMI:mercado_condominios_apartamento": ("ide_sefin_camada_omi_apartamento", "oferta"),
        "OMI:mercado_condominios_salas": ("ide_sefin_camada_omi_salas", "oferta"),
        "OMI:mercado_condominios_casas": ("ide_sefin_camada_omi_casas", "provavel_oferta_nao_confirmada"),
        "OMI:pgv_faces_quadra_valores": ("ide_sefin_camada_omi_pgv", "valor_fiscal"),
    }
    omi_layers: list[dict[str, Any]] = []
    itbi_layers: list[dict[str, Any]] = []
    if "ide_sefin_wfs_capabilities" in raw_payloads:
        root = ET.fromstring(raw_payloads["ide_sefin_wfs_capabilities"])
        ns_wfs = "{http://www.opengis.net/wfs/2.0}"
        for ft in root.findall(f".//{ns_wfs}FeatureType"):
            name = ft.findtext(f"{ns_wfs}Name") or ""
            title = ft.findtext(f"{ns_wfs}Title") or ""
            abstract = (ft.findtext(f"{ns_wfs}Abstract") or "").strip()
            default_crs = ft.findtext(f"{ns_wfs}DefaultCRS") or ""
            if name.startswith("OMI:"):
                portal_id, natureza = omi_portal_map.get(name, ("", "indeterminado"))
                lineage = _extract_portal_lineage_snippet(raw_payloads.get(portal_id))
                omi_layers.append(
                    {
                        "name": name,
                        "title": title,
                        "natureza_semantica": natureza,
                        "wfs_abstract": abstract,
                        "portal_lineage_snippet": lineage,
                        "portal_url": records_by_id.get(portal_id, {}).get("url_tested"),
                        "default_crs": default_crs,
                    }
                )
            elif "itbi" in name.lower():
                itbi_layers.append(
                    {
                        "name": name,
                        "title": title,
                        "abstract": abstract,
                        "default_crs": default_crs,
                    }
                )

    home_daily_declared = False
    if "ide_sefin_portal_home" in raw_payloads:
        home_txt = raw_payloads["ide_sefin_portal_home"].decode("utf-8", errors="replace")
        home_daily_declared = bool(re.search(r"Taxa de atualiza.+Di[áa]rio", home_txt, re.I | re.S))

    summaries["fact_011_omi_metadata"] = {
        "omi_wfs_layers_classificadas": omi_layers,
        "apartamento_taxa_atualizacao_diaria_declarada_home": home_daily_declared,
        "itbi_wfs_layers": itbi_layers,
        "itbi_dados_portal_lineage_snippet": _extract_portal_lineage_snippet(raw_payloads.get("ide_sefin_camada_itbi_dados")),
        "itbi_dados_politica_coleta": "NAO_BAIXAR_REGISTROS_ATE_PARECER_LEGAL_GATE",
        "omi_terreno_fields": records_by_id.get("ide_sefin_omi_terreno_schema", {}).get("schema_fields"),
        "omi_apartamento_fields": records_by_id.get("ide_sefin_omi_apartamento_schema", {}).get("schema_fields"),
        "itbi_dados_fields": records_by_id.get("ide_sefin_itbi_dados_schema", {}).get("schema_fields"),
    }

    # 3. GTFS in CKAN
    transport_slugs: list[str] = []
    if "ckan_package_list" in raw_payloads:
        try:
            pkgs = json.loads(raw_payloads["ckan_package_list"].decode("utf-8")).get("result", [])
            transport_slugs = [
                p
                for p in pkgs
                if any(k in p.lower() for k in ("gtfs", "onibus", "transporte", "etufor", "mobilidade", "bicicletar"))
            ]
        except Exception:
            pass
    summaries["gtfs_ckan"] = {
        "search_q_gtfs_count": records_by_id.get("ckan_package_search_gtfs", {}).get("item_count"),
        "gtfs_package": records_by_id.get("ckan_package_show_gtfs", {}).get("extra"),
        "gtfs_zip_probe": {
            "url": records_by_id.get("ckan_gtfs_zip_head", {}).get("final_url"),
            "http_status": records_by_id.get("ckan_gtfs_zip_head", {}).get("http_status"),
            "content_type": records_by_id.get("ckan_gtfs_zip_head", {}).get("content_type"),
            "size_bytes": records_by_id.get("ckan_gtfs_zip_head", {}).get("size_bytes"),
            "sha256_raw": records_by_id.get("ckan_gtfs_zip_head", {}).get("sha256_raw"),
        },
        "transport_related_slugs_count": len(transport_slugs),
        "transport_related_slugs": transport_slugs,
    }

    # 4. Querido Diário 2304400
    qd_city = None
    if "querido_diario_atual_cities_2304400" in raw_payloads:
        try:
            qd_city = json.loads(raw_payloads["querido_diario_atual_cities_2304400"].decode("utf-8"))
        except Exception:
            pass
    summaries["querido_diario_2304400"] = {
        "ref_url_error": records_by_id.get("querido_diario_ref_cities_2304400", {}).get("raw_error"),
        "current_cities_final_url": records_by_id.get("querido_diario_atual_cities_2304400", {}).get("final_url"),
        "current_cities_http_status": records_by_id.get("querido_diario_atual_cities_2304400", {}).get("http_status"),
        "current_cities_latency_median_ms": records_by_id.get("querido_diario_atual_cities_2304400", {}).get("latency_ms_median"),
        "current_cities_latency_max_ms": records_by_id.get("querido_diario_atual_cities_2304400", {}).get("latency_ms_max"),
        "current_cities_payload": qd_city,
        "current_gazettes_final_url": records_by_id.get("querido_diario_atual_gazettes_2304400", {}).get("final_url"),
        "current_gazettes_http_status": records_by_id.get("querido_diario_atual_gazettes_2304400", {}).get("http_status"),
        "current_gazettes_latency_median_ms": records_by_id.get("querido_diario_atual_gazettes_2304400", {}).get("latency_ms_median"),
        "current_gazettes_latency_max_ms": records_by_id.get("querido_diario_atual_gazettes_2304400", {}).get("latency_ms_max"),
        "current_gazettes_total": records_by_id.get("querido_diario_atual_gazettes_2304400", {}).get("item_count"),
        "current_gazettes_error": records_by_id.get("querido_diario_atual_gazettes_2304400", {}).get("raw_error"),
        "current_openapi_latency_median_ms": records_by_id.get("querido_diario_atual_openapi", {}).get("latency_ms_median"),
        "current_openapi_latency_max_ms": records_by_id.get("querido_diario_atual_openapi", {}).get("latency_ms_max"),
    }

    # 5. FACT-014 (INPE BDC + INMET + A305 central directory check)
    inpe_notice_paragraphs: list[str] = []
    if "inpe_bdc_aviso_autenticacao" in raw_payloads:
        soup = BeautifulSoup(raw_payloads["inpe_bdc_aviso_autenticacao"].decode("utf-8", errors="replace"), "html.parser")
        for p in soup.find_all("p"):
            txt = p.get_text(" ", strip=True)
            if any(k in txt.lower() for k in ("24 de novembro", "04 de janeiro", "autentica", "obrigat")):
                inpe_notice_paragraphs.append(txt)

    inpe_faq_snippet = ""
    if "inpe_bdc_faq_autenticacao" in raw_payloads:
        soup_faq = BeautifulSoup(raw_payloads["inpe_bdc_faq_autenticacao"].decode("utf-8", errors="replace"), "html.parser")
        faq_txt = re.sub(r"\s+", " ", soup_faq.get_text(" ", strip=True))
        m_faq = re.search(r"A partir de 04 de janeiro de 2027.{0,220}", faq_txt, re.I)
        if m_faq:
            inpe_faq_snippet = m_faq.group(0).strip()

    inmet_ce_t: list[dict[str, Any]] = []
    inmet_ce_m: list[dict[str, Any]] = []
    if "inmet_estacoes_automaticas" in raw_payloads:
        try:
            for e in json.loads(raw_payloads["inmet_estacoes_automaticas"].decode("utf-8")):
                if e.get("SG_ESTADO") == "CE":
                    inmet_ce_t.append(
                        {
                            "CD_ESTACAO": e.get("CD_ESTACAO"),
                            "DC_NOME": e.get("DC_NOME"),
                            "CD_SITUACAO": e.get("CD_SITUACAO"),
                            "DT_INICIO_OPERACAO": e.get("DT_INICIO_OPERACAO"),
                        }
                    )
        except Exception:
            pass
    if "inmet_estacoes_manuais" in raw_payloads:
        try:
            for e in json.loads(raw_payloads["inmet_estacoes_manuais"].decode("utf-8")):
                if e.get("SG_ESTADO") == "CE":
                    inmet_ce_m.append(
                        {
                            "CD_ESTACAO": e.get("CD_ESTACAO"),
                            "DC_NOME": e.get("DC_NOME"),
                            "CD_SITUACAO": e.get("CD_SITUACAO"),
                            "DT_INICIO_OPERACAO": e.get("DT_INICIO_OPERACAO"),
                        }
                    )
        except Exception:
            pass

    size_2025 = records_by_id.get("inmet_dados_historicos_2025_zip_head", {}).get("size_bytes")
    size_2026 = records_by_id.get("inmet_dados_historicos_2026_zip_head", {}).get("size_bytes")
    a305_in_2025 = _check_zip_central_dir_pattern(
        "https://portal.inmet.gov.br/uploads/dadoshistoricos/2025.zip",
        size_2025,
        rb"INMET_NE_CE_A305[^\x00-\x1f/\\]{0,80}\.CSV",
    )
    a305_in_2026 = _check_zip_central_dir_pattern(
        "https://portal.inmet.gov.br/uploads/dadoshistoricos/2026.zip",
        size_2026,
        rb"INMET_NE_CE_A305[^\x00-\x1f/\\]{0,80}\.CSV",
    )

    summaries["fact_014_checks"] = {
        "inpe_ref_http_status": records_by_id.get("inpe_bdc_stac_ref", {}).get("http_status"),
        "inpe_v1_root_http_status": records_by_id.get("inpe_bdc_stac_v1_root", {}).get("http_status"),
        "inpe_v1_collections_count": records_by_id.get("inpe_bdc_stac_v1_collections", {}).get("item_count"),
        "inpe_v1_search_s2_matched": records_by_id.get("inpe_bdc_stac_v1_search_fortaleza", {}).get("item_count"),
        "inpe_cog_range_http_status": records_by_id.get("inpe_bdc_cog_range_anon", {}).get("http_status"),
        "inpe_official_notice_paragraphs": inpe_notice_paragraphs,
        "inpe_official_faq_snippet": inpe_faq_snippet,
        "inmet_automatic_total": records_by_id.get("inmet_estacoes_automaticas", {}).get("item_count"),
        "inmet_manual_total": records_by_id.get("inmet_estacoes_manuais", {}).get("item_count"),
        "inmet_ce_automatic_count": len(inmet_ce_t),
        "inmet_ce_automatic_stations": inmet_ce_t,
        "inmet_ce_manual_count": len(inmet_ce_m),
        "inmet_ce_manual_stations": inmet_ce_m,
        "inmet_fortaleza_present_in_catalog": any(
            "FORTALEZA" in str(s.get("DC_NOME", "")).upper() for s in (inmet_ce_t + inmet_ce_m)
        ),
        "inmet_6m_anon_status": records_by_id.get("inmet_estacao_6m_anon", {}).get("http_status"),
        "inmet_12m_anon_status": records_by_id.get("inmet_estacao_12m_anon", {}).get("http_status"),
        "inmet_bulk_2025_zip_head_status": records_by_id.get("inmet_dados_historicos_2025_zip_head", {}).get("http_status"),
        "inmet_bulk_2025_zip_size_bytes": size_2025,
        "inmet_bulk_2025_zip_a305_files": a305_in_2025,
        "inmet_bulk_2026_zip_head_status": records_by_id.get("inmet_dados_historicos_2026_zip_head", {}).get("http_status"),
        "inmet_bulk_2026_zip_size_bytes": size_2026,
        "inmet_bulk_2026_zip_a305_files": a305_in_2026,
    }

    # 6. IBGE 4714 values
    ibge_4714_values: dict[str, Any] = {}
    if "ibge_agregados_4714_fortaleza" in raw_payloads:
        try:
            arr = json.loads(raw_payloads["ibge_agregados_4714_fortaleza"].decode("utf-8"))
            for var in arr:
                vid = var.get("id")
                vname = var.get("variavel")
                unidade = var.get("unidade")
                serie = var["resultados"][0]["series"][0]["serie"]
                ibge_4714_values[f"{vid}_{vname}"] = {"unidade": unidade, "serie": serie}
        except Exception:
            pass
    summaries["ibge_4714_fortaleza_2022"] = ibge_4714_values

    # 7. SUPESP check
    summaries["supesp_check"] = {
        "default_tls_error": records_by_id.get("supesp_estatisticas_default_tls", {}).get("raw_error"),
        "os_tls_http_status": records_by_id.get("supesp_estatisticas_os_tls", {}).get("http_status"),
        "os_tls_raw_error": records_by_id.get("supesp_estatisticas_os_tls", {}).get("raw_error"),
        "alt_domain_http_status": records_by_id.get("supesp_dominio_alternativo_os_tls", {}).get("http_status"),
        "alt_domain_raw_error": records_by_id.get("supesp_dominio_alternativo_os_tls", {}).get("raw_error"),
    }

    return summaries


def write_outputs(results: list[dict[str, Any]], summaries: dict[str, Any], started_dt: datetime) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    run_id = started_dt.strftime("%Y%m%dT%H%M%SZ")
    run_dir = RUNS_DIR / run_id
    run_dir.mkdir(parents=True, exist_ok=True)

    json_payload = {
        "metadata": {
            "script": "scripts/sprint1/probe_endpoints.py",
            "run_id": run_id,
            "run_snapshot_dir": str(run_dir.relative_to(REPO_ROOT)).replace("\\", "/"),
            "started_at_utc": started_dt.isoformat(),
            "finished_at_utc": datetime.now(timezone.utc).isoformat(),
            "user_agent": USER_AGENT,
            "min_host_interval_seconds": MIN_HOST_INTERVAL_S,
            "cadence_includes_redirects": True,
            "backoff_policy": "exponential (2s, 4s)",
            "timeout_seconds": REQUEST_TIMEOUT_S,
            "max_retries_per_call": MAX_RETRIES_PER_CALL,
            "latency_runs_per_endpoint": LATENCY_RUNS,
            "max_saved_sample_bytes": MAX_SAVED_SAMPLE_BYTES,
            "total_endpoints_probed": len(results),
            "hash_semantics": "sha256_raw corresponde a resposta HTTP original; sha256_saved corresponde ao arquivo gravado em disco (diferem quando sample_minimized=true). Hashes comprovam a integridade da copia salva na coleta, nao imutabilidade remota.",
        },
        "derived_summaries": summaries,
        "endpoints": results,
    }
    json_text = json.dumps(json_payload, ensure_ascii=False, indent=2)
    (OUT_DIR / "endpoints_results.json").write_text(json_text, encoding="utf-8")
    (run_dir / "endpoints_results.json").write_text(json_text, encoding="utf-8")

    csv_fields = [
        "id",
        "source_group",
        "endpoint_name",
        "url_reference",
        "url_tested",
        "final_url",
        "method",
        "tls_mode",
        "http_status",
        "content_type",
        "latency_ms_median",
        "latency_ms_max",
        "attempts_total",
        "retries_count",
        "transient_errors",
        "size_bytes",
        "auth_observed",
        "auth_inferred",
        "item_count",
        "schema_fields_count",
        "schema_fields_preview",
        "sha256_raw",
        "sha256_saved",
        "sample_minimized",
        "minimization_note",
        "sample_file",
        "raw_error",
        "collected_at_utc",
    ]
    for target_csv in (OUT_DIR / "endpoints_summary.csv", run_dir / "endpoints_summary.csv"):
        with target_csv.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=csv_fields)
            writer.writeheader()
            for r in results:
                sf = r.get("schema_fields") or []
                writer.writerow(
                    {
                        "id": r["id"],
                        "source_group": r["source_group"],
                        "endpoint_name": r["endpoint_name"],
                        "url_reference": r["url_reference"],
                        "url_tested": r["url_tested"],
                        "final_url": r["final_url"] or "",
                        "method": r["method"],
                        "tls_mode": r["tls_mode"],
                        "http_status": "" if r["http_status"] is None else r["http_status"],
                        "content_type": r["content_type"] or "",
                        "latency_ms_median": "" if r["latency_ms_median"] is None else r["latency_ms_median"],
                        "latency_ms_max": "" if r["latency_ms_max"] is None else r["latency_ms_max"],
                        "attempts_total": r["attempts_total"],
                        "retries_count": r["retries_count"],
                        "transient_errors": "; ".join(r.get("transient_errors") or []),
                        "size_bytes": "" if r["size_bytes"] is None else r["size_bytes"],
                        "auth_observed": r["auth_observed"],
                        "auth_inferred": r["auth_inferred"],
                        "item_count": "" if r["item_count"] is None else r["item_count"],
                        "schema_fields_count": len(sf),
                        "schema_fields_preview": "; ".join(sf[:12]),
                        "sha256_raw": r["sha256_raw"] or "",
                        "sha256_saved": r["sha256_saved"] or "",
                        "sample_minimized": str(r["sample_minimized"]).lower(),
                        "minimization_note": r["minimization_note"] or "",
                        "sample_file": r["sample_file"] or "",
                        "raw_error": r["raw_error"] or "",
                        "collected_at_utc": r["collected_at_utc"],
                    }
                )
    return run_dir


def main() -> None:
    started_dt = datetime.now(timezone.utc)
    specs = build_specs()
    results: list[dict[str, Any]] = []
    records_by_id: dict[str, dict[str, Any]] = {}
    raw_payloads: dict[str, bytes] = {}

    print(f"Iniciando validação empírica de {len(specs)} endpoints ({started_dt.isoformat()})...")
    for idx, spec in enumerate(specs, start=1):
        rec, payload = probe_endpoint(spec)
        results.append(rec)
        records_by_id[spec.id] = rec
        if payload is not None:
            raw_payloads[spec.id] = payload
        status_str = str(rec["http_status"]) if rec["http_status"] is not None else "ERR"
        print(
            f"[{idx:02d}/{len(specs)}] {spec.id}: status={status_str} "
            f"med_ms={rec['latency_ms_median']} max_ms={rec['latency_ms_max']} "
            f"att={rec['attempts_total']} size={rec['size_bytes']} items={rec['item_count']}"
        )

    summaries = build_derived_summaries(records_by_id, raw_payloads)
    run_dir = write_outputs(results, summaries, started_dt)
    print(f"Concluído! Resultados salvos em {OUT_DIR} e snapshot em {run_dir}")


if __name__ == "__main__":
    main()

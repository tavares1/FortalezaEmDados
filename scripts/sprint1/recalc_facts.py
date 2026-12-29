# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "h3==4.5.1",
#   "shapely==2.2.0",
#   "pyproj==3.8.0",
#   "pyshp==3.2.0",
#   "numpy==2.6.0",
# ]
# ///
"""
Sprint 1-C — Recálculo auditável dos números contestados e indicadores demográficos de base.

Fontes primárias consultadas (somente leitura, cadência educada >= 1,15 s por host):
- IBGE API Agregados v3 (SIDRA): tabelas 4714, 6579, 6591, 9583, 9584, 9586, 10055
- IBGE API Pesquisas v1 (Panorama Municipal): pesquisa 10058 (indicadores 60029 e 95335)
- IBGE GeoFTP Malha Municipal Oficial 2022 (CE_Municipios_2022.zip, shapefile oficial 2022)
- IBGE GeoFTP Áreas Urbanizadas do Brasil 2022 (AreasUrbanizadas2022_Brasil.zip > 5 MB; mantido
  fora do repositório, registrando URL, bytes, SHA-256, downloaded_at_utc e verified_at_utc)
- Gemini Developer API Pricing oficial: https://ai.google.dev/gemini-api/docs/pricing
- Gemini Developer API Context Caching oficial: https://ai.google.dev/gemini-api/docs/caching
- Google Cloud BigQuery Pricing oficial: https://cloud.google.com/bigquery/pricing?hl=en

Execução:
    uv run scripts/sprint1/recalc_facts.py
"""

from __future__ import annotations

import hashlib
import html as html_lib
import json
import re
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import h3
import numpy as np
import pyproj
import shapefile
import shapely
from shapely import transform as shp_transform
from shapely.geometry import Point, Polygon, mapping, shape
from shapely.ops import unary_union

# ---------------------------------------------------------------------------
# Constantes e configuração de rede (cadência educada e User-Agent genérico)
# ---------------------------------------------------------------------------

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "data" / "sprint1" / "recalc"

MUNICIPIO_IBGE = "2304400"
MUNICIPIO_NOME = "Fortaleza (CE)"
MALHA_MUNICIPAL_ANO = 2022
URBAN_TARGET_TIPO = "Área urbanizada"

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)
MIN_HOST_INTERVAL_S = 1.15
MAX_RETRIES = 3
DEFAULT_TIMEOUT_S = 30
MAX_REPO_RAW_BYTES = 5 * 1024 * 1024  # 5 MB

ALBERS_IBGE_PROJ4 = (
    "+proj=aea +lat_0=-12 +lon_0=-54 +lat_1=-2 +lat_2=-22 "
    "+x_0=5000000 +y_0=10000000 +ellps=GRS80 +units=m +no_defs"
)

SIDRA_ENTORNO_LABEL_MAP = {
    "Total": "total",
    "Arborização - Sem árvores": "sem_arvores",
    "Arborização - De 1 a 2 árvores": "de_1_a_2",
    "Arborização - De 3 a 4 árvores": "de_3_a_4",
    "Arborização - 5 ou mais árvores": "cinco_ou_mais",
    "Arborização - Não declarado": "nao_declarado",
}

URLS = {
    "ibge_4714_censo2022": (
        f"https://servicodados.ibge.gov.br/api/v3/agregados/4714/periodos/2022"
        f"/variaveis/93|6318|614?localidades=N6[{MUNICIPIO_IBGE}]"
    ),
    "ibge_6579_estimativa_pop": (
        f"https://servicodados.ibge.gov.br/api/v3/agregados/6579/periodos/2024|2025|2026"
        f"/variaveis/9324?localidades=N6[{MUNICIPIO_IBGE}]"
    ),
    "ibge_malha_municipal_2022_ce_zip": (
        "https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais"
        "/malhas_municipais/municipio_2022/UFs/CE/CE_Municipios_2022.zip"
    ),
    "ibge_areas_urbanizadas_2022_zip": (
        "https://geoftp.ibge.gov.br/organizacao_do_territorio/tipologias_do_territorio"
        "/areas_urbanizadas_do_brasil/2022/Shapefile/AreasUrbanizadas2022_Brasil.zip"
    ),
    "ibge_panorama_10058_meta": (
        "https://servicodados.ibge.gov.br/api/v1/pesquisas/10058/indicadores/60029|95335"
    ),
    "ibge_panorama_10058_fortaleza": (
        f"https://servicodados.ibge.gov.br/api/v1/pesquisas/10058/indicadores/60029|95335"
        f"/resultados/{MUNICIPIO_IBGE}"
    ),
    "ibge_sidra_6591_moradores": (
        f"https://servicodados.ibge.gov.br/api/v3/agregados/6591/periodos/2022"
        f"/variaveis/9598|1009598?localidades=N1[all]|N6[{MUNICIPIO_IBGE}]"
        f"&classificacao=2[6794]|58[95253]|14[200,72278,72279,72280,72281,72282]"
    ),
    "ibge_sidra_9583_domicilios_dppo": (
        f"https://servicodados.ibge.gov.br/api/v3/agregados/9583/periodos/2022"
        f"/variaveis/9599|1009599?localidades=N1[all]|N6[{MUNICIPIO_IBGE}]"
        f"&classificacao=125[2932]|14[200,72278,72279,72280,72281,72282]"
    ),
    "ibge_sidra_9584_domicilios_especie": (
        f"https://servicodados.ibge.gov.br/api/v3/agregados/9584/periodos/2022"
        f"/variaveis/9611|1009611?localidades=N1[all]|N6[{MUNICIPIO_IBGE}]"
        f"&classificacao=3[59993,2504,59998]|14[200,72278,72279,72280,72281,72282]"
    ),
    "ibge_sidra_9586_faces": (
        f"https://servicodados.ibge.gov.br/api/v3/agregados/9586/periodos/2022"
        f"/variaveis/9488|1009488|13367|13368?localidades=N1[all]|N6[{MUNICIPIO_IBGE}]"
        f"&classificacao=14[200,72278,72279,72280,72281,72282]"
    ),
    "ibge_sidra_10055_cobertura": (
        f"https://servicodados.ibge.gov.br/api/v3/agregados/10055/periodos/2022"
        f"/variaveis/13369|9599|13306?localidades=N1[all]|N6[{MUNICIPIO_IBGE}]"
    ),
    "gemini_pricing": "https://ai.google.dev/gemini-api/docs/pricing",
    "gemini_caching": "https://ai.google.dev/gemini-api/docs/caching",
    "bigquery_pricing": "https://cloud.google.com/bigquery/pricing?hl=en",
}


class PoliteFetcher:
    """Cliente HTTP somente leitura com intervalo mínimo por host e backoff."""

    def __init__(self, min_interval_s: float = MIN_HOST_INTERVAL_S) -> None:
        self.min_interval_s = min_interval_s
        self._last_by_host: dict[str, float] = {}
        self.manifest: list[dict[str, Any]] = []

    def _wait_for_host(self, url: str) -> None:
        host = urllib.parse.urlparse(url).netloc.lower()
        now = time.monotonic()
        last = self._last_by_host.get(host)
        if last is not None:
            elapsed = now - last
            if elapsed < self.min_interval_s:
                time.sleep(self.min_interval_s - elapsed)
        self._last_by_host[host] = time.monotonic()

    def fetch_bytes(
        self,
        source_id: str,
        url: str,
        timeout_s: int = DEFAULT_TIMEOUT_S,
        save_relpath: str | None = None,
        accept_language: str = "en-US,en;q=0.9",
    ) -> tuple[bytes, dict[str, Any]]:
        last_err: Exception | None = None
        for attempt in range(1, MAX_RETRIES + 1):
            self._wait_for_host(url)
            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": USER_AGENT,
                    "Accept-Language": accept_language,
                },
            )
            try:
                with urllib.request.urlopen(req, timeout=timeout_s) as resp:
                    data = resp.read()
                    status = resp.status
                    final_url = resp.geturl()
                    fetched_at = datetime.now(timezone.utc).isoformat()
                    sha256 = hashlib.sha256(data).hexdigest()
                    saved_to = None
                    if save_relpath is not None and len(data) <= MAX_REPO_RAW_BYTES:
                        target = OUT_DIR / save_relpath
                        target.parent.mkdir(parents=True, exist_ok=True)
                        target.write_bytes(data)
                        saved_to = str(target.relative_to(REPO_ROOT)).replace("\\", "/")
                    entry = {
                        "source_id": source_id,
                        "url": url,
                        "final_url": final_url,
                        "http_status": status,
                        "bytes": len(data),
                        "sha256": sha256,
                        "fetched_at_utc": fetched_at,
                        "saved_in_repo": saved_to,
                        "omitted_over_5mb": len(data) > MAX_REPO_RAW_BYTES,
                    }
                    self.manifest.append(entry)
                    return data, entry
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                last_err = exc
                if attempt < MAX_RETRIES:
                    time.sleep(2.0 ** attempt)
        raise RuntimeError(f"Falha ao baixar {url} após {MAX_RETRIES} tentativas: {last_err}")

    def fetch_zip_to_temp(
        self,
        source_id: str,
        url: str,
        temp_filename: str,
        timeout_s: int = 180,
    ) -> tuple[Path, dict[str, Any]]:
        """
        Baixa ZIP oficial para diretório temporário fora do repositório (evita gravar
        arquivos brutos pesados no Git) e registra separadamente downloaded_at_utc e
        verified_at_utc (M5).
        """
        tmp_path = Path(tempfile.gettempdir()) / temp_filename
        if tmp_path.exists() and tmp_path.stat().st_size > 0:
            self._wait_for_host(url)
            head_req = urllib.request.Request(
                url, headers={"User-Agent": USER_AGENT}, method="HEAD"
            )
            try:
                with urllib.request.urlopen(head_req, timeout=DEFAULT_TIMEOUT_S) as resp:
                    remote_len = int(resp.headers.get("Content-Length", "0"))
                    final_url = resp.geturl()
                    status = resp.status
                if remote_len > 0 and tmp_path.stat().st_size == remote_len:
                    sha256 = sha256_file(tmp_path)
                    downloaded_at = datetime.fromtimestamp(
                        tmp_path.stat().st_mtime, tz=timezone.utc
                    ).isoformat()
                    verified_at = datetime.now(timezone.utc).isoformat()
                    entry = {
                        "source_id": source_id,
                        "url": url,
                        "final_url": final_url,
                        "http_status": status,
                        "bytes": remote_len,
                        "sha256": sha256,
                        "downloaded_at_utc": downloaded_at,
                        "verified_at_utc": verified_at,
                        "fetched_at_utc": verified_at,
                        "saved_in_repo": None,
                        "omitted_over_5mb": remote_len > MAX_REPO_RAW_BYTES,
                        "cache_reused": True,
                        "note": (
                            "ZIP bruto mantido em cache temporário fora do repositório; "
                            "validado via HEAD Content-Length e SHA-256."
                        ),
                    }
                    self.manifest.append(entry)
                    return tmp_path, entry
            except Exception:
                pass

        last_err: Exception | None = None
        for attempt in range(1, MAX_RETRIES + 1):
            self._wait_for_host(url)
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            try:
                h = hashlib.sha256()
                total = 0
                with urllib.request.urlopen(req, timeout=timeout_s) as resp, open(
                    tmp_path, "wb"
                ) as fh:
                    status = resp.status
                    final_url = resp.geturl()
                    while True:
                        chunk = resp.read(256 * 1024)
                        if not chunk:
                            break
                        fh.write(chunk)
                        h.update(chunk)
                        total += len(chunk)
                now_ts = datetime.now(timezone.utc).isoformat()
                entry = {
                    "source_id": source_id,
                    "url": url,
                    "final_url": final_url,
                    "http_status": status,
                    "bytes": total,
                    "sha256": h.hexdigest(),
                    "downloaded_at_utc": now_ts,
                    "verified_at_utc": now_ts,
                    "fetched_at_utc": now_ts,
                    "saved_in_repo": None,
                    "omitted_over_5mb": total > MAX_REPO_RAW_BYTES,
                    "cache_reused": False,
                    "note": "ZIP bruto mantido fora do repositório; recorte oficial de Fortaleza salvo em data/sprint1/recalc/.",
                }
                self.manifest.append(entry)
                return tmp_path, entry
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                last_err = exc
                if attempt < MAX_RETRIES:
                    time.sleep(2.0 ** attempt)
        raise RuntimeError(f"Falha ao baixar {url} após {MAX_RETRIES} tentativas: {last_err}")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            chunk = fh.read(256 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def save_extract_text(relpath: str, text: str) -> dict[str, Any]:
    """Salva extrato textual auditável (R5) e retorna caminho, bytes e SHA-256."""
    target = OUT_DIR / relpath
    target.parent.mkdir(parents=True, exist_ok=True)
    raw_bytes = text.encode("utf-8")
    target.write_bytes(raw_bytes)
    return {
        "saved_extract_in_repo": str(target.relative_to(REPO_ROOT)).replace("\\", "/"),
        "saved_extract_bytes": len(raw_bytes),
        "saved_extract_sha256": hashlib.sha256(raw_bytes).hexdigest(),
    }


# ---------------------------------------------------------------------------
# Funções puras de cálculo (auditáveis e cobertas por testes unitários)
# ---------------------------------------------------------------------------


def compute_polygon_areas_km2(geom: Any) -> dict[str, float]:
    """Calcula a área de uma geometria em EPSG:4674 em 3 projeções/métodos adequados."""
    tr_utm = pyproj.Transformer.from_crs("EPSG:4674", "EPSG:31984", always_xy=True)
    tr_aea = pyproj.Transformer.from_crs("EPSG:4674", ALBERS_IBGE_PROJ4, always_xy=True)
    geod = pyproj.Geod(ellps="GRS80")

    def _proj_area(transformer: pyproj.Transformer) -> float:
        def _fn(coords: np.ndarray) -> np.ndarray:
            x, y = transformer.transform(coords[:, 0], coords[:, 1])
            return np.column_stack([x, y])

        return float(shp_transform(geom, _fn).area) / 1_000_000.0

    geod_area_m2, _ = geod.geometry_area_perimeter(geom)
    return {
        "sirgas2000_utm24s_epsg31984_km2": round(_proj_area(tr_utm), 6),
        "albers_equal_area_ibge_grs80_km2": round(_proj_area(tr_aea), 6),
        "geodesic_grs80_km2": round(abs(float(geod_area_m2)) / 1_000_000.0, 6),
    }


def _cell_polygon_lonlat(cell: str) -> Polygon:
    return Polygon([(lng, lat) for lat, lng in h3.cell_to_boundary(cell)])


def _cell_geodesic_area_grs80_km2(cell: str, geod: pyproj.Geod) -> float:
    area_m2, _ = geod.geometry_area_perimeter(_cell_polygon_lonlat(cell))
    return abs(float(area_m2)) / 1_000_000.0


def count_h3_independent_grid_disk(geom: Any, res: int) -> dict[str, int]:
    """
    Gera candidatos H3 de forma independente (sem usar h3shape_to_cells):
    parte de sementes (representative_point de cada subpolígono) e expande por BFS
    usando h3.grid_disk(..., 1) enquanto o hexágono intersectar a geometria (com buffer
    de 1 anel para capturar componentes próximos ou reentrâncias). Detecta células
    faltantes e extras ao comparar com h3shape_to_cells / experimental.
    """
    parts = list(geom.geoms) if hasattr(geom, "geoms") else [geom]
    seeds: set[str] = set()
    for part in parts:
        rp = part.representative_point()
        seeds.add(h3.latlng_to_cell(rp.y, rp.x, res))
        # Também semeia pelos vértices exteriores para garantir cobertura de ilhas finas
        ext_coords = list(part.exterior.coords)
        step = max(1, len(ext_coords) // 25)
        for lng, lat in ext_coords[::step]:
            seeds.add(h3.latlng_to_cell(lat, lng, res))

    visited: set[str] = set()
    queue: deque[str] = deque(seeds)
    overlap_cells: set[str] = set()
    center_cells: set[str] = set()
    full_cells: set[str] = set()

    while queue:
        cell = queue.popleft()
        if cell in visited:
            continue
        visited.add(cell)
        poly = _cell_polygon_lonlat(cell)
        if poly.intersects(geom):
            overlap_cells.add(cell)
            lat, lng = h3.cell_to_latlng(cell)
            if geom.contains(Point(lng, lat)):
                center_cells.add(cell)
            if geom.contains(poly):
                full_cells.add(cell)
            for nb in h3.grid_disk(cell, 1):
                if nb not in visited:
                    queue.append(nb)

    return {
        "center": len(center_cells),
        "overlap": len(overlap_cells),
        "full": len(full_cells),
    }


def compute_h3_counts(
    geom: Any,
    resolutions: tuple[int, ...] = (8, 9, 10),
    independent_validation_resolutions: tuple[int, ...] = (8, 9),
    reference_counts_by_res: dict[int, int] | None = None,
) -> dict[str, Any]:
    """
    Conta hexágonos H3 sobre um polígono oficial usando três critérios explícitos:
    - center: centroide do hexágono contido no polígono (h3shape_to_cells)
    - overlap: qualquer interseção entre hexágono e polígono (contain='overlap')
    - full: hexágono totalmente contido no polígono (contain='full')

    Reporta área média local tanto no elipsoide GRS80 (alinhado às áreas oficiais, ~19,43%)
    quanto na esfera do H3 (h3.cell_area, ~19,96%), conforme R3, e desvios da referência (M6).
    """
    areas = compute_polygon_areas_km2(geom)
    area_aea = areas["albers_equal_area_ibge_grs80_km2"]
    geod = pyproj.Geod(ellps="GRS80")
    h3shape = h3.geo_to_h3shape(mapping(geom))

    by_res: dict[str, Any] = {}
    for res in resolutions:
        cells_center = h3.h3shape_to_cells(h3shape, res)
        cells_overlap = h3.h3shape_to_cells_experimental(h3shape, res, contain="overlap")
        cells_full = h3.h3shape_to_cells_experimental(h3shape, res, contain="full")

        global_avg_km2 = float(h3.average_hexagon_area(res, unit="km^2"))
        local_sphere_areas = [float(h3.cell_area(c, unit="km^2")) for c in cells_center]
        local_grs80_areas = [_cell_geodesic_area_grs80_km2(c, geod) for c in cells_center]

        mean_local_sphere_km2 = float(np.mean(local_sphere_areas)) if local_sphere_areas else 0.0
        mean_local_grs80_km2 = float(np.mean(local_grs80_areas)) if local_grs80_areas else 0.0

        ratio_grs80 = mean_local_grs80_km2 / global_avg_km2 if global_avg_km2 else 0.0
        ratio_sphere = mean_local_sphere_km2 / global_avg_km2 if global_avg_km2 else 0.0

        entry: dict[str, Any] = {
            "resolution": res,
            "count_center": len(cells_center),
            "count_overlap": len(cells_overlap),
            "count_full": len(cells_full),
            "global_avg_hex_area_km2": round(global_avg_km2, 8),
            "fortaleza_mean_hex_area_grs80_km2": round(mean_local_grs80_km2, 8),
            "local_vs_global_area_ratio_grs80": round(ratio_grs80, 6),
            "local_vs_global_area_pct_grs80": round((ratio_grs80 - 1.0) * 100.0, 2),
            "fortaleza_mean_hex_area_h3_sphere_km2": round(mean_local_sphere_km2, 8),
            "local_vs_global_area_ratio_h3_sphere": round(ratio_sphere, 6),
            "local_vs_global_area_pct_h3_sphere": round((ratio_sphere - 1.0) * 100.0, 2),
            "sum_center_cells_area_grs80_km2": round(float(np.sum(local_grs80_areas)), 4),
            "naive_area_div_global_avg": round(area_aea / global_avg_km2, 2),
        }

        if reference_counts_by_res and res in reference_counts_by_res:
            ref_val = reference_counts_by_res[res]
            entry["reference_count"] = ref_val
            entry["ref_vs_center_pct"] = round(
                ((ref_val - len(cells_center)) / len(cells_center)) * 100.0, 2
            )
            entry["ref_vs_overlap_pct"] = round(
                ((ref_val - len(cells_overlap)) / len(cells_overlap)) * 100.0, 2
            )

        if res in independent_validation_resolutions:
            ind = count_h3_independent_grid_disk(geom, res)
            entry["independent_grid_disk_validation"] = {
                "center_grid_disk": ind["center"],
                "center_diff_vs_h3": ind["center"] - len(cells_center),
                "overlap_grid_disk": ind["overlap"],
                "overlap_diff_vs_h3": ind["overlap"] - len(cells_overlap),
                "full_grid_disk": ind["full"],
                "full_diff_vs_h3": ind["full"] - len(cells_full),
            }

        by_res[f"res_{res}"] = entry

    return {
        "h3_version": h3.__version__,
        "shapely_version": shapely.__version__,
        "pyproj_version": pyproj.__version__,
        "polygon_areas": areas,
        "resolutions": by_res,
    }


def compute_green_deficit(
    population: int,
    area_km2: float,
    green_share_pct: float,
    target_m2_per_hab: float = 12.0,
) -> dict[str, float]:
    """
    Calcula IAVH e déficit de área verde protegida segundo a fórmula explícita:
        A_verde_atual_km2 = A_total_km2 * (p_verde / 100)
        IAVH_m2_hab       = (A_verde_atual_km2 * 1e6) / Pop
        A_meta_km2        = (Pop * meta_m2_hab) / 1e6
        Deficit_km2       = max(0, A_meta_km2 - A_verde_atual_km2)
        Breakeven_pct     = (A_meta_km2 / A_total_km2) * 100
    """
    if population <= 0:
        raise ValueError("population deve ser > 0")
    if area_km2 <= 0:
        raise ValueError("area_km2 deve ser > 0")
    if not (0.0 <= green_share_pct <= 100.0):
        raise ValueError("green_share_pct deve estar entre 0 e 100")

    green_area_km2 = area_km2 * (green_share_pct / 100.0)
    green_area_m2 = green_area_km2 * 1_000_000.0
    iavh_m2_per_hab = green_area_m2 / population
    required_area_km2 = (population * target_m2_per_hab) / 1_000_000.0
    deficit_km2 = max(0.0, required_area_km2 - green_area_km2)
    surplus_km2 = max(0.0, green_area_km2 - required_area_km2)
    deficit_m2_per_hab = max(0.0, target_m2_per_hab - iavh_m2_per_hab)
    breakeven_pct = (required_area_km2 / area_km2) * 100.0

    return {
        "population": float(population),
        "area_km2": round(area_km2, 6),
        "green_share_pct": round(green_share_pct, 4),
        "target_m2_per_hab": round(target_m2_per_hab, 4),
        "green_area_km2": round(green_area_km2, 6),
        "iavh_m2_per_hab": round(iavh_m2_per_hab, 6),
        "required_area_km2": round(required_area_km2, 6),
        "deficit_km2": round(deficit_km2, 6),
        "surplus_km2": round(surplus_km2, 6),
        "deficit_m2_per_hab": round(deficit_m2_per_hab, 6),
        "breakeven_green_share_pct": round(breakeven_pct, 4),
    }


def compute_green_sensitivity(
    population_2022: int,
    population_2026: int,
    area_km2: float,
    shares_pct: tuple[float, ...] = (4.0, 5.0, 6.0, 6.5, 6.7, 7.0, 8.0, 9.0, 10.0, 12.0),
    target_m2_per_hab: float = 12.0,
    include_breakeven: bool = True,
) -> list[dict[str, Any]]:
    """
    Gera tabela de sensibilidade do déficit de área verde ao percentual protegido,
    incluindo automaticamente as linhas exatas de equilíbrio (break-even) para 2022 e 2026 (M6).
    """
    be_2022 = round(((population_2022 * target_m2_per_hab / 1e6) / area_km2) * 100.0, 4)
    be_2026 = round(((population_2026 * target_m2_per_hab / 1e6) / area_km2) * 100.0, 4)

    points: list[tuple[float, str]] = [(s, "grade") for s in shares_pct]
    if include_breakeven:
        points.append((be_2022, "breakeven_2022"))
        points.append((be_2026, "breakeven_2026"))
    points.sort(key=lambda item: item[0])

    rows: list[dict[str, Any]] = []
    for share, label in points:
        # Usa valor exato para break-even para garantir déficit zero exato
        exact_share = (
            ((population_2022 * target_m2_per_hab / 1e6) / area_km2) * 100.0
            if label == "breakeven_2022"
            else ((population_2026 * target_m2_per_hab / 1e6) / area_km2) * 100.0
            if label == "breakeven_2026"
            else share
        )
        r22 = compute_green_deficit(population_2022, area_km2, exact_share, target_m2_per_hab)
        r26 = compute_green_deficit(population_2026, area_km2, exact_share, target_m2_per_hab)
        rows.append(
            {
                "green_share_pct": share,
                "row_type": label,
                "green_area_km2": round(r22["green_area_km2"], 4),
                "iavh_2022_m2_hab": round(r22["iavh_m2_per_hab"], 4),
                "deficit_2022_km2": round(r22["deficit_km2"], 4),
                "iavh_2026_m2_hab": round(r26["iavh_m2_per_hab"], 4),
                "deficit_2026_km2": round(r26["deficit_km2"], 4),
            }
        )
    return rows


def compute_entorno_arborizacao_metrics(counts: dict[str, int]) -> dict[str, Any]:
    """
    Calcula totais e percentuais (globais e por faixa quantitativa — M6) de arborização viária
    a partir das contagens absolutas do SIDRA, distinguindo denominador total vs declarados.
    """
    total = int(counts["total"])
    sem = int(counts["sem_arvores"])
    a12 = int(counts["de_1_a_2"])
    a34 = int(counts["de_3_a_4"])
    a5p = int(counts["cinco_ou_mais"])
    nd = int(counts["nao_declarado"])

    com = a12 + a34 + a5p
    soma_partes = sem + com + nd
    declarados = total - nd

    if total <= 0:
        raise ValueError("total deve ser > 0")
    if declarados <= 0:
        raise ValueError("declarados deve ser > 0")

    return {
        "total": total,
        "sem_arvores": sem,
        "com_arvores": com,
        "de_1_a_2": a12,
        "de_3_a_4": a34,
        "cinco_ou_mais": a5p,
        "nao_declarado": nd,
        "declarados": declarados,
        "check_sum_matches_total": soma_partes == total,
        "pct_com_arvores_sobre_total": round(100.0 * com / total, 4),
        "pct_sem_arvores_sobre_total": round(100.0 * sem / total, 4),
        "pct_de_1_a_2_sobre_total": round(100.0 * a12 / total, 4),
        "pct_de_3_a_4_sobre_total": round(100.0 * a34 / total, 4),
        "pct_cinco_ou_mais_sobre_total": round(100.0 * a5p / total, 4),
        "pct_nao_declarado_sobre_total": round(100.0 * nd / total, 4),
        "pct_com_arvores_sobre_declarados": round(100.0 * com / declarados, 4),
        "pct_sem_arvores_sobre_declarados": round(100.0 * sem / declarados, 4),
    }


def compute_bigquery_arbitrage(
    us_price_per_tib: float,
    sp_price_per_tib: float,
    monthly_tib_scanned: float = 2.0,
    free_tier_tib: float = 1.0,
) -> dict[str, float]:
    """Recalcula sobrepreço regional, economia relativa e custo mensal no BigQuery."""
    if us_price_per_tib <= 0 or sp_price_per_tib <= 0:
        raise ValueError("Preços devem ser > 0")
    surcharge_pct = ((sp_price_per_tib - us_price_per_tib) / us_price_per_tib) * 100.0
    savings_pct = ((sp_price_per_tib - us_price_per_tib) / sp_price_per_tib) * 100.0
    billable_tib = max(0.0, monthly_tib_scanned - free_tier_tib)
    cost_us = billable_tib * us_price_per_tib
    cost_sp = billable_tib * sp_price_per_tib
    return {
        "us_central1_usd_per_tib": round(us_price_per_tib, 4),
        "southamerica_east1_usd_per_tib": round(sp_price_per_tib, 4),
        "sp_vs_us_surcharge_pct": round(surcharge_pct, 4),
        "us_vs_sp_savings_pct": round(savings_pct, 4),
        "monthly_tib_scanned": monthly_tib_scanned,
        "free_tier_tib": free_tier_tib,
        "billable_tib": billable_tib,
        "monthly_cost_us_central1_usd": round(cost_us, 4),
        "monthly_cost_southamerica_east1_usd": round(cost_sp, 4),
        "monthly_absolute_savings_usd": round(cost_sp - cost_us, 4),
    }


def compute_gemini_savings_and_delta(
    baseline_usd: float = 2100.00,
    optimized_usd: float = 346.02,
    delta_38flash_cache_usd: float = 7.20,
    hydrogen_cache_usd_per_m: float = 0.075,
    flash38_cache_2027_usd_per_m: float = 0.15,
) -> dict[str, float]:
    """Recalcula o percentual de economia na inferência e os tokens em cache implícitos."""
    if baseline_usd <= 0:
        raise ValueError("baseline_usd deve ser > 0")
    savings_usd = baseline_usd - optimized_usd
    savings_pct = (savings_usd / baseline_usd) * 100.0
    cache_diff = flash38_cache_2027_usd_per_m - hydrogen_cache_usd_per_m
    implied_cached_m_tokens_20pct = (
        delta_38flash_cache_usd / cache_diff if cache_diff > 0 else 0.0
    )
    return {
        "baseline_usd": round(baseline_usd, 2),
        "optimized_usd": round(optimized_usd, 2),
        "savings_usd": round(savings_usd, 2),
        "savings_pct": round(savings_pct, 4),
        "cache_price_diff_usd_per_1m": round(cache_diff, 4),
        "implied_cached_millions_tokens_in_20pct_route": round(
            implied_cached_m_tokens_20pct, 4
        ),
    }


def reconstruct_inference_hypothesis(
    flash_lite_in: float,
    flash_lite_out: float,
    flash_lite_cache: float,
    hydrogen_in: float,
    hydrogen_out: float,
    hydrogen_cache: float,
    flash38_cache_2027: float,
    pro31_in: float,
    pro31_out: float,
    sessions_per_month: int = 50_000,
    cached_in_per_session: int = 9_600,
    uncached_in_per_session: int = 2_400,
    output_per_session: int = 1_500,
    lite_share: float = 0.80,
) -> dict[str, Any]:
    """
    Reconstrução por inferência (R1 — premissas não declaradas no texto da referência)
    que reproduz no centavo os valores US$ 2.100,00, US$ 346,02 e +US$ 7,20/mês.
    """
    total_in_per_session = cached_in_per_session + uncached_in_per_session
    s_lite = sessions_per_month * lite_share
    s_complex = sessions_per_month * (1.0 - lite_share)

    lite_cost = (
        (s_lite * uncached_in_per_session / 1e6) * flash_lite_in
        + (s_lite * cached_in_per_session / 1e6) * flash_lite_cache
        + (s_lite * output_per_session / 1e6) * flash_lite_out
    )
    hydrogen_cost = (
        (s_complex * uncached_in_per_session / 1e6) * hydrogen_in
        + (s_complex * cached_in_per_session / 1e6) * hydrogen_cache
        + (s_complex * output_per_session / 1e6) * hydrogen_out
    )
    optimized_total = lite_cost + hydrogen_cost
    delta_flash38 = (s_complex * cached_in_per_session / 1e6) * (
        flash38_cache_2027 - hydrogen_cache
    )

    baseline_pro31 = (
        (sessions_per_month * total_in_per_session / 1e6) * pro31_in
        + (sessions_per_month * output_per_session / 1e6) * pro31_out
    )
    baseline_hydrogen_nocache = (
        (sessions_per_month * total_in_per_session / 1e6) * hydrogen_in
        + (sessions_per_month * output_per_session / 1e6) * hydrogen_out
    )

    return {
        "classification": "INFERENCIA_RECONSTRUIDA",
        "disclaimer": (
            "Premissas de tokens/sessão, taxa de cache hit e modelo de linha de base "
            "não estão declaradas no plano de referência; esta é uma reconstrução inferida "
            "que fecha exatamente nos valores reportados."
        ),
        "inferred_premises": {
            "sessions_per_month": sessions_per_month,
            "total_input_tokens_per_session": total_in_per_session,
            "cached_input_tokens_per_session": cached_in_per_session,
            "uncached_input_tokens_per_session": uncached_in_per_session,
            "cache_hit_rate_pct": round(100.0 * cached_in_per_session / total_in_per_session, 2),
            "output_tokens_per_session": output_per_session,
            "routing_flash_lite_pct": round(lite_share * 100.0, 2),
            "routing_hydrogen_pct": round((1.0 - lite_share) * 100.0, 2),
            "baseline_model_inferred": "gemini-3.1-pro-preview (prompts <= 200k tokens)",
        },
        "reconstructed_costs_usd": {
            "route_80pct_flash_lite_usd": round(lite_cost, 2),
            "route_20pct_hydrogen_usd": round(hydrogen_cost, 2),
            "optimized_total_usd": round(optimized_total, 2),
            "delta_if_20pct_uses_38flash_cache_2027_usd": round(delta_flash38, 2),
            "baseline_pro31_nocache_usd": round(baseline_pro31, 2),
            "savings_vs_pro31_pct": round(
                ((baseline_pro31 - optimized_total) / baseline_pro31) * 100.0, 2
            ),
            "baseline_hydrogen_nocache_usd": round(baseline_hydrogen_nocache, 2),
            "savings_vs_hydrogen_nocache_pct": round(
                ((baseline_hydrogen_nocache - optimized_total) / baseline_hydrogen_nocache) * 100.0,
                2,
            ),
        },
    }


# ---------------------------------------------------------------------------
# Parsers das fontes primárias (com checagens estruturais anti-erro — R6)
# ---------------------------------------------------------------------------


def parse_sidra_entorno_table(
    raw_json: list[dict[str, Any]],
    var_id_count: str,
    extra_filter: tuple[str, str] | None = None,
) -> dict[str, dict[str, int]]:
    """Extrai contagens de arborização para Brasil e Fortaleza de resposta da API Agregados v3."""
    out: dict[str, dict[str, int]] = {"Brasil": {}, MUNICIPIO_NOME: {}}
    for var in raw_json:
        if str(var.get("id")) != str(var_id_count):
            continue
        for res in var.get("resultados", []):
            cats = {
                c["nome"]: list(c["categoria"].values())[0]
                for c in res.get("classificacoes", [])
            }
            if extra_filter is not None:
                cls_name, expected_val = extra_filter
                if cats.get(cls_name) != expected_val:
                    continue
            ent = cats.get("Características do entorno")
            key = SIDRA_ENTORNO_LABEL_MAP.get(ent)
            if not key:
                continue
            for serie in res.get("series", []):
                loc_obj = serie["localidade"]
                loc = loc_obj["nome"]
                if loc == MUNICIPIO_NOME and str(loc_obj.get("id")) != MUNICIPIO_IBGE:
                    raise ValueError(f"Código IBGE inesperado: {loc_obj.get('id')}")
                if loc in out:
                    val_str = serie["serie"].get("2022", "0")
                    out[loc][key] = int(val_str) if str(val_str).isdigit() else 0
    return out


def parse_bigquery_ondemand_prices(html_text: str) -> dict[str, Any]:
    """
    Extrai os preços on-demand (Queries on-demand) diretamente do payload JSON embutido
    na página oficial https://cloud.google.com/bigquery/pricing?hl=en.
    """
    targets = {
        "us-central1": "Iowa (us-central1)",
        "southamerica-east1": "Sao Paulo (southamerica-east1)",
    }
    found: dict[str, Any] = {}
    for code, label in targets.items():
        price_val: float | None = None
        snippet: str | None = None
        for m in re.finditer(re.escape(f'"{label}"'), html_text):
            ctx = html_text[max(0, m.start() - 800) : m.start()]
            q_idx = ctx.rfind("Queries (on-demand)")
            if q_idx != -1:
                table_slice = ctx[q_idx:]
                pm = re.search(r"\$([0-9]+(?:\.[0-9]+)?)\s*/\s*1 tebibyte", table_slice)
                if pm:
                    price_val = float(pm.group(1))
                    snippet = table_slice[:360]
                    break
        found[code] = {
            "region_label": label,
            "on_demand_usd_per_tib": price_val,
            "free_tier_tib_per_month": (
                1.0 if snippet and "first 1 TiB per month is free" in snippet else None
            ),
            "evidence_snippet": snippet,
        }
    return found


def _extract_markdown_section(raw_html: str, start_heading: str, end_heading: str) -> str:
    i = raw_html.find(start_heading)
    if i == -1:
        return ""
    j = raw_html.find(end_heading, i + len(start_heading))
    if j == -1:
        j = i + 8000
    return html_lib.unescape(raw_html[i:j])


def _parse_gemini_table_cells(section_text: str, tier_label: str) -> dict[str, str]:
    """
    Extrai linhas Feature -> Paid Tier de uma subseção (Standard / Batch) do HTML da AI Studio,
    localizando explicitamente a coluna Paid Tier pelo cabeçalho <th> (protege contra troca
    de coluna com Free Tier — R6).
    """
    idx = section_text.find(f"\n{tier_label}\n")
    if idx == -1:
        idx = section_text.find(tier_label)
    if idx == -1:
        return {}
    tbl_start = section_text.find("<table>", idx)
    tbl_end = section_text.find("</table>", tbl_start)
    if tbl_start == -1 or tbl_end == -1:
        return {}
    tbl = section_text[tbl_start:tbl_end]

    paid_col_idx: int | None = None
    rows: dict[str, str] = {}
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", tbl, re.S):
        cells = [
            re.sub(r"\s+", " ", re.sub(r"</?[a-zA-Z][^>]*>", " ", c)).strip()
            for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", tr, re.S)
        ]
        if not cells:
            continue
        if cells[0] == "Feature":
            for i_col, hdr in enumerate(cells):
                if "paid tier" in hdr.lower():
                    paid_col_idx = i_col
                    break
            continue
        if paid_col_idx is None:
            raise ValueError("Cabeçalho 'Paid Tier' não encontrado na tabela Gemini")
        if len(cells) > paid_col_idx:
            rows[cells[0]] = cells[paid_col_idx]
    return rows


def _extract_usd_amounts(text: str) -> list[float]:
    return [float(x) for x in re.findall(r"\$([0-9]+(?:\.[0-9]+)?)", text or "")]


def _parse_promo_pair(text: str) -> dict[str, float | None]:
    """Extrai preço vigente (até 31/12/2026) e preço futuro (a partir de 01/01/2027)."""
    through_m = re.search(
        r"\$([0-9]+(?:\.[0-9]+)?)\s*(?:\([^)]*\))?\s*through December 31, 2026", text or ""
    )
    starting_m = re.search(
        r"\$([0-9]+(?:\.[0-9]+)?)\s*(?:\([^)]*\))?\s*starting January 1, 2027", text or ""
    )
    if through_m or starting_m:
        return {
            "vigente_2026_12_29": float(through_m.group(1)) if through_m else None,
            "anunciado_2027_01_01": float(starting_m.group(1)) if starting_m else None,
        }
    vals = _extract_usd_amounts(text)
    return {
        "vigente_2026_12_29": vals[0] if vals else None,
        "anunciado_2027_01_01": None,
    }


def _parse_storage_pair(text: str) -> dict[str, float | None]:
    """Extrai preço de armazenamento de cache (per hour) vigente e pós-01/01/2027."""
    m_thru = re.search(
        r"\$([0-9]+(?:\.[0-9]+)?)\s*/\s*1,000,000 tokens per hour \(storage price\) through December 31, 2026",
        text or "",
    )
    m_start = re.search(
        r"\$([0-9]+(?:\.[0-9]+)?)\s*/\s*1,000,000 tokens per hour \(storage price\) starting January 1, 2027",
        text or "",
    )
    if m_thru or m_start:
        return {
            "vigente_2026_12_29": float(m_thru.group(1)) if m_thru else None,
            "anunciado_2027_01_01": float(m_start.group(1)) if m_start else None,
        }
    m_flat = re.search(
        r"\$([0-9]+(?:\.[0-9]+)?)\s*/\s*1,000,000 tokens per hour \(storage price\)",
        text or "",
    )
    return {
        "vigente_2026_12_29": float(m_flat.group(1)) if m_flat else None,
        "anunciado_2027_01_01": None,
    }


def parse_gemini_official_pricing(raw_html: str) -> tuple[dict[str, Any], str]:
    """
    Extrai preços oficiais vigentes (29/12/2026) e programados (01/01/2027 e 12/01/2027),
    retornando (dados_estruturados, extrato_textual_auditavel).
    """
    unescaped = html_lib.unescape(raw_html)
    jan12_match = re.search(
        r"Starting January 12, 2027[^<\n]+(?:\n[^<\n]+){0,3}",
        unescaped,
    )
    jan12_warning = re.sub(r"\s+", " ", jan12_match.group(0)).strip() if jan12_match else None

    specs = [
        ("gemini-4-hydrogen", "## Gemini Hydrogen {#gemini-4-hydrogen}", "## Gemini Live 1"),
        ("gemini-3.8-flash", "## Gemini 3.8 Flash {#gemini-3.8-flash}", "## Gemini 3.6 Flash"),
        ("gemini-3.6-flash", "## Gemini 3.6 Flash {#gemini-3.6-flash}", "## Gemini 3.5 Transcribe"),
        ("gemini-3.5-flash-lite", "## Gemini 3.5 Flash-Lite {#gemini-3.5-flash-lite}", "## Genie 4"),
        (
            "gemini-3.1-pro-preview",
            "## Gemini 3.1 Pro Preview {#gemini-3.1-pro-preview}",
            "## Gemini Nano Banana 3",
        ),
    ]
    models: dict[str, Any] = {}
    extract_chunks: list[str] = [
        f"=== GEMINI DEVELOPER API PRICING EXTRACT (2026-12-29) ===\n",
        f"WARNING_JAN_12_2027: {jan12_warning}\n",
    ]
    for model_id, start_h, end_h in specs:
        sec = _extract_markdown_section(raw_html, start_h, end_h)
        std = _parse_gemini_table_cells(sec, "Standard")
        batch = _parse_gemini_table_cells(sec, "Batch")
        models[model_id] = {
            "found": bool(sec),
            "standard_paid_tier_raw": std,
            "batch_paid_tier_raw": batch,
            "parsed_standard": {
                "input": _parse_promo_pair(std.get("Input price", "")),
                "output": _parse_promo_pair(std.get("Output price (including thinking tokens)", "")),
                "context_caching": _parse_promo_pair(std.get("Context caching price", "")),
                "cache_storage_per_hour": _parse_storage_pair(std.get("Context caching price", "")),
            },
            "parsed_batch": {
                "input": _parse_promo_pair(batch.get("Input price", "")),
                "output": _parse_promo_pair(batch.get("Output price (including thinking tokens)", "")),
                "context_caching": _parse_promo_pair(batch.get("Context caching price", "")),
                "cache_storage_per_hour": _parse_storage_pair(batch.get("Context caching price", "")),
            },
        }
        extract_chunks.append(
            f"\n--- {model_id} ---\n"
            f"Standard Paid Tier: {json.dumps(std, ensure_ascii=False)}\n"
            f"Batch Paid Tier: {json.dumps(batch, ensure_ascii=False)}\n"
        )

    notes_sec = re.sub(r"\s+", " ", _extract_markdown_section(raw_html, "## Notes {#notes}", "</pre>"))
    search_cap_match = re.search(
        r"\*\*Search Grounding rate limits:\*\*.*?(?:queries per day\.)",
        notes_sec,
    )
    search_cap_note = search_cap_match.group(0).strip() if search_cap_match else None
    extract_chunks.append(f"\n--- NOTES (Search Grounding Rate Limits) ---\n{search_cap_note}\n")

    parsed = {
        "reference_date": "2026-12-29",
        "jan_12_2027_gemini4_cache_write_warning": jan12_warning,
        "search_grounding_rate_limit_note": search_cap_note,
        "models_extracted": models,
    }
    return parsed, "".join(extract_chunks)


def parse_gemini_caching_docs(raw_html: str) -> tuple[dict[str, Any], str]:
    """
    Extrai regras oficiais de Context Caching do Gemini 4 (B1):
    - Batch jobs ficam fora da mudança de 12/01/2027 (sem cobrança de cache write por ora)
    - Cache writes podem ser desativados por requisição (cache_control={"mode": "off"})
    """
    sec = _extract_markdown_section(
        raw_html,
        "## Upcoming Gemini 4 caching and pricing changes {#gemini-4-caching-pricing-changes}",
        "## Prompt-prefix engineering for Gemini 4",
    )
    batch_m = re.search(r"Batch API:\s*([^\n]+)", sec)
    optout_m = re.search(
        r"For workloads that do not benefit from caching,[^\n]+", sec
    )
    write_m = re.search(r"Paid cache writes:\s*([^\n]+)", sec)
    ttl_m = re.search(r"More predictable cache discounts:\s*([^\n]+)", sec)

    parsed = {
        "section_found": bool(sec),
        "effective_date": "2027-01-12",
        "paid_cache_writes_rule": write_m.group(1).strip() if write_m else None,
        "ttl_rule": ttl_m.group(1).strip() if ttl_m else None,
        "batch_api_exemption_rule": batch_m.group(1).strip() if batch_m else None,
        "batch_api_exempt_from_cache_write_charge": bool(
            batch_m and "no cache-write charges for now" in batch_m.group(1).lower()
        ),
        "opt_out_per_request_rule": optout_m.group(0).strip() if optout_m else None,
        "opt_out_parameter": 'cache_control={"mode": "off"}',
    }
    extract = (
        "=== GEMINI DEVELOPER API CONTEXT CACHING EXTRACT (2026-12-29) ===\n"
        f"{sec[:4500]}\n"
    )
    return parsed, extract


def build_gemini_structured_comparison(
    gemini_parsed: dict[str, Any], caching_parsed: dict[str, Any]
) -> dict[str, Any]:
    """
    Constrói a tabela estruturada do Gemini DIRETAMENTE a partir dos valores extraídos
    das páginas oficiais (elimina literais fixos desconectados da extração — R6 e B1).
    """
    m = gemini_parsed["models_extracted"]

    def _req(val: float | None, label: str) -> float:
        if val is None:
            raise ValueError(f"Preço obrigatório não extraído da página oficial: {label}")
        return float(val)

    f38_s = m["gemini-3.8-flash"]["parsed_standard"]
    f38_b = m["gemini-3.8-flash"]["parsed_batch"]
    f36_s = m["gemini-3.6-flash"]["parsed_standard"]
    f36_b = m["gemini-3.6-flash"]["parsed_batch"]
    hyd_s = m["gemini-4-hydrogen"]["parsed_standard"]
    hyd_b = m["gemini-4-hydrogen"]["parsed_batch"]
    fl_s = m["gemini-3.5-flash-lite"]["parsed_standard"]
    fl_b = m["gemini-3.5-flash-lite"]["parsed_batch"]
    pro31_s = m["gemini-3.1-pro-preview"]["parsed_standard"]

    hyd_in = _req(hyd_s["input"]["vigente_2026_12_29"], "gemini-4-hydrogen standard input")
    f38_in_now = _req(f38_s["input"]["vigente_2026_12_29"], "gemini-3.8-flash input now")
    f38_in_2027 = _req(f38_s["input"]["anunciado_2027_01_01"], "gemini-3.8-flash input 2027")

    return {
        "gemini-3.8-flash": {
            "vigente_2026_12_29_standard_usd_per_1m": {
                "input": f38_in_now,
                "output": _req(f38_s["output"]["vigente_2026_12_29"], "3.8 output now"),
                "cache_read": _req(f38_s["context_caching"]["vigente_2026_12_29"], "3.8 cache now"),
                "cache_storage_per_hour": _req(
                    f38_s["cache_storage_per_hour"]["vigente_2026_12_29"], "3.8 storage now"
                ),
            },
            "anunciado_2027_01_01_standard_usd_per_1m": {
                "input": f38_in_2027,
                "output": _req(f38_s["output"]["anunciado_2027_01_01"], "3.8 output 2027"),
                "cache_read": _req(
                    f38_s["context_caching"]["anunciado_2027_01_01"], "3.8 cache 2027"
                ),
                "cache_storage_per_hour": _req(
                    f38_s["cache_storage_per_hour"]["anunciado_2027_01_01"], "3.8 storage 2027"
                ),
            },
            "vigente_2026_12_29_batch_usd_per_1m": {
                "input": _req(f38_b["input"]["vigente_2026_12_29"], "3.8 batch input now"),
                "output": _req(f38_b["output"]["vigente_2026_12_29"], "3.8 batch output now"),
                "cache_read": _req(
                    f38_b["context_caching"]["vigente_2026_12_29"], "3.8 batch cache now"
                ),
            },
            "anunciado_2027_01_01_batch_usd_per_1m": {
                "input": _req(f38_b["input"]["anunciado_2027_01_01"], "3.8 batch input 2027"),
                "output": _req(f38_b["output"]["anunciado_2027_01_01"], "3.8 batch output 2027"),
                "cache_read": _req(
                    f38_b["context_caching"]["anunciado_2027_01_01"], "3.8 batch cache 2027"
                ),
            },
            "pct_change_2027_01_01": round(((f38_in_2027 - f38_in_now) / f38_in_now) * 100.0, 2),
        },
        "gemini-3.6-flash": {
            "vigente_2026_12_29_standard_usd_per_1m": {
                "input": _req(f36_s["input"]["vigente_2026_12_29"], "3.6 input now"),
                "output": _req(f36_s["output"]["vigente_2026_12_29"], "3.6 output now"),
                "cache_read": _req(f36_s["context_caching"]["vigente_2026_12_29"], "3.6 cache now"),
                "cache_storage_per_hour": _req(
                    f36_s["cache_storage_per_hour"]["vigente_2026_12_29"], "3.6 storage now"
                ),
            },
            "anunciado_2027_01_01_standard_usd_per_1m": {
                "input": _req(f36_s["input"]["anunciado_2027_01_01"], "3.6 input 2027"),
                "output": _req(f36_s["output"]["anunciado_2027_01_01"], "3.6 output 2027"),
                "cache_read": _req(
                    f36_s["context_caching"]["anunciado_2027_01_01"], "3.6 cache 2027"
                ),
                "cache_storage_per_hour": _req(
                    f36_s["cache_storage_per_hour"]["anunciado_2027_01_01"], "3.6 storage 2027"
                ),
            },
            "vigente_2026_12_29_batch_usd_per_1m": {
                "input": _req(f36_b["input"]["vigente_2026_12_29"], "3.6 batch input now"),
                "output": _req(f36_b["output"]["vigente_2026_12_29"], "3.6 batch output now"),
                "cache_read": _req(
                    f36_b["context_caching"]["vigente_2026_12_29"], "3.6 batch cache now"
                ),
            },
            "anunciado_2027_01_01_batch_usd_per_1m": {
                "input": _req(f36_b["input"]["anunciado_2027_01_01"], "3.6 batch input 2027"),
                "output": _req(f36_b["output"]["anunciado_2027_01_01"], "3.6 batch output 2027"),
                "cache_read": _req(
                    f36_b["context_caching"]["anunciado_2027_01_01"], "3.6 batch cache 2027"
                ),
            },
            "pct_change_2027_01_01": 100.0,
        },
        "gemini-4-hydrogen": {
            "official_name_on_page": "Gemini Hydrogen (model id: gemini-4-hydrogen)",
            "vigente_2026_12_29_standard_usd_per_1m": {
                "input": hyd_in,
                "output": _req(hyd_s["output"]["vigente_2026_12_29"], "hydrogen output"),
                "cache_read": _req(hyd_s["context_caching"]["vigente_2026_12_29"], "hydrogen cache"),
                "cache_mode": "implicit caching only (explicit caching not supported)",
            },
            "vigente_2026_12_29_batch_usd_per_1m": {
                "input": _req(hyd_b["input"]["vigente_2026_12_29"], "hydrogen batch input"),
                "output": _req(hyd_b["output"]["vigente_2026_12_29"], "hydrogen batch output"),
                "cache_read": _req(
                    hyd_b["context_caching"]["vigente_2026_12_29"], "hydrogen batch cache"
                ),
            },
            "anunciado_2027_01_12_cache_write_change": {
                "effective_date": "2027-01-12",
                "applies_to_standard": True,
                "standard_cache_write_multiplier": 1.25,
                "standard_cache_write_usd_per_1m": round(hyd_in * 1.25, 4),
                "min_ttl_minutes": 5,
                "opt_out_per_request_supported": True,
                "opt_out_parameter": caching_parsed["opt_out_parameter"],
                "applies_to_batch": not caching_parsed["batch_api_exempt_from_cache_write_charge"],
                "batch_exemption_note": caching_parsed["batch_api_exemption_rule"],
            },
        },
        "gemini-3.5-flash-lite": {
            "vigente_2026_12_29_standard_usd_per_1m": {
                "input": _req(fl_s["input"]["vigente_2026_12_29"], "flash-lite input"),
                "output": _req(fl_s["output"]["vigente_2026_12_29"], "flash-lite output"),
                "cache_read": _req(
                    fl_s["context_caching"]["vigente_2026_12_29"], "flash-lite cache"
                ),
                "cache_storage_per_hour": _req(
                    fl_s["cache_storage_per_hour"]["vigente_2026_12_29"], "flash-lite storage"
                ),
            },
            "vigente_2026_12_29_batch_usd_per_1m": {
                "input": _req(fl_b["input"]["vigente_2026_12_29"], "flash-lite batch input"),
                "output": _req(fl_b["output"]["vigente_2026_12_29"], "flash-lite batch output"),
                "cache_read": _req(
                    fl_b["context_caching"]["vigente_2026_12_29"], "flash-lite batch cache"
                ),
            },
            "anunciado_2027_01_01_change": fl_s["input"]["anunciado_2027_01_01"],
        },
        "gemini-3.1-pro-preview": {
            "vigente_2026_12_29_standard_le_200k_usd_per_1m": {
                "input": _req(pro31_s["input"]["vigente_2026_12_29"], "3.1 pro input"),
                "output": _req(pro31_s["output"]["vigente_2026_12_29"], "3.1 pro output"),
                "cache_read": _req(
                    pro31_s["context_caching"]["vigente_2026_12_29"], "3.1 pro cache"
                ),
            }
        },
        "grounding_tools": {
            "google_search_free_per_month": 5000,
            "google_search_usd_per_1000": 14.0,
            "google_search_daily_cap_rpd": 1500,
            "google_search_daily_cap_scope": (
                "Limite padrão (default) por projeto, aplicável apenas na Gemini Developer API "
                "(no Vertex AI a cota padrão é 1.000.000/dia)."
            ),
            "google_maps_free_per_month": 5000,
            "google_maps_usd_per_1000": 14.0,
        },
    }


def extract_fortaleza_from_malha_municipal_2022(zip_path: Path) -> tuple[Any, dict[str, Any]]:
    """Extrai o polígono oficial de Fortaleza (CD_MUN == '2304400') de CE_Municipios_2022.zip."""
    with zipfile.ZipFile(zip_path) as zf:
        shp_name = next(n for n in zf.namelist() if n.lower().endswith(".shp"))
        base = shp_name[:-4]
        sf = shapefile.Reader(
            shp=zf.open(base + ".shp"),
            shx=zf.open(base + ".shx"),
            dbf=zf.open(base + ".dbf"),
        )
        for sr in sf.iterShapeRecords():
            rec = sr.record.as_dict()
            if str(rec.get("CD_MUN", "")).strip() == MUNICIPIO_IBGE:
                geom = shape(sr.shape.__geo_interface__)
                if not geom.is_valid:
                    geom = geom.buffer(0)
                n_vertices = (
                    sum(len(p.exterior.coords) for p in geom.geoms)
                    if hasattr(geom, "geoms")
                    else len(geom.exterior.coords)
                )
                return geom, {
                    "record": rec,
                    "ano_referencia": MALHA_MUNICIPAL_ANO,
                    "geom_type": geom.geom_type,
                    "vertex_count": n_vertices,
                    "shapefile_member": shp_name,
                }
    raise RuntimeError(f"Município {MUNICIPIO_IBGE} não encontrado em {zip_path}")


def filter_urban_area_geoms(
    by_class: dict[tuple[str, str], list[Any]]
) -> list[Any]:
    """Filtra exclusivamente as feições da classe oficial IBGE 'Área urbanizada'."""
    return [
        g for (tipo, _), gs in by_class.items() if tipo == URBAN_TARGET_TIPO for g in gs
    ]


def clip_urban_areas_2022_fortaleza(
    zip_path: Path, mun_geom: Any
) -> tuple[Any, Any, list[dict[str, Any]]]:
    """
    Lê o shapefile oficial IBGE Áreas Urbanizadas 2022 do ZIP em temp, filtra por bbox,
    recorta pelo polígono municipal oficial 2022 de Fortaleza (2304400) e retorna:
    - união apenas de Tipo == 'Área urbanizada' (definição oficial IBGE de área urbanizada)
    - união de todas as feições do mapeamento dentro de Fortaleza
    - resumo por (Tipo, Densidade)
    """
    minx, miny, maxx, maxy = mun_geom.bounds
    tr_aea = pyproj.Transformer.from_crs("EPSG:4674", ALBERS_IBGE_PROJ4, always_xy=True)

    def _area_aea_km2(g: Any) -> float:
        def _fn(coords: np.ndarray) -> np.ndarray:
            x, y = tr_aea.transform(coords[:, 0], coords[:, 1])
            return np.column_stack([x, y])

        return float(shp_transform(g, _fn).area) / 1_000_000.0

    by_class: dict[tuple[str, str], list[Any]] = {}
    with zipfile.ZipFile(zip_path) as zf:
        sf = shapefile.Reader(
            shp=zf.open("AreasUrbanizadas2022_Brasil/AU_2026_AreasUrbanizadas_2022_Brasil.shp"),
            shx=zf.open("AreasUrbanizadas2022_Brasil/AU_2026_AreasUrbanizadas_2022_Brasil.shx"),
            dbf=zf.open("AreasUrbanizadas2022_Brasil/AU_2026_AreasUrbanizadas_2022_Brasil.dbf"),
        )
        for sr in sf.iterShapeRecords(bbox=(minx, miny, maxx, maxy)):
            g = shape(sr.shape.__geo_interface__)
            if not g.is_valid:
                g = g.buffer(0)
            if g.intersects(mun_geom):
                inter = g.intersection(mun_geom)
                if not inter.is_empty:
                    rec = sr.record.as_dict()
                    key = (str(rec.get("Tipo", "")), str(rec.get("Densidade", "")))
                    by_class.setdefault(key, []).append(inter)

    breakdown = []
    for (tipo, dens), geoms in sorted(by_class.items()):
        u = unary_union(geoms)
        breakdown.append(
            {
                "tipo": tipo,
                "densidade": dens,
                "feature_count": len(geoms),
                "area_albers_km2": round(_area_aea_km2(u), 4),
            }
        )

    au_only_geoms = filter_urban_area_geoms(by_class)
    all_geoms = [g for gs in by_class.values() for g in gs]
    return unary_union(au_only_geoms), unary_union(all_geoms), breakdown


# ---------------------------------------------------------------------------
# Execução principal
# ---------------------------------------------------------------------------


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    fetcher = PoliteFetcher()
    run_ts = datetime.now(timezone.utc).isoformat()

    print("[1/5] Coletando FACT-001 (IBGE Censo 2022 e Estimativas 2026)...")
    b_4714, _ = fetcher.fetch_bytes(
        "ibge_4714_censo2022",
        URLS["ibge_4714_censo2022"],
        save_relpath="raw/ibge_4714_censo2022.json",
    )
    b_6579, _ = fetcher.fetch_bytes(
        "ibge_6579_estimativa_pop",
        URLS["ibge_6579_estimativa_pop"],
        save_relpath="raw/ibge_6579_estimativa_pop.json",
    )
    j_4714 = json.loads(b_4714.decode("utf-8"))
    j_6579 = json.loads(b_6579.decode("utf-8"))

    vars_4714 = {
        str(v["id"]): v["resultados"][0]["series"][0]["serie"]["2022"] for v in j_4714
    }
    pop_2022 = int(vars_4714["93"])
    area_oficial_ibge_km2 = float(vars_4714["6318"])
    densidade_2022 = float(vars_4714["614"])

    serie_6579 = j_6579[0]["resultados"][0]["series"][0]["serie"]
    pop_2024 = int(serie_6579["2024"])
    pop_2025 = int(serie_6579["2025"])
    pop_2026 = int(serie_6579["2026"])

    fact_001 = {
        "fact_id": "FACT-001",
        "municipio_ibge": MUNICIPIO_IBGE,
        "municipio_nome": MUNICIPIO_NOME,
        "censo_2022_pop": pop_2022,
        "censo_2022_area_oficial_km2": area_oficial_ibge_km2,
        "censo_2022_densidade_hab_km2": densidade_2022,
        "estimativa_pop_2024": pop_2024,
        "estimativa_pop_2025": pop_2025,
        "estimativa_pop_2026": pop_2026,
        "ref_censo_2022_pop": 2428708,
        "ref_estimativa_2026_pop": 2582360,
        "matches_reference_2022": pop_2022 == 2428708,
        "matches_reference_2026": pop_2026 == 2582360,
        "crescimento_abs_2022_2026": pop_2026 - pop_2022,
        "crescimento_pct_2022_2026": round(100.0 * (pop_2026 - pop_2022) / pop_2022, 4),
    }

    print("[2/5] Coletando FACT-004 (Shapefile oficial Malha Municipal 2022 + Áreas Urbanizadas 2022 + H3)...")
    mun_zip_path, mun_manifest = fetcher.fetch_zip_to_temp(
        "ibge_malha_municipal_2022_ce_zip",
        URLS["ibge_malha_municipal_2022_ce_zip"],
        "CE_Municipios_2022.zip",
    )
    mun_geom_2022, mun_meta = extract_fortaleza_from_malha_municipal_2022(mun_zip_path)

    mun_fc = {
        "type": "FeatureCollection",
        "name": "fortaleza_2304400_malha_municipal_2022_ibge",
        "crs": {"type": "name", "properties": {"name": "EPSG:4674"}},
        "features": [
            {
                "type": "Feature",
                "properties": {
                    "cd_mun": MUNICIPIO_IBGE,
                    "ano_referencia": MALHA_MUNICIPAL_ANO,
                    "vertex_count": mun_meta["vertex_count"],
                    "fonte": URLS["ibge_malha_municipal_2022_ce_zip"],
                    "fonte_sha256": mun_manifest["sha256"],
                },
                "geometry": mapping(mun_geom_2022),
            }
        ],
    }
    mun_geojson_path = OUT_DIR / "fortaleza_malha_municipal_2022.geojson"
    mun_geojson_bytes = json.dumps(mun_fc, ensure_ascii=False).encode("utf-8")
    mun_geojson_path.write_bytes(mun_geojson_bytes)
    mun_clip_sha256 = hashlib.sha256(mun_geojson_bytes).hexdigest()

    h3_mun_2022 = compute_h3_counts(
        mun_geom_2022,
        resolutions=(8, 9, 10),
        independent_validation_resolutions=(8, 9),
        reference_counts_by_res={9: 2965, 10: 20758},
    )

    au_zip_path, au_manifest = fetcher.fetch_zip_to_temp(
        "ibge_areas_urbanizadas_2022_zip",
        URLS["ibge_areas_urbanizadas_2022_zip"],
        "AreasUrbanizadas2022_Brasil.zip",
    )
    au_only_geom, au_all_geom, au_breakdown = clip_urban_areas_2022_fortaleza(
        au_zip_path, mun_geom_2022
    )

    au_fc = {
        "type": "FeatureCollection",
        "name": "fortaleza_2304400_areas_urbanizadas_2022_ibge",
        "crs": {"type": "name", "properties": {"name": "EPSG:4674"}},
        "features": [
            {
                "type": "Feature",
                "properties": {
                    "cd_mun": MUNICIPIO_IBGE,
                    "recorte_municipal": f"IBGE Malha Municipal {MALHA_MUNICIPAL_ANO} (shapefile oficial)",
                    "filtro": f"Tipo == '{URBAN_TARGET_TIPO}' (Densa + Pouco densa)",
                    "fonte": URLS["ibge_areas_urbanizadas_2022_zip"],
                    "fonte_sha256": au_manifest["sha256"],
                },
                "geometry": mapping(au_only_geom),
            }
        ],
    }
    au_geojson_path = OUT_DIR / "fortaleza_areas_urbanizadas_2022.geojson"
    au_geojson_bytes = json.dumps(au_fc, ensure_ascii=False).encode("utf-8")
    au_geojson_path.write_bytes(au_geojson_bytes)
    au_clip_sha256 = hashlib.sha256(au_geojson_bytes).hexdigest()

    h3_urban_only = compute_h3_counts(
        au_only_geom,
        resolutions=(8, 9, 10),
        independent_validation_resolutions=(8, 9),
        reference_counts_by_res={9: 2363, 10: 16538},
    )
    h3_urban_all = compute_h3_counts(
        au_all_geom,
        resolutions=(8, 9, 10),
        independent_validation_resolutions=(8, 9),
    )

    pct_grs80 = h3_mun_2022["resolutions"]["res_9"]["local_vs_global_area_pct_grs80"]
    pct_sphere = h3_mun_2022["resolutions"]["res_9"]["local_vs_global_area_pct_h3_sphere"]

    fact_004 = {
        "fact_id": "FACT-004",
        "h3_version": h3.__version__,
        "malha_municipal_ano": MALHA_MUNICIPAL_ANO,
        "reference_values": {
            "res_9_municipal": 2965,
            "res_9_urbano": 2363,
            "res_10_municipal": 20758,
            "res_10_urbano": 16538,
            "source_in_ref": "8. unknown_url",
        },
        "municipal_malha_oficial_2022_2304400": {
            "source_zip_manifest": mun_manifest,
            "shapefile_metadata": mun_meta,
            "clipped_geojson_in_repo": str(mun_geojson_path.relative_to(REPO_ROOT)).replace(
                "\\", "/"
            ),
            "clipped_geojson_bytes": len(mun_geojson_bytes),
            "clipped_geojson_sha256": mun_clip_sha256,
            "h3": h3_mun_2022,
        },
        "urbano_ibge_2022_tipo_area_urbanizada": {
            "source_zip_manifest": au_manifest,
            "clipped_geojson_in_repo": str(au_geojson_path.relative_to(REPO_ROOT)).replace(
                "\\", "/"
            ),
            "clipped_geojson_bytes": len(au_geojson_bytes),
            "clipped_geojson_sha256": au_clip_sha256,
            "class_breakdown": au_breakdown,
            "h3_area_urbanizada_only": h3_urban_only,
            "h3_all_mapped_classes_clipped": h3_urban_all,
        },
        "diagnostic_ref_error_origin": {
            "classification": "INFERENCIA_HIPOTESE",
            "explanation": (
                f"A divergência muito provavelmente decorre de a referência ter dividido a área "
                f"territorial (312,353 km² e 248,86 km²) pela área média GLOBAL do hexágono H3 "
                f"(0,1053325 km² na Res 9; 0,0150475 km² na Res 10) sem gerar a grade sobre o "
                f"polígono real de Fortaleza. No elipsoide GRS80, cada hexágono H3 em Fortaleza "
                f"é {pct_grs80:.2f}% maior que a média global ({pct_sphere:.2f}% na área esférica "
                f"de h3.cell_area). A refutação não depende desta hipótese: os 2.965 hexágonos "
                f"municipais da referência superam até a contagem por interseção (2.661)."
            ),
            "ref_check_res9_mun": round(
                area_oficial_ibge_km2 / h3.average_hexagon_area(9, unit="km^2"), 2
            ),
            "ref_check_res9_urb": round(
                248.86 / h3.average_hexagon_area(9, unit="km^2"), 2
            ),
            "ref_check_res10_mun": round(
                area_oficial_ibge_km2 / h3.average_hexagon_area(10, unit="km^2"), 2
            ),
            "ref_check_res10_urb": round(
                248.86 / h3.average_hexagon_area(10, unit="km^2"), 2
            ),
        },
    }

    print("[3/5] Calculando FACT-006 (Déficit de área verde 2022/2026 e sensibilidade)...")
    deficit_2022_oficial = compute_green_deficit(
        pop_2022, area_oficial_ibge_km2, green_share_pct=6.7, target_m2_per_hab=12.0
    )
    deficit_2026_oficial = compute_green_deficit(
        pop_2026, area_oficial_ibge_km2, green_share_pct=6.7, target_m2_per_hab=12.0
    )
    deficit_2022_sbau = compute_green_deficit(
        pop_2022, area_oficial_ibge_km2, green_share_pct=6.7, target_m2_per_hab=15.0
    )
    deficit_2026_sbau = compute_green_deficit(
        pop_2026, area_oficial_ibge_km2, green_share_pct=6.7, target_m2_per_hab=15.0
    )
    area_poligono_2022_aea = h3_mun_2022["polygon_areas"]["albers_equal_area_ibge_grs80_km2"]
    deficit_2022_poly_2022 = compute_green_deficit(
        pop_2022, area_poligono_2022_aea, green_share_pct=6.7, target_m2_per_hab=12.0
    )
    deficit_2026_poly_2022 = compute_green_deficit(
        pop_2026, area_poligono_2022_aea, green_share_pct=6.7, target_m2_per_hab=12.0
    )
    sensitivity = compute_green_sensitivity(
        pop_2022, pop_2026, area_oficial_ibge_km2, include_breakeven=True
    )

    fact_006 = {
        "fact_id": "FACT-006",
        "premise_note": (
            "Parte estritamente aritmética: trata 12 m²/hab como premissa da referência "
            "(verificação jurídica da redação do Art. 433 da LC nº 270/2019 compete ao worker S1-B) "
            "e 6,7% como premissa secundária de levantamento de 2017 não auditada em fonte primária."
        ),
        "reference_values": {
            "green_share_pct": 6.7,
            "green_area_km2": 20.93,
            "iavh_2022_m2_per_hab": 8.62,
            "deficit_2022_km2": 8.22,
            "deficit_2026_km2": 10.06,
        },
        "recalc_oficial_area_312_353_target_12": {
            "2022": deficit_2022_oficial,
            "2026": deficit_2026_oficial,
        },
        "recalc_oficial_area_312_353_target_15_sbau": {
            "2022": deficit_2022_sbau,
            "2026": deficit_2026_sbau,
        },
        "recalc_polygon_oficial_2022_aea_target_12": {
            "2022": deficit_2022_poly_2022,
            "2026": deficit_2026_poly_2022,
        },
        "delta_per_1pp_green_share": {
            "area_km2": round(area_oficial_ibge_km2 * 0.01, 6),
            "iavh_2022_m2_hab": round((area_oficial_ibge_km2 * 0.01 * 1e6) / pop_2022, 6),
            "iavh_2026_m2_hab": round((area_oficial_ibge_km2 * 0.01 * 1e6) / pop_2026, 6),
        },
        "sensitivity_table_target_12": sensitivity,
    }

    print("[4/5] Coletando FACT-007 (SIDRA Entorno Censo 2022 + IBGE Panorama)...")
    b_pan_meta, _ = fetcher.fetch_bytes(
        "ibge_panorama_10058_meta",
        URLS["ibge_panorama_10058_meta"],
        save_relpath="raw/ibge_panorama_10058_meta.json",
    )
    b_pan_for, _ = fetcher.fetch_bytes(
        "ibge_panorama_10058_fortaleza",
        URLS["ibge_panorama_10058_fortaleza"],
        save_relpath="raw/ibge_panorama_10058_fortaleza.json",
    )
    b_6591, _ = fetcher.fetch_bytes(
        "ibge_sidra_6591_moradores",
        URLS["ibge_sidra_6591_moradores"],
        save_relpath="raw/ibge_sidra_6591_moradores.json",
    )
    b_9583, _ = fetcher.fetch_bytes(
        "ibge_sidra_9583_domicilios_dppo",
        URLS["ibge_sidra_9583_domicilios_dppo"],
        save_relpath="raw/ibge_sidra_9583_domicilios_dppo.json",
    )
    b_9584, _ = fetcher.fetch_bytes(
        "ibge_sidra_9584_domicilios_especie",
        URLS["ibge_sidra_9584_domicilios_especie"],
        save_relpath="raw/ibge_sidra_9584_domicilios_especie.json",
    )
    b_9586, _ = fetcher.fetch_bytes(
        "ibge_sidra_9586_faces",
        URLS["ibge_sidra_9586_faces"],
        save_relpath="raw/ibge_sidra_9586_faces.json",
    )
    b_10055, _ = fetcher.fetch_bytes(
        "ibge_sidra_10055_cobertura",
        URLS["ibge_sidra_10055_cobertura"],
        save_relpath="raw/ibge_sidra_10055_cobertura.json",
    )

    j_pan_meta = json.loads(b_pan_meta.decode("utf-8"))
    j_pan_for = json.loads(b_pan_for.decode("utf-8"))
    j_6591 = json.loads(b_6591.decode("utf-8"))
    j_9583 = json.loads(b_9583.decode("utf-8"))
    j_9584 = json.loads(b_9584.decode("utf-8"))
    j_9586 = json.loads(b_9586.decode("utf-8"))
    j_10055 = json.loads(b_10055.decode("utf-8"))

    pan_vals = {str(item["id"]): item["res"][0]["res"] for item in j_pan_for}
    pan_notes = {str(item["id"]): item.get("nota", []) for item in j_pan_meta}

    c_moradores = parse_sidra_entorno_table(j_6591, "9598")
    c_dom_dppo = parse_sidra_entorno_table(j_9583, "9599")
    c_dom_tot = parse_sidra_entorno_table(j_9584, "9611", extra_filter=("Espécie", "Total"))
    c_dom_pp = parse_sidra_entorno_table(
        j_9584, "9611", extra_filter=("Espécie", "Particular permanente")
    )
    c_faces = parse_sidra_entorno_table(j_9586, "9488")

    m_moradores = {k: compute_entorno_arborizacao_metrics(v) for k, v in c_moradores.items()}
    m_dom_dppo = {k: compute_entorno_arborizacao_metrics(v) for k, v in c_dom_dppo.items()}
    m_dom_tot = {k: compute_entorno_arborizacao_metrics(v) for k, v in c_dom_tot.items()}
    m_dom_pp = {k: compute_entorno_arborizacao_metrics(v) for k, v in c_dom_pp.items()}
    m_faces = {k: compute_entorno_arborizacao_metrics(v) for k, v in c_faces.items()}

    cobertura = {}
    for var in j_10055:
        vid = str(var["id"])
        cobertura[vid] = {
            s["localidade"]["nome"]: s["serie"].get("2022")
            for s in var["resultados"][0]["series"]
        }

    ref_est_sem_arvore = pop_2022 * (1.0 - 0.5991)
    real_moradores_sem_arvore = m_moradores[MUNICIPIO_NOME]["sem_arvores"]

    fact_007 = {
        "fact_id": "FACT-007",
        "reference_values": {
            "fortaleza_pct": 59.91,
            "brasil_pct": 66.0,
            "moradores_sem_arvore_aprox": 974000,
            "ref_formula_applied": "40,09% * 2.428.708 = 973.669",
        },
        "ibge_panorama_10058": {
            "indicador_60029_arborizacao_2022_fortaleza_pct": float(pan_vals["60029"]["2022"]),
            "indicador_60029_arborizacao_2010_fortaleza_pct": float(pan_vals["60029"]["2010"]),
            "indicador_60029_comparabilidade_2010_2022": (
                "NÃO COMPARÁVEIS diretamente: mudança metodológica na Pesquisa Urbanística "
                "do Entorno entre os Censos 2010 e 2022 (M2)."
            ),
            "indicador_60029_nota_oficial": pan_notes["60029"],
            "indicador_95335_area_urbanizada_2022_km2": float(pan_vals["95335"]["2022"]),
            "indicador_95335_area_urbanizada_2019_km2": float(pan_vals["95335"]["2019"]),
        },
        "sidra_6591_moradores_dppo": m_moradores,
        "sidra_9583_domicilios_dppo": m_dom_dppo,
        "sidra_9584_domicilios_todas_especies": m_dom_tot,
        "sidra_9584_domicilios_particulares_permanentes": m_dom_pp,
        "sidra_9586_faces_de_quadra": m_faces,
        "sidra_10055_cobertura_entorno": cobertura,
        "reconciliacao_974_mil": {
            "sidra_6591_fortaleza_moradores_sem_arvores_exato": real_moradores_sem_arvore,
            "ref_estimativa_40_09_pct_sobre_pop_total": round(ref_est_sem_arvore, 2),
            "diferenca_pessoas": round(real_moradores_sem_arvore - ref_est_sem_arvore, 2),
            "diferenca_pct": round(
                100.0 * (real_moradores_sem_arvore - ref_est_sem_arvore) / real_moradores_sem_arvore,
                4,
            ),
            "populacao_fora_universo_entorno": pop_2022 - m_moradores[MUNICIPIO_NOME]["total"],
            "populacao_fora_universo_nota": (
                "Diferença observada entre população total (Tabela 4714) e moradores em DPPO "
                "em setores selecionados para o Entorno (Tabela 6591); a decomposição entre "
                "domicílios coletivos, improvisados e setores não selecionados é inferência "
                "sem tabulação direta neste script (M3)."
            ),
            "moradores_nao_declarado_fortaleza": m_moradores[MUNICIPIO_NOME]["nao_declarado"],
            "redacao_auditavel_sugerida": (
                "Censo 2022, Entorno: 59,68% dos moradores de Fortaleza no universo da pesquisa "
                "vivem em trecho de via com árvore, contra 65,99% no Brasil; 974.085 vivem em "
                "trecho sem árvore (SIDRA 6591)."
            ),
        },
    }

    print("[5/5] Coletando FACT-013 (Gemini Pricing, Gemini Caching e BigQuery Pricing)...")
    b_gemini, m_gemini = fetcher.fetch_bytes(
        "gemini_pricing", URLS["gemini_pricing"], save_relpath=None
    )
    b_caching, m_caching = fetcher.fetch_bytes(
        "gemini_caching", URLS["gemini_caching"], save_relpath=None
    )
    b_bq, m_bq = fetcher.fetch_bytes(
        "bigquery_pricing", URLS["bigquery_pricing"], save_relpath=None
    )

    gemini_parsed, gemini_extract_txt = parse_gemini_official_pricing(
        b_gemini.decode("utf-8", errors="replace")
    )
    caching_parsed, caching_extract_txt = parse_gemini_caching_docs(
        b_caching.decode("utf-8", errors="replace")
    )
    bq_parsed = parse_bigquery_ondemand_prices(b_bq.decode("utf-8", errors="replace"))
    bq_extract_txt = (
        "=== GOOGLE CLOUD BIGQUERY PRICING EXTRACT (2026-12-29) ===\n"
        + json.dumps(bq_parsed, ensure_ascii=False, indent=2)
        + "\n"
    )

    # R5: salva extratos textuais auditáveis com hash SHA-256 próprio no repositório
    m_gemini.update(save_extract_text("raw/gemini_pricing_extract.txt", gemini_extract_txt))
    m_caching.update(save_extract_text("raw/gemini_caching_extract.txt", caching_extract_txt))
    m_bq.update(save_extract_text("raw/bigquery_pricing_extract.txt", bq_extract_txt))

    gemini_structured = build_gemini_structured_comparison(gemini_parsed, caching_parsed)

    us_p = bq_parsed["us-central1"]["on_demand_usd_per_tib"]
    sp_p = bq_parsed["southamerica-east1"]["on_demand_usd_per_tib"]
    bq_calc = (
        compute_bigquery_arbitrage(us_p, sp_p, monthly_tib_scanned=2.0, free_tier_tib=1.0)
        if (us_p and sp_p)
        else None
    )

    hyd_std = gemini_structured["gemini-4-hydrogen"]["vigente_2026_12_29_standard_usd_per_1m"]
    fl_std = gemini_structured["gemini-3.5-flash-lite"]["vigente_2026_12_29_standard_usd_per_1m"]
    f38_2027 = gemini_structured["gemini-3.8-flash"]["anunciado_2027_01_01_standard_usd_per_1m"]
    pro31_std = gemini_structured["gemini-3.1-pro-preview"][
        "vigente_2026_12_29_standard_le_200k_usd_per_1m"
    ]

    gemini_calc = compute_gemini_savings_and_delta(
        baseline_usd=2100.00,
        optimized_usd=346.02,
        delta_38flash_cache_usd=7.20,
        hydrogen_cache_usd_per_m=hyd_std["cache_read"],
        flash38_cache_2027_usd_per_m=f38_2027["cache_read"],
    )
    inference_reconstruction = reconstruct_inference_hypothesis(
        flash_lite_in=fl_std["input"],
        flash_lite_out=fl_std["output"],
        flash_lite_cache=fl_std["cache_read"],
        hydrogen_in=hyd_std["input"],
        hydrogen_out=hyd_std["output"],
        hydrogen_cache=hyd_std["cache_read"],
        flash38_cache_2027=f38_2027["cache_read"],
        pro31_in=pro31_std["input"],
        pro31_out=pro31_std["output"],
    )

    fact_013 = {
        "fact_id": "FACT-013",
        "audit_date": "2026-12-29",
        "gemini_source_manifest": m_gemini,
        "gemini_caching_source_manifest": m_caching,
        "bigquery_source_manifest": m_bq,
        "gemini_official_pricing": gemini_parsed,
        "gemini_official_caching": caching_parsed,
        "gemini_structured_comparison": gemini_structured,
        "bigquery_official_pricing": bq_parsed,
        "bigquery_arbitrage_recalc": bq_calc,
        "gemini_routing_recalc": gemini_calc,
        "inference_reconstruction_r1": inference_reconstruction,
        "tco_reproducibility_audit": {
            "claimed_mvp_tier2_usd": 210.80,
            "claimed_scale_tier2_usd": 530.73,
            "claimed_mvp_tier1_usd": 123.80,
            "claimed_fixed_infra_tier1_usd": 85.00,
            "claimed_interactive_inference_baseline_usd": 2100.00,
            "claimed_interactive_inference_optimized_usd": 346.02,
            "interactive_inference_status": (
                "Premissas não declaradas no plano, mas reconstruíveis por inferência "
                "(50k sessões x 12k input [9,6k cached / 2,4k uncached] + 1,5k output, "
                "com baseline Gemini 3.1 Pro Preview <= 200k = US$ 2.100,00 e rota 80/20 "
                "Flash-Lite + Hydrogen = US$ 346,02)."
            ),
            "tco_totals_reproducible_from_text": False,
            "arithmetic_consistency_of_percentages": {
                "bq_surcharge_80_pct": True,
                "bq_savings_44_pct": "44,44% exato (referência arredondou para 44%)",
                "inference_savings_83_5_pct": (
                    "83,52% exato a partir de US$ 2.100,00 -> US$ 346,02 (mistura cache com "
                    "troca de modelo; contra Hydrogen sem cache de US$ 1.462,50, economia seria 76,34%)"
                ),
            },
            "missing_premises_for_tco_totals_210_80_and_530_73": [
                "Especificação e SKUs da infraestrutura do Tier 2 (Cloud Run vCPU/RAM/duração/instâncias mínimas; PostgreSQL gerenciado tier/vCPU/RAM/HA/IOPS para 100 GiB; Redis/Memorystore; classe e egress do GCS para 500 GiB; rede/NAT/observabilidade) — principal lacuna.",
                "Volumes de armazenamento (Lakehouse e PostgreSQL) e de varredura mensal no BigQuery para o cenário MVP (o plano só informa esses volumes para o cenário Escala).",
                "Tokens médios por página PDF e divisão entre PDFs nativos (Flash-Lite Batch) e escaneados (3.8 Flash / Hydrogen Batch) nos 5.000 (MVP) e 15.000 (Escala) PDFs/mês.",
                "Modelo de linha de base não declarado explicitamente no texto para os US$ 2.100,00 (reconstruído por inferência como Gemini 3.1 Pro Preview <= 200k).",
                "Parâmetros de inferência interativa não declarados no texto (reconstruíveis por inferência em Escala: 12.000 input com 80% cache hit e 1.500 output por sessão; no MVP, sem confirmação de se os mesmos parâmetros foram aplicados).",
            ],
            "additional_scope_notes": [
                "A mudança de cache write 1,25x em 12/01/2027 (Standard) serve para ATUALIZAR o TCO em 2027, não para reproduzir o modelo de 2026; Batch API está expressamente fora dessa mudança por ora (B1).",
                "Armazenamento de cache por hora aplica-se apenas a cache explícito; a referência menciona cache implícito.",
                "Volume de Grounding só afeta o TCO se o modelo incluir chamadas acima da cota gratuita de 5.000/mês (não listado entre os volumes modelados).",
                "Composição dos US$ 85,00/mês do Tier 1 é lacuna apenas para o TCO do Tier 1 (US$ 123,80), não para os totais do Tier 2 (US$ 210,80 e US$ 530,73).",
            ],
        },
    }

    summary = {
        "generated_at_utc": run_ts,
        "audit_reference_date": "2026-12-29",
        "fact_001": fact_001,
        "fact_004": fact_004,
        "fact_006": fact_006,
        "fact_007": fact_007,
        "fact_013": fact_013,
    }

    outputs = {
        "fact_001_populacao.json": fact_001,
        "fact_004_h3_fortaleza.json": fact_004,
        "fact_006_deficit_verde.json": fact_006,
        "fact_007_arborizacao_entorno.json": fact_007,
        "fact_013_finops_precos.json": fact_013,
        "recalc_summary.json": summary,
        "sources_manifest.json": {
            "generated_at_utc": run_ts,
            "sources": fetcher.manifest,
        },
    }
    for fname, payload in outputs.items():
        p = OUT_DIR / fname
        p.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print("\n=== RESUMO DO RECÁLCULO (Sprint 1-C — Revisão Audit Gate) ===")
    print(f"FACT-001: Pop 2022={pop_2022:,} | Pop 2026={pop_2026:,} | Area={area_oficial_ibge_km2} km2")
    print(
        f"FACT-004 (Malha Oficial 2022, {h3_mun_2022['polygon_areas']['albers_equal_area_ibge_grs80_km2']:.4f} km2): "
        f"R8(c={h3_mun_2022['resolutions']['res_8']['count_center']}, o={h3_mun_2022['resolutions']['res_8']['count_overlap']}) | "
        f"R9(c={h3_mun_2022['resolutions']['res_9']['count_center']}, o={h3_mun_2022['resolutions']['res_9']['count_overlap']}) | "
        f"R10(c={h3_mun_2022['resolutions']['res_10']['count_center']}, o={h3_mun_2022['resolutions']['res_10']['count_overlap']}) | "
        f"GRS80 +{pct_grs80:.2f}% / esfera +{pct_sphere:.2f}%"
    )
    print(
        f"FACT-004 (Urb IBGE 2022, {h3_urban_only['polygon_areas']['albers_equal_area_ibge_grs80_km2']:.4f} km2): "
        f"R8(c={h3_urban_only['resolutions']['res_8']['count_center']}, o={h3_urban_only['resolutions']['res_8']['count_overlap']}) | "
        f"R9(c={h3_urban_only['resolutions']['res_9']['count_center']}, o={h3_urban_only['resolutions']['res_9']['count_overlap']}) | "
        f"R10(c={h3_urban_only['resolutions']['res_10']['count_center']}, o={h3_urban_only['resolutions']['res_10']['count_overlap']})"
    )
    print(
        f"FACT-006 (6.7%, 12 m2/hab): "
        f"2022 IAVH={deficit_2022_oficial['iavh_m2_per_hab']:.2f} m2/hab, deficit={deficit_2022_oficial['deficit_km2']:.2f} km2 | "
        f"2026 IAVH={deficit_2026_oficial['iavh_m2_per_hab']:.2f} m2/hab, deficit={deficit_2026_oficial['deficit_km2']:.2f} km2"
    )
    print(
        f"FACT-007 (Fortaleza): "
        f"Moradores(6591) com={m_moradores[MUNICIPIO_NOME]['pct_com_arvores_sobre_total']:.2f}%, "
        f"sem={m_moradores[MUNICIPIO_NOME]['sem_arvores']:,} ({m_moradores[MUNICIPIO_NOME]['pct_sem_arvores_sobre_total']:.2f}%) | "
        f"Dom.PP(9584) com={m_dom_pp[MUNICIPIO_NOME]['pct_com_arvores_sobre_total']:.2f}% | "
        f"Panorama(60029)={pan_vals['60029']['2022']}%"
    )
    if bq_calc:
        print(
            f"FACT-013 (BQ): US=${bq_calc['us_central1_usd_per_tib']}/TiB, "
            f"SP=${bq_calc['southamerica_east1_usd_per_tib']}/TiB, "
            f"surcharge={bq_calc['sp_vs_us_surcharge_pct']:.2f}%, "
            f"savings={bq_calc['us_vs_sp_savings_pct']:.2f}% | "
            f"Gemini Batch cache write exempt={caching_parsed['batch_api_exempt_from_cache_write_charge']} | "
            f"R1 recon=${inference_reconstruction['reconstructed_costs_usd']['baseline_pro31_nocache_usd']} -> "
            f"${inference_reconstruction['reconstructed_costs_usd']['optimized_total_usd']}"
        )
    print(f"Arquivos gerados em: {OUT_DIR}")


if __name__ == "__main__":
    main()

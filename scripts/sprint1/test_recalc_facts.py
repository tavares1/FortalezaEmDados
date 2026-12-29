# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "pytest==9.2.0",
#   "h3==4.5.1",
#   "shapely==2.2.0",
#   "pyproj==3.8.0",
#   "pyshp==3.2.0",
#   "numpy==2.6.0",
# ]
# ///
"""
Testes unitários e de integridade para scripts/sprint1/recalc_facts.py (Sprint 1-C / R6).

Cobre:
- Fórmulas puras (déficit verde, sensibilidade com break-even, arborização, BigQuery, Gemini, R1)
- Invariantes H3 com gerador independente via grid_disk (detecta células faltantes e extras)
- Proteção contra erros plantados: município errado, preço fixo alterado, filtro urbano invertido,
  coluna errada no parser do Gemini e categoria SIDRA errada
- Integridade dos arquivos brutos, extratos de preço e hashes SHA-256 em data/sprint1/recalc/
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import pytest
from shapely.geometry import box

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[1]
DATA_DIR = REPO_ROOT / "data" / "sprint1" / "recalc"

if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import recalc_facts as rf


# ---------------------------------------------------------------------------
# 1. Fórmulas puras (FACT-006, FACT-007, FACT-013)
# ---------------------------------------------------------------------------


def test_green_deficit_fortaleza_2022_and_2026() -> None:
    r22 = rf.compute_green_deficit(
        population=2_428_708, area_km2=312.353, green_share_pct=6.7, target_m2_per_hab=12.0
    )
    r26 = rf.compute_green_deficit(
        population=2_582_360, area_km2=312.353, green_share_pct=6.7, target_m2_per_hab=12.0
    )

    assert r22["green_area_km2"] == pytest.approx(20.927651, rel=1e-6)
    assert r22["iavh_m2_per_hab"] == pytest.approx(8.616784, rel=1e-5)
    assert r22["required_area_km2"] == pytest.approx(29.144496, rel=1e-6)
    assert r22["deficit_km2"] == pytest.approx(8.216845, rel=1e-5)
    assert r22["surplus_km2"] == 0.0
    assert r22["breakeven_green_share_pct"] == pytest.approx(9.3306, rel=1e-4)

    assert r26["iavh_m2_per_hab"] == pytest.approx(8.104079, rel=1e-5)
    assert r26["required_area_km2"] == pytest.approx(30.988320, rel=1e-6)
    assert r26["deficit_km2"] == pytest.approx(10.060669, rel=1e-5)
    assert r26["breakeven_green_share_pct"] == pytest.approx(9.9209, rel=1e-4)


def test_green_deficit_zero_when_above_target() -> None:
    r = rf.compute_green_deficit(
        population=2_428_708, area_km2=312.353, green_share_pct=10.0, target_m2_per_hab=12.0
    )
    assert r["deficit_km2"] == 0.0
    assert r["deficit_m2_per_hab"] == 0.0
    assert r["surplus_km2"] == pytest.approx(31.2353 - 29.144496, rel=1e-6)


def test_green_deficit_validation_errors() -> None:
    with pytest.raises(ValueError):
        rf.compute_green_deficit(0, 312.353, 6.7)
    with pytest.raises(ValueError):
        rf.compute_green_deficit(1000, -1.0, 6.7)
    with pytest.raises(ValueError):
        rf.compute_green_deficit(1000, 312.353, 120.0)


def test_green_sensitivity_includes_breakeven_and_is_monotone() -> None:
    rows = rf.compute_green_sensitivity(2_428_708, 2_582_360, 312.353, include_breakeven=True)
    assert len(rows) == 12
    deficits_2022 = [r["deficit_2022_km2"] for r in rows]
    assert deficits_2022 == sorted(deficits_2022, reverse=True)
    be22 = next(r for r in rows if r["row_type"] == "breakeven_2022")
    be26 = next(r for r in rows if r["row_type"] == "breakeven_2026")
    assert be22["deficit_2022_km2"] == 0.0
    assert be22["iavh_2022_m2_hab"] == pytest.approx(12.0, abs=1e-4)
    assert be26["deficit_2026_km2"] == 0.0
    assert be26["iavh_2026_m2_hab"] == pytest.approx(12.0, abs=1e-4)


def test_entorno_arborizacao_metrics_fortaleza_6591_with_bands() -> None:
    counts = {
        "total": 2_421_758,
        "sem_arvores": 974_085,
        "de_1_a_2": 546_371,
        "de_3_a_4": 295_336,
        "cinco_ou_mais": 603_664,
        "nao_declarado": 2_302,
    }
    m = rf.compute_entorno_arborizacao_metrics(counts)
    assert m["check_sum_matches_total"] is True
    assert m["com_arvores"] == 1_445_371
    assert m["declarados"] == 2_419_456
    assert m["pct_com_arvores_sobre_total"] == pytest.approx(59.6827, rel=1e-4)
    assert m["pct_sem_arvores_sobre_total"] == pytest.approx(40.2222, rel=1e-4)
    assert m["pct_de_1_a_2_sobre_total"] == pytest.approx(22.5609, rel=1e-4)
    assert m["pct_de_3_a_4_sobre_total"] == pytest.approx(12.1951, rel=1e-4)
    assert m["pct_cinco_ou_mais_sobre_total"] == pytest.approx(24.9267, rel=1e-4)
    assert m["pct_nao_declarado_sobre_total"] == pytest.approx(0.0951, rel=1e-3)
    assert (
        m["pct_sem_arvores_sobre_total"]
        + m["pct_de_1_a_2_sobre_total"]
        + m["pct_de_3_a_4_sobre_total"]
        + m["pct_cinco_ou_mais_sobre_total"]
        + m["pct_nao_declarado_sobre_total"]
    ) == pytest.approx(100.0, abs=1e-3)


def test_bigquery_arbitrage_percentages() -> None:
    res = rf.compute_bigquery_arbitrage(
        us_price_per_tib=6.25, sp_price_per_tib=11.25, monthly_tib_scanned=2.0, free_tier_tib=1.0
    )
    assert res["sp_vs_us_surcharge_pct"] == pytest.approx(80.0, rel=1e-6)
    assert res["us_vs_sp_savings_pct"] == pytest.approx(44.4444, rel=1e-4)
    assert res["billable_tib"] == 1.0
    assert res["monthly_cost_us_central1_usd"] == pytest.approx(6.25, rel=1e-6)
    assert res["monthly_cost_southamerica_east1_usd"] == pytest.approx(11.25, rel=1e-6)
    assert res["monthly_absolute_savings_usd"] == pytest.approx(5.00, rel=1e-6)


def test_gemini_savings_and_r1_inference_reconstruction() -> None:
    res = rf.compute_gemini_savings_and_delta(
        baseline_usd=2100.00,
        optimized_usd=346.02,
        delta_38flash_cache_usd=7.20,
        hydrogen_cache_usd_per_m=0.075,
        flash38_cache_2027_usd_per_m=0.15,
    )
    assert res["savings_usd"] == pytest.approx(1753.98, rel=1e-6)
    assert res["savings_pct"] == pytest.approx(83.5229, rel=1e-4)
    assert res["implied_cached_millions_tokens_in_20pct_route"] == pytest.approx(96.0, rel=1e-6)

    rec = rf.reconstruct_inference_hypothesis(
        flash_lite_in=0.30,
        flash_lite_out=2.50,
        flash_lite_cache=0.03,
        hydrogen_in=1.50,
        hydrogen_out=7.50,
        hydrogen_cache=0.075,
        flash38_cache_2027=0.15,
        pro31_in=2.00,
        pro31_out=12.00,
    )
    assert rec["classification"] == "INFERENCIA_RECONSTRUIDA"
    c = rec["reconstructed_costs_usd"]
    assert c["optimized_total_usd"] == 346.02
    assert c["baseline_pro31_nocache_usd"] == 2100.00
    assert c["delta_if_20pct_uses_38flash_cache_2027_usd"] == 7.20
    assert c["savings_vs_pro31_pct"] == pytest.approx(83.52, abs=0.01)
    assert c["baseline_hydrogen_nocache_usd"] == 1462.50
    assert c["savings_vs_hydrogen_nocache_pct"] == pytest.approx(76.34, abs=0.01)


# ---------------------------------------------------------------------------
# 2. H3 independente por grid_disk + elipsoide GRS80 vs esfera (R3, R6)
# ---------------------------------------------------------------------------


def test_h3_counts_and_independent_grid_disk_on_synthetic_box() -> None:
    geom = box(-38.57, -3.80, -38.47, -3.70)
    res = rf.compute_h3_counts(geom, resolutions=(8, 9), independent_validation_resolutions=(8, 9))

    area_aea = res["polygon_areas"]["albers_equal_area_ibge_grs80_km2"]
    area_geod = res["polygon_areas"]["geodesic_grs80_km2"]
    assert 120.0 < area_aea < 125.0
    assert abs(area_aea - area_geod) < 0.05

    for rkey in ("res_8", "res_9"):
        r = res["resolutions"][rkey]
        assert r["count_full"] <= r["count_center"] <= r["count_overlap"]
        # R3: elipsoide GRS80 (~19,4%) vs esfera H3 (~19,96%)
        assert 19.0 < r["local_vs_global_area_pct_grs80"] < 19.7
        assert 19.7 < r["local_vs_global_area_pct_h3_sphere"] < 20.3
        # R6: gerador independente por grid_disk deve bater exatamente (0 extras e 0 faltantes)
        val = r["independent_grid_disk_validation"]
        assert val["center_diff_vs_h3"] == 0
        assert val["overlap_diff_vs_h3"] == 0
        assert val["full_diff_vs_h3"] == 0


# ---------------------------------------------------------------------------
# 3. Proteção contra os 5 erros plantados do laudo (R6)
# ---------------------------------------------------------------------------


def test_guard_municipio_ibge_fortaleza_2304400() -> None:
    """Erro plantado #1: município errado no código/URLs."""
    assert rf.MUNICIPIO_IBGE == "2304400"
    assert rf.MUNICIPIO_NOME == "Fortaleza (CE)"
    for key in (
        "ibge_4714_censo2022",
        "ibge_6579_estimativa_pop",
        "ibge_panorama_10058_fortaleza",
        "ibge_sidra_6591_moradores",
        "ibge_sidra_9583_domicilios_dppo",
        "ibge_sidra_9584_domicilios_especie",
        "ibge_sidra_9586_faces",
        "ibge_sidra_10055_cobertura",
    ):
        assert "2304400" in rf.URLS[key], f"URL {key} não aponta para Fortaleza 2304400"


def test_guard_urban_filter_not_inverted() -> None:
    """Erro plantado #3: filtro urbano invertido (Tipo != 'Área urbanizada')."""
    assert rf.URBAN_TARGET_TIPO == "Área urbanizada"
    g_densa = box(0, 0, 10, 10)
    g_pouco = box(10, 0, 12, 2)
    g_vazio = box(20, 0, 22, 2)
    g_lote = box(30, 0, 31, 1)
    by_class = {
        ("Área urbanizada", "Densa"): [g_densa],
        ("Área urbanizada", "Pouco densa"): [g_pouco],
        ("Vazio intraurbano", "Densa"): [g_vazio],
        ("Loteamento vazio", "Loteamento vazio"): [g_lote],
    }
    filtered = rf.filter_urban_area_geoms(by_class)
    assert len(filtered) == 2
    assert g_densa in filtered and g_pouco in filtered
    assert g_vazio not in filtered and g_lote not in filtered


def test_guard_gemini_parser_selects_paid_tier_column_not_free_tier() -> None:
    """Erro plantado #4: coluna errada no parser do Gemini (Free Tier vs Paid Tier)."""
    html_snippet = """
    Standard
    <table>
      <thead>
        <tr><th>Feature</th><th>Free Tier</th><th>Paid Tier, per 1M tokens in USD</th></tr>
      </thead>
      <tbody>
        <tr><td>Input price</td><td>Free of charge</td><td>$0.75 through December 31, 2026. $1.50 starting January 1, 2027.</td></tr>
        <tr><td>Output price (including thinking tokens)</td><td>Free of charge</td><td>$3.75 through December 31, 2026. $7.50 starting January 1, 2027.</td></tr>
        <tr><td>Context caching price</td><td>Free of charge</td><td>$0.075 through December 31, 2026. $0.15 starting January 1, 2027. $0.50 / 1,000,000 tokens per hour (storage price) through December 31, 2026. $1.00 / 1,000,000 tokens per hour (storage price) starting January 1, 2027.</td></tr>
      </tbody>
    </table>
    """
    parsed = rf._parse_gemini_table_cells(html_snippet, "Standard")
    assert "$0.75" in parsed["Input price"]
    assert "Free of charge" not in parsed["Input price"]
    assert rf._parse_promo_pair(parsed["Input price"]) == {
        "vigente_2026_12_29": 0.75,
        "anunciado_2027_01_01": 1.50,
    }
    assert rf._parse_storage_pair(parsed["Context caching price"]) == {
        "vigente_2026_12_29": 0.50,
        "anunciado_2027_01_01": 1.00,
    }


def test_guard_gemini_structured_comparison_matches_extraction_no_hardcoded_drift() -> None:
    """Erro plantado #2: preço fixo alterado (ex.: 9,99) diverge da extração oficial."""
    fake_gemini_parsed = {
        "models_extracted": {
            "gemini-3.8-flash": {
                "parsed_standard": {
                    "input": {"vigente_2026_12_29": 0.75, "anunciado_2027_01_01": 1.50},
                    "output": {"vigente_2026_12_29": 3.75, "anunciado_2027_01_01": 7.50},
                    "context_caching": {"vigente_2026_12_29": 0.075, "anunciado_2027_01_01": 0.15},
                    "cache_storage_per_hour": {"vigente_2026_12_29": 0.50, "anunciado_2027_01_01": 1.00},
                },
                "parsed_batch": {
                    "input": {"vigente_2026_12_29": 0.375, "anunciado_2027_01_01": 0.75},
                    "output": {"vigente_2026_12_29": 1.875, "anunciado_2027_01_01": 3.75},
                    "context_caching": {"vigente_2026_12_29": 0.0375, "anunciado_2027_01_01": 0.075},
                },
            },
            "gemini-3.6-flash": {
                "parsed_standard": {
                    "input": {"vigente_2026_12_29": 0.75, "anunciado_2027_01_01": 1.50},
                    "output": {"vigente_2026_12_29": 3.75, "anunciado_2027_01_01": 7.50},
                    "context_caching": {"vigente_2026_12_29": 0.075, "anunciado_2027_01_01": 0.15},
                    "cache_storage_per_hour": {"vigente_2026_12_29": 0.50, "anunciado_2027_01_01": 1.00},
                },
                "parsed_batch": {
                    "input": {"vigente_2026_12_29": 0.375, "anunciado_2027_01_01": 0.75},
                    "output": {"vigente_2026_12_29": 1.875, "anunciado_2027_01_01": 3.75},
                    "context_caching": {"vigente_2026_12_29": 0.0375, "anunciado_2027_01_01": 0.075},
                },
            },
            "gemini-4-hydrogen": {
                "parsed_standard": {
                    "input": {"vigente_2026_12_29": 1.50, "anunciado_2027_01_01": None},
                    "output": {"vigente_2026_12_29": 7.50, "anunciado_2027_01_01": None},
                    "context_caching": {"vigente_2026_12_29": 0.075, "anunciado_2027_01_01": None},
                },
                "parsed_batch": {
                    "input": {"vigente_2026_12_29": 0.75, "anunciado_2027_01_01": None},
                    "output": {"vigente_2026_12_29": 3.75, "anunciado_2027_01_01": None},
                    "context_caching": {"vigente_2026_12_29": 0.0375, "anunciado_2027_01_01": None},
                },
            },
            "gemini-3.5-flash-lite": {
                "parsed_standard": {
                    "input": {"vigente_2026_12_29": 0.30, "anunciado_2027_01_01": None},
                    "output": {"vigente_2026_12_29": 2.50, "anunciado_2027_01_01": None},
                    "context_caching": {"vigente_2026_12_29": 0.03, "anunciado_2027_01_01": None},
                    "cache_storage_per_hour": {"vigente_2026_12_29": 1.00, "anunciado_2027_01_01": None},
                },
                "parsed_batch": {
                    "input": {"vigente_2026_12_29": 0.15, "anunciado_2027_01_01": None},
                    "output": {"vigente_2026_12_29": 1.25, "anunciado_2027_01_01": None},
                    "context_caching": {"vigente_2026_12_29": 0.015, "anunciado_2027_01_01": None},
                },
            },
            "gemini-3.1-pro-preview": {
                "parsed_standard": {
                    "input": {"vigente_2026_12_29": 2.00, "anunciado_2027_01_01": None},
                    "output": {"vigente_2026_12_29": 12.00, "anunciado_2027_01_01": None},
                    "context_caching": {"vigente_2026_12_29": 0.20, "anunciado_2027_01_01": None},
                }
            },
        }
    }
    fake_caching = {
        "batch_api_exempt_from_cache_write_charge": True,
        "batch_api_exemption_rule": "Batch jobs are not part of this change and continue to use free implicit caching with no cache-write charges for now.",
        "opt_out_parameter": 'cache_control={"mode": "off"}',
    }
    st = rf.build_gemini_structured_comparison(fake_gemini_parsed, fake_caching)
    # Verifica fidelidade estrita à extração (qualquer alteração para 9.99 falha)
    assert st["gemini-3.8-flash"]["vigente_2026_12_29_standard_usd_per_1m"]["input"] == 0.75
    assert st["gemini-3.8-flash"]["anunciado_2027_01_01_standard_usd_per_1m"]["input"] == 1.50
    assert st["gemini-3.8-flash"]["anunciado_2027_01_01_standard_usd_per_1m"]["output"] == 7.50
    assert st["gemini-3.5-flash-lite"]["vigente_2026_12_29_standard_usd_per_1m"]["input"] == 0.30
    assert st["gemini-3.5-flash-lite"]["vigente_2026_12_29_standard_usd_per_1m"]["output"] == 2.50
    assert st["gemini-4-hydrogen"]["vigente_2026_12_29_standard_usd_per_1m"]["input"] == 1.50
    assert st["gemini-4-hydrogen"]["anunciado_2027_01_12_cache_write_change"]["applies_to_batch"] is False
    assert st["gemini-4-hydrogen"]["anunciado_2027_01_12_cache_write_change"]["standard_cache_write_usd_per_1m"] == 1.875


def test_guard_sidra_categories_and_raw_file_parsing() -> None:
    """Erro plantado #5: categoria SIDRA errada no mapeamento ou no parser."""
    assert rf.SIDRA_ENTORNO_LABEL_MAP["Arborização - Sem árvores"] == "sem_arvores"
    assert rf.SIDRA_ENTORNO_LABEL_MAP["Arborização - De 1 a 2 árvores"] == "de_1_a_2"
    assert rf.SIDRA_ENTORNO_LABEL_MAP["Arborização - De 3 a 4 árvores"] == "de_3_a_4"
    assert rf.SIDRA_ENTORNO_LABEL_MAP["Arborização - 5 ou mais árvores"] == "cinco_ou_mais"
    assert rf.SIDRA_ENTORNO_LABEL_MAP["Arborização - Não declarado"] == "nao_declarado"

    raw_6591 = DATA_DIR / "raw" / "ibge_sidra_6591_moradores.json"
    if raw_6591.exists():
        j = json.loads(raw_6591.read_text(encoding="utf-8"))
        parsed = rf.parse_sidra_entorno_table(j, "9598")
        fort = parsed["Fortaleza (CE)"]
        assert fort["total"] == 2_421_758
        assert fort["sem_arvores"] == 974_085
        assert fort["de_1_a_2"] == 546_371
        assert fort["de_3_a_4"] == 295_336
        assert fort["cinco_ou_mais"] == 603_664
        assert fort["nao_declarado"] == 2_302
        metrics = rf.compute_entorno_arborizacao_metrics(fort)
        assert metrics["check_sum_matches_total"] is True


def test_parse_bigquery_ondemand_prices_snippet() -> None:
    sample = (
        '[["Queries (on-demand)"],["$11.25 / 1 tebibyte, per 1 month / account"],'
        '"The first 1 TiB per month is free."],"Sao Paulo (southamerica-east1)",[1],'
        '[["Queries (on-demand)"],["$6.25 / 1 tebibyte, per 1 month / account"],'
        '"The first 1 TiB per month is free."],"Iowa (us-central1)",[1]'
    )
    parsed = rf.parse_bigquery_ondemand_prices(sample)
    assert parsed["southamerica-east1"]["on_demand_usd_per_tib"] == 11.25
    assert parsed["us-central1"]["on_demand_usd_per_tib"] == 6.25
    assert parsed["us-central1"]["free_tier_tib_per_month"] == 1.0


def test_parse_sidra_entorno_extra_filter_avoids_total_collision() -> None:
    fake_raw = [
        {
            "id": "9611",
            "resultados": [
                {
                    "classificacoes": [
                        {"nome": "Espécie", "categoria": {"59993": "Total"}},
                        {"nome": "Características do entorno", "categoria": {"200": "Total"}},
                    ],
                    "series": [{"localidade": {"id": "2304400", "nome": "Fortaleza (CE)"}, "serie": {"2022": "1032334"}}],
                },
                {
                    "classificacoes": [
                        {"nome": "Espécie", "categoria": {"59998": "Particular permanente ocupado"}},
                        {"nome": "Características do entorno", "categoria": {"200": "Total"}},
                    ],
                    "series": [{"localidade": {"id": "2304400", "nome": "Fortaleza (CE)"}, "serie": {"2022": "858933"}}],
                },
            ],
        }
    ]
    parsed = rf.parse_sidra_entorno_table(fake_raw, "9611", extra_filter=("Espécie", "Total"))
    assert parsed["Fortaleza (CE)"]["total"] == 1_032_334


# ---------------------------------------------------------------------------
# 4. Testes de integridade sobre os artefatos salvos em data/sprint1/recalc/
# ---------------------------------------------------------------------------


def test_saved_artifacts_manifest_and_cross_consistency() -> None:
    manifest_path = DATA_DIR / "sources_manifest.json"
    if not manifest_path.exists():
        pytest.skip("data/sprint1/recalc/sources_manifest.json ainda não gerado")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    for src in manifest["sources"]:
        saved = src.get("saved_in_repo")
        if saved:
            p = REPO_ROOT / saved
            assert p.exists(), f"Arquivo ausente: {saved}"
            assert p.stat().st_size <= rf.MAX_REPO_RAW_BYTES
            assert p.stat().st_size == src["bytes"]
            assert hashlib.sha256(p.read_bytes()).hexdigest() == src["sha256"]
        ext = src.get("saved_extract_in_repo")
        if ext:
            p = REPO_ROOT / ext
            assert p.exists(), f"Extrato ausente: {ext}"
            assert p.stat().st_size <= rf.MAX_REPO_RAW_BYTES
            assert p.stat().st_size == src["saved_extract_bytes"]
            assert hashlib.sha256(p.read_bytes()).hexdigest() == src["saved_extract_sha256"]

    # Valida integridade dos resultados salvos de FACT-001, FACT-004 e FACT-013
    f001 = json.loads((DATA_DIR / "fact_001_populacao.json").read_text(encoding="utf-8"))
    assert f001["municipio_ibge"] == "2304400"
    assert f001["censo_2022_pop"] == 2_428_708
    assert f001["estimativa_pop_2026"] == 2_582_360

    f004 = json.loads((DATA_DIR / "fact_004_h3_fortaleza.json").read_text(encoding="utf-8"))
    assert f004["malha_municipal_ano"] == 2022
    mun_h3 = f004["municipal_malha_oficial_2022_2304400"]["h3"]
    assert 312.3 < mun_h3["polygon_areas"]["albers_equal_area_ibge_grs80_km2"] < 312.4
    assert mun_h3["resolutions"]["res_8"]["independent_grid_disk_validation"]["overlap_diff_vs_h3"] == 0
    assert mun_h3["resolutions"]["res_9"]["independent_grid_disk_validation"]["overlap_diff_vs_h3"] == 0
    urb_h3 = f004["urbano_ibge_2022_tipo_area_urbanizada"]["h3_area_urbanizada_only"]
    assert 248.5 < urb_h3["polygon_areas"]["albers_equal_area_ibge_grs80_km2"] < 249.2

    f013 = json.loads((DATA_DIR / "fact_013_finops_precos.json").read_text(encoding="utf-8"))
    assert f013["gemini_official_caching"]["batch_api_exempt_from_cache_write_charge"] is True
    assert f013["gemini_structured_comparison"]["gemini-4-hydrogen"]["anunciado_2027_01_12_cache_write_change"]["applies_to_batch"] is False
    assert f013["bigquery_official_pricing"]["us-central1"]["on_demand_usd_per_tib"] == 6.25
    assert f013["bigquery_official_pricing"]["southamerica-east1"]["on_demand_usd_per_tib"] == 11.25
    # Checa extração vs tabela estruturada em disco
    st_38 = f013["gemini_structured_comparison"]["gemini-3.8-flash"]["vigente_2026_12_29_standard_usd_per_1m"]["input"]
    ex_38 = f013["gemini_official_pricing"]["models_extracted"]["gemini-3.8-flash"]["parsed_standard"]["input"]["vigente_2026_12_29"]
    assert st_38 == ex_38


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))

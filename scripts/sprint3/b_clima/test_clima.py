# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "pytest==8.3.4",
#   "pandas==2.2.3",
#   "numpy==2.2.1",
#   "scipy==1.15.1",
#   "beautifulsoup4==4.13.4",
# ]
# ///
"""
Suíte de verificação e recálculo da Sprint 3-B (Clima, Calor de 2026 e El Niño).

Recalcula diretamente a partir das séries diárias e índices primários:
- Todas as anomalias mensais/anuais do ERA5 (87 anos), posições, top 5, simulação
  dos 9 dias finais de 2026 e tendências (1940–2026, 1940–1978, 1979–2026);
- Todos os 87 valores anuais de extremos (TX90p, TX95p, TN90p, TN95p, compostos e
  sequências) com limiares de 1991–2020 (janela móvel de 5 dias, leave-one-year-out),
  derivando posições e top 5;
- Correlações defasadas, todos os 9 eventos de El Niño forte (atraso, pico, meses
  >= +0,5 °C e média jan–jun de cada um) e a decomposição trimestral completa para
  RONI e ONI (efeito, parcelas, resíduo, identidade aditiva e intervalos IC 95%);
- Quando os arquivos locais ignorados pelo .gitignore estão presentes (brutos,
  GSOD, IEM, INMET, UTCI municipal), valida hashes SHA-256, física, viés, 1998 vs
  2026 no aeroporto (sem embutir valores do GSOD no código) e picos do UTCI; se
  ausentes num clone limpo, pula apenas esses testes com aviso explícito.

Execução:
    uv run scripts/sprint3/b_clima/test_clima.py

Suporta S3B_DATA_DIR para executar contra cópias mutadas fora do repositório.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from bs4 import BeautifulSoup
from scipy import stats

REPO_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = Path(os.environ.get("S3B_DATA_DIR", str(REPO_ROOT / "data" / "sprint3" / "b_clima")))
SERIES_DIR = DATA_DIR / "series"
AUDIT_DIR = DATA_DIR / "auditoria"
ANALISE_DIR = DATA_DIR / "analise"
MANIFEST_PATH = DATA_DIR / "manifesto_fontes.json"

BASE_START, BASE_END = 1991, 2020

SEAS_TO_MONTH = {
    "DJF": 1, "JFM": 2, "FMA": 3, "MAM": 4, "AMJ": 5, "MJJ": 6,
    "JJA": 7, "JAS": 8, "ASO": 9, "SON": 10, "OND": 11, "NDJ": 12,
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _require_local(path: Path, motivo: str) -> Path:
    if not path.exists():
        pytest.skip(f"Arquivo local ignorado pelo .gitignore ausente ({motivo}): {path.name}")
    return path


def _max_run(mask: np.ndarray) -> int:
    best = cur = 0
    for v in mask:
        if v:
            cur += 1
            if cur > best:
                best = cur
        else:
            cur = 0
    return best


def _build_thresholds_5d(base_df: pd.DataFrame) -> pd.DataFrame:
    """Percentis em janela móvel de 5 dias (circular no ano), com todos os anos da base."""
    out = {"doy365": np.arange(1, 366)}
    for var in ("tmax", "tmin"):
        m = base_df.pivot(index="year", columns="doy365", values=f"{var}_c").reindex(columns=range(1, 366)).to_numpy()
        w = np.concatenate([np.roll(m, k, axis=1) for k in (-2, -1, 0, 1, 2)], axis=0)
        q = (np.nanquantile if np.isnan(w).any() else np.quantile)(w, [0.90, 0.95], axis=0)
        out[f"{var}_p90"], out[f"{var}_p95"] = q[0], q[1]
    return pd.DataFrame(out)


def _thresholds_5d_1991_2020(df: pd.DataFrame) -> pd.DataFrame:
    d = df.copy()
    d["year"] = d["date"].dt.year
    d["month"] = d["date"].dt.month
    d["day"] = d["date"].dt.day
    d = d[(d["year"].between(BASE_START, BASE_END)) & ~((d["month"] == 2) & (d["day"] == 29))].copy()
    d["doy365"] = pd.to_datetime(dict(year=2001, month=d["month"], day=d["day"])).dt.dayofyear
    return _build_thresholds_5d(d)


def _load_oni_roni(manifest: dict) -> pd.DataFrame:
    oni_p = DATA_DIR / manifest["fontes"]["cpc_oni_ascii"]["raw_relpath"]
    roni_p = DATA_DIR / manifest["fontes"]["cpc_roni_ascii"]["raw_relpath"]
    if oni_p.exists() and roni_p.exists():
        o_rows = []
        for ln in oni_p.read_text(encoding="utf-8").splitlines()[1:]:
            p = ln.split()
            if len(p) >= 4 and p[0] in SEAS_TO_MONTH:
                o_rows.append({"year": int(p[1]), "month": SEAS_TO_MONTH[p[0]], "seas": p[0], "oni": float(p[3])})
        r_rows = []
        for ln in roni_p.read_text(encoding="utf-8").splitlines()[1:]:
            p = ln.split()
            if len(p) >= 3 and p[0] in SEAS_TO_MONTH:
                r_rows.append({"year": int(p[1]), "month": SEAS_TO_MONTH[p[0]], "roni": float(p[2])})
        df = pd.DataFrame(o_rows).merge(pd.DataFrame(r_rows), on=["year", "month"], how="outer")
        df["ym"] = pd.to_datetime(dict(year=df["year"], month=df["month"], day=1))
        return df.sort_values("ym").reset_index(drop=True)
    # Fallback em clone limpo sem raw/: usa o CSV público da NOAA/CPC versionado no git
    csv_p = ANALISE_DIR / "enso_oni_roni_mensal.csv"
    df = pd.read_csv(csv_p)
    df["ym"] = pd.to_datetime(df["ym"], format="%Y-%m-%d")
    return df.sort_values("ym").reset_index(drop=True)


def _bootstrap_ci_ols(X: np.ndarray, y: np.ndarray, yf26: float, en26: float, n_boot: int = 3000, seed: int = 123) -> dict:
    """Bootstrap vetorizado por sorteio de anos para validar os IC 95% da decomposição."""
    rng = np.random.default_rng(seed)
    n = len(y)
    idx = rng.integers(0, n, size=(n_boot, n))
    Xb = X[idx]  # (B, n, 3)
    yb = y[idx]  # (B, n)
    XtX = np.einsum("bni,bnj->bij", Xb, Xb)
    Xty = np.einsum("bni,bn->bi", Xb, yb)
    betas = np.linalg.solve(XtX, Xty[..., None])[..., 0]  # (B, 3)
    b_trend = betas[:, 1]
    b_enso = betas[:, 2]
    return {
        "ef_lo": float(np.percentile(b_enso, 2.5)),
        "ef_hi": float(np.percentile(b_enso, 97.5)),
        "pt_lo": float(np.percentile(b_trend * yf26, 2.5)),
        "pt_hi": float(np.percentile(b_trend * yf26, 97.5)),
        "pe_lo": float(np.percentile(b_enso * en26, 2.5)),
        "pe_hi": float(np.percentile(b_enso * en26, 97.5)),
    }


@pytest.fixture(scope="module")
def manifest() -> dict:
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def res_era5() -> dict:
    return json.loads((ANALISE_DIR / "resultados_era5_enso.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def res_full_optional() -> dict | None:
    p = ANALISE_DIR / "resultados_principais.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


# ---------------------------------------------------------------------------
# 1. Manifesto, SHA-256, regra de 50 MB, licença GSOD e zero PII
# ---------------------------------------------------------------------------

def test_manifesto_sha256_limite_50mb_e_licenca_gsod(manifest):
    assert len(manifest["runs"]) >= 2
    for fid, rec in manifest["fontes"].items():
        if fid.startswith("noaa_gsod_"):
            assert "domínio público" not in (rec.get("license") or "").lower(), f"Licença GSOD incorreta em {fid}"

    raw_dir = DATA_DIR / "raw"
    if not raw_dir.exists():
        pytest.skip("Diretório local raw/ (ignorado pelo .gitignore) ausente; validação de SHA-256 pulada.")

    checked = 0
    for fid, rec in manifest["fontes"].items():
        if not rec.get("saved"):
            continue
        p = DATA_DIR / rec["raw_relpath"]
        assert p.exists(), f"Bruto ausente no disco: {fid} -> {p}"
        size = p.stat().st_size
        assert size <= 50 * 1024 * 1024, f"Arquivo bruto > 50 MB salvo: {fid}"
        assert size == rec["bytes"], f"Tamanho divergente em {fid}"
        assert sha256_file(p) == rec["sha256"], f"SHA-256 divergente em {fid}"
        checked += 1
    assert checked >= 100


def test_zero_pii_em_funceme(manifest):
    raw_dir = DATA_DIR / "raw"
    if not raw_dir.exists():
        pytest.skip("Diretório local raw/ ausente; validação de PII em brutos pulada.")
    for fid, rec in manifest["fontes"].items():
        if not fid.startswith("funceme_") or not rec.get("saved"):
            continue
        txt = (DATA_DIR / rec["raw_relpath"]).read_text(encoding="utf-8", errors="ignore").lower()
        for bad in ('"fone"', '"email"', '"observador"', '"cpf"'):
            assert bad not in txt


# ---------------------------------------------------------------------------
# 2. Física, completude, metadados e viés entre fontes
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("nome", ["era5_sbfz", "gsod_sbfz", "iem_sbfz", "inmet_a305"])
def test_fisica_e_unicidade_series_temperatura(nome):
    p = SERIES_DIR / f"{nome}_diario.csv"
    if nome != "era5_sbfz":
        _require_local(p, f"série de estação {nome}")
    df = pd.read_csv(p, parse_dates=["date"])
    assert not df.empty
    assert df["date"].is_unique
    assert df["date"].is_monotonic_increasing
    for col in ("tmean_c", "tmax_c", "tmin_c"):
        s = df[col].dropna()
        assert len(s) > 1000
        assert s.min() >= 10.0, f"{nome}.{col} abaixo de 10 °C ({s.min()})"
        assert s.max() <= 45.0, f"{nome}.{col} acima de 45 °C ({s.max()})"
    both = df[["tmax_c", "tmin_c", "tmean_c"]].dropna()
    assert (both["tmax_c"] >= both["tmin_c"] - 1e-6).all()
    assert both["tmax_c"].mean() > both["tmean_c"].mean() > both["tmin_c"].mean()


def test_era5_cobertura_e_defasagem_operacional():
    df = pd.read_csv(SERIES_DIR / "era5_sbfz_diario.csv", parse_dates=["date"])
    assert df["date"].min() == pd.Timestamp("1940-01-01")
    assert df["date"].max() == pd.Timestamp("2026-12-28")
    v26 = df[(df["date"].dt.year == 2026) & df["tmean_c"].notna()]
    assert v26["date"].max() == pd.Timestamp("2026-12-22")
    assert len(v26) == 356


def test_inmet_a305_mudanca_2019_e_ausencia_2026(manifest):
    assert manifest["fontes"]["inmet_a305_2026"]["zip_member"] is None
    assert manifest["fontes"]["inmet_a305_2026"]["saved"] is False
    meta_p = _require_local(AUDIT_DIR / "mudancas_metadados.csv", "auditoria INMET A305")
    meta = pd.read_csv(meta_p)
    a = meta[meta["fonte"] == "inmet_a305"]
    assert a[a["ano"] == 2018]["lat"].iloc[0] != a[a["ano"] == 2019]["lat"].iloc[0]


def test_vies_gsod_vs_iem_e_estabilidade_2026_contra_era5():
    gs_p = _require_local(SERIES_DIR / "gsod_sbfz_diario.csv", "série GSOD SBFZ")
    im_p = _require_local(SERIES_DIR / "iem_sbfz_diario.csv", "série IEM SBFZ")
    gs = pd.read_csv(gs_p, parse_dates=["date"])
    im = pd.read_csv(im_p, parse_dates=["date"])
    e5 = pd.read_csv(SERIES_DIR / "era5_sbfz_diario.csv", parse_dates=["date"])

    m = gs.merge(im, on="date", suffixes=("_gs", "_im")).dropna(subset=["tmean_c_gs", "tmean_c_im"])
    assert len(m) > 15000
    assert abs((m["tmean_c_gs"] - m["tmean_c_im"]).mean()) < 0.05
    assert m["tmean_c_gs"].corr(m["tmean_c_im"]) > 0.98

    # Protege contra deslocamento artificial em 2026 no aeroporto (ex.: erro A4: +2 °C em 2026)
    me = im.merge(e5, on="date", suffixes=("_im", "_e5")).dropna(subset=["tmean_c_im", "tmean_c_e5"])
    me["year"] = me["date"].dt.year
    bias_2020_2025 = float((me[me["year"].between(2020, 2025)]["tmean_c_im"] - me[me["year"].between(2020, 2025)]["tmean_c_e5"]).mean())
    bias_2026 = float((me[me["year"] == 2026]["tmean_c_im"] - me[me["year"] == 2026]["tmean_c_e5"]).mean())
    assert abs(bias_2026 - bias_2020_2025) < 0.6, f"Salto anômalo no viés IEM−ERA5 em 2026: {bias_2026:.3f} vs {bias_2020_2025:.3f}"


# ---------------------------------------------------------------------------
# 3. Recálculo direto: ERA5 (87 anos, posições, top 5, tendências, 9 dias finais e extremos)
# ---------------------------------------------------------------------------

def test_recalculo_era5_anomalias_posicoes_e_tendencias(res_era5, res_full_optional):
    df = pd.read_csv(SERIES_DIR / "era5_sbfz_diario.csv", parse_dates=["date"])
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["day"] = df["date"].dt.day

    ytd = df[((df["month"] < 12) | (df["day"] <= 22)) & ~((df["month"] == 2) & (df["day"] == 29))]
    yr_m = ytd.groupby("year")[["tmean_c", "tmax_c", "tmin_c"]].mean()
    assert len(yr_m) == 87
    base = yr_m.loc[BASE_START:BASE_END].mean()
    anom26 = yr_m.loc[2026] - base

    # Simulação dos 9 dias finais de 2026 contra 1940-2025 ano cheio
    full_yr = df[(df["year"] <= 2025) & ~((df["month"] == 2) & (df["day"] == 29))].groupby("year")["tmean_c"].mean()
    sum_356 = float(df[(df["year"] == 2026) & df["tmean_c"].notna()]["tmean_c"].sum())

    targets = [res_era5] + ([res_full_optional] if res_full_optional is not None else [])
    for res_obj in targets:
        y_rep = res_obj["ytd_2026_era5"]
        for col_s, col_j in (("tmean_c", "tmean"), ("tmax_c", "tmax"), ("tmin_c", "tmin")):
            assert abs(float(yr_m.loc[2026, col_s]) - y_rep[col_j]["valor_2026"]) < 0.002
            assert abs(float(base[col_s]) - y_rep[col_j]["base_1991_2020"]) < 0.002
            assert abs(float(anom26[col_s]) - y_rep[col_j]["anomalia_2026"]) < 0.002
            rk = int((yr_m[col_s] > yr_m.loc[2026, col_s]).sum() + 1)
            assert rk == y_rep[col_j]["rank_provisorio_mais_quente"], f"Posição divergente em {col_j}: calc={rk}"
            top5_calc = [int(yr) for yr in yr_m[col_s].sort_values(ascending=False).head(5).index]
            assert top5_calc == [x["ano"] for x in y_rep[col_j]["top5"]]

        for key, y1, y2 in (("tendencia_serie_completa", 1940, 2026), ("tendencia_1940_1978", 1940, 1978), ("tendencia_1979_2026", 1979, 2026)):
            sub = yr_m.loc[y1:y2]
            for col_s, col_j in (("tmean_c", "tmean"), ("tmax_c", "tmax"), ("tmin_c", "tmin")):
                sl = stats.linregress(sub.index.to_numpy(dtype=float), sub[col_s].to_numpy(dtype=float)).slope * 10.0
                assert abs(sl - y_rep[key][col_j]["ols_c_por_decada"]) < 0.002, f"Tendência divergente em {key}.{col_j}"

        sim_rep = y_rep["simulacao_9_dias_finais_2026"]
        for temp_rest in (27.4, 28.4, 29.0):
            t_full = (sum_356 + 9.0 * temp_rest) / 365.0
            rk_sim = int((full_yr > t_full).sum() + 1)
            assert abs(t_full - sim_rep[f"restante_{temp_rest:.1f}C"]["tmean_ano_cheio"]) < 0.002
            assert rk_sim == sim_rep[f"restante_{temp_rest:.1f}C"]["posicao_em_87"]

    # Anomalias mensais (todos os 12 meses de 2026) no CSV puro de ERA5
    mo_csv = pd.read_csv(ANALISE_DIR / "anomalias_mensais_2026_era5.csv")
    assert len(mo_csv) == 12
    for m_num in range(1, 13):
        sub_m = df[df["month"] == m_num]
        if m_num == 12:
            sub_m = sub_m[sub_m["day"] <= 22]
        b_m = sub_m[sub_m["year"].between(BASE_START, BASE_END)].groupby("year")["tmean_c"].mean().mean()
        v26_m = sub_m[sub_m["year"] == 2026]["tmean_c"].mean()
        row_m = mo_csv[mo_csv["mes"] == m_num].iloc[0]
        assert abs((v26_m - b_m) - float(row_m["anom_tmean"])) < 0.002


def test_recalculo_87_anos_extremos_posicoes_e_sequencias_era5(res_era5, res_full_optional):
    """C1: Recalcula todos os 87 anos de extremos (P90/P95, sequências) e deriva posições e top 5."""
    df = pd.read_csv(SERIES_DIR / "era5_sbfz_diario.csv", parse_dates=["date"])
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["day"] = df["date"].dt.day
    df = df[~((df["month"] == 2) & (df["day"] == 29))].copy()
    df["doy365"] = pd.to_datetime(dict(year=2001, month=df["month"], day=df["day"])).dt.dayofyear
    max_doy = int(pd.Timestamp(2001, 12, 22).dayofyear)
    d_ytd = df[df["doy365"] <= max_doy].copy()
    base = df[df["year"].between(BASE_START, BASE_END)].copy()
    thr_full = _build_thresholds_5d(base)

    calc_rows = []
    for yr, g in d_ytd.groupby("year"):
        thr = _build_thresholds_5d(base[base["year"] != yr]) if (BASE_START <= yr <= BASE_END) else thr_full
        m = g.merge(thr, on="doy365", how="left").dropna(subset=["tmax_c", "tmin_c"]).sort_values("date")
        tx90 = (m["tmax_c"] > m["tmax_p90"]).to_numpy()
        tx95 = (m["tmax_c"] > m["tmax_p95"]).to_numpy()
        tn90 = (m["tmin_c"] > m["tmin_p90"]).to_numpy()
        tn95 = (m["tmin_c"] > m["tmin_p95"]).to_numpy()
        comp90 = tx90 & tn90
        calc_rows.append({
            "ano": int(yr),
            "tx90_dias": int(tx90.sum()),
            "tx95_dias": int(tx95.sum()),
            "tn90_dias": int(tn90.sum()),
            "tn95_dias": int(tn95.sum()),
            "comp90_dias": int(comp90.sum()),
            "max_seq_tx90": _max_run(tx90),
            "max_seq_tn90": _max_run(tn90),
        })
    calc_df = pd.DataFrame(calc_rows).sort_values("ano").reset_index(drop=True)
    assert len(calc_df) == 87

    ext_csv = pd.read_csv(ANALISE_DIR / "extremos_anuais_era5.csv").sort_values("ano").reset_index(drop=True)
    assert len(ext_csv) == 87
    assert (ext_csv["ano"].to_numpy() == calc_df["ano"].to_numpy()).all()

    cols = ("tx90_dias", "tx95_dias", "tn90_dias", "tn95_dias", "comp90_dias", "max_seq_tx90", "max_seq_tn90")
    for col in cols:
        assert (ext_csv[col].to_numpy() == calc_df[col].to_numpy()).all(), f"Divergência nos 87 anos de extremos_anuais_era5.csv em {col} (P3/A5)"

    # Deriva valor 2026, média 1991-2020, posição (rank) e top 5 diretamente dos 87 anos recalculados
    row26 = calc_df[calc_df["ano"] == 2026].iloc[0]
    base_calc = calc_df[calc_df["ano"].between(BASE_START, BASE_END)]
    targets = [res_era5] + ([res_full_optional] if res_full_optional is not None else [])
    for res_obj in targets:
        ej = res_obj["extremos_era5"]
        for col in cols:
            rk_calc = int((calc_df[col] > row26[col]).sum() + 1)
            assert int(row26[col]) == ej[col]["valor_2026"], f"Valor 2026 divergente em {col}"
            assert rk_calc == ej[col]["rank_2026"], f"Posição 2026 divergente em {col}: calc={rk_calc} vs json={ej[col]['rank_2026']} (P3)"
            assert abs(round(float(base_calc[col].mean()), 1) - ej[col]["media_base_1991_2020"]) < 0.05
            top5_calc = [(int(r["ano"]), int(r[col])) for _, r in calc_df.sort_values([col, "ano"], ascending=[False, True]).head(5).iterrows()]
            top5_json = [(x["ano"], x["valor"]) for x in ej[col]["top5"]]
            # Compara valores do top 5 (desempates podem ter ordem igual)
            assert [v for _, v in top5_calc] == [v for _, v in top5_json], f"Top 5 divergente em {col}"


def test_recalculo_aeroporto_2026_e_1998(res_full_optional):
    """Recalcula diretamente das séries locais IEM/GSOD (ignoradas no git): 2026 (A2, A4) e 1998 (C4)."""
    im_p = _require_local(SERIES_DIR / "iem_sbfz_diario.csv", "série IEM SBFZ")
    gs_p = _require_local(SERIES_DIR / "gsod_sbfz_diario.csv", "série GSOD SBFZ")
    ext_p = _require_local(ANALISE_DIR / "extremos_anuais_iem_sbfz.csv", "extremos IEM SBFZ")
    if res_full_optional is None:
        pytest.skip("Arquivo local resultados_principais.json ausente; validação do aeroporto pulada.")

    im = pd.read_csv(im_p, parse_dates=["date"])
    gs = pd.read_csv(gs_p, parse_dates=["date"])
    thr = _thresholds_5d_1991_2020(im)

    # 2026 IEM
    d26 = im[(im["date"].dt.year == 2026) & ((im["date"].dt.month < 12) | (im["date"].dt.day <= 28))].copy()
    d26["doy365"] = pd.to_datetime(dict(year=2001, month=d26["date"].dt.month, day=d26["date"].dt.day)).dt.dayofyear
    m26 = d26.merge(thr, on="doy365", how="left").dropna(subset=["tmax_c", "tmin_c"]).sort_values("date")
    tn90_26 = (m26["tmin_c"] > m26["tmin_p90"]).to_numpy()

    ext_im = pd.read_csv(ext_p)
    r26 = ext_im[ext_im["ano"] == 2026].iloc[0]
    assert int(tn90_26.sum()) == int(r26["tn90_dias"]) == res_full_optional["extremos_iem_sbfz"]["tn90_dias"]["valor_2026"]
    assert _max_run(tn90_26) == int(r26["max_seq_tn90"]) == res_full_optional["extremos_iem_sbfz"]["max_seq_tn90"]["valor_2026"]

    # Anomalia 2026 IEM recalculada (protege A4)
    im_y = im[~((im["date"].dt.month == 2) & (im["date"].dt.day == 29)) & ((im["date"].dt.month < 12) | (im["date"].dt.day <= 28))].copy()
    im_y["year"] = im_y["date"].dt.year
    g_y = im_y.groupby("year").agg(n=("tmean_c", "count"), tmean=("tmean_c", "mean"))
    g_y = g_y[g_y["n"] >= int(0.85 * 362)]
    anom_im = float(g_y.loc[2026, "tmean"] - g_y.loc[BASE_START:BASE_END, "tmean"].mean())
    assert abs(anom_im - res_full_optional["ytd_2026_iem_sbfz"]["tmean"]["anomalia_2026"]) < 0.002

    # C4: Lê 1998 apenas dos arquivos locais ignorados (sem qualquer valor do GSOD embutido no código)
    d98 = gs[(gs["date"].dt.year == 1998) & ((gs["date"].dt.month < 12) | (gs["date"].dt.day <= 28))].copy()
    d98["doy365"] = pd.to_datetime(dict(year=2001, month=d98["date"].dt.month, day=d98["date"].dt.day)).dt.dayofyear
    m98 = d98.merge(thr, on="doy365", how="left").dropna(subset=["tmin_c", "tmin_p90"])
    n98 = int((m98["tmin_c"] > m98["tmin_p90"]).sum())
    assert n98 == res_full_optional["sbfz_comparacao_1998_2026"]["1998_gsod"]["noites_acima_p90_estrito"]
    assert n98 > int(tn90_26.sum()), "1998 na base paralela da mesma estação deve superar 2026 em noites > P90"


# ---------------------------------------------------------------------------
# 4. El Niño: ONI/RONI, trajetória 2026 (B4), correlações (A3), 9 eventos completos (C1/P1)
#    e decomposição trimestral completa RONI + ONI + IC95% + identidade (C1/P2)
# ---------------------------------------------------------------------------

def test_oni_roni_e_trajetoria_2026_sem_la_nina_no_semestre(manifest, res_era5):
    enso = _load_oni_roni(manifest)
    last = enso.iloc[-1]
    assert last["seas"] == "SON" and int(last["year"]) == 2026
    assert abs(float(last["oni"]) - res_era5["el_nino"]["ultimo_oni"]["oni"]) < 0.001
    assert abs(float(last["roni"]) - res_era5["el_nino"]["ultimo_oni"]["roni"]) < 0.001

    # O CSV que vai ao git precisa ser igual à tabela da NOAA usada no recálculo
    pub = pd.read_csv(ANALISE_DIR / "enso_oni_roni_mensal.csv")
    assert len(pub) == len(enso)
    assert (pub["ym"].to_numpy() == enso["ym"].dt.strftime("%Y-%m-%d").to_numpy()).all()
    for col in ("oni", "roni"):
        assert np.allclose(pub[col], enso[col], atol=1e-6, equal_nan=True), f"CSV publicado diverge da NOAA em {col}"

    e26 = enso[enso["year"] == 2026]
    assert list(e26[e26["roni"] <= -0.5]["seas"]) == ["DJF", "JFM"]
    assert (e26["oni"] <= -0.5).sum() == 0


def test_recalculo_correlacao_9_eventos_completos_e_trimestres_oni_roni(manifest, res_era5):
    era5 = pd.read_csv(SERIES_DIR / "era5_sbfz_diario.csv", parse_dates=["date"])
    enso = _load_oni_roni(manifest)

    era5["year"] = era5["date"].dt.year
    era5["month"] = era5["date"].dt.month
    era5["day"] = era5["date"].dt.day
    m_e = era5.groupby(["year", "month"], as_index=False).agg(tmean=("tmean_c", "mean"), prcp=("prcp_mm", "sum"))
    bm = m_e[m_e["year"].between(BASE_START, BASE_END)].groupby("month", as_index=False).agg(tmean_b=("tmean", "mean"), prcp_b=("prcp", "mean"))
    m_e = m_e.merge(bm, on="month")
    m_e["anom_tmean"] = m_e["tmean"] - m_e["tmean_b"]
    m_e["ym"] = pd.to_datetime(dict(year=m_e["year"], month=m_e["month"], day=1))

    # Fix Dec 2026 using 01-22/12
    d22b = era5[era5["year"].between(BASE_START, BASE_END) & (era5["month"] == 12) & (era5["day"] <= 22)]
    d22_26 = era5[(era5["year"] == 2026) & (era5["month"] == 12) & (era5["day"] <= 22)]
    m_e.loc[(m_e["year"] == 2026) & (m_e["month"] == 12), "anom_tmean"] = float(d22_26["tmean_c"].mean() - d22b["tmean_c"].mean())
    prcp_dec26_pct = float(100.0 * d22_26["prcp_mm"].sum() / d22b.groupby("year")["prcp_mm"].sum().mean())

    df = m_e.merge(enso[["ym", "oni", "roni", "seas"]], on="ym", how="left").sort_values("ym").reset_index(drop=True)

    # 1. Recalcular correlações detrended para TODOS os lags 0..12 (protege A3)
    sub = df[df["year"].between(1950, 2025)].copy().reset_index(drop=True)
    ti = np.arange(len(sub), dtype=float)
    for c in ("anom_tmean", "oni", "roni"):
        ok = sub[c].notna()
        sl, ic, *_ = stats.linregress(ti[ok], sub.loc[ok, c])
        sub[f"{c}_d"] = sub[c] - (ic + sl * ti)

    corr_csv = pd.read_csv(ANALISE_DIR / "correlacao_defasagem_enso.csv")
    for lag in range(0, 13):
        row_l = corr_csv[corr_csv["lag_meses"] == lag].iloc[0]
        for idx_col in ("oni", "roni"):
            ok = sub["anom_tmean_d"].notna() & sub[f"{idx_col}_d"].shift(lag).notna()
            r_calc, _ = stats.pearsonr(sub.loc[ok, "anom_tmean_d"], sub[f"{idx_col}_d"].shift(lag)[ok])
            assert abs(r_calc - float(row_l[f"r_anom_tmean_{idx_col}_detr"])) < 0.002, f"Correlação lag {lag} {idx_col} divergente"

    # 2. C1: Recalcular TODOS os 9 eventos fortes linha a linha (protege P1, A3 e B3)
    t_yr = df["year"] + (df["month"] - 0.5) / 12.0
    msk = df["year"].between(1950, 2025) & df["anom_tmean"].notna()
    sl_t, ic_t, *_ = stats.linregress(t_yr[msk], df.loc[msk, "anom_tmean"])
    df["detr"] = df["anom_tmean"] - (ic_t + sl_t * t_yr)

    strong_y0 = []
    for y0 in range(1950, 2025):
        w_en = enso[(enso["ym"] >= pd.Timestamp(y0, 5, 1)) & (enso["ym"] <= pd.Timestamp(y0 + 1, 4, 1))]
        if not w_en.empty and float(w_en["oni"].max()) >= 1.5:
            pk = w_en.loc[w_en["oni"].idxmax()]
            if (not strong_y0 or (y0 - strong_y0[-1] >= 2) or (pk["ym"].month >= 8)) and pk["ym"] >= pd.Timestamp(y0, 8, 1):
                strong_y0.append(y0)
    assert len(strong_y0) == 9

    ev9_csv = pd.read_csv(ANALISE_DIR / "eventos_el_nino_9_fortes_era5.csv")
    ev9_json = {x["evento"]: x for x in res_era5["el_nino"]["eventos_9_fortes_e_2026"]}
    ev_hist_csv = ev9_csv[~ev9_csv["evento"].str.contains("2026")]
    assert len(ev_hist_csv) == 9

    n_padrao_calc = 0
    for y0 in strong_y0:
        ev_name = f"{y0}/{(y0 + 1) % 100:02d}"
        win = df[(df["ym"] >= pd.Timestamp(y0, 5, 1)) & (df["ym"] <= pd.Timestamp(y0 + 1, 10, 1))].copy()
        win_e = win[(win["ym"] <= pd.Timestamp(y0 + 1, 4, 1)) & win["oni"].notna()]
        pk_oni = win_e.loc[win_e["oni"].idxmax()]
        pk_roni = win_e.loc[win_e["roni"].idxmax()]
        post = win[win["ym"] >= pd.Timestamp(y0, 7, 1)]
        pk_detr = post.loc[post["detr"].idxmax()]
        lag_m = (pk_detr["ym"].year - pk_oni["ym"].year) * 12 + (pk_detr["ym"].month - pk_oni["ym"].month)
        lag_exp = int(lag_m) if float(pk_detr["detr"]) >= 0.3 else None
        n_m_05 = int((post["detr"] >= 0.5).sum())
        jj_mean = float(df[(df["year"] == y0 + 1) & (df["month"].isin([1, 2, 3, 4, 5, 6]))]["detr"].mean())
        padrao = bool((3 <= lag_m <= 5) and (n_m_05 >= 5))
        if padrao:
            n_padrao_calc += 1

        rc = ev_hist_csv[ev_hist_csv["evento"] == ev_name].iloc[0]
        rj = ev9_json[ev_name]

        for label_src, rec in (("csv", rc), ("json", rj)):
            assert abs(float(pk_oni["oni"]) - float(rec["pico_oni"])) < 0.01, f"{ev_name} pico_oni ({label_src})"
            assert abs(float(pk_roni["roni"]) - float(rec["pico_roni"])) < 0.01, f"{ev_name} pico_roni ({label_src})"
            assert abs(float(pk_detr["detr"]) - float(rec["pico_anom_detr_c"])) < 0.002, f"{ev_name} pico_anom_detr_c ({label_src}) (P1)"
            assert pk_detr["ym"].strftime("%Y-%m") == str(rec["pico_anom_detr_mes"]), f"{ev_name} pico_mes ({label_src})"
            val_lag = None if pd.isna(rec["atraso_pico_meses"]) else int(rec["atraso_pico_meses"])
            assert val_lag == lag_exp, f"{ev_name} atraso ({label_src}): calc={lag_exp} vs {val_lag} (P1/A3)"
            assert int(rec["meses_detr_ge_05"]) == n_m_05, f"{ev_name} meses>=0.5 ({label_src})"
            assert abs(jj_mean - float(rec["anom_detr_janjun_ano1"])) < 0.002, f"{ev_name} jan-jun ({label_src})"
            assert bool(rec["segue_padrao_3a5m_e_5a7m"]) == padrao, f"{ev_name} padrao ({label_src})"

    assert n_padrao_calc == 5 == res_era5["el_nino"]["n_eventos_padrao_3a5m_e_5a7m"]

    # M1: Verificar prcp_pct de dez/2026 em eventos_el_nino_mensal.csv (janela 01-22/12)
    ev_m = pd.read_csv(ANALISE_DIR / "eventos_el_nino_mensal.csv")
    dec26_row = ev_m[ev_m["ym"] == "2026-12"].iloc[0]
    assert abs(float(dec26_row["prcp_pct"]) - prcp_dec26_pct) < 0.2

    # 3. C1: Recalcular decomposição trimestral COMPLETA para RONI e ONI (efeito, parcelas, resíduo, identidade e IC 95%)
    q_csv = pd.read_csv(ANALISE_DIR / "decomposicao_trimestral_era5.csv")
    q_json = {(x["trimestre"], x["indice_enso"]): x for x in res_era5["el_nino"]["decomposicao_por_trimestre"]}
    assert len(q_csv) == 8

    df["year_frac"] = df["year"] + (df["month"] - 0.5) / 12.0 - 2005.5
    for q_label, q_months in (("Jan-Mar", [1, 2, 3]), ("Abr-Jun", [4, 5, 6]), ("Jul-Set", [7, 8, 9]), ("Out-Dez", [10, 11, 12])):
        for idx_col in ("roni", "oni"):
            w = df.copy()
            w["enso_lag4"] = w[idx_col].shift(4)
            tr = w[w["year"].between(1950, 2025) & w["month"].isin(q_months)].dropna(subset=["anom_tmean", "enso_lag4"])
            tr_y = tr.groupby("year", as_index=False)[["anom_tmean", "year_frac", "enso_lag4"]].mean()
            X = np.column_stack([np.ones(len(tr_y)), tr_y["year_frac"].to_numpy(), tr_y["enso_lag4"].to_numpy()])
            y = tr_y["anom_tmean"].to_numpy()
            beta, *_ = np.linalg.lstsq(X, y, rcond=None)

            ev26 = w[(w["year"] == 2026) & w["month"].isin(q_months)]
            obs26 = float(ev26["anom_tmean"].mean())
            yf26 = float(ev26["year_frac"].mean())
            en26 = float(ev26["enso_lag4"].mean())
            ic_part = float(beta[0])
            p_trend = float(beta[1] * yf26)
            p_enso = float(beta[2] * en26)
            resid = obs26 - (ic_part + p_trend + p_enso)
            ci = _bootstrap_ci_ols(X, y, yf26, en26, n_boot=3000, seed=123)

            rc = q_csv[(q_csv["trimestre"] == q_label) & (q_csv["indice_enso"] == idx_col)].iloc[0]
            rj = q_json[(q_label, idx_col)]

            for label_src, rec in (("csv", rc), ("json", rj)):
                assert abs(obs26 - float(rec["anom_obs_2026_c"])) < 0.002, f"{q_label}/{idx_col} anom_obs ({label_src})"
                assert abs(ic_part - float(rec["intercepto_c"])) < 0.002, f"{q_label}/{idx_col} intercepto ({label_src})"
                assert abs(float(beta[2]) - float(rec["efeito_por_1c_enso"])) < 0.002, f"{q_label}/{idx_col} efeito ({label_src})"
                assert abs(p_trend - float(rec["parcela_tendencia_2026_c"])) < 0.002, f"{q_label}/{idx_col} parcela_trend ({label_src})"
                assert abs(p_enso - float(rec["parcela_enso_2026_c"])) < 0.002, f"{q_label}/{idx_col} parcela_enso ({label_src}) (P2)"
                assert abs(resid - float(rec["residuo_nao_explicado_c"])) < 0.002, f"{q_label}/{idx_col} residuo ({label_src}) (P2)"

                # Identidade aditiva: intercepto + tendência + ENSO + resíduo = anomalia observada
                soma = float(rec["intercepto_c"]) + float(rec["parcela_tendencia_2026_c"]) + float(rec["parcela_enso_2026_c"]) + float(rec["residuo_nao_explicado_c"])
                assert abs(soma - float(rec["anom_obs_2026_c"])) < 0.004, f"{q_label}/{idx_col} identidade quebrada ({label_src})"

                # Validação de ordenação e compatibilidade dos intervalos IC 95% (protege P2: intervalos trocados!)
                assert float(rec["efeito_por_1c_ic95_lo"]) <= float(rec["efeito_por_1c_enso"]) + 1e-6 <= float(rec["efeito_por_1c_ic95_hi"]) + 1e-6
                assert float(rec["parcela_tendencia_ic95_lo"]) <= float(rec["parcela_tendencia_2026_c"]) + 1e-6 <= float(rec["parcela_tendencia_ic95_hi"]) + 1e-6
                assert float(rec["parcela_enso_ic95_lo"]) <= float(rec["parcela_enso_2026_c"]) + 1e-6 <= float(rec["parcela_enso_ic95_hi"]) + 1e-6

                assert abs(float(rec["efeito_por_1c_ic95_lo"]) - ci["ef_lo"]) < 0.025, f"{q_label}/{idx_col} ef_lo ({label_src}) (P2)"
                assert abs(float(rec["efeito_por_1c_ic95_hi"]) - ci["ef_hi"]) < 0.025, f"{q_label}/{idx_col} ef_hi ({label_src}) (P2)"
                assert abs(float(rec["parcela_tendencia_ic95_lo"]) - ci["pt_lo"]) < 0.025, f"{q_label}/{idx_col} pt_lo ({label_src})"
                assert abs(float(rec["parcela_tendencia_ic95_hi"]) - ci["pt_hi"]) < 0.025, f"{q_label}/{idx_col} pt_hi ({label_src})"
                assert abs(float(rec["parcela_enso_ic95_lo"]) - ci["pe_lo"]) < 0.030, f"{q_label}/{idx_col} pe_lo ({label_src}) (P2)"
                assert abs(float(rec["parcela_enso_ic95_hi"]) - ci["pe_hi"]) < 0.030, f"{q_label}/{idx_col} pe_hi ({label_src}) (P2)"


# ---------------------------------------------------------------------------
# 5. Sensação térmica (UTCI — Prefeitura de Fortaleza)
# ---------------------------------------------------------------------------

def test_pmf_utci_45_3_e_42_5_confirmados_na_fonte(manifest, res_full_optional):
    html_p = _require_local(DATA_DIR / manifest["fontes"]["pmf_obs_painel_calor"]["raw_relpath"], "HTML bruto UTCI PMF")
    csv_p = _require_local(ANALISE_DIR / "pmf_utci_diario_2026.csv", "CSV local UTCI PMF")
    if res_full_optional is None:
        pytest.skip("Arquivo local resultados_principais.json ausente; validação do UTCI pulada.")

    soup = BeautifulSoup(html_p.read_text(encoding="utf-8", errors="ignore"), "html.parser")
    raw_js = json.loads(soup.find(id="calor-analise-dados").text)
    df_csv = pd.read_csv(csv_p)

    idx_mar15 = raw_js["datas"].index("2026-03-15")
    mar15_raw_max = max(e["maxima"][idx_mar15] for e in raw_js["estacoes"] if e["maxima"][idx_mar15] is not None)
    mar15_csv_max = float(df_csv[df_csv["date"] == "2026-03-15"]["utci_maxima"].max())
    assert abs(mar15_raw_max - 45.3) < 0.05
    assert abs(mar15_csv_max - mar15_raw_max) < 1e-6

    dec_idx = [i for i, d in enumerate(raw_js["datas"]) if d.startswith("2026-12-")]
    dec_raw_max = max(e["maxima"][i] for e in raw_js["estacoes"] for i in dec_idx if e["maxima"][i] is not None)
    dec_csv_max = float(df_csv[df_csv["month"] == 12]["utci_maxima"].max())
    assert abs(dec_raw_max - 42.5) < 0.05
    assert abs(dec_csv_max - dec_raw_max) < 1e-6
    assert abs(res_full_optional["pmf_utci"]["verificacao_15_03_2026"]["max_utci_c"] - mar15_raw_max) < 1e-6


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v"]))

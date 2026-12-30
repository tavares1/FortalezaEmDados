# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "pandas==2.2.3",
#   "numpy==2.2.1",
#   "scipy==1.15.1",
#   "beautifulsoup4==4.13.4",
# ]
# ///
"""
Sprint 3-B — Análise completa do clima de Fortaleza (Rodada 2 pós-auditoria):
1. Homogeneidade: teste de degrau na INMET A305 (2019) e deriva SBFZ − ERA5
2. Calor de 2026 (01/01–22/12 no ERA5; 01/01–28/12 no aeroporto SBFZ): anomalias contra
   1991–2020, TX90p/TX95p, TN90p/TN95p, sequências, comparação com 1998 no SBFZ (B1),
   efeito do arredondamento em graus inteiros do METAR e simulação dos 9 dias finais de 2026
3. Tendências ERA5: 1940–2026, 1940–1978, 1979–2026 e comparação nos mesmos 40 anos do SBFZ
4. El Niño: ONI e RONI (1950–2026), trajetória exata de 2026 (B4), correlações com n efetivo
   e p corrigido por autocorrelação (R4), TODOS os 9 eventos fortes (ONI >= 1,5) desde 1950
   com regra declarada (B3) e efeito do El Niño POR TRIMESTRE com RONI principal e bootstrap
   por anos (B2)
5. Sensação térmica (UTCI — Observatório PMF): verificação de 45,3 °C (15/03/2026) e
   42,5 °C (18/12/2026), separando máxima diária (10 min) de média horária encerrada.

Regra: Estação e reanálise NUNCA são emendadas; produtos derivados exclusivamente de ERA5 e
NOAA/CPC são gravados em arquivos próprios separados dos arquivos que envolvem estações/PMF.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from bs4 import BeautifulSoup
from scipy import stats

REPO_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = REPO_ROOT / "data" / "sprint3" / "b_clima"
SERIES_DIR = DATA_DIR / "series"
OUT_DIR = DATA_DIR / "analise"
MANIFEST_PATH = DATA_DIR / "manifesto_fontes.json"

BASE_START = 1991
BASE_END = 2020
SEAS_TO_MONTH = {
    "DJF": 1, "JFM": 2, "FMA": 3, "MAM": 4, "AMJ": 5, "MJJ": 6,
    "JJA": 7, "JAS": 8, "ASO": 9, "SON": 10, "OND": 11, "NDJ": 12,
}


def load_series(name: str) -> pd.DataFrame:
    df = pd.read_csv(SERIES_DIR / f"{name}_diario.csv", parse_dates=["date"])
    return df.sort_values("date").reset_index(drop=True)


def parse_oni_roni(manifest: dict) -> pd.DataFrame:
    oni_p = DATA_DIR / manifest["fontes"]["cpc_oni_ascii"]["raw_relpath"]
    roni_p = DATA_DIR / manifest["fontes"]["cpc_roni_ascii"]["raw_relpath"]

    oni_rows = []
    for ln in oni_p.read_text(encoding="utf-8").splitlines()[1:]:
        parts = ln.split()
        if len(parts) >= 4 and parts[0] in SEAS_TO_MONTH:
            oni_rows.append({
                "year": int(parts[1]),
                "month": SEAS_TO_MONTH[parts[0]],
                "seas": parts[0],
                "oni_total": float(parts[2]),
                "oni": float(parts[3]),
            })
    roni_rows = []
    for ln in roni_p.read_text(encoding="utf-8").splitlines()[1:]:
        parts = ln.split()
        if len(parts) >= 3 and parts[0] in SEAS_TO_MONTH:
            roni_rows.append({
                "year": int(parts[1]),
                "month": SEAS_TO_MONTH[parts[0]],
                "roni": float(parts[2]),
            })
    df = pd.DataFrame(oni_rows).merge(pd.DataFrame(roni_rows), on=["year", "month"], how="outer")
    df["ym"] = pd.to_datetime(dict(year=df["year"], month=df["month"], day=1))
    return df.sort_values("ym").reset_index(drop=True)


def effective_n_and_p(x: np.ndarray, y: np.ndarray, max_lag: int = 120) -> tuple[float, float, float]:
    """Calcula r de Pearson, n efetivo (Bretherton/Quenouille até 120 meses) e p corrigido."""
    n = len(x)
    r, _ = stats.pearsonr(x, y)
    x0 = x - x.mean()
    y0 = y - y.mean()
    vx = float(np.dot(x0, x0))
    vy = float(np.dot(y0, y0))
    if vx <= 0 or vy <= 0:
        return float(r), float(n), 1.0
    s = 0.0
    lim = min(max_lag, n - 2)
    for k in range(1, lim + 1):
        rx = float(np.dot(x0[:-k], x0[k:]) / vx)
        ry = float(np.dot(y0[:-k], y0[k:]) / vy)
        s += (1.0 - k / n) * rx * ry
    n_eff = max(4.0, n / max(1.0, 1.0 + 2.0 * s))
    df_eff = n_eff - 2.0
    if abs(r) >= 1.0:
        p_corr = 0.0
    else:
        t_stat = abs(r) * np.sqrt(df_eff / (1.0 - r * r))
        p_corr = float(2.0 * stats.t.sf(t_stat, df=df_eff))
    return float(r), float(n_eff), p_corr


def test_a305_2019_break(a305: pd.DataFrame, gsod: pd.DataFrame, era5: pd.DataFrame) -> dict:
    """Testa se a mudança de coordenadas da INMET A305 em 2019 produziu degrau térmico."""
    out = {}
    for ref_name, ref_df in [("gsod_sbfz", gsod), ("era5_sbfz", era5)]:
        m = a305.merge(ref_df, on="date", suffixes=("_a305", "_ref"))
        m["year"] = m["date"].dt.year
        res = {}
        for var in ("tmean_c", "tmax_c", "tmin_c", "rh_mean_pct"):
            sub = m[["year", f"{var}_a305", f"{var}_ref"]].dropna()
            diff = sub[f"{var}_a305"] - sub[f"{var}_ref"]
            pre = diff[sub["year"] <= 2018]
            post = diff[sub["year"] >= 2019]
            _, p_val = stats.ttest_ind(post, pre, equal_var=False)
            res[var] = {
                "n_pre_2003_2018": int(len(pre)),
                "n_post_2019_2024": int(len(post)),
                "mean_diff_pre": round(float(pre.mean()), 3),
                "mean_diff_post": round(float(post.mean()), 3),
                "step_post_minus_pre": round(float(post.mean() - pre.mean()), 3),
                "welch_p": round(float(p_val), 6),
            }
        out[f"a305_minus_{ref_name}"] = res
    return out


def _trend_block(sub_t: pd.DataFrame) -> dict:
    tr = {}
    x_arr = sub_t["year"].to_numpy(dtype=float, copy=True)
    for col in ("tmean", "tmax", "tmin"):
        y_arr = sub_t[col].to_numpy(dtype=float, copy=True)
        slope, _, _, p_val, stderr = stats.linregress(x_arr, y_arr)
        ts_res = stats.theilslopes(y_arr.copy(), x_arr.copy())
        tr[col] = {
            "ols_c_por_decada": round(float(slope * 10.0), 4),
            "ols_ic95_decada": [round(float((slope - 1.96 * stderr) * 10.0), 4), round(float((slope + 1.96 * stderr) * 10.0), 4)],
            "ols_p": float(f"{p_val:.2e}"),
            "theil_sen_c_por_decada": round(float(ts_res.slope * 10.0), 4),
            "theil_sen_ic95_decada": [round(float(ts_res.low_slope * 10.0), 4), round(float(ts_res.high_slope * 10.0), 4)],
            "n_anos": int(len(sub_t)),
        }
    return tr


def compute_monthly_anomalies_2026(df: pd.DataFrame, label: str, max_dec_day: int) -> tuple[pd.DataFrame, dict, pd.DataFrame]:
    """Calcula anomalias mensais de 2026 e acumulado comparável (01/01..max_dec_day/12) contra 1991-2020."""
    d = df.copy()
    d["year"] = d["date"].dt.year
    d["month"] = d["date"].dt.month
    d["day"] = d["date"].dt.day

    base = d[(d["year"] >= BASE_START) & (d["year"] <= BASE_END)]
    y26 = d[d["year"] == 2026]

    rows = []
    for mo in range(1, 13):
        b_mo = base[base["month"] == mo]
        y_mo = y26[y26["month"] == mo]
        if mo == 12:
            b_mo = b_mo[b_mo["day"] <= max_dec_day]
            y_mo = y_mo[y_mo["day"] <= max_dec_day]

        b_yr = b_mo.groupby("year").agg(
            tmean=("tmean_c", "mean"),
            tmax=("tmax_c", "mean"),
            tmin=("tmin_c", "mean"),
            rh=("rh_mean_pct", "mean"),
            prcp=("prcp_mm", "sum"),
            n_days=("tmean_c", lambda s: s.notna().sum()),
        )
        min_d = int(0.7 * (max_dec_day if mo == 12 else 28))
        b_yr = b_yr[b_yr["n_days"] >= min_d]

        row = {
            "fonte": label,
            "mes": mo,
            "janela": f"01-{max_dec_day:02d}/12 (parcial)" if mo == 12 else "mês completo",
            "n_anos_base": int(len(b_yr)),
            "n_dias_2026": int(y_mo["tmean_c"].notna().sum()),
            "tmean_2026": round(float(y_mo["tmean_c"].mean()), 3),
            "tmean_base": round(float(b_yr["tmean"].mean()), 3),
            "anom_tmean": round(float(y_mo["tmean_c"].mean() - b_yr["tmean"].mean()), 3),
            "tmax_2026": round(float(y_mo["tmax_c"].mean()), 3),
            "tmax_base": round(float(b_yr["tmax"].mean()), 3),
            "anom_tmax": round(float(y_mo["tmax_c"].mean() - b_yr["tmax"].mean()), 3),
            "tmin_2026": round(float(y_mo["tmin_c"].mean()), 3),
            "tmin_base": round(float(b_yr["tmin"].mean()), 3),
            "anom_tmin": round(float(y_mo["tmin_c"].mean() - b_yr["tmin"].mean()), 3),
            "rh_2026": round(float(y_mo["rh_mean_pct"].mean()), 2) if "rh_mean_pct" in y_mo else np.nan,
            "rh_base": round(float(b_yr["rh"].mean()), 2) if "rh" in b_yr else np.nan,
            "anom_rh": round(float(y_mo["rh_mean_pct"].mean() - b_yr["rh"].mean()), 2) if "rh_mean_pct" in y_mo else np.nan,
        }
        if "prcp_mm" in y_mo and y_mo["prcp_mm"].notna().sum() >= min_d and b_yr["prcp"].mean() > 0:
            p26 = float(y_mo["prcp_mm"].sum())
            pbase = float(b_yr["prcp"].mean())
            row["prcp_2026_mm"] = round(p26, 1)
            row["prcp_base_mm"] = round(pbase, 1)
            row["prcp_pct_normal"] = round(100.0 * p26 / pbase, 1)
        else:
            row["prcp_2026_mm"] = np.nan
            row["prcp_base_mm"] = np.nan
            row["prcp_pct_normal"] = np.nan
        rows.append(row)

    # Comparable YTD window (excluding Feb 29)
    d_ytd = d[((d["month"] < 12) | (d["day"] <= max_dec_day)) & ~((d["month"] == 2) & (d["day"] == 29))]
    yr_agg = d_ytd.groupby("year").agg(
        n_days=("tmean_c", lambda s: s.notna().sum()),
        tmean=("tmean_c", "mean"),
        tmax=("tmax_c", "mean"),
        tmin=("tmin_c", "mean"),
        rh=("rh_mean_pct", "mean"),
        prcp=("prcp_mm", "sum"),
    ).reset_index()
    min_yr_days = int(0.85 * (334 + max_dec_day))
    yr_valid = yr_agg[yr_agg["n_days"] >= min_yr_days].copy()
    base_ytd = yr_valid[(yr_valid["year"] >= BASE_START) & (yr_valid["year"] <= BASE_END)]

    ytd_summary = {
        "fonte": label,
        "janela_comparavel": f"01/01 a {max_dec_day:02d}/12 (sem 29/02)",
        "n_anos_validos_serie": int(len(yr_valid)),
        "ano_inicio_serie": int(yr_valid["year"].min()),
        "ano_fim_serie": int(yr_valid["year"].max()),
        "n_anos_base_1991_2020": int(len(base_ytd)),
    }
    row_2026 = yr_valid[yr_valid["year"] == 2026]
    if not row_2026.empty:
        r26 = row_2026.iloc[0]
        for col in ("tmean", "tmax", "tmin", "rh", "prcp"):
            b_mean = float(base_ytd[col].mean())
            v26 = float(r26[col])
            rank_desc = int((yr_valid[col] > v26).sum() + 1)
            top5 = yr_valid.sort_values(col, ascending=False).head(5)[["year", col]].to_dict(orient="records")
            top5 = [{"ano": int(x["year"]), "valor": round(float(x[col]), 3)} for x in top5]
            ytd_summary[col] = {
                "valor_2026": round(v26, 3),
                "base_1991_2020": round(b_mean, 3),
                "anomalia_2026": round(v26 - b_mean, 3),
                "pct_normal": round(100.0 * v26 / b_mean, 1) if col == "prcp" and b_mean > 0 else None,
                "rank_provisorio_mais_quente": rank_desc,
                "total_anos": int(len(yr_valid)),
                "top5": top5,
            }
        # Trends over full series, 1940-1978 (if available) and 1979-2026
        ytd_summary["tendencia_serie_completa"] = _trend_block(yr_valid)
        pre79 = yr_valid[yr_valid["year"] <= 1978]
        if len(pre79) >= 20:
            ytd_summary["tendencia_1940_1978"] = _trend_block(pre79)
        post79 = yr_valid[yr_valid["year"] >= 1979]
        if len(post79) >= 20:
            ytd_summary["tendencia_1979_2026"] = _trend_block(post79)

        # Simulate remaining 9 days of 2026 for ERA5 (23..31/12) against full-year 1940-2025
        if label == "era5_sbfz" and max_dec_day == 22:
            full_yr = d[(d["year"] <= 2025) & ~((d["month"] == 2) & (d["day"] == 29))].groupby("year")["tmean_c"].mean()
            sum_356 = float(d[(d["year"] == 2026) & (d["tmean_c"].notna())]["tmean_c"].sum())
            sim = {}
            for temp_rest in (27.4, 28.4, 29.0):
                t_full = (sum_356 + 9.0 * temp_rest) / 365.0
                rk = int((full_yr > t_full).sum() + 1)
                sim[f"restante_{temp_rest:.1f}C"] = {"tmean_ano_cheio": round(t_full, 3), "posicao_em_87": rk}
            ytd_summary["simulacao_9_dias_finais_2026"] = sim

    return pd.DataFrame(rows), ytd_summary, yr_valid


def compute_extremes_and_spells(df: pd.DataFrame, max_dec_day: int) -> tuple[pd.DataFrame, dict, pd.DataFrame]:
    """Calcula TX90p, TX95p, TN90p, TN95p (1991-2020, janela móvel 5 dias, leave-one-year-out) e sequências."""
    d = df.copy()
    d["year"] = d["date"].dt.year
    d["month"] = d["date"].dt.month
    d["day"] = d["date"].dt.day
    d = d[~((d["month"] == 2) & (d["day"] == 29))].copy()
    ref_dates = pd.to_datetime(dict(year=2001, month=d["month"], day=d["day"]))
    d["doy365"] = ref_dates.dt.dayofyear

    max_doy = int(pd.Timestamp(2001, 12, max_dec_day).dayofyear)
    d_ytd = d[d["doy365"] <= max_doy].copy()
    base = d[(d["year"] >= BASE_START) & (d["year"] <= BASE_END)].copy()

    def build_thresholds(base_df: pd.DataFrame) -> pd.DataFrame:
        b_prev = base_df[base_df["doy365"] >= 364].copy()
        b_prev["doy365"] = b_prev["doy365"] - 365
        b_next = base_df[base_df["doy365"] <= 2].copy()
        b_next["doy365"] = b_next["doy365"] + 365
        ext = pd.concat([b_prev, base_df, b_next], ignore_index=True)
        rows = []
        for doy in range(1, 366):
            w = ext[(ext["doy365"] >= doy - 2) & (ext["doy365"] <= doy + 2)]
            rows.append({
                "doy365": doy,
                "tmax_p90": float(w["tmax_c"].quantile(0.90)),
                "tmax_p95": float(w["tmax_c"].quantile(0.95)),
                "tmin_p90": float(w["tmin_c"].quantile(0.90)),
                "tmin_p95": float(w["tmin_c"].quantile(0.95)),
            })
        return pd.DataFrame(rows)

    thr_full = build_thresholds(base)
    thr_mo = base.groupby("month").agg(
        tmax_p90_mo=("tmax_c", lambda s: s.quantile(0.90)),
        tmax_p95_mo=("tmax_c", lambda s: s.quantile(0.95)),
        tmin_p90_mo=("tmin_c", lambda s: s.quantile(0.90)),
        tmin_p95_mo=("tmin_c", lambda s: s.quantile(0.95)),
    ).reset_index()

    def count_spells(bool_arr: np.ndarray, min_len: int) -> tuple[int, int, int]:
        n_spells = total_days = max_len = cur = 0
        for v in bool_arr:
            if v:
                cur += 1
            else:
                if cur >= min_len:
                    n_spells += 1
                    total_days += cur
                if cur > max_len:
                    max_len = cur
                cur = 0
        if cur >= min_len:
            n_spells += 1
            total_days += cur
        if cur > max_len:
            max_len = cur
        return n_spells, total_days, max_len

    yr_rows = []
    d26_detail = None
    for yr, g in d_ytd.groupby("year"):
        if g["tmean_c"].notna().sum() < int(0.85 * max_doy):
            continue
        thr = build_thresholds(base[base["year"] != yr]) if (BASE_START <= yr <= BASE_END) else thr_full
        m = g.merge(thr, on="doy365", how="left").merge(thr_mo, on="month", how="left").sort_values("date")
        m = m[m["tmax_c"].notna() & m["tmin_c"].notna()]
        n = len(m)
        tx90 = (m["tmax_c"] > m["tmax_p90"]).to_numpy()
        tx95 = (m["tmax_c"] > m["tmax_p95"]).to_numpy()
        tn90 = (m["tmin_c"] > m["tmin_p90"]).to_numpy()
        tn95 = (m["tmin_c"] > m["tmin_p95"]).to_numpy()
        tn90_ge = (m["tmin_c"] >= m["tmin_p90"]).to_numpy()
        comp90 = tx90 & tn90

        sp_tx3, d_tx3, max_tx = count_spells(tx90, 3)
        sp_tx6, _, _ = count_spells(tx90, 6)
        sp_tn3, d_tn3, max_tn = count_spells(tn90, 3)
        sp_tn6, _, _ = count_spells(tn90, 6)
        sp_c3, _, max_c = count_spells(comp90, 3)

        yr_rows.append({
            "ano": int(yr),
            "n_dias": int(n),
            "tx90_dias": int(tx90.sum()),
            "tx90_pct": round(100.0 * tx90.mean(), 2),
            "tx95_dias": int(tx95.sum()),
            "tx95_pct": round(100.0 * tx95.mean(), 2),
            "tn90_dias": int(tn90.sum()),
            "tn90_pct": round(100.0 * tn90.mean(), 2),
            "tn90_ge_dias": int(tn90_ge.sum()),
            "tn95_dias": int(tn95.sum()),
            "tn95_pct": round(100.0 * tn95.mean(), 2),
            "comp90_dias": int(comp90.sum()),
            "tx90_mo_dias": int((m["tmax_c"] > m["tmax_p90_mo"]).sum()),
            "tn90_mo_dias": int((m["tmin_c"] > m["tmin_p90_mo"]).sum()),
            "seq_tx90_3d_n": sp_tx3,
            "seq_tx90_3d_dias": d_tx3,
            "seq_tx90_6d_n": sp_tx6,
            "max_seq_tx90": max_tx,
            "seq_tn90_3d_n": sp_tn3,
            "seq_tn90_3d_dias": d_tn3,
            "seq_tn90_6d_n": sp_tn6,
            "max_seq_tn90": max_tn,
            "seq_comp90_3d_n": sp_c3,
            "max_seq_comp90": max_c,
        })
        if yr == 2026:
            def list_spells(dates_s: pd.Series, mask: np.ndarray, min_len: int) -> list[dict]:
                res = []
                start = None
                for idx, val in enumerate(mask):
                    if val and start is None:
                        start = idx
                    elif not val and start is not None:
                        if idx - start >= min_len:
                            res.append({"inicio": dates_s.iloc[start].strftime("%Y-%m-%d"), "fim": dates_s.iloc[idx - 1].strftime("%Y-%m-%d"), "dias": int(idx - start)})
                        start = None
                if start is not None and len(mask) - start >= min_len:
                    res.append({"inicio": dates_s.iloc[start].strftime("%Y-%m-%d"), "fim": dates_s.iloc[len(mask) - 1].strftime("%Y-%m-%d"), "dias": int(len(mask) - start)})
                return sorted(res, key=lambda x: -x["dias"])

            d26_detail = {
                "maiores_seq_noites_p90": list_spells(m["date"], tn90, 6)[:10],
                "maiores_seq_dias_p90": list_spells(m["date"], tx90, 6)[:10],
                "maiores_seq_compostas_p90": list_spells(m["date"], comp90, 3)[:10],
                "tx90_por_mes_2026": {int(k): int(v) for k, v in m.assign(flag=tx90).groupby("month")["flag"].sum().items()},
                "tn90_por_mes_2026": {int(k): int(v) for k, v in m.assign(flag=tn90).groupby("month")["flag"].sum().items()},
                "tn90_regra_maior_ou_igual_2026": int(tn90_ge.sum()),
            }

    ext_df = pd.DataFrame(yr_rows)
    summary = {"detalhe_2026": d26_detail}
    r26 = ext_df[ext_df["ano"] == 2026]
    if not r26.empty:
        row26 = r26.iloc[0]
        base_ext = ext_df[(ext_df["ano"] >= BASE_START) & (ext_df["ano"] <= BASE_END)]
        for col in ("tx90_dias", "tx95_dias", "tn90_dias", "tn95_dias", "comp90_dias", "max_seq_tx90", "max_seq_tn90"):
            summary[col] = {
                "valor_2026": int(row26[col]),
                "media_base_1991_2020": round(float(base_ext[col].mean()), 1),
                "rank_2026": int((ext_df[col] > row26[col]).sum() + 1),
                "total_anos": int(len(ext_df)),
                "top5": [{"ano": int(x["ano"]), "valor": int(x[col])} for x in ext_df.sort_values(col, ascending=False).head(5).to_dict(orient="records")],
            }
        summary["sensibilidade_percentil_mensal_2026"] = {
            "tx90_5d_vs_mensal": [int(row26["tx90_dias"]), int(row26["tx90_mo_dias"])],
            "tn90_5d_vs_mensal": [int(row26["tn90_dias"]), int(row26["tn90_mo_dias"])],
        }
    return ext_df, summary, thr_full


def compare_sbfz_with_1998(gsod_sbfz: pd.DataFrame, iem_sbfz: pd.DataFrame, thr_iem: pd.DataFrame) -> dict:
    """B1: Compara 1998 (GSOD), 2006 (GSOD e IEM) e 2026 (IEM) sob o mesmo limiar P90 do IEM."""
    def eval_year(df: pd.DataFrame, yr: int, max_dec_day: int = 28) -> dict:
        d = df[df["date"].dt.year == yr].copy()
        d["month"] = d["date"].dt.month
        d["day"] = d["date"].dt.day
        d = d[~((d["month"] == 2) & (d["day"] == 29))]
        d = d[(d["month"] < 12) | (d["day"] <= max_dec_day)]
        d["doy365"] = pd.to_datetime(dict(year=2001, month=d["month"], day=d["day"])).dt.dayofyear
        m = d.merge(thr_iem, on="doy365", how="left").dropna(subset=["tmin_c", "tmin_p90"]).sort_values("date")
        gt = (m["tmin_c"] > m["tmin_p90"]).to_numpy()
        ge = (m["tmin_c"] >= m["tmin_p90"]).to_numpy()
        # Consecutive calendar-day run (only counting adjacent days!)
        dates = m["date"].to_numpy()
        max_run = cur = 0
        for i in range(len(gt)):
            if gt[i]:
                if i > 0 and gt[i - 1] and (dates[i] - dates[i - 1]) == np.timedelta64(1, "D"):
                    cur += 1
                else:
                    cur = 1
                max_run = max(max_run, cur)
            else:
                cur = 0
        # Monthly mean of tmin (unweighted average of 12 months when available)
        mo_means = m.groupby("month")["tmin_c"].mean()
        return {
            "dias_medidos_ate_28dez": int(len(m)),
            "noites_acima_p90_estrito": int(gt.sum()),
            "noites_maior_ou_igual_p90": int(ge.sum()),
            "maior_sequencia_consecutiva": int(max_run),
            "tmin_media_dias": round(float(m["tmin_c"].mean()), 2),
            "tmin_media_mensal": round(float(mo_means.mean()), 2),
            "dias_mar_abr": [int((m["month"] == 3).sum()), int((m["month"] == 4).sum())],
        }

    # Check fraction of integer-rounded Tmin in IEM since 2010
    iem_2010 = iem_sbfz[iem_sbfz["date"].dt.year >= 2010]["tmin_c"].dropna()
    pct_int = round(100.0 * float(((iem_2010 - iem_2010.round()).abs() < 1e-6).mean()), 1)

    return {
        "anos_ausentes_ou_incompletos_iem": ["1973-1975", "1977-1979", "1992", "1997", "1998", "2000-2004"],
        "pct_leituras_tmin_inteiras_iem_pos_2010": pct_int,
        "1998_gsod": eval_year(gsod_sbfz, 1998),
        "2006_gsod": eval_year(gsod_sbfz, 2006),
        "2006_iem": eval_year(iem_sbfz, 2006),
        "2026_iem": eval_year(iem_sbfz, 2026),
    }


def analyze_el_nino(era5: pd.DataFrame, gsod_sbfz: pd.DataFrame, enso: pd.DataFrame) -> tuple[dict, dict]:
    """
    Analisa El Niño (1950-2026):
    - Trajetória de 2026 em ONI e RONI (B4)
    - Correlações por defasagem 0..12 meses com n efetivo e p corrigido (R4)
    - TODOS os 9 eventos fortes (regra declarada: ONI >= 1,5) desde 1950 + 2026/27 parcial (B3)
    - Decomposição POR TRIMESTRE (JFM, AMJ, JAS, OND) com RONI principal, ONI sensibilidade
      e bootstrap por anos (3.000 repetições) (B2)
    Retorna (bloco_puro_era5_cpc, bloco_extra_estacao).
    """
    e = era5.copy()
    e["year"] = e["date"].dt.year
    e["month"] = e["date"].dt.month
    e["day"] = e["date"].dt.day
    m_e = e.groupby(["year", "month"], as_index=False).agg(
        n_days=("tmean_c", lambda s: s.notna().sum()),
        tmean=("tmean_c", "mean"),
        tmax=("tmax_c", "mean"),
        tmin=("tmin_c", "mean"),
        prcp=("prcp_mm", "sum"),
        rh=("rh_mean_pct", "mean"),
    )
    base_m = m_e[(m_e["year"] >= BASE_START) & (m_e["year"] <= BASE_END)].groupby("month").agg(
        tmean_b=("tmean", "mean"),
        tmax_b=("tmax", "mean"),
        tmin_b=("tmin", "mean"),
        prcp_b=("prcp", "mean"),
        rh_b=("rh", "mean"),
    ).reset_index()
    m_e = m_e.merge(base_m, on="month", how="left")
    m_e["anom_tmean"] = m_e["tmean"] - m_e["tmean_b"]
    m_e["anom_tmax"] = m_e["tmax"] - m_e["tmax_b"]
    m_e["anom_tmin"] = m_e["tmin"] - m_e["tmin_b"]
    m_e["prcp_pct"] = 100.0 * m_e["prcp"] / m_e["prcp_b"]
    m_e["ym"] = pd.to_datetime(dict(year=m_e["year"], month=m_e["month"], day=1))

    # M1 FIX: Fix Dec 2026 anomaly AND prcp_pct using exact 01-22/12 1991-2020 base!
    d22_base = e[(e["year"] >= BASE_START) & (e["year"] <= BASE_END) & (e["month"] == 12) & (e["day"] <= 22)]
    d22_26 = e[(e["year"] == 2026) & (e["month"] == 12) & (e["day"] <= 22)]
    idx_dec26 = (m_e["year"] == 2026) & (m_e["month"] == 12)
    m_e.loc[idx_dec26, "anom_tmean"] = float(d22_26["tmean_c"].mean() - d22_base["tmean_c"].mean())
    m_e.loc[idx_dec26, "anom_tmax"] = float(d22_26["tmax_c"].mean() - d22_base["tmax_c"].mean())
    m_e.loc[idx_dec26, "anom_tmin"] = float(d22_26["tmin_c"].mean() - d22_base["tmin_c"].mean())
    prcp_b22 = float(d22_base.groupby("year")["prcp_mm"].sum().mean())
    m_e.loc[idx_dec26, "prcp_pct"] = float(100.0 * d22_26["prcp_mm"].sum() / prcp_b22)

    df = m_e.merge(enso[["ym", "oni", "roni", "seas"]], on="ym", how="left").sort_values("ym").reset_index(drop=True)

    # Detrended series over 1950-2025
    tr_mask = (df["year"] >= 1950) & (df["year"] <= 2025) & df["anom_tmean"].notna()
    t_yr = df["year"] + (df["month"] - 0.5) / 12.0
    sl_tr, ic_tr, *_ = stats.linregress(t_yr[tr_mask], df.loc[tr_mask, "anom_tmean"])
    df["anom_tmean_detr"] = df["anom_tmean"] - (ic_tr + sl_tr * t_yr)

    # 1. Cross-correlation lags 0..12 with n_eff & corrected p (R4)
    sub_cc = df[(df["year"] >= 1950) & (df["year"] <= 2025)].copy().reset_index(drop=True)
    t_idx = np.arange(len(sub_cc), dtype=float)
    for col in ("anom_tmean", "anom_tmax", "anom_tmin", "oni", "roni"):
        ok = sub_cc[col].notna()
        sl, ic, *_ = stats.linregress(t_idx[ok], sub_cc.loc[ok, col])
        sub_cc[f"{col}_detr"] = sub_cc[col] - (ic + sl * t_idx)

    lag_rows = []
    for lag in range(0, 13):
        row = {"lag_meses": lag}
        for idx_col in ("roni", "oni"):
            sh = sub_cc[idx_col].shift(lag)
            sh_d = sub_cc[f"{idx_col}_detr"].shift(lag)
            for v in ("anom_tmean", "anom_tmax", "anom_tmin"):
                ok = sub_cc[v].notna() & sh.notna()
                r_raw, _ = stats.pearsonr(sub_cc.loc[ok, v], sh[ok])
                r_d, n_eff, p_corr = effective_n_and_p(sub_cc.loc[ok, f"{v}_detr"].to_numpy(), sh_d[ok].to_numpy())
                row[f"r_{v}_{idx_col}_raw"] = round(float(r_raw), 4)
                row[f"r_{v}_{idx_col}_detr"] = round(r_d, 4)
                row[f"r2_{v}_{idx_col}_detr"] = round(r_d * r_d, 4)
                row[f"n_eff_{v}_{idx_col}"] = round(n_eff, 1)
                row[f"p_corr_{v}_{idx_col}_detr"] = float(f"{p_corr:.2e}")
        lag_rows.append(row)
    lag_df = pd.DataFrame(lag_rows)
    lag_df.to_csv(OUT_DIR / "correlacao_defasagem_enso.csv", index=False, encoding="utf-8")

    # M2: Whole-quadra (76 years, 1950-2025) rain correlation with DJF ONI & RONI
    q_yr = sub_cc[sub_cc["month"].isin([2, 3, 4, 5])].groupby("year")["prcp"].sum().reset_index()
    djf_enso = sub_cc[sub_cc["month"] == 1][["year", "oni", "roni"]].dropna()
    qm = q_yr.merge(djf_enso, on="year")
    r_qr, p_qr = stats.pearsonr(qm["prcp"], qm["roni"])
    r_qo, p_qo = stats.pearsonr(qm["prcp"], qm["oni"])
    quadra_corr = {
        "n_anos": int(len(qm)),
        "r_quadra_vs_roni_djf": round(float(r_qr), 4),
        "p_quadra_vs_roni_djf": round(float(p_qr), 4),
        "r_quadra_vs_oni_djf": round(float(r_qo), 4),
        "p_quadra_vs_oni_djf": round(float(p_qo), 4),
    }

    # 2. B3: ALL 9 strong El Niño events since 1950 (declared rule: peak ONI >= +1.5 C in May Y0..Apr Y1) + 2026/27
    # Automatically identify every episode from oni.ascii.txt meeting ONI >= 1.5!
    strong_start_years = []
    for y0 in range(1950, 2025):
        w_en = enso[(enso["ym"] >= pd.Timestamp(y0, 5, 1)) & (enso["ym"] <= pd.Timestamp(y0 + 1, 4, 1))]
        if not w_en.empty and float(w_en["oni"].max()) >= 1.5:
            # Avoid double-counting consecutive seasons of same event (must not be prev year peak in Jan-Apr)
            pk = w_en.loc[w_en["oni"].idxmax()]
            if not strong_start_years or (y0 - strong_start_years[-1] >= 2) or (pk["ym"].month >= 8):
                # Ensure peak belongs to this cycle (between Aug Y0 and Mar Y1)
                if pk["ym"] >= pd.Timestamp(y0, 8, 1):
                    strong_start_years.append(y0)

    event_summaries = []
    event_monthly_rows = []
    for y0 in strong_start_years + [2026]:
        ev_name = f"{y0}/{(y0 + 1) % 100:02d}" + (" (parcial até dez/2026)" if y0 == 2026 else "")
        win = df[(df["ym"] >= pd.Timestamp(y0, 5, 1)) & (df["ym"] <= pd.Timestamp(y0 + 1, 10, 1))].copy()
        win_enso = win[(win["ym"] <= pd.Timestamp(y0 + 1, 4, 1)) & win["oni"].notna()]
        pk_oni = win_enso.loc[win_enso["oni"].idxmax()]
        pk_roni = win_enso.loc[win_enso["roni"].idxmax()]
        peak_ym = pk_oni["ym"]

        post = win[win["ym"] >= pd.Timestamp(y0, 7, 1)]
        pk_detr = post.loc[post["anom_tmean_detr"].idxmax()]
        pk_raw = post.loc[post["anom_tmean"].idxmax()]
        lag_m = (pk_detr["ym"].year - peak_ym.year) * 12 + (pk_detr["ym"].month - peak_ym.month)

        n_m_detr_05 = int((post["anom_tmean_detr"] >= 0.5).sum())
        n_m_raw_05 = int((post["anom_tmean"] >= 0.5).sum())
        hot_d = post[post["anom_tmean_detr"] >= 0.5]
        last_detr = hot_d["ym"].max().strftime("%Y-%m") if not hot_d.empty else None

        ond_y0 = df[(df["year"] == y0) & (df["month"].isin([10, 11, 12]))]
        jj_y1 = df[(df["year"] == y0 + 1) & (df["month"].isin([1, 2, 3, 4, 5, 6]))]
        q_e = df[(df["year"] == y0 + 1) & (df["month"].isin([2, 3, 4, 5]))]

        padrao_3_5m = bool((3 <= lag_m <= 5) and (n_m_detr_05 >= 5)) if y0 < 2026 else None

        event_summaries.append({
            "evento": ev_name,
            "pico_oni": round(float(pk_oni["oni"]), 2),
            "pico_oni_trimestre": f"{pk_oni['seas']} {int(pk_oni['year'])}",
            "pico_oni_mes": peak_ym.strftime("%Y-%m"),
            "pico_roni": round(float(pk_roni["roni"]), 2),
            "pico_anom_detr_c": round(float(pk_detr["anom_tmean_detr"]), 3),
            "pico_anom_detr_mes": pk_detr["ym"].strftime("%Y-%m"),
            "pico_anom_vs_91_20_c": round(float(pk_raw["anom_tmean"]), 3),
            "atraso_pico_meses": int(lag_m) if float(pk_detr["anom_tmean_detr"]) >= 0.3 else None,
            "meses_detr_ge_05": n_m_detr_05,
            "meses_vs_91_20_ge_05": n_m_raw_05,
            "ultimo_mes_detr_ge_05": last_detr,
            "anom_detr_janjun_ano1": round(float(jj_y1["anom_tmean_detr"].mean()), 3) if len(jj_y1) == 6 else None,
            "anom_vs_91_20_ond_ano0": round(float(ond_y0["anom_tmean"].mean()), 3),
            "segue_padrao_3a5m_e_5a7m": padrao_3_5m,
            "quadra_era5_pct_normal": round(100.0 * float(q_e["prcp"].sum()) / float(q_e["prcp_b"].sum()), 1) if len(q_e) == 4 else None,
        })

        for _, r in win.iterrows():
            rel_mo = (r["ym"].year - peak_ym.year) * 12 + (r["ym"].month - peak_ym.month)
            event_monthly_rows.append({
                "evento": ev_name,
                "ym": r["ym"].strftime("%Y-%m"),
                "mes_rel_pico_oni": rel_mo,
                "oni": round(float(r["oni"]), 2) if pd.notna(r["oni"]) else None,
                "roni": round(float(r["roni"]), 2) if pd.notna(r["roni"]) else None,
                "anom_tmean": round(float(r["anom_tmean"]), 3),
                "anom_tmean_detr": round(float(r["anom_tmean_detr"]), 3),
                "anom_tmax": round(float(r["anom_tmax"]), 3),
                "anom_tmin": round(float(r["anom_tmin"]), 3),
                "prcp_pct": round(float(r["prcp_pct"]), 1),
            })

    ev9_df = pd.DataFrame(event_summaries)
    ev9_df.to_csv(OUT_DIR / "eventos_el_nino_9_fortes_era5.csv", index=False, encoding="utf-8")
    pd.DataFrame(event_monthly_rows).to_csv(OUT_DIR / "eventos_el_nino_mensal.csv", index=False, encoding="utf-8")

    # 3. B2: Seasonal (quarterly) ENSO decomposition (RONI main, ONI sensitivity, lag=4, yearly bootstrap B=3000)
    quarters = [
        ("Jan-Mar", [1, 2, 3]),
        ("Abr-Jun", [4, 5, 6]),
        ("Jul-Set", [7, 8, 9]),
        ("Out-Dez", [10, 11, 12]),
    ]
    q_decomp_rows = []
    rng = np.random.default_rng(42)
    B = 3000
    for q_label, q_months in quarters:
        for idx_col in ("roni", "oni"):
            w = df.copy()
            w["year_frac"] = w["year"] + (w["month"] - 0.5) / 12.0 - 2005.5
            w["enso_lag4"] = w[idx_col].shift(4)
            tr = w[(w["year"] >= 1950) & (w["year"] <= 2025) & (w["month"].isin(q_months))].dropna(subset=["anom_tmean", "enso_lag4"])
            # Aggregate to one row per year for that quarter (avoids intra-quarter autocorrelation in bootstrap!)
            tr_y = tr.groupby("year", as_index=False).agg(
                anom_tmean=("anom_tmean", "mean"),
                year_frac=("year_frac", "mean"),
                enso_lag4=("enso_lag4", "mean"),
            )
            X = np.column_stack([np.ones(len(tr_y)), tr_y["year_frac"].to_numpy(), tr_y["enso_lag4"].to_numpy()])
            y = tr_y["anom_tmean"].to_numpy()
            beta, *_ = np.linalg.lstsq(X, y, rcond=None)
            yhat = X @ beta
            r2_full = float(1.0 - np.sum((y - yhat) ** 2) / np.sum((y - y.mean()) ** 2))
            # Trend-only R2 (R6)
            X_tr = X[:, :2]
            b_tr, *_ = np.linalg.lstsq(X_tr, y, rcond=None)
            r2_trend = float(1.0 - np.sum((y - X_tr @ b_tr) ** 2) / np.sum((y - y.mean()) ** 2))

            ev = w[(w["year"] == 2026) & (w["month"].isin(q_months))]
            obs26 = float(ev["anom_tmean"].mean())
            yf26 = float(ev["year_frac"].mean())
            en26 = float(ev["enso_lag4"].mean())

            # Bootstrap resampling years (B=3000)
            n_y = len(tr_y)
            b_enso_arr = np.empty(B)
            b_trend_arr = np.empty(B)
            p_enso_arr = np.empty(B)
            p_trend_arr = np.empty(B)
            for bi in range(B):
                idx = rng.integers(0, n_y, size=n_y)
                bb, *_ = np.linalg.lstsq(X[idx], y[idx], rcond=None)
                b_trend_arr[bi] = bb[1]
                b_enso_arr[bi] = bb[2]
                p_trend_arr[bi] = bb[1] * yf26
                p_enso_arr[bi] = bb[2] * en26

            p_trend = float(beta[1] * yf26)
            p_enso = float(beta[2] * en26)
            ic_part = float(beta[0])
            resid = obs26 - (ic_part + p_trend + p_enso)

            q_decomp_rows.append({
                "trimestre": q_label,
                "indice_enso": idx_col,
                "lag_meses": 4,
                "n_anos_treino": int(n_y),
                "r2_so_tendencia": round(r2_trend, 4),
                "r2_tendencia_e_enso": round(r2_full, 4),
                "efeito_por_1c_enso": round(float(beta[2]), 3),
                "efeito_por_1c_ic95_lo": round(float(np.percentile(b_enso_arr, 2.5)), 3),
                "efeito_por_1c_ic95_hi": round(float(np.percentile(b_enso_arr, 97.5)), 3),
                "tendencia_c_decada": round(float(beta[1] * 10.0), 4),
                "anom_obs_2026_c": round(obs26, 3),
                "enso_lag4_2026": round(en26, 3),
                "intercepto_c": round(ic_part, 3),
                "parcela_tendencia_2026_c": round(p_trend, 3),
                "parcela_tendencia_ic95_lo": round(float(np.percentile(p_trend_arr, 2.5)), 3),
                "parcela_tendencia_ic95_hi": round(float(np.percentile(p_trend_arr, 97.5)), 3),
                "parcela_enso_2026_c": round(p_enso, 3),
                "parcela_enso_ic95_lo": round(float(np.percentile(p_enso_arr, 2.5)), 3),
                "parcela_enso_ic95_hi": round(float(np.percentile(p_enso_arr, 97.5)), 3),
                "residuo_nao_explicado_c": round(resid, 3),
            })

    q_df = pd.DataFrame(q_decomp_rows)
    q_df.to_csv(OUT_DIR / "decomposicao_trimestral_era5.csv", index=False, encoding="utf-8")

    # Pooled model residual lag-1 autocorrelation & R2 breakdown (R6)
    w_all = df[(df["year"] >= 1950) & (df["year"] <= 2025)].copy()
    w_all["year_frac"] = w_all["year"] + (w_all["month"] - 0.5) / 12.0 - 2005.5
    w_all["roni_lag4"] = w_all["roni"].shift(4)
    w_all = w_all.dropna(subset=["anom_tmean", "roni_lag4"])
    Xa = np.column_stack([np.ones(len(w_all)), w_all["year_frac"].to_numpy(), w_all["roni_lag4"].to_numpy()])
    ya = w_all["anom_tmean"].to_numpy()
    ba, *_ = np.linalg.lstsq(Xa, ya, rcond=None)
    res_a = ya - Xa @ ba
    r2_all_full = float(1.0 - np.sum(res_a ** 2) / np.sum((ya - ya.mean()) ** 2))
    bt, *_ = np.linalg.lstsq(Xa[:, :2], ya, rcond=None)
    r2_all_trend = float(1.0 - np.sum((ya - Xa[:, :2] @ bt) ** 2) / np.sum((ya - ya.mean()) ** 2))
    ar1_res = float(np.corrcoef(res_a[:-1], res_a[1:])[0, 1])

    # B4: Exact 2026 ONI & RONI trajectory
    traj_2026 = [
        {"seas": str(r["seas"]), "mes_central": int(r["month"]), "oni": round(float(r["oni"]), 2), "roni": round(float(r["roni"]), 2)}
        for _, r in enso[enso["year"] == 2026].iterrows()
    ]

    # Station rain (GSOD SBFZ) kept strictly in separate non-git station dict
    s_g = gsod_sbfz.copy()
    s_g["year"] = s_g["date"].dt.year
    s_g["month"] = s_g["date"].dt.month
    qg = s_g[s_g["month"].isin([2, 3, 4, 5])].groupby("year").agg(prcp=("prcp_mm", "sum"), n=("prcp_mm", lambda s: s.notna().sum()))
    qg = qg[qg["n"] >= 100]
    b_qg = float(qg.loc[1991:2020, "prcp"].mean())
    gsod_quadra_info = {
        "base_1991_2020_mm": round(b_qg, 1),
        "dias_flag_I_nas_quadras": int(s_g[s_g["month"].isin([2, 3, 4, 5]) & (s_g["prcp_flag"] == "I")].shape[0]),
        "dias_flag_H_nas_quadras": int(s_g[s_g["month"].isin([2, 3, 4, 5]) & (s_g["prcp_flag"] == "H")].shape[0]),
        "anos_chave": {
            str(y): {"mm": round(float(qg.loc[y, "prcp"]), 1), "pct_normal": round(100.0 * float(qg.loc[y, "prcp"]) / b_qg, 1)}
            for y in (1983, 2016, 2024) if y in qg.index
        },
    }

    pure_enso = {
        "ultimo_oni": {"seas": str(enso.iloc[-1]["seas"]), "year": int(enso.iloc[-1]["year"]), "oni": float(enso.iloc[-1]["oni"]), "roni": float(enso.iloc[-1]["roni"])},
        "trajetoria_2026_oni_roni": traj_2026,
        "melhor_defasagem_detrended_meses": {
            "tmean_roni": int(lag_df.loc[lag_df["r_anom_tmean_roni_detr"].idxmax(), "lag_meses"]),
            "tmean_oni": int(lag_df.loc[lag_df["r_anom_tmean_oni_detr"].idxmax(), "lag_meses"]),
            "tmin_oni": int(lag_df.loc[lag_df["r_anom_tmin_oni_detr"].idxmax(), "lag_meses"]),
        },
        "correlacao_quadra_76_anos_era5": quadra_corr,
        "diagnostico_modelo_agregado_1950_2025": {
            "r2_so_tendencia": round(r2_all_trend, 4),
            "r2_tendencia_e_roni_lag4": round(r2_all_full, 4),
            "autocorrelacao_lag1_residuo": round(ar1_res, 4),
        },
        "regra_selecao_eventos_fortes": "Todos os episódios de El Niño (1950–2025) cujo pico trimestral do ONI atingiu >= +1,5 °C",
        "n_eventos_fortes_1950_2025": len(strong_start_years),
        "n_eventos_padrao_3a5m_e_5a7m": int(sum(1 for e in event_summaries if e["segue_padrao_3a5m_e_5a7m"] is True)),
        "eventos_9_fortes_e_2026": event_summaries,
        "decomposicao_por_trimestre": q_decomp_rows,
    }
    return pure_enso, {"gsod_sbfz_quadra_metodo": gsod_quadra_info}


def analyze_pmf_utci_and_seasonality(manifest: dict, era5: pd.DataFrame) -> tuple[dict, pd.DataFrame]:
    """Analisa o JSON oficial do Painel de Calor da PMF e a climatologia mensal do ERA5 (separados!)."""
    html_p = DATA_DIR / manifest["fontes"]["pmf_obs_painel_calor"]["raw_relpath"]
    soup = BeautifulSoup(html_p.read_text(encoding="utf-8", errors="ignore"), "html.parser")
    data = json.loads(soup.find(id="calor-analise-dados").text)
    datas = data["datas"]
    estacoes = data["estacoes"]

    rows = []
    for e in estacoes:
        for i, d in enumerate(datas):
            mx = e["maxima"][i] if i < len(e["maxima"]) else None
            md = e["media"][i] if i < len(e["media"]) else None
            if mx is not None or md is not None:
                rows.append({
                    "date": d,
                    "month": int(d[5:7]),
                    "estacao_id": str(e["id"]),
                    "estacao_nome": e["nome"],
                    "estacao_apelido": e["apelido"],
                    "utci_media": float(md) if md is not None else np.nan,
                    "utci_maxima": float(mx) if mx is not None else np.nan,
                })
    df_u = pd.DataFrame(rows)
    df_u.to_csv(OUT_DIR / "pmf_utci_diario_2026.csv", index=False, encoding="utf-8")

    st_cov = df_u.groupby(["estacao_id", "estacao_apelido", "estacao_nome"], as_index=False).agg(
        n_dias_validos=("utci_maxima", "count"),
        inicio=("date", "min"),
        fim=("date", "max"),
        utci_max_ano=("utci_maxima", "max"),
        utci_p95_max=("utci_maxima", lambda s: round(float(s.quantile(0.95)), 2)),
        dias_ge_40=("utci_maxima", lambda s: int((s >= 40.0).sum())),
    ).sort_values("utci_max_ano", ascending=False)
    st_cov.to_csv(OUT_DIR / "pmf_utci_estacoes_2026.csv", index=False, encoding="utf-8")

    full_yr_ids = st_cov[st_cov["n_dias_validos"] >= 280]["estacao_id"].tolist()
    mo_u = df_u[df_u["estacao_id"].isin(full_yr_ids)].groupby("month").agg(
        n_estacoes_ativas=("estacao_id", "nunique"),
        n_obs=("utci_maxima", "count"),
        utci_max_mediana=("utci_maxima", "median"),
        utci_max_p95=("utci_maxima", lambda s: float(s.quantile(0.95))),
        utci_max_absoluto=("utci_maxima", "max"),
        pct_obs_ge_40=("utci_maxima", lambda s: round(100.0 * float((s >= 40.0).mean()), 1)),
    ).reset_index()

    # Pure ERA5 1991-2020 monthly climatology (saved in its own CC BY 4.0 file!)
    e = era5.copy()
    e["year"] = e["date"].dt.year
    e["month"] = e["date"].dt.month
    eb = e[(e["year"] >= BASE_START) & (e["year"] <= BASE_END)].groupby("month").agg(
        era5_tmax_clim=("tmax_c", "mean"),
        era5_tmean_clim=("tmean_c", "mean"),
        era5_tmin_clim=("tmin_c", "mean"),
        era5_rh_clim=("rh_mean_pct", "mean"),
        era5_wind_clim=("wind_kmh", "mean"),
        era5_rad_clim=("rad_mj_m2", "mean"),
        era5_app_tmax_clim=("app_tmax_c", "mean"),
        era5_prcp_clim_mm=("prcp_mm", lambda s: s.sum() / 30.0),
    ).reset_index()
    eb.to_csv(OUT_DIR / "sazonalidade_era5.csv", index=False, encoding="utf-8")

    # Combined table stays ignored by .gitignore
    mo_u.merge(eb, on="month", how="left").to_csv(OUT_DIR / "sazonalidade_utci_vs_clima.csv", index=False, encoding="utf-8")

    mar15 = df_u[df_u["date"] == "2026-03-15"].sort_values("utci_maxima", ascending=False)
    dec26 = df_u[df_u["month"] == 12].sort_values("utci_maxima", ascending=False)

    utci_info = {
        "n_estacoes_painel_historico": int(len(estacoes)),
        "n_estacoes_ativas_ge280d": int(len(full_yr_ids)),
        "periodo_historico_painel": [datas[0], datas[-1]],
        "verificacao_15_03_2026": {
            "max_utci_c": float(mar15["utci_maxima"].max()),
            "estacoes_no_pico": mar15[mar15["utci_maxima"] == mar15["utci_maxima"].max()]["estacao_nome"].tolist(),
            "eh_maior_pico_2026": bool(float(mar15["utci_maxima"].max()) == float(df_u["utci_maxima"].max())),
        },
        "verificacao_dez_2026": {
            "max_utci_dias_completos_c": float(dec26["utci_maxima"].max()),
            "data_max_dez": str(dec26.iloc[0]["date"]),
            "estacao_max_dez": str(dec26.iloc[0]["estacao_nome"]),
            "inicio_estacao_caca_e_pesca": str(st_cov[st_cov["estacao_nome"].str.contains("CAÇA E PESCA", case=False)]["inicio"].iloc[0]),
        },
        "resumo_mensal_maximas_2026_11est": mo_u.to_dict(orient="records"),
    }
    return utci_info, eb


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    era5 = load_series("era5_sbfz")
    gsod_sbfz = load_series("gsod_sbfz")
    iem_sbfz = load_series("iem_sbfz")
    inmet_a305 = load_series("inmet_a305")
    enso = parse_oni_roni(manifest)
    enso.to_csv(OUT_DIR / "enso_oni_roni_mensal.csv", index=False, encoding="utf-8")

    # 1. A305 break + SBFZ homogeneity
    a305_break = test_a305_2019_break(inmet_a305, gsod_sbfz, era5)
    m_hom = gsod_sbfz.merge(era5, on="date", suffixes=("_gs", "_e5"))
    m_hom["bloco_5a"] = (m_hom["date"].dt.year // 5) * 5
    hom_rows = [
        {
            "periodo": f"{int(blk)}-{int(blk)+4}",
            "n_dias": int(len(g)),
            "diff_tmean_sbfz_menos_era5": round(float((g["tmean_c_gs"] - g["tmean_c_e5"]).mean()), 3),
            "diff_tmax_sbfz_menos_era5": round(float((g["tmax_c_gs"] - g["tmax_c_e5"]).mean()), 3),
            "diff_tmin_sbfz_menos_era5": round(float((g["tmin_c_gs"] - g["tmin_c_e5"]).mean()), 3),
        }
        for blk, g in m_hom.groupby("bloco_5a")
    ]
    pd.DataFrame(hom_rows).to_csv(DATA_DIR / "auditoria" / "homogeneidade_sbfz_era5.csv", index=False, encoding="utf-8")

    # 2. 2026 anomalies: pure ERA5 saved separately + combined ignored
    anom_era5_df, ytd_era5, yr_era5 = compute_monthly_anomalies_2026(era5, "era5_sbfz", max_dec_day=22)
    anom_era5_df.to_csv(OUT_DIR / "anomalias_mensais_2026_era5.csv", index=False, encoding="utf-8")

    anom_iem_df, ytd_iem, yr_iem = compute_monthly_anomalies_2026(iem_sbfz, "iem_sbfz", max_dec_day=28)
    pd.concat([anom_era5_df, anom_iem_df], ignore_index=True).to_csv(OUT_DIR / "anomalias_mensais_2026.csv", index=False, encoding="utf-8")

    # Same 40 valid years comparison (ERA5 vs SBFZ trends, R3)
    common_years = sorted(set(yr_iem["year"]).intersection(set(yr_era5["year"])))
    tendencia_mesmos_40_anos = {
        "n_anos": len(common_years),
        "anos_intervalo": [int(common_years[0]), int(common_years[-1])],
        "era5": _trend_block(yr_era5[yr_era5["year"].isin(common_years)]),
        "iem_sbfz": _trend_block(yr_iem[yr_iem["year"].isin(common_years)]),
    }

    # 3. Extremes & spells (ERA5 pure + IEM SBFZ + 1998 comparison B1)
    ext_era5_df, ext_era5_sum, _ = compute_extremes_and_spells(era5, max_dec_day=22)
    ext_era5_df.to_csv(OUT_DIR / "extremos_anuais_era5.csv", index=False, encoding="utf-8")

    ext_iem_df, ext_iem_sum, thr_iem = compute_extremes_and_spells(iem_sbfz, max_dec_day=28)
    ext_iem_df.to_csv(OUT_DIR / "extremos_anuais_iem_sbfz.csv", index=False, encoding="utf-8")
    sbfz_1998_comp = compare_sbfz_with_1998(gsod_sbfz, iem_sbfz, thr_iem)

    # 4. El Niño (pure ERA5+CPC + separate station rain info)
    pure_enso, station_rain_info = analyze_el_nino(era5, gsod_sbfz, enso)

    # 5. PMF UTCI (ignored) + ERA5 climatology (pure CC BY 4.0)
    utci_info, _ = analyze_pmf_utci_and_seasonality(manifest, era5)

    # Save PURE ERA5 + NOAA/CPC JSON (100% git-publishable!)
    pure_json = {
        "ytd_2026_era5": ytd_era5,
        "extremos_era5": ext_era5_sum,
        "el_nino": pure_enso,
    }
    (OUT_DIR / "resultados_era5_enso.json").write_text(json.dumps(pure_json, ensure_ascii=False, indent=2), encoding="utf-8")

    # Save FULL JSON (ignored by .gitignore because it mixes SBFZ/A305/PMF UTCI)
    full_results = {
        "a305_teste_quebra_2019": a305_break,
        "ytd_2026_era5": ytd_era5,
        "ytd_2026_iem_sbfz": ytd_iem,
        "tendencia_mesmos_40_anos_era5_vs_sbfz": tendencia_mesmos_40_anos,
        "sbfz_comparacao_1998_2026": sbfz_1998_comp,
        "extremos_era5": ext_era5_sum,
        "extremos_iem_sbfz": ext_iem_sum,
        "el_nino": pure_enso,
        "estacao_chuva_metodo": station_rain_info,
        "pmf_utci": utci_info,
    }
    (OUT_DIR / "resultados_principais.json").write_text(json.dumps(full_results, ensure_ascii=False, indent=2), encoding="utf-8")

    print("=== RESUMO RODADA 2 ===", flush=True)
    print("9 eventos fortes (1950-2025):", [e["evento"] for e in pure_enso["eventos_9_fortes_e_2026"][:-1]])
    print("Seguem padrao 3-5m e 5-7m:", pure_enso["n_eventos_padrao_3a5m_e_5a7m"], "/", pure_enso["n_eventos_fortes_1950_2025"])
    for r in pure_enso["decomposicao_por_trimestre"]:
        if r["indice_enso"] == "roni":
            print(f"  {r['trimestre']} (RONI): beta={r['efeito_por_1c_enso']:+.3f} [{r['efeito_por_1c_ic95_lo']:+.3f}; {r['efeito_por_1c_ic95_hi']:+.3f}] | 2026 obs={r['anom_obs_2026_c']:+.3f} trend={r['parcela_tendencia_2026_c']:+.3f} enso={r['parcela_enso_2026_c']:+.3f} resid={r['residuo_nao_explicado_c']:+.3f}")
    print("SBFZ 1998 vs 2026:", sbfz_1998_comp["1998_gsod"], "| 2026:", sbfz_1998_comp["2026_iem"])
    print("ERA5 1940-1978 trend:", ytd_era5["tendencia_1940_1978"]["tmean"])
    print("ERA5 1979-2026 trend:", ytd_era5["tendencia_1979_2026"]["tmean"])


if __name__ == "__main__":
    main()

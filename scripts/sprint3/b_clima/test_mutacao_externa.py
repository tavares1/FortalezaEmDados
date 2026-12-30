# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "pandas==2.2.3",
# ]
# ///
"""
Sprint 3-B — Teste de mutação em paralelo em cópia FORA do repositório (B5 + C1).

Planta 14 erros reais em cópias isoladas (executando em paralelo em < 1 min):
  5 erros do auditor da Rodada 1 (AUDIT_S3B):
    A1: Posição de 2026 no ERA5 trocada de 9º/14º para 1º e tendência 0,125 -> 0,52
    A2: Noites quentes do aeroporto de 76 -> 176 e sequência de 14 -> 44
    A3: Correlação lag 4 de 0,369 -> 0,93 e evento 1997/98 com 9 meses de atraso
    A4: +2 °C somados a todas as leituras de 2026 no aeroporto (iem_sbfz_diario.csv)
    A5: Limiar P90 recalculado com 1961–1990 em vez de 1991–2020 (com extremos atualizados)
  3 erros novos do auditor da Rodada 2 (AUDIT_S3B_R2, C1):
    P1: Em eventos_el_nino_9_fortes_era5.csv: atraso de 1957/58 de 5 -> 9 e 1991/92 com +8 °C
    P2: Em decomposicao_trimestral_era5.csv (Out-Dez): resíduo +0,50 -> +0,05, ONI +0,10 -> +0,55 e IC trocados
    P3: Noites >P90 de 2026 de 2º -> 1º no JSON; 2021 de 133 -> 60 noites no CSV
  6 erros próprios (4 da Rodada 1 + 2 novos da manutenção final):
    M1: Arquivo bruto corrompido (oni.ascii.txt: 2.73 -> 1.73)
    M2: Colunas trocadas (tmax_c <-> tmin_c em era5_sbfz_diario.csv)
    M3: Unidade trocada (gsod_sbfz tmean_c convertido de °C para °F)
    M4: Valor UTCI alterado em 15/03/2026 (45,3 -> 41,0 °C em pmf_utci_diario_2026.csv)
    M5: Tendência 1940–1978 alterada (0,0117 -> 0,19) e simulação 9 dias finais para 1º lugar
    M6: Decomposição Abr-Jun RONI com sinal invertido (+0,23 -> -0,23) e identidade quebrada

Antes de contar as detecções, uma cópia sem erro (controle) precisa passar em todos
os testes. Só conta como detectado o erro que faz um teste falhar pelo nome.

Sem gravar caminhos locais de usuário nos arquivos de saída (B6).
"""
from __future__ import annotations

import concurrent.futures
import json
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[3]
SRC_DATA = REPO_ROOT / "data" / "sprint3" / "b_clima"
TEST_SCRIPT = REPO_ROOT / "scripts" / "sprint3" / "b_clima" / "test_clima.py"
REPORT_OUT = SRC_DATA / "auditoria" / "resultado_mutacoes.json"


def _make_copy(base_tmp: Path, name: str) -> Path:
    dst = base_tmp / name
    for sub in ("series", "auditoria", "analise", "raw"):
        src_sub = SRC_DATA / sub
        if src_sub.exists():
            shutil.copytree(src_sub, dst / sub, ignore=shutil.ignore_patterns("inmet_a305_csv"))
    shutil.copy2(SRC_DATA / "manifesto_fontes.json", dst / "manifesto_fontes.json")
    return dst


def _run_suite(data_dir: Path) -> tuple[int, list[str]]:
    env = os.environ.copy()
    env["S3B_DATA_DIR"] = str(data_dir)
    proc = subprocess.run(
        ["uv", "run", str(TEST_SCRIPT), "-q", "--tb=no"],
        cwd=str(REPO_ROOT),
        env=env,
        capture_output=True,
        text=True,
    )
    failed = [ln.strip() for ln in (proc.stdout + "\n" + proc.stderr).splitlines() if ln.strip().startswith("FAILED ")]
    return proc.returncode, failed


def _run_one_mutation(tmp_root: Path, mid: str, desc: str) -> dict:
    d = _make_copy(tmp_root, mid)

    if mid == "A1_posicoes_e_tendencia_era5":
        for fname in ("resultados_era5_enso.json", "resultados_principais.json"):
            p = d / "analise" / fname
            js = json.loads(p.read_text(encoding="utf-8"))
            js["ytd_2026_era5"]["tmean"]["rank_provisorio_mais_quente"] = 1
            js["ytd_2026_era5"]["tmax"]["rank_provisorio_mais_quente"] = 1
            js["ytd_2026_era5"]["tendencia_serie_completa"]["tmean"]["ols_c_por_decada"] = 0.52
            p.write_text(json.dumps(js, ensure_ascii=False, indent=2), encoding="utf-8")

    elif mid == "A2_noites_e_sequencia_aeroporto":
        p_csv = d / "analise" / "extremos_anuais_iem_sbfz.csv"
        df = pd.read_csv(p_csv)
        df.loc[df["ano"] == 2026, "tn90_dias"] = 176
        df.loc[df["ano"] == 2026, "max_seq_tn90"] = 44
        df.to_csv(p_csv, index=False)
        p_js = d / "analise" / "resultados_principais.json"
        js = json.loads(p_js.read_text(encoding="utf-8"))
        js["extremos_iem_sbfz"]["tn90_dias"]["valor_2026"] = 176
        js["extremos_iem_sbfz"]["max_seq_tn90"]["valor_2026"] = 44
        p_js.write_text(json.dumps(js, ensure_ascii=False, indent=2), encoding="utf-8")

    elif mid == "A3_correlacao_e_evento_1997_98":
        p_c = d / "analise" / "correlacao_defasagem_enso.csv"
        dfc = pd.read_csv(p_c)
        dfc.loc[dfc["lag_meses"] == 4, "r_anom_tmean_oni_detr"] = 0.93
        dfc.to_csv(p_c, index=False)
        p_e = d / "analise" / "eventos_el_nino_9_fortes_era5.csv"
        dfe = pd.read_csv(p_e)
        dfe.loc[dfe["evento"] == "1997/98", "atraso_pico_meses"] = 9.0
        dfe.to_csv(p_e, index=False)

    elif mid == "A4_mais_2c_aeroporto_2026":
        p_im = d / "series" / "iem_sbfz_diario.csv"
        df = pd.read_csv(p_im)
        m26 = df["date"].str.startswith("2026-")
        for c in ("tmean_c", "tmax_c", "tmin_c"):
            df.loc[m26, c] = df.loc[m26, c] + 2.0
        df.to_csv(p_im, index=False)

    elif mid == "A5_base_p90_1961_1990":
        e5 = pd.read_csv(d / "series" / "era5_sbfz_diario.csv", parse_dates=["date"])
        e5["year"] = e5["date"].dt.year
        e5["month"] = e5["date"].dt.month
        e5["day"] = e5["date"].dt.day
        e5 = e5[~((e5["month"] == 2) & (e5["day"] == 29))].copy()
        e5["doy365"] = pd.to_datetime(dict(year=2001, month=e5["month"], day=e5["day"])).dt.dayofyear
        b61 = e5[e5["year"].between(1961, 1990)]
        p90_tn = b61.groupby("doy365")["tmin_c"].quantile(0.90)
        d26 = e5[(e5["year"] == 2026) & ((e5["month"] < 12) | (e5["day"] <= 22))].copy()
        tn90_61 = int((d26["tmin_c"] > d26["doy365"].map(p90_tn)).sum())
        p_ext = d / "analise" / "extremos_anuais_era5.csv"
        dfx = pd.read_csv(p_ext)
        dfx.loc[dfx["ano"] == 2026, "tn90_dias"] = tn90_61
        dfx.to_csv(p_ext, index=False)
        p_js = d / "analise" / "resultados_era5_enso.json"
        js = json.loads(p_js.read_text(encoding="utf-8"))
        js["extremos_era5"]["tn90_dias"]["valor_2026"] = tn90_61
        p_js.write_text(json.dumps(js, ensure_ascii=False, indent=2), encoding="utf-8")

    elif mid == "P1_eventos_1957_e_1991":
        p_e = d / "analise" / "eventos_el_nino_9_fortes_era5.csv"
        dfe = pd.read_csv(p_e)
        dfe.loc[dfe["evento"] == "1957/58", "atraso_pico_meses"] = 9.0
        dfe.loc[dfe["evento"] == "1991/92", "pico_anom_detr_c"] = 8.0
        dfe.to_csv(p_e, index=False)

    elif mid == "P2_decomposicao_out_dez_oni_e_ic":
        p_q = d / "analise" / "decomposicao_trimestral_era5.csv"
        dfq = pd.read_csv(p_q)
        m_r = (dfq["trimestre"] == "Out-Dez") & (dfq["indice_enso"] == "roni")
        m_o = (dfq["trimestre"] == "Out-Dez") & (dfq["indice_enso"] == "oni")
        dfq.loc[m_r, "residuo_nao_explicado_c"] = 0.05
        dfq.loc[m_o, "parcela_enso_2026_c"] = 0.55
        # Troca limites inferior e superior do IC 95%
        lo_tmp = dfq.loc[m_o, "efeito_por_1c_ic95_lo"].copy()
        dfq.loc[m_o, "efeito_por_1c_ic95_lo"] = dfq.loc[m_o, "efeito_por_1c_ic95_hi"]
        dfq.loc[m_o, "efeito_por_1c_ic95_hi"] = lo_tmp
        dfq.to_csv(p_q, index=False)

    elif mid == "P3_noites_2026_rank1_e_2021_60":
        p_js = d / "analise" / "resultados_era5_enso.json"
        js = json.loads(p_js.read_text(encoding="utf-8"))
        js["extremos_era5"]["tn90_dias"]["rank_2026"] = 1
        p_js.write_text(json.dumps(js, ensure_ascii=False, indent=2), encoding="utf-8")
        p_ext = d / "analise" / "extremos_anuais_era5.csv"
        dfx = pd.read_csv(p_ext)
        dfx.loc[dfx["ano"] == 2021, "tn90_dias"] = 60
        dfx.to_csv(p_ext, index=False)

    elif mid == "M1_arquivo_oni_corrompido":
        m1 = json.loads((d / "manifesto_fontes.json").read_text(encoding="utf-8"))
        oni_p = d / m1["fontes"]["cpc_oni_ascii"]["raw_relpath"]
        oni_p.write_text(oni_p.read_text(encoding="utf-8").replace("2.73", "1.73"), encoding="utf-8")

    elif mid == "M2_colunas_tmax_tmin_trocadas":
        p2 = d / "series" / "era5_sbfz_diario.csv"
        df2 = pd.read_csv(p2)
        df2["tmax_c"], df2["tmin_c"] = df2["tmin_c"].copy(), df2["tmax_c"].copy()
        df2.to_csv(p2, index=False)

    elif mid == "M3_unidade_gsod_fahrenheit":
        p3 = d / "series" / "gsod_sbfz_diario.csv"
        df3 = pd.read_csv(p3)
        df3["tmean_c"] = df3["tmean_c"] * 9.0 / 5.0 + 32.0
        df3.to_csv(p3, index=False)

    elif mid == "M4_utci_15mar_alterado":
        p4 = d / "analise" / "pmf_utci_diario_2026.csv"
        df4 = pd.read_csv(p4)
        df4.loc[df4["date"] == "2026-03-15", "utci_maxima"] = 41.0
        df4.to_csv(p4, index=False)

    elif mid == "M5_tendencia_pre79_e_sim9dias":
        p5 = d / "analise" / "resultados_era5_enso.json"
        js = json.loads(p5.read_text(encoding="utf-8"))
        js["ytd_2026_era5"]["tendencia_1940_1978"]["tmean"]["ols_c_por_decada"] = 0.19
        js["ytd_2026_era5"]["simulacao_9_dias_finais_2026"]["restante_29.0C"]["posicao_em_87"] = 1
        p5.write_text(json.dumps(js, ensure_ascii=False, indent=2), encoding="utf-8")

    elif mid == "M6_abr_jun_sinal_invertido":
        p6 = d / "analise" / "decomposicao_trimestral_era5.csv"
        dfq = pd.read_csv(p6)
        m_aj = (dfq["trimestre"] == "Abr-Jun") & (dfq["indice_enso"] == "roni")
        dfq.loc[m_aj, "efeito_por_1c_enso"] = -0.23
        dfq.loc[m_aj, "parcela_enso_2026_c"] = 0.208
        dfq.to_csv(p6, index=False)

    rc, failed = _run_suite(d)
    return {
        "id": mid,
        "tipo": desc,
        "detectado": rc == 1 and bool(failed),
        "exit_code": rc,
        "testes_que_falharam": failed,
    }


def main() -> None:
    t0 = time.perf_counter()
    tmp_root = Path(tempfile.mkdtemp(prefix="s3b_mutacao_"))
    assert REPO_ROOT not in tmp_root.parents and tmp_root != REPO_ROOT

    specs = [
        ("A1_posicoes_e_tendencia_era5", "Auditor R1 A1: posição 2026 ERA5 9º/14º->1º e tendência 0,125->0,52"),
        ("A2_noites_e_sequencia_aeroporto", "Auditor R1 A2: noites SBFZ 76->176 e sequência 14->44"),
        ("A3_correlacao_e_evento_1997_98", "Auditor R1 A3: correlação lag 4 0,369->0,93 e atraso 1997/98 -> 9 meses"),
        ("A4_mais_2c_aeroporto_2026", "Auditor R1 A4: +2 °C somados a todas as leituras de 2026 no SBFZ"),
        ("A5_base_p90_1961_1990", "Auditor R1 A5: limiar P90 recalculado com base 1961-1990 em vez de 1991-2020"),
        ("P1_eventos_1957_e_1991", "Auditor R2 P1: atraso 1957/58 5->9 meses e 1991/92 com +8 °C"),
        ("P2_decomposicao_out_dez_oni_e_ic", "Auditor R2 P2: Out-Dez resíduo +0,50->+0,05, ONI +0,10->+0,55 e IC trocados"),
        ("P3_noites_2026_rank1_e_2021_60", "Auditor R2 P3: noites 2026 2º->1º no JSON e 2021 133->60 no CSV"),
        ("M1_arquivo_oni_corrompido", "Próprio M1: oni.ascii.txt alterado (2.73 -> 1.73)"),
        ("M2_colunas_tmax_tmin_trocadas", "Próprio M2: colunas tmax_c <-> tmin_c trocadas no ERA5"),
        ("M3_unidade_gsod_fahrenheit", "Próprio M3: tmean_c do GSOD convertido de °C para °F"),
        ("M4_utci_15mar_alterado", "Próprio M4: UTCI de 15/03/2026 alterado (45,3 -> 41,0 °C)"),
        ("M5_tendencia_pre79_e_sim9dias", "Próprio M5: tendência 1940-1978 0,012->0,19 e simulação 9 dias -> 1º"),
        ("M6_abr_jun_sinal_invertido", "Próprio M6: Abr-Jun RONI invertido (+0,23->-0,23) e identidade quebrada"),
    ]

    def _run_control() -> tuple[int, list[str]]:
        return _run_suite(_make_copy(tmp_root, "controle"))

    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
            fut_controle = ex.submit(_run_control)
            futs = [ex.submit(_run_one_mutation, tmp_root, mid, desc) for mid, desc in specs]
            mut_results = [f.result() for f in futs]
            rc_controle, falhas_controle = fut_controle.result()
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)

    elapsed = round(time.perf_counter() - t0, 2)
    all_detected = all(m["detectado"] for m in mut_results)
    controle_ok = rc_controle == 0
    out = {
        "fora_do_repositorio": True,
        "duracao_segundos": elapsed,
        "controle_sem_erro_passou": controle_ok,
        "total_mutacoes": len(mut_results),
        "detectadas": sum(1 for m in mut_results if m["detectado"]),
        "todas_detectadas": all_detected,
        "mutacoes": mut_results,
    }
    REPORT_OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[controle sem erro] passou={controle_ok} falhas={falhas_controle}", flush=True)
    for m in mut_results:
        print(f"[{m['id']}] detectado={m['detectado']} falhas={m['testes_que_falharam']}", flush=True)
    print(f"Total: {out['detectadas']}/{out['total_mutacoes']} em {elapsed}s (todas={all_detected})", flush=True)
    if not (all_detected and controle_ok):
        raise SystemExit(1)


if __name__ == "__main__":
    main()

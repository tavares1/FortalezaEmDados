# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy==2.2.6", "pandas==2.3.3", "openpyxl==3.1.5", "pypdf==5.1.0"]
# ///
"""Analise completa da frente chuva (Sprint 4, capitulo 4).

Le exclusivamente arquivos brutos em data/sprint4/chuva/raw/ e insumos locais
em data/sprint4/dados/raw/ e data/sprint3/.
Gera os CSVs agregados publicaveis e resumo_analise.json. As frases saem de 03_textos.py.
Vazio na fonte continua vazio no CSV, nunca zero.
"""
from __future__ import annotations

import html
import io
import json
import re
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[3]
CHUVA_DIR = ROOT / "data" / "sprint4" / "chuva"
RAW_DIR = CHUVA_DIR / "raw"
DADOS_RAW = ROOT / "data" / "sprint4" / "dados" / "raw"
S3_DENGUE_RAW = ROOT / "data" / "sprint3" / "d_dengue" / "raw" / "20261229T190522Z"
S3_GRADE_RAW = ROOT / "data" / "sprint3" / "a_grade" / "raw" / "20261229T185311Z"

MESES_PT = [
    "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
    "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro",
]
MESES_ABREV = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]
POSTOS = {"47": "FUNCEME", "363": "PICI", "311": "AGUA FRIA", "362": "CASTELAO", "364": "MESSEJANA"}


def parse_html_tables(path: Path) -> list[list[list[str]]]:
    txt = path.read_text("utf-8", errors="ignore")
    out = []
    for tbl in re.findall(r"(?is)<table[^>]*>(.*?)</table>", txt):
        rows = []
        for tr in re.findall(r"(?is)<tr[^>]*>(.*?)</tr>", tbl):
            cells = [
                re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", c))).strip()
                for c in re.findall(r"(?is)<t[hd][^>]*>(.*?)</t[hd]>", tr)
            ]
            if cells:
                rows.append(cells)
        out.append(rows)
    return out


def parse_pt_int(s: str) -> int | None:
    """Traco ou vazio na fonte vira None, nunca zero."""
    s = s.strip().replace(".", "").replace(",", "")
    if not s or s in ("—", "-"):
        return None
    return int(s)


def num_ou_vazio(v: object) -> float | int | None:
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def gravar_csv(df: pd.DataFrame, nome: str, inteiros: list[str] = (), pasta: Path = CHUVA_DIR) -> None:
    """Grava sem indice; colunas inteiras com vazio continuam inteiras."""
    df = df.copy()
    for c in inteiros:
        df[c] = df[c].astype("Int64")
    df.to_csv(pasta / nome, index=False, lineterminator="\n")


def parse_pt_float(s: str) -> float | None:
    s = s.strip()
    if not s or s in ("—", "-"):
        return None
    return float(s.replace(".", "").replace(",", "."))


def carregar_funceme() -> pd.DataFrame:
    zp = S3_DENGUE_RAW / "funceme_postos.zip"
    series = {}
    with zipfile.ZipFile(zp) as zf:
        for cod, nome in POSTOS.items():
            df = pd.read_csv(io.BytesIO(zf.read(f"{cod}.txt")), sep=";", encoding="latin1")
            dias = [f"Dia{i}" for i in range(1, 32)]
            lg = df.melt(["Anos", "Meses"], dias, "d", "mm")
            lg["data"] = pd.to_datetime(
                dict(year=lg.Anos, month=lg.Meses, day=lg.d.str[3:].astype(int)),
                errors="coerce",
            )
            lg = lg.dropna(subset=["data"])
            s = lg.set_index("data").mm.sort_index()
            s = s.where(s < 800)  # 999 falha, 888 dia inexistente
            series[nome] = s
    return pd.DataFrame(series).loc["1974-01-01":"2026-12-26"]


# ---------------------------------------------------------------------------
# 1. Desabar ou alagar? (COPDC 2025 + Observatorio 2017-2026 + Funceme)
# ---------------------------------------------------------------------------
def analisar_ocorrencias(ch: pd.DataFrame) -> dict:
    # 1a. Portal CSV 2025 (CC BY)
    df_csv = pd.read_csv(DADOS_RAW / "copdc_2025.csv", encoding="utf-8")
    df_csv = df_csv.dropna(subset=["Ocorrências"])
    df_csv = df_csv[df_csv["Ocorrências"].str.strip() != ""]
    df_csv = df_csv.set_index("Ocorrências")
    for m in MESES_PT + ["Total"]:
        df_csv[m] = df_csv[m].astype(int)

    # Chuva mensal Funceme 2025 (media dos postos com dado no mes)
    ch25 = ch.loc["2025-01-01":"2025-12-31"]
    chuva_mes_25 = ch25.resample("MS").sum(min_count=20).mean(axis=1)
    chuva_max_dia_25 = ch25.resample("MS").max().max(axis=1)

    # 1b. Observatorio multi-ano (2017-2026) por tipo
    def extrair_mensal_orc(fname: str) -> tuple[pd.DataFrame, pd.DataFrame]:
        tbs = parse_html_tables(RAW_DIR / fname)
        # Table 1: Ano, Chamados, Ultimo registro
        t_ano = pd.DataFrame(tbs[1][1:], columns=tbs[1][0])
        t_ano["ano"] = t_ano["Ano"].astype(int)
        t_ano["chamados"] = t_ano["Chamados"].map(parse_pt_int)
        # Table 3: Mes (YYYY-MM), Chuva (mm), Chamados, Disponibilidade
        t_mes = pd.DataFrame(tbs[3][1:], columns=tbs[3][0])
        t_mes["ano"] = t_mes["Mês"].str[:4].astype(int)
        t_mes["mes"] = t_mes["Mês"].str[5:7].astype(int)
        t_mes["chamados"] = t_mes["Chamados"].map(parse_pt_int)
        t_mes["chuva_orc_mm"] = t_mes["Chuva (mm)"].map(parse_pt_float)
        return t_ano, t_mes

    ano_todas, mes_todas = extrair_mensal_orc("orc_analise_ocorr_todas.html")
    _, mes_alag = extrair_mensal_orc("orc_analise_ocorr_alagamento.html")
    _, mes_rdes = extrair_mensal_orc("orc_analise_ocorr_risco_desab.html")
    _, mes_des = extrair_mensal_orc("orc_analise_ocorr_desabamento.html")
    _, mes_inun = extrair_mensal_orc("orc_analise_ocorr_inundacao.html")

    # Anos completos na base do Observatorio (ultimo registro em dez >= 28/12)
    anos_completos = sorted(
        ano_todas[ano_todas["Último registro na base"].str.endswith("/12")
                  & (ano_todas["Último registro na base"].str[:2].astype(int) >= 28)]["ano"].tolist()
    )

    # Media mensal nos 8 anos completos por tipo
    def media_mensal_completos(df_m: pd.DataFrame) -> dict[int, float]:
        sub = df_m[df_m["ano"].isin(anos_completos)]
        return sub.groupby("mes")["chamados"].mean().to_dict()

    med_alag = media_mensal_completos(mes_alag)
    med_rdes = media_mensal_completos(mes_rdes)
    med_des = media_mensal_completos(mes_des)
    med_inun = media_mensal_completos(mes_inun)

    # Tipologias 2026 vs 2025 (Table 5 de todas)
    tbs_all = parse_html_tables(RAW_DIR / "orc_analise_ocorr_todas.html")
    t5 = pd.DataFrame(tbs_all[5][1:], columns=tbs_all[5][0])
    t5["c2026"] = t5["2026"].map(parse_pt_int)
    t5["c2025"] = t5["2025"].map(parse_pt_int)
    t5_map = t5.set_index("Tipologia")[["c2025", "c2026"]].to_dict("index")

    # Montar CSV publicavel (base 2025 CC BY + medias 8 anos Observatorio como referencia)
    rows_out = []
    for idx, (m_pt, m_ab) in enumerate(zip(MESES_PT, MESES_ABREV), start=1):
        rows_out.append({
            "mes_num": idx,
            "mes": m_ab,
            "chuva_funceme_2025_mm": round(float(chuva_mes_25.iloc[idx - 1]), 1),
            "chuva_max_dia_2025_mm": round(float(chuva_max_dia_25.iloc[idx - 1]), 1),
            "copdc_2025_total": int(df_csv.loc["Total", m_pt]),
            "copdc_2025_alagamento": int(df_csv.loc["Alagamento", m_pt]),
            "copdc_2025_risco_desabamento": int(df_csv.loc["R. Desabamento", m_pt]),
            "copdc_2025_desabamento": int(df_csv.loc["Desabamento", m_pt]),
            "copdc_2025_inundacao": int(df_csv.loc["Inundação", m_pt]),
            "orc_media8anos_alagamento": round(med_alag.get(idx, 0.0), 1),
            "orc_media8anos_risco_desabamento": round(med_rdes.get(idx, 0.0), 1),
            "orc_media8anos_desabamento": round(med_des.get(idx, 0.0), 1),
            "orc_media8anos_inundacao": round(med_inun.get(idx, 0.0), 1),
        })
    df_out = pd.DataFrame(rows_out)
    gravar_csv(df_out, "ocorrencias_chuva_mensal.csv")

    tot_25 = int(df_csv.loc["Total", "Total"])
    alag_25 = int(df_csv.loc["Alagamento", "Total"])
    alag_fev_25 = int(df_csv.loc["Alagamento", "Fevereiro"])
    rdes_25 = int(df_csv.loc["R. Desabamento", "Total"])
    des_25 = int(df_csv.loc["Desabamento", "Total"])
    des_conj_25 = rdes_25 + des_25
    des_conj_mar_25 = int(df_csv.loc["R. Desabamento", "Março"] + df_csv.loc["Desabamento", "Março"])
    rdes_jun_dez_25 = int(df_csv.loc["R. Desabamento", MESES_PT[5:]].sum())
    inun_abr_25 = int(df_csv.loc["Inundação", "Abril"])

    # Pico na media dos 8 anos completos
    pico_alag_8a = max(med_alag.items(), key=lambda kv: kv[1])
    pico_rdes_8a = max(med_rdes.items(), key=lambda kv: kv[1])
    pico_des_8a = max(med_des.items(), key=lambda kv: kv[1])
    pico_inun_8a = max(med_inun.items(), key=lambda kv: kv[1])

    # Ano a ano: o pico de alagamento veio antes, no mesmo mes ou depois do pico de risco de desabamento?
    # Anos com base parcial (2024 e 2026) aparecem, mas sem classificacao da ordem.
    picos = []
    for _, ra in ano_todas.sort_values("ano").iterrows():
        a = int(ra["ano"])
        sa = mes_alag[mes_alag["ano"] == a].set_index("mes")["chamados"].dropna()
        sr = mes_rdes[mes_rdes["ano"] == a].set_index("mes")["chamados"].dropna()
        for serie in (sa, sr):
            assert (serie == serie.max()).sum() == 1, f"{a}: empate no mes de pico"
        pa, pr = int(sa.idxmax()), int(sr.idxmax())
        completo = a in anos_completos
        picos.append({
            "ano": a,
            "base_completa": int(completo),
            "ultimo_registro": ra["Último registro na base"],
            "chamados_alagamento": int(sa.sum()),
            "mes_pico_alagamento": pa,
            "chamados_no_pico_alagamento": int(sa.max()),
            "chamados_risco_desabamento": int(sr.sum()),
            "mes_pico_risco_desabamento": pr,
            "chamados_no_pico_risco_desabamento": int(sr.max()),
            "pico_alagamento_veio": ("antes" if pa < pr else "mesmo mes" if pa == pr else "depois") if completo else None,
        })
    df_picos = pd.DataFrame(picos)
    gravar_csv(df_picos, "picos_chamados_por_ano.csv")
    ordem = df_picos["pico_alagamento_veio"].value_counts()

    return {
        "copdc_2025_total": tot_25,
        "copdc_2025_alagamento": alag_25,
        "copdc_2025_alagamento_fev": alag_fev_25,
        "copdc_2025_alagamento_fev_pct": round(100 * alag_fev_25 / alag_25, 1),
        "copdc_2025_risco_desabamento": rdes_25,
        "copdc_2025_desabamento": des_25,
        "copdc_2025_desab_conj": des_conj_25,
        "copdc_2025_desab_conj_pct": round(100 * des_conj_25 / tot_25, 1),
        "copdc_2025_desab_conj_mar": des_conj_mar_25,
        "copdc_2025_rdes_jun_dez": rdes_jun_dez_25,
        "copdc_2025_rdes_jun_dez_pct": round(100 * rdes_jun_dez_25 / rdes_25, 1),
        "copdc_2025_inundacao_abr": inun_abr_25,
        "chuva_fev_2025_mm": round(float(chuva_mes_25.iloc[1]), 1),
        "chuva_mar_2025_mm": round(float(chuva_mes_25.iloc[2]), 1),
        "orc_anos_total": len(ano_todas),
        "orc_anos_completos": anos_completos,
        "orc_anos_parciais": [
            {"ano": int(r["ano"]), "ultimo": r["Último registro na base"], "chamados": int(r["chamados"])}
            for _, r in ano_todas[~ano_todas["ano"].isin(anos_completos)].iterrows()
        ],
        "orc_2025_total": int(ano_todas.loc[ano_todas["ano"] == 2025, "chamados"].iloc[0]),
        "orc_2026_total": int(ano_todas.loc[ano_todas["ano"] == 2026, "chamados"].iloc[0]),
        "orc_tipologia_2025_2026": t5_map,
        "orc_pico_8anos": {
            "alagamento": {"mes": MESES_ABREV[pico_alag_8a[0] - 1], "media": round(pico_alag_8a[1], 1)},
            "risco_desabamento": {"mes": MESES_ABREV[pico_rdes_8a[0] - 1], "media": round(pico_rdes_8a[1], 1)},
            "desabamento": {"mes": MESES_ABREV[pico_des_8a[0] - 1], "media": round(pico_des_8a[1], 1)},
            "inundacao": {"mes": MESES_ABREV[pico_inun_8a[0] - 1], "media": round(pico_inun_8a[1], 1)},
        },
        "orc_picos_por_ano": picos,
        "orc_ordem_contagem": {k: int(ordem.get(k, 0)) for k in ("antes", "mesmo mes", "depois")},
        "copdc_2025_desab_conj_jan": int(df_csv.loc[["R. Desabamento", "Desabamento"], "Janeiro"].sum()),
        "copdc_2025_desab_conj_fev": int(df_csv.loc[["R. Desabamento", "Desabamento"], "Fevereiro"].sum()),
        "copdc_2025_alagamento_jan": int(df_csv.loc["Alagamento", "Janeiro"]),
    }


# ---------------------------------------------------------------------------
# 2. Limpeza de canais e resolucao do Conflito 1
# ---------------------------------------------------------------------------
def analisar_limpezas() -> dict:
    # 2a. CSV Portal 2025 (75 registros)
    df_p = pd.read_csv(DADOS_RAW / "limpezas_2025_sem_nomes.csv", encoding="utf-8")
    df_p["TRH_clean"] = df_p["TRH"].astype(str).str.strip().str.upper()
    df_p["TIPO_clean"] = df_p["TIPO DE LIMPEZA"].astype(str).str.strip().str.upper()
    df_p["SIT_clean"] = df_p["SITUAÇÃO"].astype(str).str.strip().str.upper()
    df_p["dt_ini"] = pd.to_datetime(df_p["INÍCIO"], errors="coerce")
    df_p["dt_fim"] = pd.to_datetime(df_p["TÉRMINO"], errors="coerce")

    erro_data_fim = df_p[df_p["dt_fim"] < df_p["dt_ini"]]
    canais_p = df_p[df_p["TRH_clean"] == "CANAL"]
    canais_ini_antes_fev = int((canais_p["dt_ini"] < "2025-02-01").sum())
    canais_fim_antes_fev = int(
        ((canais_p["dt_fim"] < "2025-02-01") & (canais_p["dt_fim"] >= canais_p["dt_ini"])).sum()
    )
    canais_ini_fev_mai = int(((canais_p["dt_ini"] >= "2025-02-01") & (canais_p["dt_ini"] <= "2025-05-31")).sum())
    canais_ini_pos_mai = int((canais_p["dt_ini"] > "2025-05-31").sum())

    # 2b. Observatorio (2024, 2025, 2026)
    def extrair_orc_rh(fname: str) -> dict:
        raw = (RAW_DIR / fname).read_text("utf-8", errors="ignore")
        txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"(?is)<script.*?</script>", " ", raw)))
        tbs = parse_html_tables(RAW_DIR / fname)
        # Tabela 0: Conclusoes mes a mes (Mes, ano_atual, ano_anterior)
        t0 = tbs[0]
        mensal = {}
        for row in t0[1:]:
            if len(row) >= 3 and row[0] in MESES_ABREV:
                mensal[row[0]] = (parse_pt_int(row[1]), parse_pt_int(row[2]))
        # Forma de execucao
        m_man = re.search(r"Manual\s+(\d+)\s+\(([\d,]+)%\)", txt)
        m_mec = re.search(r"Mecanizada\s+(\d+)\s+\(([\d,]+)%\)", txt)
        m_hib = re.search(r"Híbrida\s+(\d+)\s+\(([\d,]+)%\)", txt)
        m_cob = re.search(r"([\d,]+)\s*%\s+da rede ativa com conclusão registrada\s+(\d+)\s+de\s+(\d+)", txt)
        m_sit = {
            k: int(m.group(1))
            for k, pat in [
                ("em_dia", r"Em dia\s+(\d+)"),
                ("em_andamento", r"Em andamento\s+(\d+)"),
                ("planejada", r"Planejada\s+(\d+)"),
                ("prazo_vencido", r"Prazo vencido\s+(\d+)"),
                ("sem_conclusao", r"Sem conclusão registrada\s+(\d+)"),
                ("sem_periodicidade", r"Sem periodicidade\s+(\d+)"),
            ]
            if (m := re.search(pat, txt))
        }
        return {
            "header": t0[0],
            "mensal": mensal,
            "manual": int(m_man.group(1)) if m_man else None,
            "mecanizada": int(m_mec.group(1)) if m_mec else None,
            "hibrida": int(m_hib.group(1)) if m_hib else None,
            "cobertura_pct": parse_pt_float(m_cob.group(1)) if m_cob else None,
            "atendidos": int(m_cob.group(2)) if m_cob else None,
            "total_rede": int(m_cob.group(3)) if m_cob else None,
            "situacao_atual": m_sit,
        }

    rh26 = extrair_orc_rh("orc_rh_2026.html")
    rh25 = extrair_orc_rh("orc_rh_2025.html")
    rh24 = extrair_orc_rh("orc_rh_2024.html")

    # Montar CSV mensal comparativo 2024 / 2025 / 2026 (Observatorio) + 2025 inicios/conclusoes portal
    # Depois do ultimo registro do portal nao ha informacao: a celula fica vazia, nao zero.
    mes_fim_portal = int(df_p["dt_ini"].max().month)
    rows = []
    for idx, m_ab in enumerate(MESES_ABREV, start=1):
        c26, c25_eq = rh26["mensal"][m_ab]
        c25_full, c24_full = rh25["mensal"][m_ab]
        p_ini = int((df_p["dt_ini"].dt.year == 2025).mul(df_p["dt_ini"].dt.month == idx).sum())
        p_fim = int(
            ((df_p["dt_fim"].dt.year == 2025) & (df_p["dt_fim"].dt.month == idx)
             & (df_p["SIT_clean"] == "CONCLUÍDA")).sum()
        )
        rows.append({
            "mes_num": idx,
            "mes": m_ab,
            "orc_2024_conclusoes": c24_full,
            "orc_2025_conclusoes_ano": c25_full,
            "orc_2025_conclusoes_ate_29dez": c25_eq,
            "orc_2026_conclusoes_ate_29dez": c26,
            "portal_2025_inicios": p_ini if idx <= mes_fim_portal else None,
            "portal_2025_concluidas_fim": p_fim if idx <= mes_fim_portal else None,
        })
    df_limp = pd.DataFrame(rows)
    gravar_csv(df_limp, "limpeza_canais_comparativo.csv", ["portal_2025_inicios", "portal_2025_concluidas_fim"])

    # Ano a ano: a serie inteira, com o que ajuda e o que contraria a frase
    def linha_ano(ano: int, mensal: list[int], cob: dict | None, nota: str) -> dict:
        def soma(i: int, f: int) -> int:
            return sum(mensal[i - 1:f])
        return {
            "ano": ano, "conclusoes": soma(1, 12), "conclusoes_jan": soma(1, 1), "conclusoes_fev_mai": soma(2, 5),
            "conclusoes_mai_set": soma(5, 9), "conclusoes_out_dez": soma(10, 12),
            "locais_com_conclusao": cob["atendidos"] if cob else None,
            "locais_cadastrados": cob["total_rede"] if cob else None,
            "pct_locais_com_conclusao": cob["cobertura_pct"] if cob else None, "nota": nota,
        }

    col = lambda rh, i: [rh["mensal"][m][i] for m in MESES_ABREV]
    df_ano = pd.DataFrame([
        linha_ano(2023, col(rh24, 1), None, "painel mostra zero em todos os meses; pode ser falta de registro"),
        linha_ano(2024, col(rh24, 0), rh24, "ano inteiro"),
        linha_ano(2025, col(rh25, 0), rh25, "ano inteiro"),
        linha_ano(2026, col(rh26, 0), rh26, "ate 29/12/2026"),
    ])
    gravar_csv(df_ano, "limpeza_por_ano.csv", ["locais_com_conclusao", "locais_cadastrados"])
    pd.DataFrame([{"situacao": k, "locais": v} for k, v in rh26["situacao_atual"].items()]).to_csv(
        CHUVA_DIR / "situacao_canais_lagoas.csv", index=False, lineterminator="\n")

    tot26 = int(df_limp["orc_2026_conclusoes_ate_29dez"].sum())
    tot25_eq = int(df_limp["orc_2025_conclusoes_ate_29dez"].sum())
    tot25_full = int(df_limp["orc_2025_conclusoes_ano"].sum())
    tot24_full = int(df_limp["orc_2024_conclusoes"].sum())
    var_26_25_pct = round(100 * (tot26 - tot25_eq) / tot25_eq, 1)
    out_dez_25 = int(df_limp[df_limp["mes_num"].isin([10, 11, 12])]["orc_2025_conclusoes_ate_29dez"].sum())
    out_dez_26 = int(df_limp[df_limp["mes_num"].isin([10, 11, 12])]["orc_2026_conclusoes_ate_29dez"].sum())
    jan_25 = int(df_limp.loc[df_limp["mes_num"] == 1, "orc_2025_conclusoes_ano"].iloc[0])
    jan_fev_25 = int(df_limp[df_limp["mes_num"].isin([1, 2])]["orc_2025_conclusoes_ano"].sum())

    return {
        "portal_total": len(df_p),
        "portal_por_trh": df_p["TRH_clean"].value_counts().to_dict(),
        "portal_por_tipo": df_p["TIPO_clean"].value_counts().to_dict(),
        "portal_por_situacao": df_p["SIT_clean"].value_counts().to_dict(),
        "portal_ultima_data_ini": str(df_p["dt_ini"].max().date()),
        "portal_erro_data_fim_antes_ini": len(erro_data_fim),
        "portal_canais_total": len(canais_p),
        "portal_canais_ini_antes_fev": canais_ini_antes_fev,
        "portal_canais_fim_antes_fev": canais_fim_antes_fev,
        "portal_canais_ini_fev_mai": canais_ini_fev_mai,
        "portal_canais_ini_pos_mai": canais_ini_pos_mai,
        "orc_2024_total": tot24_full,
        "orc_2025_total_ano": tot25_full,
        "orc_2025_ate_29dez": tot25_eq,
        "orc_2026_ate_29dez": tot26,
        "orc_var_2026_vs_2025_pct": var_26_25_pct,
        "orc_2025_execucao": {"manual": rh25["manual"], "mecanizada": rh25["mecanizada"], "hibrida": rh25["hibrida"]},
        "orc_2026_execucao": {"manual": rh26["manual"], "mecanizada": rh26["mecanizada"], "hibrida": rh26["hibrida"]},
        "orc_2025_cobertura": {"pct": rh25["cobertura_pct"], "atendidos": rh25["atendidos"], "total": rh25["total_rede"]},
        "orc_2026_cobertura": {"pct": rh26["cobertura_pct"], "atendidos": rh26["atendidos"], "total": rh26["total_rede"]},
        "orc_situacao_atual_29dez26": rh26["situacao_atual"],
        "orc_out_dez_2025": out_dez_25,
        "orc_out_dez_2026": out_dez_26,
        "orc_por_ano": {str(x["ano"]): {k: (None if pd.isna(v) else v) for k, v in x.items()} for x in df_ano.to_dict("records")},
        "orc_alta_2025_vs_2024_pct": round(100 * (tot25_full - tot24_full) / tot24_full, 1),
        "orc_jan_2025": jan_25,
        "orc_jan_fev_2025": jan_fev_25,
    }


# ---------------------------------------------------------------------------
# 3. Chuva forte em ano seco com numero de postos constante
# ---------------------------------------------------------------------------
def analisar_chuva_extrema(ch: pd.DataFrame) -> dict:
    q_mask = ch.index.month.isin([2, 3, 4, 5])
    ch_q = ch[q_mask]

    # Quadra valida por posto (>= 115 dias validos em fev-mai)
    q_cnt = ch_q.groupby(ch_q.index.year).count()
    q_sum = ch_q.groupby(ch_q.index.year).sum().where(q_cnt >= 115)

    # Classificacao cidade (igual Sprint 3: media dos postos validos; tercis 1991-2020)
    cid = q_sum.mean(axis=1)
    base = cid.loc[1991:2020]
    t1, t2 = np.percentile(base, [100 / 3, 200 / 3])
    classe = pd.Series(
        np.where(cid <= t1, "seca", np.where(cid <= t2, "normal", "chuvosa")),
        index=cid.index,
    )

    # 3a. Conferencia exata da frase do Report 009 (rede variavel, 1 a 5 postos, 1974-2026)
    secas_all = sorted(classe[(classe == "seca") & cid.notna()].index.tolist())
    max_dia_q_any = ch_q.groupby(ch_q.index.year).max().max(axis=1)
    secas_100_any = [int(a) for a in secas_all if max_dia_q_any.loc[a] >= 100]
    secas_50_any = [int(a) for a in secas_all if max_dia_q_any.loc[a] >= 50]

    # 3b. Por posto individual (1 posto constante) e no painel balanceado de 3 postos fixos
    # Checar disponibilidade de cada posto
    postos_3 = ["PICI", "CASTELAO", "AGUA FRIA"]
    anos_3p = sorted(q_sum[postos_3].dropna().index.tolist())

    rows = []
    for ano in range(1974, 2027):
        if pd.isna(cid.get(ano)):
            continue
        sub_q = ch_q[ch_q.index.year == ano]
        sub_y = ch[ch.index.year == ano]
        row = {
            "ano": ano,
            "classe_quadra": classe.loc[ano],
            "quadra_mm_media": round(float(cid.loc[ano]) + 1e-9, 1),  # meio (989,15) sobe, sem depender do ultimo bit
            "n_postos_validos": int(q_sum.loc[ano].notna().sum()),
            "painel_3postos_completo": int(ano in anos_3p),
            "max_dia_quadra_qualquer_posto_mm": round(float(sub_q.max().max()), 1),
        }
        for p in ["PICI", "CASTELAO", "AGUA FRIA", "MESSEJANA", "FUNCEME"]:
            ok = pd.notna(q_sum.loc[ano, p])
            col_k = p.lower().replace(" ", "_")
            row[f"dias50_quadra_{col_k}"] = int((sub_q[p] >= 50).sum()) if ok else None
            row[f"dias100_quadra_{col_k}"] = int((sub_q[p] >= 100).sum()) if ok else None
            row[f"dias50_ano_{col_k}"] = int((sub_y[p] >= 50).sum()) if sub_y[p].count() >= 300 else None
            row[f"max_dia_quadra_{col_k}_mm"] = round(float(sub_q[p].max()), 1) if ok else None
        # No painel fixo de 3 postos (uniao dos 3 ou media por posto)
        if ano in anos_3p:
            mx3 = sub_q[postos_3].max(axis=1)
            row["dias50_quadra_algum_3postos"] = int((mx3 >= 50).sum())
            row["dias100_quadra_algum_3postos"] = int((mx3 >= 100).sum())
            row["media_dias50_quadra_3postos"] = round(float((sub_q[postos_3] >= 50).sum().mean()), 2)
        else:
            row["dias50_quadra_algum_3postos"] = None
            row["dias100_quadra_algum_3postos"] = None
            row["media_dias50_quadra_3postos"] = None
        rows.append(row)

    df_ext = pd.DataFrame(rows)
    gravar_csv(df_ext, "chuva_extrema_postos_constantes.csv")

    # Resumos com numero de postos constante
    resumo_postos = {}
    for p in ["PICI", "CASTELAO", "AGUA FRIA", "MESSEJANA"]:
        col_k = p.lower().replace(" ", "_")
        sub = df_ext.dropna(subset=[f"dias50_quadra_{col_k}"])
        sec = sub[sub["classe_quadra"] == "seca"]
        resumo_postos[p] = {
            "anos_validos": int(len(sub)),
            "periodo": f"{int(sub['ano'].min())}-{int(sub['ano'].max())}",
            "secas_validas": int(len(sec)),
            "secas_com_50mm": int((sec[f"dias50_quadra_{col_k}"] >= 1).sum()),
            "secas_com_100mm": int((sec[f"dias100_quadra_{col_k}"] >= 1).sum()),
            "media_dias50_secas": round(float(sec[f"dias50_quadra_{col_k}"].mean()), 2) if len(sec) else None,
            "media_dias50_todos": round(float(sub[f"dias50_quadra_{col_k}"].mean()), 2),
        }

    sub3 = df_ext[df_ext["painel_3postos_completo"] == 1]
    sec3 = sub3[sub3["classe_quadra"] == "seca"]
    nsec3 = sub3[sub3["classe_quadra"] != "seca"]

    # Cada quadra seca do painel fixo, inclusive as que nao chegaram a 100 mm
    df_sec = pd.DataFrame([{
        "ano": int(x["ano"]),
        "quadra_mm_media": x["quadra_mm_media"],
        "max_dia_pici_mm": x["max_dia_quadra_pici_mm"],
        "max_dia_castelao_mm": x["max_dia_quadra_castelao_mm"],
        "max_dia_agua_fria_mm": x["max_dia_quadra_agua_fria_mm"],
        "max_dia_algum_posto_mm": max(x[f"max_dia_quadra_{k}_mm"] for k in ("pici", "castelao", "agua_fria")),
        "teve_dia_50mm": int(x["dias50_quadra_algum_3postos"] >= 1),
        "teve_dia_100mm": int(x["dias100_quadra_algum_3postos"] >= 1),
    } for x in sec3.to_dict("records")])
    gravar_csv(df_sec, "chuva_forte_quadras_secas.csv")

    return {
        "limites_tercis_1991_2020_mm": [round(float(t1), 1), round(float(t2), 1)],
        "rede_variavel_1974_2026": {
            "total_secas": len(secas_all),
            "secas_com_100mm": len(secas_100_any),
            "anos_secas_100mm": secas_100_any,
            "secas_com_50mm": len(secas_50_any),
        },
        "por_posto_constante": resumo_postos,
        "painel_3postos_constante": {
            "postos": postos_3,
            "anos_validos": int(len(sub3)),
            "periodo": f"{int(sub3['ano'].min())}-{int(sub3['ano'].max())}",
            "secas_validas": int(len(sec3)),
            "secas_com_50mm_algum": int((sec3["dias50_quadra_algum_3postos"] >= 1).sum()),
            "secas_com_100mm_algum": int((sec3["dias100_quadra_algum_3postos"] >= 1).sum()),
            "media_dias50_por_posto_secas": round(float(sec3["media_dias50_quadra_3postos"].mean()), 2),
            "media_dias50_por_posto_todos": round(float(sub3["media_dias50_quadra_3postos"].mean()), 2),
            "nao_secas_validas": int(len(nsec3)),
            "nao_secas_com_100mm_algum": int((nsec3["dias100_quadra_algum_3postos"] >= 1).sum()),
            "secas_sem_100mm": [int(a) for a in df_sec.loc[df_sec["teve_dia_100mm"] == 0, "ano"]],
        },
    }


# ---------------------------------------------------------------------------
# 4. Rua sem bueiro (Censo 2022 setores: total, quintis de renda e favelas)
# ---------------------------------------------------------------------------
def analisar_bueiros() -> dict:
    def ler_zip_fortaleza(zpath: Path, sep: str = ";") -> pd.DataFrame:
        with zipfile.ZipFile(zpath) as zf:
            cname = [n for n in zf.namelist() if n.endswith(".csv")][0]
            with zf.open(cname) as f:
                # Filtrar linhas que comecam com 2304400 (CD_SETOR de Fortaleza)
                raw_lines = []
                hdr = f.readline().decode("utf-8-sig", errors="ignore")
                raw_lines.append(hdr)
                for line in f:
                    s = line.decode("utf-8", errors="ignore")
                    if s.startswith("2304400") or s.startswith('"2304400'):
                        raw_lines.append(s)
        df = pd.read_csv(io.StringIO("".join(raw_lines)), sep=sep, dtype=str)
        # Normalizar coluna de setor
        for c in df.columns:
            if c.lower() == "cd_setor":
                df = df.rename(columns={c: "CD_SETOR"})
        df["CD_SETOR"] = df["CD_SETOR"].str.strip().str.strip('"')
        return df

    df_ent = ler_zip_fortaleza(S3_GRADE_RAW / "Agregados_por_setores_entorno_moradores_BR.zip")
    df_bas = ler_zip_fortaleza(S3_GRADE_RAW / "Agregados_por_setores_basico_BR_20260520.zip")
    df_ren = ler_zip_fortaleza(S3_GRADE_RAW / "Agregados_por_setores_renda_responsavel_BR_20260508_csv.zip")

    def to_num(s: pd.Series) -> pd.Series:
        return pd.to_numeric(s.str.replace(",", ".", regex=False).replace({"X": np.nan, "..": np.nan, "-": np.nan, "": np.nan}), errors="coerce")

    df_ent["bueiro_sim"] = to_num(df_ent["V05209"])
    df_ent["bueiro_nao"] = to_num(df_ent["V05210"])
    df_ent["bueiro_nd"] = to_num(df_ent["V05211"])
    df_ent["pop_entorno"] = df_ent["bueiro_sim"] + df_ent["bueiro_nao"] + df_ent["bueiro_nd"]

    # "X" na fonte: sem numero publicado. Fica vazio e fora das somas.
    df_ren["renda_media_resp"] = to_num(df_ren["V06004"])

    # Juntar
    m = df_ent[["CD_SETOR", "bueiro_sim", "bueiro_nao", "bueiro_nd", "pop_entorno"]].merge(
        df_bas[["CD_SETOR", "CD_FCU", "NM_FCU", "NM_BAIRRO"]], on="CD_SETOR", how="left"
    ).merge(
        df_ren[["CD_SETOR", "renda_media_resp"]], on="CD_SETOR", how="left"
    )

    m["eh_favela"] = m["CD_FCU"].notna() & (m["CD_FCU"].str.strip() != "") & (m["CD_FCU"].str.strip() != ".")

    # Conferir contra API SIDRA 6591
    sidra = json.loads((RAW_DIR / "ibge_sidra_6591_fortaleza.json").read_text("utf-8"))
    sidra_tot = {}
    for var in sidra:
        if var.get("unidade") == "Pessoas":
            for r in var["resultados"]:
                cat_name = list(r["classificacoes"][2]["categoria"].values())[0]
                sidra_tot[cat_name] = int(list(r["series"][0]["serie"].values())[0])

    # Quintis de renda ponderados pela populacao do entorno (entre setores com renda informada)
    com_renda = m.dropna(subset=["renda_media_resp"]).sort_values(["renda_media_resp", "CD_SETOR"]).copy()
    cum_pop = com_renda["pop_entorno"].cumsum() / com_renda["pop_entorno"].sum()
    com_renda["quintil_renda"] = pd.cut(
        cum_pop, bins=[0, 0.2, 0.4, 0.6, 0.8, 1.00001],
        labels=["Q1_menor_renda", "Q2", "Q3", "Q4", "Q5_maior_renda"],
        include_lowest=True,
    )

    rows = []
    # Total
    tot_pop = int(round(m["pop_entorno"].sum()))
    tot_nao = int(round(m["bueiro_nao"].sum()))
    tot_sim = int(round(m["bueiro_sim"].sum()))
    tot_nd = int(round(m["bueiro_nd"].sum()))
    rows.append({
        "recorte": "total",
        "grupo": "Fortaleza (total entorno)",
        "setores": int(len(m)),
        "moradores_entorno": tot_pop,
        "sem_bueiro": tot_nao,
        "com_bueiro": tot_sim,
        "nao_declarado": tot_nd,
        "pct_sem_bueiro": round(100 * tot_nao / tot_pop, 2),
        "renda_media_ponderada_rs": round(float(np.average(com_renda["renda_media_resp"], weights=com_renda["pop_entorno"])), 2),
    })

    # Favelas vs Fora
    for flag, label in [(True, "Favelas e Comunidades Urbanas"), (False, "Fora de Favelas e Comunidades Urbanas")]:
        sub = m[m["eh_favela"] == flag]
        p_tot = int(round(sub["pop_entorno"].sum()))
        p_nao = int(round(sub["bueiro_nao"].sum()))
        p_sim = int(round(sub["bueiro_sim"].sum()))
        p_nd = int(round(sub["bueiro_nd"].sum()))
        sub_r = sub.dropna(subset=["renda_media_resp"])
        rmed = float(np.average(sub_r["renda_media_resp"], weights=sub_r["pop_entorno"])) if len(sub_r) else None
        rows.append({
            "recorte": "favela",
            "grupo": label,
            "setores": int(len(sub)),
            "moradores_entorno": p_tot,
            "sem_bueiro": p_nao,
            "com_bueiro": p_sim,
            "nao_declarado": p_nd,
            "pct_sem_bueiro": round(100 * p_nao / p_tot, 2),
            "renda_media_ponderada_rs": round(rmed, 2) if rmed is not None else None,
        })

    # Quintis de renda
    for q in ["Q1_menor_renda", "Q2", "Q3", "Q4", "Q5_maior_renda"]:
        sub = com_renda[com_renda["quintil_renda"] == q]
        p_tot = int(round(sub["pop_entorno"].sum()))
        p_nao = int(round(sub["bueiro_nao"].sum()))
        p_sim = int(round(sub["bueiro_sim"].sum()))
        p_nd = int(round(sub["bueiro_nd"].sum()))
        rmed = float(np.average(sub["renda_media_resp"], weights=sub["pop_entorno"]))
        rows.append({
            "recorte": "quintil_renda",
            "grupo": q,
            "setores": int(len(sub)),
            "moradores_entorno": p_tot,
            "sem_bueiro": p_nao,
            "com_bueiro": p_sim,
            "nao_declarado": p_nd,
            "pct_sem_bueiro": round(100 * p_nao / p_tot, 2),
            "renda_media_ponderada_rs": round(rmed, 2),
        })

    # Setores em que o IBGE publica "X": entram na tabela sem numero
    sem_renda = m[m["renda_media_resp"].isna()]
    assert sem_renda["pop_entorno"].isna().all(), "setor sem renda com numero de entorno"
    rows.append({"recorte": "quintil_renda", "grupo": "Setores com X na fonte (sem numero publicado)",
                 "setores": int(len(sem_renda))})

    df_b = pd.DataFrame(rows)
    gravar_csv(df_b, "bueiro_renda_favela.csv", ["moradores_entorno", "sem_bueiro", "com_bueiro", "nao_declarado"])

    idx_r = df_b.set_index("grupo")
    return {
        "setores_total": int(len(m)),
        "moradores_entorno_setores": tot_pop,
        "sem_bueiro_setores": tot_nao,
        "pct_sem_bueiro_setores": round(100 * tot_nao / tot_pop, 2),
        "sidra_6591_conferencia": sidra_tot,
        "dif_setores_vs_sidra_sem_bueiro": tot_nao - sidra_tot.get("Existência de bueiro / boca de lobo - Não existe", 0),
        "favela_pct_sem_bueiro": float(idx_r.loc["Favelas e Comunidades Urbanas", "pct_sem_bueiro"]),
        "favela_moradores": int(idx_r.loc["Favelas e Comunidades Urbanas", "moradores_entorno"]),
        "favela_sem_bueiro": int(idx_r.loc["Favelas e Comunidades Urbanas", "sem_bueiro"]),
        "fora_favela_pct_sem_bueiro": float(idx_r.loc["Fora de Favelas e Comunidades Urbanas", "pct_sem_bueiro"]),
        "q1_pct_sem_bueiro": float(idx_r.loc["Q1_menor_renda", "pct_sem_bueiro"]),
        "q5_pct_sem_bueiro": float(idx_r.loc["Q5_maior_renda", "pct_sem_bueiro"]),
        "pct_por_quinto": {q: float(idx_r.loc[q, "pct_sem_bueiro"]) for q in idx_r.index if q.startswith("Q")},
        "setores_com_x_na_fonte": int(len(sem_renda)),
    }


# ---------------------------------------------------------------------------
# 5. Erro do Report 009 e Conflito 2 (ALAGADOS_2023 IDE-SEFIN + ZEIS 2019)
# ---------------------------------------------------------------------------
def analisar_erro_009() -> dict:
    lag = json.loads((RAW_DIR / "fm_lagamar_alagamento.geojson").read_text("utf-8"))
    pir = json.loads((RAW_DIR / "fm_pirambu_alagamento.geojson").read_text("utf-8"))
    sef_page = (RAW_DIR / "sefin_alagados_2023_page.html").read_text("utf-8", errors="ignore")
    sef_samp = json.loads((RAW_DIR / "sefin_alagados_2023_sample.json").read_text("utf-8"))
    tag_hidro = "menu_Aerolevantamento_2023_Hidrografia" in sef_page
    classes = sorted({ft["properties"].get("CLASSE") for ft in sef_samp.get("features", [])})
    orc = (RAW_DIR / "orc_analise_ocorr_alagamento.html").read_text("utf-8", errors="ignore")
    m_loc = re.search(r"Histórico com localização válida para o mapa</dt><dd>([\d.]+) / ([\d.]+)", orc)
    sem_desc = sum(ft["properties"].get("descricao") == "sem informação" for ft in pir["features"])
    localizados, historico = (parse_pt_int(g) for g in m_loc.groups())
    pd.DataFrame([
        {"mapa": "Pirambu (Fortaleza em Mapas)", "periodo": "2019", "marcacoes": len(pir["features"]), "sem_descricao": sem_desc, "total_na_base": None},
        {"mapa": "Lagamar (Fortaleza em Mapas)", "periodo": "2019", "marcacoes": len(lag["features"]), "sem_descricao": None, "total_na_base": None},
        {"mapa": "Chamados de alagamento (Observatorio)", "periodo": "2017-2026", "marcacoes": localizados, "sem_descricao": None, "total_na_base": historico},
    ]).astype({"sem_descricao": "Int64", "total_na_base": "Int64"}).to_csv(
        CHUVA_DIR / "mapas_alagamento_abertos.csv", index=False, lineterminator="\n")
    return {
        "pirambu_sem_descricao": sem_desc,
        "observatorio_alagamento_localizados": localizados,
        "observatorio_alagamento_total": historico,
        "sefin_amostra_feicoes": len(sef_samp.get("features", [])),
        "lagamar_features": len(lag.get("features", [])),
        "lagamar_ano": lag["features"][0]["properties"].get("ano_ref") if lag.get("features") else None,
        "pirambu_features": len(pir.get("features", [])),
        "pirambu_ano": pir["features"][0]["properties"].get("ano_ref") if pir.get("features") else None,
        "sefin_alagados_tag_hidrografia": tag_hidro,
        "sefin_alagados_sample_classes": classes,
    }


# ---------------------------------------------------------------------------
# 6. Esgoto que passa na porta e nao esta ligado (SINISA 2023)
# ---------------------------------------------------------------------------
def analisar_esgoto_sinisa() -> dict:
    zp = RAW_DIR / "sinisa_esgoto_2023.zip"
    with zipfile.ZipFile(zp) as zf:
        fn_gt = [n for n in zf.namelist() if "Gestao Tecnica Esgoto_Base Municipal" in n][0]

        # Gestao tecnica
        wb = openpyxl.load_workbook(io.BytesIO(zf.read(fn_gt)), read_only=True, data_only=True)
        ws = wb[wb.sheetnames[0]]
        h_code = None
        caps = []
        for idx, row in enumerate(ws.iter_rows(values_only=True)):
            if idx < 15 and str(row[0] or "").strip().lower() == "cod_ibge":
                h_code = list(row)
            if h_code and len(row) > 20 and str(row[4] or "").strip() == "Sim":
                d = dict(zip(h_code, row))
                at = d.get("GTE0006")
                ina = d.get("GTE0010")
                fac = d.get("GTE0014")
                fac_trat = d.get("GTE0015")
                lig_at = d.get("GTE0003")
                lig_in = d.get("GTE0004")
                lig_fac = d.get("GTE0005")
                vol_col = d.get("GTE1002")
                vol_trat = d.get("GTE1014")
                # Campo vazio na fonte continua vazio. So ha total quando as tres parcelas foram informadas.
                at, ina, fac, fac_trat, lig_at, lig_in, lig_fac, vol_col, vol_trat = map(
                    num_ou_vazio, (at, ina, fac, fac_trat, lig_at, lig_in, lig_fac, vol_col, vol_trat))
                total = at + ina + fac if None not in (at, ina, fac) else None
                at_fac = at + fac if None not in (at, fac) else None
                caps.append({
                    "cod_ibge": str(d.get("cod_IBGE")),
                    "municipio": d.get("Município"),
                    "uf": d.get("UF"),
                    "prestador": d.get("CAD0006"),
                    "economias_ativas": at,
                    "economias_inativas": ina,
                    "economias_factiveis": fac,
                    "economias_factiveis_com_tratamento": fac_trat,
                    "economias_rede_disponivel_total": total,
                    "pct_factiveis_sobre_disponivel": round(100 * fac / total, 2) if total else None,
                    "pct_factiveis_sobre_ativas_mais_factiveis": round(100 * fac / at_fac, 2) if at_fac else None,
                    "ligacoes_ativas": lig_at,
                    "ligacoes_inativas": lig_in,
                    "conexoes_factiveis": lig_fac,
                    "volume_coletado_mil_m3": round(float(vol_col), 2) if vol_col is not None else None,
                    "volume_tratado_mil_m3": round(float(vol_trat), 2) if vol_trat is not None else None,
                })
        wb.close()

    df_cap = pd.DataFrame(caps).sort_values(["economias_factiveis", "economias_ativas"], ascending=False, na_position="last")
    # A licenca do SINISA (CC BY-ND) nao deixa publicar recorte da base: a tabela fica em raw/, fora do git
    gravar_csv(df_cap, "esgoto_factiveis_capitais.csv", [
        "economias_ativas", "economias_inativas", "economias_factiveis", "economias_factiveis_com_tratamento",
        "economias_rede_disponivel_total", "ligacoes_ativas", "ligacoes_inativas", "conexoes_factiveis"], RAW_DIR)

    # Conferir glossario PDF
    reader = PdfReader(RAW_DIR / "sinisa_esgoto_glossario.pdf")
    # Le so ate a pagina do verbete e a seguinte: extrair o PDF inteiro leva 17 s
    gloss_txt, faltam = "", None
    for pg in reader.pages:
        gloss_txt += (pg.extract_text() or "") + "\n"
        if faltam is None and "GTE0014" in gloss_txt:
            faltam = 1
        elif faltam is not None:
            break
    sem_snis = "Não há correspondência no SNIS" in gloss_txt[gloss_txt.find("GTE0014"):gloss_txt.find("GTE0014") + 600]

    for_row = df_cap[df_cap["cod_ibge"] == "2304400"].iloc[0].to_dict()
    cap_com_fac = df_cap[df_cap["economias_factiveis"] > 0]
    rank_abs = int((cap_com_fac["economias_factiveis"] > for_row["economias_factiveis"]).sum()) + 1
    # Ativas + factiveis: unica proporcao possivel para as 14, porque Manaus nao informou inativas
    pct = "pct_factiveis_sobre_ativas_mais_factiveis"
    assert cap_com_fac[pct].notna().all()
    rank_pct = int((cap_com_fac[pct] > for_row[pct]).sum()) + 1

    return {
        # So os numeros citados na ficha e no report
        "fortaleza": {k: for_row[k] for k in (
            "economias_factiveis", "economias_factiveis_com_tratamento", "economias_rede_disponivel_total",
            "pct_factiveis_sobre_disponivel", "pct_factiveis_sobre_ativas_mais_factiveis", "conexoes_factiveis")},
        "capitais_total": int(len(df_cap)),
        "capitais_com_factiveis_preenchido_gt0": int(len(cap_com_fac)),
        "capitais_factiveis_zero": int((df_cap["economias_factiveis"] == 0).sum()),
        "capitais_factiveis_vazio": int(df_cap["economias_factiveis"].isna().sum()),
        "fortaleza_rank_abs_entre_preenchidas": rank_abs,
        "fortaleza_rank_pct_entre_preenchidas": rank_pct,
        "gte0014_sem_correspondencia_snis": sem_snis,
    }


def main() -> None:
    ch = carregar_funceme()
    # Blocos independentes, cada um grava os proprios CSVs
    with ThreadPoolExecutor(max_workers=4) as ex:
        partes = {
            "1_ocorrencias": ex.submit(analisar_ocorrencias, ch),
            "2_limpezas": ex.submit(analisar_limpezas),
            "3_chuva_extrema": ex.submit(analisar_chuva_extrema, ch),
            "4_bueiros": ex.submit(analisar_bueiros),
            "5_erro_009": ex.submit(analisar_erro_009),
            "6_esgoto_sinisa": ex.submit(analisar_esgoto_sinisa),
        }
        resumo = {k: f.result() for k, f in partes.items()}
    texto = json.dumps(resumo, ensure_ascii=False, indent=2, allow_nan=False, default=lambda o: o.item())
    (CHUVA_DIR / "resumo_analise.json").write_text(texto + "\n", encoding="utf-8", newline="\n")
    print("OK: CSVs e resumo_analise.json gerados. Rode 03_textos.py para as frases.")


if __name__ == "__main__":
    main()

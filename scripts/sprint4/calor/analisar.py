# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""
Sprint 4 — Frente calor (Capitulo 1): calculo de indicadores, CSVs agregados e fichas.json.

Todos os numeros de fichas.json sao calculados a partir dos brutos em data/sprint4/calor/raw/
(e dos brutos de vento SBFZ/ERA5 da Sprint 3 para o teste curto de vento).
"""
from __future__ import annotations

import csv
import json
import statistics
from collections import defaultdict
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = REPO_ROOT / "data" / "sprint4" / "calor"
RAW_DIR = DATA_DIR / "raw"
REPORT = REPO_ROOT / "reports" / "sprint4" / "calor.md"

CAPITAIS_IDS = {
    "1100205", "1200401", "1302603", "1400100", "1501402", "1600303", "1721000",
    "2111300", "2211001", "2304400", "2408102", "2507507", "2611606", "2704302",
    "2800308", "2927408", "3106200", "3205309", "3304557", "3550308", "4106902",
    "4205407", "4314902", "5002704", "5103403", "5208707", "5300108",
}


def to_int(val: str | None) -> int:
    if val in (None, "", "-", "..", "..."):
        return 0
    return int(float(val))


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def fmt_pt(x: float | Decimal, dec: int = 1) -> str:
    return f"{x:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_int(n: int) -> str:
    return f"{n:,d}".replace(",", ".")


# ---------------------------------------------------------------------------
# 1. Salas de aula (INEP Censo Escolar 2024 e 2025 — Fortaleza)
# ---------------------------------------------------------------------------
def processar_escolas() -> tuple[list[dict], dict]:
    dep_map = {"1": "Federal", "2": "Estadual", "3": "Municipal", "4": "Privada"}
    rows_out: list[dict] = []
    resumo: dict[tuple[int, str], dict] = {}

    for ano in (2024, 2025):
        fp = RAW_DIR / f"inep_censo_escolar_{ano}_fortaleza.csv"
        acc: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
        with fp.open("r", encoding="utf-8") as f:
            reader = csv.DictReader(f, delimiter=";")
            for r in reader:
                if r.get("CO_MUNICIPIO") != "2304400":
                    continue
                if r.get("TP_SITUACAO_FUNCIONAMENTO") != "1":
                    continue
                dep = dep_map[r["TP_DEPENDENCIA"]]
                s_tot = to_int(r.get("QT_SALAS_UTILIZADAS"))
                s_clim = to_int(r.get("QT_SALAS_UTILIZA_CLIMATIZADAS"))
                agua_pot = 1 if r.get("IN_AGUA_POTAVEL") == "1" else 0
                verde = 1 if r.get("IN_AREA_VERDE") == "1" else 0

                grupos = [dep]
                if dep in ("Municipal", "Estadual", "Federal"):
                    grupos.append("Publica_Total")
                grupos.append("Total_Geral")

                for g in grupos:
                    a = acc[g]
                    a["escolas_ativas"] += 1
                    if s_tot > 0:
                        a["escolas_com_salas"] += 1
                    if s_clim > 0:
                        a["escolas_ge1_clim"] += 1
                    if s_tot > 0 and s_clim >= s_tot:
                        a["escolas_100pct_clim"] += 1
                    a["salas_utilizadas"] += s_tot
                    a["salas_climatizadas"] += s_clim
                    a["escolas_agua_potavel"] += agua_pot
                    a["escolas_area_verde"] += verde

        for rede in ("Municipal", "Estadual", "Federal", "Publica_Total", "Privada", "Total_Geral"):
            a = acc[rede]
            ea = a["escolas_ativas"]
            st = a["salas_utilizadas"]
            rec = {
                "ano": ano,
                "rede": rede,
                "escolas_ativas": ea,
                "escolas_com_salas": a["escolas_com_salas"],
                "escolas_ge1_clim": a["escolas_ge1_clim"],
                "pct_esc_ge1_clim": round(100.0 * a["escolas_ge1_clim"] / ea, 2) if ea else 0.0,
                "escolas_100pct_clim": a["escolas_100pct_clim"],
                "pct_esc_100pct_clim": round(100.0 * a["escolas_100pct_clim"] / ea, 2) if ea else 0.0,
                "salas_utilizadas": st,
                "salas_climatizadas": a["salas_climatizadas"],
                "pct_salas_clim": round(100.0 * a["salas_climatizadas"] / st, 2) if st else 0.0,
                "escolas_agua_potavel": a["escolas_agua_potavel"],
                "pct_esc_agua_potavel": round(100.0 * a["escolas_agua_potavel"] / ea, 2) if ea else 0.0,
                "escolas_area_verde": a["escolas_area_verde"],
                "pct_esc_area_verde": round(100.0 * a["escolas_area_verde"] / ea, 2) if ea else 0.0,
            }
            rows_out.append(rec)
            resumo[(ano, rede)] = rec

    write_csv(
        DATA_DIR / "escolas_climatizacao_2024_2025.csv",
        list(rows_out[0].keys()),
        rows_out,
    )
    return rows_out, resumo


# ---------------------------------------------------------------------------
# 2. Caminho ate o trabalho (IBGE Censo 2022 — T.10330, T.10331, T.10332)
# ---------------------------------------------------------------------------
def processar_deslocamento() -> dict:
    # T.10330: meio de transporte x tempo (Brasil, Nordeste, 27 capitais)
    raw30 = json.loads((RAW_DIR / "ibge_10330_deslocamento_meio_tempo.json").read_text(encoding="utf-8"))
    by_loc_meio: dict[tuple[str, str], dict[str, int]] = defaultdict(lambda: defaultdict(int))
    nomes: dict[str, str] = {}
    for res in raw30[0]["resultados"]:
        cls = {c["id"]: list(c["categoria"].values())[0] for c in res["classificacoes"]}
        meio = cls["2088"]
        tempo = cls["537"]
        for s in res["series"]:
            loc = s["localidade"]["id"]
            nomes[loc] = s["localidade"]["nome"]
            by_loc_meio[(loc, meio)][tempo] = to_int(s["serie"].get("2022"))

    rows30: list[dict] = []
    cap_pct_bus_gt1: list[tuple[str, float]] = []
    for loc, nome in sorted(nomes.items(), key=lambda kv: (0 if kv[0] == "1" else 1 if kv[0] == "2" else 2, kv[1])):
        tipo_loc = "Brasil" if loc == "1" else "Regiao" if loc == "2" else "Capital"
        tot = by_loc_meio[(loc, "Total")]["Total"]
        bus = by_loc_meio[(loc, "Ônibus")]
        car = by_loc_meio[(loc, "Automóvel")]
        bus_tot = bus["Total"]
        bus_gt1 = (
            bus["Mais de uma hora até duas horas"]
            + bus["Mais de duas horas até quatro horas"]
            + bus["Mais de quatro horas"]
        )
        bus_gt30 = bus["Mais de meia hora até uma hora"] + bus_gt1
        car_tot = car["Total"]
        car_gt1 = (
            car["Mais de uma hora até duas horas"]
            + car["Mais de duas horas até quatro horas"]
            + car["Mais de quatro horas"]
        )
        pct_b_gt1 = round(100.0 * bus_gt1 / bus_tot, 2) if bus_tot else 0.0
        if tipo_loc == "Capital":
            cap_pct_bus_gt1.append((loc, pct_b_gt1))
        rows30.append({
            "codigo": loc,
            "lugar": nome,
            "tipo_lugar": tipo_loc,
            "total_ocupados_3d": tot,
            "onibus_total": bus_tot,
            "pct_onibus": round(100.0 * bus_tot / tot, 2) if tot else 0.0,
            "onibus_gt30m": bus_gt30,
            "pct_onibus_gt30m": round(100.0 * bus_gt30 / bus_tot, 2) if bus_tot else 0.0,
            "onibus_gt1h": bus_gt1,
            "pct_onibus_gt1h": pct_b_gt1,
            "automovel_total": car_tot,
            "automovel_gt1h": car_gt1,
            "pct_automovel_gt1h": round(100.0 * car_gt1 / car_tot, 2) if car_tot else 0.0,
        })

    cap_pct_bus_gt1.sort(key=lambda x: x[1], reverse=True)
    rk_bus = {loc: i + 1 for i, (loc, _) in enumerate(cap_pct_bus_gt1)}
    for r in rows30:
        r["rank_onibus_gt1h_27cap"] = rk_bus.get(r["codigo"], "")

    write_csv(DATA_DIR / "deslocamento_onibus_capitais_2022.csv", list(rows30[0].keys()), rows30)
    map30 = {r["codigo"]: r for r in rows30}

    # T.10331: tempo de deslocamento x faixa de renda per capita (Fortaleza)
    raw31 = json.loads((RAW_DIR / "ibge_10331_deslocamento_tempo_renda.json").read_text(encoding="utf-8"))
    by_renda: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for res in raw31[0]["resultados"]:
        cls = {c["id"]: list(c["categoria"].values())[0] for c in res["classificacoes"]}
        tempo = cls["537"]
        renda = cls["386"]
        for s in res["series"]:
            if s["localidade"]["id"] == "2304400":
                by_renda[renda][tempo] = to_int(s["serie"].get("2022"))

    ordem_renda = [
        "Total",
        "Até 1/4 de salário mínimo",
        "Mais de 1/4 a 1/2 salário mínimo",
        "Mais de 1/2 a 1 salário mínimo",
        "Mais de 1 a 2 salários mínimos",
        "Mais de 2 a 3 salários mínimos",
        "Mais de 3 a 5 salários mínimos",
        "Mais de 5 salários mínimos",
        "Sem rendimento",
    ]
    rows31: list[dict] = []
    for fa in ordem_renda:
        d = by_renda[fa]
        tot = d["Total"]
        gt1 = (
            d["Mais de uma hora até duas horas"]
            + d["Mais de duas horas até quatro horas"]
            + d["Mais de quatro horas"]
        )
        gt30 = d["Mais de meia hora até uma hora"] + gt1
        rows31.append({
            "faixa_renda_per_capita": fa,
            "total_ocupados_dom_part": tot,
            "tempo_gt30m": gt30,
            "pct_gt30m": round(100.0 * gt30 / tot, 2) if tot else 0.0,
            "tempo_gt1h": gt1,
            "pct_gt1h": round(100.0 * gt1 / tot, 2) if tot else 0.0,
        })
    write_csv(DATA_DIR / "deslocamento_tempo_renda_2022.csv", list(rows31[0].keys()), rows31)
    map31 = {r["faixa_renda_per_capita"]: r for r in rows31}

    # T.10332: meio de transporte x escolaridade (Fortaleza)
    raw32 = json.loads((RAW_DIR / "ibge_10332_deslocamento_meio_instrucao.json").read_text(encoding="utf-8"))
    by_esc: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for res in raw32[0]["resultados"]:
        cls = {c["id"]: list(c["categoria"].values())[0] for c in res["classificacoes"]}
        for s in res["series"]:
            if s["localidade"]["id"] == "2304400":
                by_esc[cls["1568"]][cls["2088"]] = to_int(s["serie"].get("2022"))
    rows32: list[dict] = []
    for esc in [
        "Total",
        "Sem instrução e fundamental incompleto",
        "Fundamental completo e médio incompleto",
        "Médio completo e superior incompleto",
        "Superior completo",
    ]:
        m = by_esc[esc]
        tot = m["Total"]
        rua = m["A pé"] + m["Bicicleta"] + m["Motocicleta"]
        rows32.append({
            "nivel_instrucao": esc,
            "total_ocupados": tot,
            "onibus": m["Ônibus"],
            "pct_onibus": round(100.0 * m["Ônibus"] / tot, 2) if tot else 0.0,
            "automovel": m["Automóvel"],
            "pct_automovel": round(100.0 * m["Automóvel"] / tot, 2) if tot else 0.0,
            "pe_bike_moto": rua,
            "pct_pe_bike_moto": round(100.0 * rua / tot, 2) if tot else 0.0,
        })
    write_csv(DATA_DIR / "deslocamento_meio_instrucao_2022.csv", list(rows32[0].keys()), rows32)
    map32 = {r["nivel_instrucao"]: r for r in rows32}

    return {"t10330": map30, "t10331": map31, "t10332": map32}


# ---------------------------------------------------------------------------
# 3. Em casa: idosos sozinhos e quartos cheios (Brasil, Nordeste, 27 capitais)
# ---------------------------------------------------------------------------
def processar_em_casa() -> dict:
    raw9879 = json.loads((RAW_DIR / "ibge_9879_idosos_sozinhos.json").read_text(encoding="utf-8"))
    dom_tot: dict[str, int] = {}
    idoso_soz: dict[str, int] = {}
    idoso_soz_mul: dict[str, int] = {}
    nomes: dict[str, str] = {}

    for res in raw9879[0]["resultados"]:
        cls = {c["id"]: list(c["categoria"].keys())[0] for c in res["classificacoes"]}
        for s in res["series"]:
            loc = s["localidade"]["id"]
            nomes[loc] = s["localidade"]["nome"]
            v = to_int(s["serie"].get("2022"))
            if cls["460"] == "45902" and cls["11561"] == "100679" and cls["11562"] == "72593":
                dom_tot[loc] = v
            elif cls["460"] == "12076" and cls["11561"] == "100679" and cls["11562"] == "72598":
                idoso_soz[loc] = v
            elif cls["460"] == "12076" and cls["11561"] == "100681" and cls["11562"] == "72598":
                idoso_soz_mul[loc] = v

    raw9940_60 = json.loads((RAW_DIR / "ibge_9940_moradores_60mais.json").read_text(encoding="utf-8"))
    pop60_dom: dict[str, int] = defaultdict(int)
    for res in raw9940_60[0]["resultados"]:
        for s in res["series"]:
            pop60_dom[s["localidade"]["id"]] += to_int(s["serie"].get("2022"))

    raw9940 = json.loads((RAW_DIR / "ibge_9940_moradores_dormitorio.json").read_text(encoding="utf-8"))
    mor_tot: dict[str, int] = {}
    mor_gt2: dict[str, int] = defaultdict(int)
    mor_gt3: dict[str, int] = {}
    for res in raw9940[0]["resultados"]:
        cat = list(res["classificacoes"][0]["categoria"].keys())[0]
        for s in res["series"]:
            loc = s["localidade"]["id"]
            v = to_int(s["serie"].get("2022"))
            if cat == "73086":
                mor_tot[loc] = v
            elif cat == "73089":
                mor_gt2[loc] += v
            elif cat == "73090":
                mor_gt2[loc] += v
                mor_gt3[loc] = v

    raw9933 = json.loads((RAW_DIR / "ibge_9933_domicilios_dormitorio.json").read_text(encoding="utf-8"))
    d_tot: dict[str, int] = {}
    d_gt2: dict[str, int] = defaultdict(int)
    d_gt3: dict[str, int] = {}
    for res in raw9933[0]["resultados"]:
        cat = list(res["classificacoes"][0]["categoria"].keys())[0]
        for s in res["series"]:
            loc = s["localidade"]["id"]
            v = to_int(s["serie"].get("2022"))
            if cat == "73086":
                d_tot[loc] = v
            elif cat == "73089":
                d_gt2[loc] += v
            elif cat == "73090":
                d_gt2[loc] += v
                d_gt3[loc] = v

    rows: list[dict] = []
    for loc, nome in sorted(nomes.items(), key=lambda kv: (0 if kv[0] == "1" else 1 if kv[0] == "2" else 2, kv[1])):
        tipo_loc = "Brasil" if loc == "1" else "Regiao" if loc == "2" else "Capital"
        p_id60 = round(100.0 * idoso_soz[loc] / pop60_dom[loc], 2)
        p_iddom = round(100.0 * idoso_soz[loc] / dom_tot[loc], 2)
        p_idmul = round(100.0 * idoso_soz_mul[loc] / idoso_soz[loc], 2)
        p_m2 = round(100.0 * mor_gt2[loc] / mor_tot[loc], 2)
        p_m3 = round(100.0 * mor_gt3[loc] / mor_tot[loc], 2)
        p_d2 = round(100.0 * d_gt2[loc] / d_tot[loc], 2)
        p_d3 = round(100.0 * d_gt3[loc] / d_tot[loc], 2)
        rows.append({
            "codigo": loc,
            "lugar": nome,
            "tipo_lugar": tipo_loc,
            "dom_particulares": dom_tot[loc],
            "idosos_60mais_dom": pop60_dom[loc],
            "idosos_sozinhos": idoso_soz[loc],
            "idosos_sozinhos_mulheres": idoso_soz_mul[loc],
            "pct_idosos_soz_mulheres": p_idmul,
            "pct_idosos_soz_em_60mais": p_id60,
            "pct_idosos_soz_em_dom": p_iddom,
            "moradores_total": mor_tot[loc],
            "moradores_gt2_dorm": mor_gt2[loc],
            "pct_mor_gt2_dorm": p_m2,
            "moradores_gt3_dorm": mor_gt3[loc],
            "pct_mor_gt3_dorm": p_m3,
            "dom_ocupados": d_tot[loc],
            "dom_gt2_dorm": d_gt2[loc],
            "pct_dom_gt2_dorm": p_d2,
            "dom_gt3_dorm": d_gt3[loc],
            "pct_dom_gt3_dorm": p_d3,
        })

    caps = [r for r in rows if r["tipo_lugar"] == "Capital"]
    rk_id = {r["codigo"]: i + 1 for i, r in enumerate(sorted(caps, key=lambda x: x["pct_idosos_soz_em_60mais"], reverse=True))}
    rk_m2 = {r["codigo"]: i + 1 for i, r in enumerate(sorted(caps, key=lambda x: x["pct_mor_gt2_dorm"], reverse=True))}
    rk_m3 = {r["codigo"]: i + 1 for i, r in enumerate(sorted(caps, key=lambda x: x["pct_mor_gt3_dorm"], reverse=True))}
    for r in rows:
        r["rank_idosos_soz_27cap"] = rk_id.get(r["codigo"], "")
        r["rank_mor_gt2_27cap"] = rk_m2.get(r["codigo"], "")
        r["rank_mor_gt3_27cap"] = rk_m3.get(r["codigo"], "")

    write_csv(DATA_DIR / "domicilios_calor_capitais_2022.csv", list(rows[0].keys()), rows)
    return {r["codigo"]: r for r in rows}


# ---------------------------------------------------------------------------
# 4. Teste curto de vento: aeroporto SBFZ (IEM METAR) vs ERA5 puro (2016-2026)
# ---------------------------------------------------------------------------
def testar_vento_sbfz_era5() -> dict:
    s3_raw = REPO_ROOT / "data" / "sprint3" / "b_clima" / "raw" / "run_20261229T192708Z" / "iem_sbfz"
    sbfz_files = [
        s3_raw / "SBFZ_2010_2019.csv",
        s3_raw / "SBFZ_2020_2024.csv",
        s3_raw / "SBFZ_2025_2026.csv",
    ]
    day_sknt: dict[str, list[float]] = defaultdict(list)
    night_sknt: dict[str, list[float]] = defaultdict(list)
    for fp in sbfz_files:
        with fp.open("r", encoding="utf-8", errors="replace") as f:
            for row in csv.DictReader(f):
                v = row.get("sknt", "")
                dt = row.get("valid", "")
                if not dt or v in ("", "M", "T", None):
                    continue
                kmh = float(v) * 1.852
                d = dt[:10]
                h = int(dt[11:13])
                day_sknt[d].append(kmh)
                if h >= 21 or h <= 5:
                    night_sknt[d].append(kmh)

    era5_day: dict[str, float] = {}
    era5_fp = REPO_ROOT / "data" / "sprint3" / "b_clima" / "series" / "era5_sbfz_diario.csv"
    with era5_fp.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row.get("wind_kmh") not in ("", None):
                era5_day[row["date"]] = float(row["wind_kmh"])

    s_yr, e_yr, s_nd, e_nd, s_ng = (
        defaultdict(list), defaultdict(list), defaultdict(list), defaultdict(list), defaultdict(list)
    )
    for d, vals in day_sknt.items():
        if len(vals) < 18:
            continue
        y, md = d[:4], d[5:]
        if not ("2016" <= y <= "2026"):
            continue
        if md <= "12-22":
            s_yr[y].append(statistics.mean(vals))
            if d in era5_day:
                e_yr[y].append(era5_day[d])
        if "11-01" <= md <= "12-22":
            s_nd[y].append(statistics.mean(vals))
            if d in era5_day:
                e_nd[y].append(era5_day[d])
            if len(night_sknt[d]) >= 6:
                s_ng[y].append(statistics.mean(night_sknt[d]))

    rows_w: list[dict] = []
    for y in sorted(s_yr.keys()):
        rows_w.append({
            "ano": int(y),
            "dias_sbfz_jan_dez22": len(s_yr[y]),
            "sbfz_jan_dez22_kmh": round(statistics.mean(s_yr[y]), 2),
            "era5_jan_dez22_kmh": round(statistics.mean(e_yr[y]), 2),
            "dias_nov_dez22": len(s_nd[y]),
            "sbfz_nov_dez22_kmh": round(statistics.mean(s_nd[y]), 2),
            "era5_nov_dez22_kmh": round(statistics.mean(e_nd[y]), 2),
            "sbfz_nov_dez22_noite_kmh": round(statistics.mean(s_ng[y]), 2),
        })
    write_csv(DATA_DIR / "teste_vento_sbfz_era5.csv", list(rows_w[0].keys()), rows_w)

    ys_base = [str(y) for y in range(2016, 2026)]
    def mean_ys(dic: dict[str, list[float]], ys: list[str]) -> float:
        return statistics.mean([v for y in ys for v in dic[y]])

    sbfz_nd_base = mean_ys(s_nd, ys_base)
    sbfz_nd_26 = mean_ys(s_nd, ["2026"])
    era5_nd_base = mean_ys(e_nd, ys_base)
    era5_nd_26 = mean_ys(e_nd, ["2026"])
    sbfz_ng_base = mean_ys(s_ng, ys_base)
    sbfz_ng_26 = mean_ys(s_ng, ["2026"])
    return {
        "veredito": "nao_sustenta",
        "sbfz_nd_base_kmh": round(sbfz_nd_base, 2),
        "sbfz_nd_2026_kmh": round(sbfz_nd_26, 2),
        "sbfz_nd_diff_pct": round(100.0 * (sbfz_nd_26 - sbfz_nd_base) / sbfz_nd_base, 2),
        "era5_nd_base_kmh": round(era5_nd_base, 2),
        "era5_nd_2026_kmh": round(era5_nd_26, 2),
        "era5_nd_diff_pct": round(100.0 * (era5_nd_26 - era5_nd_base) / era5_nd_base, 2),
        "sbfz_ng_base_kmh": round(sbfz_ng_base, 2),
        "sbfz_ng_2026_kmh": round(sbfz_ng_26, 2),
        "sbfz_ng_diff_pct": round(100.0 * (sbfz_ng_26 - sbfz_ng_base) / sbfz_ng_base, 2),
    }


# ---------------------------------------------------------------------------
# 5. Montar fichas.json (os numeros das frases saem das contagens, com um so arredondamento)
# ---------------------------------------------------------------------------
CONSULTA = "2026-12-29"
LIC_INEP = "Dados abertos INEP/MEC (LAI; licença específica não confirmada)"
LIC_IBGE = "Dados públicos IBGE (Decreto 8.777/2016; termo específico não confirmado)"
DN = "https://diariodonordeste.verdesmares.com.br/ceara/"
URL_71_ESCOLAS = DN + "com-71-escolas-com-ar-condicionado-ate-1-de-agosto-fortaleza-chegara-a-30-da-rede-climatizada-1.3672975"
URL_REDE_2026 = DN + "rede-de-ensino-de-fortaleza-avanca-com-infraestrutura-e-cardapio-reformulado-1.3772549"
URL_IBGE_LIVRO = "https://biblioteca.ibge.gov.br/visualizacao/livros/liv102210.pdf"
URL_PROTOCOLO = (
    "https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/assets/docs/publications/"
    "V01_Publica%C3%A7%C3%A3o_Protocolo.pdf"
)


def arred(num: int | float, den: int | float, escala: int = 100, dec: int = 1) -> Decimal:
    """Arredonda uma unica vez, a partir das contagens (meio para cima)."""
    x = Decimal(num) * escala / Decimal(den)
    return x.quantize(Decimal(1).scaleb(-dec), rounding=ROUND_HALF_UP)


def pct(num: int, den: int) -> str:
    return fmt_pt(arred(num, den))


def montar_fichas(esc: dict, desl: dict, casa: dict) -> list[dict]:
    m25 = esc[(2025, "Municipal")]
    bus = desl["t10330"]["2304400"]
    pct_bus = (bus["onibus_gt1h"], bus["onibus_total"])
    pct_carro = (bus["automovel_gt1h"], bus["automovel_total"])
    razao_bus_carro = arred(pct_bus[0] * pct_carro[1], pct_bus[1] * pct_carro[0], 1)

    renda = {k: (r["tempo_gt1h"], r["total_ocupados_dom_part"]) for k, r in desl["t10331"].items()}
    r_pico = renda["Mais de 1/4 a 1/2 salário mínimo"]
    r_menor = renda["Até 1/4 de salário mínimo"]
    r_alta = renda["Mais de 5 salários mínimos"]
    razao_renda = arred(r_pico[0] * r_alta[1], r_pico[1] * r_alta[0], 1)
    medio = desl["t10332"]["Médio completo e superior incompleto"]
    sup = desl["t10332"]["Superior completo"]

    c_for, c_br, c_ne = casa["2304400"], casa["1"], casa["2"]

    def gt2(c: dict) -> str:
        return pct(c["moradores_gt2_dorm"], c["moradores_total"])

    def soz(c: dict) -> str:
        return pct(c["idosos_sozinhos"], c["idosos_60mais_dom"])

    # As palavras de comparacao das frases so valem se o dado as sustentar.
    assert float(arred(c_for["moradores_gt2_dorm"], c_for["moradores_total"])) > float(
        arred(c_br["moradores_gt2_dorm"], c_br["moradores_total"]))
    assert r_pico[0] / r_pico[1] == max(a / b for k, (a, b) in renda.items() if k != "Total")
    max_improvisados = c_for["dom_particulares"] - c_for["dom_ocupados"]

    fichas = [
        {
            "id": "S4-CALOR-01",
            "capitulo": 1,
            "frase": (
                f"No Censo Escolar de 2025, {pct(m25['escolas_ge1_clim'], m25['escolas_ativas'])}% das escolas municipais de Fortaleza "
                f"tinham ao menos uma sala climatizada, mas só {pct(m25['salas_climatizadas'], m25['salas_utilizadas'])}% das salas "
                "eram climatizadas. Segundo a imprensa, a prefeitura relatou avanço depois disso."
            ),
            "valor": float(arred(m25["salas_climatizadas"], m25["salas_utilizadas"])),
            "unidade": "% das salas municipais utilizadas climatizadas",
            "periodo": "2025",
            "lugar": "Fortaleza (CE), rede municipal",
            "tipo": "CALCULADO",
            "forca": "Forte",
            "limite": (
                "É o retrato declarado pelas escolas no Censo Escolar de 2025; não mostra obras posteriores nem se o aparelho "
                "funciona. O INEP conta como climatizada a sala com ar-condicionado, aquecedor ou climatizador; ventilador não conta. "
                "Os percentuais divulgados pela prefeitura usam outra base e não se comparam com este."
            ),
            "fonte_nome": "INEP, Microdados do Censo Escolar da Educação Básica 2025 (Tabela_Escola_2025_V2)",
            "fonte_url": "https://download.inep.gov.br/dados_abertos/microdados_censo_escolar_2025_.zip",
            "consulta": CONSULTA,
            "licenca": LIC_INEP,
            "ressalva_curta": "Retrato de 2025. Conta ar ou climatizador; ventilador não conta.",
            "dados": "data/sprint4/calor/escolas_climatizacao_2024_2025.csv",
            "fontes_apoio": [
                {"nome": "Diário do Nordeste, promessa de julho de 2025", "url": URL_71_ESCOLAS, "consulta": CONSULTA},
                {"nome": "Diário do Nordeste, balanço de 2026", "url": URL_REDE_2026, "consulta": CONSULTA},
            ],
        },
        {
            "id": "S4-CALOR-03",
            "capitulo": 1,
            "frase": (
                f"Em Fortaleza, {pct(*pct_bus)}% de quem vai de ônibus ao trabalho leva mais de 1 hora só na ida. "
                f"É a {bus['rank_onibus_gt1h_27cap']}ª maior taxa entre as 27 capitais e {fmt_pt(razao_bus_carro)} vezes "
                f"a de quem vai de carro ({pct(*pct_carro)}%)."
            ),
            "valor": float(arred(*pct_bus)),
            "unidade": "% dos usuários de ônibus que levam mais de 1 hora só na ida",
            "periodo": "2022",
            "lugar": "Fortaleza (CE), comparada às 27 capitais",
            "tipo": "CALCULADO",
            "forca": "Forte",
            "limite": (
                "Conta quem trabalha fora de casa, volta 3 dias ou mais por semana e passa a maior parte do trajeto no ônibus. "
                "O tempo é o declarado pela pessoa e soma cada meio e o trecho a pé; o IBGE não diz se inclui a espera. "
                "Não informa se o ônibus tinha ar-condicionado. É estimativa da amostra do Censo."
            ),
            "fonte_nome": "IBGE, Censo Demográfico 2022, amostra (SIDRA, tabela 10330)",
            "fonte_url": "https://servicodados.ibge.gov.br/api/v3/agregados/10330/metadados",
            "consulta": CONSULTA,
            "licenca": LIC_IBGE,
            "ressalva_curta": "Soma o tempo em cada meio e a pé; estimativa da amostra do Censo.",
            "dados": "data/sprint4/calor/deslocamento_onibus_capitais_2022.csv",
            "fontes_apoio": [
                {"nome": "IBGE, publicação sobre deslocamentos no Censo 2022, página 27", "url": URL_IBGE_LIVRO, "consulta": CONSULTA},
            ],
        },
        {
            "id": "S4-CALOR-04",
            "capitulo": 1,
            "frase": (
                f"Em Fortaleza, {pct(*r_pico)}% dos trabalhadores que vivem em domicílio com renda por pessoa de 1/4 a 1/2 salário mínimo "
                f"levam mais de 1 hora só na ida ao trabalho. É {fmt_pt(razao_renda)} vezes a taxa de quem vive em domicílio com mais de "
                f"5 salários por pessoa ({pct(*r_alta)}%). Vão de ônibus {pct(medio['onibus'], medio['total_ocupados'])}% de quem tem "
                f"ensino médio e {pct(sup['onibus'], sup['total_ocupados'])}% de quem tem superior."
            ),
            "valor": float(arred(*r_pico)),
            "unidade": "% dos trabalhadores dessa faixa de renda que levam mais de 1 hora só na ida",
            "periodo": "2022",
            "lugar": "Fortaleza (CE)",
            "tipo": "CALCULADO",
            "forca": "Forte",
            "limite": (
                f"A faixa de 1/4 a 1/2 salário é o pico, não a mais pobre: até 1/4 de salário são {pct(*r_menor)}%. O tempo por renda soma "
                "todos os meios de transporte, e o IBGE não publica ônibus, tempo e renda na mesma tabela. Ensino médio inclui superior "
                "incompleto. São estimativas da amostra do Censo."
            ),
            "fonte_nome": "IBGE, Censo Demográfico 2022, amostra (SIDRA, tabelas 10331 e 10332)",
            "fonte_url": "https://servicodados.ibge.gov.br/api/v3/agregados/10331/metadados",
            "consulta": CONSULTA,
            "licenca": LIC_IBGE,
            "ressalva_curta": f"É a faixa com maior taxa; até 1/4 de salário são {pct(*r_menor)}%. Soma todos os meios.",
            "dados": "data/sprint4/calor/deslocamento_tempo_renda_2022.csv",
        },
        {
            "id": "S4-CALOR-05",
            "capitulo": 1,
            "frase": (
                f"Em 2022, {gt2(c_for)}% dos moradores de Fortaleza viviam em casas com mais de 2 pessoas por dormitório, "
                f"perto do Nordeste ({gt2(c_ne)}%) e acima do Brasil ({gt2(c_br)}%); "
                f"{pct(c_for['moradores_gt3_dorm'], c_for['moradores_total'])}% viviam em casas com mais de 3."
            ),
            "valor": float(arred(c_for["moradores_gt2_dorm"], c_for["moradores_total"])),
            "unidade": "% dos moradores em casas com mais de 2 pessoas por dormitório",
            "periodo": "2022",
            "lugar": "Fortaleza (CE), comparada ao Nordeste e ao Brasil",
            "tipo": "CALCULADO",
            "forca": "Forte",
            "limite": (
                "O dado divide os moradores da casa pelos cômodos usados como dormitório; não mostra quantos dormem em cada quarto. "
                "Também não mede temperatura, ventilação nem posse de ventilador ou ar-condicionado."
            ),
            "fonte_nome": "IBGE, Censo Demográfico 2022 (SIDRA, tabela 9940)",
            "fonte_url": "https://servicodados.ibge.gov.br/api/v3/agregados/9940/metadados",
            "consulta": CONSULTA,
            "licenca": LIC_IBGE,
            "ressalva_curta": "É a média de moradores por dormitório da casa; não mede o calor no quarto.",
            "dados": "data/sprint4/calor/domicilios_calor_capitais_2022.csv",
        },
        {
            "id": "S4-CALOR-06",
            "capitulo": 1,
            "frase": (
                f"Em 2022, {soz(c_for)}% das pessoas de 60 anos ou mais de Fortaleza moravam sozinhas, menos que no Brasil ({soz(c_br)}%), "
                f"mas são {fmt_int(c_for['idosos_sozinhos'])} pessoas. O protocolo municipal de calor põe idosos entre os prioritários, "
                "mas não cita os que moram sozinhos."
            ),
            "valor": c_for["idosos_sozinhos"],
            "unidade": "pessoas de 60 anos ou mais morando sozinhas",
            "periodo": "2022",
            "lugar": "Fortaleza (CE), comparada ao Brasil",
            "tipo": "OBSERVADO",
            "forca": "Forte",
            "limite": (
                "Morar sozinho não prova isolamento nem falta de apoio. O percentual divide idosos sós em domicílios particulares por "
                f"idosos em domicílios particulares permanentes; a diferença entre as bases é de no máximo {fmt_int(max_improvisados)} "
                "domicílios na cidade. Quem vive em asilo ou abrigo fica fora. O protocolo manda priorizar usuários de maior risco em "
                "visitas e ações domiciliares já previstas."
            ),
            "fonte_nome": "IBGE, Censo Demográfico 2022 (SIDRA, tabelas 9879 e 9940); Prefeitura de Fortaleza, protocolo de calor",
            "fonte_url": "https://servicodados.ibge.gov.br/api/v3/agregados/9879/metadados",
            "consulta": CONSULTA,
            "licenca": LIC_IBGE + "; protocolo: licença não confirmada",
            "ressalva_curta": "Morar sozinho não prova isolamento nem falta de apoio.",
            "dados": "data/sprint4/calor/domicilios_calor_capitais_2022.csv",
            "fontes_apoio": [
                {"nome": "Prefeitura de Fortaleza, protocolo de calor (V01), páginas 10, 54 e 55 do PDF", "url": URL_PROTOCOLO, "consulta": CONSULTA},
            ],
        },
    ]

    for f in fichas:
        assert len(f["ressalva_curta"]) <= 90, f"ressalva_curta > 90 em {f['id']}: {len(f['ressalva_curta'])}"
    return fichas


# ---------------------------------------------------------------------------
# 6. Tabela do report e autoria no manifesto
# ---------------------------------------------------------------------------
INI, FIM = "<!-- fichas:inicio (gerado por analisar.py) -->", "<!-- fichas:fim -->"


def escrever_tabela_report(fichas: list[dict]) -> None:
    linhas = ["| ID | Frase | Ressalva | Tipo e força | Base |", "| :--- | :--- | :--- | :--- | :--- |"]
    for f in fichas:
        nome = Path(f["dados"]).name
        linhas.append(
            f"| **{f['id']}** | {f['frase']} | {f['ressalva_curta']} | {f['tipo']}, {f['forca'].lower()} | [CSV](../../data/sprint4/calor/{nome}) |"
        )
    texto = REPORT.read_text(encoding="utf-8")
    antes, resto = texto.split(INI)
    _, depois = resto.split(FIM)
    REPORT.write_text(antes + INI + "\n" + "\n".join(linhas) + "\n" + FIM + depois, encoding="utf-8", newline="\n")


def registrar_autoria() -> None:
    """Grava no manifesto quem construiu e o que a correcao mudou (coletar.py regrava so os itens)."""
    p = DATA_DIR / "manifesto.json"
    m = json.loads(p.read_text(encoding="utf-8"))
    m["autoria"] = {
        "construcao": "Agente Gemini (antigravity), que parou no limite de uso; versão exata do modelo não registrada",
        "auditoria": "Claude Opus 5.6, fora da construção (reports/auditoria/AUDIT_S4_calor.md)",
        "correcao": "Claude Opus 5.6 (claude-opus-5-6), em 2026-12-29",
    }
    m["correcoes"] = [
        "B1: percentuais e razões saem das contagens, com um só arredondamento; tabela do report gerada pelo script",
        "B2: ficha 06 sem a expressão 'busca ativa'; cita o que o protocolo diz",
        "B3: ficha 02 retirada por decisão da coordenação; o dado de água fica no CSV",
        "R1: ficha 01 fala de 2025 e avisa do avanço relatado depois",
        "R2: ficha 03 sem 'espera e baldeação'; posição entre as 27 capitais",
        "R3: ficha 04 compara ônibus com ônibus e avisa que a faixa citada é o pico",
        "R4: ficha 05 mostra o Nordeste e troca 'dormem' por 'viviam em casas'; o valor passa a ser o de mais de 2",
        "R5: testar.py confere todas as células dos CSVs e todos os números das fichas e do report",
        "Menor: ficha 06 anota a diferença entre as bases do numerador e do denominador",
    ]
    m["documentos_consultados"] = [
        {"nome": "Protocolo municipal de calor (V01)", "url": URL_PROTOCOLO, "consulta_data": CONSULTA, "tamanho_bytes": 3122981,
         "sha256": "cfba2c8151f26500a386b4ecec5d9ff8c22da88fc6b24e2c80996152c7d8e138", "licenca": "não confirmada"},
        {"nome": "IBGE, publicação sobre deslocamentos no Censo 2022", "url": URL_IBGE_LIVRO, "consulta_data": CONSULTA, "tamanho_bytes": 2248871,
         "sha256": "a3f75510c8cfe9a682ab046cdf119c213b663602a44a25c09a5ae325ed00cb60", "licenca": "não confirmada"},
        {"nome": "Diário do Nordeste, promessa de julho de 2025", "url": URL_71_ESCOLAS, "consulta_data": CONSULTA, "licenca": "só citação"},
        {"nome": "Diário do Nordeste, balanço de 2026", "url": URL_REDE_2026, "consulta_data": CONSULTA, "licenca": "só citação"},
    ]
    p.write_text(json.dumps(m, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")


def main() -> None:
    _, esc = processar_escolas()
    desl = processar_deslocamento()
    casa = processar_em_casa()
    vento = testar_vento_sbfz_era5()
    fichas = montar_fichas(esc, desl, casa)

    (DATA_DIR / "fichas.json").write_text(
        json.dumps(fichas, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n"
    )
    escrever_tabela_report(fichas)
    registrar_autoria()
    print(f"Geradas {len(fichas)} fichas em data/sprint4/calor/fichas.json.")
    for f in fichas:
        print(f"  {f['id']}: valor={f['valor']} | ressalva={len(f['ressalva_curta'])} letras\n    {f['frase']}")
    print("Teste curto de vento SBFZ vs ERA5:", json.dumps(vento, ensure_ascii=False))


if __name__ == "__main__":
    main()

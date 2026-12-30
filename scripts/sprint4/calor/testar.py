# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "pandas==2.2.3",
# ]
# ///
"""
Sprint 4, frente calor: verificacao independente e teste de mutacao.

1. Refaz, com pandas e a partir dos brutos, TODAS as celulas dos 6 CSVs (analisar.py usa so stdlib).
2. Confere cada numero escrito nas fichas (frase, ressalva, limite, unidade, periodo) e no report
   contra os CSVs. Numero que nenhuma regra confere reprova o arquivo.
3. Confere esquema, tamanho da ressalva, SHA-256 dos brutos, autoria e caminhos locais.
4. Planta erros em copia FORA do repositorio, inclusive os 4 do auditor, e exige o motivo certo.
"""
from __future__ import annotations

import functools
import hashlib
import json
import re
import shutil
import sys
import tempfile
import time
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = REPO_ROOT / "data" / "sprint4" / "calor"
REPORT = REPO_ROOT / "reports" / "sprint4" / "calor.md"
S3 = REPO_ROOT / "data" / "sprint3" / "b_clima"
IDS = ["S4-CALOR-01", "S4-CALOR-03", "S4-CALOR-04", "S4-CALOR-05", "S4-CALOR-06"]
CAMPOS = {
    "id", "capitulo", "frase", "valor", "unidade", "periodo", "lugar", "tipo", "forca", "limite",
    "fonte_nome", "fonte_url", "consulta", "licenca", "ressalva_curta", "dados",
}
MAIS_1H = ["Mais de uma hora até duas horas", "Mais de duas horas até quatro horas", "Mais de quatro horas"]
MAIS_30 = ["Mais de meia hora até uma hora", *MAIS_1H]
FOR, BR, NE, REC, SSA = "2304400", "1", "2", "2611606", "2927408"


# --------------------------------------------------------------------------- brutos -> tabelas esperadas
def sidra(raw: Path, nome: str) -> pd.DataFrame:
    linhas = []
    for res in json.loads((raw / nome).read_text(encoding="utf-8"))[0]["resultados"]:
        base = {}
        for c in res["classificacoes"]:
            (cod, rot), = c["categoria"].items()
            base[c["id"]], base["n" + c["id"]] = cod, rot
        for s in res["series"]:
            v = pd.to_numeric(s["serie"]["2022"], errors="coerce")
            linhas.append({**base, "codigo": s["localidade"]["id"], "lugar": s["localidade"]["nome"],
                           "v": 0 if pd.isna(v) else int(v)})
    return pd.DataFrame(linhas)


def escolas(raw: Path) -> pd.DataFrame:
    redes = {"Municipal": [3], "Estadual": [2], "Federal": [1], "Publica_Total": [1, 2, 3], "Privada": [4], "Total_Geral": [1, 2, 3, 4]}
    out = []
    for ano in (2024, 2025):
        d = pd.read_csv(raw / f"inep_censo_escolar_{ano}_fortaleza.csv", sep=";", low_memory=False)
        d = d[(d.CO_MUNICIPIO == 2304400) & (d.TP_SITUACAO_FUNCIONAMENTO == 1)]
        for rede, deps in redes.items():
            g = d[d.TP_DEPENDENCIA.isin(deps)]
            t, c = g.QT_SALAS_UTILIZADAS.fillna(0), g.QT_SALAS_UTILIZA_CLIMATIZADAS.fillna(0)
            n = len(g)
            r = {"ano": ano, "rede": rede, "escolas_ativas": n, "escolas_com_salas": (t > 0).sum(),
                 "escolas_ge1_clim": (c > 0).sum(), "escolas_100pct_clim": ((t > 0) & (c >= t)).sum(),
                 "salas_utilizadas": t.sum(), "salas_climatizadas": c.sum(),
                 "escolas_agua_potavel": (g.IN_AGUA_POTAVEL == 1).sum(), "escolas_area_verde": (g.IN_AREA_VERDE == 1).sum()}
            for a in ("ge1_clim", "100pct_clim", "agua_potavel", "area_verde"):
                r[f"pct_esc_{a}"] = 100 * r[f"escolas_{a}"] / n
            r["pct_salas_clim"] = 100 * c.sum() / t.sum()
            out.append(r)
    return pd.DataFrame(out)


def tipo(cod: pd.Series) -> pd.Series:
    return cod.map({BR: "Brasil", NE: "Regiao"}).fillna("Capital")


def rank(df: pd.DataFrame, col: str) -> pd.Series:
    return df[col].where(df.tipo_lugar == "Capital").rank(ascending=False, method="min")


def onibus(raw: Path) -> pd.DataFrame:
    d = sidra(raw, "ibge_10330_deslocamento_meio_tempo.json")

    def soma(meio: str, tempos: list[str]) -> pd.Series:
        return d[(d.n2088 == meio) & d.n537.isin(tempos)].groupby("codigo").v.sum()

    r = pd.DataFrame({
        "lugar": d.groupby("codigo").lugar.first(), "total_ocupados_3d": soma("Total", ["Total"]),
        "onibus_total": soma("Ônibus", ["Total"]), "onibus_gt30m": soma("Ônibus", MAIS_30), "onibus_gt1h": soma("Ônibus", MAIS_1H),
        "automovel_total": soma("Automóvel", ["Total"]), "automovel_gt1h": soma("Automóvel", MAIS_1H),
    }).reset_index()
    r["tipo_lugar"] = tipo(r.codigo)
    r["pct_onibus"] = 100 * r.onibus_total / r.total_ocupados_3d
    r["pct_onibus_gt30m"] = 100 * r.onibus_gt30m / r.onibus_total
    r["pct_onibus_gt1h"] = 100 * r.onibus_gt1h / r.onibus_total
    r["pct_automovel_gt1h"] = 100 * r.automovel_gt1h / r.automovel_total
    r["rank_onibus_gt1h_27cap"] = rank(r, "pct_onibus_gt1h")
    return r


def renda(raw: Path) -> pd.DataFrame:
    d = sidra(raw, "ibge_10331_deslocamento_tempo_renda.json")
    d = d[d.codigo == FOR]
    r = pd.DataFrame({
        "total_ocupados_dom_part": d[d.n537 == "Total"].groupby("n386").v.sum(),
        "tempo_gt30m": d[d.n537.isin(MAIS_30)].groupby("n386").v.sum(),
        "tempo_gt1h": d[d.n537.isin(MAIS_1H)].groupby("n386").v.sum(),
    }).rename_axis("faixa_renda_per_capita").reset_index()
    r["pct_gt30m"] = 100 * r.tempo_gt30m / r.total_ocupados_dom_part
    r["pct_gt1h"] = 100 * r.tempo_gt1h / r.total_ocupados_dom_part
    return r


def instrucao(raw: Path) -> pd.DataFrame:
    d = sidra(raw, "ibge_10332_deslocamento_meio_instrucao.json")
    p = d[d.codigo == FOR].pivot_table(index="n1568", columns="n2088", values="v", aggfunc="sum")
    r = pd.DataFrame({"total_ocupados": p["Total"], "onibus": p["Ônibus"], "automovel": p["Automóvel"],
                      "pe_bike_moto": p["A pé"] + p["Bicicleta"] + p["Motocicleta"]}).rename_axis("nivel_instrucao").reset_index()
    for c in ("onibus", "automovel", "pe_bike_moto"):
        r[f"pct_{c}"] = 100 * r[c] / r.total_ocupados
    return r


def em_casa(raw: Path) -> pd.DataFrame:
    u = sidra(raw, "ibge_9879_idosos_sozinhos.json")
    m60 = sidra(raw, "ibge_9940_moradores_60mais.json")
    mor = sidra(raw, "ibge_9940_moradores_dormitorio.json").pivot(index="codigo", columns="1975", values="v")
    dom = sidra(raw, "ibge_9933_domicilios_dormitorio.json").pivot(index="codigo", columns="1975", values="v")

    def uni(especie: str, sexo: str, idade: str) -> pd.Series:
        return u[(u["460"] == especie) & (u["11561"] == sexo) & (u["11562"] == idade)].set_index("codigo").v

    r = pd.DataFrame({
        "lugar": u.groupby("codigo").lugar.first(), "dom_particulares": uni("45902", "100679", "72593"),
        "idosos_60mais_dom": m60.groupby("codigo").v.sum(), "idosos_sozinhos": uni("12076", "100679", "72598"),
        "idosos_sozinhos_mulheres": uni("12076", "100681", "72598"),
        "moradores_total": mor["73086"], "moradores_gt2_dorm": mor["73089"] + mor["73090"], "moradores_gt3_dorm": mor["73090"],
        "dom_ocupados": dom["73086"], "dom_gt2_dorm": dom["73089"] + dom["73090"], "dom_gt3_dorm": dom["73090"],
    }).rename_axis("codigo").reset_index()
    r["tipo_lugar"] = tipo(r.codigo)
    r["pct_idosos_soz_mulheres"] = 100 * r.idosos_sozinhos_mulheres / r.idosos_sozinhos
    r["pct_idosos_soz_em_60mais"] = 100 * r.idosos_sozinhos / r.idosos_60mais_dom
    r["pct_idosos_soz_em_dom"] = 100 * r.idosos_sozinhos / r.dom_particulares
    for k in ("gt2", "gt3"):
        r[f"pct_mor_{k}_dorm"] = 100 * r[f"moradores_{k}_dorm"] / r.moradores_total
        r[f"pct_dom_{k}_dorm"] = 100 * r[f"dom_{k}_dorm"] / r.dom_ocupados
        r[f"rank_mor_{k}_27cap"] = rank(r, f"pct_mor_{k}_dorm")
    r["rank_idosos_soz_27cap"] = rank(r, "pct_idosos_soz_em_60mais")
    return r


@functools.lru_cache(maxsize=1)
def vento() -> pd.DataFrame:
    raw = S3 / "raw" / "run_20261229T192708Z" / "iem_sbfz"
    d = pd.concat([pd.read_csv(f, usecols=["valid", "sknt"], low_memory=False) for f in sorted(raw.glob("SBFZ_*.csv"))])
    d["kmh"] = pd.to_numeric(d.sknt, errors="coerce") * 1.852
    d = d.dropna(subset=["kmh"])
    d["date"], d["h"] = d.valid.str[:10], d.valid.str[11:13].astype(int)
    dia = d.groupby("date").kmh.agg(["count", "mean"])
    dia = dia[dia["count"] >= 18].rename(columns={"mean": "sbfz"})
    noite = d[(d.h >= 21) | (d.h <= 5)].groupby("date").kmh.agg(["count", "mean"])
    dia["noite"] = noite[noite["count"] >= 6]["mean"]
    dia["era5"] = pd.read_csv(S3 / "series" / "era5_sbfz_diario.csv").set_index("date").wind_kmh
    dia["ano"], dia["md"] = dia.index.str[:4].astype(int), dia.index.str[5:]
    dia = dia[dia.ano.between(2016, 2026) & (dia.md <= "12-22")]
    a, n = dia.groupby("ano"), dia[dia.md >= "11-01"].groupby("ano")
    return pd.DataFrame({
        "dias_sbfz_jan_dez22": a.size(), "sbfz_jan_dez22_kmh": a.sbfz.mean(), "era5_jan_dez22_kmh": a.era5.mean(),
        "dias_nov_dez22": n.size(), "sbfz_nov_dez22_kmh": n.sbfz.mean(), "era5_nov_dez22_kmh": n.era5.mean(),
        "sbfz_nov_dez22_noite_kmh": n.noite.mean(),
    }).reset_index()


TABELAS = {
    "escolas_climatizacao_2024_2025.csv": (escolas, ["ano", "rede"]),
    "deslocamento_onibus_capitais_2022.csv": (onibus, ["codigo"]),
    "deslocamento_tempo_renda_2022.csv": (renda, ["faixa_renda_per_capita"]),
    "deslocamento_meio_instrucao_2022.csv": (instrucao, ["nivel_instrucao"]),
    "domicilios_calor_capitais_2022.csv": (em_casa, ["codigo"]),
    "teste_vento_sbfz_era5.csv": (lambda raw: vento(), ["ano"]),
}


def ler_csv(p: Path) -> pd.DataFrame:
    d = pd.read_csv(p)
    if "codigo" in d:
        d["codigo"] = d["codigo"].astype(str)
    return d


def conferir_csv(nome: str, lido: pd.DataFrame, esp: pd.DataFrame, chave: list[str]) -> list[str]:
    erros = []
    if set(lido.columns) != set(esp.columns):
        return [f"{nome}: colunas sem conferência {sorted(set(lido.columns) ^ set(esp.columns))}"]
    a, b = lido.set_index(chave).sort_index(), esp.set_index(chave).sort_index()
    if list(a.index) != list(b.index):
        return [f"{nome}: linhas diferentes"]
    for i in a.index:
        for c in a.columns:
            x, y = a.at[i, c], b.at[i, c]
            if pd.isna(x) and pd.isna(y):
                continue
            if isinstance(y, str) or isinstance(x, str):
                ok = x == y
            else:
                medida = c.startswith("pct_") or c.endswith("_kmh")
                ok = abs(float(x) - float(y)) <= (0.005001 if medida else 0)
            if not ok:
                erros.append(f"{nome} [{i}, {c}]: {x} no CSV, {y} no bruto")
    return erros


# --------------------------------------------------------------------------- CSV -> numeros esperados nos textos
def br(x: Decimal | float | int, dec: int) -> str:
    q = Decimal(str(x)).quantize(Decimal(1).scaleb(-dec), rounding=ROUND_HALF_UP)
    return f"{q:,}".replace(",", "X").replace(".", ",").replace("X", ".")


def razao(a, b, escala: int = 100) -> str:
    return br(Decimal(int(a)) * escala / Decimal(int(b)), 1)


def numeros(t: dict[str, pd.DataFrame]) -> dict:
    e = t["escolas_climatizacao_2024_2025.csv"].set_index(["ano", "rede"])
    o = t["deslocamento_onibus_capitais_2022.csv"].set_index("codigo")
    r = t["deslocamento_tempo_renda_2022.csv"].set_index("faixa_renda_per_capita")
    s = t["deslocamento_meio_instrucao_2022.csv"].set_index("nivel_instrucao")
    d = t["domicilios_calor_capitais_2022.csv"].set_index("codigo")
    w = t["teste_vento_sbfz_era5.csv"].set_index("ano")
    n: dict = {}
    m25, m24, est, pub = (e.loc[k] for k in ((2025, "Municipal"), (2024, "Municipal"), (2025, "Estadual"), (2025, "Publica_Total")))
    n["ge1"], n["ge1_n"], n["esc"] = razao(m25.escolas_ge1_clim, m25.escolas_ativas), br(m25.escolas_ge1_clim, 0), br(m25.escolas_ativas, 0)
    n["salas"], n["salas24"], n["salas_est"] = (razao(x.salas_climatizadas, x.salas_utilizadas) for x in (m25, m24, est))
    n["salas_n"], n["salas_d"] = br(m25.salas_climatizadas, 0), br(m25.salas_utilizadas, 0)
    n["todas"], n["todas_n"] = razao(m25.escolas_100pct_clim, m25.escolas_ativas), br(m25.escolas_100pct_clim, 0)
    n["agua_n"], n["agua_d"] = br(pub.escolas_agua_potavel, 0), br(pub.escolas_ativas, 0)

    f = o.loc[FOR]
    for k, c in (("bus", FOR), ("bus_br", BR), ("bus_ssa", SSA), ("bus_rec", REC)):
        n[k] = razao(o.loc[c].onibus_gt1h, o.loc[c].onibus_total)
    n["bus30"], n["carro"] = razao(f.onibus_gt30m, f.onibus_total), razao(f.automovel_gt1h, f.automovel_total)
    n["bus_carro"] = razao(int(f.onibus_gt1h) * int(f.automovel_total), int(f.onibus_total) * int(f.automovel_gt1h), 1)
    n["bus_n"], n["bus_d"], n["bus_rk"] = br(f.onibus_gt1h, 0), br(f.onibus_total, 0), str(int(f.rank_onibus_gt1h_27cap))

    p, menor, alta = r.loc["Mais de 1/4 a 1/2 salário mínimo"], r.loc["Até 1/4 de salário mínimo"], r.loc["Mais de 5 salários mínimos"]
    n["pico"], n["menor"], n["alta"] = (razao(x.tempo_gt1h, x.total_ocupados_dom_part) for x in (p, menor, alta))
    n["renda_x"] = razao(int(p.tempo_gt1h) * int(alta.total_ocupados_dom_part), int(p.total_ocupados_dom_part) * int(alta.tempo_gt1h), 1)
    n["pico_n"], n["pico_d"], n["alta_n"], n["alta_d"] = (br(x, 0) for x in (p.tempo_gt1h, p.total_ocupados_dom_part, alta.tempo_gt1h, alta.total_ocupados_dom_part))
    n["medio"], n["sup"] = (razao(s.loc[k].onibus, s.loc[k].total_ocupados) for k in ("Médio completo e superior incompleto", "Superior completo"))

    for suf, c in (("", FOR), ("_br", BR), ("_ne", NE), ("_rec", REC), ("_ssa", SSA)):
        x = d.loc[c]
        n["d2" + suf], n["d3" + suf] = razao(x.moradores_gt2_dorm, x.moradores_total), razao(x.moradores_gt3_dorm, x.moradores_total)
        n["soz" + suf] = razao(x.idosos_sozinhos, x.idosos_60mais_dom)
    x = d.loc[FOR]
    n["d2_n"], n["d3_n"], n["soz_n"] = (br(v, 0) for v in (x.moradores_gt2_dorm, x.moradores_gt3_dorm, x.idosos_sozinhos))
    n["mulheres"], n["bases"] = razao(x.idosos_sozinhos_mulheres, x.idosos_sozinhos), br(x.dom_particulares - x.dom_ocupados, 0)
    n["d3_rk"], n["soz_rk"], n["soz_acima"] = str(int(x.rank_mor_gt3_27cap)), str(int(x.rank_idosos_soz_27cap)), str(int(x.rank_idosos_soz_27cap) - 1)

    base = w.loc[2016:2025]
    for k, c in (("v", "sbfz_nov_dez22_kmh"), ("e", "era5_nov_dez22_kmh")):
        media = base[c].mean()
        n[k + "26"], n[k + "_base"] = br(w.loc[2026, c], 2), br(round(media, 4), 2)
        n[k + "_queda"] = br(round(100 * (media - w.loc[2026, c]) / media, 4), 1)
    n["v22"] = br(w.loc[2022, "sbfz_nov_dez22_kmh"], 2)

    def f_(k: str) -> float:
        return float(n[k].replace(".", "").replace(",", "."))

    pcts = r.drop(index="Total").tempo_gt1h / r.drop(index="Total").total_ocupados_dom_part
    n["fatos"] = {  # palavras de comparacao que so valem se o dado sustentar
        r"perto do Nordeste": abs(f_("d2") - f_("d2_ne")) < 0.5,
        r"acima do Brasil": f_("d2") > f_("d2_br"),
        r"um pouco abaixo do Nordeste": 0 < f_("d2_ne") - f_("d2") < 0.5,
        r"menos que no Brasil": f_("soz") < f_("soz_br"),
        r"menos idosos sós que o Brasil": f_("soz") < f_("soz_br"),
        r"É a faixa com maior taxa|é o pico, não a mais pobre": pcts.idxmax() == "Mais de 1/4 a 1/2 salário mínimo",
        r"quase o dobro da municipal": 1.8 < f_("salas_est") / f_("salas") < 2,
        r"Fortaleza \([\d,]+%\) passa do Brasil": f_("d3") > max(f_("d3" + z) for z in ("_br", "_ne", "_rec", "_ssa")),
        r"A taxa é menor que a do Nordeste": f_("soz") < min(f_("soz" + z) for z in ("_ne", "_rec", "_ssa")),
        r"e acima de 2022 \(": f_("v26") > f_("v22"),
    }
    return n


NUM = re.compile(r"\d+(?:[.,/]\d+)*")
# Numeros que definem o recorte, e nao resultados. Trocar um deles tambem reprova.
FIXOS = [
    r"mais de (2) pessoas por dormitório", r"com mais de (3)\b(?! dias)", r"mais de (1) hora", r"(1/4) a (1/2) salário", r"até (1/4) de salário",
    r"(?:mais de|acima de) (5) salários", r"(27) capitais", r"pessoas de (60) anos ou mais", r"Passam de (30) minutos",
    r"volta (3) dias ou mais por semana",
]


def conferir_texto(onde: str, texto: str, regras: list[tuple[str, tuple[str, ...]]], fixos: list[str], fatos: dict, exigir_fatos: list[str] = ()) -> list[str]:
    erros, vistos = [], set()
    for rx, esperado in regras:
        achados = list(re.finditer(rx, texto))
        if not achados:
            erros.append(f"{onde}: trecho esperado sumiu: {rx}")
        for m in achados:
            if m.groups() != esperado:
                erros.append(f"{onde}: '{m.group(0)}' deveria trazer {esperado}")
            vistos |= {m.start(i) for i in range(1, len(m.groups()) + 1)}
    for rx in fixos:
        for m in re.finditer(rx, texto):
            vistos |= {m.start(i) for i in range(1, len(m.groups()) + 1)}
    for m in NUM.finditer(texto):
        if m.start() not in vistos:
            erros.append(f"{onde}: número sem conferência '{texto[max(0, m.start() - 25):m.end() + 15]}'")
    for rx, vale in fatos.items():
        if re.search(rx, texto) and not vale:
            erros.append(f"{onde}: o dado não sustenta '{rx}'")
    erros += [f"{onde}: comparação esperada sumiu: {rx}" for rx in exigir_fatos if not re.search(rx, texto)]
    return erros


P = r"([\d.,]+)%"
I = r"(\d[\d.]*)"


def regras_fichas(n: dict) -> dict:
    """id -> (valor, regras da frase, regras de ressalva e limite, anos fixos, comparacoes obrigatorias)"""
    return {
        "S4-CALOR-01": (n["salas"], [
            (rf"{P} das escolas municipais de Fortaleza tinham ao menos uma sala climatizada", (n["ge1"],)),
            (rf"só {P} das salas eram climatizadas", (n["salas"],))], [], [r"Censo Escolar de (2025)"], [r"Segundo a imprensa"]),
        "S4-CALOR-03": (n["bus"], [
            (rf"{P} de quem vai de ônibus ao trabalho leva mais de 1 hora só na ida", (n["bus"],)),
            (r"É a (\d+)ª maior taxa entre as 27 capitais", (n["bus_rk"],)),
            (rf"([\d,]+) vezes a de quem vai de carro \({P}\)", (n["bus_carro"], n["carro"]))], [], [], []),
        "S4-CALOR-04": (n["pico"], [
            (rf"{P} dos trabalhadores que vivem em domicílio com renda por pessoa de 1/4 a 1/2 salário", (n["pico"],)),
            (rf"É ([\d,]+) vezes a taxa de quem vive em domicílio com mais de 5 salários por pessoa \({P}\)", (n["renda_x"], n["alta"])),
            (rf"Vão de ônibus {P} de quem tem ensino médio e {P} de quem tem superior", (n["medio"], n["sup"]))],
            [(rf"até 1/4 de salário são {P}", (n["menor"],))], [], []),
        "S4-CALOR-05": (n["d2"], [
            (rf"{P} dos moradores de Fortaleza viviam em casas com mais de 2 pessoas", (n["d2"],)),
            (rf"Nordeste \({P}\)", (n["d2_ne"],)), (rf"Brasil \({P}\)", (n["d2_br"],)),
            (rf"{P} viviam em casas com mais de 3", (n["d3"],))], [], [r"Em (2022)"], [r"perto do Nordeste", r"acima do Brasil"]),
        "S4-CALOR-06": (n["soz_n"], [
            (rf"{P} das pessoas de 60 anos ou mais de Fortaleza moravam sozinhas", (n["soz"],)),
            (rf"Brasil \({P}\)", (n["soz_br"],)), (rf"mas são {I} pessoas", (n["soz_n"],))],
            [(rf"no máximo {I} domicílios", (n["bases"],))], [r"Em (2022)"], [r"menos que no Brasil"]),
    }


def regras_report(n: dict) -> list[tuple[str, tuple[str, ...]]]:
    return [
        (rf"{I} das {I} escolas municipais tinham ao menos uma", (n["ge1_n"], n["esc"])),
        (rf"; {I} \({P}\) tinham todas", (n["todas_n"], n["todas"])),
        (rf"{I} das {I} salas em uso", (n["salas_n"], n["salas_d"])),
        (rf"Em 2024, eram {P} das salas", (n["salas24"],)),
        (rf"São {I} de {I} usuários", (n["bus_n"], n["bus_d"])),
        (rf"A taxa é de {P} no Brasil, {P} em Salvador e {P} no Recife", (n["bus_br"], n["bus_ssa"], n["bus_rec"])),
        (rf"Passam de 30 minutos {P}", (n["bus30"],)),
        (rf"São {I} de {I} trabalhadores na faixa de 1/4 a 1/2 salário e {I} de {I} acima de 5 salários", (n["pico_n"], n["pico_d"], n["alta_n"], n["alta_d"])),
        (rf"São {I} moradores em casas com mais de 2 pessoas por dormitório e {I} com mais de 3", (n["d2_n"], n["d3_n"])),
        (rf"Fortaleza \({P}\) passa do Brasil \({P}\), do Nordeste \({P}\), do Recife \({P}\) e de Salvador \({P}\)", (n["d3"], n["d3_br"], n["d3_ne"], n["d3_rec"], n["d3_ssa"])),
        (r"tem a (\d+)ª maior taxa", (n["d3_rk"],)),
        (rf"Mulheres são {P}", (n["mulheres"],)),
        (rf"menor que a do Nordeste \({P}\), do Recife \({P}\) e de Salvador \({P}\): (\d+)ª entre", (n["soz_ne"], n["soz_rec"], n["soz_ssa"], n["soz_rk"])),
        (r"média foi de ([\d,]+) km/h, só ([\d,]+)% abaixo da média de 2016 a 2025 \(([\d,]+) km/h\) e acima de 2022 \(([\d,]+) km/h\)", (n["v26"], n["v_queda"], n["v_base"], n["v22"])),
        (r"recuo foi de ([\d,]+)% \(de ([\d,]+) para ([\d,]+) km/h\)", (n["e_queda"], n["e_base"], n["e26"])),
        (r"que (\d+) capitais\.", (n["soz_acima"],)),
        (rf"rede estadual tinha {P} das salas", (n["salas_est"],)),
        (rf"{I} das {I} escolas públicas ativas declararam", (n["agua_n"], n["agua_d"])),
        (rf"agora batem: {P}, ([\d,]+) vezes, {I} moradores e {P} em Salvador", (n["todas"], n["bus_carro"], n["d2_n"], n["d3_ssa"])),
        (r"Plantamos (\d+) erros em cópia externa, entre eles os (\d+) do auditor", (str(len(MUTACOES)), str(sum(k.startswith("AUDITOR") for k in MUTACOES)))),
    ]


FIXOS_REPORT = FIXOS + [
    r"Capítulo (1)\)", r"Consulta:\*\* (29/12/2026)", r"As (5) fichas", r"pula a (02)", r"\((0[13456])\)\.\*\*", r"(?:Em|de|em|a|agosto de) (20(?:16|22|24|25|26))\b",
    r"mais (71) escolas", r"relatou (35,5)% das escolas", r"queda de (12)%", r"de (1)º/(11) a (22/12)", r"modelo ERA(5)",
    r"páginas (54) e (55) do PDF", r"SHA-(256)", r"ficha (02) \(água\)", r"[aA] (0[13456]) ", r"mais de (1) hora",
]


# --------------------------------------------------------------------------- verificacao
def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def verificar(data: Path, report: Path) -> list[str]:
    erros: list[str] = []
    manifesto = json.loads((data / "manifesto.json").read_text(encoding="utf-8"))
    for item in manifesto["itens"]:
        if "arquivo_raw" in item and sha256_file(data / item["arquivo_raw"]) != item["sha256"]:
            erros.append(f"SHA-256 divergente em {item['arquivo_raw']}")
    if "Gemini" not in manifesto.get("autoria", {}).get("construcao", "") or not manifesto.get("correcoes"):
        erros.append("manifesto sem autoria ou sem correções")

    lidos = {}
    for nome, (calc, chave) in TABELAS.items():
        lidos[nome] = ler_csv(data / nome)
        erros += conferir_csv(nome, lidos[nome], calc(data / "raw"), chave)
    n = numeros(lidos)

    fichas = json.loads((data / "fichas.json").read_text(encoding="utf-8"))
    if [f["id"] for f in fichas] != IDS:
        return erros + [f"fichas inesperadas: {[f['id'] for f in fichas]}"]
    md = report.read_text(encoding="utf-8")
    ini, fim = md.index("<!-- fichas:inicio"), md.index("<!-- fichas:fim -->")
    tabela = md[ini:fim]
    for f in fichas:
        i = f["id"]
        if CAMPOS - set(f):
            erros.append(f"{i}: faltam campos {sorted(CAMPOS - set(f))}")
        if len(f["ressalva_curta"]) > 90:
            erros.append(f"{i}: ressalva_curta com {len(f['ressalva_curta'])} letras")
        if not (data / Path(f["dados"]).name).exists():
            erros.append(f"{i}: CSV ausente")
        valor, regras, regras_extra, anos, fatos = regras_fichas(n)[i]
        if float(valor.replace(".", "").replace(",", ".")) != float(f["valor"]):
            erros.append(f"{i}: valor {f['valor']} deveria ser {valor}")
        erros += conferir_texto(f"{i} frase", f["frase"], regras, FIXOS + anos, n["fatos"], fatos)
        erros += conferir_texto(f"{i} ressalva e limite", f["ressalva_curta"] + "\n" + f["limite"], regras_extra,
                                FIXOS + [r"Censo Escolar de (2025)", r"Retrato de (2025)"], n["fatos"])
        erros += conferir_texto(f"{i} unidade", f["unidade"], [], FIXOS, {})
        if f["periodo"] != ("2025" if i == "S4-CALOR-01" else "2022"):
            erros.append(f"{i}: período {f['periodo']}")
        if re.search(r"busca ativa|funcionou na hora|baldeação|dormem em quartos", f["frase"] + f["ressalva_curta"]):
            erros.append(f"{i}: expressão reprovada na auditoria")
        if f"| **{i}** | {f['frase']} | {f['ressalva_curta']} |" not in tabela:
            erros.append(f"{i}: a tabela do report não repete a ficha")
    if tabela.count("S4-CALOR-") != len(IDS):
        erros.append("tabela do report com fichas a mais ou a menos")

    corpo = md[:ini] + md[fim:]
    corpo = re.sub(r"\]\([^)\s]*\)", "]", corpo)  # tira os enderecos
    erros += conferir_texto("report", corpo, regras_report(n), FIXOS_REPORT, n["fatos"])

    local = re.compile(r"[A-Za-z]:[/\\]Users|/home/|AppData", re.I)
    for p in [*data.glob("*.json"), *data.glob("*.csv"), report]:
        if local.search(p.read_text(encoding="utf-8")):
            erros.append(f"caminho local em {p.name}")
    return erros


# --------------------------------------------------------------------------- erros plantados
def troca(arquivo: str, de: str, para: str):
    def f(data: Path, report: Path) -> None:
        p = report if arquivo == "report" else data / arquivo
        t = p.read_text(encoding="utf-8")
        assert de in t, f"mutação não se aplica: {de}"
        p.write_text(t.replace(de, para, 1), encoding="utf-8")
    return f


def celula(nome: str, chave: str, valor: str, col: str, delta: float):
    def f(data: Path, report: Path) -> None:
        d = ler_csv(data / nome)
        linha = d[chave].astype(str) == valor
        assert linha.any()
        d.loc[linha, col] += delta
        d.to_csv(data / nome, index=False)
    return f


ONI, CASA, FJ = "deslocamento_onibus_capitais_2022.csv", "domicilios_calor_capitais_2022.csv", "fichas.json"
# nome -> (como plantar, trecho que tem de aparecer no motivo)
MUTACOES = {
    "AUDITOR_1_salas_na_frase_01": (troca(FJ, "só 25,5% das salas", "só 52,5% das salas"), "S4-CALOR-01 frase"),
    "AUDITOR_2_brasil_na_frase_05": (troca(FJ, "Brasil (18,0%)", "Brasil (13,0%)"), "S4-CALOR-05 frase"),
    "AUDITOR_3_percentual_no_csv_onibus": (celula(ONI, "codigo", FOR, "pct_onibus_gt1h", 3), "pct_onibus_gt1h"),
    "AUDITOR_4_idosos_no_csv": (celula(CASA, "codigo", FOR, "idosos_sozinhos", 1000), "idosos_sozinhos"),
    "B1_escolas_com_todas_no_report": (troca("report", "41 (12,9%)", "41 (12,8%)"), "report"),
    "B1_carro_no_report": (troca("report", "5,3 vezes, 478", "5,4 vezes, 478"), "report"),
    "B1_moradores_no_report": (troca("report", "São 478.948", "São 480.706"), "report"),
    "B1_salvador_no_report": (troca("report", "Salvador (3,8%)", "Salvador (3,9%)"), "report"),
    "posicao_na_frase_03": (troca(FJ, "a 5ª maior", "a 3ª maior"), "S4-CALOR-03 frase"),
    "recorte_na_frase_05": (troca(FJ, "com mais de 3.", "com mais de 4."), "S4-CALOR-05 frase"),
    "sentido_na_frase_06": (troca(FJ, "menos que no Brasil", "mais que no Brasil"), "S4-CALOR-06 frase"),
    "numero_novo_sem_conferencia": (troca("report", "de proteção que funcionou", "de proteção, entre 14, que funcionou"), "sem conferência"),
    "tabela_do_report_diferente_da_ficha": (troca("report", "leva mais de 1 hora só na ida. É a 5ª", "leva mais de 2 horas só na ida. É a 5ª"), "não repete a ficha"),
    "vento_no_csv": (celula("teste_vento_sbfz_era5.csv", "ano", "2019", "era5_nov_dez22_kmh", 0.5), "era5_nov_dez22_kmh"),
    "valor_da_ficha_06": (troca(FJ, '"valor": 52396', '"valor": 52936'), "S4-CALOR-06: valor"),
    "sha256_no_manifesto": (troca("manifesto.json", '"sha256": "711b', '"sha256": "000b'), "SHA-256"),
}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.perf_counter()
    erros = verificar(DATA_DIR, REPORT)
    if erros:
        print("FALHA NA VERIFICAÇÃO:")
        for e in erros:
            print("  -", e)
        sys.exit(1)
    print("Verificação independente: OK, 0 erros.")
    pegos = 0
    for nome, (plantar, motivo) in MUTACOES.items():
        with tempfile.TemporaryDirectory(prefix="calor_") as tmp:
            data, report = Path(tmp) / "calor", Path(tmp) / "calor.md"
            shutil.copytree(DATA_DIR, data)
            shutil.copy(REPORT, report)
            plantar(data, report)
            certos = [e for e in verificar(data, report) if motivo in e]
        pegos += bool(certos)
        print(f"  [{'PEGO' if certos else 'ESCAPOU'}] {nome}: {certos[0][:150] if certos else ''}")
    print(f"Erros plantados fora do repositório: {pegos}/{len(MUTACOES)} pegos. Tempo: {time.perf_counter() - t0:.1f} s.")
    if pegos != len(MUTACOES):
        sys.exit(1)


if __name__ == "__main__":
    main()

# /// script
# requires-python = ">=3.11"
# dependencies = ["openpyxl==3.1.5", "pypdf==5.1.0"]
# ///
"""Teste independente da frente chuva (Sprint 4).

1. Rele as fontes brutas sem pandas e sem importar os outros scripts.
2. Confere cada celula dos CSVs publicados e cada valor de resumo_analise.json.
3. Confere cada numero das fichas e do report, na ordem em que aparece, e as palavras que dependem do dado.
4. Planta erros em memoria: os do auditor, os do construtor e a troca de cada numero e de cada celula, um por vez.
Nada e gravado no repositorio.
"""
from __future__ import annotations

import copy
import csv
import datetime as dt
import html
import io
import json
import re
import time
import zipfile
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CHUVA = ROOT / "data" / "sprint4" / "chuva"
RAW = CHUVA / "raw"
DADOS_RAW = ROOT / "data" / "sprint4" / "dados" / "raw"
FUNCEME = ROOT / "data" / "sprint3" / "d_dengue" / "raw" / "20261229T190522Z" / "funceme_postos.zip"
CENSO = ROOT / "data" / "sprint3" / "a_grade" / "raw" / "20261229T185311Z"
REPORT = ROOT / "reports" / "sprint4" / "chuva.md"
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
         "agosto", "setembro", "outubro", "novembro", "dezembro"]
CAMPOS = {"id", "capitulo", "frase", "valor", "unidade", "periodo", "lugar", "tipo", "forca", "limite",
          "fonte_nome", "fonte_url", "consulta", "licenca", "ressalva_curta", "dados"}


class Falha(Exception):
    pass


def exigir(cond: bool, msg: str) -> None:
    if not cond:
        raise Falha(msg)


# --------------------------------------------------------------------------- leitura das fontes
def tabelas(nome: str) -> list[list[list[str]]]:
    t = (RAW / nome).read_text("utf-8", errors="ignore")
    limpa = lambda c: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", c))).strip()
    return [[[limpa(c) for c in re.findall(r"(?is)<t[hd][^>]*>(.*?)</t[hd]>", tr)]
             for tr in re.findall(r"(?is)<tr[^>]*>(.*?)</tr>", tb)]
            for tb in re.findall(r"(?is)<table[^>]*>(.*?)</table>", t)]


def inteiro(s: str) -> int | None:
    s = s.replace(".", "").strip()
    return int(s) if s.isdigit() else None


def fonte_chamados() -> dict:
    with (DADOS_RAW / "copdc_2025.csv").open(encoding="utf-8-sig") as f:
        cop = {l["Ocorrências"].strip(): l for l in csv.DictReader(f) if (l["Ocorrências"] or "").strip()}
    tipos = {"alagamento": "Alagamento", "risco_desabamento": "R. Desabamento",
             "desabamento": "Desabamento", "inundacao": "Inundação"}
    copdc = {k: [int(cop[v][m.capitalize()]) for m in MESES] for k, v in tipos.items()}
    total = [int(cop["Total"][m.capitalize()]) for m in MESES]
    arq = {"alagamento": "alagamento", "risco_desabamento": "risco_desab", "desabamento": "desabamento", "inundacao": "inundacao"}
    orc: dict[str, dict[int, list[int | None]]] = {}
    for k, a in arq.items():
        for linha in tabelas(f"orc_analise_ocorr_{a}.html")[3][1:]:
            ano, mes = map(int, linha[0].split("-"))
            orc.setdefault(k, {}).setdefault(ano, [None] * 12)[mes - 1] = inteiro(linha[2])
    todas = tabelas("orc_analise_ocorr_todas.html")
    ultimo = {int(l[0]): l[2] for l in todas[1][1:]}
    por_ano = {int(l[0]): inteiro(l[1]) for l in todas[1][1:]}
    tip = {l[0]: (inteiro(l[2]), inteiro(l[1])) for l in todas[5][1:]}  # (2025, 2026)
    return {"copdc": copdc, "copdc_total": total, "orc": orc, "ultimo": ultimo, "por_ano": por_ano, "tip": tip,
            "copdc_total_ano": int(cop["Total"]["Total"])}


def fonte_limpeza() -> dict:
    ano, texto = {}, ""
    for a in (2024, 2025, 2026):
        nome = f"orc_rh_{a}.html"
        cab, *linhas = tabelas(nome)[0]
        exigir(cab == ["Mês", str(a), str(a - 1)], f"{nome}: cabecalho mudou")
        texto = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"(?is)<script.*?</script>", " ", (RAW / nome).read_text("utf-8"))))
        n, tot = map(int, re.search(rf"(\d+) de (\d+) recursos em {a}", texto).groups())
        ano[a] = {"mensal": [int(l[1]) for l in linhas], "anterior": [int(l[2]) for l in linhas], "locais": n, "rede": tot,
                  **{k.lower().replace("í", "i"): int(re.search(rf"{k} (\d+) \(", texto).group(1)) for k in ("Manual", "Mecanizada", "Híbrida")}}
    rotulos = {"em_dia": "Em dia", "em_andamento": "Em andamento", "planejada": "Planejada", "prazo_vencido": "Prazo vencido",
               "sem_conclusao": "Sem conclusão registrada", "sem_periodicidade": "Sem periodicidade"}
    sit = {k: int(re.search(rf"{v} (\d+)", texto).group(1)) for k, v in rotulos.items()}
    with (DADOS_RAW / "limpezas_2025_sem_nomes.csv").open(encoding="utf-8-sig") as f:
        return {"ano": ano, "sit": sit, "portal": list(csv.DictReader(f))}


def fonte_chuva() -> dict:
    cod = {"funceme": 47, "pici": 363, "agua_fria": 311, "castelao": 362, "messejana": 364}
    dia: dict[str, dict[dt.date, float]] = {}
    with zipfile.ZipFile(FUNCEME) as z:
        for p, c in cod.items():
            dia[p] = {}
            for l in csv.DictReader(io.StringIO(z.read(f"{c}.txt").decode("latin1")), delimiter=";"):
                a, m = int(l["Anos"]), int(l["Meses"])
                if not 1974 <= a <= 2026:
                    continue
                for d in range(1, 32):
                    v = float(l[f"Dia{d}"])
                    if v < 800:
                        data = dt.date(a, m, d)
                        if data <= dt.date(2026, 12, 26):
                            dia[p][data] = v
    por_mes, ano_v, quadra = {}, {}, {}
    for p, serie in dia.items():
        for d, v in serie.items():
            ano_v.setdefault((p, d.year), []).append(v)
            if d.year == 2025:
                por_mes.setdefault((p, d.month), []).append(v)
            if d.month in (2, 3, 4, 5):
                quadra.setdefault((p, d.year), {})[d] = v
    chuva25 = []
    for m in range(1, 13):
        soma = [sum(por_mes[p, m]) for p in cod if len(por_mes.get((p, m), [])) >= 20]
        chuva25.append((sum(soma) / len(soma), max(max(por_mes[p, m]) for p in cod if (p, m) in por_mes)))
    ok = {k for k, v in quadra.items() if len(v) >= 115}
    media = {}
    for a in range(1974, 2027):
        s = [sum(quadra[p, a].values()) for p in cod if (p, a) in ok]
        if s:
            media[a] = sum(s) / len(s)
    base = sorted(media[a] for a in range(1991, 2021) if a in media)

    def tercil(q: float) -> float:
        pos = (len(base) - 1) * q
        i = int(pos)
        return base[i] + (pos - i) * (base[min(i + 1, len(base) - 1)] - base[i])

    t1, t2 = tercil(1 / 3), tercil(2 / 3)
    tres = ("pici", "castelao", "agua_fria")
    linhas = []
    for a, mm in media.items():
        l: dict = {"ano": a, "classe_quadra": "seca" if mm <= t1 else "normal" if mm <= t2 else "chuvosa", "quadra_mm_media": mm,
                   "n_postos_validos": sum((p, a) in ok for p in cod), "painel_3postos_completo": int(all((p, a) in ok for p in tres)),
                   "max_dia_quadra_qualquer_posto_mm": max(max(quadra[p, a].values()) for p in cod if (p, a) in quadra)}
        for p in cod:
            v = list(quadra[p, a].values()) if (p, a) in ok else None
            l[f"dias50_quadra_{p}"] = sum(x >= 50 for x in v) if v else None
            l[f"dias100_quadra_{p}"] = sum(x >= 100 for x in v) if v else None
            l[f"max_dia_quadra_{p}_mm"] = max(v) if v else None
            av = ano_v.get((p, a), [])
            l[f"dias50_ano_{p}"] = sum(x >= 50 for x in av) if len(av) >= 300 else None
        if l["painel_3postos_completo"]:
            datas = set().union(*(quadra[p, a] for p in tres))
            mx = [max(quadra[p, a].get(d, -1) for p in tres) for d in datas]
            l["dias50_quadra_algum_3postos"], l["dias100_quadra_algum_3postos"] = sum(x >= 50 for x in mx), sum(x >= 100 for x in mx)
            l["media_dias50_quadra_3postos"] = sum(l[f"dias50_quadra_{p}"] for p in tres) / 3
        else:
            l["dias50_quadra_algum_3postos"] = l["dias100_quadra_algum_3postos"] = l["media_dias50_quadra_3postos"] = None
        linhas.append(l)
    return {"chuva25": chuva25, "linhas": linhas, "tercis": [t1, t2]}


def ler_setores(nome: str, colunas: list[str]) -> dict[str, list[str]]:
    """Le so as linhas de Fortaleza: o arquivo e nacional, entao filtra antes de separar as colunas."""
    with zipfile.ZipFile(CENSO / nome) as z, z.open(next(n for n in z.namelist() if n.endswith(".csv"))) as f:
        cab = next(csv.reader([f.readline().decode("utf-8-sig")], delimiter=";"))
        meus = [l.decode("utf-8", errors="ignore") for l in f if l.startswith((b"2304400", b'"2304400'))]
    nomes = [c.lower() for c in cab]
    i_set, idx = nomes.index("cd_setor"), [nomes.index(c.lower()) for c in colunas]
    return {l[i_set]: [l[i].strip() for i in idx] for l in csv.reader(meus, delimiter=";")}


def fonte_bueiro_entorno() -> dict:
    return ler_setores("Agregados_por_setores_entorno_moradores_BR.zip", ["V05210", "V05209", "V05211"])


def fonte_bueiro_basico() -> dict:
    return ler_setores("Agregados_por_setores_basico_BR_20260520.zip", ["CD_FCU"])


def fonte_bueiro_renda() -> dict:
    return ler_setores("Agregados_por_setores_renda_responsavel_BR_20260508_csv.zip", ["V06004"])


def fonte_esgoto() -> list[dict]:
    import openpyxl

    with zipfile.ZipFile(RAW / "sinisa_esgoto_2023.zip") as z:
        nome = next(n for n in z.namelist() if "Gestao Tecnica Esgoto_Base Municipal" in n)
        wb = openpyxl.load_workbook(io.BytesIO(z.read(nome)), read_only=True, data_only=True)
    cab, out = None, []
    for l in wb[wb.sheetnames[0]].iter_rows(values_only=True):
        if cab is None:
            cab = list(l) if str(l[0] or "").strip().lower() == "cod_ibge" else None
        elif str(l[4] or "").strip() == "Sim":
            out.append(dict(zip(cab, l)))
    return [{k: d.get(k) for k in ("cod_IBGE", "Município", "UF", "CAD0006", "GTE0003", "GTE0004", "GTE0005", "GTE0006",
                                   "GTE0010", "GTE0014", "GTE0015", "GTE1002", "GTE1014")} for d in out]


def fonte_mapas() -> dict:
    pir, lag = (json.loads((RAW / f"fm_{n}_alagamento.geojson").read_text("utf-8"))["features"] for n in ("pirambu", "lagamar"))
    t = re.sub(r"<[^>]+>", " ", (RAW / "orc_analise_ocorr_alagamento.html").read_text("utf-8"))
    loc = re.search(r"localização válida para o mapa\s+([\d.]+)\s*/\s*([\d.]+)", t)
    sidra = json.loads((RAW / "ibge_sidra_6591_fortaleza.json").read_text("utf-8"))
    sem = next(int(list(x["series"][0]["serie"].values())[0]) for v in sidra if v["unidade"] == "Pessoas" for x in v["resultados"]
               if any("Não existe" in n for c in x["classificacoes"] for n in c["categoria"].values()))
    # Uma categoria por vez: as outras duas classificacoes ficam em "Total"
    cats = [([n for c in x["classificacoes"] for n in c["categoria"].values() if n != "Total"], int(list(x["series"][0]["serie"].values())[0]))
            for v in sidra if v["unidade"] == "Pessoas" for x in v["resultados"]]
    amostra = json.loads((RAW / "sefin_alagados_2023_sample.json").read_text("utf-8"))["features"]
    pagina = (RAW / "sefin_alagados_2023_page.html").read_text("utf-8", errors="ignore")
    return {"sidra": {n[0] if n else "Total": v for n, v in cats}, "sefin": len(amostra), "sefin_classes": sorted({x["properties"]["CLASSE"] for x in amostra}),
            "sefin_hidro": "Aerolevantamento_2023_Hidrografia" in pagina, "pir": len(pir), "sem": sum(f["properties"]["descricao"] == "sem informação" for f in pir), "lag": len(lag),
            "anos": {f["properties"]["ano_ref"] for f in pir + lag}, "loc": [inteiro(g) for g in loc.groups()], "sidra_sem": sem}


# --------------------------------------------------------------------------- tabelas e fatos esperados
def montar(f: dict) -> tuple[dict[str, list[dict]], dict]:
    c, li, ch, mp = f["chamados"], f["limpeza"], f["chuva"], f["mapas"]
    T: dict[str, list[dict]] = {}
    completos = [a for a, u in c["ultimo"].items() if u.endswith("/12") and int(u[:2]) >= 28]
    media8 = lambda k, i: sum(c["orc"][k][a][i] for a in completos) / len(completos)
    ks = ("alagamento", "risco_desabamento", "desabamento", "inundacao")
    T["ocorrencias_chuva_mensal.csv"] = [
        {"mes_num": i + 1, "mes": MESES[i][:3].capitalize(), "chuva_funceme_2025_mm": ch["chuva25"][i][0],
         "chuva_max_dia_2025_mm": ch["chuva25"][i][1], "copdc_2025_total": c["copdc_total"][i],
         **{f"copdc_2025_{k}": c["copdc"][k][i] for k in ks}, **{f"orc_media8anos_{k}": media8(k, i) for k in ks}}
        for i in range(12)]
    picos = []
    for a in sorted(c["ultimo"]):
        al, ri = ([v for v in c["orc"][k][a]] for k in ks[:2])
        va, vr = [v for v in al if v is not None], [v for v in ri if v is not None]
        pa, pr = al.index(max(va)) + 1, ri.index(max(vr)) + 1
        picos.append({"ano": a, "base_completa": int(a in completos), "ultimo_registro": c["ultimo"][a],
                      "chamados_alagamento": sum(va), "mes_pico_alagamento": pa, "chamados_no_pico_alagamento": max(va),
                      "chamados_risco_desabamento": sum(vr), "mes_pico_risco_desabamento": pr,
                      "chamados_no_pico_risco_desabamento": max(vr),
                      "pico_alagamento_veio": None if a not in completos else "antes" if pa < pr else "depois" if pa > pr else "mesmo mes"})
    T["picos_chamados_por_ano.csv"] = picos

    A = li["ano"]
    portal = li["portal"]
    data = lambda s: dt.date.fromisoformat(s[:10]) if s else None
    ultimo = max(data(l["INÍCIO"]) for l in portal if l["INÍCIO"])
    conc = [data(l["TÉRMINO"]) for l in portal if l["SITUAÇÃO"].strip().upper() == "CONCLUÍDA" and l["TÉRMINO"]]
    ini = [data(l["INÍCIO"]) for l in portal if l["INÍCIO"]]
    no_mes = lambda ds, m: sum(d.year == 2025 and d.month == m for d in ds) if m <= ultimo.month else None
    T["limpeza_canais_comparativo.csv"] = [
        {"mes_num": m, "mes": MESES[m - 1][:3].capitalize(), "orc_2024_conclusoes": A[2024]["mensal"][m - 1],
         "orc_2025_conclusoes_ano": A[2025]["mensal"][m - 1], "orc_2025_conclusoes_ate_29dez": A[2026]["anterior"][m - 1],
         "orc_2026_conclusoes_ate_29dez": A[2026]["mensal"][m - 1], "portal_2025_inicios": no_mes(ini, m),
         "portal_2025_concluidas_fim": no_mes(conc, m)} for m in range(1, 13)]
    notas = {2023: "painel mostra zero em todos os meses; pode ser falta de registro", 2024: "ano inteiro",
             2025: "ano inteiro", 2026: "ate 29/12/2026"}
    T["limpeza_por_ano.csv"] = []
    for a in (2023, 2024, 2025, 2026):
        m = A[a]["mensal"] if a > 2023 else A[2024]["anterior"]
        x = A.get(a)
        T["limpeza_por_ano.csv"].append({
            "ano": a, "conclusoes": sum(m), "conclusoes_jan": m[0], "conclusoes_fev_mai": sum(m[1:5]),
            "conclusoes_mai_set": sum(m[4:9]), "conclusoes_out_dez": sum(m[9:]), "locais_com_conclusao": x and x["locais"],
            "locais_cadastrados": x and x["rede"], "pct_locais_com_conclusao": x and 100 * x["locais"] / x["rede"], "nota": notas[a]})
    T["situacao_canais_lagoas.csv"] = [{"situacao": k, "locais": v} for k, v in li["sit"].items()]

    T["chuva_extrema_postos_constantes.csv"] = L = ch["linhas"]
    painel = [l for l in L if l["painel_3postos_completo"]]
    s3, n3 = [l for l in painel if l["classe_quadra"] == "seca"], [l for l in painel if l["classe_quadra"] != "seca"]
    tres = ("pici", "castelao", "agua_fria")
    T["chuva_forte_quadras_secas.csv"] = [
        {"ano": l["ano"], "quadra_mm_media": l["quadra_mm_media"], **{f"max_dia_{p}_mm": l[f"max_dia_quadra_{p}_mm"] for p in tres},
         "max_dia_algum_posto_mm": max(l[f"max_dia_quadra_{p}_mm"] for p in tres),
         "teve_dia_50mm": int(l["dias50_quadra_algum_3postos"] > 0), "teve_dia_100mm": int(l["dias100_quadra_algum_3postos"] > 0)}
        for l in s3]

    ent, bas, ren = f["entorno"], f["basico"], f["renda"]
    setores = []
    for s, (nao, sim, nd) in ent.items():
        n = [int(v) for v in (nao, sim, nd)] if nao.isdigit() else None
        r = ren[s][0].replace(",", ".")
        setores.append((s, n, bas[s][0] not in ("", "."), float(r) if re.match(r"^\d", r) else None))
    com = sorted((x for x in setores if x[3] is not None), key=lambda x: (x[3], x[0]))
    pop = sum(sum(x[1]) for x in com)
    quintos: list[list] = [[] for _ in range(5)]
    ac = 0
    for x in com:
        ac += sum(x[1])
        quintos[next(i for i in range(5) if ac * 5 <= pop * (i + 1))].append(x)

    def linha(rec: str, g: str, xs: list) -> dict:
        v = [x for x in xs if x[1]]
        t = [sum(x[1][i] for x in v) for i in range(3)]
        p = sum(t)
        return {"recorte": rec, "grupo": g, "setores": len(xs), "moradores_entorno": p, "sem_bueiro": t[0], "com_bueiro": t[1],
                "nao_declarado": t[2], "pct_sem_bueiro": 100 * t[0] / p,
                "renda_media_ponderada_rs": sum(x[3] * sum(x[1]) for x in v if x[3]) / sum(sum(x[1]) for x in v if x[3])}

    semn = [x for x in setores if x[3] is None]
    exigir(all(x[1] is None for x in semn), "setor sem renda com numero de entorno")
    T["bueiro_renda_favela.csv"] = B = [
        linha("total", "Fortaleza (total entorno)", setores),
        linha("favela", "Favelas e Comunidades Urbanas", [x for x in setores if x[2]]),
        linha("favela", "Fora de Favelas e Comunidades Urbanas", [x for x in setores if not x[2]]),
        *(linha("quintil_renda", g, q) for g, q in zip(("Q1_menor_renda", "Q2", "Q3", "Q4", "Q5_maior_renda"), quintos)),
        {"recorte": "quintil_renda", "grupo": "Setores com X na fonte (sem numero publicado)", "setores": len(semn), "moradores_entorno": None,
         "sem_bueiro": None, "com_bueiro": None, "nao_declarado": None, "pct_sem_bueiro": None, "renda_media_ponderada_rs": None}]

    esg = []
    for d in f["esgoto"]:
        at, ina, fa = d["GTE0006"], d["GTE0010"], d["GTE0014"]
        tot = None if None in (at, ina, fa) else at + ina + fa
        af = None if None in (at, fa) else at + fa
        esg.append({"cod_ibge": int(d["cod_IBGE"]), "municipio": d["Município"], "uf": d["UF"], "prestador": d["CAD0006"],
                    "economias_ativas": at, "economias_inativas": ina, "economias_factiveis": fa,
                    "economias_factiveis_com_tratamento": d["GTE0015"], "economias_rede_disponivel_total": tot,
                    "pct_factiveis_sobre_disponivel": 100 * fa / tot if tot else None,
                    "pct_factiveis_sobre_ativas_mais_factiveis": 100 * fa / af if af else None,
                    "ligacoes_ativas": d["GTE0003"], "ligacoes_inativas": d["GTE0004"], "conexoes_factiveis": d["GTE0005"],
                    "volume_coletado_mil_m3": d["GTE1002"], "volume_tratado_mil_m3": d["GTE1014"]})
    T["esgoto_factiveis_capitais.csv"] = esg
    T["mapas_alagamento_abertos.csv"] = [
        {"mapa": "Pirambu (Fortaleza em Mapas)", "periodo": "2019", "marcacoes": mp["pir"], "sem_descricao": mp["sem"], "total_na_base": None},
        {"mapa": "Lagamar (Fortaleza em Mapas)", "periodo": "2019", "marcacoes": mp["lag"], "sem_descricao": None, "total_na_base": None},
        {"mapa": "Chamados de alagamento (Observatorio)", "periodo": "2017-2026", "marcacoes": mp["loc"][0], "sem_descricao": None, "total_na_base": mp["loc"][1]}]
    exigir(mp["anos"] == {2019}, "ano das marcacoes mudou")

    # Fatos usados nas frases
    des = [a + b for a, b in zip(c["copdc"]["risco_desabamento"], c["copdc"]["desabamento"])]
    al = c["copdc"]["alagamento"]
    ordem = [p["pico_alagamento_veio"] for p in picos if p["pico_alagamento_veio"]]
    a25, a26 = sum(A[2026]["anterior"]), sum(A[2026]["mensal"])
    canais = [l for l in portal if l["TRH"].strip().upper() == "CANAL"]
    antes_fev = [l for l in canais if l["TÉRMINO"] and data(l["INÍCIO"]) <= data(l["TÉRMINO"]) < dt.date(2025, 2, 1)]
    posto = {p: [l for l in L if l["classe_quadra"] == "seca" and l[f"dias100_quadra_{p}"] is not None] for p in tres}
    secas = [l for l in L if l["classe_quadra"] == "seca"]
    F = next(e for e in esg if e["cod_ibge"] == 2304400)
    pos = [e for e in esg if e["economias_factiveis"]]
    pq = [b["pct_sem_bueiro"] for b in B[3:8]]
    maior = lambda k: 1 + sum(e[k] > F[k] for e in pos)
    fatos = {
        "al_fev": al[1], "al": sum(al), "al_jan": al[0], "des_jan": des[0], "des_fev": des[1], "des_mar": des[2],
        "des_pct": 100 * sum(des) / c["copdc_total_ano"], "pico_al_fev": al.index(max(al)) == 1, "pico_des_mar": des.index(max(des)) == 2,
        "ordem": [ordem.count("antes"), len(ordem), ordem.count("mesmo mes"), ordem.count("depois")], "picos": picos, "tip": c["tip"],
        "l25": a25, "l26": a26, "queda": 100 * (a26 - a25) / a25, "anos": {x["ano"]: x for x in T["limpeza_por_ano.csv"]}, "sit": li["sit"],
        "manual": A[2025]["manual"], "portal_n": len(portal), "portal_manual": sum(l["TIPO DE LIMPEZA"].strip().upper() == "MANUAL" for l in portal),
        "canais": len(canais), "canais_fev": len(antes_fev), "portal_fim": ultimo,
        "s3": s3, "s3_50": sum(l["dias50_quadra_algum_3postos"] > 0 for l in s3), "s3_100": sum(l["dias100_quadra_algum_3postos"] > 0 for l in s3),
        "painel": (painel[0]["ano"], painel[-1]["ano"]), "sem100": [l["ano"] for l in s3 if not l["dias100_quadra_algum_3postos"]],
        "n3": len(n3), "n3_100": sum(l["dias100_quadra_algum_3postos"] > 0 for l in n3),
        "posto": {p: (sum(l[f"dias100_quadra_{p}"] > 0 for l in v), len(v)) for p, v in posto.items()},
        "r009": (sum(l["max_dia_quadra_qualquer_posto_mm"] >= 100 for l in secas), len(secas)),
        "b": B[0], "fav": B[1]["pct_sem_bueiro"], "pq": pq, "sem_x": len(semn), "dif": mp["sidra_sem"] - B[0]["sem_bueiro"],
        "esg": F, "vazias": sum(e["economias_factiveis"] is None for e in esg), "zeros": sum(e["economias_factiveis"] == 0 for e in esg),
        "pos": len(pos), "rk_abs": maior("economias_factiveis"), "rk_pct": maior("pct_factiveis_sobre_ativas_mais_factiveis"), "mp": mp,
    }
    return T, fatos


def fonte_glossario() -> bool:
    """O verbete GTE0014 diz que nao ha correspondencia no SNIS? Le so a pagina do verbete e a seguinte: o PDF inteiro demora."""
    from pypdf import PdfReader

    t = "".join((pg.extract_text() or "") + "\n" for pg in PdfReader(RAW / "sinisa_esgoto_glossario.pdf").pages[41:43])
    exigir("GTE0014" in t, "glossario: o verbete GTE0014 mudou de pagina")
    return "Não há correspondência no SNIS" in t.split("GTE0014", 1)[1][:600]


def resumo_esperado(f: dict, T: dict, fa: dict) -> dict:
    """resumo_analise.json inteiro, refeito das fontes. Quem mudar um valor la precisa mudar a fonte."""
    c, li, ch, mp = f["chamados"], f["limpeza"], f["chuva"], f["mapas"]
    cop, tot = c["copdc"], c["copdc_total_ano"]
    al, ri, de = cop["alagamento"], cop["risco_desabamento"], cop["desabamento"]
    par = [a + b for a, b in zip(ri, de)]
    picos, A, portal = T["picos_chamados_por_ano.csv"], li["ano"], li["portal"]
    cheio = [p["ano"] for p in picos if p["base_completa"]]
    mensal = T["ocorrencias_chuva_mensal.csv"]

    def pico8(k: str) -> dict:
        m = max(mensal, key=lambda l: l[f"orc_media8anos_{k}"])
        return {"mes": m["mes"], "media": round(m[f"orc_media8anos_{k}"], 1)}

    col = lambda k: dict(Counter(l[k].strip().upper() for l in portal))
    dia = lambda s: dt.date.fromisoformat(s[:10]) if s else None
    canais = [(dia(l["INÍCIO"]), dia(l["TÉRMINO"])) for l in portal if l["TRH"].strip().upper() == "CANAL"]
    fev, jun = dt.date(2025, 2, 1), dt.date(2025, 6, 1)
    execucao = lambda a: {k: A[a][k] for k in ("manual", "mecanizada", "hibrida")}
    cobertura = lambda a: {"pct": round(100 * A[a]["locais"] / A[a]["rede"], 1), "atendidos": A[a]["locais"], "total": A[a]["rede"]}
    por_ano = {str(x["ano"]): {k: round(v, 1) if isinstance(v, float) else v for k, v in x.items()} for x in T["limpeza_por_ano.csv"]}
    s24, s25 = sum(A[2024]["mensal"]), sum(A[2025]["mensal"])

    L = ch["linhas"]
    secas = [l for l in L if l["classe_quadra"] == "seca"]
    com = lambda ls, k, n=1: sum(l[k] >= n for l in ls)
    media = lambda ls, k: round(sum(l[k] for l in ls) / len(ls), 2)

    def posto(p: str) -> dict:
        v = [l for l in L if l[f"dias50_quadra_{p}"] is not None]
        s = [l for l in v if l["classe_quadra"] == "seca"]
        return {"anos_validos": len(v), "periodo": f"{v[0]['ano']}-{v[-1]['ano']}", "secas_validas": len(s),
                "secas_com_50mm": com(s, f"dias50_quadra_{p}"), "secas_com_100mm": com(s, f"dias100_quadra_{p}"),
                "media_dias50_secas": media(s, f"dias50_quadra_{p}"), "media_dias50_todos": media(v, f"dias50_quadra_{p}")}

    painel = [l for l in L if l["painel_3postos_completo"]]
    s3, n3 = [l for l in painel if l["classe_quadra"] == "seca"], [l for l in painel if l["classe_quadra"] != "seca"]
    B, F = T["bueiro_renda_favela.csv"], fa["esg"]
    pct = lambda i: round(B[i]["pct_sem_bueiro"], 2)
    cem = [l["ano"] for l in secas if l["max_dia_quadra_qualquer_posto_mm"] >= 100]
    exigir(mp["anos"] == {2019}, "ano das marcacoes mudou")
    return {
        "1_ocorrencias": {
            "copdc_2025_total": tot, "copdc_2025_alagamento": sum(al), "copdc_2025_alagamento_fev": al[1],
            "copdc_2025_alagamento_fev_pct": round(100 * al[1] / sum(al), 1), "copdc_2025_risco_desabamento": sum(ri),
            "copdc_2025_desabamento": sum(de), "copdc_2025_desab_conj": sum(par), "copdc_2025_desab_conj_pct": round(100 * sum(par) / tot, 1),
            "copdc_2025_desab_conj_mar": par[2], "copdc_2025_rdes_jun_dez": sum(ri[5:]), "copdc_2025_rdes_jun_dez_pct": round(100 * sum(ri[5:]) / sum(ri), 1),
            "copdc_2025_inundacao_abr": cop["inundacao"][3], "chuva_fev_2025_mm": round(ch["chuva25"][1][0], 1), "chuva_mar_2025_mm": round(ch["chuva25"][2][0], 1),
            "orc_anos_total": len(picos), "orc_anos_completos": cheio,
            "orc_anos_parciais": [{"ano": a, "ultimo": c["ultimo"][a], "chamados": c["por_ano"][a]} for a in sorted(c["ultimo"]) if a not in cheio],
            "orc_2025_total": c["por_ano"][2025], "orc_2026_total": c["por_ano"][2026],
            "orc_tipologia_2025_2026": {k: {"c2025": a, "c2026": b} for k, (a, b) in c["tip"].items()},
            "orc_pico_8anos": {k: pico8(k) for k in ("alagamento", "risco_desabamento", "desabamento", "inundacao")}, "orc_picos_por_ano": picos,
            "orc_ordem_contagem": {"antes": fa["ordem"][0], "mesmo mes": fa["ordem"][2], "depois": fa["ordem"][3]},
            "copdc_2025_desab_conj_jan": par[0], "copdc_2025_desab_conj_fev": par[1], "copdc_2025_alagamento_jan": al[0]},
        "2_limpezas": {
            "portal_total": len(portal), "portal_por_trh": col("TRH"), "portal_por_tipo": col("TIPO DE LIMPEZA"), "portal_por_situacao": col("SITUAÇÃO"),
            "portal_ultima_data_ini": fa["portal_fim"].isoformat(),
            "portal_erro_data_fim_antes_ini": sum(bool(l["INÍCIO"] and l["TÉRMINO"]) and dia(l["TÉRMINO"]) < dia(l["INÍCIO"]) for l in portal),
            "portal_canais_total": len(canais), "portal_canais_ini_antes_fev": sum(bool(i) and i < fev for i, _ in canais), "portal_canais_fim_antes_fev": fa["canais_fev"],
            "portal_canais_ini_fev_mai": sum(bool(i) and fev <= i < jun for i, _ in canais), "portal_canais_ini_pos_mai": sum(bool(i) and i >= jun for i, _ in canais),
            "orc_2024_total": s24, "orc_2025_total_ano": s25, "orc_2025_ate_29dez": fa["l25"], "orc_2026_ate_29dez": fa["l26"], "orc_var_2026_vs_2025_pct": round(fa["queda"], 1),
            "orc_2025_execucao": execucao(2025), "orc_2026_execucao": execucao(2026), "orc_2025_cobertura": cobertura(2025), "orc_2026_cobertura": cobertura(2026),
            "orc_situacao_atual_29dez26": li["sit"], "orc_out_dez_2025": sum(A[2026]["anterior"][9:]), "orc_out_dez_2026": sum(A[2026]["mensal"][9:]), "orc_por_ano": por_ano,
            "orc_alta_2025_vs_2024_pct": round(100 * (s25 - s24) / s24, 1), "orc_jan_2025": A[2025]["mensal"][0], "orc_jan_fev_2025": sum(A[2025]["mensal"][:2])},
        "3_chuva_extrema": {
            "limites_tercis_1991_2020_mm": [round(x, 1) for x in ch["tercis"]],
            "rede_variavel_1974_2026": {"total_secas": len(secas), "secas_com_100mm": len(cem), "anos_secas_100mm": cem, "secas_com_50mm": com(secas, "max_dia_quadra_qualquer_posto_mm", 50)},
            "por_posto_constante": {p.upper().replace("_", " "): posto(p) for p in ("pici", "castelao", "agua_fria", "messejana")},
            "painel_3postos_constante": {
                "postos": ["PICI", "CASTELAO", "AGUA FRIA"], "anos_validos": len(painel), "periodo": f"{painel[0]['ano']}-{painel[-1]['ano']}", "secas_validas": len(s3),
                "secas_com_50mm_algum": com(s3, "dias50_quadra_algum_3postos"), "secas_com_100mm_algum": com(s3, "dias100_quadra_algum_3postos"),
                "media_dias50_por_posto_secas": media(s3, "media_dias50_quadra_3postos"), "media_dias50_por_posto_todos": media(painel, "media_dias50_quadra_3postos"),
                "nao_secas_validas": len(n3), "nao_secas_com_100mm_algum": com(n3, "dias100_quadra_algum_3postos"), "secas_sem_100mm": fa["sem100"]}},
        "4_bueiros": {
            "setores_total": B[0]["setores"], "moradores_entorno_setores": B[0]["moradores_entorno"], "sem_bueiro_setores": B[0]["sem_bueiro"], "pct_sem_bueiro_setores": pct(0),
            "sidra_6591_conferencia": mp["sidra"], "dif_setores_vs_sidra_sem_bueiro": -fa["dif"], "favela_pct_sem_bueiro": pct(1), "favela_moradores": B[1]["moradores_entorno"],
            "favela_sem_bueiro": B[1]["sem_bueiro"], "fora_favela_pct_sem_bueiro": pct(2), "q1_pct_sem_bueiro": pct(3), "q5_pct_sem_bueiro": pct(7),
            "pct_por_quinto": {B[i]["grupo"]: pct(i) for i in range(3, 8)}, "setores_com_x_na_fonte": fa["sem_x"]},
        "5_erro_009": {
            "pirambu_sem_descricao": mp["sem"], "observatorio_alagamento_localizados": mp["loc"][0], "observatorio_alagamento_total": mp["loc"][1], "sefin_amostra_feicoes": mp["sefin"],
            "lagamar_features": mp["lag"], "lagamar_ano": 2019, "pirambu_features": mp["pir"], "pirambu_ano": 2019, "sefin_alagados_tag_hidrografia": mp["sefin_hidro"],
            "sefin_alagados_sample_classes": mp["sefin_classes"]},
        "6_esgoto_sinisa": {
            "fortaleza": {k: round(F[k], 2) for k in ("economias_factiveis", "economias_factiveis_com_tratamento", "economias_rede_disponivel_total",
                                                      "pct_factiveis_sobre_disponivel", "pct_factiveis_sobre_ativas_mais_factiveis", "conexoes_factiveis")},
            "capitais_total": len(f["esgoto"]), "capitais_com_factiveis_preenchido_gt0": fa["pos"], "capitais_factiveis_zero": fa["zeros"], "capitais_factiveis_vazio": fa["vazias"],
            "fortaleza_rank_abs_entre_preenchidas": fa["rk_abs"], "fortaleza_rank_pct_entre_preenchidas": fa["rk_pct"], "gte0014_sem_correspondencia_snis": f["glossario"]},
    }


def conferir_resumo(tem, esp, onde: str = "resumo_analise.json") -> None:
    if isinstance(esp, dict):
        exigir(isinstance(tem, dict) and set(tem) == set(esp), f"{onde}: campos diferentes")
        for k in esp:
            conferir_resumo(tem[k], esp[k], f"{onde}/{k}")
    elif isinstance(esp, list):
        exigir(isinstance(tem, list) and len(tem) == len(esp), f"{onde}: tamanho da lista")
        for i, x in enumerate(esp):
            conferir_resumo(tem[i], x, f"{onde}/{i}")
    elif isinstance(esp, (int, float)) and not isinstance(esp, bool):
        exigir(isinstance(tem, (int, float)) and not isinstance(tem, bool) and abs(tem - esp) < 1e-7, f"{onde}: publicado {tem!r}, recalculado {esp!r}")
    else:
        exigir(type(tem) is type(esp) and tem == esp, f"{onde}: publicado {tem!r}, recalculado {esp!r}")


# --------------------------------------------------------------------------- conferencia dos CSVs
def casas(coluna: str) -> int:
    if coluna.startswith(("chuva_", "orc_media", "max_dia", "quadra_mm")) or coluna == "pct_locais_com_conclusao":
        return 1
    return 2 if coluna.startswith(("pct_", "renda_", "volume_", "media_dias50")) else 0


# Tabela que a licenca nao deixa publicar: conferida em raw/, fora do git
FORA_DO_GIT = {"esgoto_factiveis_capitais.csv"}
CHAVE_LIVRE = {"esgoto_factiveis_capitais.csv": "cod_ibge"}


def conferir_csv(nome: str, linhas: list[dict[str, str]], esperado: list[dict]) -> None:
    exigir(len(linhas) == len(esperado), f"{nome}: {len(linhas)} linhas, esperado {len(esperado)}")
    if chave := CHAVE_LIVRE.get(nome):
        linhas, esperado = sorted(linhas, key=lambda l: l[chave]), sorted(esperado, key=lambda l: str(l[chave]))
    for i, (l, e) in enumerate(zip(linhas, esperado), start=1):
        exigir(set(l) == set(e), f"{nome}: colunas diferentes {set(l) ^ set(e)}")
        for k, v in e.items():
            onde = f"{nome}, linha {i}, {k}: publicado {l[k]!r}, recalculado {v!r}"
            if v is None:
                exigir(l[k] == "", onde)
            elif isinstance(v, str):
                exigir(l[k] == v, onde)
            else:
                exigir(re.fullmatch(r"-?\d+(\.\d+)?", l[k]) is not None, onde)
                # Media de chuva no meio (989,15) sobe, como em 02_analisar.py; sem folga nas demais
                sobe = 1e-9 if k == "quadra_mm_media" else 0
                exigir(abs(float(l[k]) - round(v + sobe, casas(k))) < 1e-7, onde)


# --------------------------------------------------------------------------- conferencia dos textos
NUM = re.compile(r"\d+(?:[./]\d+)*(?:,\d+)?")


def mil(n: float) -> str:
    return f"{int(n):,}".replace(",", ".")


def dec(x: float, c: int = 1) -> str:
    return f"{x:.{c}f}".replace(".", ",")


def sem_codigo(t: str) -> str:
    return re.sub(r"`[^`]*`|https?://\S+", " ", t)


def conferir_numeros(onde: str, texto: str, esperado: list) -> None:
    achado, esp = NUM.findall(sem_codigo(texto)), [str(e) for e in esperado]
    for i, (a, e) in enumerate(zip(achado, esp), start=1):
        exigir(a == e, f"{onde}: {i}o numero e {a}, o dado diz {e}")
    exigir(len(achado) == len(esp), f"{onde}: {len(achado)} numeros no texto, esperado {len(esp)}")


def textos_esperados(f: dict) -> tuple[dict, dict, dict]:
    """Numeros na ordem do texto e trechos que ligam numero e palavra."""
    a, e = f["anos"], f["esg"]
    o = f["ordem"]
    ordem = [o[0], o[1], o[2], o[3]]
    pst = [x for p in ("pici", "castelao", "agua_fria") for x in f["posto"][p]]
    alta = dec(100 * (a[2025]["conclusoes"] - a[2024]["conclusoes"]) / a[2024]["conclusoes"], 0)
    n, out, topo = len(f["s3"]), f["pq"][:4], f["pq"][4]
    p0, p1 = f["painel"]
    q3 = dec(f["pq"][2], 2)
    fr = {
        1: [2025, f["al_fev"], f["al"], f["des_fev"], f["des_mar"], dec(f["des_pct"])],
        2: [29, f["l25"], 2025, f["l26"], 2026, dec(-f["queda"]), 2026, f["sit"]["em_andamento"], "29/12", f["sit"]["prazo_vencido"], a[2026]["locais_cadastrados"]],
        3: [2025, a[2025]["locais_com_conclusao"], a[2025]["locais_cadastrados"], a[2025]["conclusoes"], a[2025]["conclusoes_jan"], a[2025]["conclusoes_fev_mai"]],
        4: [n, 3, p0, p1, 50, f["s3_100"], 100],
        5: [2022, dec(f["b"]["pct_sem_bueiro"], 0), mil(f["b"]["sem_bueiro"]), dec(f["fav"], 0), dec(topo, 0), 4, dec(min(out), 0), dec(max(out), 0)],
        7: [2023, mil(e["economias_factiveis"]), dec(e["pct_factiveis_sobre_disponivel"]), mil(e["economias_rede_disponivel_total"])],
    }
    fichas = {
        1: {"frase": fr[1], "limite": [f["des_jan"], f["al_jan"], 2025, *ordem], "unidade": [2025], "periodo": [2025], "ressalva_curta": []},
        2: {"frase": fr[2], "limite": [a[2026]["conclusoes_mai_set"], 2026, a[2025]["conclusoes_mai_set"], 2025, 2026, 2024, a[2024]["conclusoes"], alta, 2024, 2025, 2023],
            "unidade": [2026, 2025, "29/12"], "periodo": [2025, 2026, "29/12"], "ressalva_curta": []},
        3: {"frase": fr[3], "limite": [a[2024]["locais_com_conclusao"], 2024, a[2026]["locais_com_conclusao"], 2026, "29/12", f["canais_fev"], f["canais"], 2025],
            "unidade": [2025, a[2025]["locais_cadastrados"]], "periodo": [2025], "ressalva_curta": []},
        4: {"frase": fr[4], "limite": [100, *pst, 100, 3, *f["sem100"], f["n3_100"], f["n3"], 1991, 2020], "unidade": [50, n], "periodo": [p0, p1], "ressalva_curta": []},
        5: {"frase": fr[5], "limite": [q3, f["sem_x"], f["dif"]], "unidade": [], "periodo": [2022], "ressalva_curta": []},
        7: {"frase": fr[7], "limite": [mil(e["conexoes_factiveis"]), f["vazias"]], "unidade": [], "periodo": [2023], "ressalva_curta": []},
    }
    valores = {1: round(f["des_pct"], 1), 2: round(f["queda"], 1), 3: a[2025]["locais_com_conclusao"], 4: f["s3_50"],
               5: round(f["b"]["pct_sem_bueiro"], 2), 7: e["economias_factiveis"]}
    t = f["tip"]
    m = f["mp"]
    linha_ano = lambda y: [y, *(a[y][k] for k in ("conclusoes", "conclusoes_jan", "conclusoes_mai_set", "conclusoes_out_dez")),
                           *([a[y]["locais_com_conclusao"]] if a[y]["locais_com_conclusao"] is not None else [])]
    tab_secas = [x for l in f["s3"] for x in (l["ano"], *(dec(l[f"max_dia_quadra_{p}_mm"]) for p in ("pici", "castelao", "agua_fria")))]
    report = {
        "Capítulo": ["29/12/2026"],
        "1.": [*fr[1], *ordem, *(p["ano"] for p in f["picos"]), 2026, "16/12", *t["Alagamento"], *map(mil, t["Risco de Desabamento"]), 2025],
        "2.": [*fr[2], 2026, 2026, 2025, alta, 2024, 2025, *(x for y in a for x in linha_ano(y)), 2023, 2026, "29/12", f["portal_n"], 2025,
               f["portal_fim"].strftime("%d/%m"), f["portal_manual"], a[2025]["conclusoes"], f["manual"]],
        "3.": [*fr[3], dec(100 * a[2025]["conclusoes_jan"] / a[2025]["conclusoes"], 0)],
        "4.": [*fr[4], 100, *tab_secas, 100, *pst, 100, f["n3_100"], f["n3"], "009", *f["r009"], 1974],
        "5.": [*fr[5], q3],
        "7.": [*fr[7], mil(e["conexoes_factiveis"]), f["pos"], f["rk_abs"], f["rk_pct"], dec(e["pct_factiveis_sobre_ativas_mais_factiveis"], 2), f["vazias"]],
        "Errata": [6, "009", 2019, m["pir"], m["sem"], m["lag"], 2017, *map(mil, m["loc"])],
        "Como": [a[2025]["locais_com_conclusao"], 2025, dec(topo, 0)],
        "O que mudou": [1, 3, 2, 4, 5, 6, "009", 7],
    }
    return fichas, valores, report


def trechos(f: dict) -> dict[int, list[tuple[bool, str]]]:
    """(o dado permite?, trecho obrigatorio na frase)."""
    a, e = f["anos"], f["esg"]
    return {
        1: [(f["pico_al_fev"], f"{f['al_fev']} dos {f['al']} chamados de alagamento vieram em fevereiro"),
            (f["des_fev"] > f["al_fev"], f"desabamento e risco de desabamento já eram {f['des_fev']} naquele mês"),
            (f["pico_des_mar"], f"chegaram a {f['des_mar']} em março")],
        2: [(f["l26"] < f["l25"], f"caíram de {f['l25']} em 2025 para {f['l26']} em 2026"),
            (a[2026]["conclusoes_out_dez"] == 0, "Nenhuma conclusão aparece de outubro a dezembro de 2026"),
            (True, f"{f['sit']['em_andamento']} locais estavam em andamento"), (True, "tinham prazo vencido")],
        3: [(True, "ao menos uma limpeza concluída"), (True, f"{a[2025]['conclusoes_jan']} terminaram em janeiro"),
            (True, f"{a[2025]['conclusoes_fev_mai']} entre fevereiro e maio, já na estação chuvosa")],
        4: [(f["s3_50"] == len(f["s3"]), "todas tiveram dia de 50 mm ou mais"), (True, f"{f['s3_100']} tiveram dia de 100 mm ou mais em algum posto")],
        5: [(True, "viviam em trecho de rua sem bueiro ou boca de lobo"),
            (f["pq"][4] < min(f["pq"][:4]), f"Nos setores de maior renda eram {dec(f['pq'][4], 0)}%; nos outros 4 grupos de renda, de"),
            (True, f"favelas e comunidades urbanas eram {dec(f['fav'], 0)}%")],
        7: [(e["economias_factiveis"] == e["economias_factiveis_com_tratamento"], "rede de esgoto com tratamento à disposição, mas não estavam ligados"),
            (True, "casas, comércios e outros imóveis ou unidades")],
    }


PROIBIDO_FRASE = ["disparou", "na hora", "deixando", "economia", "naturais"]
PROIBIDO_TUDO = ["Trata Brasil", "sigilo", "informaram zero", "face oposta", "repete-se", "C:\\", "Users/", "Users\\"]


def conferir_fichas(fichas: list[dict], f: dict) -> None:
    exp, valores, _ = textos_esperados(f)
    exigir([x["id"] for x in fichas] == [f"S4-CHUVA-{n:02d}" for n in exp], "fichas: lista de ids mudou (a 06 fica fora da pagina)")
    for n, x in zip(exp, fichas):
        exigir(set(x) == CAMPOS, f"ficha {n}: campos diferentes da spec")
        exigir(x["capitulo"] == 4 and x["consulta"] == "2026-12-29", f"ficha {n}: capitulo ou consulta")
        exigir(x["tipo"] in ("OBSERVADO", "CALCULADO", "INFERIDO") and x["forca"] in ("forte", "moderada", "fraca"), f"ficha {n}: tipo ou forca")
        exigir(0 < len(x["ressalva_curta"]) <= 90, f"ficha {n}: ressalva_curta com {len(x['ressalva_curta'])} letras")
        exigir((ROOT / x["dados"]).is_file(), f"ficha {n}: CSV ausente")
        exigir(abs(x["valor"] - valores[n]) < 1e-9, f"ficha {n}: valor {x['valor']}, o dado diz {valores[n]}")
        for campo, nums in exp[n].items():
            conferir_numeros(f"ficha {n}, {campo}", x[campo], nums)
        for permite, trecho in trechos(f)[n]:
            exigir(permite, f"ficha {n}: o dado nao sustenta '{trecho}'")
            exigir(trecho in x["frase"], f"ficha {n}: falta '{trecho}'")
        for p in PROIBIDO_FRASE:
            exigir(p not in x["frase"], f"ficha {n}: frase com '{p}'")
        for p in PROIBIDO_TUDO:
            exigir(p not in json.dumps(x, ensure_ascii=False).replace("\\\\", "\\"), f"ficha {n}: '{p}'")
    o = f["ordem"]
    exigir(f"em {o[0]} dos {o[1]} anos, no mesmo mês em {o[2]} e depois em {o[3]}." in fichas[0]["limite"], "ficha 1: ordem ano a ano")
    exigir(f["zeros"] == 1 and f"{f['vazias']} capitais não informaram e uma informou zero" in fichas[5]["limite"], "ficha 7: vazio e zero")


def conferir_report(md: str, f: dict, fichas: list[dict]) -> None:
    _, _, exp = textos_esperados(f)
    partes = re.split(r"(?m)^#{1,2} ", md)[1:]
    exigir(len(partes) == len(exp), f"report: {len(partes)} partes, esperado {len(exp)}")
    for (ini, nums), parte in zip(exp.items(), partes):
        titulo, corpo = parte.split("\n", 1)
        exigir(titulo.startswith(ini), f"report: esperado titulo '{ini}', achado '{titulo}'")
        if ini == "O que mudou":
            corpo = re.sub(r"(?m)^\d+\. ", "", corpo)
        conferir_numeros(f"report, '{titulo}'", corpo, nums)
    for x in fichas:
        exigir(x["frase"] in md, f"report: frase da ficha {x['id']} diferente")
    exigir(f["anos"][2026]["conclusoes_out_dez"] == 0 and "tinham prazo vencido. Falta de registro não prova falta de limpeza: o zero de outubro a dezembro de 2026 pode refletir "
           "atraso no lançamento." in md, "report: falta a ressalva do registro logo depois da limpeza")
    for p in f["picos"]:
        parcial = "" if p["base_completa"] else " (parcial)"
        veio = (p["pico_alagamento_veio"] or "não conta").replace("mesmo mes", "mesmo mês")
        l = f"| {p['ano']}{parcial} | {MESES[p['mes_pico_alagamento'] - 1]} | {MESES[p['mes_pico_risco_desabamento'] - 1]} | {veio} |"
        exigir(l in md, f"report: linha esperada {l}")
    for l3 in f["s3"]:
        sim = "sim" if l3["dias100_quadra_algum_3postos"] else "não"
        exigir(re.search(rf"(?m)^\| {l3['ano']} \|.*\| {sim} \|$", md) is not None, f"report: dia de 100 mm em {l3['ano']}")
    exigir(f["anos"][2026]["conclusoes_mai_set"] > f["anos"][2025]["conclusoes_mai_set"], "report: maio a setembro nao contraria mais a queda")
    exigir("uma informou zero" in md and "Não achamos mapa das áreas alagáveis da cidade toda" in md, "report: errata ou aviso de vazio")
    for p in PROIBIDO_TUDO:
        exigir(p not in md, f"report: '{p}'")


# --------------------------------------------------------------------------- erros plantados
def pego(fn, *args) -> bool:
    try:
        fn(*args)
        return False
    except Falha:
        return True


def soma_um(token: str) -> str:
    """Troca o ultimo algarismo; muda o numero sem mudar o formato."""
    return token[:-1] + str((int(token[-1]) + 1) % 10)


def trocar_numeros(texto: str):
    vazio = re.sub(r"`[^`]*`|https?://\S+", lambda m: " " * len(m.group()), texto)
    vazio = re.sub(r"(?m)^(\d+\. |#.*$)", lambda m: " " * len(m.group()), vazio)
    for m in NUM.finditer(vazio):
        yield texto[:m.start()] + soma_um(m.group()) + texto[m.end():]


def folhas(x, caminho: tuple = ()):
    if isinstance(x, (dict, list)):
        for k, v in x.items() if isinstance(x, dict) else enumerate(x):
            yield from folhas(v, (*caminho, k))
    else:
        yield caminho, x


def outro_valor(v):
    if v is None:
        return 0
    return not v if isinstance(v, bool) else v + "x" if isinstance(v, str) else round(v + (1 if isinstance(v, int) else 0.1), 4)


def plantar(csvs: dict, T: dict, fichas: list[dict], md: str, f: dict, resumo: dict, resumo_ok: dict) -> tuple[list[tuple[str, bool]], dict[str, tuple[int, int]]]:
    def na_ficha(i: int, campo: str, de, para) -> bool:
        x = copy.deepcopy(fichas)
        novo = para if de is None else x[i][campo].replace(de, para, 1)
        exigir(novo != x[i][campo], f"plantio sem efeito: {campo} {de}")
        x[i][campo] = novo
        return pego(conferir_fichas, x, f)

    def na_celula(nome: str, i: int, col: str, novo: str) -> bool:
        x = copy.deepcopy(csvs[nome])
        exigir(x[i][col] != novo, f"plantio sem efeito: {nome} {col}")
        x[i][col] = novo
        return pego(conferir_csv, nome, x, T[nome])

    def no_resumo(caminho: tuple, novo) -> bool:
        x = copy.deepcopy(resumo)
        alvo = x
        for k in caminho[:-1]:
            alvo = alvo[k]
        exigir(alvo[caminho[-1]] != novo or type(alvo[caminho[-1]]) is not type(novo), f"plantio sem efeito: {caminho}")
        alvo[caminho[-1]] = novo
        return pego(conferir_resumo, x, resumo_ok)

    def com_bueiro() -> bool:
        """Troca na ficha e no report ao mesmo tempo, como fez o auditor: os dois continuam iguais entre si."""
        x = copy.deepcopy(fichas)
        x[4]["frase"] = x[4]["frase"].replace("sem bueiro", "com bueiro", 1)
        exigir(x[4]["frase"] != fichas[4]["frase"], "plantio sem efeito: sem bueiro")
        novo_md = md.replace(fichas[4]["frase"], x[4]["frase"])
        exigir(novo_md != md, "plantio sem efeito: sem bueiro no report")
        return pego(conferir_fichas, x, f) or pego(conferir_report, novo_md, f, x)

    ressalva = " Falta de registro não prova falta de limpeza: o zero de outubro a dezembro de 2026 pode refletir atraso no lançamento."
    exigir(ressalva in md, "plantio sem efeito: ressalva")
    recife = next(i for i, l in enumerate(csvs["esgoto_factiveis_capitais.csv"]) if l["municipio"] == "Recife")
    fort = next(i for i, l in enumerate(csvs["esgoto_factiveis_capitais.csv"]) if l["municipio"] == "Fortaleza")
    cop = copy.deepcopy(f)
    cop["al_fev"] = 90
    nomeados = [
        ("auditor: frase 04 com numero trocado", na_ficha(3, "frase", "e 5 tiveram", "e 6 tiveram")),
        ("auditor: frase 07 com numero trocado", na_ficha(5, "frase", "99.885", "89.885")),
        ("auditor: celula do CSV de bueiro", na_celula("bueiro_renda_favela.csv", 5, "pct_sem_bueiro", "62.88")),
        ("auditor: celula do CSV de limpeza", na_celula("limpeza_canais_comparativo.csv", 1, "orc_2025_conclusoes_ano", "36")),
        ("construtor: valor da ficha 01", na_ficha(0, "valor", None, 80.0)),
        ("construtor: ressalva longa", na_ficha(1, "ressalva_curta", None, "A" * 95)),
        ("construtor: fonte da Defesa Civil alterada", pego(conferir_fichas, fichas, cop)),
        ("construtor: CSV de esgoto", na_celula("esgoto_factiveis_capitais.csv", fort, "economias_factiveis", "59000")),
        ("construtor: sinal invertido na ficha 02", na_ficha(1, "valor", None, 49.6)),
        ("construtor: caminho local", na_ficha(0, "limite", "O mês", "C:\\Users\\x O mês")),
        ("laudo B1: 'disparou primeiro'", na_ficha(0, "frase", "vieram em fevereiro", "vieram em fevereiro, que disparou primeiro")),
        ("laudo B2: 'chegou na hora'", na_ficha(2, "frase", "Em 2025", "Proteção que chegou na hora: em 2025")),
        ("laudo B5: vazio vira zero", na_celula("esgoto_factiveis_capitais.csv", recife, "economias_ativas", "0")),
        ("palavras trocadas: antes e depois", na_ficha(0, "limite", "e depois em", "e antes em")),
        ("report: mes de pico trocado", pego(conferir_report, md.replace("| março | abril | antes |", "| março | maio | antes |"), f, fichas)),
        ("laudo R2: 'com bueiro' na ficha 05 e no report", com_bueiro()),
        ("laudo R2: 99885 vira 12345 no resumo", no_resumo(("6_esgoto_sinisa", "fortaleza", "economias_factiveis"), 12345)),
        ("report: sem a ressalva do registro", pego(conferir_report, md.replace(ressalva, ""), f, fichas)),
    ]
    varre = {}
    trocas = [(i, c, t) for i, x in enumerate(fichas) for c in ("frase", "limite", "unidade", "periodo") for t in trocar_numeros(x[c])]
    varre["numeros das fichas"] = (sum(na_ficha(i, c, None, t) for i, c, t in trocas), len(trocas))
    mds = list(trocar_numeros(md))
    varre["numeros do report"] = (sum(pego(conferir_report, x, f, fichas) for x in mds), len(mds))
    ok = tot = 0
    for nome, linhas in csvs.items():
        for l in linhas:
            for col, v in list(l.items()):
                l[col] = "0" if v == "" else soma_um(v) if v[-1].isdigit() else v + "x"
                ok += pego(conferir_csv, nome, linhas, T[nome])
                tot += 1
                l[col] = v
    varre["celulas dos CSVs (vazio vira zero)"] = (ok, tot)
    fs = list(folhas(resumo))
    varre["valores de resumo_analise.json"] = (sum(no_resumo(k, outro_valor(v)) for k, v in fs), len(fs))
    return nomeados, varre


FONTES = {"entorno": fonte_bueiro_entorno, "esgoto": fonte_esgoto, "basico": fonte_bueiro_basico, "renda": fonte_bueiro_renda,
          "chuva": fonte_chuva, "chamados": fonte_chamados, "limpeza": fonte_limpeza, "mapas": fonte_mapas,
          "glossario": fonte_glossario}


def main() -> None:
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=4) as ex:
        fut = {k: ex.submit(fn) for k, fn in FONTES.items()}
        fontes = {k: v.result() for k, v in fut.items()}
    T, fatos = montar(fontes)
    print(f"Fontes relidas em {time.time() - t0:.1f}s")

    publicados = {p.name for p in CHUVA.glob("*.csv")}
    exigir(publicados == set(T) - FORA_DO_GIT, f"CSV sem conferencia, ausente ou que nao pode sair: {publicados ^ (set(T) - FORA_DO_GIT)}")
    csvs = {}
    for nome in T:
        with ((RAW if nome in FORA_DO_GIT else CHUVA) / nome).open(encoding="utf-8", newline="") as fh:
            csvs[nome] = list(csv.DictReader(fh))
        conferir_csv(nome, csvs[nome], T[nome])
    resumo, resumo_ok = json.loads((CHUVA / "resumo_analise.json").read_text("utf-8")), resumo_esperado(fontes, T, fatos)
    conferir_resumo(resumo, resumo_ok)
    fichas = json.loads((CHUVA / "fichas.json").read_text("utf-8"))
    md = REPORT.read_text("utf-8")
    conferir_fichas(fichas, fatos)
    conferir_report(md, fatos, fichas)
    man = json.loads((CHUVA / "manifesto.json").read_text("utf-8"))
    exigir("Gemini" in man.get("construido_por", "") and "Claude" in man.get("corrigido_por", ""), "manifesto sem autoria")
    print(f"Conferencia real: OK ({len(csvs)} CSVs, {sum(len(l) * len(l[0]) for l in csvs.values())} celulas, {len(fichas)} fichas, report e {sum(1 for _ in folhas(resumo))} valores do resumo)")

    nomeados, varre = plantar(csvs, T, fichas, md, fatos, resumo, resumo_ok)
    for nome, ok in nomeados:
        print(f"[{'PEGO' if ok else 'PASSOU'}] {nome}")
    print(f"Erros plantados pegos: {sum(ok for _, ok in nomeados)}/{len(nomeados)}")
    for nome, (ok, tot) in varre.items():
        print(f"Troca um a um, {nome}: {ok}/{tot}")
    dur = time.time() - t0
    print(f"Tempo: {dur:.1f}s")
    exigir(all(ok for _, ok in nomeados) and all(a == b for a, b in varre.values()), "algum erro plantado passou")
    exigir(dur < 60, "teste acima de 60 s")


if __name__ == "__main__":
    main()

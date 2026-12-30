# /// script
# requires-python = ">=3.11"
# dependencies = ["openpyxl==3.1.5", "pypdf==5.4.0"]
# ///
"""Testes da frente `social`: refaz os números por outro caminho (sem pandas).

Confere, contra os brutos: todas as colunas dos CSVs, todo número, data e feriado
de cada campo das fichas, cada linha do report e a data de publicação dos avisos.

  uv run scripts/sprint4/social/testar.py                 # confere a entrega
  uv run scripts/sprint4/social/testar.py --plantar       # planta erros em cópia temporária
  uv run scripts/sprint4/social/testar.py --data-dir DIR  # confere outra cópia (os brutos vêm do repositório)
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import functools
import hashlib
import html
import io
import json
import re
import shutil
import sys
import tempfile
import unicodedata
import zipfile
from collections import defaultdict
from pathlib import Path

import openpyxl
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[3]
DADOS = ROOT / "data/sprint4/social"
RAW = DADOS / "raw"
S3 = ROOT / "data/sprint3/b_clima"
OBS = S3 / "raw/run_20261229T192708Z/pmf_observatorio"
CAMPOS = ("id capitulo frase valor unidade periodo lugar tipo forca limite fonte_nome fonte_url "
          "consulta licenca ressalva_curta dados").split()


@functools.lru_cache(maxsize=None)
def marca(p: Path) -> tuple[str, int]:
    """SHA-256 e tamanho; lê cada bruto uma vez por execução."""
    b = p.read_bytes()
    return hashlib.sha256(b).hexdigest(), len(b)


def limpo(t: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", t).split())


def paginas(p: Path) -> list[str]:
    return [limpo(x.extract_text() or "") for x in PdfReader(str(p)).pages]


def web(nome: str) -> str:
    t = re.sub(r"(?s)<(script|style)\b.*?</\1>", " ", (RAW / nome).read_text(encoding="utf-8", errors="replace"))
    return limpo(html.unescape(re.sub(r"<[^>]+>", " ", t)))


def tabela(p: Path) -> list[dict]:
    with p.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def mil(n: int) -> str:
    return f"{n:,}".replace(",", ".")


MESES = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()
EXTENSO = dict(zip("dois duas três quatro cinco seis sete oito nove dez doze".split(), (2, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12)))
NUM = re.compile(r"\d+(?:[.,/]\d+)*|\b(?:jan|fev|mar|abr|mai|jun|jul|ago|set|out|nov|dez)/\d{4}|\b(?:" + "|".join([*EXTENSO, *MESES]) + r"|carnaval|natal)\b", re.I)


def nums(t: str) -> list[str]:
    """Números, datas, meses, feriados e números por extenso, na ordem do texto."""
    return [str(EXTENSO.get(x.lower(), x.lower())) for x in NUM.findall(t)]


def publicado(nome: str) -> dt.date:
    d, m, a = re.search(r"(\d+) de (\w+) de (\d{4}) em Fortaleza IMPRIMIR", web(nome), re.I).groups()
    return dt.date(int(a), MESES.index(m.lower()) + 1, int(d))


def refazer() -> dict:
    """Todos os valores esperados, calculados só a partir dos brutos."""
    v: dict = {}
    prot = paginas(OBS / "V01_Publicacao_Protocolo.pdf")
    v["prot"] = prot
    # blocos "NCx – Nome texto" das páginas impressas 33 a 56
    partes = re.split(r"(NC[1-5]) – ", " ".join(prot[40:64]))
    blocos = list(zip(partes[1::2], partes[2::2]))
    v["paginas"] = len(prot)
    v["nc_social"] = min(int(n[2]) for n, t in blocos if "Assistência Social" in t)
    v["nc_tenda"] = min(int(n[2]) for n, t in blocos if "tendas climatizadas" in t)
    v["rua_nas_acoes"] = sum("situação de rua" in t for _, t in blocos)
    v["rua_prioridade"] = "População em situação de rua" in prot[15]

    painel = (OBS / "painel-de-calor.html").read_text(encoding="utf-8")
    vistas = json.loads(html.unescape(re.search(r'data-vistas="([^"]*)"', painel).group(1)))
    hoje = dt.date(2026, 12, 29)
    por_dia = defaultdict(int)
    for e in vistas["agora"]:
        if e["nivel"] == 4:
            d = dt.datetime.strptime(e["desde"], "Desde %d/%m/%y - %H:%M").date()
            while d <= hoje:
                por_dia[d] += 1
                d += dt.timedelta(1)
    v["piso4"] = sum(n >= 2 for d, n in por_dia.items() if d < hoje)  # se "Desde" for contínua
    v["ini4"] = min(d for d, n in por_dia.items() if n >= 2)
    quentes = [e for e in vistas["agora"] if e["nivel"] == 4]
    v["estacoes4"] = sorted((dt.datetime.strptime(e["desde"], "Desde %d/%m/%y - %H:%M"), e["apelido"].split("/")[-1].strip()) for e in quentes)
    v["antigas"] = sum(d.date() <= v["ini4"] for d, _ in v["estacoes4"])
    tp = limpo(html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style)\b.*?</\1>", " ", painel))))
    v["hora_painel"] = re.search(r"Agora (\d\d:\d\d)", tp).group(1).replace(":", "h")
    v["painel_ant"] = int(re.search(r"Após (\d) dias consecutivos com ≥38", tp).group(1))
    v["painel_movel"] = "blocos consecutivos de 24 horas" in tp and "não reinicia à meia-noite" in tp
    v["pdf_ant"] = int(re.search(r"≥ 40 °C por pelo menos 4 horas no dia, associado aos (\d) dias", " ".join(prot)).group(1))
    v["n5"] = re.search(r"NC5 Resposta Ampliada UTCI > (\d+) °C por pelo menos (\d) horas", " ".join(prot)).groups()
    v["rua_pag"] = [i - 7 for i, t in enumerate(prot) if "situação de rua" in t]
    v["pub_prior"] = [i - 7 for i, t in enumerate(prot) if "públicos prioritários. NC4" in t]
    v["sim"] = re.search(r"1o? ?º? de (\w+) de (\d{4}) a 31 de (\w+) de (\d{4})", prot[39]).groups()

    serie = defaultdict(list)
    for r in tabela(S3 / "analise/pmf_utci_diario_2026.csv"):
        serie[r["estacao_id"]].append((r["date"], float(r["utci_maxima"])))
    datas = sorted({d for s in serie.values() for d, _ in s})
    v["dias"], v["de"], v["ate"] = len(datas), datas[0], datas[-1]
    v["pico"] = max(x for s in serie.values() for _, x in s)
    v["estacoes"] = len(serie)

    def teto(nivel: int, ant: int, movel: bool) -> int:
        """Marca dias quentes em listas; "?" (sem dado) vale como quente. Janela móvel = junta cada dia com a véspera."""
        c = defaultdict(int)
        ini = dt.date.fromisoformat(v["de"]).toordinal() - 6
        n = dt.date.fromisoformat(v["ate"]).toordinal() - ini + 1
        for s in serie.values():
            q38, q40, tem = [True] * n, [True] * n, [False] * n
            for d, x in s:
                i = dt.date.fromisoformat(d).toordinal() - ini
                q38[i], q40[i], tem[i] = x >= 38, x >= 40, True
            if movel:
                q38, q40 = ([q[i] or (i > 0 and q[i - 1]) for i in range(n)] for q in (q38, q40))
            for i in range(n):
                n4 = q40[i] and all(q38[i - ant:i])
                n3 = all(q38[i - 2:i + 1])
                if tem[i] and {4: n4, 3: n4 or n3, 2: q38[i]}[nivel]:
                    c[i] += 1
        return sum(x >= 2 for x in c.values())

    v["teto"] = {n: (teto(n, v["pdf_ant"], False), teto(n, v["painel_ant"], True)) for n in (2, 3, 4)}
    rel = paginas(OBS / "Relatorio-Definicao_Niveis_Calor_Saude_Fortaleza_UTCI.pdf")
    v["piso2"] = sum(int(re.search(m + r" \((\d+)", rel[8]).group(1)) for m in ("março", "janeiro", "maio", "fevereiro")) + v["piso4"]
    v["sim4"] = int(re.search(r"(\d+) dias alcançaram NC4", rel[2]).group(1))
    v["sim_est"] = {"onze": 11}[re.search(r"horários de (\w+) estações", rel[2]).group(1)]

    with zipfile.ZipFile(RAW / "censo_suas_2025_centro_pop.zip") as z:
        t = z.read(next(n for n in z.namelist() if n.endswith("Dados_Gerais.csv"))).decode("utf-8-sig", "replace")
    pop = [r for r in csv.DictReader(io.StringIO(t), delimiter=";" if t[:2000].count(";") > 5 else ",") if r["IBGE"][:6] == "230440"]
    v["pops"] = len(pop)
    v["pop_5x8"] = all(r["q2_1"] == "5 dias por semana" and r["q2_2"] == "8 horas por dia" for r in pop)
    v["banheiros"] = sum(int(r["q6_9"]) for r in pop)
    v["sem_acesso"] = sum(all(r[f"q7_{k}"] == "Não possui" for k in (1, 2, 3, 4)) for r in pop)
    sim = lambda r, k: r[k].strip().lower() == "sim"
    v["pop_infra"] = (sum(all("sim" in r[f"q7_{k}"].lower() for k in (1, 2, 3, 4)) for r in pop), sum(sim(r, "q8_16") for r in pop), sum(sim(r, "q8_16_1") for r in pop))
    v["pop_noite"] = sum(bool(re.search("ambos|noturno", r["q23"], re.I)) for r in pop)

    with zipfile.ZipFile(RAW / "censo_suas_2025_acolhimento.zip") as z:
        t = z.read(next(n for n in z.namelist() if n.lower().endswith("dados_gerais.csv"))).decode("utf-8-sig", "replace")
    aco = [r for r in csv.DictReader(io.StringIO(t), delimiter=";" if t[:2000].count(";") > 5 else ",") if r["IBGE"][:6] == "230440"]
    v["aco"] = {}
    for chave, rx in (("adultos", "adultos e fam"), ("idosos", "pessoas idosas"), ("defic", "defici")):
        g = [r for r in aco if re.search(rx, r["q1_1"], re.I)]
        par = [(int(float(r["q10"] or 0)), int(float(r["q11"] or 0))) for r in g]
        v["aco"][chave] = dict(n=len(g), vagas=sum(a for a, _ in par), gente=sum(b for _, b in par), cheia=sum(b > a > 0 for a, b in par),
                               itens=[sum(sim(r, k) for r in g) for k in ("q48_22", "q48_20", "q48_21")])

    cad = [[limpo(c) for c in r] for r in csv.reader(io.StringIO((RAW / "pmf_sdhds_equipamentos_2024.csv").read_bytes().decode("cp1252", "replace")), delimiter=";")]
    pega = lambda rx: [(r[5], r[6]) for r in cad if len(r) > 6 and re.match(rx, r[0], re.I)]
    v["abrigos"], v["higiene24"] = pega("ABRIGO INST|CASA DE PASSAGEM"), pega("HIGIENE CIDADÃ")
    v["conv"], v["refeit"], v["central"] = pega("CENTRO DE CONVIVÊNCIA PARA POPULAÇÃO EM SITUAÇÃO DE RUA"), pega("Refeitório Social"), pega("CENTRAL DE VAGAS")

    ws = openpyxl.load_workbook(RAW / "rma_2025_centro_pop.xlsx", read_only=True, data_only=True)["Base tratada"]
    linhas = ws.iter_rows(values_only=True)
    h = next(linhas)
    c = {k: h.index(k) for k in ("IBGE", "mes", "a1", "a1_original", "e1", "NU_IDENTIFICADOR")}
    v["rma"], v["rma_orig"], v["rma_rua"] = defaultdict(list), defaultdict(int), defaultdict(int)
    for r in linhas:
        if str(r[c["IBGE"]]) == "230440":
            v["rma_orig"][int(r[c["mes"]])] += int(r[c["a1_original"]])
            v["rma_rua"][int(r[c["mes"]])] += int(r[c["e1"]] or 0)
            if r[c["a1"]] is None:
                v.setdefault("descartes", []).append(r[c["NU_IDENTIFICADOR"]])
            if r[c["a1"]] is not None:
                v["rma"][int(r[c["mes"]])].append(int(r[c["a1"]]))
    v["rma_faixa"] = min(v["rma_orig"].values()), max(v["rma_orig"].values())

    v["pub"] = {a: publicado(a) for a in (p.name for p in RAW.glob("pmf_aviso_*.html"))}
    car, mai, nat = (web(f"pmf_aviso_{k}.html") for k in ("carnaval_2026", "1maio_2025", "natal_2026"))
    pous = set(re.findall(r"Pousada Social (I+) [^:]{0,110}?Diariamente, das (\d+)h às (\d+)h", car))
    v["pousadas"], v["pous_hora"] = len(pous), {x[1:] for x in pous}
    v["feriados"] = [n for n, ok in (("carnaval", len(pous) == 2), ("natal", "em funcionamento as Pousadas Sociais" in nat)) if ok]
    hig = set(re.findall(r"Higiene Cidadã (\d) [^:]{0,90}?Funcionamento diário, das (\d+)h às (\d+)h Distribuição de almoço \((\d+)h\) e sopa \((\d+)h\), banho", car))
    v["higiene"], v["hig_hora"] = len(hig), {x[1:] for x in hig}
    v["natal_sem_higiene"] = "Higiene Cidad" not in nat
    v["refeit_maio"] = bool(re.search(r"Refeitório Social.{0,200}segunda a sexta-feira", mai))
    v["vagas"] = int(re.search(r"(\d+) hospedagens", web("sdhds_populacao_situacao_rua.html")).group(1))
    ec = web("opovo_estacao_cuidado_2024.html")
    v["ec"] = re.search(r"segunda a sexta, das (\d+) às (\d+) horas; aos sábados, das (\d+) às (\d+) horas\. Aos domingos, apenas o local para banho", ec).groups()
    v["ec_dia"], v["ec_pub"] = re.search(r"para (\d+) atendimentos diários", ec).group(1), re.search(r"\| (\d\d/\d\d/\d{4}) Autor", ec).group(1)
    n4 = web("opovo_nivel4_2026.html")
    v["imprensa4"] = re.search(r"Publicado às [\d:]+, (\d\d/\d\d)/2026", n4).group(1) if "Calor em Fortaleza chega a nível de emergência" in n4 else None

    p18 = paginas(RAW / "censo_municipal_psr_2021.pdf")[17]
    v["censo21"] = int(re.search(r"([\d.]+) pessoas em situação de rua", p18).group(1).replace(".", ""))
    with zipfile.ZipFile(RAW / "obpoprua_fortaleza.zip") as z:
        ws = openpyxl.load_workbook(io.BytesIO(z.read("serie_historica_cadastro.xlsx")), data_only=True).active
        ob = [(int(str(r[3])), int(float(r[1])), int(float(r[2]))) for r in ws.iter_rows(min_row=2, values_only=True) if r[1] is not None and r[2] is not None]
    v["cad"] = {a: (sum(f for y, _, f in ob if y == a), sum(f for y, m, f in ob if y == a and m > 24)) for a in {x[0] for x in ob}}
    v["cad_max"] = {a: max(m for y, m, _ in ob if y == a) for a in v["cad"]}
    censo = " ".join(paginas(RAW / "censo_municipal_psr_2021.pdf")[14:16])
    v["censo_dias"] = re.search(r"entre os dias (\d+) e (\d+) de julho de 2021 sempre em horário noturno a partir das (\d+):00", censo).groups()
    v["censo_noites"] = EXTENSO[re.search(r"nas (\w+) noites", censo).group(1)]
    v["cad25"] = int(re.search(r"Fortaleza Fortaleza (\d{4,6}) 80", web("obpoprua_cnmp_ceara_dez2025.html")).group(1))

    return v


# lido à mão no protocolo: nível, quem age, para quem, página impressa e o título que tem de estar no texto antes do trecho
PROTOCOLO = [
    (1, "Educação (SME)", "estudantes", 53), (1, "Saúde: postos (UAPS)", "quem é atendido no posto", 45),
    (1, "Saúde do Trabalhador", "trabalhadores e empregadores", 37), (2, "Ponto focal das ZEIS", "lideranças comunitárias (voluntárias)", 54),
    (3, "Vigilância Sanitária e AGEFIS", "idosos em instituições (ILPI)", 34), (3, "Saúde do Trabalhador", "trabalhadores em locais inspecionados", 37),
    (3, "Educação (SME)", "estudantes", 53), (4, "Saúde (VIGIDESASTRES) articula a Assistência Social", "não especificado", 52),
    (4, "Articulação das ZEIS", "comunidades das ZEIS atingidas", 55), (4, "Saúde: postos (UAPS)", "quem é atendido no posto", 47),
    (4, "Educação (SME)", "estudantes", 54), (5, "Saúde (VIGIDESASTRES) apoia", "locais de aglomeração ou mais quentes", 52),
    (5, "Saúde (VIGIDESASTRES) apoia", "asilos, abrigos e creches municipais", 52),
]
AUDITOR = {"teto_pdf": 129, "teto_painel": 146, "plantados": 10, "feriados": 3}  # do laudo


def csvs_esperados(v: dict) -> dict:
    """Todas as colunas de todos os CSVs, montadas a partir de refazer()."""
    per = f"{v['de']} a {v['ate']}"
    t, a, cad21 = v["teto"], v["aco"], v["cad"][2021]
    ab = a["adultos"]
    beb, ven, ar = ab["itens"]
    abnt, tem, abre = v["pop_infra"]
    vaga = lambda x: int(re.match(r"\d+", x[1]).group())
    h = lambda x: re.findall(r"(\d+):00", x[0])
    c1, c2, c3, c4 = h(v["conv"][0])
    hi, hf = next(iter(v["hig_hora"]))[:2]
    pi, pf = next(iter(v["pous_hora"]))
    sopa = re.search(r"às (\d+h\d+) – Sopas diariamente", v["refeit"][0][0]).group(1)
    semana = sum("Segunda à Sexta" in x[0] for x in v["higiene24"])
    e = v["ec"]
    rede = [
        ("Centro POP", "Censo SUAS 2025", v["pops"], v["banheiros"], "banheiros com chuveiro", f"5 dias/sem., 8h/dia ({v['pop_noite']} unid. faz abordagem noturna)",
         f"{abnt}/{v['pops']} ABNT completa; bebedouro: {tem}/{v['pops']} têm, {abre}/{v['pops']} abre aos usuários"),
        ("Acolhimento Adultos e Famílias (total)", "Censo SUAS 2025", ab["n"], ab["vagas"], "vagas", f"{ab['gente']} acolhidos na coleta ({ab['cheia']} unid. acima da capacidade)",
         f"{beb}/{ab['n']} bebedouro; {ven}/{ab['n']} ventilador; {ar}/{ab['n']} ar-condicionado"),
        ("Abrigos/Casa de Passagem PSR 24h", "SDHDS CKAN fev/2024", len(v["abrigos"]), sum(map(vaga, v["abrigos"])), "vagas/dia", "24 horas",
         "Acesso via Central de Vagas (seg-sex {}h-{}h no cadastro 2024)".format(*h(v["central"][0]))),
        ("Refeitório Social", "SDHDS CKAN fev/2024", len(v["refeit"]), "", "demanda espontânea",
         f"Diariamente no cadastro de 2024, com sopa até {sopa}; seg-sex no aviso de 1º de maio de {v['pub']['pmf_aviso_1maio_2025.html'].year}", "As fontes divergem"),
        ("Centro de Convivência PSR", "SDHDS CKAN fev/2024", len(v["conv"]), vaga(v["conv"][0]), "vagas/dia", f"Seg-sex {c1}h-{c2}h; sáb e dom {c3}h-{c4}h", "Fecha ao meio-dia no fim de semana"),
        ("Espaços Higiene Cidadã", "Aviso PMF de Carnaval de 2026; vagas: SDHDS fev/2024", v["higiene"], vaga(v["higiene24"][0]), f"vagas/dia (total de {len(v['higiene24'])} unidades, em 2024)",
         f"Todos os dias, {hi}h-{hf}h, no Carnaval de 2026; seg-sex em {semana} das {len(v['higiene24'])} unidades no cadastro de 2024",
         "Banho, kits, almoço às {}h e sopa às {}h; o aviso de Natal de 2026 não cita o serviço".format(*next(iter(v["hig_hora"]))[2:])),
        ("Pousadas Sociais", "Avisos PMF de Carnaval e Natal de 2026; vagas: página SDHDS sem data", v["pousadas"], v["vagas"], "pernoites", f"Todos os dias, {pi}h-{pf}h", "Só adultos, por ordem de chegada"),
        ("Estação do Cuidado (Estado)", f"O POVO, {v['ec_pub']}; páginas do Estado bloqueadas (HTTP 403) em 30/12/2026", 1, v["ec_dia"], "atendimentos/dia",
         f"Seg-sex {e[0]}h-{e[1]}h; sáb {e[2]}h-{e[3]}h; dom só banho", "Horário da imprensa em 2024, sem confirmação oficial"),
        ("Acolhimento Idosos (ILPIs)", "Censo SUAS 2025", a["idosos"]["n"], a["idosos"]["vagas"], "vagas", f"{a['idosos']['gente']} acolhidos na coleta", "Alta complexidade"),
        ("Acolhimento Adultos com Deficiência", "Censo SUAS 2025", a["defic"]["n"], a["defic"]["vagas"], "vagas", f"{a['defic']['gente']} acolhidos na coleta", "Alta complexidade"),
    ]
    d1, d2, hora = v["censo_dias"]
    noites = {n: p for p, n in EXTENSO.items()}[v["censo_noites"]]
    return {
        "cadunico_psr_fortaleza_2012_2021.csv": ("ano total_psr atualizado_ate_24m desatualizado_mais_24m max_meses_sem_atualizar pct_desatualizado_mais_24m",
            [(y, n, n - velho, velho, v["cad_max"][y], round(100 * velho / n, 1)) for y, (n, velho) in sorted(v["cad"].items())]),
        "contagens_psr.csv": ("contagem referencia pessoas como_conta", [
            ("Censo municipal", f"{d1} a {d2}/07/2021", v["censo21"], f"Equipes nas ruas e abrigos, em {noites} noites, a partir das {hora}h"),
            ("Cadastro Único", "2021", cad21[0], "Cadastros acumulados, inclusive os sem atualização há mais de 24 meses"),
            ("Cadastro Único", "dez/2025", v["cad25"], "Cadastros acumulados")]),
        "rede_psr_suas_sdhds_2025.csv": ("servico fonte unidades vagas_ou_capacidade unidade_cap horario_resumo acessibilidade_ou_infra", rede),
        "rma_centro_pop_2025.csv": ("mes_2025 unidades_na_base_tratada pessoas_base_tratada pessoas_base_original pessoas_abordadas",
            [(m, len(v["rma"][m]), sum(v["rma"][m]), v["rma_orig"][m], v["rma_rua"][m]) for m in range(1, 13)]),
        "utci_niveis_2026_e_simulacao.csv": ("nivel periodo piso_dias teto_regra_pdf_2_dias teto_regra_painel_janela_movel",
            [("2 ou mais", per, v["piso2"], *t[2]), ("3 ou mais", per, v["piso4"], *t[3]), ("4 ou mais", per, v["piso4"], *t[4]), ("5", per, 0, 0, 0)]),
        "painel_estacoes_nivel4.csv": ("estacao nivel desde", [(n, 4, d.strftime("%Y-%m-%d %H:%M")) for d, n in v["estacoes4"]]),
    }


def fichas_esperadas(v: dict) -> dict:
    """Por ficha: valor, tipo, CSV, fonte e os números de cada campo, na ordem."""
    c21, lo, hi = v["cad"][2021], *map(mil, v["rma_faixa"])
    pico, (n5, h5) = str(v["pico"]).replace(".", ","), v["n5"]
    ini, pn = v["ini4"].strftime("%d/%m"), v["feriados"]
    pub = [v["pub"][f"pmf_aviso_{k}_2026.html"] for k in pn]
    hp = v["hora_painel"].split("h")
    ph = next(iter(v["pous_hora"]))
    base = dict(unidade=[], periodo=[], forca=[], limite=[], ressalva_curta=[])
    s, t = v["nc_social"], v["nc_tenda"]
    return {
        1: (s, "OBSERVADO", "protocolo_niveis_acoes.csv", "pmf_protocolo_v01", base | dict(frase=[5, s, t], periodo=["01", "nov/2026"], forca=[v["paginas"]], limite=[3, *v["pub_prior"]], ressalva_curta=[1])),
        2: (len(v["estacoes4"]), "OBSERVADO", "painel_estacoes_nivel4.csv", "pmf_painel_calor",
            base | dict(frase=["29/12/2026", len(v["estacoes4"]), 4, 2, v["antigas"], ini], unidade=[4], periodo=["29/12/2026", *hp], limite=[v["imprensa4"]])),
        3: (0, "CALCULADO", "utci_niveis_2026_e_simulacao.csv", "pmf_utci_diario_2026",
            base | dict(frase=[5, v["dias"], 2026, pico, n5, h5], unidade=[5], periodo=["01/01", "28/12/2026"], forca=[10, n5, 2], limite=[4, v["teto"][4][0]], ressalva_curta=["novembro"])),
        4: (v["pops"], "OBSERVADO", "rma_centro_pop_2025.csv", "censo_suas_2025_cpop",
            base | dict(frase=[v["pops"], 5, 8, v["banheiros"], 2025, 2, lo, hi, len(v["descartes"])], periodo=[2025], limite=[2], ressalva_curta=["05"])),
        5: (len(pn), "OBSERVADO", "rede_psr_suas_sdhds_2025.csv", "pmf_aviso_carnaval_2026",
            base | dict(frase=[*ph, *pn, 2026], unidade=[2026], periodo=[*pn, 2026], forca=[len(pn), f"{pub[0]:%d/%m}", f"{pub[1]:%d/%m/%Y}"], limite=[v["vagas"], "natal"])),
        6: (v["cad25"], "OBSERVADO", "contagens_psr.csv", "obpoprua_cnmp_2025",
            base | dict(frase=[2021, mil(v["censo21"]), v["censo_noites"], mil(c21[0]), mil(c21[1]), 2, "dezembro", 2025, mil(v["cad25"])], periodo=["dez/2025"], forca=[3], limite=[2026])),
    }


def report_esperado(v: dict, plantados: int) -> list[list]:
    """Números de cada linha do report que tem número, na ordem do texto."""
    f = {n: x[4] for n, x in fichas_esperadas(v).items()}
    c21, lo, hi = v["cad"][2021], *map(mil, v["rma_faixa"])
    ini, ph, e, t = v["ini4"].strftime("%d/%m"), next(iter(v["pous_hora"])), v["ec"], v["teto"]
    pag = {(n, q): p for n, q, _, p in PROTOCOLO}
    m1, a1, m2, a2 = v["sim"]
    sopa = re.search(r"às (\d+)h(\d+) – Sopas diariamente", v["refeit"][0][0]).groups()
    ult = max(int(x) for r in (v["conv"][0][0],) for x in re.findall(r"(\d+):00", r)[2:])
    assert ult < int(sopa[0]) and int(e[3]) < int(sopa[0])  # nada de porta aberta depois da sopa no fim de semana
    unid = v["higiene"]
    return [
        [3],                                                       # título
        [29, "30/12/2026"],                                        # consulta
        [4],                                                       # frase central
        [1, *v["rua_pag"], 5, 3, *v["pub_prior"]],
        [2, len(v["estacoes4"]), 4, "29/12/2026", 2, v["antigas"], ini, v["imprensa4"]],
        [3, 5, 2026, *f[3]["frase"][3:4], *v["n5"]],
        [4, v["pops"], 5, 8, v["banheiros"], 2025, 2, lo, hi, len(v["descartes"])],
        [5, *ph, *v["feriados"], 2026],
        [6, 3, 3, 2021, mil(v["censo21"]), 2021, mil(c21[0]), "dez/2025", mil(v["cad25"])],
        [1, pag[1, "Educação (SME)"], pag[1, "Saúde: postos (UAPS)"]],
        [2, pag[2, "Ponto focal das ZEIS"]],
        [3, pag[3, "Vigilância Sanitária e AGEFIS"], pag[3, "Educação (SME)"]],
        [4, pag[4, "Saúde (VIGIDESASTRES) articula a Assistência Social"], pag[4, "Saúde: postos (UAPS)"]],
        [5, pag[5, "Saúde (VIGIDESASTRES) apoia"]],
        [5],
        [2026],
        ["01/01", "28/12"],
        [2, v["piso2"], *t[2]], [3, v["piso4"], *t[3]], [4, v["piso4"], *t[4]], [5, 0, 0, 0],
        [v["piso4"], 2, "janeiro", "fevereiro", "março", "maio", 9],
        [10],
        [4, v["pdf_ant"], v["painel_ant"], 24],
        [f"{m1[:3]}/{a1}", f"{m2[:3]}/{a2}", v["sim4"], 4, v["sim_est"], v["estacoes"]],
        ["novembro"],
        ["carnaval", 2026, unid, *next(iter(v["hig_hora"]))[:2], "natal"],
        [v["ec_pub"][-4:], *e],
        [2024, *sopa, v["pub"]["pmf_aviso_1maio_2025.html"].year],
        [*sopa, 20, 24],
        [4],
        [v["vagas"]],
        ["01", plantados, plantados],
        ["05", 1, "maio", v["pub"]["pmf_aviso_1maio_2025.html"].year, len(v["feriados"]), 2026, AUDITOR["feriados"]],
        ["02", "07"],
        ["01", "03", "04"],
        [AUDITOR["teto_pdf"], AUDITOR["teto_painel"], *t[4]],
        [AUDITOR["plantados"]],
    ]


def conferir(dd: Path, v: dict) -> list[str]:
    e: list[str] = []

    def igual(nome, obtido, esperado):
        if obtido != esperado:
            e.append(f"{nome}: entrega={obtido} refeito={esperado}")

    txt = lambda xs: [str(x) for x in xs]

    # manifesto
    man = json.loads((dd / "manifesto.json").read_text(encoding="utf-8"))
    con = man.pop("_construcao", {})
    if not (con.get("modelos") and con.get("correcoes")):
        e.append("manifesto sem o modelo que construiu ou sem o que foi corrigido")
    for k, r in man.items():
        p = DADOS / r["raw_relpath"] if "raw_relpath" in r else ROOT / r["repo_relpath"]
        igual(f"SHA-256 {k}", (r["sha256"], r["tamanho_bytes"]), marca(p))
        if not (r["nome"] and r["url"].startswith("https://") and r["licenca"] and r["consulta"] in ("2026-12-29", "2026-12-30")):
            e.append(f"manifesto {k}: campo inválido")
    igual("brutos fora do manifesto", {p.name for p in RAW.iterdir()} - {Path(r.get("raw_relpath", "")).name for r in man.values()}, set())

    # data de publicação de cada aviso: lida no bruto, tem de bater com o nome do arquivo e com o da fonte
    for nome, d in v["pub"].items():
        igual(f"ano de {nome}", nome[-9:-5], str(d.year))
        fonte = [r["nome"] for r in man.values() if r.get("raw_relpath") == f"raw/{nome}"]
        if len(fonte) != 1 or f"({d:%d/%m/%Y})" not in fonte[0]:
            e.append(f"manifesto: {nome} foi publicado em {d:%d/%m/%Y}, a fonte diz {fonte}")

    # premissas do texto
    for nome, ok in {
        "rua entre os prioritários": v["rua_prioridade"], "nenhuma ação cita a rua": v["rua_nas_acoes"] == 0, "Centros POP 5x8": v["pop_5x8"],
        "uma unidade sem acesso": v["sem_acesso"] == 1, "pico até 46": v["pico"] <= int(v["n5"][0]), "descartes de uma só unidade": len(set(v["descartes"])) == 1,
        "horário das Pousadas": len(v["pous_hora"]) == 1, "horário da Higiene": len(v["hig_hora"]) == 1, "Natal sem Higiene": v["natal_sem_higiene"],
        "avisos citados são de 2026": all(v["pub"][f"pmf_aviso_{k}_2026.html"].year == 2026 for k in v["feriados"]),
        "Refeitório seg-sex em 2025": v["refeit_maio"], "janela móvel no painel": v["painel_movel"], "abrigos 24 horas": all("24 HORAS" in x[0] for x in v["abrigos"]),
    }.items():
        if not ok:
            e.append(f"premissa falhou: {nome}")

    # fichas
    fichas = json.loads((dd / "fichas.json").read_text(encoding="utf-8"))
    esp = fichas_esperadas(v)
    igual("ids", [f["id"] for f in fichas], [f"S4-SOCIAL-{i:02d}" for i in esp])
    for f, (val, tipo, arq, fonte, campos) in zip(fichas, esp.values()):
        i, m = f["id"], man[fonte]
        igual(f"{i} campos", list(f), CAMPOS)
        igual(f"{i} valor", f["valor"], val)
        igual(f"{i} fixos", (f["capitulo"], f["lugar"], f["tipo"], f["dados"]), (3, "Fortaleza", tipo, f"data/sprint4/social/{arq}"))
        igual(f"{i} fonte", (f["fonte_nome"], f["fonte_url"], f["licenca"], f["consulta"]), (m["nome"], m["url"], m["licenca"], m["consulta"]))
        if not 0 < len(f["ressalva_curta"]) <= 90:
            e.append(f"{i}: ressalva com {len(f['ressalva_curta'])} letras")
        for c, xs in campos.items():
            igual(f"{i} números em {c}", nums(f[c]), txt(xs))

    # CSVs: todas as colunas
    esperados = csvs_esperados(v)
    igual("lista de CSVs", {p.name for p in dd.glob("*.csv")}, {*esperados, "protocolo_niveis_acoes.csv"})
    for arq, (cab, linhas) in esperados.items():
        with (dd / arq).open(encoding="utf-8", newline="") as h:
            tem = list(csv.reader(h))
        igual(f"{arq} colunas e linhas", (tem[0], len(tem) - 1), (cab.split(), len(linhas)))
        for a, b in zip(tem[1:], linhas):
            igual(f"{arq}", a, txt(b))
    prot = tabela(dd / "protocolo_niveis_acoes.csv")
    igual("protocolo: nível, quem, para quem, página", [(int(r["nivel"]), r["quem_age"], r["para_quem"], int(r["pagina_impressa"])) for r in prot], PROTOCOLO)
    for r in prot:
        pg = v["prot"][int(r["pagina_impressa"]) + 7]
        antes = pg.split(r["trecho"])[0]
        if len(r["trecho"]) < 30 or r["trecho"] not in pg or antes[antes.rfind("NC") + 2:][:1] != r["nivel"]:
            e.append(f"protocolo: trecho, página ou nível não confere ({r['quem_age']}, nível {r['nivel']})")

    # report: cada linha com número
    rep = (dd / "social.md" if (dd / "social.md").exists() else ROOT / "reports/sprint4/social.md").read_text(encoding="utf-8")
    linhas = [(li, nums(li)) for li in re.sub(r"\]\([^)]*\)", "]", rep).splitlines() if nums(li)]
    quer = report_esperado(v, len(ERROS))
    igual("linhas do report com número", len(linhas), len(quer))
    for (li, tem), q in zip(linhas, quer):
        igual(f"report, linha \"{li[:45]}\"", tem, txt(q))
    if sum(bool(re.search(r"\w", w)) for w in rep.split()) > 900:
        e.append("report com mais de 900 palavras")
    if len(re.findall(r"^- ", rep.split("## O que mudou depois da auditoria")[-1], re.M)) not in range(1, 6):
        e.append("seção da auditoria ausente ou com mais de 5 linhas")

    # sentido: palavras que invertem a frase sem mexer em número nenhum
    r010 = (dd / "010.md" if (dd / "010.md").exists() else ROOT / "reports/010-do-calorao-a-chuva.md").read_text(encoding="utf-8")
    por_id = {f["id"]: f for f in fichas}
    for onde, t, trechos in SENTIDO(por_id, rep, r010):
        for x in trechos:
            if x not in t:
                e.append(f"{onde}: sumiu o trecho que dá o sentido: {x}")

    # privacidade: nada do cadastro bruto (endereço, contato, responsável) nem padrão de endereço
    bruto = csv.reader(io.StringIO((RAW / "pmf_sdhds_equipamentos_2024.csv").read_bytes().decode("cp1252", "replace")), delimiter=";")
    sigilo = {limpo(c).lower() for r in bruto for c in r[1:5] if len(limpo(c)) >= 12}
    padroes = r"\b(Rua|Av\.|Avenida|Travessa|Praça) [A-ZÀ-Ú][a-zà-ú]+|\b\d{5}-\d{3}\b|\(\d\d\) ?9?\s?\d{4}|[\w.]+@[\w.]+|[A-Z]:[\\/]+Users|/Users/"
    for p in [*dd.glob("*.csv"), dd / "fichas.json", dd / "manifesto.json", None]:
        t = p.read_text(encoding="utf-8") if p else rep
        achou = re.search(padroes, t)
        if achou or any(s in t.lower() for s in sigilo):
            e.append(f"possível endereço, contato ou nome em {p.name if p else 'social.md'}")
    return e


def SENTIDO(f: dict, rep: str, r010: str) -> list[tuple]:
    return [
        ("S4-SOCIAL-01 frase", f["S4-SOCIAL-01"]["frase"], ["nenhuma ação dos cinco níveis cita", "só aparece no nível 4", "só se a coordenação decidir"]),
        ("S4-SOCIAL-03 frase", f["S4-SOCIAL-03"]["frase"], ["não ocorreu em nenhum dos", "exige mais de"]),
        ("S4-SOCIAL-03 limite", f["S4-SOCIAL-03"]["limite"], ["pode acionar o nível sem esse calor", "no máximo 132 dias"]),
        ("S4-SOCIAL-04 frase", f["S4-SOCIAL-04"]["frase"], ["não ter rampa"]),
        ("S4-SOCIAL-06 limite", f["S4-SOCIAL-06"]["limite"], ["Não diga que a população de rua quadruplicou"]),
        ("social.md", rep, ["Os dias reais não dá para calcular"]),
        ("report 010", r010, [
            "nenhuma ação cita esse grupo", 'só aparece no nível 4, "conforme a necessidade" ([S4-SOCIAL-01]',
            "quatro estações de medição marcavam o nível 4 ([S4-SOCIAL-02]", "Não sabemos se a assistência social foi chamada",
            "nenhum dos 362 dias medidos de 2026 chegou lá ([S4-SOCIAL-03]", "das 20h às 7h, segundo a Prefeitura ([S4-SOCIAL-05]"]),
    ]


F, M, R, H = "fichas.json", "manifesto.json", "social.md", "010.md"
REDE, UTCI, PROT = "rede_psr_suas_sdhds_2025.csv", "utci_niveis_2026_e_simulacao.csv", "protocolo_niveis_acoes.csv"
ERROS = {  # nome: (arquivo, texto certo, texto errado)
    "sentido: máximo vira mínimo": (F, "no máximo 132 dias", "no mínimo 132 dias"),
    "sentido: nenhum vira algum": (F, "não ocorreu em nenhum dos", "ocorreu em algum dos"),
    "010: nenhuma ação vira toda ação": (H, "nenhuma ação cita esse grupo", "toda ação cita esse grupo"),
    "010: estações no nível 4": (H, "quatro estações de medição", "cinco estações de medição"),
    "ficha: número de estações por extenso": (F, "mostrava quatro estações", "mostrava cinco estações"),
    "ficha: data da marca": (F, "desde 21/12 ou antes", "desde 12/12 ou antes"),
    "ficha: assistência social no nível 5": (F, "só aparece no nível 4", "só aparece no nível 5"),
    "ficha: feriado que é de 2025": (F, "no Carnaval e no Natal de 2026.", "no Carnaval, no 1º de maio e no Natal de 2026."),
    "ficha: valor dos feriados": (F, '"valor": 2,\n    "unidade": "feriados', '"valor": 3,\n    "unidade": "feriados'),
    "ficha: horário do pernoite": (F, "das 20h às 7h", "das 19h às 7h"),
    "ficha: período": (F, "01/01 a 28/12/2026", "01/01 a 31/12/2026"),
    "ficha: teto no limite": (F, "no máximo 132 dias", "no máximo 123 dias"),
    "ficha: data na força": (F, "de 11/02 e", "de 11/03 e"),
    "ficha: número no limite": (F, "240 pernoites", "420 pernoites"),
    "ficha: censo municipal": (F, "2.653", "2.631"),
    "ficha: meses descartados": (F, "descartou seis", "descartou cinco"),
    "ficha: data de consulta": (F, '"consulta": "2026-12-29"', '"consulta": "2026-11-29"'),
    "ficha: ressalva longa": (F, '"ressalva_curta": "', '"ressalva_curta": "' + "x" * 60),
    "manifesto: 1º de maio como 2026": (M, "(29/04/2025)", "(29/04/2026)"),
    "manifesto: SHA-256": (M, '"sha256": "', '"sha256": "0'),
    "CSV: teto do nível 4": (UTCI, "8,132,186", "8,186,132"),
    "CSV: período": (UTCI, "2026-12-28,98", "2026-12-31,98"),
    "CSV: estação do painel": ("painel_estacoes_nivel4.csv", "2026-12-21 10:00", "2026-12-20 10:00"),
    "CSV: mês incompleto dado como completo": ("rma_centro_pop_2025.csv", "5,1,1229", "5,2,1229"),
    "CSV: pessoas abordadas": ("rma_centro_pop_2025.csv", ",780", ",870"),
    "CSV: cadastros atualizados": ("cadunico_psr_fortaleza_2012_2021.csv", ",2492,", ",2942,"),
    "CSV: percentual do cadastro": ("cadunico_psr_fortaleza_2012_2021.csv", "32.8", "38.2"),
    "CSV: data do censo municipal": ("contagens_psr.csv", "19 a 23/07/2021", "19 a 23/08/2021"),
    "CSV: vagas de adultos": (REDE, ",525,", ",552,"),
    "CSV: ar-condicionado": (REDE, "5/8 ar", "6/8 ar"),
    "CSV: bebedouro aberto aos usuários": (REDE, "1/2 abre", "2/2 abre"),
    "CSV: horário do Centro de Convivência": (REDE, "sáb e dom 8h-12h", "sáb e dom 8h-19h"),
    "CSV: endereço publicado": (REDE, "Só adultos", "Rua Exemplo 10. Só adultos"),
    "CSV: página do protocolo": (PROT, ",53,Manter", ",52,Manter"),
    "CSV: nível do protocolo": (PROT, "3,Vigilância Sanitária", "5,Vigilância Sanitária"),
    "CSV: para quem": (PROT, "4,Educação (SME),estudantes", "4,Educação (SME),população em situação de rua"),
    "report: data da imprensa": (R, "entrada em 26/12", "entrada em 21/12"),
    "report: teto na tabela": (R, "| 132 | 186 |", "| 132 | 168 |"),
    "report: contagem": (R, "11.349", "12.497"),
    "report: página do protocolo": (R, "| 34, 53 |", "| 43, 53 |"),
    "report: horário da Estação do Cuidado": (R, "no sábado, das 8h às 12h", "no sábado, das 8h às 17h"),
    "report: ano do aviso": (R, "um aviso de 2025", "um aviso de 2026"),
    "report: horário sem serviço": (R, "das 17h30 às 20h", "das 17h às 20h"),
}


def plantar(v: dict) -> int:
    limpa = conferir(DADOS, v)
    if limpa:  # sem isto, uma entrega já quebrada faria todo erro parecer "pego"
        print("\n".join(["A entrega já falha sem erro plantado:"] + limpa))
        return 1
    pegos = 0
    for nome, (arq, a, b) in ERROS.items():
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "social"
            shutil.copytree(DADOS, d, ignore=shutil.ignore_patterns("raw"))
            shutil.copy(ROOT / "reports/sprint4/social.md", d)
            shutil.copy(ROOT / "reports/010-do-calorao-a-chuva.md", d / H)
            t = (d / arq).read_text(encoding="utf-8")
            assert a in t, (arq, a)
            (d / arq).write_text(t.replace(a, b, 1), encoding="utf-8", newline="")
            r = conferir(d, v)
        pegos += bool(r)
        print("PEGO   " if r else "ESCAPOU", nome, "->", r[0][:110] if r else "")
    print(f"{pegos} de {len(ERROS)} erros plantados foram pegos.")
    return 0 if pegos == len(ERROS) else 1


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, default=DADOS)
    ap.add_argument("--plantar", action="store_true")
    a = ap.parse_args()
    v = refazer()
    if a.plantar:
        return plantar(v)
    e = conferir(a.data_dir, v)
    print("\n".join(["FALHOU:"] + e) if e else "OK: 6 fichas, 7 CSVs, report, manifesto e privacidade conferidos.")
    return bool(e)


if __name__ == "__main__":
    sys.exit(main())

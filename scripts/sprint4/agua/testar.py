# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Refaz os números da frente água por outro caminho, sem importar os scripts que os criaram.
Uso: uv run scripts/sprint4/agua/testar.py [--raiz PASTA]
     uv run scripts/sprint4/agua/testar.py --plantar   põe um erro por vez em cópias temporárias e conta os pegos"""
import csv
import hashlib
import html
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import urlparse

sys.stdout.reconfigure(encoding="utf-8")

RAIZ = Path(sys.argv[sys.argv.index("--raiz") + 1]) if "--raiz" in sys.argv else Path(__file__).resolve().parents[3]
A = RAIZ / "data/sprint4/agua"
falhas = []

# Erros plantados: arquivo, texto certo, texto errado, começo do nome da conferência que tem de falhar
REP010 = "reports/010-do-calorao-a-chuva.md"
D = "data/sprint4/agua/"
AVISOS = "data/sprint4/dados/avisos_fins_de_semana_2026.csv"
PLANTIOS = [
    (REP010, "de 23 a 26 dos 33", "de 20 a 26 dos 33", "report 010"),  # escapou do teste antigo (laudo R2)
    (D + "conferencia_cadastro.csv", ("Biblioteca Pública Estadual (Bece),igual", "Centro Cultural Bom Jardim,sem horário no cadastro"),
     ("Biblioteca Pública Estadual (Bece),sem horário no cadastro", "Centro Cultural Bom Jardim,igual"), "conferência do cadastro: resultado"),  # idem
    (D + "refugios.csv", "Fortaleza.aspx,2026-12-30,2026-12-30", "Fortaleza.aspx,2026-12-30,2026-12-29", "data da fonte"),  # achado do laudo R2
    (D + "refugios.csv", "monet,2026-11-11,2026-12-30", "monet,2026-11-11,2026-12-29", "data da consulta"),
    (REP010, "Reunimos 35 lugares", "Reunimos 36 lugares", "report 010"),
    (REP010, "eram só de 7 a 10", "eram só de 7 a 12", "report 010"),
    (REP010, "Dois estão fechados hoje", "Três estão fechados hoje", "report 010"),
    (REP010, "Se todos os 35 abrissem", "Se todos os 53 abrissem", "report 010"),
    (REP010, "[S4-AGUA-06]", "[S4-AGUA-05]", "report 010"),
    (REP010, "Nove coordenadas", "Oito coordenadas", "report 010"),
    (D + "conferencia_cadastro.csv", "Museu do Ceará,\"cadastro diz aberto, está fechado\"", "Museu do Ceará,igual", "conferência do cadastro: resultado"),
    (D + "conferencia_cadastro.csv", "https://mis-ce.org.br/", "https://mauc.ufc.br/pt/", "conferência do cadastro: endereço"),
    (D + "refugios.csv", "ter 08:00-18:00; qua", "ter 08:00-14:00; qua", "estado de cada lugar"),
    (D + "refugios_por_horario.csv", "lugares sem postos,ter_15h,44,28", "lugares sem postos,ter_15h,44,29", "totais por horário"),
    (D + "refugios_por_horario.csv", "dom_15h,134,0,0,0,0,134,6,13", "dom_15h,134,0,0,0,0,134,2,13", "postos no domingo"),  # faixa antiga, com o Carnaval
    (D + "refugios_por_horario.csv", "sab_15h,134,0,0,0,0,134,,", "sab_15h,134,0,0,0,0,134,6,13", "postos no sábado"),
    (AVISOS, "28/2 e 1/3/2026,conta,atendimento clínico,13,", "28/2 e 1/3/2026,conta,atendimento clínico,15,", "postos no domingo"),
    (AVISOS, "2026,caso_a_parte,só vacina e farmácia,,2,", "2026,conta,só vacina e farmácia,2,,", "postos no domingo"),
    (D + "refugios.csv", "em 44 domingos", "em 45 domingos", "nota dos postos"),
    ("reports/sprint4/agua.md", "no Carnaval, dois", "no Carnaval, três", "report: todo número"),
    ("reports/sprint4/agua.md", "em 44 domingos", "em 45 domingos", "report: todo número"),
    ("reports/sprint4/agua.md", "de 67 a 131 postos", "de 67 a 134 postos", "report: todo número"),
    (D + "praias_semanas.csv", None, "proprios", "praias: "),
    (D + "praias_trechos.csv", None, "semanas_proprio", "praias: "),
    (D + "fichas.json", "28 de 44 lugares", "29 de 44 lugares", "S4-AGUA-01"),
    (D + "fichas.json", "150 pontos de água e névoa", "105 pontos de água e névoa", "S4-AGUA-07"),
    (D + "pontos_agua_cronologia.csv", "2024-12-26", "2024-12-16", "cronologia"),
    ("reports/sprint4/agua.md", "7 a 10 em maio", "7 a 11 em maio", "report: todo número"),
    (D + "raw/audit_mis.html", "10h às 18h", "10h às 19h", "bruto igual ao manifesto"),
]


def plantar():
    def trocar(t, de, para):
        if de is None:  # soma 1 na coluna `para` da primeira linha
            linhas = list(csv.reader(io.StringIO(t)))
            i = linhas[0].index(para)
            linhas[1][i] = str(int(linhas[1][i]) + 1)
            s = io.StringIO()
            csv.writer(s, lineterminator="\n").writerows(linhas)
            return s.getvalue()
        for a, b in zip(*((x,) if isinstance(x, str) else x for x in (de, para))):
            assert a in t, a
            t = t.replace(a, b, 1)
        return t

    def rodar(pasta):
        r = subprocess.run([sys.executable, __file__, "--raiz", str(pasta)], capture_output=True, text=True, encoding="utf-8")
        return r.returncode, [l[6:] for l in r.stdout.splitlines() if l.startswith("FALHA")], r.stderr[-300:]

    def lote(casos, pasta):
        for sub_ in ("data/sprint4/agua", "reports/sprint4"):
            shutil.copytree(RAIZ / sub_, pasta / sub_)
        for f in ("data/sprint4/dados/raw/fm_uaps.geojson", AVISOS, REP010):
            (pasta / f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(RAIZ / f, pasta / f)
        saida = [("cópia sem erro", None, rodar(pasta))]
        for arq, de, para, nome in casos:
            p = pasta / arq
            certo = p.read_bytes()
            p.write_bytes(trocar(certo.decode("utf-8"), de, para).encode("utf-8"))
            saida.append((f"{Path(arq).name}: {para if isinstance(para, str) else para[0]}"[:90], nome, rodar(pasta)))
            p.write_bytes(certo)
        return saida

    with tempfile.TemporaryDirectory() as d, ThreadPoolExecutor(4) as ex:
        res = [x for f in [ex.submit(lote, PLANTIOS[i::4], Path(d) / str(i)) for i in range(4)] for x in f.result()]
    limpos = [r for _, nome, r in res if nome is None]
    if any(r[0] for r in limpos):
        print("A cópia sem erro já falha:", limpos[0])
        return False
    pegos = 0
    for oque, nome, (_, ruins, erro) in (x for x in res if x[1]):
        certo = any(r.startswith(nome) for r in ruins)  # só vale se a conferência certa falhar; quebra do programa não conta
        pegos += certo
        print("PEGO  " if certo else "PASSOU", oque, "->", (ruins[0] if ruins else erro)[:110])
    print(f"{pegos} de {len(PLANTIOS)} erros plantados foram pegos")
    return pegos == len(PLANTIOS)


if "--plantar" in sys.argv:
    sys.exit(not plantar())


def ok(nome, cond, extra=""):
    print("ok   " if cond else "FALHA", nome, "" if cond else extra)
    if not cond:
        falhas.append(nome)


def tab(n):
    return list(csv.DictReader((A / n).open(encoding="utf-8", newline="")))


M = json.loads((A / "manifesto.json").read_text("utf-8"))
MOD, M = M["modelos"], M["coletas"]
R, H, S, T = tab("refugios.csv"), tab("refugios_por_horario.csv"), tab("praias_semanas.csv"), tab("praias_trechos.csv")
F = {f["id"]: f for f in json.loads((A / "fichas.json").read_text("utf-8"))}


# 1. Estado em cada momento, relido do texto do horário (comparação de texto HH:MM, sem minutos)
def le(txt, hora):
    if txt in ("nao informado", "rodizio"):
        return txt.replace(" ", "_")
    return "aberto" if any(a <= hora < b for a, b in re.findall(r"(\d\d:\d\d)-(\d\d:\d\d)", txt)) else "fechado"


ruins = []
for r in R:
    outros = {d: re.sub(r"^" + d + " ", "", p) for p in r["outro_horario"].split("; ") if p for d in [p[:3]]}
    for m in ("ter_15h", "ter_19h", "ter_20h", "sab_15h", "dom_15h"):
        d, h = m[:3], m[4:6] + ":00"
        e = le(r[d], h)
        if d in outros and le(outros[d], h) != e:
            e = "divergente"
        if e != r[m]:
            ruins.append((r["id"], m, e, r[m]))
ok("estado de cada lugar confere com o texto do horário", not ruins, ruins[:3])

# 2. Totais
ruins = []
for h in H:
    g = [r for r in R if r["entra_na_conta"] == "sim" and (r["tipo"] == "posto de saúde") == h["grupo"].startswith("postos") and (not h["grupo"].startswith("só") or r["coberto"] == "sim")]
    c = Counter(r[h["momento"]] for r in g)
    if len(g) != int(h["total"]) or any(c[k] != int(h[k]) for k in ("aberto", "fechado", "divergente", "nao_informado", "rodizio")):
        ruins.append((h["grupo"], h["momento"], dict(c)))
    if not c["rodizio"] and (int(h["minimo_aberto"]), int(h["maximo_aberto"])) != (c["aberto"], len(g) - c["fechado"]):
        ruins.append(("faixa", h["grupo"], h["momento"]))
ok("totais por horário", not ruins and len(H) == 15, ruins[:3])
avisos = list(csv.DictReader((RAIZ / AVISOS).open(encoding="utf-8", newline="")))
domingos = sorted(int(a["postos_no_domingo"]) for a in avisos if a["estado"] in ("conta", "conta_sem_nomes"))  # contagem: vale com ou sem os nomes
pmin, pmax = domingos[0], domingos[-1]
parte = [a for a in avisos if a["estado"] == "caso_a_parte"]
faixa = {h["momento"]: (h["minimo_aberto"], h["maximo_aberto"]) for h in H if h["rodizio"] != "0"}
# Onde há nomes, o número anunciado tem de ser o de nomes na lista
ruins = [a["fim_de_semana"] for a in avisos if a["postos"] and len(a["postos"].split("; ")) != int(a["postos_no_domingo"] or a["postos_fora_da_conta"])]
ruins += [a["fim_de_semana"] for a in avisos if bool(a["postos_no_domingo"]) != a["estado"].startswith("conta") or bool(a["postos"]) != (a["estado"] in ("conta", "caso_a_parte"))]
ok("postos no domingo: faixa dos avisos", set(faixa) == {"sab_15h", "dom_15h"} and faixa["dom_15h"] == (str(pmin), str(pmax)) and len(avisos) == 52 and not ruins, (faixa, pmin, pmax, ruins))
frase_dom = f"de {pmin} a {pmax} anunciados com atendimento, em {len(domingos)} domingos de 2026 com aviso achado; no Carnaval, dois, só com vacina e farmácia."
ok("postos no Carnaval: dois, à parte, só com vacina e farmácia", [(a["postos_fora_da_conta"], a["servico"], a["ocasiao"][:8]) for a in parte] == [("2", "só vacina e farmácia", "Carnaval")], parte)
ruins = [r["id"] for r in R if r["tipo"] == "posto de saúde" and frase_dom not in r["nota"]]
ok("nota dos postos: a mesma conta", not ruins, ruins[:3])
ok("postos no sábado: sem faixa, nunca a do domingo", faixa.get("sab_15h") == ("", ""), faixa)
mutirao = sorted(int(re.match(r"\d+", a["sabado_diferente"])[0]) for a in avisos if "hora marcada" in a["sabado_diferente"])

# 3. Postos, coordenadas, repetição e tipos proibidos
postos = json.loads((RAIZ / "data/sprint4/dados/raw/fm_uaps.geojson").read_text("utf-8"))["features"]
ok("134 postos, iguais à camada oficial", len(postos) == sum(r["tipo"] == "posto de saúde" for r in R) == 134)
ok("coordenadas dentro de Fortaleza", all(-3.90 < float(r["lat"]) < -3.68 and -38.65 < float(r["lon"]) < -38.40 for r in R))
ok("sem lugar repetido", len({r["nome"] for r in R}) == len(R) and len({r["id"] for r in R}) == len(R))
ok("sem abrigo na lista", not any(re.search(r"abrigo|acolhimento|pousada|centro pop", r["nome"], re.I) for r in R))
ok("todo lugar tem fonte e data", all(r["fonte_url"].startswith("http") and r["data_fonte"] for r in R))
# O manifesto grava em UTC; o dia da consulta é o de Fortaleza, três horas antes
coleta = {m["url"]: str(datetime.strptime(m["data_utc"][:19], "%Y-%m-%dT%H:%M:%S") - timedelta(hours=3))[:10] for m in M if len(m["data_utc"]) > 10}
ruins = [(r["id"], r["data_consulta"], coleta.get(r["fonte_url"])) for r in R if r["data_consulta"] != coleta.get(r["fonte_url"], "2026-12-29")]
ok("data da consulta é a da coleta no manifesto", not ruins, ruins)
ruins = [(r["id"], r["data_fonte"], r["data_consulta"]) for r in R if not re.fullmatch(r"\d{4}(-\d\d-\d\d)?", r["data_fonte"]) or r["data_fonte"] > r["data_consulta"]]
ok("data da fonte não passa da data da consulta", not ruins, ruins)
ok("climatizado só com fonte", [r["nome"] for r in R if r["climatizado"] == "sim"] == ["Pinacoteca do Ceará"]
   and "ambiente climatizado" in (A / "raw/w_almoco_dn.html").read_text("utf-8"))
ok("museu privado fora da conta e público dentro", all((r["entra_na_conta"] == "nao") == (r["tipo"] == "museu privado gratuito" or r["gratuito"] == "nao") for r in R))
ok("terminal com passagem fora da conta", all(r["entra_na_conta"] == "nao" for r in R if r["gratuito"] == "nao"))


# 4. Horários oficiais, procurados no HTML bruto
def pagina(f):
    t = (A / "raw" / f).read_text("utf-8", errors="replace")
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))


nome = {r["nome"]: r for r in R}
for lugar, arq, frase, dia, horas in [
    ("Biblioteca Pública Estadual do Ceará (Bece)", "audit_bece_home.html", "Sábado e domingo: 9h às 17h", "dom", "09:00-17:00"),
    ("Hub Cultural Porto Dragão", "w_portodragao.html", "Sábado e domingo: 14h às 21h", "sab", "14:00-21:00"),
    ("Pinacoteca do Ceará", "audit_pinacoteca.html", "sábado, de 12h às 20h; domingo, de 10h às 17h", "dom", "10:00-17:00"),
    ("Estação das Artes", "w_estacao.html", "Domingo, 10h às 15h", "dom", "10:00-15:00"),
    ("Museu da Imagem e do Som do Ceará", "audit_mis.html", "Domingo (10h às 18h)", "dom", "10:00-18:00"),
    ("Centro Dragão do Mar", "audit_dragaodomar_func.html", "terça a domingo*, de 9h às 21h", "ter", "09:00-21:00"),
    ("Centro Cultural Bom Jardim", "audit_ccbj_contato.html", "Terça-feira a sábado: 8h às 21h", "ter", "08:00-21:00")]:
    ok(f"página oficial: {lugar}", frase in pagina(arq) and nome[lugar][dia] == horas)
ok("Bece anunciou 26 e 27/12 das 9h às 17h", "26 e 27 de dezembro e 2 e 3 de janeiro: das 9h às 17h" in pagina("audit_bece_dez.html"))

# 4b. Toda hora escrita na tabela aparece na página ou no cadastro citado, e a coordenada é a da fonte
mc = {str(x["id"]): x for x in json.loads((A / "raw/mapacultural_fortaleza.json").read_text("utf-8"))}
arq = {m["url"]: m["arquivo"] for m in M}
DIAS = ("seg", "ter", "qua", "qui", "sex", "sab", "dom")
ruins = []
for r in R:
    if r["tipo"] in ("posto de saúde", "terminal"):
        continue
    i = re.search(r"espaco/(\d+)/", r["fonte_url"])
    t = (mc[i[1]]["horario"] if i else "") or (pagina(arq[r["fonte_url"]][4:]) if arq.get(r["fonte_url"]) else "")
    for h, m in {x for d in DIAS for x in re.findall(r"(\d\d):(\d\d)", r[d])}:
        if not re.search(rf"(?<!\d)0?{int(h)}\s*" + (r"(?::00|[hHàaá–~-]|$)" if m == "00" else rf"[:hH]\s*{m}"), t):
            ruins.append((r["nome"], h + ":" + m))
ok("toda hora aparece na fonte citada", not ruins, ruins[:4])
pontos = [(float(x["location"]["latitude"]), float(x["location"]["longitude"])) for x in mc.values()]
pontos += [(float(y["lat"]), float(y["lon"])) for x in json.loads((A / "raw/osm_nominatim.json").read_text("utf-8")) for y in x["resultado"]]
for f in [*postos, *(g for n in ("735_cucas", "577_terminais") for g in json.loads((A / f"raw/fm_{n}.geojson").read_text("utf-8"))["features"])]:
    pontos.append(tuple(f["geometry"]["coordinates"][1::-1]))
perto = lambda r: any(abs(float(r["lat"]) - a) < 2e-6 and abs(float(r["lon"]) - b) < 2e-6 for a, b in pontos)
ok("coordenada igual à da fonte", all(perto(r) for r in R), [r["nome"] for r in R if not perto(r)][:3])
fora = tab("raw/lugares_fora.csv")
ok("lista do que ficou fora não é publicada", not (A / "lugares_fora.csv").exists())
ok("lista do que ficou fora: com motivo e sem repetir a tabela", len(fora) == len({l["id_mapa_cultural"] for l in fora}) and all(l["motivo"] for l in fora) and not {l["url"] for l in fora} & {r["fonte_url"] for r in R}
   and len(fora) + len({i for i in mc if i not in {l["id_mapa_cultural"] for l in fora} and re.search("Museu|Centro Cultural|Biblioteca|Galeria", (mc[i]["type"] or {}).get("name", ""))}) ==
   sum(bool(re.search("Museu|Centro Cultural|Biblioteca|Galeria", (x["type"] or {}).get("name", ""))) for x in mc.values()))

# 5. Praias: contagem direta no texto, por marca de lista, sem dicionário de trechos
posts = {}
for f in (A / "raw").glob("baln_*_2026.json"):
    for x in json.loads(f.read_text("utf-8")):
        posts[x["link"]] = (x["title"]["rendered"], x["content"]["rendered"])
ruins, titulo = [], []
for s in S:
    tit, c = posts[s["url"]]
    ls = [re.sub(r"\s+", " ", l).strip() for l in html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"</?(?:p|li|br|h\d|ul|div)\b[^>]*>", "\n", c))).split("\n")]
    corte = [i for i, l in enumerate(ls) if re.match(r"(trechos|.*pontos) impr[óo]prios", l, re.I) and len(l) < 70][-1]
    e = lambda l: re.match(r"(Praia|P\.) (d[aeo]|Barra) ", l) and len(l) < 200 and (re.search(r"[–,-]", l) or l == "Praia do Titanzinho")
    chave = lambda l: re.sub(r"\W", "", l.lower())[:200]
    p, i = {chave(l) for l in ls[:corte] if e(l)}, {chave(l) for l in ls[corte:] if e(l)}
    if abs(len(p) - int(s["proprios"])) > int(s["trechos_em_duvida"]) or abs(len(i) - int(s["improprios"])) > int(s["trechos_em_duvida"]) + 1:
        ruins.append((s["semana_ate"], len(p), s["proprios"], len(i), s["improprios"]))
    n = re.search(r"\b(\d+) (?:trechos|pontos próprios)", tit)
    if s["semana_ate"] == "2026-04-05":  # o jornal anuncia 16 e lista 15; a ficha 05 avisa
        n = None if n and n[1] == "16" and s["proprios"] == "15" else n
    if n and abs(int(n[1]) - int(s["proprios"])) > int(s["trechos_em_duvida"]):
        titulo.append((s["semana_ate"], n[1], s["proprios"]))
ok("praias: contagem direta das listas", not ruins, ruins)
ok("praias: número do título bate", not titulo, titulo)
ok("praias: soma por trecho = soma por semana", sum(int(t["semanas_proprio"]) for t in T) == sum(int(s["proprios"]) for s in S)
   and sum(int(t["semanas_lidas"]) for t in T) == sum(int(s["trechos_lidos"]) for s in S))
ok("praias: semanas sem repetição", len({s["semana_ate"] for s in S}) == len(S) and len(T) == 33)
ok("praias: jornais concordam", all(c["discordancias"] == 0 for c in json.loads((A / "praias_conferencia.json").read_text("utf-8"))))

# 5b. Cada trecho contado direto no texto, por palavra tirada do nome publicado
sem = lambda t: unicodedata.normalize("NFD", t).encode("ascii", "ignore").decode().lower()
ESPECIAL = {"Aterro": r"aterro\b", "Aterrinho": "aterrinho", "Estátua de Iracema": "iracema do mucuripe", "Praia do L": r"praia do .?l\b", "Goiabeiras": "praia das goiabeiras", "Praia da Leste": "filomeno",
            "rua Antônio Atualpa": "atualpa", "Areninha": "areninha praia", "Sabiaguaba": "rua sabiaguaba", "Abreulândia": "abreulandia", "Coqueirinho": "coqueirinho"}
conta = {t["trecho"]: [0, 0] for t in T}
for s in S:
    ls = [sem(re.sub(r"\s+", " ", l)).strip() for l in html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"</?(?:p|li|br|h\d|ul|div)\b[^>]*>", "\n", posts[s["url"]][1]))).split("\n")]
    corte = [i for i, l in enumerate(ls) if re.match(r"(trechos|.*pontos) improprios", l) and len(l) < 70][-1]
    item = [(i > corte, l) for i, l in enumerate(ls) if re.match(r"(praia|p\.) (d[aeo]|barra) ", l) and len(l) < 200]
    for t in conta:
        fim = t.split(", ")[-1]
        lados = {b for b, l in item if re.search(ESPECIAL.get(fim) or re.escape(sem(re.sub(r"^(rua|av\.|Praia dos|Capela de) ", "", fim))), l)}
        if len(lados) == 1:
            conta[t][1] += 1
            conta[t][0] += lados == {False}
ruins = [(t["trecho"], conta[t["trecho"]], t["semanas_proprio"], t["semanas_lidas"]) for t in T if conta[t["trecho"]] != [int(t["semanas_proprio"]), int(t["semanas_lidas"])] or float(t["pct"]) != round(100 * int(t["semanas_proprio"]) / int(t["semanas_lidas"]), 1)]
ok("praias: cada trecho, contado no texto", not ruins, ruins)
usados = {s["url"] for s in S}
desc = {d["url"] for d in tab("praias_descartes.csv")}
listas = {u for u, (_, c) in posts.items() if "imprópri" in html.unescape(c) and len(re.findall(r"(?:^|>)\s*(?:<(?:li|p|strong|b)[^>]*>)*(?:Praia|P\.) (?:d[aeo]|Barra) ", c)) >= 28}
ok("praias: nenhuma lista completa ficou sem uso nem registro", not (listas & desc) and set(posts) >= usados | desc and len(set(posts) - usados - desc) == len(json.loads((A / "praias_conferencia.json").read_text("utf-8"))),
   (listas & desc, set(posts) - usados - desc))

# 6. Edital
compra = json.loads((A / "raw/pncp_xiringadores_compra.json").read_text("utf-8"))
ok("edital prevê 150 e não tem resultado", "150 (CENTO E CINQUENTA)" in compra["objetoCompra"] and compra["existeResultado"] is False and F["S4-AGUA-07"]["valor"] == 150)

# 7. Frases. O teste monta cada trecho com os números que ele mesmo contou. O que sobrar de número no texto, sem trecho que explique, é falha.
conta_r = [r for r in R if r["entra_na_conta"] == "sim"]
lug = [r for r in conta_r if r["tipo"] != "posto de saúde"]
cob = [r for r in lug if r["coberto"] == "sim"]
n = lambda m, *e: sum(r[m] in (e or ("aberto",)) for r in lug)
mx = lambda m: len(lug) - n(m, "fechado")
dez = lambda e: sum(r["tipo"] == "posto de saúde" and r["aberto_2026_12_26_15h"] == e for r in R)
domc = [r for r in cob if r["dom_15h"] == "aberto"]
xy = [((float(r["lon"]) + 38.5) * 110.96, (float(r["lat"]) + 3.7) * 111.2) for r in domc]
km = int(max(((a - c) ** 2 + (b - d) ** 2) ** .5 for a, b in xy for c, d in xy)) + 1
PAL = {0: "nenhum", 1: "um", 2: "dois", 3: "três", 4: "quatro", 5: "cinco", 6: "seis", 7: "sete", 8: "oito", 9: "nove"}
C, CR = tab("conferencia_cadastro.csv"), tab("pontos_agua_cronologia.csv")
cad = Counter(c["resultado"][:3] for c in C)
ok("conferência do cadastro: todo lugar está em um dos quatro grupos", set(cad) == {"igu", "sem", "com", "cad"} and len({c["lugar"] for c in C}) == len(C) and cad["com"] == sum(r["tipo"] == "cuca" for r in R))


# 6b. Conferência do cadastro, refeita dos brutos: horário livre -> dias e faixas, comparado com a tabela
DIA = r"\b(seg|ter|qua|qui|sex|sab|dom)(?:unda|ca|rta|nta|ta|ado|ingo)?\b(?:-feira)?"
HORA = r"(\d{1,2})(?:[:h](\d\d))?h?"
FICHA = re.compile(rf"(?P<faixa>{DIA}\s*a\s*{DIA})|(?P<dia>{DIA})|(?P<hora>{HORA}\s*as\s*{HORA})|(?P<fim>[\n|])")


def grade(txt):
    r, dias, usou = {}, [], False
    for m in FICHA.finditer(sem(txt)):
        g = m.groups()
        if m["fim"] or ((m["faixa"] or m["dia"]) and usou):
            dias, usou = [], False
        if m["faixa"]:
            a, b = (DIAS.index(x) for x in re.findall(DIA, m["faixa"]))
            dias += DIAS[a:b + 1]
        elif m["dia"]:
            dias.append(re.match(DIA, m["dia"])[1])
        elif m["hora"]:
            h = re.match(rf"{HORA}\s*as\s*{HORA}", m["hora"]).groups()
            for d in dias:
                r.setdefault(d, set()).add((f"{int(h[0]):02d}:{h[1] or '00'}", f"{int(h[2]):02d}:{h[3] or '00'}"))
            usou = True
    return r


tabela = lambda r: {d: set(f) for d in DIAS if (f := re.findall(r"(\d\d:\d\d)-(\d\d:\d\d)", r[d]))}
bibs = {f["properties"]["Nome"]: f["properties"]["Horário de funcionamento"] for f in json.loads((A / "raw/fm_742_bibliotecas.geojson").read_text("utf-8"))["features"]}
cucas = {f["properties"]["Nome"]: f["properties"]["Funcionamento"] for f in json.loads((A / "raw/fm_735_cucas.geojson").read_text("utf-8"))["features"]}
do_mapa = lambda *ids: " ".join(mc[i]["horario"] or "" for i in ids).strip() and "\n".join(mc[i]["horario"] or "" for i in ids)
# lugar na conferência -> (nome em refugios.csv, horário no cadastro)
CAD = {
    "Biblioteca Pública Estadual (Bece)": ("Biblioteca Pública Estadual do Ceará (Bece)", do_mapa("5325")), "Hub Cultural Porto Dragão": ("Hub Cultural Porto Dragão", do_mapa("1632")),
    "Estação das Artes": ("Estação das Artes", do_mapa("5701")), "Pinacoteca do Ceará": ("Pinacoteca do Ceará", do_mapa("5853")),
    "Museu da Imagem e do Som": ("Museu da Imagem e do Som do Ceará", do_mapa("265")), "Museu de Arte da UFC": ("Museu de Arte da UFC (Mauc)", do_mapa("1565")),
    "Memorial do Ministério Público": ("Memorial do Ministério Público do Ceará", do_mapa("6021")), "Centro Cultural Bom Jardim": ("Centro Cultural Bom Jardim", do_mapa("411")),
    "Centro Dragão do Mar": ("Centro Dragão do Mar", do_mapa(*(i for i, x in mc.items() if "dragao do mar" in sem(x["name"])))),
    "Porto Iracema das Artes": ("Biblioteca Porto Iracema das Artes", do_mapa("894")),
    "Biblioteca Dolor Barreira": ("Biblioteca Municipal Dolor Barreira", bibs["Biblioteca Pública Municipal Dolor Barreira"]), "Museu do Ceará": ("Museu do Ceará", do_mapa("87")),
    "Cuca Barra": ("Cuca Barra do Ceará", cucas["CUCA Barra do Ceará"]), "Cuca Mondubim": ("Cuca do Mondubim", cucas["CUCA do Mondubim"]), "Cuca Jangurussu": ("Cuca do Jangurussu", cucas["CUCA do Jangurussu"]),
    "Cuca José Walter": ("Cuca José Walter", cucas["CUCA José Walter"]), "Cuca Pici": ("Cuca Pici", cucas["CUCA Pici"]),
}
FECHOU = {"Biblioteca Dolor Barreira": "equipamento está fechado temporariamente", "Museu do Ceará": "aguarda trâmites administrativos para sua reabertura ao público"}
ONDE = {"igual": "site oficial", "sem horário no cadastro": "site oficial", "comparação não segura": "aviso da Prefeitura, que trata do atendimento"}


def refaz(c):
    r, cadastro = nome[CAD[c["lugar"]][0]], CAD[c["lugar"]][1]
    t = pagina(arq[c["url"]][4:])
    if not cadastro:
        return "sem horário no cadastro"
    if not tabela(r):
        return "cadastro diz aberto, está fechado" if FECHOU.get(c["lugar"], "?") in t else "fechado sem prova na página"
    if r["tipo"] == "cuca":
        aviso = "O atendimento presencial nas unidades da Rede Cuca já está acontecendo, de terça a sexta-feira, das 8h às 18h"
        return "comparação não segura" if aviso in t and grade(cadastro) == tabela(r) and "terça a sexta, 8h às 22h" in cadastro.lower() else "Cuca: horário mudou"
    return "igual" if grade(cadastro) == tabela(r) else "diferente"


ok("conferência do cadastro: são os 17 lugares, com página guardada", {c["lugar"] for c in C} == set(CAD) and all(arq.get(c["url"]) for c in C))
ruins = [(c["lugar"], c["resultado"], refaz(c)) for c in C if c["lugar"] in CAD and arq.get(c["url"]) and refaz(c) != c["resultado"]]
ok("conferência do cadastro: resultado refeito dos brutos", not ruins, ruins)
sitio = lambda u: urlparse(u).netloc
ruins = [c["lugar"] for c in C if c["lugar"] in CAD and ((nome[CAD[c["lugar"]][0]]["tipo"] != "cuca" and sitio(nome[CAD[c["lugar"]][0]]["fonte_url"]) != sitio(c["url"]))
                                                         or (c["conferido_em"] != ONDE[c["resultado"]] if c["resultado"] in ONDE else not c["conferido_em"].startswith("O POVO, com ")))]
ok("conferência do cadastro: endereço e origem de cada lugar", not ruins, ruins)
pq20 = sum(r["ter_20h"] == "aberto" and r["tipo"].startswith("parque") for r in lug)
sempre, nunca = [t["trecho"] for t in T if t["semanas_proprio"] == t["semanas_lidas"]], [t["trecho"] for t in T if t["semanas_proprio"] == "0"]
nm = sum(t.startswith("Mucuripe") for t in nunca)
ok("praias: os trechos sempre e nunca próprios são os da frase", sempre == ["Iracema, Aterrinho", "Meireles, rua José Vilar"] and nm == 2 and [t for t in nunca if not t.startswith("Mucuripe")] == ["Barra do Ceará, foz do Rio Ceará"])
prop = lambda f: [int(s["proprios"]) for s in S if f(s["semana_ate"])]
mai, fim = prop(lambda d: d[5:7] == "05"), prop(lambda d: d >= "2026-11")
jesus = next(t["semanas_lidas"] for t in T if "Bom Jesus" in t["trecho"])
privd = [r["nome"] for r in R if r["tipo"] == "museu privado gratuito" and r["dom_15h"] == "aberto"]
dm = lambda d: f"{d[8:]}/{d[5:7]}"
ano = lambda p: next(c["data"] for c in CR if re.search(p, c["o_que_houve"]))
emerg, bece26 = sem(pagina("w_emergencia_dn.html")), pagina("audit_bece_dez.html")
ok("imprensa registra a emergência de 26/12", "nivel de emergencia" in emerg and "sabado" in emerg)
ok("postos de 26/12: lista da imprensa", len(re.findall("UAPS", pagina("w_postos_natal_dn.html").split("domingo (27/12)")[-1].split("Assuntos Relac")[0])) == dez("aberto") + dez("só vacina") == 8 and dez("só vacina") == 2)
ok("cronologia: datas dos documentos", ano("Credenciamento 010") == "2024-08-23" and ano("deserto") == "2024-12-26" and ano("Primeiro ponto") == "2023-09" and ano("Mapa oficial") == "2024-06-07"
   and len(json.loads((A / "raw/ckan_xiringadores.geojson").read_text("utf-8"))["features"]) == 10)

ESP = {
    "S4-AGUA-01": (n("dom_15h"), {
        "frase": f"Numa terça às 15h, {n('ter_15h')} de {len(lug)} lugares públicos e gratuitos da nossa lista abrem, pelo horário publicado. Às 20h, são {n('ter_20h')}, {PAL[pq20]} deles parques. No domingo às 15h, {n('dom_15h')}. Se todos os de horário incerto também abrissem, seriam {mx('ter_15h')}, {mx('ter_20h')} e {mx('dom_15h')}.",
        "unidade": f"lugares abertos, de {len(lug)}", "periodo": "consultado em 29 e 30/12/2026", "forca": "terça às 15h fica na frente",
        "limite": [f"Os {len(postos)} postos de saúde", "fecham às 19h em dia útil"]}),
    "S4-AGUA-02": (len(domc), {
        "frase": [f"No domingo às 15h, {len(domc)} lugares públicos e cobertos da nossa lista têm abertura confirmada. Todos ficam a menos de {km} km uns dos outros, entre o Centro, a Praia de Iracema e o Meireles.", "a lista tem parques abertos", "museus privados gratuitos, como o da Fotografia, na Varjota."],
        "periodo": "consultado em 29 e 30/12/2026",
        "limite": ["os dois centros culturais de bancos públicos", f"{PAL[len(privd)].capitalize()} museus privados gratuitos também abrem no domingo às 15h: {' e '.join(privd)}.", "Cucas da Barra e do Jangurussu"], "ressalva_curta": "Dois Cucas"}),
    "S4-AGUA-03": (cad["igu"], {
        "frase": f"Conferimos {len(C)} lugares. Em {cad['igu']}, o cadastro batia com o site oficial; {cad['sem']} não tinham horário; nos {cad['com']} Cucas, a comparação não é segura. {PAL[cad['cad']].capitalize()} apareciam com horário, mas estavam fechados, segundo a imprensa: a Biblioteca Dolor Barreira, à espera de reforma, e o Museu do Ceará, com obra concluída e reabertura sem data.",
        "unidade": f"de {len(C)}", "periodo": "consulta em 29/12/2026", "forca": f"{len(C) - cad['cad']} conferidos em página oficial; os {cad['cad']} fechados", "limite": f"Nos {PAL[cad['com']]} Cucas"}),
    "S4-AGUA-04": (2, {
        "frase": f"Em 26 de dezembro, sábado em que Fortaleza atingiu o nível de emergência por calor na escala do Observatório, segundo a imprensa, a Biblioteca Estadual (9h às 17h) e a Pinacoteca (12h às 20h) anunciaram abertura no horário normal. Dos {len(postos)} postos de saúde, {dez('aberto') + dez('só vacina')} estavam na lista de abertos, {dez('só vacina')} só para vacinação.",
        "periodo": "26/12/2026"}),
    "S4-AGUA-05": (len(sempre), {
        "frase": f"Em {len(S)} semanas de 2026 com lista de trechos publicada em jornal, só {PAL[len(sempre)]} trechos estiveram sempre próprios para banho: o Aterrinho, em Iracema, e a rua José Vilar, no Meireles. {PAL[len(nunca)].capitalize()} nunca estiveram: {PAL[nm]} no Mucuripe e a foz do Rio Ceará.",
        "unidade": f"de {len(T)}", "periodo": f"{len(S)} semanas entre {dm(S[0]['semana_ate'])} e {dm(S[-1]['semana_ate'])}/2026",
        "forca": f"em {PAL[len(json.loads((A / 'praias_conferencia.json').read_text('utf-8')))].replace('dois', 'duas')} semanas com dois jornais",
        "limite": [f"traz os {len(T)} trechos: a rua Bom Jesus aparece em {jesus} semanas", "o jornal anuncia 16 trechos próprios e lista 15: usamos a lista"]}),
    "S4-AGUA-06": (max(fim), {
        "frase": f"Em 2026, a praia mudou muito ao longo do ano. Nos boletins de maio, de {min(mai)} a {max(mai)} trechos estavam próprios para banho. De meados de novembro ao fim de dezembro, foram de {min(fim)} a {max(fim)}, dos {len(T)} monitorados.",
        "periodo": f"maio e {dm(min(s['semana_ate'] for s in S if s['semana_ate'] >= '2026-11'))} a {dm(S[-1]['semana_ate'])}/2026", "forca": f"{PAL[len(mai)]} boletins em maio e {PAL[len(fim)]} no fim do ano", "limite": ["Notícias associam a piora às chuvas", "É um ano só"], "ressalva_curta": "Um ano só"}),
    "S4-AGUA-07": (150, {
        "frase": ["A Prefeitura abriu em 2024 um edital para 150 pontos de água e névoa. Nenhuma empresa se inscreveu, diz o aviso oficial de 26 de dezembro daquele ano.", "Os do piloto já tinham saído das ruas, segundo a imprensa.", "Bebedouros foram prometidos para janeiro de 2027."],
        "periodo": "ago a dez/2024", "limite": "A imprensa fala em oito totens; o mapa oficial tem dez pontos", "fonte_nome": "Credenciamento 010/2024"}),
}
NUMERO = re.compile(r"\d+|\b(?:dois|duas|três|quatro|cinco|seis|sete|oito|nove|dez|onze|doze|metade|dobro)\b", re.I)


def sobra(texto, trechos):
    """Trechos esperados que faltam e números do texto que nenhum trecho explica."""
    falta = [t for t in trechos if t not in texto]
    for t in sorted(trechos, key=len, reverse=True):
        texto = texto.replace(t, " § ")
    return falta, [texto[max(0, m.start() - 25):m.end() + 25] for m in NUMERO.finditer(texto)]


ok("fichas: são as sete esperadas", list(F) == list(ESP))
for i, (valor, campos) in ESP.items():
    f, ruins = F.get(i, {}), []
    if f.get("valor") != valor:
        ruins.append(("valor", f.get("valor"), valor))
    for k in ("frase", "unidade", "periodo", "forca", "limite", "fonte_nome", "ressalva_curta"):
        e = campos.get(k, [])
        falta, resto = sobra(f.get(k, ""), [e] if isinstance(e, str) else e)
        if falta or resto:
            ruins.append((k, "falta" if falta else "número sem conta", falta or resto))
    if isinstance(campos["frase"], str) and f.get("frase") != campos["frase"]:
        ruins.append(("frase", "diferente da conta"))
    ok(f"{i}: todo número da ficha bate com os dados", not ruins, ruins)
CAMPOS = ["id", "capitulo", "frase", "valor", "unidade", "periodo", "lugar", "tipo", "forca", "limite", "fonte_nome", "fonte_url", "consulta", "licenca", "ressalva_curta", "dados"]
ok("fichas: campos, limite de 7 e ressalva até 90 letras", len(F) <= 7 and all(list(f) == CAMPOS and f["capitulo"] == 2 and f["consulta"] == "2026-12-29" and len(f["ressalva_curta"]) <= 90 and all(str(v) for v in f.values()) and (RAIZ / f["dados"]).exists() for f in F.values()))

# 7b. Report: mesma regra, no texto inteiro
rep = (RAIZ / "reports/sprint4/agua.md").read_text("utf-8")
linha = lambda nome, m: f"| {nome} | " + " | ".join(str(n(m, e)) for e in ("aberto", "fechado", "divergente", "nao_informado")) + f" | {n(m)} a {mx(m)} |"
osm = sum("OpenStreetMap" in r["coord_fonte"] for r in R)
priv = sum(r["tipo"] == "museu privado gratuito" for r in R)
pagos = sum(r["gratuito"] == "nao" for r in R)
diario = [r for r in lug if r["tipo"].startswith("parque") and all(r[d] != "fechado" for d in DIAS) and all(r[d][-5:] in ("21:00", "22:00") for d in DIAS)]
bib = sum(r["nome"] in ("Biblioteca Infantil Herbênia Gurgel", "Biblioteca Cristina Poeta") and r["ter_15h"] == "aberto" for r in R)
esperado = [
    "Capítulo 2: o que", "Consulta em 29 e 30/12/2026.", "sprint4/agua",
    f"| 01 | De {len(lug)} lugares públicos e gratuitos, {n('ter_15h')} abrem terça às 15h, {n('ter_20h')} às 20h e {n('dom_15h')} no domingo às 15h |",
    f"| 02 | Os {len(domc)} lugares públicos e cobertos com abertura confirmada no domingo ficam a menos de {km} km uns dos outros |",
    f"| 03 | Contexto: de {len(C)} lugares conferidos, {cad['igu']} tinham o mesmo horário no cadastro e {cad['cad']} estavam fechados |",
    "| 04 | Em 26/12, dia de emergência por calor, Biblioteca Estadual e Pinacoteca anunciaram abertura no horário normal |",
    f"| 05 | Só {len(sempre)} dos {len(T)} trechos de praia estiveram próprios em todas as {len(S)} semanas lidas; {len(nunca)} nunca estiveram |",
    f"| 06 | Trechos próprios: {min(mai)} a {max(mai)} em maio, {min(fim)} a {max(fim)} no fim do ano |",
    "| 07 | O edital para 150 pontos de água terminou sem interessados |",
    linha("Terça, 15h", "ter_15h"), linha("Terça, 20h", "ter_20h"), linha("Sábado, 15h", "sab_15h"), linha("Domingo, 15h", "dom_15h"),
    f"Dos {n('ter_20h')} abertos às 20h, {pq20} são parques.", "Quem fecha às 20h em ponto conta como fechado às 20h, como a Biblioteca Estadual.",
    f"Os {len(postos)} postos abrem de segunda a sexta, das 7h às 19h.", "No domingo há rodízio: " + frase_dom.replace("aviso achado", "[aviso achado](dados-avisos.md)"),
    f"em {PAL[len(mutirao)]} houve mutirão, de {mutirao[0]} a {mutirao[-1]} postos, com hora marcada",
    f"{PAL[pagos].capitalize()} terminais cobram passagem", f"{PAL[priv].capitalize()} museus privados e gratuitos estão no CSV",
    f"{PAL[len(privd)].capitalize()} abrem no domingo às 15h: o da Fotografia, na Varjota, e o da Fundação Edson Queiroz.",
    f"reproduzidos por {PAL[len({s['fonte'] for s in S})]} jornais",
    "1. **Set/2023:** primeiro ponto", "2. **Jun/2024:** mapa oficial com 10 pontos.", "3. **23/08/2024:** edital para 150 estações", "4. **19/11/2024:** os oito do piloto", "5. **26/12/2024:** edital declarado deserto",
    "6. **Dez/2026:** prefeito promete bebedouros a partir da segunda quinzena de janeiro de 2027; a Câmara aprova uma sugestão", "As duas Paradinhas, de 2026,",
    f"Os {len(C)} lugares não foram sorteados.", "É um ano só,",
    f"{len(postos)} postos, {PAL[cad['com']]} Cucas e {PAL[bib].replace('dois', 'duas')} bibliotecas municipais",
    f"Em 26/12, {dez('aberto') + dez('só vacina')} dos {len(postos)} postos estavam na lista de abertos, {dez('só vacina')} deles só para vacinação.",
    f"{PAL[len(diario)].capitalize()} parques abrem todos os dias até 21h ou 22h.",
    f"As coordenadas de {osm} lugares vêm do OpenStreetMap", "data/sprint4/FONTES.md",
    f"1. A Caixa Cultural entrou na conta: de {len(lug) - 1} para {len(lug)} lugares, e de {len(domc) - 1} para {len(domc)} cobertos no domingo.",
    f"2. Dois boletins de praia descartados por erro de leitura voltaram: {len(S)} semanas, e {len(nunca)} trechos nunca próprios, não {len(nunca) + 1}.",
    "3. As fichas 03, 04 e 06 perderam", f"Postos: de {pmin} a {pmax} no domingo, não 6 a 11.",
]
falta, resto = sobra(rep, esperado)
ok("report: todo número bate com os dados", not falta and not resto, (falta, resto))
ok("report: até 900 palavras e marcado como rascunho", len(rep.split()) <= 900 and rep.startswith("# RASCUNHO"), len(rep.split()))
# 7c. Report 010: o trecho que vem antes de cada citação S4-AGUA, e as outras frases que usam estes dados
r010 = (RAIZ / REP010).read_text("utf-8")
tipos = {r["tipo"] for r in domc}
ESP010 = {
    "S4-AGUA-02": ["a nossa lista tem domingo confirmado em biblioteca, museus e centros culturais entre o Centro, a Praia de Iracema e o Meireles, e em parques de outras áreas"],
    "S4-AGUA-03": [f"Reunimos {len(cob)} lugares públicos, gratuitos e cobertos, como bibliotecas e centros culturais, fora os postos.", f"{PAL[cad['cad']].capitalize()} estão fechados hoje, segundo a imprensa"],
    "S4-AGUA-06": ["no fim de 2026", f"de {min(fim)} a {max(fim)} dos {len(T)} trechos monitorados estavam próprios para banho.", f"Em maio, eram só de {min(mai)} a {max(mai)}"],
}
citados, ruins = [], []
for par in r010.split("\n"):
    ini = 0
    for m in re.finditer(r"\(\[(S4-\w+-\d\d)\]\([^)]*\)\)", par):
        if m[1].startswith("S4-AGUA"):
            citados.append(m[1])
            falta, resto = sobra(par[ini:m.start()], ESP010.get(m[1], ["citação sem conferência neste teste"]))
            if falta or resto:
                ruins.append((m[1], falta, resto))
        ini = m.end()
ok("report 010: cada citação S4-AGUA bate com os dados", not ruins and sorted(citados) == sorted(ESP010) and r010.count("[S4-AGUA-") == len(citados), (ruins, citados))
ok("report 010: os lugares de domingo são os da frase", tipos == {"biblioteca", "museu", "centro cultural"} and any(r["dom_15h"] == "aberto" and r["tipo"].startswith("parque") for r in lug), tipos)
ok("report 010: total repetido e créditos", re.findall(r"Se todos os (\d+) abrissem", r010) == [str(len(cob))] and f"{PAL[osm].capitalize()} coordenadas: © OpenStreetMap" in r010
   and all(s["fonte"].split(",")[0] in r010.split("Praias: boletins")[-1].split("\n")[0] for s in S), (osm, {s["fonte"] for s in S}))
ok("manifesto diz quem construiu, auditou e corrigiu", all("opus" in MOD.get(k, "") for k in ("construiu", "auditou", "corrigiu")))

# 8. Arquivos brutos e privacidade
ruins = [m["id"] for m in M if m["arquivo"] and hashlib.sha256((A / m["arquivo"]).read_bytes()).hexdigest() != m["sha256"]]
ok("bruto igual ao manifesto", not ruins, ruins)
txt = "".join(p.read_text("utf-8") for p in A.glob("*.*")) + rep
ok("sem caminho local, e-mail ou telefone", not re.search(r"[A-Z]:\\|/Users/|[\w.]+@[\w.]+\.\w+|\(85\)", txt))

print(f"\n{len(falhas)} falha(s)")
sys.exit(bool(falhas))

# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Testes da frente S3-E. Uso: uv run scripts/sprint3/e_acao/testar.py [raiz] [--gerar]

--gerar reescreve reports/facts/propostas/S3E.md a partir de evidencias.csv e do manifesto.
Sai com código 1 se algum teste falhar.
"""
import csv, hashlib, json, re, sys, unicodedata
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
args = [a for a in sys.argv[1:] if not a.startswith("--")]
RAIZ = Path(args[0]) if args else Path(__file__).resolve().parents[3]
DADOS = RAIZ / "data/sprint3/e_acao"
REL = RAIZ / "reports/008-o-que-fazer-no-calor.md"
LIC = RAIZ / "docs/legal/FONTES_SPRINT3.md"
FATOS = RAIZ / "reports/facts/propostas/S3E.md"
COLUNAS = ["id", "fonte_id", "valor_fonte", "valor_relatorio", "unidade_fonte", "periodo_fonte",
           "trecho", "fato", "status", "observacao"]
STATUS = {"PENDENTE_VERIFICACAO"}
CAMPOS = ["Ação", "Por quê", "Onde primeiro", "Quem", "Tempo até o efeito", "Evidência", "Custo",
          "Efeito colateral", "Como medir"]
HORIZONTES = ["72 horas", "30 dias", "Antes da quadra chuvosa", "6 a 12 meses", "2 a 5 anos"]
NUM = {"três": "3", "eight": "8", "oito": "8", "onze": "11", "m2/hab": ""}
falhas, n = [], 0


def ok(cond, msg):
    global n
    n += 1
    if not cond:
        falhas.append(msg)


def norm(t):
    t = unicodedata.normalize("NFKC", t).replace("\\n", " ").replace("\uf0b0", "°")
    return re.sub(r"\s+", " ", t).lower()


def digitos(t):
    for k, v in NUM.items():
        t = t.lower().replace(k, v)
    return "".join(re.findall(r"\d", t))


manifesto = json.loads((DADOS / "manifesto_coleta.json").read_text(encoding="utf-8"))
por_id = {}
for i in manifesto:
    if i["arquivo"] and i["http"] == 200:
        por_id[i["id"]] = i
    if i["arquivo"]:
        p = DADOS / i["arquivo"]
        if not p.exists():
            ok(False, f"arquivo ausente: {i['id']}")
            continue
        b = p.read_bytes()
        ok(hashlib.sha256(b).hexdigest() == i["sha256"], f"SHA-256 difere: {i['id']}")
        ok(len(b) == i["bytes"], f"tamanho difere: {i['id']}")
    ok(i["termo"] != "nao verificado", f"termo não preenchido: {i['id']}")

with open(DADOS / "evidencias.csv", encoding="utf-8", newline="") as f:
    leitor = csv.DictReader(f)
    linhas = list(leitor)
    if leitor.fieldnames != COLUNAS:
        print(f"FALHA: colunas de evidencias.csv: {leitor.fieldnames}")
        sys.exit(1)


def texto_fonte(i):
    p = DADOS / i["arquivo"]
    t = p.with_suffix(".txt")
    return norm((t if t.exists() else p).read_text(encoding="utf-8", errors="replace"))


def tabela():
    s = ["| ID | Fato | Valor | Fonte primária | Data da coleta (UTC) | SHA-256 | Status proposto | Observação |",
         "|---|---|---|---|---|---|---|---|"]
    for r in linhas:
        m = por_id[r["fonte_id"]]
        s.append(f"| {r['id']} | {r['fato']} | {r['valor_relatorio']} | [{r['fonte_id']}]({m['url']}) | "
                 f"{m['data_utc'][:10]} | `{m['sha256']}` | {r['status']} | {r['observacao']} |")
    return "\n".join(s)


CAB = """# Propostas de fatos: Sprint 3-E (o que fazer)

> **RASCUNHO.** Propostas de um agente de IA, para auditoria por outro agente. Nada aqui altera o FACTS_LOG.md.
> O trecho literal de cada fonte está em `data/sprint3/e_acao/evidencias.csv`.
> Quando a observação começa com "Imprensa", só encontrei em jornal: falta o documento original.
> Arquivo gerado por `uv run scripts/sprint3/e_acao/testar.py --gerar`.

"""
if "--gerar" in sys.argv:
    FATOS.write_text(CAB + tabela() + "\n", encoding="utf-8", newline="\n")

rel = REL.read_text(encoding="utf-8")
paragrafos = [norm(p) for p in rel.split("\n")]
ids = [r["id"] for r in linhas]
ok(len(ids) == len(set(ids)), "ID repetido em evidencias.csv")
cache = {}
for r in linhas:
    k = r["id"]
    ok(r["status"] in STATUS, f"{k}: status inválido")
    m = por_id.get(r["fonte_id"])
    if not m or not (DADOS / m["arquivo"]).exists():
        ok(False, f"{k}: fonte sem arquivo")
        continue
    t = cache.setdefault(r["fonte_id"], texto_fonte(m))
    tr = norm(r["trecho"])
    pos = t.find(tr)
    ok(pos >= 0, f"{k}: trecho não está na fonte")
    ok(norm(r["valor_fonte"]) in tr, f"{k}: valor fora do trecho")
    ok(norm(r["unidade_fonte"]) in tr or r["unidade_fonte"] == "RR" and "rr" in tr, f"{k}: unidade fora do trecho")
    ok(norm(r["periodo_fonte"]) in t, f"{k}: período não está na fonte")
    ok(digitos(r["valor_fonte"]) == digitos(r["valor_relatorio"]), f"{k}: valor da fonte difere do relatório")
    tag = f"[e-{k[-2:]}]"
    usos = [p for p in paragrafos if tag in p]
    ok(bool(usos), f"{k}: não citado no relatório")
    ok(all(norm(r["valor_relatorio"]) in p for p in usos), f"{k}: relatório cita sem o valor '{r['valor_relatorio']}'")
citados = {f"NOVO-S3E-{x}" for x in re.findall(r"\[E-(\d\d)\]", rel)}
ok(citados <= set(ids), f"relatório cita ID inexistente: {citados - set(ids)}")

# Períodos escritos no relatório, conferidos com a leitura das fontes
PERIODOS = [
    "simulação da Prefeitura, de setembro de 2025 a agosto de 2026",
    "Em 2025, no mesmo período, foram 268 limpezas",
    "Outubro, novembro e dezembro de 2026 aparecem com zero, contra 35 em 2025",
    "Entre as semanas 27 e 49 de 2026, contra 2025, os casos prováveis subiram 498,6%",
    "mudas e árvores de fevereiro a maio de 2027",
    "forte ou muito forte até janeiro a março, segundo a NOAA em dezembro",
    "muito forte entre dezembro e fevereiro, segundo o painel federal de novembro",
    "UTCI alto caíram em março e abril",
    "80% [E-20] em março; mais de 75% em funcionamento em novembro",
    "Entre as semanas 27 e 49, os casos prováveis no estado subiram 498,6% [E-38] em relação a 2025",
    "projeção que vai só até a semana 4 de 2027",
    "quatro meses depois de seca extrema",
]
for f in PERIODOS:
    ok(f in rel, f"período ausente ou alterado no relatório: {f}")

# Contas feitas por mim, refeitas aqui
ok(f"{100 * (135 / 268 - 1):.1f}".replace(".", ",") == "-49,6", "conta das limpezas")
ok(f"{100 * 29 / 248:.1f}" == "11.7" and "11,7%" in rel, "conta dos ônibus")

ok("RASCUNHO" in rel[:400], "relatório sem RASCUNHO no início")
for h in HORIZONTES:
    ok(re.search(rf"^### .*{re.escape(h)}", rel, re.M | re.I), f"horizonte ausente: {h}")
blocos = re.split(r"^#### ", rel, flags=re.M)[1:]
ok(len(blocos) >= 15, f"poucas medidas: {len(blocos)}")
for b in blocos:
    b = re.split(r"^#{2,3} ", b, flags=re.M)[0]
    for c in CAMPOS:
        ok(f"**{c}:**" in b, f"medida '{b[:40].splitlines()[0]}' sem campo {c}")
# Grau da medida x definição do próprio relatório
DEFINICAO = [
    "**O grau vale para a medida proposta, não para o problema que ela tenta resolver.**",
    "- **Forte:** ensaio com sorteio, ou vários estudos bons, que testou a própria medida.",
    "- **Moderada:** estudo com grupo de comparação que testou a própria medida, ou norma técnica obrigatória",
    "- **Fraca:** todo o resto.",
]
for d in DEFINICAO:
    ok(d in rel, f"definição de grau ausente ou alterada: {d[:40]}")
GRAU_DA_PROVA = {"ensaio_com_sorteio": "forte", "estudo_comparado": "moderada", "norma_obrigatoria": "moderada",
                 "antes_e_depois": "fraca", "modelo": "fraca", "orientacao_sem_teste": "fraca",
                 "outra_cidade": "fraca", "sem_teste": "fraca"}
# palavra que o texto da medida precisa trazer para sustentar o tipo de prova declarado
MARCA = {"ensaio_com_sorteio": "ensaio com sorteio", "estudo_comparado": "estudos com comparação",
         "norma_obrigatoria": "obriga"}
with open(DADOS / "graus.csv", encoding="utf-8", newline="") as f:
    graus = {g["medida"]: g for g in csv.DictReader(f)}
ok(len(graus) == len(blocos), f"graus.csv tem {len(graus)} medidas e o relatório, {len(blocos)}")
for b in blocos:
    num, titulo = re.match(r"(\d+)\. (.+)", b).groups()
    g = graus.get(num)
    if not g:
        ok(False, f"medida {num} sem linha em graus.csv")
        continue
    ok(g["titulo"] == titulo, f"medida {num}: título difere de graus.csv")
    evid = re.search(r"\*\*Evidência:\*\* (.+)", b).group(1)
    escrito = re.match(r"\w+", evid).group(0)
    esperado = GRAU_DA_PROVA.get(g["tipo_de_prova"]) if g["prova_testou"] == "a medida" else "fraca"
    ok(g["prova_testou"] in {"a medida", "parte da medida", "o problema", "nada"}, f"medida {num}: prova_testou inválido")
    ok(escrito == esperado, f"medida {num}: relatório diz '{escrito}', a definição dá '{esperado}'")
    outros = set(re.findall(r"\b(forte|moderada|fraca)\b", evid.lower())) - {escrito}
    ok(not outros, f"medida {num}: mais de um grau na mesma linha: {outros}")
    if g["prova_testou"] == "a medida" and g["tipo_de_prova"] in MARCA:
        ok(MARCA[g["tipo_de_prova"]] in evid, f"medida {num}: texto não mostra a prova '{g['tipo_de_prova']}'")

# Números e limites sem código E-nn
NUMERO = r"\d+(?:[.,]\d+)*"


def numeros(t):
    t = t.lower()
    for k, v in {"onze": "11", "dois": "2", "duas": "2", "um": "1", "três": "3", "fifteen": "15"}.items():
        t = re.sub(rf"\b{k}\b", v, t)
    return {re.sub(r"[.,]", "", x).lstrip("0") for x in re.findall(NUMERO, unicodedata.normalize("NFKC", t))}


with open(DADOS / "afirmacoes.csv", encoding="utf-8", newline="") as f:
    afirma = list(csv.DictReader(f))
for a in afirma:
    k = a["id"]
    ok(a["frase"] in rel, f"{k}: frase não está no relatório: {a['frase'][:50]}")
    if a["modo"] == "calculado":
        ok(bool(a["trecho"]), f"{k}: conta sem explicação")
        continue
    m = por_id.get(a["fonte_id"])
    if not m:
        ok(False, f"{k}: fonte fora do manifesto: {a['fonte_id']}")
        continue
    t = cache.setdefault(a["fonte_id"], texto_fonte(m))
    partes = a["trecho"].split(" […] ")
    ok(all(norm(x) in t for x in partes), f"{k}: trecho não está em {a['fonte_id']}")
    if a["modo"] == "numeros":
        falta = numeros(a["frase"]) - numeros(a["trecho"])
        ok(not falta, f"{k}: número da frase não está no trecho: {falta}")
# Todo número do relatório precisa de código E-nn, linha em afirmacoes.csv ou exceção abaixo
LIVRE = (r"https?://\S+|\]\([^)]*\)|\[E-\d\d\]|\bE-\d\d|\bNC ?\d|\bS3-[A-E]|\bNR-\d+|SHA-256|\b[Nn]íve(?:l|is) \d(?: a \d)?|\bmedida \d+|"
         r"\brascunho \[?007|\b[Nn]ota (Informativa )?1[05](/2026)?")
corpo = rel.split("## Fontes e atribuição")[0]
for n_linha, linha in enumerate(corpo.split("\n"), 1):
    if linha.startswith(("#", "> ")) or re.match(r"- \*\*(Tempo até o efeito|Como medir):\*\*", linha):
        continue  # títulos e campos que são proposta, não fato
    s_ = re.sub(r"^(\*\*)?\d+\. |^\| \d+ \|", "", linha)
    s_ = re.sub(r"\[(00[4-9])\]\(\1-[^)]+\.md\)", " ", s_)  # link para outro report, com o mesmo número
    for a in afirma:
        s_ = s_.replace(a["frase"], " ")
    for r in linhas:
        if f"[E-{r['id'][-2:]}]" in s_:
            s_ = s_.replace(r["valor_relatorio"], " ")
    sobra = re.findall(NUMERO, re.sub(LIVRE, " ", s_))
    ok(not sobra, f"linha {n_linha}: número sem lastro {sobra}: {linha[:70]}")

# Dengue: o leitor precisa ver as duas metades
resp5 = rel.split("**5. ", 1)[1].split("\n## ", 1)[0]
for f in ("passou por epidemia de dengue em 2026", "498,6%", "não de Fortaleza", "não prova que o El Niño seja a causa"):
    ok(f in resp5, f"Resposta 5 sem: {f}")
# Imprensa: linha que usa fato de jornal precisa avisar
for r in linhas:
    if r["observacao"].startswith("Imprensa"):
        for p_ in rel.split("\n"):
            if f"[E-{r['id'][-2:]}]" in p_:
                ok("imprensa" in p_.lower(), f"{r['id']}: linha sem marca de imprensa: {p_[:60]}")

perg = rel.split("## Perguntas", 1)[-1].split("\n## ", 1)[0]
q = len(re.findall(r"^\| \d+ \|", perg, re.M))
ok(10 <= q <= 15, f"perguntas: {q}")
ok("DEPENDE DE" not in rel, "sobrou marca DEPENDE DE")
onde = re.findall(r"^- \*\*Onde primeiro:\*\* .*$", rel, re.M)
ok(len(onde) == 19, f"linhas 'Onde primeiro': {len(onde)}")
for alvo in ("004-grade-e-exposicao.md", "005-calor-e-el-nino.md", "007-chuva-e-dengue-2027.md"):
    ok(any(alvo in l for l in onde), f"'Onde primeiro' sem citar {alvo}")
ok(not any("006-" in l or "superfície" in l for l in onde), "superfície usada para escolher onde agir")

ok(FATOS.exists() and FATOS.read_text(encoding="utf-8") == CAB + tabela() + "\n", "S3E.md difere de evidencias.csv + manifesto")

lic = LIC.read_text(encoding="utf-8")
ok("Isto não é parecer jurídico" in lic, "aviso jurídico ausente")
for linha in re.findall(r"^\| \*\*.*$", lic, re.M):
    ok(re.search(r"\*?(confirmado|condicionado|não encontrado)\*?", linha), f"licença sem status: {linha[:50]}")
for frase, fid in re.findall(r"“([^”]+)” \[(\w+)\]", lic):
    m = por_id.get(fid)
    ok(bool(m) and norm(frase) in cache.setdefault(fid, texto_fonte(m)), f"licença: trecho não está em {fid}")
for d, t in (("relatório", rel), ("licenças", lic)):
    for alvo in re.findall(r"\]\((\.\.?/[^)#]+)", t):
        base = REL.parent if d == "relatório" else LIC.parent
        ok((base / alvo).exists(), f"link quebrado em {d}: {alvo}")

print(f"{n} verificações, {len(falhas)} falhas")
for f in falhas:
    print(" FALHA:", f)
sys.exit(bool(falhas))

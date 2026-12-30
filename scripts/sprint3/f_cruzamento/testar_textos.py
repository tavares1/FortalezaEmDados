# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Confere os textos: sentido das frases, numeros fixos, status, redacoes contra o report 008 e regras do projeto.

    uv run scripts/sprint3/f_cruzamento/testar_textos.py [raiz]

Os textos saem dos modelos. Comparar um com o outro nao pega erro escrito no modelo (AUDIT_S3F, F8); por isso
o sentido e conferido aqui, contra resultados.json e contra os reports 005 e 008.
"""
import csv
import hashlib
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI.parents[2]
sys.path.insert(0, str(AQUI))
import escrever  # noqa: E402

F, PROP = RAIZ / "data" / "sprint3" / "f_cruzamento", RAIZ / "reports" / "facts" / "propostas"
# Modelos lidos por inteiro. Mudou o modelo? Releia o texto gerado e so entao atualize aqui.
LIDOS = {"S3F.md": "075d6738da5766b3d43a4cc8a77d10bb1919243c1efb2a524eaf09fb404900e8",
         "S3F_NOTAS.md": "1ffaedd81022aea557d1ca9db009abcd8e2aecde961e27942d29bab1bbe07b55"}
falhas, feitos = [], 0


def confere(nome: str, ok: bool, detalhe="") -> None:
    global feitos
    feitos += 1
    if not ok:
        falhas.append(f"{nome}: {detalhe}")


bruto = (F / "resultados.json").read_bytes()
R = json.loads(bruto)
textos = {n: (PROP / n).read_text("utf-8") for n in escrever.TEXTOS}
modelos = {n: (AQUI / "modelos" / n).read_text("utf-8") for n in escrever.TEXTOS}
fatos, notas = textos["S3F.md"], textos["S3F_NOTAS.md"]
rep = lambda n: next((RAIZ / "reports").glob(f"{n}-*.md")).read_text("utf-8")

# ---------- texto gerado contra modelo e numeros atuais
sem_sha = lambda t: re.sub(r"[0-9a-f]{64}", "", t)
try:
    for n, t in escrever.montar(R, hashlib.sha256(bruto).hexdigest()).items():
        confere(f"gerado: {n} igual ao modelo com os numeros atuais", sem_sha(t) == sem_sha(textos[n]))
        confere(f"SHA-256 citado em {n}", t == textos[n])
except SystemExit as err:
    confere("conclusoes sustentadas pelos numeros", False, err)
for n, t in modelos.items():
    confere(f"SHA-256 do modelo lido {n}", hashlib.sha256(t.encode()).hexdigest() == LIDOS[n], "o modelo mudou: releia o texto gerado e atualize LIDOS")

# ---------- sentido: cada frase tem de estar no texto E valer nos numeros
A, K = R["associacao"]["principal"], R["condicoes"]
zero = lambda t: t[1] <= 0 <= t[2]
neg = lambda t: t[2] < 0
v = lambda t: escrever.br(t[0], 2, True)
FRASES = [
    (notas, "**Não há prova de que a superfície ajude a escolher onde cuidar primeiro.** Não a use como filtro.", True),
    (notas, f"não vimos diferença clara entre lugares de menor renda e sem árvore e o resto da cidade: {v(A['triagem_menos_resto'])} °C", zero(A["triagem_menos_resto"])),
    (notas, f"No quinto mais quente estão {A['pct_quente_na_triagem'][0]}% ({A['pct_quente_na_triagem'][1]}% a {A['pct_quente_na_triagem'][2]}%) dos seus moradores, contra {A['pct_quente_no_resto'][0]}%", True),
    (notas, "no resto; a diferença inclui zero.", zero(A["pct_quente_triagem_menos_resto"])),
    (notas, "O resto mistura lugares mais frescos e mais quentes.", A["triagem_menos_maior_renda"][0] > 0 > A["triagem_menos_resto_sem_maior_renda"][0]),
    (notas, f"só o quinto de maior renda se destaca, mais fresco: {v(A['renda_5_menos_demais'])} °C", neg(A["renda_5_menos_demais"])),
    (notas, "O meio é mais quente que a menor renda.", A["renda_3"][0] > A["renda_1"][0]),
    (notas, f"o quinto com mais árvore é mais fresco: {v(A['sem_arvore_1_menos_demais'])} °C", neg(A["sem_arvore_1_menos_demais"])),
    (notas, f"A copa vista do satélite acompanha melhor a superfície: correlação {v(A['correlacao_copa_vista_do_satelite'])}", abs(A["correlacao_copa_vista_do_satelite"][0]) > abs(A["correlacao_sem_arvore"][0])),
    (notas, "o quinto mais quente deixaria fora perto de 80% de um grupo qualquer.", abs(K["central"]["pct_que_sairia_na_cidade_toda"] - 80) <= 5),
    (notas, "ela quase não acompanha a sensação térmica: 0,039 em 260 pares, de só 11 estações (report 005), misturando datas.", True),
    (notas, f"de {escrever.mil(K['central']['lugar']['idosos_e_criancas'])} idosos e crianças, sobrariam {escrever.mil(K['central']['lugar_e_mais_quente']['idosos_e_criancas'])}.", True),
    (notas, f"explicam {100 * R['variacao_da_superficie_explicada']['renda_arvore_e_idade|cidade']['blocos_nao_vistos']:.0f}% da superfície em blocos não vistos.", True),
    (notas, "Não testamos resultado de saúde.", True),
    (notas, "A diferença média para o resto inclui zero nos três.", all(zero(A[c]) for c in ("triagem_menos_resto", "triagem_estrito_menos_resto", "triagem_amplo_menos_resto"))),
    (notas, "não é ar, sensação térmica nem noite. Associação entre lugares, não causa.", True),
    (notas, "A superfície saiu das medidas 4, 7, 8, 13, 14 e 17 por falta de prova de que ajude.", True),
    (fatos, "**Superfície às 9h45 não é temperatura do ar, sensação térmica nem calor noturno.** Tudo aqui é associação entre lugares. A renda é do lugar, não da pessoa.", True),
    (fatos, "Não vimos diferença clara; o intervalo inclui zero. Não confirma a hipótese da sprint.", zero(A["triagem_menos_resto"])),
    (fatos, f"inclui zero na conta principal; em {sum(not zero(c['renda_1_menos_5']) for c in R['associacao'].values())} das {len(R['associacao'])} variantes, não", zero(A["renda_1_menos_5"])),
    (fatos, "Só 5 variantes mudam os dados", sum(n.startswith(("so_", "sem_", "tres_")) for n in R["associacao"]) == 5),
    (fatos, "Não usar como lista de prioridade", True),
]
for t, frase, vale in FRASES:
    confere(f"frase presente: {frase[:60]}", frase in t)
    confere(f"frase verdadeira: {frase[:60]}", vale)
cinco = rep("005")
confere("0,039, 260 pares e 11 estacoes como no report 005", re.search(r"\*\*260 pares\*\*[^\n]*11 estações[^\n]*ρ = 0,039", cinco) is not None)

# ---------- numeros escritos a mao nos modelos: so os conhecidos
FIXOS = {"S3F.md": "256 3 8/9 2022 2022 2013 2026 29/12/2026 95 9 45 1 0 4 60 80 40 07 5 1,5 100 10".split(),
         "S3F_NOTAS.md": "9 45 95 0,039 260 11 005 2 0,5 1 1,5 0 4 60 80 20 40 50 30 10 3 5 2022 2013 2026 004 007 008 1979 14 7 8 13 17 18 19".split()}
for n, m in modelos.items():
    corpo = re.sub(r"\{\{.+?\}\}|`[^`]*`|\]\([^)]*\)|^\d+\. |S3-?[A-F]|ERA5|C2 L2|km²", " ", m, flags=re.M)
    achados = set(re.findall(r"\d+(?:[.,/]\d+)*", corpo))
    confere(f"numeros fixos de {n}", achados <= set(FIXOS[n]), sorted(achados - set(FIXOS[n])))

for n in ("estrito", "central", "amplo"):
    confere(f"corte {n} descrito como foi calculado", "| {}: {}%, {}%, {}% |".format(n.capitalize(), *R["parametros"]["cortes"][n]) in notas)

# ---------- fatos: status e identificadores
linhas = [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in fatos.splitlines() if ln.startswith("| `NOVO-")]
confere("nove fatos, em ordem", [x[0] for x in linhas] == [f"`NOVO-S3F-{i:02d}`" for i in range(1, 10)])
for x in linhas:
    confere(f"status de {x[0]}", len(x) == 5 and x[3] == "`PENDENTE_VERIFICACAO`", x[3:4])
for n, t in textos.items():
    confere(f"nada liberado em {n}", not re.search(r"\b(LIBERAD|APROVAD|AUDITAD)[OA]S?\b", t))
    ruim = re.findall(r"\bpior(?:es)?\b|\branking|\bcausad?[ao]?s? (?:por|pel[ao]|d[ao])\b|\bprova(?:mos|do) que\b|mais afetad\w+|\bpobres?\b|\bcarentes?\b|\bperigos\w+", t, re.I)
    confere(f"linguagem de {n}", not ruim, ruim)

# ---------- as 16 redacoes contra o report 008, em sentido
oito = rep("008")
VAZIAS = set("onde para como pela pelo pelos pelas entre eles elas esse essa este esta dele dela uma uns umas".split())
POLOS = set("menor maior sem sob menos pior melhor".split())


def palavras(t: str) -> set[str]:
    t = re.sub(r"\]\([^)]*\)", " ", t)
    t = t.replace("60+", "60 anos").replace("80+", "80 anos").replace("ERA5", "modelo")
    t = "".join(c for c in unicodedata.normalize("NFD", t.lower()) if not unicodedata.combining(c))
    return {w[:5] for w in re.findall(r"[a-z]{4,}|\b[68]0\b|\b\d+h\b|1979", t) if w not in VAZIAS}


def polos(t: str) -> set[str]:
    return POLOS & set(re.findall(r"\w+", t.lower()))


alvo = {"Abertura": re.search(r"^- \*\*O calor não tem alta contínua.*$", oito, re.M)[0]}
for bloco in re.split(r"^#### ", oito, flags=re.M)[1:]:
    num = re.match(r"\d+", bloco)[0]
    campo = "Como medir" if num == "9" else "Onde primeiro"
    if m := re.search(rf"^- \*\*{campo}:\*\*(.*)$", bloco, re.M):
        alvo[num] = m[1]
tab = {}
for ln in notas.split("## Redação")[1].splitlines():
    if m := re.match(r"\| (Abertura|\d+)\b[^|]*\| ([^|]+) \| ([^|]+) \|", ln):
        tab[m[1]] = (m[2], m[3])
confere("16 redacoes, todas de medidas que existem no 008", len(tab) == 16 and tab.keys() <= alvo.keys(), sorted(tab.keys() - alvo.keys()))
SENTIDO = 0.75
for k, (red, fonte) in tab.items():
    if k not in alvo:
        continue
    a, b = palavras(red), palavras(alvo[k])
    igual = len(a & b) / len(a)
    confere(f"redacao {k} com o sentido do 008", igual >= SENTIDO, f"{igual:.2f}; so nas notas: {sorted(a - b)}")
    confere(f"redacao {k} sem inverter menor, maior, sem", polos(red) <= polos(alvo[k]), sorted(polos(red) - polos(alvo[k])))
    cita = set(re.findall(r"\]\((00\d)-", alvo[k])) | ({"S3-F"} if "S3F_NOTAS.md" in alvo[k] else set())
    daqui = set(re.findall(r"00\d|S3-F", fonte)) - {"008"}
    confere(f"redacao {k} com as fontes do 008", daqui == cita, f"{sorted(daqui)} contra {sorted(cita)}")
confere("superficie nao decide nenhuma medida do 008", not any(re.search(r"superf[ií]cie|006-", alvo[k]) for k in tab if k in alvo))

# ---------- regras do projeto
pal = sum(bool(re.search(r"\w", w)) for w in notas.split())
confere("notas com ate 900 palavras", pal <= 900, pal)
expo = list(csv.DictReader((RAIZ / "data" / "sprint3" / "a_grade" / "exposicao_h3_r9.csv").open(encoding="utf-8-sig", newline="")))
bairros = {r["bairro_nome"] for r in expo if len(r["bairro_nome"]) > 3}
arq = [PROP / n for n in escrever.TEXTOS] + [F / "resultados.json", F / ".gitignore"] + [p for p in AQUI.rglob("*") if p.suffix in (".py", ".md")] + [p for p in (F / "erros_plantados.json",) if p.exists()]
for p in arq:
    t = p.read_text("utf-8")
    confere(f"sem codigo de hexagono em {p.name}", not re.search(r"\b89[0-9a-f]{13}\b", t))
    confere(f"sem caminho local em {p.name}", not re.search(r"[A-Za-z]:[\\/]+Users|/home/\w|App" + r"Data|\b" + re.escape(Path.home().name) + r"\b", t, re.I))
    if p.suffix != ".py":
        achou = [b for b in bairros if re.search(rf"\b{re.escape(b)}\b", t)]
        confere(f"sem nome de bairro em {p.name}", not achou, achou)
ign = (F / ".gitignore").read_text("utf-8").split()
confere(".gitignore cobre a tabela por hexagono", "juncao_h3_r9.*" in ign and "resultados.json" in ign)
if (RAIZ / ".git").exists():
    for n in ("juncao_h3_r9.parquet", "resultados.json"):
        confere(f"git ignora {n}", subprocess.run(["git", "check-ignore", "-q", str(F / n)], cwd=RAIZ).returncode == 0)
    vis = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", str(F)], cwd=RAIZ, capture_output=True, text=True).stdout.split()
    confere("nada alem do previsto iria para o git", {Path(x).name for x in vis} <= {".gitignore", "erros_plantados.json"}, vis)
print("\n".join("FALHA " + f[:400] for f in falhas))
print(f"{feitos - len(falhas)} de {feitos} conferencias passaram; {pal} palavras nas notas")
sys.exit(bool(falhas))

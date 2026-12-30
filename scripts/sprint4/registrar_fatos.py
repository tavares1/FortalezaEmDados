# /// script
# requires-python = ">=3.11"
# ///
"""Leva as fichas da Sprint 4 para reports/facts/FACTS_LOG.md. Pode rodar de novo: refaz só o bloco da sprint."""
import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
LOG = RAIZ / "reports/facts/FACTS_LOG.md"
NOMES = {"calor": "Calor", "agua": "Água e lazer", "social": "Proteção social", "chuva": "Chuva e saneamento", "saude": "Saúde", "gasto": "Obras e gasto", "dados": "Acesso e distância"}
HIST = "| 2026-12-30 | 4 |"
limpo = lambda s: " ".join(str(s).split()).replace("|", "/")

t = LOG.read_text("utf-8")
t = re.sub(r"^\| `FACT-\d+` \| S4: .*\n", "", t, flags=re.M)
t = re.sub(r"^" + re.escape(HIST) + r".*\n?", "", t, flags=re.M)
ultimo = max(int(n) for n in re.findall(r"^\| `FACT-(\d+)`", t, re.M))
n, linhas = ultimo, []
for sigla, nome in NOMES.items():
    for f in json.loads((RAIZ / f"data/sprint4/{sigla}/fichas.json").read_text("utf-8")):
        n += 1
        linhas.append(f"| `FACT-{n:03d}` | S4: {nome} | {limpo(f['tipo'])}. {limpo(f['frase'])} | [{f['id']}](../sprint4/{sigla}.md), [laudo](../auditoria/AUDIT_S4_{sigla}_R2.md) | `AUDITADO` | `PENDENTE_REVISAO` | {limpo(f['limite'])} |")
corpo = t.rstrip("\n").split("\n")
pos = max(i for i, l in enumerate(corpo) if l.startswith("| `FACT-")) + 1
corpo[pos:pos] = linhas
corpo.append(f"{HIST} `FACT-{ultimo + 1}` a `FACT-{n}` incluídos, a partir das fichas da Sprint 4, depois de duas rodadas de auditoria. | Orquestração, com texto dos construtores |")
LOG.write_text("\n".join(corpo) + "\n", "utf-8", newline="\n")
print(f"{len(linhas)} fichas: FACT-{ultimo + 1} a FACT-{n}")

"""Triagem dos datasets do CKAN de Fortaleza por tema, com modelo local. Saída é rascunho.

Uso: python scripts/local/triar_ckan.py
"""
import csv
import json
import pathlib
import time
import urllib.request

from llm_local import MODELO, classificar

URL = "https://dados.fortaleza.ce.gov.br/api/3/action/package_search?rows=1000&fl=name,title,license_id,organization"
ROTULOS = ["calor e clima", "chuva e alagamento", "dengue e saude", "arvores e areas verdes",
           "populacao e moradia", "agua e energia", "outro assunto"]
SAIDA = pathlib.Path(__file__).resolve().parents[2] / "data/sprint3/triagem"


def main():
    bruto = SAIDA / "raw/ckan_package_search.json"
    if not bruto.exists():
        bruto.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            bruto.write_bytes(r.read())
    itens = json.loads(bruto.read_text("utf-8"))["result"]["results"]
    t = time.time()
    linhas = []
    for d in itens:
        titulo = d.get("title") or d["name"]
        linhas.append([d["name"], titulo, classificar(titulo, ROTULOS), d.get("license_id") or ""])
    with open(SAIDA / "ckan_triagem.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["dataset", "titulo", "tema_modelo_local", "licenca"])
        w.writerows(sorted(linhas, key=lambda x: (x[2], x[0])))
    print(f"{len(linhas)} itens, {MODELO}, {time.time() - t:.0f} s")


if __name__ == "__main__":
    main()

"""Leitura das fichas, da história e dos CSVs. Só biblioteca padrão."""
import csv
import json
import pathlib
import re
from decimal import ROUND_HALF_UP, Decimal

RAIZ = pathlib.Path(__file__).resolve().parents[3]
SITE = RAIZ / "site"
DADOS = RAIZ / "data" / "sprint4"
GITHUB = "https://github.com/tavares1/FortalezaEmDados"
FRENTES = "dados calor social agua chuva saude gasto".split()
MESES = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()
CHUVA = range(2, 6)  # estação chuvosa: fevereiro a maio


def ler_csv(caminho):
    with open(RAIZ / caminho, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def historia():
    return json.loads((SITE / "conteudo" / "historia.json").read_text(encoding="utf-8"))


def creditos():
    """Créditos com o texto exato pedido na revisão jurídica, um por parágrafo."""
    return [p.strip() for p in (SITE / "conteudo" / "creditos.txt").read_text(encoding="utf-8").split("\n\n") if p.strip()]


def fichas():
    todas = {}
    for frente in FRENTES:
        bruto = json.loads((DADOS / frente / "fichas.json").read_text(encoding="utf-8"))
        for f in bruto if isinstance(bruto, list) else bruto["fichas"]:
            todas[f["id"]] = {**f, "frente": frente}
    return todas


def num(valor, casas=0, milhar="."):
    """Número em português. Meio arredonda para cima."""
    d = Decimal(str(valor)).quantize(Decimal(1).scaleb(-casas), ROUND_HALF_UP)
    inteiro, _, resto = f"{d:,}".partition(".")
    return inteiro.replace(",", milhar) + ("," + resto if resto else "")


def inteiro(valor):
    return int(num(valor, 0, ""))


def preencher(texto, fs, formatos):
    """Troca {{ID.campo}} pelo valor da ficha. Campo que não existe para a montagem."""
    def troca(m):
        chave = m.group(1)
        ident, *caminho = chave.split(".")
        valor = fs[ident]
        for parte in caminho:
            valor = valor[parte]
        f = formatos.get(chave, {})
        if valor == 0 and "texto_se_zero" in f:
            return f["texto_se_zero"]
        if valor == 1 and "texto_se_um" in f:
            return f["texto_se_um"]
        if isinstance(valor, str):
            return valor
        casas = f.get("casas", 0 if float(valor).is_integer() else 1)
        return num(valor, casas, f.get("milhar", ".")) + f.get("sufixo", "")
    return re.sub(r"\{\{([^}]+)\}\}", troca, texto)

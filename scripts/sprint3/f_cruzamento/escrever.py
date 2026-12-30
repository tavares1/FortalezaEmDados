# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Preenche os textos com os numeros de resultados.json.

    uv run scripts/sprint3/f_cruzamento/escrever.py [raiz]

Os modelos ficam em modelos/. Se um numero novo desmentir uma frase, o script para e diz qual frase rever.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

RAIZ = Path(sys.argv[1]) if len(sys.argv) > 1 and __name__ == "__main__" else Path(__file__).resolve().parents[3]
MODELOS = Path(__file__).resolve().parent / "modelos"
TEXTOS = ("S3F.md", "S3F_NOTAS.md")


def br(v: float, casas: int = 2, sinal: bool = False) -> str:
    v = 0.0 if round(v, casas) == 0 else v
    s = f"{v:{'+' if sinal else ''},.{casas}f}"
    return s.translate(str.maketrans(",.", ".,")).replace("-", "−")


def mil(v: int) -> str:
    return br(v / 1000, 0 if v % 1000 == 0 else 1) + " mil"


def grau(t, casas: int = 2) -> str:
    return f"{br(t[0], casas, True)} °C ({br(t[1], casas, True)} a {br(t[2], casas, True)})"


def num(t, casas: int = 2) -> str:
    return f"{br(t[0], casas, True)} ({br(t[1], casas, True)} a {br(t[2], casas, True)})"


def pct(t) -> str:
    return f"{t[0]}% ({t[1]}% a {t[2]}%)"


def faixa(t, f=mil) -> str:
    return f"{f(t[0])} a {f(t[1])}"


def frases(R: dict) -> dict[str, bool]:
    """Cada frase de conclusao dos modelos e a condicao que a sustenta."""
    a, k, casos = R["associacao"]["principal"], R["condicoes"], R["associacao"].values()
    zero = lambda t: t[1] <= 0 <= t[2]
    v = {n: x["blocos_nao_vistos"] for n, x in R["variacao_da_superficie_explicada"].items()}
    saem = [x["pct_dos_idosos_e_criancas_que_saem"] for x in k.values() if "pct_dos_idosos_e_criancas_que_saem" in x]
    return {
        "sem diferenca clara entre os lugares da triagem e o resto, nos tres cortes": all(zero(a[c]) for c in ("triagem_menos_resto", "triagem_estrito_menos_resto", "triagem_amplo_menos_resto")),
        "o resto mistura lugares mais frescos (maior renda) e mais quentes": a["triagem_menos_maior_renda"][0] > 0 > a["triagem_menos_resto_sem_maior_renda"][0],
        "o quinto mais quente tiraria perto de 80% de um grupo qualquer": 75 <= k["central"]["pct_que_sairia_na_cidade_toda"] <= 85,
        "a parcela no quinto mais quente e menor na triagem, mas o intervalo inclui zero": a["pct_quente_triagem_menos_resto"][0] < 0 and zero(a["pct_quente_triagem_menos_resto"]),
        "lugares de maior renda sao mais frescos em todas as variantes": all(c["renda_5_menos_demais"][2] < 0 for c in casos),
        "menor renda contra maior renda inclui zero na conta principal": zero(a["renda_1_menos_5"]) and a["renda_1_menos_5"][0] > 0,
        "o meio da renda e mais quente que a menor renda": a["renda_3"][0] > a["renda_1"][0],
        "lugares com mais arvore na quadra sao mais frescos em todas as variantes": all(c["sem_arvore_1_menos_demais"][2] < 0 for c in casos),
        "sem subida continua com a falta de arvore": all(zero(c["ajuste_10_pontos_sem_arvore"]) for c in casos) and a["sem_arvore_5"][0] < a["sem_arvore_3"][0],
        "copa do satelite acompanha a superficie bem mais que a arvore na quadra": a["correlacao_copa_vista_do_satelite"][2] < -.4 and zero(a["correlacao_sem_arvore"]),
        "renda, arvore e idade explicam pouco da superficie": v["renda_e_arvore|cidade"] < .1 and v["renda_arvore_e_idade|cidade"] < .3,
        "a maior parte dos idosos e criancas sai quando a superficie vira filtro": min(saem) > 60,
        "no corte estrito sobram menos de 10 hexagonos": "suprimido" in k["estrito"]["lugar_e_mais_quente"],
        "em todos os cortes a parte quente fica abaixo do esperado": all(x["pct_dos_moradores_do_lugar_na_parte_quente"] < x["pct_esperado_se_nao_houvesse_relacao"] for x in k.values() if "pct_dos_moradores_do_lugar_na_parte_quente" in x),
        "a contagem do lugar depende muito do corte": k["amplo"]["lugar"]["idosos_e_criancas"] > 2 * k["estrito"]["lugar"]["idosos_e_criancas"],
    }


def montar(R: dict, sha: str) -> dict[str, str]:
    falsas = [f for f, ok in frases(R).items() if not ok]
    if falsas:
        raise SystemExit("Os numeros mudaram e desmentem estas frases. Reveja os modelos antes de gravar:\n- " + "\n- ".join(falsas))
    amb = {"R": R, "SHA": sha, "A": R["associacao"]["principal"], "K": R["condicoes"], "F": R["faixas"], "C": R["cobertura"], "X": R["acrescenta"], "L": R["limiares"],
           "D": R["distribuicao_por_morador_C"], "V": R["variacao_da_superficie_explicada"], "E": R["entradas_sha256"], "br": br, "mil": mil, "grau": grau, "num": num, "pct": pct, "faixa": faixa,
           "sem_zero": lambda c: sum(not v[c][1] <= 0 <= v[c][2] for v in R["associacao"].values()), "saem": lambda f: f(x["pct_dos_idosos_e_criancas_que_saem"] for x in R["condicoes"].values() if "pct_dos_idosos_e_criancas_que_saem" in x), "min": min, "max": max, "len": len}
    return {n: re.sub(r"\{\{(.+?)\}\}", lambda m: str(eval(m[1], {"__builtins__": {}}, amb)), (MODELOS / n).read_text("utf-8")) for n in TEXTOS}


def principal(raiz: Path) -> None:
    j = raiz / "data" / "sprint3" / "f_cruzamento" / "resultados.json"
    for n, t in montar(json.loads(j.read_text("utf-8")), hashlib.sha256(j.read_bytes()).hexdigest()).items():
        (raiz / "reports" / "facts" / "propostas" / n).write_text(t, "utf-8", newline="\n")
        print("gravado:", n)


if __name__ == "__main__":
    principal(RAIZ)

# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Série de balneabilidade de 2026 a partir de boletins da Semace reproduzidos por jornais.

O site da Semace bloqueia acesso automático (HTTP 403) e não foi contornado.
Cada notícia vira uma semana (a do fim de semana seguinte à publicação). Só entra como lista completa
a notícia com os trechos próprios e os impróprios. Uso: uv run scripts/sprint4/agua/praias.py
"""
import csv
import html
import json
import re
import unicodedata
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

DIR = Path(__file__).resolve().parents[3] / "data/sprint4/agua"
MINIMO = 28  # dos 33 trechos; abaixo disso a notícia não entra na série
JORNAIS = {"blogdoeliomar": "Blog do Eliomar", "oestadoce": "O Estado CE", "ibandce": "iBand CE"}
# palavra que só aparece em um trecho -> (setor, nome curto)
TRECHOS = {
    "geroncio": ("Leste", "Praia do Futuro, rua Gerôncio Brígido Neto"), "clovis mota": ("Leste", "Praia do Futuro, rua Clóvis Mota"),
    "germiniano": ("Leste", "Praia do Futuro, Caça e Pesca"), "embratel": ("Leste", "Praia do Futuro, rua Embratel"),
    "santa terezinha": ("Leste", "Praia do Futuro, Capela de Santa Terezinha"), "francisco montenegro": ("Leste", "Praia do Futuro, rua Francisco Montenegro"),
    "atualpa": ("Leste", "Praia do Futuro, rua Antônio Atualpa"), "jereissati": ("Leste", "Praia do Futuro, av. Carlos Jereissati"),
    "areninha": ("Leste", "Praia do Futuro, Areninha"), "ismael": ("Leste", "Praia do Futuro, rua Ismael Pordeus"),
    "titanzinho": ("Leste", "Titanzinho"), "teofilo ramos": ("Leste", "Abreulândia"), "rua sabiaguaba": ("Leste", "Sabiaguaba"),
    "japones": ("Centro", "Mucuripe, Jardim Japonês"), "iracema do mucuripe": ("Centro", "Mucuripe, Estátua de Iracema"),
    "porto dos botes": ("Centro", "Mucuripe, Porto dos Botes"), "mercado dos peixes": ("Centro", "Mucuripe, Mercado dos Peixes"),
    "desembargador": ("Centro", "Meireles, av. Desembargador Moreira"), "jose vilar": ("Centro", "Meireles, rua José Vilar"),
    "rui barbosa": ("Centro", "Meireles, Aterro"), "guardia": ("Centro", "Iracema, Aterrinho"), "ponte metalica": ("Centro", "Iracema, Ponte Metálica"),
    "crush": ("Centro", "Iracema, Praia dos Crush"),
    "edwiges": ("Oeste", "Leste-Oeste, Igreja de Santa Edwiges"), "filomeno": ("Oeste", "Pirambu, Praia da Leste"),
    "formosa": ("Oeste", "Pirambu, Praia da Formosa"), "theberge": ("Oeste", "Colônia, Praia do L"), "pasteur": ("Oeste", "Colônia, av. Pasteur"),
    "coqueirinho": ("Oeste", "Barra do Ceará, Coqueirinho"), "coqueiro verde": ("Oeste", "Barra do Ceará, Goiabeiras"),
    "bom jesus": ("Oeste", "Barra do Ceará, rua Bom Jesus"), "rita das": ("Oeste", "Barra do Ceará, rua Rita das Goiabeiras"),
    "foz do rio": ("Oeste", "Barra do Ceará, foz do Rio Ceará"),
}


def limpar(s):
    s = html.unescape(re.sub(r"<(?!/?(?:strong|b|em|a|span)\b)[^>]+>", "\n", s))
    return [re.sub(r"\s+", " ", l).strip() for l in re.sub(r"<[^>]+>", "", s).split("\n") if l.strip()]


def ler():
    """[(jornal, publicação, domingo, próprios, impróprios, repetidos, url)] e as linhas de lista não reconhecidas"""
    r, estranhas = [], []
    for j in JORNAIS:
        for x in json.loads((DIR / f"raw/baln_{j}_2026.json").read_text("utf-8")):
            pub = date.fromisoformat(x["date"][:10])
            lado, listas = None, {"p": [], "i": []}
            for l in limpar(x["content"]["rendered"]):
                n = unicodedata.normalize("NFD", l).encode("ascii", "ignore").decode().lower() + " "
                if len(l) < 70 and re.search("(trechos|pontos) proprios|adequados sao", n):
                    lado = "p"
                elif len(l) < 70 and re.search("(trechos|pontos) improprios", n):
                    lado = "i"
                elif lado and n.startswith(("praia", "p. ", "foz")):
                    k = [c for c in TRECHOS if c in n]
                    if len(k) == 1:
                        listas[lado].append(k[0])
                    elif k:
                        raise ValueError(f"trecho ambíguo: {l}")
                    else:
                        estranhas.append((JORNAIS[j], pub.isoformat(), "linha sem trecho reconhecido", l[:120], x["link"]))
            p, i = listas["p"], listas["i"]
            amb = set(p) & set(i)
            r.append((j, pub, pub + timedelta(days=6 - pub.weekday()), set(p) - amb, set(i) - amb, amb, x["link"]))
    return r, estranhas


def main():
    semanas = defaultdict(list)
    lidos, fora = ler()
    for n in lidos:
        k = len(n[3] | n[4])
        if n[3] and n[4] and k >= MINIMO:
            semanas[n[2]].append(n)
        else:
            m = "sem lista de trechos (texto corrido ou outro assunto)" if not k else f"lista só de {'próprios' if n[3] else 'impróprios'}" if not (n[3] and n[4]) else f"lista incompleta, menos de {MINIMO} trechos"
            fora.append((JORNAIS[n[0]], n[1].isoformat(), m, f"{len(n[3])} próprios e {len(n[4])} impróprios lidos", n[6]))
    serie, por = [], defaultdict(lambda: [0, 0])
    conf = []
    for dom in sorted(semanas):
        ns = sorted(semanas[dom], key=lambda n: (-len(n[3] | n[4]), n[0]))
        j, pub, _, p, i, amb, url = ns[0]
        for o in ns[1:]:
            comuns = (p | i) & (o[3] | o[4])
            conf.append((dom.isoformat(), len(comuns), sum((t in p) != (t in o[3]) for t in comuns)))
        for t in p:
            por[t][0] += 1
        for t in p | i:
            por[t][1] += 1
        s = {"semana_ate": dom.isoformat(), "trechos_lidos": len(p | i), "proprios": len(p), "improprios": len(i), "trechos_em_duvida": len(amb)}
        for setor in ("Leste", "Centro", "Oeste"):
            s[f"proprios_{setor.lower()}"] = sum(TRECHOS[t][0] == setor for t in p)
            s[f"lidos_{setor.lower()}"] = sum(TRECHOS[t][0] == setor for t in p | i)
        serie.append(s | {"fonte": JORNAIS[j] + ", com dados da Semace", "publicado_em": pub.isoformat(), "url": url})
    tr = sorted(({"setor": TRECHOS[t][0], "trecho": TRECHOS[t][1], "semanas_proprio": a, "semanas_lidas": b, "pct": round(100 * a / b, 1)} for t, (a, b) in por.items()),
                key=lambda r: (-r["pct"], r["trecho"]))
    for nome, l in (("praias_semanas.csv", serie), ("praias_trechos.csv", tr)):
        with (DIR / nome).open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, list(l[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(l)
    with (DIR / "praias_descartes.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["jornal", "publicado_em", "motivo", "detalhe", "url"])
        w.writerows(sorted(fora, key=lambda l: (l[1], l[0])))
    (DIR / "praias_conferencia.json").write_text(json.dumps([{"semana": a, "trechos_comparados": b, "discordancias": c} for a, b, c in conf], indent=1), "utf-8")
    return serie, tr, conf, fora


if __name__ == "__main__":
    serie, tr, conf, fora = main()
    for s in serie:
        print(*list(s.values())[:12])
    for t in tr:
        print(*t.values())
    print(conf)
    for l in fora:
        print("fora:", *l[:4])

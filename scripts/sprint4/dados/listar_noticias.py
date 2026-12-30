# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Percorre a lista de notícias de saúde da Prefeitura até 1/1/2026 e abre as que podem anunciar postos no fim de semana.
Um acesso por vez, 1,5 s entre eles. O robots.txt do site não impede /noticias. Texto bruto fica em raw/avisos (fora do git).
uv run scripts/sprint4/dados/listar_noticias.py"""
import html, json, re, time, urllib.request
from pathlib import Path

DIR = Path(__file__).resolve().parents[3] / "data/sprint4/dados/raw/avisos"
UA = "Mozilla/5.0 (compatible; pesquisa-dados-abertos)"
B = "https://www.fortaleza.ce.gov.br"
MES = {m: i + 1 for i, m in enumerate("janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split())}
CAND = re.compile(r"posto|fim de semana|fins de semana|sábado|domingo|feriad|natal|carnaval|vacina|dia d\b|mutirão|unidades? de saúde|plantão|páscoa|semana santa|réveillon", re.I)

FDS = r"postos? (de saúde )?.{0,60}(fim de semana|sábado|domingo)|(fim de semana|sábado|domingo).{0,200}postos? "  # na segunda passada, guarda a página inteira, com os links das listas


def baixa(url):
    for n in range(3):
        time.sleep(1.5 * (n + 1))
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:
            erro = e
    print("FALHA", url, erro, flush=True); return None


def limpa(s): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


DIR.mkdir(parents=True, exist_ok=True)
LISTA = DIR / "lista_pmf.json"
if not LISTA.exists():
    itens, falhas, ini = {}, [], 0
    while True:
        s = baixa(f"{B}/noticias/categoria/saude" + (f"?start={ini}" if ini else ""))
        datas = []
        if s is None: falhas.append(ini)
        else:
            for bl in s.split('class="blog-post-item"')[1:]:
                d = re.search(r"(\d\d) (\w+) (\d{4}) \d\d:\d\d", bl); h = re.search(r'btn-reveal[^>]*href="([^"]+)"', bl)
                t = re.search(r"<h2>(.*?)</h2>(.*?)</div>", bl, re.S)
                dt = f"{d[3]}-{MES[d[2].lower()]:02d}-{d[1]}"; datas.append(dt)
                itens[h[1]] = {"url": B + h[1], "data": dt, "titulo": limpa(t[1]), "resumo": limpa(t[2])}
            if not datas: falhas.append(ini)
        if datas and max(datas) < "2026-01-01" or ini > 3000 or len(falhas) > 5: break
        ini += 5
        if ini % 100 == 0: print(ini, datas[-1:], flush=True)
    LISTA.write_text(json.dumps({"falhas": falhas, "itens": list(itens.values())}, ensure_ascii=False, indent=1), "utf-8")
L = json.loads(LISTA.read_text("utf-8"))
c = [x for x in L["itens"] if x["data"] >= "2025-12-28" and CAND.search(x["titulo"] + " " + x["resumo"])]
print("notícias", len(L["itens"]), "falhas", L["falhas"], "candidatas", len(c), flush=True)
for x in c:
    f = DIR / ("pmf_" + x["data"] + "_" + x["url"].split("/")[-1][:90] + ".html")
    if f.exists() or (f.with_suffix(".txt").exists() and not re.search(FDS, f.with_suffix(".txt").read_text("utf-8"), re.I)): continue
    s = baixa(x["url"])
    if s: f.write_text(s, "utf-8")
print("fim", flush=True)

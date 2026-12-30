# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Baixa os avisos de feriado da Prefeitura (outra categoria do site) e da imprensa, para achar semanas que faltavam.
O POVO fica fora: o robots.txt do site veda robôs de IA. uv run scripts/sprint4/dados/baixar_feriados.py"""
import hashlib, html, re, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DIR = Path(__file__).resolve().parents[3] / "data/sprint4/dados/raw/avisos/feriados"
P = "https://www.fortaleza.ce.gov.br/noticias/"; G = "https://gcmais.com.br/noticias/2026/"; A = "https://anoticiadoceara.com.br/"
URLS = [P + "tag/Feriado", P + "tag/Feriado?start=5", P + "tag/Feriado?start=10",
        P + "prefeitura-de-fortaleza-informa-funcionamento-dos-servicos-publicos-no-feriado-de-7-de-setembro",
        P + "prefeitura-de-fortaleza-informa-funcionamento-dos-servicos-publicos-no-feriado-de-nossa-senhora-aparecida-no-dia-12-de-outubro",
        P + "confira-o-funcionamento-dos-atendimentos-em-saude-durante-o-feriado-da-semana-santa",
        P + "prefeitura-informa-o-funcionamento-dos-servicos-municipais-durante-o-ponto-facultativo-da-quinta-feira-e-o-feriado-da-sexta-feira-santa-2-e-3-4",
        P + "prefeitura-de-fortaleza-divulga-funcionamento-dos-orgaos-e-servicos-publicos-para-o-feriado-de-corpus-christi-4-6",
        P + "prefeitura-de-fortaleza-anuncia-funcionamento-dos-orgaos-publicos-durante-o-carnaval-2026",
        P + "prefeitura-informa-funcionamento-dos-servicos-publicos-durante-ponto-facultativo-do-dia-do-servidor-30-10-e-feriado-de-finados-2-11",
        P + "prefeitura-de-fortaleza-informa-funcionamento-dos-servicos-publicos-no-feriado-de-20-de-novembro-dia-da-consciencia-negra",
        P + "prefeitura-de-fortaleza-divulga-funcionamento-dos-orgaos-e-servicos-publicos-para-o-feriado-do-dia-do-trabalhador-1-5",
        P + "prefeitura-de-fortaleza-divulga-funcionamento-dos-orgaos-e-servicos-publicos-para-o-feriado-da-carta-magna-25-3",
        "https://diariodonordeste.verdesmares.com.br/ceara/confira-o-que-abre-e-fecha-em-fortaleza-no-feriado-da-consciencia-negra-1.3806467",
        "https://portalceara.jor.br/fortaleza-mantem-vacinacao-e-atendimento-para-sindromes-respiratorias-no-feriado/",
        G + "04/02/fortaleza-tera-oito-postos-de-saude-em-funcionamento-na-semana-santa-para-atender-casos-gripais/",
        G + "10/11/fortaleza-tera-11-postos-de-saude-abertos-no-feriado-de-12-de-outubro-veja-os-horarios",
        G + "10/29/dia-de-finados-em-fortaleza-veja-o-que-abre-e-fecha-nesta-segunda-feira-2",
        G + "04/30/fortaleza-amplia-vacinacao-contra-gripe-e-atendimento-para-sindromes-respiratorias-no-feriado-e-fim-de-semana/",
        A + "7-de-setembro-em-fortaleza-confira-o-que-abre-e-fecha/", A + "finados-veja-o-que-abre-e-fecha-em-fortaleza-durante-o-feriado/",
        A + "fortaleza-mantem-13-postos-de-saude-abertos-neste-fim-de-semana/"]
URLS += [u for u in sys.argv[1:] if u.startswith("https://")]


def site(us):  # um acesso por vez em cada site
    for u in us:
        f = DIR / (re.sub(r"\W+", "_", u.split("//")[1].replace("fortaleza.ce.gov.br/noticias", "pmf"))[:150] + ".html")
        if f.exists(): continue
        time.sleep(1.5)
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (compatible; pesquisa-dados-abertos)"}), timeout=40) as r: f.write_bytes(r.read())
        except Exception as e: print("FALHA", u, e)


DIR.mkdir(parents=True, exist_ok=True); por = {}
for u in URLS: por.setdefault(u.split("/")[2], []).append(u)
with ThreadPoolExecutor(4) as ex: list(ex.map(site, por.values()))

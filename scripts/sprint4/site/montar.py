# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Gera site/index.html a partir da história, das fichas e dos CSVs.

Uso: uv run scripts/sprint4/site/montar.py [--url https://endereco-final/]
Nenhum número da investigação é digitado aqui: tudo vem de arquivo."""
import csv
import datetime as dt
import io
import re
import sys
from html import escape as e

import graficos as g
from comum import CHUVA, GITHUB, MESES, SITE, creditos, fichas, historia, num, preencher

H, FS = historia(), fichas()
# Fontes com nome interno na ficha: aqui, em palavras comuns. O endereço de cada lugar está na lista do repositório.
LISTA_LUGARES = GITHUB + "/blob/main/data/sprint4/agua/refugios.csv"
FS["S4-DADOS-05"].update(fonte_nome="Sites oficiais dos lugares, Mapa Cultural do Ceará, OpenStreetMap, Prefeitura de Fortaleza e IBGE, Censo 2022", fonte_url=LISTA_LUGARES)
for _f in FS.values():
    _f["fonte_nome"] = _f["fonte_nome"].replace(" (UAPS)", "")
    _f["licenca"] = _f["licenca"].replace("PENDENTE_VERIFICACAO", "a confirmar")
HOJE = dt.date.fromisoformat(H["consulta"])
URL = sys.argv[sys.argv.index("--url") + 1] if "--url" in sys.argv else ""
FUNDO = {1: "cal", 2: "", 3: "cal", 4: "na-sombra", 5: "cal", 6: ""}
LARGO = {3, 6}  # capítulos em que o gráfico ocupa a largura toda


def t(texto):
    return e(preencher(texto, FS, H["formatos"]), quote=False)


def data_br(iso):
    return dt.date.fromisoformat(iso).strftime("%d/%m/%Y")


def fonte(f):
    nome = e(f["fonte_nome"])
    return f'<a href="{e(f["fonte_url"])}">{nome}</a>' if f["fonte_url"].startswith("http") else nome


def frases(x):
    return [p for p in re.split(r"(?<=[.])\s+", x.strip()) if p]


def figura(gr, nivel="h3", junto="", ja_dito=""):
    f = FS[gr["ficha"]]
    dito = {p.lower() for p in frases(ja_dito)}
    curta = " ".join([junto] * bool(junto) + [p for p in frases(f["ressalva_curta"].rstrip(".") + ".") if p.lower() not in dito])
    limite = f"<p>{e(curta)}</p>" if curta else ""
    return f'''<figure class="graf" id="g-{gr["id"]}"><{nivel} class="tit">{e(gr["titulo"])}</{nivel}><p class="sub">{e(gr["sub"])}</p>
{gr["desenho"]}
<div class="leg">{gr["legenda"]}</div>
<figcaption>{limite}<p>Fonte: {fonte(f)}. Consulta em {data_br(f["consulta"])}.</p></figcaption>
{gr["tabela"]}</figure>'''


def provas(ids):
    itens = ""
    for i in ids:
        f = FS[i]
        itens += f'<li><p><b>{e(f["frase"])}</b></p><p>Força da prova: {e(f["forca"][0].lower() + f["forca"][1:]).rstrip(".")}. {e(f["limite"])}</p><p>Fonte: {fonte(f)}. Consulta em {data_br(f["consulta"])}. Licença: {e(f["licenca"]).rstrip(".")}.</p><p><a href="{GITHUB}/blob/main/reports/sprint4/{f["frente"]}.md">Anexo completo, ficha {i}</a></p></li>'
    return f'<details class="provas"><summary>De onde vem cada número</summary><ul>{itens}</ul></details>'


def funcionou(n):
    saida = ""
    for x in H.get("funcionou", []):
        rotulo = x.get("rotulo") or x.get("titulo")  # o rótulo é texto da história: vem do JSON ou não aparece
        titulo = f"<h3>{t(rotulo)}</h3>" if rotulo else ""
        if x["capitulo"] == n:
            saida += f'<aside class="ok">{g.usa("vao-" + H["capitulos"][n - 1]["vao"])}<div>{titulo}<p>{t(x["texto"])} {t(x.get("ressalva", ""))}</p></div></aside>'
    return saida


def lista_links(links):
    itens = "".join(f'<li><a href="{e(l.get("url") or GITHUB + "/blob/main/" + l["arquivo"])}">{t(l["texto"])}</a></li>' for l in links)
    return f'<ul class="links">{itens}</ul>' if itens else ""


def elos(texto):
    """Endereço escrito no crédito vira link."""
    return re.sub(r"https?://\S+?(?=[.;]?(?:\s|$))", lambda m: f'<a href="{m[0]}">{m[0]}</a>', e(texto.strip(), quote=False))


def capitulo(c, gr):
    n = c["numero"]
    *corpo, passa = c["paragrafos"]
    links = lista_links(c.get("links", []))
    saude = f'<p class="cuidado">{t(H["aviso_saude"])}</p>' if n == 5 else ""
    passagem = f'<p class="passa miolo">{t(passa)}</p>' if n != 3 else ""
    return f'''<section class="cap {FUNDO[n]} {"largo" if n in LARGO else "lado"}" id="cap-{n}" aria-labelledby="t-{n}">
<div class="abre miolo">{g.usa("vao-" + c["vao"], "vao")}<div><h2 id="t-{n}">{t(c["titulo"])}</h2><p class="lead">{t(c["abertura"])}</p></div></div>
<div class="corpo miolo"><div class="texto">{"".join(f"<p>{t(p)}</p>" for p in corpo)}{links}{funcionou(n)}<p class="cuidado">{t(c["ressalva"])}</p>{saude}{provas(c["fichas"]) if n not in LARGO else ""}</div>
{figura(gr, ja_dito=c["ressalva"])}</div>
{f'<div class="miolo">{provas(c["fichas"])}</div>' if n in LARGO else ""}{passagem}</section>'''


def virada():
    """O sol dá lugar à chuva: os doze meses de 2027, com gota na estação chuvosa."""
    passa = H["capitulos"][2]["paragrafos"][-1]
    b = "".join(f'<li class="{"agua" if m in CHUVA else ""}">{g.usa("vao-chuva" if m in CHUVA else "bloco", "mes")}<abbr title="{n}">{n[0].upper()}</abbr><i>{n}</i></li>' for m, n in enumerate(MESES, 1))
    return f'<section class="virada" aria-labelledby="t-v"><div class="miolo"><h2 id="t-v">{t(passa)}</h2></div><ol class="ano" aria-label="Meses de {HOJE.year + 1}; a estação chuvosa vai de fevereiro a maio">{b}</ol></section>'


def sprite():
    s = (SITE / "marca" / "vaos.svg").read_text(encoding="utf-8")
    novos = ('<symbol id="bloco" viewBox="0 0 64 64"><path style="fill:var(--vao-bloco,var(--sombra))" d="M0 0h64v64H0z"/></symbol>'
             '<symbol id="porta-fechada" viewBox="0 0 64 64"><path style="fill:var(--vao-bloco,var(--sombra))" d="M0 0h64v64H0z"/><path fill="none" style="stroke:var(--luz-folha)" stroke-width="3.5" d="M17.5 64V30a14.5 14.5 0 0 1 29 0v34"/></symbol>')
    hachura = '<defs><pattern id="hach" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="3" height="8" style="fill:var(--sombra)"/></pattern></defs>'
    s = s.replace('style="display:none"', 'class="moldes" width="0" height="0" aria-hidden="true"')
    return s.replace("</svg>", novos + hachura + "</svg>")


def exportar(graf):
    """Copia só as tabelas pequenas que os gráficos mostram."""
    feitos = []
    for gr in graf:
        linhas = [[re.sub(r"<[^>]+>", "", c).replace("&amp;", "&").replace("&quot;", '"').replace("&#x27;", "'") for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", tr)] for tr in re.findall(r"<tr>(.*?)</tr>", gr["tabela"])]
        saida = io.StringIO()
        csv.writer(saida, lineterminator="\n").writerows(linhas)
        nome = f'{gr["id"]}.csv'
        (SITE / "dados" / nome).write_text("\ufeff" + saida.getvalue(), encoding="utf-8", newline="\n")
        feitos.append((nome, re.search(r"<caption>(.*?)</caption>", gr["tabela"]).group(1), FS[gr["ficha"]], re.search(r'<p class="nota">(.*?)</p>', gr["tabela"])))
    leia = ["Fortaleza em Dados: tabelas dos gráficos", "", H["status"], "Cite a fonte original. Onde a licença está pendente, confirme antes de republicar.", "", *creditos(), ""]
    leia += [f"{n}: {c}\n  Fonte: {f['fonte_nome']}\n  Endereço: {f['fonte_url']}\n  Consulta: {data_br(f['consulta'])}\n  Licença: {f['licenca']}\n  Limite: {f['limite']}\n" + (f"  Nota: {nota[1]}\n" if nota else "") for n, c, f, nota in feitos]
    (SITE / "dados" / "LEIA-ME.txt").write_text("\n".join(leia), encoding="utf-8", newline="\n")


def gerar():
    """Devolve o HTML e os gráficos, sem gravar nada."""
    graf = [g.postos(), g.salas(), g.refugios(), g.escada(FS), g.limpeza(), g.doencas(), g.obras(dt.date.fromisoformat(FS["S4-GASTO-01"]["consulta"]))]
    feitos = [(f'{gr["id"]}.csv', re.search(r"<caption>(.*?)</caption>", gr["tabela"]).group(1)) for gr in graf]
    caps = {c["numero"]: capitulo(c, graf[c["numero"]]) for c in H["capitulos"]}
    primeira, *resto = frases(H["ideia_central"])
    resto = f'<p>{t(" ".join(resto))}</p>' if resto else ""
    nav = "".join(f'<li><a href="#cap-{c["numero"]}">{g.usa("vao-" + c["vao"])}{t(c["titulo"])}</a></li>' for c in H["capitulos"])
    ab = H["abertura"]
    # O parágrafo que abre com pergunta vira atalho na primeira tela.
    dom = next((p for p in ab["paragrafos"] if re.match(r"[^.?]+\?", p)), None)
    ident = ' id="aonde-ir"'
    atalho = f'<a href="#aonde-ir">{t(re.match(r"[^.?]+[?]", dom)[0])}</a>' if dom else ""
    hoje = "".join(f'<li><p>{t(x["texto"])}</p><p class="fonte"><a href="{e(x["url"])}">{t(x["fonte"])}<span class="so-leitor">: {t(frases(x["texto"])[0])}</span></a></p></li>' for x in H["faca_hoje"])
    perg = "".join(f'<div><dt>{t(x["a_quem"])}</dt><dd>{t(x["pergunta"])}</dd></div>' for x in H["pergunte"])
    nao = "".join(f"<li>{t(x)}</li>" for x in H["nao_sabemos"])
    baixar = "".join(f'<li><a href="dados/{n}" download>{c}</a></li>' for n, c in feitos)
    cart = "".join(f'<li>{t(c["titulo"])} <span><a href="cartoes/{i}-1200x630.png" download>deitado<span class="so-leitor">: {t(c["titulo"])}</span></a> <a href="cartoes/{i}-1080x1350.png" download>em pé<span class="so-leitor">: {t(c["titulo"])}</span></a></span></li>' for i, c in enumerate(H["cartoes"], 1))
    usadas = dict.fromkeys(i for c in H["capitulos"] for i in c["fichas"])
    lic = "".join(f'<li>{e(FS[i]["fonte_nome"])}. Licença: {e(FS[i]["licenca"]).rstrip(".")}.</li>' for i in dict.fromkeys(ab["fichas"] + list(usadas)))
    desc = t(H["subtitulo"])
    previa = URL + "cartoes/previa-1200x630.png"
    html = f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t(H["titulo"])} | Fortaleza em Dados</title>
<meta name="description" content="{desc}"><meta name="theme-color" content="#A9DCC8">
<meta property="og:type" content="article"><meta property="og:locale" content="pt_BR"><meta property="og:title" content="{t(H["titulo"])}"><meta property="og:description" content="{desc}">
<meta property="og:image" content="{previa}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{desc}"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="marca/icone.svg" type="image/svg+xml"><link rel="icon" href="marca/favicon.ico" sizes="48x48"><link rel="apple-touch-icon" href="marca/icone-180.png">
<link rel="stylesheet" href="marca/tokens.css"><link rel="stylesheet" href="estilo.css">
</head>
<body>
<!-- Gerado por scripts/sprint4/site/montar.py. Não edite à mão. -->
{sprite()}
<a class="pular" href="#conteudo">Pular para o conteúdo</a>
<header class="miolo topo-pag"><img src="marca/marca.svg" alt="Fortaleza em Dados" width="196" height="64"><p>Projeto independente. <a href="#sobre">Rascunho em revisão</a></p></header>
<main id="conteudo" tabindex="-1">
<div class="hero"><div class="miolo"><h1>{t(H["titulo"]).replace("à chuva", "à&nbsp;chuva")}</h1><p class="ideia">{t(primeira)}</p><p class="atalhos">{atalho}<a href="#hoje">O que fazer hoje</a></p>{figura(graf[0], "h2", ab["ressalva"])}</div></div>
<section class="abertura cal" aria-labelledby="t-c"><div class="miolo"><div class="dupla"><div>{"".join(f'<p class="lead"{ident if p == dom else ""}>{t(p)}</p>' for p in ab["paragrafos"])}{resto}{lista_links(ab.get("links", []))}{provas(ab["fichas"])}</div>
<nav aria-labelledby="t-c"><h2 id="t-c">O caminho</h2><ol class="caminho">{nav}</ol><p><a class="botao" href="#hoje">Ver o que fazer hoje</a></p></nav></div></div></section>
{caps[1]}{caps[2]}{caps[3]}{virada()}{caps[4]}{caps[5]}{caps[6]}
<section class="fim cal" id="hoje" aria-labelledby="t-h"><div class="miolo"><h2 id="t-h">O que fazer hoje</h2><p class="aviso">{t(H["aviso_saude"])}</p><ul class="fazer">{hoje}</ul></div></section>
<section class="fim" id="perguntar" aria-labelledby="t-p"><div class="miolo"><h2 id="t-p">O que perguntar, e a quem</h2><p>São sugestões. Não enviamos nenhum pedido.</p><dl class="perguntas">{perg}</dl></div></section>
<section class="fim cal" id="sobre" aria-labelledby="t-n"><div class="miolo dupla"><div><h2 id="t-n">O que não sabemos</h2><ul class="lista">{nao}</ul></div><div><h2>Como foi feito</h2><p>{t(H["como_foi_feito"])}</p><p class="aviso">{t(H["status"])}</p><p><a href="{GITHUB}/blob/main/reports/010-do-calorao-a-chuva.md">Ler o texto completo</a></p></div></div></section>
<section class="fim na-sombra" id="participar" aria-labelledby="t-b"><div class="miolo tripla"><div><h2 id="t-b">Baixar os dados</h2><ul class="lista">{baixar}<li><a href="dados/LEIA-ME.txt">Fontes, limites e licenças</a></li></ul></div>
<div><h2>Compartilhar</h2><ul class="lista">{cart}</ul></div>
<div><h2>Participar</h2><p>Achou um erro ou tem uma pergunta sobre a cidade? Conte para a gente. Não precisa saber programar.</p><p><a class="botao" href="{GITHUB}/issues">Abrir uma conversa no GitHub</a></p></div></div></section>
</main>
<footer class="miolo"><p><b>Projeto independente, sem vínculo com a Prefeitura de Fortaleza ou o Governo do Ceará.</b></p><p>{t(H["status"])} {t(H["aviso_saude"])} Consultas até {data_br(H["consulta"])}.</p>
<details><summary>Fontes e licenças</summary>{"".join(f"<p>{elos(p)}</p>" for p in creditos())}<ul>{lic}<li>Letra Archivo: <a href="marca/letras/LICENCA-OFL.txt">licença OFL (marca/letras/LICENCA-OFL.txt)</a>. Desenhos e marca: Fortaleza em Dados. Código: <a href="{GITHUB}/blob/main/LICENSE">licença MIT</a>.</li></ul></details><p>Esta página não rastreia você e não chama nenhum outro site.</p></footer>
</body>
</html>
'''
    html = re.sub(r"\b([Nn]ível) (\d)", "\\1\u00a0\\2", html)
    html = re.sub(r"(\d) (km|mm|°C|dias?\b)", "\\1\u00a0\\2", html)
    return html, graf


def main():
    html, graf = gerar()
    exportar(graf)
    (SITE / "index.html").write_text(html, encoding="utf-8", newline="\n")
    print("site/index.html", num(len(html.encode()) / 1024), "KB;", len(graf), "gráficos")


if __name__ == "__main__":
    main()

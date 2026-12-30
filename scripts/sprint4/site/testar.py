# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright==1.56.0", "pillow==11.3.0"]
# ///
"""Confere a página pronta no Chrome e planta erros em cópias para provar que o teste enxerga.

Uso: uv run scripts/sprint4/site/testar.py"""
import asyncio
import json
import pathlib
import re
import shutil
import sys
import tempfile
import time
from statistics import median
from decimal import ROUND_HALF_UP, Decimal
from urllib.parse import unquote, urlparse

sys.dont_write_bytecode = True
from PIL import Image
from playwright.async_api import async_playwright

import montar
from comum import GITHUB, RAIZ, SITE, creditos, fichas, historia, ler_csv, preencher

H, FS = historia(), fichas()
LIMITE_KB = 500
CSVS = {
    "postos": "dados/postos_dia_util_x_fim_de_semana", "salas": "calor/escolas_climatizacao_2024_2025",
    "refugios": "dados/refugios_por_horario_x_renda", "escada": "social/protocolo_niveis_acoes",
    "limpeza": "chuva/limpeza_canais_comparativo", "doencas": "saude/calendario", "obras": "gasto/obras"}
AVISOS = "data/sprint4/dados/avisos_fins_de_semana_2026.csv"
T = {k: ler_csv(f"data/sprint4/{v}.csv") for k, v in CSVS.items()}
ORDEM = "salas refugios escada limpeza doencas obras".split()


# ---------- números ----------
def arred(v, casas=0):
    return Decimal(str(v)).quantize(Decimal(1).scaleb(-casas), ROUND_HALF_UP).normalize()


def numeros(texto):
    """Números escritos em português: 50.861 é inteiro, 68,3 é decimal."""
    return {Decimal(m.replace(".", "").replace(",", ".")).normalize() for m in re.findall(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?", texto)}


def aceitos(obj):
    """Todo número de uma ficha ou tabela, inteiro ou com uma casa."""
    if isinstance(obj, dict):
        return set().union(*(aceitos(v) for k, v in obj.items() if k not in ("fonte_url", "sha256", "dados", "outras_fontes", "fontes_apoio")))
    if isinstance(obj, list):
        return set().union(set(), *map(aceitos, obj))
    if isinstance(obj, bool) or obj is None:
        return set()
    if isinstance(obj, (int, float)) or re.fullmatch(r"\d+(\.\d+)?", obj):
        return {arred(obj), arred(obj, 1)}
    return numeros(obj)


def permitidos():
    """Para cada parte da página, só valem os números das fichas e da tabela daquela parte."""
    d = lambda *n: {Decimal(x) for x in n}
    fic = lambda ids: set().union(*(aceitos(FS[i]) | numeros(i) for i in ids))
    ab = H["abertura"]["fichas"]
    p = {".hero": fic(["S4-DADOS-04"]) | aceitos(T["postos"]) | aceitos([{k: v for k, v in r.items() if not k.startswith("link")} for r in ler_csv(AVISOS)]) | d(1, 100), ".abertura": fic(ab)}
    for c, g in zip(H["capitulos"], ORDEM):
        ligadas = [x["ficha"] for x in H["funcionou"] if x["capitulo"] == c["numero"]]
        p[f"#cap-{c['numero']}"] = fic(c["fichas"] + ligadas) | aceitos(T[g])
    p["#cap-1"] |= d(1, 100)                       # "1 em cada 100"
    p["#cap-1"] |= {arred(100 * int(r["salas_climatizadas"]) / int(r["salas_utilizadas"])) for r in T["salas"] if r["ano"] == "2025" and r["rede"] == "Municipal"}
    p["#cap-2"] |= d(0, 25, 100)                   # eixo do gráfico
    p["#cap-2"] |= {arred(json.loads((RAIZ / "data/sprint4/dados/resumo_refugios.json").read_text(encoding="utf-8"))["todos_abertos_1000"]["total"])}
    limpezas = lambda col: sum(int(r[col]) for r in T["limpeza"])
    p["#cap-4"] |= {Decimal(limpezas(c)).normalize() for c in ("orc_2024_conclusoes", "orc_2025_conclusoes_ano", "orc_2026_conclusoes_ate_29dez")} | d(2024, 2025, 2026, 29, 12)
    p["#cap-6"] |= numeros(H["consulta"].replace("-", " "))
    p[".virada"] = d()
    p["#hoje"] = d(192, 190)                       # telefones de emergência, com fonte ao lado
    p["#perguntar"] = p["#sobre"] = d()
    p["#participar"] = d(5, 1, 2015, 2025, 2026)   # título de cartão e nomes de tabela, conferidos à parte
    p["#cap-5"] |= d(192) | {arred(100 / 12, 1)}   # se todo mês fosse igual
    p["footer"] = d(192) | numeros(" ".join(creditos())) | numeros(H["consulta"].replace("-", " ")) | set().union(*(numeros(f["fonte_nome"] + f["licenca"]) for f in FS.values()))
    return p


def frases():
    """Frases da página com a conta refeita aqui, direto do CSV. Não usa montar.py nem graficos.py."""
    br = lambda v, c=0: str(arred(v, c)).replace(".", ",") if arred(v, c) != arred(v, c).to_integral() else str(int(arred(v, c)))
    util = next(r for r in T["postos"] if r["grupo"] == "dia_util")["total"]
    fds = [float(r["total"]) for r in T["postos"] if r["estado"] == "conta"]
    m = next(r for r in T["salas"] if r["ano"] == "2025" and r["rede"] == "Municipal")
    ref = lambda mo, fx, cj="só cobertos, sem postos": next(r for r in T["refugios"] if (r["conjunto"], r["momento"], r["faixa"], r["distancia_m"]) == (cj, mo, fx, "1000"))["total"]
    faixa_renda = lambda fx, col: next(r for r in T["refugios"] if (r["conjunto"], r["momento"], r["faixa"], r["distancia_m"]) == ("só cobertos, sem postos", "dom_15h", fx, "1000"))[col]
    ate29 = lambda ano: sum(int(r[f"orc_{ano}_conclusoes_ate_29dez"]) for r in T["limpeza"])
    limp = [int(r["orc_2025_conclusoes_ano"]) for r in T["limpeza"]]
    doe = lambda n: br(sum(float(r["media_pct"]) for r in T["doencas"] if r["doenca"] == n and 2 <= int(r["mes"]) <= 5), 1)
    antes = sum(r["fim_previsto"] < "2027-02-01" for r in T["obras"])
    assert antes == 1
    salas = 100 * int(m["salas_climatizadas"]) / int(m["salas_utilizadas"])
    esc = 100 * int(m["escolas_ge1_clim"]) / int(m["escolas_ativas"])
    return [
        (".hero", f"{br(util)} em 100 de segunda a sexta"), (".hero", f"{br(median(fds))} em 100 ou menos, em metade dos domingos"), (".hero", f"foram de {br(min(fds))} a {br(max(fds))}."),
        (".abertura", f"{br(util)}% dos moradores"), (".abertura", f"{br(median(fds))}%"), (".abertura", f"Em {len(fds)} domingos de 2026 com atendimento anunciado"), (".abertura", f"entre {br(min(fds))}% e {br(max(fds))}%"),
        ("#cap-1", f"{br(esc, 1)}% das escolas"), ("#cap-1", f"{br(salas, 1)}% das salas"), ("#cap-1", f"{br(salas)} em 100 salas"),
        ("#cap-2", f"{br(ref('ter_15h', 'min'))}% dos moradores"), ("#cap-2", f"de {br(ref('dom_15h', 'min'))}% a {br(ref('dom_15h', 'max'))}%"),
        ("#cap-2", f"seriam {br(ref('sempre', 'unica', 'só cobertos, se todos abrissem'))}%"),
        ("#cap-2", f"{br(faixa_renda('min', 'renda_5_maior'))}% a {br(faixa_renda('max', 'renda_5_maior'))}%"),
        ("#cap-4", f"{ate29('2026')}"), ("#cap-4", f"contra {ate29('2025')}"),
        ("#cap-3", f"Em 2026: {FS['S4-SOCIAL-03']['valor']} dia"),
        ("#cap-4", f"das {sum(limp)} limpezas, {sum(limp[1:5])} terminaram"),
        ("#cap-5", f"{doe('Diarreia')}% na diarreia, {doe('Dengue')}% na dengue, {doe('Chikungunya')}% na chikungunya e {doe('Leptospirose')}% na leptospirose"),
        ("#cap-6", f"Das {len(T['obras'])} obras com drenagem iniciadas em 2026, só uma")]


FORA_DA_PAGINA = {"formatos", "numeros_sem_campo", "grafico", "fichas", "ficha", "vao", "url", "arquivo", "consulta", "capitulo", "numero", "frase", "dados"}


def textos(obj):
    """Todo texto da história que o leitor precisa encontrar na página."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k not in FORA_DA_PAGINA:
                yield from textos(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from textos(v)
    elif isinstance(obj, str):
        yield preencher(obj, FS, H["formatos"])


def trechos_no_csv(pagina):
    """Trechos da história que apontam a linha do CSV (campos dados e onde)."""
    erros = []
    for x in H["numeros_sem_campo"]:
        if "onde" not in x:
            continue
        o = dict(x["onde"])
        faixas, coluna = o.pop("faixas"), o.pop("coluna")
        v = []
        for fx in faixas:
            achou = [r for r in ler_csv(x["dados"]) if r["faixa"] == fx and all(r[k] == str(y) for k, y in o.items())]
            v.append(float(achou[0][coluna]) if len(achou) == 1 else float("nan"))
        if any(n != n for n in v):
            erros.append(f"trecho sem linha única no CSV: {x['trecho']}")
            continue
        certo = " a ".join("menos de 1%" if n < .5 else f"{int(arred(n))}%" for n in v)
        if certo != x["trecho"] or certo.replace(" ", "") not in pagina:
            erros.append(f"trecho não bate com o CSV: {x['trecho']}, o dado pede {certo}")
    return erros


def saude_pequena(html, tabela):
    """Contagem de saúde de 1 a 9 não aparece, nem na prova, nem na tabela: só porcentagem."""
    erros = []
    limpo = re.sub(r"<style.*?</style>", " ", html, flags=re.S) + " ".join(re.findall(r'aria-label="([^"]*)"', html))
    saude = re.compile(r"\b(mortes?|óbitos?|casos?|interna\w+|diarreia|dengue|leptospirose|chikungunya)\b", re.I)
    for frase in re.split(r"(?<=[.;:!?])\s|<[^>]+>", limpo):
        if re.search(r"(?<![\d.,])[1-9] em \d{1,3}\.\d{3}", frase):  # "8 em 748.316"
            erros.append(f"contagem de saúde pequena: {frase.strip()[:90]}")
        elif saude.search(frase) and re.search(r"(?<![\d.,/-])[1-9](?![\d%/]|[.,]\d)", frase):
            erros.append(f"contagem de saúde pequena: {frase.strip()[:90]}")
    for linha in tabela.splitlines()[1:]:
        if any(not re.fullmatch(r"\d+,\d%( a \d+,\d%)?", c) for c in re.findall(r'"([^"]*%[^"]*)"|(?<=,)(\d[^,"]*)$', linha)[0] if c):
            erros.append(f"tabela de doenças com número que não é porcentagem: {linha}")
    return erros


def desenho(d):
    """Mede o SVG na tela e compara com o CSV."""
    erros = []
    def igual(nome, visto, certo, folga=0.0):
        if visto is None or abs(visto - certo) > folga:
            erros.append(f"desenho: {nome} mostra {visto}, o dado pede {certo:.2f}")
    p = d["paredes"]
    fds = [float(r["total"]) for r in T["postos"] if r["estado"] == "conta"]
    igual("portas abertas em dia útil", p["util"].get("vao-fora", 0), int(arred(next(r for r in T["postos"] if r["grupo"] == "dia_util")["total"])))
    igual("portas abertas no domingo", p["dom"].get("vao-fora", 0), int(arred(median(fds))))
    av = ler_csv(AVISOS)
    certo = {r["fim_de_semana"]: float(r["moradores_ate_1km_pct"]) for r in av if r["moradores_ate_1km_pct"]}
    if certo != {r["quando"]: float(r["total"]) for r in T["postos"] if r["estado"] == "conta"}:
        erros.append("dados: os dois CSVs de domingos não batem")
    if set(d["domingos"]) != set(certo):
        erros.append("desenho: domingo a mais ou a menos na tira")
    igual("domingos sem medida", d["faltas"], sum(r["estado"] in ("sem_aviso", "conta_sem_nomes") for r in av))
    igual("domingos à parte", d["partes_dom"], sum(r["estado"] == "caso_a_parte" for r in av))
    for k, h in d["domingos"].items():
        igual(f"domingo {k}", h * 100, certo.get(k, -1), .1)
    igual("salas climatizadas", p["salas"].get("vao-refrescar", 0), next(int(arred(100 * int(r["salas_climatizadas"]) / int(r["salas_utilizadas"]))) for r in T["salas"] if r["ano"] == "2025" and r["rede"] == "Municipal"))
    for nome, x in p.items():
        igual(f"total de blocos em {nome}", sum(x.values()), 100)
    for r in T["limpeza"]:
        igual(f"quadrados do mês {r['mes_num']}", d["limpeza"].get(r["mes_num"]), int(r["orc_2025_conclusoes_ano"]))
    ref = {(r["momento"], r["faixa"]): float(r["total"]) for r in T["refugios"] if r["conjunto"] == "só cobertos, sem postos" and r["distancia_m"] == "1000"}
    for m, (certo, talvez) in d["refugios"].items():
        igual(f"barra {m}", certo * 25, ref[m, "min"], .1)
        igual(f"faixa {m}", (certo + talvez) * 25, ref[m, "max"], .1)
    if len(d["refugios"]) != 4 or len(d["doencas"]) != 48 or len(d["obras"]) != len(T["obras"]):
        erros.append("desenho: falta barra")
    alt = {f"{r['doenca']}-{r['mes']}": float(r["media_pct"]) for r in T["doencas"]}
    for k, h in d["doencas"].items():
        igual(f"barra {k}", h / 96 * 30, alt[k], .1)
    dia = lambda s: montar.dt.date.fromisoformat(s)
    t0, total = dia("2026-01-01"), (dia("2028-12-31") - dia("2026-01-01")).days
    certas = {f"{r['inicio']}|{r['fim_previsto']}" for r in T["obras"]}
    for k, x, w in d["obras"]:
        if k not in certas:
            erros.append(f"desenho: obra {k} não está no dado")
        a, b = map(dia, k.split("|"))
        igual(f"início da obra {k}", x * total, (a - t0).days, 3)
        igual(f"fim da obra {k}", (x + w) * total, (b - t0).days, 3)
    return erros


# ---------- navegador ----------
LER = r"""()=>{
 const q=(s,r=document)=>[...r.querySelectorAll(s)];
 const texto=el=>{let o='';const w=document.createTreeWalker(el,NodeFilter.SHOW_TEXT);while(w.nextNode()){const p=w.currentNode.parentElement;if(p.closest('style,script,.moldes,abbr'))continue;o+=w.currentNode.data;const b=getComputedStyle(p).display;if(b!=='inline')o+=' '}return o.replace(/\s+/g,' ')};
 const partes={};for(const s of PARTES){const e=document.querySelector(s);partes[s]=e?texto(e):null}
 const larg=r=>r.getBoundingClientRect().width/r.ownerSVGElement.getBoundingClientRect().width;
 const conta=s=>q('use',s).reduce((a,u)=>{const k=u.getAttribute('href').slice(1);a[k]=(a[k]||0)+1;return a},{});
 const vis=document.body.cloneNode(true);vis.querySelectorAll("details.provas,footer,.moldes").forEach(x=>x.remove());
 return {partes,visivel:vis.textContent,soLeitor:q(".so-leitor").map(e=>e.textContent),limpezas2026:q("#g-limpeza tbody tr").slice(0,12).map(r=>r.lastElementChild.textContent),tudo:texto(document.body),
  paredes:Object.fromEntries(q('[data-parede]').map(s=>[s.dataset.parede,conta(s)])),
  limpeza:Object.fromEntries(q('[data-limpeza]').map(s=>[s.dataset.limpeza,q('rect',s).length])),
  refugios:Object.fromEntries(q('[data-ref]').map(r=>[r.dataset.ref,[larg(r),r.nextElementSibling.matches('.talvez')?larg(r.nextElementSibling):0]])),
  domingos:Object.fromEntries(q("[data-dom]").map(r=>[r.dataset.dom,r.getBoundingClientRect().height/r.ownerSVGElement.getBoundingClientRect().height])),faltas:q(".tira>svg .falta").length,partes_dom:q(".tira>svg .parte").length,
  doencas:Object.fromEntries(q('[data-doenca]').map(r=>[r.dataset.doenca,r.getBoundingClientRect().height])),
  obras:q('[data-obra]').map(r=>{const s=r.ownerSVGElement.getBoundingClientRect(),b=r.getBoundingClientRect();return [r.dataset.obra,(b.left-s.left)/s.width,b.width/s.width]}),
  elos:q('a[href],link[href],img[src],use[href]').map(e=>[e.tagName.toLowerCase(),e.getAttribute('href')||e.getAttribute('src')]),
  ids:q('[id]').map(e=>e.id),scripts:q('script,iframe,object,embed,form').length+q('*').filter(e=>[...e.attributes].some(a=>/^on/.test(a.name))).length,
  titulos:q('h1,h2,h3,h4,h5,h6').map(h=>[+h.tagName[1],h.textContent.trim()]),
  semAlt:q('img').filter(i=>!i.alt).map(i=>i.src).concat(q('svg').filter(s=>s.getAttribute('aria-hidden')!=='true'&&!(s.getAttribute('role')==='img'&&s.getAttribute('aria-label'))).map(s=>s.outerHTML.slice(0,80))),
  figuras:q('figure').map(f=>[f.id,!!f.querySelector('.tit'),!!f.querySelector('.sub'),/Fonte: /.test(f.textContent),/Consulta em /.test(f.textContent),!!f.querySelector('table caption')]),
  meta:Object.fromEntries(q('meta[property],meta[name]').map(m=>[m.getAttribute('property')||m.name,m.content])),
  lang:document.documentElement.lang,anima:document.getAnimations().length}}"""

TELA = r"""()=>{
 const cor=s=>{const m=s.match(/[\d.]+/g).map(Number);return m.length<4?[...m,1]:m};
 const lum=c=>{const f=v=>{v/=255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4};return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])};
 const razao=(a,b)=>{const x=lum(a),y=lum(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
 const fundo=e=>{for(;e;e=e.parentElement){const c=cor(getComputedStyle(e).backgroundColor);if(c[3]===1)return c}return [255,255,255,1]};
 const nome=e=>e.tagName.toLowerCase()+(e.className&&e.className.baseVal===undefined?'.'+e.className:'');
 const ruins=[],mini=[],corta=[];let menor=99,lidos=0;
 const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
 while(w.nextNode()){const t=w.currentNode,e=t.parentElement;if(!t.data.trim()||e.closest('.moldes,.so-leitor,.pular,style'))continue;
  const r=document.createRange();r.selectNodeContents(t);const b=r.getBoundingClientRect();if(!b.width)continue;
  const s=getComputedStyle(e),px=parseFloat(s.fontSize),c=razao(cor(s.color),fundo(e)),grande=px>=24||(px>=18.66&&+s.fontWeight>=700);lidos++;
  menor=Math.min(menor,c);if(c<(grande?3:4.5))ruins.push(nome(e)+' '+c.toFixed(2)+' "'+t.data.trim().slice(0,30)+'"');
  if(px<16)mini.push(nome(e)+' '+px+'px');
  if((b.right>innerWidth+1||b.left<-1)&&!e.closest('.rola'))corta.push(nome(e)+' "'+t.data.trim().slice(0,30)+'"')}
 const alvos=[...document.querySelectorAll('a,summary')].filter(a=>!a.closest('.so-leitor,.pular')&&a.getClientRects().length&&getComputedStyle(a).display!=='inline'&&a.getBoundingClientRect().height<24).map(a=>a.textContent.slice(0,30));
 return {ruins,mini,corta,alvos,menor,lidos,sobra:document.documentElement.scrollWidth-document.documentElement.clientWidth,altura:document.documentElement.scrollHeight}}"""

FOCO = r"""()=>{const e=document.activeElement;if(!e||e===document.body)return null;const s=getComputedStyle(e),b=e.getBoundingClientRect();
 if(!e.dataset.n)e.dataset.n=++window.__n||(window.__n=1);
 return {n:e.dataset.n,classe:String(e.className),tag:e.tagName,anel:s.outlineStyle!=='none'&&parseFloat(s.outlineWidth)>=2,vis:b.width>0&&b.right>0&&b.left<innerWidth&&b.bottom>0&&b.top<innerHeight}}"""


async def verificar(site, nav, completo=True):
    """Devolve (erros, medidas) de uma pasta site/."""
    erros, med = [], {}
    alvo = (site / "index.html").as_uri()

    async def abre(w=1280, h=900, **k):
        ctx = await nav.new_context(viewport={"width": w, "height": h}, **k)
        pg = await ctx.new_page()
        pedidos = []
        pg.on("request", lambda r: pedidos.append(r.url))
        pg.set_default_timeout(20000)
        await pg.goto(alvo, wait_until="load")
        await pg.evaluate("document.fonts.ready.then(()=>1)")
        return ctx, pg, pedidos

    async def conteudo():
        ctx, pg, pedidos = await abre()
        await pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
        d = await pg.evaluate(LER.replace("PARTES", json.dumps(list(permitidos()))))
        fora = {u for u in pedidos if not u.startswith(("file:", "data:"))}
        erros.extend(f"chamada externa: {u}" for u in fora)
        locais = {pathlib.Path(unquote(urlparse(u).path).lstrip("/")) for u in pedidos if u.startswith("file:")}
        med["peso_kb"] = round(sum(p.stat().st_size for p in locais if p.exists()) / 1024, 1)
        med["arquivos"] = len(locais)
        if med["peso_kb"] > LIMITE_KB:
            erros.append(f"peso: {med['peso_kb']} KB")
        for parte, ok in permitidos().items():
            texto = d["partes"][parte]
            if texto is None:
                erros.append(f"falta a parte {parte}")
                continue
            achados = numeros(texto)
            med["numeros"] = med.get("numeros", 0) + len(achados)
            erros.extend(f"número sem ficha em {parte}: {n}" for n in sorted(achados - ok))
        for parte, frase in frases():
            if frase not in (d["partes"][parte] or ""):
                erros.append(f"frase não bate com o CSV em {parte}: {frase}")
        med["frases"] = len(frases())
        nu = lambda s: re.sub(r"\s+", "", s)
        pagina = nu(d["tudo"])
        for x in textos({k: v for k, v in H.items() if k not in ("subtitulo", "ideia_central")}):
            if nu(x) not in pagina:
                erros.append(f"texto da história fora da página: {x[:70]}")
        erros.extend(f"crédito fora do rodapé: {c[:50]}" for c in creditos() if nu(c) not in nu(d["partes"]["footer"]))
        erros.extend(trechos_no_csv(pagina))
        siglas = set(re.findall(r"VIGIDESASTRES|AGEFIS|UAPS|PENDENTE_VERIFICACAO|refugios\.csv|Frente água", d["visivel"]))
        erros.extend(f"jargão à vista: {x}" for x in siglas)
        cortados = [x for x in d["soLeitor"] if x.startswith(": ") and not any(nu(x[2:]) in nu(y) and nu(y).startswith(nu(x[2:])) for y in textos(H))]
        erros.extend(f"rótulo cortado para leitor de tela: {x}" for x in cortados)
        for m, r in zip(d["limpezas2026"], T["limpeza"]):
            if (m == "nenhuma registrada") != (int(r["orc_2026_conclusoes_ate_29dez"]) == 0):
                erros.append(f"limpezas de 2026: mês {r['mes_num']} mostra {m}")
        erros.extend(desenho(d))
        erros.extend(saude_pequena((site / "index.html").read_text(encoding="utf-8"), (site / "dados/doencas.csv").read_text(encoding="utf-8-sig")))
        ids = d["ids"]
        erros.extend(f"id repetido: {i}" for i in {i for i in ids if ids.count(i) > 1})
        med["links"] = len(d["elos"])
        for tag, u in d["elos"]:
            if u.startswith("#"):
                if u[1:] not in ids:
                    erros.append(f"âncora quebrada: {u}")
            elif u.startswith("http"):
                if tag != "a":
                    erros.append(f"recurso externo: {tag} {u}")
                elif u.startswith(GITHUB + "/blob/main/") and not (RAIZ / u.split("/blob/main/")[1]).exists():
                    erros.append(f"arquivo do repositório não existe: {u}")
            elif not (site / unquote(u)).is_file():
                erros.append(f"arquivo não existe: {u}")
        if d["scripts"]:
            erros.append("há script, formulário ou moldura na página")
        niveis = [n for n, _ in d["titulos"]]
        if niveis[:1] != [1] or niveis.count(1) != 1:
            erros.append("títulos: precisa de um só h1, no começo")
        erros.extend(f"título pula nível: {d['titulos'][i][1][:40]}" for i in range(1, len(niveis)) if niveis[i] > niveis[i - 1] + 1)
        med["titulos"] = len(niveis)
        erros.extend(f"imagem sem texto alternativo: {x}" for x in d["semAlt"])
        erros.extend(f"gráfico incompleto: {f}" for f in d["figuras"] if not all(f))
        med["graficos"] = len(d["figuras"])
        if not 5 <= len(d["figuras"]) <= 7:
            erros.append("quantidade de gráficos")
        for m in ("description", "og:title", "og:description", "og:image", "og:image:alt"):
            if not d["meta"].get(m):
                erros.append(f"prévia: falta {m}")
        for aviso in ("Projeto independente, sem vínculo", H["status"], "Licença", "MIT vale só para o código"):
            if aviso not in d["partes"]["footer"]:
                erros.append(f"rodapé sem: {aviso}")
        if d["lang"] != "pt-BR" or d["anima"]:
            erros.append("idioma ou animação")
        await ctx.close()

    async def largura(w, h):
        ctx, pg, _ = await abre(w, h)
        fechada = (await pg.evaluate("document.documentElement.scrollHeight"))
        await pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
        r = await pg.evaluate(TELA)
        med[f"tela_{w}"] = {"altura": fechada, "contraste_min": round(r["menor"], 2), "textos": r["lidos"]}
        if r["sobra"] > 0:
            erros.append(f"{w}px: rola de lado {r['sobra']} px")
        for k, rot in (("ruins", "contraste"), ("mini", "letra menor que 16 px"), ("corta", "texto cortado"), ("alvos", "alvo de toque baixo")):
            erros.extend(f"{w}px: {rot}: {x}" for x in r[k][:5])
        await ctx.close()

    async def letra_dobrada():
        """Texto a 200% no celular, sem aumentar a página."""
        ctx, pg, _ = await abre(360, 740)
        await pg.add_style_tag(content="html{font-size:200%}")
        r = await pg.evaluate(TELA)
        if r["sobra"] > 0:
            erros.append(f"letra a 200% em 360 px: rola de lado {r['sobra']} px")
        erros.extend(f"letra a 200% em 360 px: texto cortado: {x}" for x in r["corta"][:5])
        await ctx.close()

    async def teclado():
        ctx, pg, _ = await abre()
        await pg.keyboard.press("Tab")
        f = await pg.evaluate(FOCO)
        if not f or "pular" not in f["classe"] or not f["vis"]:
            erros.append("teclado: o primeiro foco não é o atalho para o conteúdo")
        vistos = []
        while f and len(vistos) < 200 and f["n"] not in vistos:
            vistos.append(f["n"])
            if not f["anel"] or not f["vis"]:
                erros.append(f"teclado: foco sem destaque ou fora da tela em {f['tag']} {f['classe']}")
            if f["tag"] == "SUMMARY" and "abriu" not in med:
                await pg.keyboard.press("Enter")
                med["abriu"] = await pg.evaluate("document.activeElement.parentElement.open")
                await pg.keyboard.press("Enter")
            await pg.keyboard.press("Tab")
            f = await pg.evaluate(FOCO)
        total = await pg.evaluate("[...document.querySelectorAll('a[href],summary,[tabindex=\"0\"]')].filter(e=>e.checkVisibility()).length")
        med["foco"] = f"{len(vistos)} de {total}"
        if len(vistos) != total:
            erros.append(f"teclado: passou por {len(vistos)} de {total}")
        if not med.pop("abriu", False):
            erros.append("teclado: Enter não abre a tabela")
        await ctx.close()

    async def sem_js():
        ctx, pg, _ = await abre(java_script_enabled=False)
        nu = lambda s: re.sub(r"\s+", "", s)
        visto = nu(await pg.locator("body").inner_text())
        for trecho in [H["titulo"], H["status"], *(c["titulo"] for c in H["capitulos"]), *(x["texto"] for x in H["faca_hoje"])]:
            if nu(trecho) not in visto:
                erros.append(f"sem JavaScript: falta {trecho[:40]}")
        if await pg.locator("figure .parede").count() != 3 or not await pg.locator("figure .parede").first.is_visible():
            erros.append("sem JavaScript: falta gráfico")
        await ctx.close()

    async def impressa():
        ctx, pg, _ = await abre()
        pdf = await pg.pdf(format="A4", print_background=False)
        med["paginas_a4"] = len(re.findall(rb"/Type\s*/Page\b", pdf))
        await pg.emulate_media(media="print")
        abertas = await pg.evaluate("[...document.querySelectorAll('details.tab table')].every(t=>t.getBoundingClientRect().height>40&&t.checkVisibility({contentVisibilityAuto:true}))")
        if not abertas:
            erros.append("impressa: tabela fechada")
        if not await pg.get_by_text("Rascunho em revisão").first.is_visible():
            erros.append("impressa: falta o aviso de rascunho no topo")
        if not 5 <= med["paginas_a4"] <= 40:
            erros.append(f"impressa: {med['paginas_a4']} páginas")
        await ctx.close()

    tarefas = [largura(360, 740), largura(1280, 800)]
    if completo:  # 640 é 1280 com zoom de 200%; 320 é 1280 com zoom de 400%
        tarefas += [largura(320, 640), largura(640, 400), largura(768, 1024), teclado(), impressa(), letra_dobrada()]
    await conteudo()
    await asyncio.gather(*tarefas)
    if completo:
        await sem_js()
    return erros, med


def cartoes():
    erros = []
    cheio = lambda x: preencher(x, FS, H["formatos"])
    esperado = {"previa-1200x630": (1200, 630, [H["titulo"]])}
    for i, c in enumerate(H["cartoes"], 1):
        if fora := numeros(cheio(c["numero"] + " " + c["frase"])) - aceitos(FS[c["ficha"]]):
            erros.append(f"cartão {i}: número sem ficha {fora}")
        for w, h in ((1200, 630), (1080, 1350)):
            esperado[f"{i}-{w}x{h}"] = (w, h, [cheio(c["titulo"]), cheio(c["numero"]), cheio(c["frase"]), "Rascunho em revisão"])
    for nome, (w, h, textos) in esperado.items():
        p = SITE / "cartoes" / f"{nome}.png"
        if not p.exists():
            erros.append(f"falta o cartão {nome}")
            continue
        im = Image.open(p)
        dentro = re.sub(r"\s+", " ", im.info.get("texto", ""))
        if im.size != (w, h) or any(re.sub(r"\s+", " ", x) not in dentro for x in textos):
            erros.append(f"cartão {nome}: tamanho errado ou texto velho; rode navegador.py cartoes")
    return erros, len(esperado)


PLANTADOS = [
    ("parágrafo da história apagado", "index.html", H["nao_sabemos"][0], "", "fora da página"),  # nome, arquivo, de, para, o que o teste precisa dizer
    ("número trocado, 87 por 78", "index.html", "<b>87 em 100</b>", "<b>78 em 100</b>", "frase não bate"),
    ("número que não existe no dado", "index.html", "68,3%", "69,9%", "número sem ficha"),
    ("uma porta aberta a mais", "index.html", '<use href="#porta-fechada"', '<use href="#vao-fora"', "desenho: portas"),
    ("domingo sem aviso apagado, como se fosse zero", "index.html", '<line class="falta"', '<line class="nada"', "domingos sem medida"),
    ("barra de doença mais alta", "index.html", 'data-doenca="Dengue-4" ', 'data-doenca="Dengue-4" style="height:95px" ', "desenho: barra Dengue-4"),
    ("obra com fim adiantado", "index.html", "2026-06-09|2027-09-09", "2026-06-09|2027-01-09", "desenho: "),
    ("letra vinda de outro site", "index.html", "</head>", '<link rel="stylesheet" href="https://exemplo.invalid/x.css"></head>', "externo"),
    ("âncora quebrada", "index.html", 'href="#cap-4"', 'href="#cap-9"', "âncora quebrada"),
    ("título que pula nível", "index.html", '<h3 class="tit">Só cerca', '<h5 class="tit">Só cerca', "título pula nível"),
    ("imagem sem texto alternativo", "index.html", 'alt="Fortaleza em Dados"', 'alt=""', "sem texto alternativo"),
    ("contagem pequena de saúde", "index.html", "</main>", "<p>Foram 4 mortes no mês.</p></main>", "saúde pequena"),
    ("contraste fraco", "estilo.css", ".graf .sub{", ".graf .sub{color:#7FB5A3!important;", "contraste"),
]


async def main():
    ini = time.time()
    fixo, _ = montar.gerar()
    async with async_playwright() as p:
        nav = await p.chromium.launch(channel="chrome")
        erros, med = await verificar(SITE, nav)
        # A cópia publicada pode trazer o endereço final na prévia; o resto tem de ser igual.
        limpa = lambda s: re.sub(r'(og:image" content=")[^"]*(cartoes/)', r"\1\2", s)
        if limpa((SITE / "index.html").read_text(encoding="utf-8")) != limpa(fixo):
            erros.append("index.html velho ou editado à mão: rode montar.py")
        e2, n = cartoes()
        erros += e2
        for k, v in med.items():
            print(f"  {k}: {v}")
        print(f"  cartoes: {n}")
        print("PÁGINA:", "sem erro" if not erros else f"{len(erros)} erro(s)")
        for x in dict.fromkeys(erros):
            print("  -", x)
        vaga, pegos = asyncio.Semaphore(4), 0

        async def planta(nome, arq, de, para, marca):
            async with vaga:
                with tempfile.TemporaryDirectory(prefix="fd-") as tmp:
                    copia = pathlib.Path(tmp) / "site"
                    shutil.copytree(SITE, copia, ignore=shutil.ignore_patterns("*.zip"))
                    s = (copia / arq).read_text(encoding="utf-8")
                    assert de in s, f"não achei onde plantar: {nome}"
                    (copia / arq).write_text(s.replace(de, para, 1), encoding="utf-8")
                    achados, _ = await verificar(copia, nav, completo=False)
                    novos = [x for x in achados if x not in erros and marca in x]
                    return nome, novos[0] if novos else None
        for nome, achou in await asyncio.gather(*[planta(*x) for x in PLANTADOS]):
            pegos += bool(achou)
            print(f"  plantado: {nome} ->", achou or "NÃO PEGOU")
        await nav.close()
    print(f"PLANTADOS: {pegos} de {len(PLANTADOS)} pegos; {time.time() - ini:.0f} s")
    sys.exit(bool(erros) or pegos != len(PLANTADOS))


if __name__ == "__main__":
    asyncio.run(main())

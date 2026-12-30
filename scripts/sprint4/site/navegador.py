# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright==1.56.0", "pillow==11.3.0"]
# ///
"""Cartões em PNG e telas da página. Usa o Chrome instalado.

Uso: uv run scripts/sprint4/site/navegador.py cartoes | telas"""
import asyncio
import io
import re
import sys
from html import escape as e

from PIL import Image
from PIL.PngImagePlugin import PngInfo
from playwright.async_api import async_playwright

import graficos as g
from comum import RAIZ, SITE, fichas, historia
from montar import data_br, sprite, t

H, FS = historia(), fichas()
CURTA = {"S4-DADOS-04": "Prefeitura de Fortaleza e IBGE", "S4-CALOR-01": "INEP, Censo Escolar", "S4-SOCIAL-03": "Observatório de Riscos Climáticos de Fortaleza", "S4-CHUVA-04": "Funceme, três postos de medição", "S4-GASTO-01": "Tribunal de Contas do Ceará, cadastro de obras"}
VAO = {f: c["vao"] for c in H["capitulos"] for f in c["fichas"]} | {"S4-DADOS-04": "fora"}
CSS = """*{box-sizing:border-box;margin:0}body{width:var(--w);height:var(--h);overflow:hidden}.moldes{position:absolute}
.c{width:var(--w);height:var(--h);background:var(--parede);color:var(--texto);font-family:var(--letra-texto);display:grid}
.lado{background:var(--sombra);display:flex}.vao{display:block}.txt{display:flex;flex-direction:column;min-width:0}
h1{font-weight:700;letter-spacing:0;line-height:1.15;text-wrap:balance}.n{font-family:var(--letra-titulo);font-weight:800;line-height:.95;letter-spacing:-.03em;white-space:nowrap;width:fit-content}
.f{font-weight:600;line-height:1.2;text-wrap:pretty}.r{margin-top:auto;line-height:1.3}.r b{background:var(--luz-sol);padding:.1em .4em}
.d{grid-template-columns:minmax(0,1fr) 370px}.d .lado{flex-direction:column;justify-content:space-between}.d .vao{width:370px;height:370px}.d .m{height:112px;margin:0 0 40px 32px;align-self:flex-start}
.d .txt{padding:44px 40px 40px 56px}.d h1{font-size:40px}.d .n{font-size:180px;margin-top:22px}.d .f{font-size:40px;margin-top:20px}.d .r{font-size:25px}
.p{grid-template-rows:430px 1fr}.p .lado{order:-1;justify-content:space-between;align-items:flex-end}.p .vao{width:430px;height:430px}.p .m{height:150px;margin:0 64px 48px 0}
.p .txt{padding:56px 64px}.p h1{font-size:58px}.p .n{font-size:260px;margin-top:34px}.p .f{font-size:56px;margin-top:30px}.p .r{font-size:33px}
.v{padding:40px 60px;align-content:space-between}.v h1{font:800 70px/1.03 var(--letra-titulo);letter-spacing:-.025em}.v .s{font-size:34px;font-weight:600;margin-top:16px}
.v .w{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:28px}.v .w p{font-size:26px;line-height:1.2;margin-bottom:8px}.v .w b{display:block;font:800 42px/1 var(--letra-titulo)}.v .parede{width:100%;height:auto;display:block;background:var(--sombra)}
.v .b{display:flex;justify-content:space-between;align-items:end;font-size:25px}.v .b img{height:84px}"""


def moldura(corpo, w, h):
    return f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><base href="{SITE.as_uri()}/"><link rel="stylesheet" href="marca/tokens.css"><style>:root{{--w:{w}px;--h:{h}px}}{CSS}</style></head><body>{corpo}</body></html>'


def cartao(c, w, h):
    f = FS[c["ficha"]]
    return moldura(f'<div class="c {"d" if w > h else "p"}"><div class="txt"><h1>{t(c["titulo"])}</h1><p class="n">{t(c["numero"])}</p><p class="f">{t(c["frase"])}</p><div class="r"><p>Fonte: {e(CURTA[c["ficha"]])}</p><p>Consulta em {data_br(f["consulta"])}. <b>Rascunho em revisão</b></p></div></div><div class="lado"><img class="vao" src="marca/vaos/{VAO[c["ficha"]]}.svg"><img class="m" src="marca/marca-negativo.svg"></div></div>', w, h)


def previa():
    d = g.postos()["desenho"]
    pares = re.findall(r'<p class="rot">(.*?)</p>(<svg.*?</svg>)', d, re.S)
    w = "".join(f"<div><p>{a}</p>{b}</div>" for a, b in pares)
    return moldura(sprite() + f'<div class="c v"><div><h1>{t(H["titulo"])}</h1></div><div><div class="w">{w}</div><p class="s">moradores com posto de saúde anunciado como aberto a até 1 km</p></div><div class="b"><p>Fonte: {CURTA["S4-DADOS-04"]}. Rascunho em revisão</p><img src="marca/marca.svg"></div></div>', 1200, 630)


async def cartoes(nav):
    pasta = SITE / "cartoes"
    pasta.mkdir(exist_ok=True)
    tarefas = [("previa-1200x630", previa(), 1200, 630)]
    for i, c in enumerate(H["cartoes"], 1):
        tarefas += [(f"{i}-{w}x{h}", cartao(c, w, h), w, h) for w, h in ((1200, 630), (1080, 1350))]

    async def um(nome, html, w, h):
        tmp = SITE / f".{nome}.html"  # file:// precisa de origem local para as letras
        tmp.write_text(html, encoding="utf-8")
        try:
            pg = await nav.new_page(viewport={"width": w, "height": h})
            await pg.goto(tmp.as_uri())
            await pg.evaluate("document.fonts.ready")
            sobra = await pg.evaluate("""()=>{const n=document.querySelector('.n');if(n){const m=n.parentElement.clientWidth-parseFloat(getComputedStyle(n.parentElement).paddingLeft)-parseFloat(getComputedStyle(n.parentElement).paddingRight);let s=parseFloat(getComputedStyle(n).fontSize);while(n.scrollWidth>m&&s>60){s-=4;n.style.fontSize=s+'px'}
              return Math.round(document.querySelector('.r').getBoundingClientRect().top-document.querySelector('.f').getBoundingClientRect().bottom)}
              const c=document.querySelector('.c');return c.clientHeight-c.scrollHeight}""")
            bruto = await pg.screenshot()
            texto = PngInfo()  # testar.py lê para saber se o cartão ficou velho
            texto.add_itxt("texto", await pg.evaluate("document.body.innerText"))
            Image.open(io.BytesIO(bruto)).convert("RGB").save(pasta / f"{nome}.png", optimize=True, pnginfo=texto)
            assert sobra >= 0, f"{nome}: texto não cabe ({sobra} px)"
            print(nome, (pasta / f"{nome}.png").stat().st_size // 1024, "KB; folga", sobra)
            await pg.close()
        finally:
            tmp.unlink()
    await asyncio.gather(*[um(*x) for x in tarefas])


async def telas(nav):
    pasta = RAIZ / "docs/design/telas"
    pasta.mkdir(parents=True, exist_ok=True)
    alvo = (SITE / "index.html").as_uri()

    async def uma(nome, w, h, seletor=None, midia=None, cinza=False):
        ctx = await nav.new_context(viewport={"width": w, "height": h}, java_script_enabled=True)
        pg = await ctx.new_page()
        await pg.goto(alvo)
        await pg.evaluate("document.fonts.ready")
        if midia:
            await pg.emulate_media(media=midia)
        if cinza:
            c = await ctx.new_cdp_session(pg)
            await c.send("Emulation.setEmulatedVisionDeficiency", {"type": "achromatopsia"})
        b = await (pg.locator(seletor).screenshot() if seletor else pg.screenshot())
        Image.open(io.BytesIO(b)).convert("RGB").quantize(256, dither=Image.Dither.NONE).save(pasta / f"{nome}.png", optimize=True)
        await ctx.close()
    L = [uma(f"pagina-primeira-{w}", w, h) for w, h in ((360, 740), (768, 1024), (1280, 800))]
    L += [uma(f"pagina-cap{n}-{w}", w, 900, f"#cap-{n}") for n in range(1, 7) for w in (360, 1280)]
    L += [uma("pagina-virada-1280", 1280, 800, ".virada"), uma("pagina-cap5-1280-cinza", 1280, 900, "#cap-5", cinza=True), uma("pagina-cap4-impressa", 900, 900, "#cap-4", midia="print"), uma("pagina-primeira-zoom200", 640, 400)]
    await asyncio.gather(*L)
    print("telas:", sum(x.stat().st_size for x in pasta.glob("*.png")) // 1024, "KB")


async def main():
    async with async_playwright() as p:
        nav = await p.chromium.launch(channel="chrome")
        await {"cartoes": cartoes, "telas": telas}[sys.argv[1]](nav)
        await nav.close()


asyncio.run(main())

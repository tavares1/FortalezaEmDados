# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright==1.56.0", "pillow==11.3.0"]
# ///
"""Tira os gráficos da página, em alta resolução, para o README e o report 010.

Rode depois de montar.py, sempre que um número mudar: uv run scripts/sprint4/site/imagens.py"""
import io
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parents[3]
SAIDA = RAIZ / "reports/imagens"
SAIDA.mkdir(exist_ok=True)
LARGURA = {"postos": 1280, "escada": 1280, "obras": 1100}  # os demais usam a coluna de uma tela média

with sync_playwright() as p:
    nav = p.chromium.launch(channel="chrome")
    for nome in ("postos", "salas", "refugios", "escada", "limpeza", "doencas", "obras"):
        pg = nav.new_page(viewport={"width": LARGURA.get(nome, 760), "height": 1000}, device_scale_factor=2)
        pg.goto((RAIZ / "site/index.html").as_uri())
        pg.evaluate("document.fonts.ready")
        pg.evaluate("""id => {
            const f = document.getElementById(id);
            f.querySelectorAll('details').forEach(d => d.remove());
            let c = f, cor = 'rgba(0, 0, 0, 0)';
            while (c && cor === 'rgba(0, 0, 0, 0)') { cor = getComputedStyle(c).backgroundColor; c = c.parentElement; }
            f.style.cssText += ';padding:28px;margin:0;box-sizing:content-box;background:' + cor;
        }""", f"g-{nome}")
        im = Image.open(io.BytesIO(pg.locator(f"#g-{nome}").screenshot())).convert("RGB")
        im.quantize(128, dither=Image.Dither.NONE).save(SAIDA / f"010-{nome}.png", optimize=True)
        print(nome, im.size, (SAIDA / f"010-{nome}.png").stat().st_size // 1024, "KB")
        pg.close()
    nav.close()

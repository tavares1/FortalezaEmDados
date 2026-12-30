# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy==2.6.0", "requests==2.32.5", "tifffile==2026.12.12", "imagecodecs==2026.11.11", "geopandas==1.1.3", "shapely==2.2.0", "pyogrio==0.13.0", "pyproj==3.8.0"]
# ///
"""Le a janela de Fortaleza de cada passagem da orbita 217 (Landsat 8/9), um pedido por vez.

    uv run scripts/sprint3/c_superficie/02_coletar_landsat.py                # nova coleta, pasta nova
    uv run scripts/sprint3/c_superficie/02_coletar_landsat.py --continuar X  # retoma raw/X

Sempre le QA_PIXEL. So le ST, ST_QA, vermelho e infravermelho se 40% ou mais do
municipio estiver sem nuvem: abaixo disso a cena nao entra em nenhuma analise.
"""
import csv
import json
import sys

import numpy as np
import shapely

from comum import BRUTO, EPSG, PIXEL, SAIDA, agora, caixa_alvo, ceu_limpo, grade_alvo, ler_janela, municipio, sha

COL = "landsat-c2-l2"
MINIMO = 0.40
LICENCA = "USGS: sem restricao de uso, com credito; Planetary Computer: campo license = proprietary, termos nao lidos. Ver docs/legal/FONTES_SPRINT3.md"
sys.stdout.reconfigure(line_buffering=True)
selo = sys.argv[2] if sys.argv[1:2] == ["--continuar"] else "landsat_" + agora().replace("-", "").replace(":", "")
pasta = BRUTO / selo
pasta.mkdir(parents=True, exist_ok=True)
registro = SAIDA / f"manifesto_{selo}.jsonl"
feitos = {(d["id"], d["banda"]) for d in map(json.loads, registro.read_text(encoding="utf-8").splitlines())} if registro.exists() else set()

x0, y1, h, w = grade_alvo()
xs, ys = np.meshgrid(x0 + (np.arange(w) + 0.5) * PIXEL, y1 - (np.arange(h) + 0.5) * PIXEL)
dentro = shapely.contains_xy(municipio(EPSG), xs, ys)
cenas = [l for l in csv.DictReader(open(SAIDA / "catalogo_cenas.csv", encoding="utf-8"))
         if l["escolhida"] == "True" and l["orbita"] == "217"]
cenas.sort(key=lambda l: (not 7 <= int(l["data"][5:7]) <= 12, l["datetime_utc"]))


def baixar(l: dict, banda: str) -> np.ndarray:
    arq = pasta / f"{l['id']}_{banda}.npz"
    if (l["id"], banda) in feitos and arq.exists():
        return np.load(arq)["m"]
    m, g, info = ler_janela(l["url_" + banda], COL, caixa_alvo())
    if g != (x0, y1, PIXEL) or m.shape != (h, w):
        raise SystemExit(f"ERRO: grade diferente em {l['id']} {banda}: {g} {m.shape}")
    np.savez_compressed(arq, m=m)
    d = arq.read_bytes()
    with open(registro, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"id": l["id"], "banda": banda, **info, "arquivo": f"raw/{selo}/{arq.name}",
                             "bytes": len(d), "sha256": sha(d), "tipo": "recorte da janela, valores originais", "licenca": LICENCA}) + "\n")
    return m


print("pasta", selo, "passagens", len(cenas), "pixels no municipio", int(dentro.sum()))
falhas = 0
for n, l in enumerate(cenas, 1):
    try:
        limpo = float(ceu_limpo(baixar(l, "qa_pixel"))[dentro].mean())
        if limpo >= MINIMO:
            for b in ("st", "st_qa", "red", "nir"):
                baixar(l, b)
    except Exception as e:  # registra e segue; a lista de falhas e publicada
        falhas += 1
        print("FALHA", l["id"], type(e).__name__, str(e).split("?")[0][:150])
        continue
    print(n, l["id"], f"{limpo:.3f}")
print("FIM falhas", falhas)

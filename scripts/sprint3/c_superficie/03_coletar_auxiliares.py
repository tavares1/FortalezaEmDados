# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy==2.6.0", "requests==2.32.5", "tifffile==2026.12.12", "imagecodecs==2026.11.11", "geopandas==1.1.3", "shapely==2.2.0", "pyogrio==0.13.0", "pyproj==3.8.0"]
# ///
"""Camadas que nao vem do Landsat: ESA WorldCover 2021, Copernicus DEM GLO-30 e Sentinel-2. E um MTL do Landsat.

    uv run scripts/sprint3/c_superficie/03_coletar_auxiliares.py worldcover|dem|s2|mtl|emissividade

As tres primeiras ficam em hosts diferentes e podem rodar ao mesmo tempo. As opcoes mtl e emissividade usam o host do Landsat:
rode depois de 02_coletar_landsat.py. emissividade le as bandas intermediarias do USGS em 3 cenas ja usadas. Uma nova coleta cria pasta nova.
"""
import json
import sys

import numpy as np
from pyproj import Transformer

from comum import BRUTO, EPSG, SAIDA, STAC, agora, assinar, caixa_alvo, ler_janela, pedir, sha

fonte = sys.argv[1]
selo = f"{fonte}_" + agora().replace("-", "").replace(":", "")
pasta = BRUTO / selo
pasta.mkdir(parents=True)
registro = []


def guardar(nome: str, url: str, col: str, caixa, licenca: str, **extra) -> None:
    m, (x0, y0, p), info = ler_janela(url, col, caixa)
    arq = pasta / f"{nome}.npz"
    np.savez_compressed(arq, m=m, geo=np.array([x0, y0, p]))
    if col == "sentinel-2-l2a" and (m != 0).mean() < 0.9:
        raise SystemExit(f"ERRO: {nome} cobre so {(m != 0).mean():.0%} da janela")
    d = arq.read_bytes()
    registro.append({"id": nome, "colecao": col, **extra, **info, "licenca": licenca, "arquivo": f"raw/{selo}/{arq.name}",
                     "bytes": len(d), "sha256": sha(d), "tipo": "recorte da janela, valores originais"})
    print(nome, m.shape, m.dtype, (x0, y0, p), np.unique(m)[:12], info["bytes_lidos"])


def buscar(corpo: dict) -> list[dict]:
    return json.loads(pedir(STAC + "/search", corpo)[0])["features"]


x0, y0, x1, y1 = caixa_alvo()
# 10 km de folga: a praia mais proxima pode estar fora do municipio
lo0, la0, lo1, la1 = Transformer.from_crs(EPSG, 4326, always_xy=True).transform_bounds(x0 - 1e4, y0 - 1e3, x1 + 1e4, y1 + 5e3)
geo = (lo0, la0, lo1, la1)
if fonte == "worldcover":
    f = [i for i in buscar({"collections": ["esa-worldcover"], "bbox": [-38.6, -3.85, -38.45, -3.72]}) if "2021_v200" in i["id"]]
    assert len(f) == 1
    guardar("worldcover_2021", f[0]["assets"]["map"]["href"], "esa-worldcover", geo, "CC-BY-4.0 (campo license do STAC)", item=f[0]["id"])
elif fonte == "dem":
    for f in buscar({"collections": ["cop-dem-glo-30"], "bbox": [-38.6, -3.85, -38.45, -3.72]}):
        guardar("dem_glo30", f["assets"]["data"]["href"], "cop-dem-glo-30", geo,
                "campo license do STAC = proprietary. Licenca GLO-30 lida em copia da Sentinel Hub (PDF SHA-256 9cd37d37ea654bbcaf0a2e059e6a3a5b5f76072824d8dd860ccf274ada8951bd); anexo da ESA nao lido. PENDENTE_VERIFICACAO", item=f["id"])
elif fonte == "mtl":
    # Metadado oficial de uma cena, para conferir escala e deslocamento
    f = json.loads(pedir(f"{STAC}/collections/landsat-c2-l2/items/LC09_L2SP_217062_20261017_02_T1")[0])
    url = f["assets"]["mtl.json"]["href"]
    d = pedir(assinar(url, "landsat-c2-l2"))[0]
    arq = pasta / url.split("/")[-1]
    arq.write_bytes(d)
    registro.append({"id": f["id"], "url": url, "coletado_em_utc": agora(), "licenca": "USGS, sem restricao de uso; ver docs/legal/FONTES_SPRINT3.md",
                     "arquivo": f"raw/{selo}/{arq.name}", "bytes": len(d), "sha256": sha(d)})
    print({k: v for k, v in json.loads(d)["LANDSAT_METADATA_FILE"]["LEVEL2_SURFACE_TEMPERATURE_PARAMETERS"].items() if "MULT" in k or "ADD" in k})
elif fonte == "emissividade":
    # Bandas intermediarias do calculo da ST: emissividade, radiancia termal, atmosfera. 3 cenas claras, 3 epocas.
    for i in ("LC08_L2SP_217062_20160826_02_T1", "LC08_L2SP_217062_20210909_02_T1", "LC09_L2SP_217062_20250928_02_T1"):
        f = json.loads(pedir(f"{STAC}/collections/landsat-c2-l2/items/{i}")[0])
        for b in ("emis", "trad", "urad", "drad", "atran"):
            guardar(f"{i}_{b}", f["assets"][b]["href"], "landsat-c2-l2", (x0, y0, x1, y1),
                    "USGS: sem restricao de uso, com credito; Planetary Computer: termos nao lidos", item=i)
elif fonte == "s2":
    # Tile 24MWA cobre toda a cidade (o 24MWB so cobre a faixa norte). Ago e set, ate 2% de nuvem, 2023 a 2026.
    alvo = ["S2A_MSIL2A_20230905T130251_R095_T24MWA_20240824T073339", "S2B_MSIL2A_20240825T130249_R095_T24MWA_20240825T140941",
            "S2C_MSIL2A_20250904T130301_R095_T24MWA_20250904T160813", "S2A_MSIL2A_20250926T130301_R095_T24MWA_20250926T190813",
            "S2B_MSIL2A_20260825T130239_R095_T24MWA_20260825T151946"]
    caixa = (x0, y0 + 1e7, x1, y1 + 1e7)  # EPSG:32724 = mesma grade, com norte + 10.000 km
    for i in alvo:
        f = json.loads(pedir(f"{STAC}/collections/sentinel-2-l2a/items/{i}")[0])
        for b in ("B04", "B08", "SCL"):
            guardar(f"{i[:26]}_{b}", f["assets"][b]["href"], "sentinel-2-l2a", caixa,
                    "Copernicus Sentinel Data Legal Notice, lido em 29/12/2026 (PDF SHA-256 fa2955ff48a1d82e77fc7296d63681670ecdb9d2811a0505ae60d0683b62fa64): uso, adaptacao e distribuicao livres com credito. Planetary Computer: campo license = proprietary, termos nao lidos. PENDENTE_VERIFICACAO",
                    item=i, linha_base=f["properties"].get("s2:processing_baseline"))
(SAIDA / f"manifesto_{selo}.json").write_text(json.dumps(registro, indent=1), encoding="utf-8")

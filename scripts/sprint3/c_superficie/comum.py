"""Funcoes comuns da frente S3-C: rede com pausa, leitura de janela de COG, grade e mascara."""
from __future__ import annotations

import hashlib
import io
import json
import math
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import requests

RAIZ = Path(__file__).resolve().parents[3]
SAIDA = RAIZ / "data" / "sprint3" / "c_superficie"
BRUTO = SAIDA / "raw"
MALHA = RAIZ / "data" / "sprint3" / "a_grade" / "raw" / "20261229T185311Z" / "CE_Municipios_2022.zip"
MALHA_SHA = "ce18ef19e7d993b65a6b00ea7a4442e78ac53c827dadd71e81c208accb1dcf30"
STAC = "https://planetarycomputer.microsoft.com/api/stac/v1"
TOKEN = "https://planetarycomputer.microsoft.com/api/sas/v1/token/"
UA = "Mozilla/5.0 (compatible; python-urllib)"
EPSG = 32624  # o Landsat usa UTM 24 norte, com norte negativo ao sul do equador
PIXEL = 30.0
PAUSA = 1.0

# Oficiais (USGS, Landsat Collection 2 Level-2)
ST_ESCALA, ST_DESLOC = 0.00341802, 149.0
SR_ESCALA, SR_DESLOC = 0.0000275, -0.2
STQA_ESCALA = 0.01
BIT_FILL, BIT_DILATADA, BIT_CIRRUS, BIT_NUVEM, BIT_SOMBRA, BIT_AGUA = 0, 1, 2, 3, 4, 7

_ultimo: dict[str, float] = {}
_tokens: dict[str, tuple[str, float]] = {}


def agora() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha(dados: bytes) -> str:
    return hashlib.sha256(dados).hexdigest()


def _sessao(_s=[]) -> requests.Session:
    """Conexao reaproveitada: menos apertos de mao, mesma pausa entre pedidos."""
    if not _s:
        _s.append(requests.Session())
    return _s[0]


def pedir(url: str, corpo: dict | None = None, faixa: tuple[int, int] | None = None) -> tuple[bytes, dict]:
    """Um pedido por vez, 1 s ou mais entre pedidos ao mesmo host, ate 3 tentativas."""
    host = url.split("/")[2]
    cab = {"User-Agent": UA}
    if faixa:
        cab["Range"] = f"bytes={faixa[0]}-{faixa[1]}"
    for tentativa in range(3):
        espera = PAUSA - (time.monotonic() - _ultimo.get(host, -9.0))
        if espera > 0:
            time.sleep(espera)
        try:
            r = _sessao().request("POST" if corpo is not None else "GET", url, json=corpo, headers=cab, timeout=60)
            if r.status_code < 400:
                if faixa and r.status_code != 206:
                    raise RuntimeError(f"servidor ignorou Range: {r.status_code}")
                return r.content, dict(r.headers)
            if r.status_code in (400, 401, 403, 404) or tentativa == 2:
                r.raise_for_status()
        except (requests.ConnectionError, requests.Timeout, requests.exceptions.ChunkedEncodingError):
            if tentativa == 2:
                raise
        finally:
            _ultimo[host] = time.monotonic()
        time.sleep(3 * 2**tentativa)
    raise RuntimeError("inalcancavel")


def assinar(url: str, colecao: str) -> str:
    """Token publico e anonimo do Planetary Computer; dura cerca de 45 minutos."""
    tok, ate = _tokens.get(colecao, ("", 0.0))
    if time.time() > ate:
        d = json.loads(pedir(TOKEN + colecao)[0])
        tok, ate = d["token"], time.time() + 20 * 60
        _tokens[colecao] = (tok, ate)
    return f"{url}?{tok}"


class _Remoto(io.RawIOBase):
    """Arquivo remoto lido por faixas guardadas na memoria."""

    def __init__(self, url: str, colecao: str, cabeca: int):
        self.url, self.colecao, self.pos, self.faixas, self.lido = url, colecao, 0, [], 0
        self.cab = self.buscar(0, cabeca)
        self.tamanho = int(self.cab["Content-Range"].split("/")[1])

    def buscar(self, ini: int, fim: int) -> dict:
        d, cab = pedir(assinar(self.url, self.colecao), faixa=(ini, fim - 1))
        self.faixas.append((ini, d))
        self.lido += len(d)
        return cab

    def tirar(self, ini: int, n: int) -> bytes:
        for i, d in self.faixas:
            if i <= ini and ini + n <= i + len(d):
                return d[ini - i: ini - i + n]
        self.buscar(ini, min(self.tamanho, ini + max(n, 65536)))
        return self.tirar(ini, min(n, self.tamanho - ini))

    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.pos

    def seek(self, p, w=0):
        self.pos = p if w == 0 else self.pos + p if w == 1 else self.tamanho + p
        return self.pos

    def read(self, n=-1):
        n = self.tamanho - self.pos if n < 0 else min(n, self.tamanho - self.pos)
        d = self.tirar(self.pos, n) if n > 0 else b""
        self.pos += len(d)
        return d

    def readinto(self, b):
        d = self.read(len(b))
        b[: len(d)] = d
        return len(d)


def ler_janela(url: str, colecao: str, caixa: tuple[float, float, float, float], nivel: int = 0,
               junta: int = 1_500_000) -> tuple[np.ndarray, tuple[float, float, float], dict]:
    """Le de um COG so os blocos que cobrem a caixa (xmin, ymin, xmax, ymax), na projecao do arquivo.

    Devolve (matriz, (x0, y0, pixel), info). Fora do arquivo a matriz fica com 0.
    Faixas separadas por menos de `junta` bytes viram um pedido so.
    """
    import tifffile

    arq = _Remoto(url, colecao, 65536)
    with tifffile.TiffFile(arq) as t:
        p0, p = t.pages[0], t.pages[nivel]
        esc = p0.tags["ModelPixelScaleTag"].value[0] * p0.imagewidth / p.imagewidth
        amarra = p0.tags["ModelTiepointTag"].value
        ox, oy = amarra[3], amarra[4]
        c0, c1 = math.floor((caixa[0] - ox) / esc + 1e-6), math.ceil((caixa[2] - ox) / esc - 1e-6)
        l0, l1 = math.floor((oy - caixa[3]) / esc + 1e-6), math.ceil((oy - caixa[1]) / esc - 1e-6)
        fora = np.zeros((l1 - l0, c1 - c0), dtype=p.dtype)
        tl, tw = p.tilelength, p.tilewidth
        porlinha = math.ceil(p.imagewidth / tw)
        quer = [(i, j) for i in range(max(0, l0) // tl, (min(l1, p.imagelength) - 1) // tl + 1)
                for j in range(max(0, c0) // tw, (min(c1, p.imagewidth) - 1) // tw + 1)]
        pos = {(i, j): (p.dataoffsets[i * porlinha + j], p.databytecounts[i * porlinha + j]) for i, j in quer}
        trechos: list[list[int]] = []
        for o, n in sorted(v for v in pos.values() if v[1]):
            if trechos and o - trechos[-1][1] <= junta:
                trechos[-1][1] = max(trechos[-1][1], o + n)
            else:
                trechos.append([o, o + n])
        for a, b in trechos:
            arq.buscar(a, b)
        for (i, j), (o, n) in pos.items():
            if not n:
                continue
            bloco = p.decode(arq.tirar(o, n), i * porlinha + j, jpegtables=p.jpegtables)[0]
            bloco = np.asarray(bloco).reshape(bloco.shape[-3], bloco.shape[-2])
            a0, b0 = i * tl - l0, j * tw - c0
            la, lb = max(a0, 0), min(a0 + bloco.shape[0], fora.shape[0])
            ca, cb = max(b0, 0), min(b0 + bloco.shape[1], fora.shape[1])
            if la < lb and ca < cb:
                fora[la:lb, ca:cb] = bloco[la - a0: lb - a0, ca - b0: cb - b0]
        info = {"url": url, "coletado_em_utc": agora(), "bytes_no_servidor": arq.tamanho, "bytes_lidos": arq.lido,
                "etag": arq.cab.get("ETag"), "modificado": arq.cab.get("Last-Modified")}
    return fora, (ox + c0 * esc, oy - l0 * esc, esc), info


def municipio(epsg: int | None = None):
    import geopandas as gpd

    if sha(MALHA.read_bytes()) != MALHA_SHA:
        raise SystemExit("ERRO: a malha municipal nao confere com o SHA-256 registrado")
    g = gpd.read_file(f"zip://{MALHA}")
    g = g[g["CD_MUN"].astype(str) == "2304400"]
    if len(g) != 1:
        raise SystemExit("ERRO: municipio 2304400 nao encontrado na malha")
    return (g.to_crs(epsg) if epsg else g).geometry.iloc[0]


def grade_alvo(folga: float = 1500.0) -> tuple[float, float, int, int]:
    """Grade de 30 m alinhada ao Landsat (borda dos pixels em multiplos de 30 m)."""
    x0, y0, x1, y1 = municipio(EPSG).bounds
    f = lambda v: math.floor(v / PIXEL) * PIXEL
    x0, y0 = f(x0 - folga), f(y0 - folga)
    x1, y1 = f(x1 + folga) + PIXEL, f(y1 + folga) + PIXEL
    return x0, y1, int(round((y1 - y0) / PIXEL)), int(round((x1 - x0) / PIXEL))


def caixa_alvo() -> tuple[float, float, float, float]:
    x0, y1, h, w = grade_alvo()
    return x0, y1 - h * PIXEL, x0 + w * PIXEL, y1


def ceu_limpo(qa: np.ndarray) -> np.ndarray:
    """Pixel sem preenchimento, nuvem, nuvem dilatada, cirrus ou sombra."""
    ruim = sum(1 << b for b in (BIT_FILL, BIT_DILATADA, BIT_CIRRUS, BIT_NUVEM, BIT_SOMBRA))
    return (qa & ruim) == 0


def lst_celsius(st: np.ndarray) -> np.ndarray:
    return np.where(st == 0, np.nan, st.astype("float32") * ST_ESCALA + ST_DESLOC - 273.15)


def refletancia(sr: np.ndarray) -> np.ndarray:
    return np.where(sr == 0, np.nan, sr.astype("float32") * SR_ESCALA + SR_DESLOC)

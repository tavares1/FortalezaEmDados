# /// script
# requires-python = ">=3.11"
# dependencies = ["requests==2.32.5", "pypdf==6.1.1"]
# ///
"""Coleta de documentos da frente S3-E (so leitura, sequencial por host, hosts em paralelo, sem sobrescrever).

Uso: uv run scripts/sprint3/e_acao/coletar.py <lote.tsv>
Lote: id<TAB>url<TAB>termo_encontrado. Cada execucao cria raw/<carimbo>/ e acrescenta ao manifesto.
"""
import hashlib, html, io, json, re, sys, time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock
from urllib.parse import urlsplit
import requests
from pypdf import PdfReader

RAIZ = Path(__file__).resolve().parents[3] / "data/sprint3/e_acao"
MANIFESTO = RAIZ / "manifesto_coleta.json"
UA = {"User-Agent": "Mozilla/5.0 (compatible; research-client/1.0)"}
LIMITE = 50 * 1024 * 1024


def texto(conteudo, tipo):
    if conteudo[:4] == b"%PDF":
        partes = []
        for i, p in enumerate(PdfReader(io.BytesIO(conteudo)).pages, 1):
            partes.append(f"\n=== p.{i} ===\n" + (p.extract_text() or ""))
        return "".join(partes)
    t = conteudo.decode("utf-8", "replace")
    if "html" in tipo:
        t = re.sub(r"(?is)<(script|style|svg)[^>]*>.*?</\1>", " ", t)
        t = re.sub(r"(?i)<(br|/p|/div|/li|/tr|/h\d)[^>]*>", "\n", t)
        t = html.unescape(re.sub(r"<[^>]+>", " ", t))
        t = re.sub(r"[ \t\r]+", " ", t)
        t = re.sub(r"\n\s*\n+", "\n", t)
    return t


def baixar(url):
    erro = None
    for n in range(3):
        if n:
            time.sleep(2 * n)
        try:
            r = requests.get(url, headers=UA, timeout=(8, 45), stream=True)
            if r.status_code in (429, 500, 502, 503, 504):
                erro = f"HTTP {r.status_code}"
                continue
            corpo = b""
            for bloco in r.iter_content(1 << 20):
                corpo += bloco
                if len(corpo) > LIMITE:
                    return r, None, "acima de 50 MB, nao guardado"
            return r, corpo, None
        except requests.RequestException as e:
            erro = type(e).__name__
    return None, None, erro


def coletar_host(linhas, pasta, itens, trava):
    """Um host por vez em cada fila: sequencial, com pausa de 1,2 s."""
    for ident, url, termo in linhas:
        r, corpo, erro = baixar(url)
        reg = {"id": ident, "url": url, "data_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
               "http": r.status_code if r is not None else None, "bytes": None, "sha256": None,
               "arquivo": None, "termo": termo or "nao verificado", "erro": erro}
        if corpo is not None:
            tipo = r.headers.get("content-type", "")
            ext = "pdf" if corpo[:4] == b"%PDF" else "html" if "html" in tipo else "json" if "json" in tipo else "bin"
            arq = pasta / f"{ident}.{ext}"
            arq.write_bytes(corpo)
            reg.update(bytes=len(corpo), sha256=hashlib.sha256(corpo).hexdigest(),
                       arquivo=arq.relative_to(RAIZ).as_posix())
            try:
                (pasta / f"{ident}.txt").write_text(texto(corpo, tipo), "utf-8")
            except Exception as e:
                reg["erro"] = f"texto: {type(e).__name__}"
        with trava:
            itens.append(reg)
            MANIFESTO.write_text(json.dumps(itens, ensure_ascii=False, indent=1), "utf-8")
            print(ident, reg["http"], reg["bytes"], (reg["sha256"] or "")[:12], reg["erro"] or "ok", flush=True)
        time.sleep(1.2)


def main(lote):
    carimbo = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    pasta = RAIZ / "raw" / carimbo
    pasta.mkdir(parents=True, exist_ok=False)
    itens = json.loads(MANIFESTO.read_text("utf-8")) if MANIFESTO.exists() else []
    filas = defaultdict(list)
    for linha in Path(lote).read_text("utf-8").splitlines():
        if linha.strip():
            ident, url, termo = (linha.split("\t") + ["", ""])[:3]
            filas[urlsplit(url).netloc].append((ident, url, termo))
    trava = Lock()
    with ThreadPoolExecutor(max_workers=8) as ex:
        for f in [ex.submit(coletar_host, q, pasta, itens, trava) for q in filas.values()]:
            f.result()


if __name__ == "__main__":
    main(sys.argv[1])

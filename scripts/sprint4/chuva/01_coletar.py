# /// script
# requires-python = ">=3.11"
# dependencies = ["httpx"]
# ///
"""Coleta reprodutivel das fontes da frente chuva (Sprint 4, capitulo 4).

Nao acessa dados.fortaleza.ce.gov.br (os arquivos do portal sao lidos de data/sprint4/dados/raw/).
Salva arquivos brutos em data/sprint4/chuva/raw/ e grava data/sprint4/chuva/manifesto.json.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import httpx

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "data" / "sprint4" / "chuva"
RAW_DIR = OUT_DIR / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

DOWNLOADS = [
    {
        "id": "orc_analise_ocorr_todas",
        "url": "https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/analise-de-ocorrencias",
        "arquivo": "raw/orc_analise_ocorr_todas.html",
        "licenca": "nao confirmada nos termos de uso do Observatorio; uso interno e citacao curta com fonte",
    },
    {
        "id": "orc_analise_ocorr_alagamento",
        "url": "https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/analise-de-ocorrencias?tipo[]=1",
        "arquivo": "raw/orc_analise_ocorr_alagamento.html",
        "licenca": "nao confirmada nos termos de uso do Observatorio; uso interno e citacao curta com fonte",
    },
    {
        "id": "orc_analise_ocorr_risco_desab",
        "url": "https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/analise-de-ocorrencias?tipo[]=9",
        "arquivo": "raw/orc_analise_ocorr_risco_desab.html",
        "licenca": "nao confirmada nos termos de uso do Observatorio; uso interno e citacao curta com fonte",
    },
    {
        "id": "orc_analise_ocorr_desabamento",
        "url": "https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/analise-de-ocorrencias?tipo[]=3",
        "arquivo": "raw/orc_analise_ocorr_desabamento.html",
        "licenca": "nao confirmada nos termos de uso do Observatorio; uso interno e citacao curta com fonte",
    },
    {
        "id": "orc_analise_ocorr_inundacao",
        "url": "https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/analise-de-ocorrencias?tipo[]=2",
        "arquivo": "raw/orc_analise_ocorr_inundacao.html",
        "licenca": "nao confirmada nos termos de uso do Observatorio; uso interno e citacao curta com fonte",
    },
    {
        "id": "orc_rh_2026",
        "url": "https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/recursos-hidricos",
        "arquivo": "raw/orc_rh_2026.html",
        "licenca": "nao confirmada nos termos de uso do Observatorio; uso interno e citacao curta com fonte",
    },
    {
        "id": "orc_rh_2025",
        "url": "https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/recursos-hidricos?ano=2025",
        "arquivo": "raw/orc_rh_2025.html",
        "licenca": "nao confirmada nos termos de uso do Observatorio; uso interno e citacao curta com fonte",
    },
    {
        "id": "orc_rh_2024",
        "url": "https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/recursos-hidricos?ano=2024",
        "arquivo": "raw/orc_rh_2024.html",
        "licenca": "nao confirmada nos termos de uso do Observatorio; uso interno e citacao curta com fonte",
    },
    {
        "id": "orc_metodologia",
        "url": "https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/metodologia",
        "arquivo": "raw/orc_metodologia.html",
        "licenca": "nao confirmada nos termos de uso do Observatorio; uso interno e citacao curta com fonte",
    },
    {
        "id": "orc_glossario",
        "url": "https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/glossario",
        "arquivo": "raw/orc_glossario.html",
        "licenca": "nao confirmada nos termos de uso do Observatorio; uso interno e citacao curta com fonte",
    },
    {
        "id": "sefin_alagados_2023_page",
        "url": "https://ide.sefin.fortaleza.ce.gov.br/camadas/AEROLEVANTAMENTO:ALAGADOS_2023",
        "arquivo": "raw/sefin_alagados_2023_page.html",
        "licenca": "CC BY 4.0 (IDE-SEFIN, ide.sefin.fortaleza.ce.gov.br/licencas)",
    },
    {
        "id": "sefin_alagados_2023_sample",
        "url": "https://geoserver.sefin.fortaleza.ce.gov.br/geoserver/wfs?service=WFS&version=2.0.0&request=GetFeature&typeNames=AEROLEVANTAMENTO:ALAGADOS_2023&count=5&outputFormat=application/json",
        "arquivo": "raw/sefin_alagados_2023_sample.json",
        "licenca": "CC BY 4.0 (IDE-SEFIN)",
    },
    {
        "id": "sinisa_esgoto_2023_zip",
        "url": "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/sinisa/resultados-sinisa/SINISA_ESGOTO_Planilhas_2023_v2.zip",
        "arquivo": "raw/sinisa_esgoto_2023.zip",
        "licenca": "CC BY-ND 3.0 declarada no rodape do portal gov.br/cidades (conferir por documento)",
    },
    {
        "id": "sinisa_esgoto_glossario_pdf",
        "url": "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/sinisa/area-do-prestador/arquivos/copy_of_GLOSSARIO_INFORMACOES_SINISA_ESGOTO_LOCAIS.pdf",
        "arquivo": "raw/sinisa_esgoto_glossario.pdf",
        "licenca": "CC BY-ND 3.0 declarada no rodape do portal gov.br/cidades (conferir por documento)",
    },
    {
        "id": "ibge_sidra_6591_fortaleza",
        "url": "https://servicodados.ibge.gov.br/api/v3/agregados/6591/periodos/2022/variaveis/9598|1009598?localidades=N6[2304400]&classificacao=2[6794]|58[95253]|14[200,72250,72251,72252]",
        "arquivo": "raw/ibge_sidra_6591_fortaleza.json",
        "licenca": "nao confirmada (pagina de termos do IBGE retornou 403 na Sprint 3)",
    },
    {
        "id": "fm_lagamar_alagamento",
        "url": "https://mapas.fortaleza.ce.gov.br/api/v1/geojson?id=428",
        "arquivo": "raw/fm_lagamar_alagamento.geojson",
        "licenca": "nao declarada no Fortaleza em Mapas; uso interno e citacao com fonte",
    },
    {
        "id": "fm_pirambu_alagamento",
        "url": "https://mapas.fortaleza.ce.gov.br/api/v1/geojson?id=472",
        "arquivo": "raw/fm_pirambu_alagamento.geojson",
        "licenca": "nao declarada no Fortaleza em Mapas; uso interno e citacao com fonte",
    },
]

LOCAL_REFS = [
    {
        "id": "portal_copdc_2025",
        "path": "data/sprint4/dados/raw/copdc_2025.csv",
        "url": "https://dados.fortaleza.ce.gov.br/dataset/de0b5257-3163-4176-acf8-27bde37b934c/resource/7543af75-a5c7-40c4-a5a4-35098ea05601/download/ocorrencias_defesa_civil_2025_dados_abertos.csv",
        "licenca": "cc-by pelo filtro de licenca do catalogo CKAN (nao aparece na pagina do conjunto)",
    },
    {
        "id": "portal_limpezas_2025",
        "path": "data/sprint4/dados/raw/limpezas_2025_sem_nomes.csv",
        "url": "https://dados.fortaleza.ce.gov.br/dataset/538d65ef-8750-4f11-85cb-892c20b5748c/resource/4fe76cf8-162e-4aee-a23e-834416899c3f/download/intervencoes_recursos_hidricos_fortaleza_2025.csv",
        "licenca": "cc-by pelo filtro de licenca do catalogo CKAN (coluna OPERADOR removida pela frente dados)",
    },
    {
        "id": "funceme_postos_zip",
        "path": "data/sprint3/d_dengue/raw/20261229T190522Z/funceme_postos.zip",
        "url": "https://cdn.funceme.br/calendario/postos/postos.zip",
        "licenca": "nao localizada; uso interno e citacao com fonte",
    },
    {
        "id": "ibge_setores_entorno_moradores",
        "path": "data/sprint3/a_grade/raw/20261229T185311Z/Agregados_por_setores_entorno_moradores_BR.zip",
        "url": "https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios_Caracteristicas_urbanisticas_do_entorno_dos_domicilios/Agregados_por_Setor_csv/Agregados_por_setores_entorno_moradores_BR.zip",
        "licenca": "nao confirmada (IBGE)",
    },
    {
        "id": "ibge_setores_basico",
        "path": "data/sprint3/a_grade/raw/20261229T185311Z/Agregados_por_setores_basico_BR_20260520.zip",
        "url": "https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios/Agregados_por_Setor_csv/Agregados_por_setores_basico_BR_20260520.zip",
        "licenca": "nao confirmada (IBGE)",
    },
    {
        "id": "ibge_setores_renda",
        "path": "data/sprint3/a_grade/raw/20261229T185311Z/Agregados_por_setores_renda_responsavel_BR_20260508_csv.zip",
        "url": "https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios_Rendimento_do_Responsavel/Agregados_por_setores_renda_responsavel_BR_20260508_csv.zip",
        "licenca": "nao confirmada (IBGE)",
    },
]


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


# Quem fez o que. Entra no manifesto a cada coleta, ou sozinho com --so-registro.
REGISTRO = {
    "frente": "chuva",
    "sprint": 4,
    "construido_por": "agente Gemini (antigravity)",
    "auditado_por": "Claude Opus 5.6",
    "corrigido_por": "Claude Opus 5.6 (claude-opus-5-6), em outra sessao, sem nova coleta",
    "correcao_em": "2026-12-29",
    "laudo": "reports/auditoria/AUDIT_S4_chuva.md",
    "scripts": ["01_coletar.py", "02_analisar.py", "03_textos.py", "testar.py"],
}


def gravar_manifesto(corpo: dict) -> None:
    corpo = {**REGISTRO, **{k: v for k, v in corpo.items() if k not in REGISTRO}}
    (OUT_DIR / "manifesto.json").write_text(
        json.dumps(corpo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )


def main() -> None:
    if "--so-registro" in sys.argv:
        gravar_manifesto(json.loads((OUT_DIR / "manifesto.json").read_text("utf-8")))
        print("Registro de autoria gravado no manifesto; nada foi baixado.")
        return

    coletas = []
    last_host: dict[str, float] = {}

    with httpx.Client(headers=HEADERS, follow_redirects=True, timeout=45) as client:
        for item in DOWNLOADS:
            host = urlparse(item["url"]).netloc
            now = time.time()
            if host in last_host and now - last_host[host] < 1.2:
                time.sleep(1.2 - (now - last_host[host]))
            last_host[host] = time.time()

            dest = OUT_DIR / item["arquivo"]
            last_err = None
            status = None
            content = b""
            last_mod = None
            for attempt in range(3):
                try:
                    r = client.get(item["url"])
                    status = r.status_code
                    last_mod = r.headers.get("last-modified")
                    if status == 200:
                        content = r.content
                        last_err = None
                        break
                    last_err = f"HTTP {status}"
                except Exception as exc:
                    last_err = f"{type(exc).__name__}: {exc}"
                time.sleep(1.5)

            if last_err is None:
                dest.write_bytes(content)
                digest = sha256_file(dest)
                size = len(content)
            else:
                digest = None
                size = 0

            rec = {
                "id": item["id"],
                "url": item["url"],
                "coletado_em_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "http_status": status,
                "last_modified": last_mod,
                "bytes": size,
                "sha256": digest,
                "licenca": item["licenca"],
                "arquivo": item["arquivo"],
                "erro": last_err,
            }
            coletas.append(rec)
            print(f"[{status}] {item['id']:32s} bytes={size:9d} err={last_err}")

    insumos_reaproveitados = []
    for ref in LOCAL_REFS:
        p = ROOT / ref["path"]
        exists = p.exists()
        insumos_reaproveitados.append(
            {
                "id": ref["id"],
                "path": ref["path"],
                "url": ref["url"],
                "licenca": ref["licenca"],
                "exists": exists,
                "bytes": p.stat().st_size if exists else 0,
                "sha256": sha256_file(p) if exists else None,
            }
        )
        print(f"[LOCAL {'OK' if exists else 'MISSING'}] {ref['id']:32s} bytes={p.stat().st_size if exists else 0}")

    manifesto = {
        "gerado_em_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "coletas": coletas,
        "insumos_reaproveitados": insumos_reaproveitados,
    }
    gravar_manifesto(manifesto)
    print("Manifesto gravado em data/sprint4/chuva/manifesto.json")


if __name__ == "__main__":
    main()

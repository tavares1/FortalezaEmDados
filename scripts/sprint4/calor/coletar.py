# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "httpx==0.28.1",
# ]
# ///
"""
Sprint 4 — Frente calor (Capitulo 1): coleta de dados primarios.

Fontes:
- IBGE Censo Demografico 2022 (API SIDRA v3): tabelas 10330, 10331, 10332, 9879, 9933, 9940.
- IBGE PNAD Continua Anual 2025 (API SIDRA v3): tabela 6677 (geladeira, contexto).
- INEP Censo Escolar 2024 (ZIP 33,8 MB) e 2025 (ZIP 537 MB, baixado fora do repo,
  filtrado apenas para Fortaleza CO_MUNICIPIO=2304400 e apagado em seguida).
- Referencia ao vento do aeroporto SBFZ (IEM METAR) e ERA5 ja coletados na Sprint 3.

Regra de polidez: 1 requisicao por vez em cada host, >= 1,1 s entre acessos, max 3 tentativas,
User-Agent generico. Brutos ficam em data/sprint4/calor/raw/ e manifesto em data/sprint4/calor/manifesto.json.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import subprocess
import tempfile
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import httpx

REPO_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = REPO_ROOT / "data" / "sprint4" / "calor"
RAW_DIR = DATA_DIR / "raw"
MANIFEST_PATH = DATA_DIR / "manifesto.json"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"

CAPITAIS = {
    "1100205": "Porto Velho", "1200401": "Rio Branco", "1302603": "Manaus",
    "1400100": "Boa Vista", "1501402": "Belém", "1600303": "Macapá",
    "1721000": "Palmas", "2111300": "São Luís", "2211001": "Teresina",
    "2304400": "Fortaleza", "2408102": "Natal", "2507507": "João Pessoa",
    "2611606": "Recife", "2704302": "Maceió", "2800308": "Aracaju",
    "2927408": "Salvador", "3106200": "Belo Horizonte", "3205309": "Vitória",
    "3304557": "Rio de Janeiro", "3550308": "São Paulo", "4106902": "Curitiba",
    "4205407": "Florianópolis", "4314902": "Porto Alegre", "5002704": "Campo Grande",
    "5103403": "Cuiabá", "5208707": "Goiânia", "5300108": "Brasília",
}
LOCS_ALL = f"N1[1]|N2[2]|N6[{','.join(CAPITAIS.keys())}]"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch_ibge(client: httpx.Client, url: str) -> bytes:
    last_err = None
    for attempt in range(1, 4):
        try:
            r = client.get(url)
            r.raise_for_status()
            return r.content
        except Exception as e:
            last_err = e
            if attempt < 3:
                time.sleep(2.0 * attempt)
    raise RuntimeError(f"Falha ao acessar {url}: {last_err}")


def extract_fortaleza_inep(zip_path: Path, out_csv: Path, ano: int) -> dict:
    with zipfile.ZipFile(zip_path) as zf:
        csv_names = [
            n for n in zf.namelist()
            if n.lower().endswith(".csv")
            and ("ed_basica" in n.lower() or "tabela_escola" in n.lower())
        ]
        if not csv_names:
            raise RuntimeError(f"CSV de escolas nao encontrado em {zip_path.name}")
        target = csv_names[0]
        rows = []
        with zf.open(target) as f:
            reader = csv.DictReader(io.TextIOWrapper(f, encoding="latin-1"), delimiter=";")
            fieldnames = reader.fieldnames or []
            for row in reader:
                if row.get("CO_MUNICIPIO") == "2304400":
                    rows.append(row)
        out_csv.parent.mkdir(parents=True, exist_ok=True)
        with out_csv.open("w", encoding="utf-8", newline="") as outf:
            w = csv.DictWriter(outf, fieldnames=fieldnames, delimiter=";")
            w.writeheader()
            w.writerows(rows)
        return {
            "csv_interno": target,
            "linhas_fortaleza": len(rows),
            "ano": ano,
        }


def download_with_curl(url: str, dest: Path) -> None:
    cmd = ["curl.exe", "-fSL", "-A", UA, "-o", str(dest), url]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"curl falhou ({res.returncode}): {res.stderr[:300]}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Coleta dados primarios da frente calor (Sprint 4).")
    parser.add_argument("--inep24-zip", type=Path, default=None, help="Caminho local opcional de ZIP INEP 2024 ja baixado.")
    parser.add_argument("--inep25-zip", type=Path, default=None, help="Caminho local opcional de ZIP INEP 2025 ja baixado (sera apagado ao fim se --apagar-inep25).")
    parser.add_argument("--apagar-inep25", action="store_true", help="Apaga o arquivo indicado em --inep25-zip apos extrair Fortaleza.")
    args = parser.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    items: list[dict] = []
    consulta_iso = datetime.now(timezone.utc).isoformat()
    consulta_data = "2026-12-29"

    ibge_queries = [
        (
            "ibge_10330_deslocamento_meio_tempo",
            "ibge_10330_deslocamento_meio_tempo.json",
            f"https://servicodados.ibge.gov.br/api/v3/agregados/10330/periodos/2022/variaveis/13376?localidades={LOCS_ALL}&classificacao=2088[79488,79208,79209,79197,79193,79194,79195,79196,79198,79207,79210,79211]|537[31609,19429,79189,79190,19431,19432,79191,79192]|86[95251]|469[79176]",
            "IBGE Censo 2022 — Deslocamento para o trabalho por meio de transporte e tempo",
        ),
        (
            "ibge_10331_deslocamento_tempo_renda",
            "ibge_10331_deslocamento_tempo_renda.json",
            f"https://servicodados.ibge.gov.br/api/v3/agregados/10331/periodos/2022/variaveis/13556?localidades={LOCS_ALL}&classificacao=537[31609,19429,79189,79190,19431,19432,79191,79192]|2[6794]|86[95251]|386[9680,9681,9682,9683,9684,9685,9686,11780,9692]",
            "IBGE Censo 2022 — Tempo de deslocamento por classes de rendimento per capita",
        ),
        (
            "ibge_10332_deslocamento_meio_instrucao",
            "ibge_10332_deslocamento_meio_instrucao.json",
            "https://servicodados.ibge.gov.br/api/v3/agregados/10332/periodos/2022/variaveis/13377?localidades=N1[1]|N2[2]|N6[2304400]&classificacao=2088[79488,79208,79209,79197,79193,79194,79195]|1568[all]|86[95251]",
            "IBGE Censo 2022 — Meio de transporte para o trabalho por nivel de instrucao",
        ),
        (
            "ibge_9879_idosos_sozinhos",
            "ibge_9879_idosos_sozinhos.json",
            f"https://servicodados.ibge.gov.br/api/v3/agregados/9879/periodos/2022/variaveis/800?localidades={LOCS_ALL}&classificacao=460[45902,12076]|68[9902]|11561[100679,100680,100681]|12237[104570]|11562[72593,72598]",
            "IBGE Censo 2022 — Domicilios particulares unipessoais com responsavel de 60 anos ou mais",
        ),
        (
            "ibge_9933_domicilios_dormitorio",
            "ibge_9933_domicilios_dormitorio.json",
            f"https://servicodados.ibge.gov.br/api/v3/agregados/9933/periodos/2022/variaveis/381?localidades={LOCS_ALL}&classificacao=1975[73086,73087,73088,73089,73090]|63[95826]|125[2932]",
            "IBGE Censo 2022 — Domicilios particulares permanentes ocupados por moradores por dormitorio",
        ),
        (
            "ibge_9940_moradores_dormitorio",
            "ibge_9940_moradores_dormitorio.json",
            f"https://servicodados.ibge.gov.br/api/v3/agregados/9940/periodos/2022/variaveis/382?localidades={LOCS_ALL}&classificacao=1975[73086,73087,73088,73089,73090]|86[95251]|58[95253]",
            "IBGE Censo 2022 — Moradores em domicilios particulares ocupados por moradores por dormitorio",
        ),
        (
            "ibge_9940_moradores_60mais",
            "ibge_9940_moradores_60mais.json",
            f"https://servicodados.ibge.gov.br/api/v3/agregados/9940/periodos/2022/variaveis/382?localidades={LOCS_ALL}&classificacao=1975[73086]|86[95251]|58[1152,1153,3244]",
            "IBGE Censo 2022 — Moradores de 60 anos ou mais em domicilios particulares ocupados",
        ),
        (
            "ibge_6677_geladeira_2025",
            "ibge_6677_geladeira_2025.json",
            "https://servicodados.ibge.gov.br/api/v3/agregados/6677/periodos/2025/variaveis/162|10250?localidades=N1[1]|N2[2]|N6[2304400]&classificacao=845[all]",
            "IBGE PNAD Continua Anual 2025 — Domicilios por posse de geladeira",
        ),
    ]

    with httpx.Client(headers={"User-Agent": UA}, timeout=httpx.Timeout(60.0, connect=20.0), follow_redirects=True) as client:
        for fid, fname, url, desc in ibge_queries:
            print(f"Coletando {fid}...", flush=True)
            content = fetch_ibge(client, url)
            out = RAW_DIR / fname
            out.write_bytes(content)
            items.append({
                "id": fid,
                "descricao": desc,
                "arquivo_raw": f"raw/{fname}",
                "url": url,
                "consulta_utc": consulta_iso,
                "consulta_data": consulta_data,
                "tamanho_bytes": len(content),
                "sha256": hashlib.sha256(content).hexdigest(),
                "licenca": "Dados publicos IBGE (Decreto 8.777/2016; termo especifico de licenca nao confirmado)",
            })
            time.sleep(1.1)

    # INEP 2024 (33,8 MB < 50 MB) e INEP 2025 (537 MB > 50 MB: baixado em temp fora do repo e apagado)
    inep_specs = [
        (
            2024,
            "https://download.inep.gov.br/dados_abertos/microdados_censo_escolar_2024.zip",
            RAW_DIR / "inep_censo_escolar_2024_fortaleza.csv",
            False,
            args.inep24_zip,
            False,
        ),
        (
            2025,
            "https://download.inep.gov.br/dados_abertos/microdados_censo_escolar_2025_.zip",
            RAW_DIR / "inep_censo_escolar_2025_fortaleza.csv",
            True,
            args.inep25_zip,
            args.apagar_inep25,
        ),
    ]
    for ano, url, out_csv, acima_50mb, local_zip, delete_local in inep_specs:
        if local_zip is not None and local_zip.exists():
            print(f"Extraindo INEP {ano} de copia local temporaria...", flush=True)
            zip_size = local_zip.stat().st_size
            zip_sha = sha256_file(local_zip)
            meta = extract_fortaleza_inep(local_zip, out_csv, ano)
            if delete_local:
                local_zip.unlink()
                print(f"Copia temporaria >50 MB do INEP {ano} apagada.", flush=True)
        else:
            with tempfile.TemporaryDirectory(prefix=f"inep_{ano}_") as tmpdir:
                tmp_zip = Path(tmpdir) / f"microdados_censo_escolar_{ano}.zip"
                print(f"Baixando INEP {ano} para diretorio temporario...", flush=True)
                download_with_curl(url, tmp_zip)
                zip_size = tmp_zip.stat().st_size
                zip_sha = sha256_file(tmp_zip)
                meta = extract_fortaleza_inep(tmp_zip, out_csv, ano)
        items.append({
            "id": f"inep_censo_escolar_{ano}",
            "descricao": f"INEP Microdados do Censo Escolar {ano} — recorte Fortaleza (CO_MUNICIPIO=2304400)",
            "arquivo_raw": f"raw/{out_csv.name}",
            "url": url,
            "consulta_utc": consulta_iso,
            "consulta_data": consulta_data,
            "tamanho_zip_original_bytes": zip_size,
            "sha256_zip_original": zip_sha,
            "zip_acima_50mb_apagado_apos_extracao": acima_50mb,
            "tamanho_bytes": out_csv.stat().st_size,
            "sha256": sha256_file(out_csv),
            "detalhe_extracao": meta,
            "licenca": "Dados abertos INEP/MEC (LAI; licenca especifica nao confirmada)",
        })
        time.sleep(1.1)

    # Referencia aos arquivos de vento da Sprint 3 (teste curto SBFZ vs ERA5)
    s3_refs = [
        ("sprint3_sbfz_2010_2019", REPO_ROOT / "data/sprint3/b_clima/raw/run_20261229T192708Z/iem_sbfz/SBFZ_2010_2019.csv", "IEM METAR SBFZ 2010-2019 (reuso Sprint 3)"),
        ("sprint3_sbfz_2020_2024", REPO_ROOT / "data/sprint3/b_clima/raw/run_20261229T192708Z/iem_sbfz/SBFZ_2020_2024.csv", "IEM METAR SBFZ 2020-2024 (reuso Sprint 3)"),
        ("sprint3_sbfz_2025_2026", REPO_ROOT / "data/sprint3/b_clima/raw/run_20261229T192708Z/iem_sbfz/SBFZ_2025_2026.csv", "IEM METAR SBFZ 2025-2026 (reuso Sprint 3)"),
        ("sprint3_era5_sbfz_diario", REPO_ROOT / "data/sprint3/b_clima/series/era5_sbfz_diario.csv", "Open-Meteo ERA5 (models=era5) diario Fortaleza (reuso Sprint 3)"),
    ]
    for fid, fpath, desc in s3_refs:
        if fpath.exists():
            items.append({
                "id": fid,
                "descricao": desc,
                "arquivo_referencia_repo": str(fpath.relative_to(REPO_ROOT)).replace("\\", "/"),
                "consulta_data": consulta_data,
                "tamanho_bytes": fpath.stat().st_size,
                "sha256": sha256_file(fpath),
                "licenca": "CC BY 4.0 (ERA5/Open-Meteo) / IEM METAR uso aberto a confirmar",
            })

    manifest = {
        "frente": "calor",
        "sprint": 4,
        "gerado_utc": consulta_iso,
        "itens": items,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Manifesto salvo em {MANIFEST_PATH} ({len(items)} itens).")


if __name__ == "__main__":
    main()

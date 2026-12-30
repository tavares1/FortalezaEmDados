# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Coleta as fontes da frente S3-D (chuva e dengue). Só leitura, só agregados.

Cada execução grava em raw/<AAAAMMDDThhmmssZ>/ e acrescenta itens ao manifesto;
nenhuma coleta anterior é apagada. Um host por linha de execução, 1,2 s entre
pedidos ao mesmo host, até 3 tentativas com espera crescente.
Uso: uv run scripts/sprint3/d_dengue/01_coletar.py
"""
import hashlib, json, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

RAIZ = Path(__file__).resolve().parents[3]
BASE = RAIZ / "data/sprint3/d_dengue"
UA = "Mozilla/5.0 (compatible; data-client/1.0)"
LIMITE = 50 * 1024 * 1024

SEM = "não encontrada na página ou no arquivo; uso só interno até confirmação"
LIC = {
    "info.dengue.mat.br": "sem licença localizada para os dados da API; citar InfoDengue (Fiocruz/FGV); " + SEM,
    "simda.sms.fortaleza.ce.gov.br": SEM,
    "ms.dados.sms.fortaleza.ce.gov.br": SEM,
    "cdn.funceme.br": SEM,
    "www.gov.br": "CC BY-ND 3.0 declarada no rodapé geral do gov.br (conferir por documento)",
    "agencia.fiocruz.br": SEM,
    "archive-api.open-meteo.com": "Open-Meteo CC BY 4.0; contém dados Copernicus/ECMWF ERA5",
    "zenodo.org": "CC BY 4.0 (registro Zenodo 24008622)",
    "www.cpc.ncep.noaa.gov": "domínio público (NOAA/NWS)",
    "www.ncei.noaa.gov": "GHCN-Daily, NOAA; sem restrição declarada para uso, citar a fonte",
    "www.funceme.br": SEM,
    "doaj.org": "metadados do DOAJ; só o resumo, citado com DOI",
    "journals.plos.org": "CC BY 4.0",
    "agenciagov.ebc.com.br": '"A reprodução é gratuita desde que citada a fonte" (rodapé da página)',
}
S = "https://simda.sms.fortaleza.ce.gov.br/simda/"
FONTES = []


def f(nome, url):
    FONTES.append((nome, url))


for d in ("dengue", "chikungunya", "zika"):
    f(f"infodengue_{d}.csv", "https://info.dengue.mat.br/api/alertcity?geocode=2304400"
      f"&disease={d}&format=csv&ew_start=1&ew_end=53&ey_start=2010&ey_end=2026")
for n in range(1, 7):
    f(f"infodengue_relatorio_2026-0{n}.pdf",
      f"https://info.dengue.mat.br/download_technical_report_pdf/epidemiological-situation-analysis-2026-0{n}/")
for a in range(2007, 2027):
    f(f"simda_dengue_semana_{a}.html", f"{S}dengue/grafico-semana?ano={a}")
for a in range(2016, 2027):
    f(f"simda_chikungunya_semana_{a}.html", f"{S}chikungunya/grafico-semana?ano={a}")
f("simda_dengue_circulacao.html", S + "dengue/tabela-circulacao")
f("simda_dengue_sorotipo_2026.html", S + "dengue/tabela-dados-laboratoriais")
f("simda_dengue_diagrama.html", S + "dengue/grafico-diagrama-de-controle")
f("simda_dengue_obitos.html", S + "dengue/grafico-serie-obito")
f("simda_consolidado.html", S + "dengue/tabela-comparativo-de-casos-de-dengue-chinkungunha-zika")
f("imdc_relatorio_2026.pdf", "https://zenodo.org/api/records/24008622/files/Infodengue_Report_2026.pdf/content")
f("sms_plano_contingencia_2026.pdf", "https://ms.dados.sms.fortaleza.ce.gov.br/PlanodeContingenciaArboviroses2026.pdf")
f("funceme_postos.zip", "https://cdn.funceme.br/calendario/postos/postos.zip")
B = "https://www.gov.br/saude/pt-br/centrais-de-conteudo/publicacoes/estudos-e-notas-informativas/2026/nota-informativa-no-"
f("ms_ni_10_2026.pdf", B + "10-2026-cgarb-dedt-svsa-ms.pdf")
f("ms_ni_15_2026.pdf", B + "15-2026-cgarb-dedt-svsa-ms.pdf")
f("fiocruz_projecoes_2027.html", "https://agencia.fiocruz.br/projecoes-de-dengue-para-2027-apontam-cenario-parecido-com-o-de-anos-anteriores")
f("agenciagov_butantan.html", "https://agenciagov.ebc.com.br/noticias/202606/ministerio-da-saude-descontinua-temporariamente-estrategia-atual-de-vacinacao-do-butantan-contra-dengue")
f("openmeteo_era5_fortaleza.json", "https://archive-api.open-meteo.com/v1/archive?latitude=-3.73&longitude=-38.52"
  "&start_date=1979-01-01&end_date=2026-12-26&daily=precipitation_sum,temperature_2m_mean,temperature_2m_max,"
  "temperature_2m_min,relative_humidity_2m_mean&timezone=America/Fortaleza")
f("noaa_oni.txt", "https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt")
f("noaa_enso_discussion.html", "https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso_advisory/ensodisc.shtml")
f("ms_dengue_prevencao.html", "https://www.gov.br/saude/pt-br/assuntos/saude-de-a-a-z/d/dengue")
f("funceme_quadra_2024.html", "http://www.funceme.br/?p=13039")
f("funceme_el_nino_2026.html", "http://www.funceme.br/?p=15023")
f("lowe_2021_resumo.json", "https://doaj.org/api/articles/d2ea395f9ec648febde65cdd1d984491")
f("santos_2024_plosone.xml", "https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0295766&type=manuscript")
f("ghcn_BR028724960.csv.gz", "https://www.ncei.noaa.gov/pub/data/ghcn/daily/by_station/BR028724960.csv.gz")


def baixar(url):
    erro = ""
    for t in range(3):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=30)
            with r:
                if int(r.headers.get("Content-Length") or 0) > LIMITE:
                    return None, r.status, "acima de 50 MB: só registrado"
                b = r.read(LIMITE + 1)
                if len(b) > LIMITE:
                    return None, r.status, "acima de 50 MB: só registrado"
                return b, r.status, ""
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            erro = str(e)
            if getattr(e, "code", 0) in (401, 403, 404):
                break
            time.sleep(2 * 2**t)
    return None, 0, erro


def main():
    run = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    dest = BASE / "raw" / run
    dest.mkdir(parents=True, exist_ok=False)
    hosts = {}
    for n, u in FONTES:
        hosts.setdefault(urlsplit(u).hostname, []).append((n, u))

    def por_host(h):
        out = []
        for n, u in hosts[h]:
            b, st, erro = baixar(u)
            item = {"coleta": run, "arquivo": n, "url": u, "http": st,
                    "coletado_em": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "licenca_ou_termo": LIC.get(h, SEM)}
            if b is not None:
                (dest / n).write_bytes(b)
                item |= {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}
            else:
                item["erro"] = erro
            out.append(item)
            time.sleep(1.2)
        return out

    with ThreadPoolExecutor(len(hosts)) as ex:
        itens = [i for lote in ex.map(por_host, hosts) for i in lote]
    man = BASE / "manifesto_fontes.json"
    m = json.loads(man.read_text("utf-8")) if man.exists() else {"fontes": []}
    m["fontes"] += itens
    m["coleta_atual"] = run
    man.write_text(json.dumps(m, ensure_ascii=False, indent=1), "utf-8")
    falhas = [i for i in itens if "erro" in i]
    print(f"coleta {run}: {len(itens) - len(falhas)} ok, {len(falhas)} falhas")
    for i in falhas:
        print("FALHA", i["arquivo"], i["erro"])
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())

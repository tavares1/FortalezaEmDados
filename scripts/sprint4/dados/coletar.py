# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Baixa os arquivos da frente `dados`. Um acesso por vez: 10 s no portal, 1 s no Fortaleza em Mapas.

uv run scripts/sprint4/dados/coletar.py            # baixa só o que falta
uv run scripts/sprint4/dados/coletar.py --refresh  # baixa tudo de novo
"""
import csv, hashlib, io, json, sys, time, urllib.request
from datetime import datetime, timezone
from pathlib import Path

from avisos import SABADOS, TODOS, URLS

RAIZ = Path(__file__).resolve().parents[3]
DIR = RAIZ / "data/sprint4/dados"
RAW = DIR / "raw"
MANIF = DIR / "manifesto.json"
UA = "Mozilla/5.0 (compatible; pesquisa-dados-abertos)"
LIMITE = 50_000_000
P = "https://dados.fortaleza.ce.gov.br/dataset/"
FM = "https://mapas.fortaleza.ce.gov.br/api/v1/geojson?id="
FM_LIC = "Sem licença padronizada; termo da página da API permite uso com citação da fonte (docs/legal/MATRIZ_LICENCAS_ATRIBUICAO.md)"
CCBY = "cc-by, pelo filtro de licença do catálogo do portal (a página do conjunto não mostra)"
GFDL = "gfdl, conforme docs/legal/FONTES_SPRINT3.md"

ARQS = [  # id, url, arquivo, licença
    ("copdc_2025", P + "de0b5257-3163-4176-acf8-27bde37b934c/resource/7543af75-a5c7-40c4-a5a4-35098ea05601/download/ocorrencias_defesa_civil_2025_dados_abertos.csv", "copdc_2025.csv", CCBY),
    ("limpezas_2025", P + "538d65ef-8750-4f11-85cb-892c20b5748c/resource/4fe76cf8-162e-4aee-a23e-834416899c3f/download/intervencoes_recursos_hidricos_fortaleza_2025.csv", "limpezas_2025_sem_nomes.csv", CCBY),
    ("xiringadores", P + "a2238b7b-b95a-4168-a556-9a4e767f088b/resource/07234eda-3062-4563-b09f-61882a04f45c/download/xiringadores.geojson", "xiringadores.geojson", "Não informada no catálogo do portal"),
    ("limpeza_lagoas_2020_2021", P + "28fdc12f-a288-4350-bc4d-9fac21e0cb10/resource/2e23d048-dabf-4620-8808-c337add22bc0/download/limpeza-publica-limpeza-de-lagoas.geojson", "limpeza_lagoas_2020_2021.geojson", "Não informada (docs/legal/FONTES_SPRINT3.md)"),
    ("canais_portal", P + "277f1c08-712b-41df-88ad-9d9d8d1a353b/resource/ede6bd64-d950-4457-8a9a-62fd15ab5ab7/download/meio-ambiente-canais.geojson", "canais_portal.geojson", CCBY),
    ("drenagem_2024", P + "576caf4e-3e39-46df-97e3-80f4aa3f5bfc/resource/590f7cb2-072c-44ac-8a54-82a45e11a45b/download/rede_drenagem_fortaleza_2024.kml", "drenagem_2024.kml", GFDL),
    ("drenagem_antiga", P + "576caf4e-3e39-46df-97e3-80f4aa3f5bfc/resource/715985de-0f09-49ec-8a09-791d3a166691/download/drenagem_for.kmz", "drenagem_antiga.kmz", GFDL),
    ("recursos_hidricos_kml", P + "538d65ef-8750-4f11-85cb-892c20b5748c/resource/d20d7df6-28dd-42b1-a3b5-29dc07d92300/download/rh_fortaleza_2025.kml", "recursos_hidricos_2025.kml", CCBY),
] + [(f"fm_{n}", FM + str(i), f"fm_{n}.geojson", FM_LIC) for n, i in {
    "canais": 92, "lagoas": 93, "limpeza_lagoas": 330, "uaps": 824, "upas": 825, "pracas": 99,
    "ciclovias": 578, "ciclofaixas": 819, "ciclorrotas": 576, "bairros": 21,
    "areninhas": 348, "parques_urbanos": 86, "faixa_de_praia": 89}.items()]


NOTAS = {
    "copdc_2025": "Único ano publicado em 29/12/2026. Total da cidade por mês e tipo; sem bairro",
    "limpezas_2025": "Único ano publicado em 29/12/2026. 75 registros. Colunas de operador e de observações removidas por trazer nomes; original não guardado. Duas marcas sim/não resumem as observações",
    "drenagem_2024": "O nome diz 2024, mas todos os trechos têm ano de referência 2020 (Seinf)",
    "recursos_hidricos_kml": "O nome diz 2025, mas a geometria é de 2016 a 2020. O campo Limpeza_2025 traz só a situação, sem data",
    "xiringadores": "Atualizado em 07/06/2024. Dez pontos no mapa; segundo a imprensa, só oito foram instalados, e saíram em 2024",
    "fm_pracas": "Ano de referência 2019. Contorno das praças, sem horário, sombra ou água",
    "fm_areninhas": "Ano de referência 2021. Pontos, sem horário, sombra ou água",
    "fm_parques_urbanos": "Ano de referência 2023. Contorno legal; não traz o Parque do Cocó, que é estadual",
    "fm_faixa_de_praia": "Ano de referência 2019. Contorno da faixa de praia para gestão, sem horário, sombra ou água",
    "fm_upas": "Traz só 6 UPAs; a Prefeitura cita 12 em 24/12/2026. Não usar como lista completa",
}


def sha(b): return hashlib.sha256(b).hexdigest()


def sem_nomes(b):
    """Tira operador e observações, que citam nomes de trabalhadores. O original não é guardado."""
    lin = list(csv.reader(io.StringIO(b.decode("utf-8-sig"))))
    fora = {i for i, c in enumerate(lin[0]) if "OPERADOR" in c.upper() or "OBSERVA" in c.upper()}
    assert len(fora) == 2, "colunas de operador e observações não encontradas"
    obs = next(i for i in fora if "OBSERVA" in lin[0][i].upper())
    s = io.StringIO(); w = csv.writer(s, lineterminator="\n")
    for n, l in enumerate(lin):
        if l and l[0].strip():
            novo = [v for i, v in enumerate(l) if i not in fora]
            txt = l[obs].upper()
            w.writerow(novo + (["OBS_CITA_AREA_DE_RISCO", "OBS_CITA_PENDENCIA"] if n == 0 else
                               ["RISCO" in txt, any(k in txt for k in ("NÃO FORAM", "FALTA O", "FEZ O QUE PODE"))]))
    return s.getvalue().encode("utf-8")


cabecalho = {
    "frente": "dados",
    "modelos": {"construiu": "claude-opus-5-6", "auditou": "claude-opus-5-6, em outra sessão (reports/auditoria/AUDIT_S4_dados.md)",
                "corrigiu": "claude-opus-5-6, a mesma sessão que construiu",
                "refez_os_avisos": "claude-opus-5-6, em outra sessão, em 30/12/2026",
                "auditou_rodada_2": "Gemini (reports/auditoria/AUDIT_S4_dados_R2.md)"},
    "avisos_de_postos": [{"consulta": "2026-12-30"} | a for a in TODOS],
    "sabados_diferentes": [{"sabado": k, "postos": n, "servico": o, "fonte": URLS[k + "_sabado"]} for k, (n, o) in SABADOS.items()],
    "listas_de_postos": json.loads((RAW / "avisos/listas/registro.json").read_text("utf-8")),
}


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    man = {x["id"]: x for x in json.loads(MANIF.read_text("utf-8"))["coletas"]} if MANIF.exists() else {}
    ultimo = {}
    for id_, url, nome, lic in ARQS:
        dest = RAW / nome
        if dest.exists() and id_ in man and "--refresh" not in sys.argv:
            man[id_]["licenca"] = lic
            if id_ in NOTAS: man[id_]["nota"] = NOTAS[id_]
            continue
        host = url.split("/")[2]; pausa = 10 if host.startswith("dados.") else 1
        time.sleep(max(0, ultimo.get(host, 0) + pausa - time.time()))
        reg = {"id": id_, "url": url, "coletado_em_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "licenca": lic}
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=100) as r:
                tam = int(r.headers.get("Content-Length") or 0)
                reg |= {"http_status": r.status, "last_modified": r.headers.get("Last-Modified")}
                if tam > LIMITE:
                    reg |= {"bytes": tam, "arquivo": None, "nota": "Acima de 50 MB: só registrado"}; b = None
                else:
                    b = r.read()
            if b is not None:
                reg |= {"bytes": len(b), "sha256": sha(b)}
                if id_ == "limpezas_2025":
                    b = sem_nomes(b)
                    reg["sha256_guardado"] = sha(b)
                dest.write_bytes(b); reg["arquivo"] = "raw/" + nome
        except Exception as e:  # registra a falha e segue
            reg |= {"erro": f"{type(e).__name__}: {e}"[:200], "arquivo": None}
        if id_ in NOTAS: reg.setdefault("nota", NOTAS[id_])
        ultimo[host] = time.time(); man[id_] = reg
        MANIF.write_text(json.dumps(cabecalho | {"coletas": list(man.values())}, ensure_ascii=False, indent=1), "utf-8")
        print(id_, reg.get("http_status"), reg.get("bytes"), reg.get("erro", ""), flush=True)
    MANIF.write_text(json.dumps(cabecalho | {"coletas": list(man.values())}, ensure_ascii=False, indent=1), "utf-8")


main()

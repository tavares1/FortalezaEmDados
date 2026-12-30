# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Baixa as fontes da frente gasto para data/sprint4/gasto/raw/ e grava o manifesto.

Sites diferentes em paralelo; em cada site, um acesso por vez, 1,2 s entre eles, até 3 tentativas.
Uso: uv run scripts/sprint4/gasto/coletar.py [--de-novo]
"""
import concurrent.futures as cf
import datetime as dt
import hashlib
import json
import pathlib
import sys
import time
import urllib.error
import urllib.request

BASE = pathlib.Path(__file__).resolve().parents[3] / "data/sprint4/gasto"
RAW = BASE / "raw"
TCE = "https://api-dados-abertos.tce.ce.gov.br/sim/obras_municipais_servicos_engenharia"
DN = "https://diariodonordeste.verdesmares.com.br/ceara/"
OP = "https://mais.opovo.com.br/"
EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/"
IMPRENSA = "imprensa: direitos reservados; só citação curta"

FONTES = [
    # (id, arquivo, endereço, licença)
    *[(f"obras_{a}", f"obras_{a}.json",
       f"{TCE}?codigo_municipio=057&exercicio_orcamento={a}00&data_inicio=20100101&data_fim=20261231&$count=1000",
       "não localizada na documentação da API") for a in range(2019, 2027)],
    ("canais", "canais.html", "https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/recursos-hidricos", "não confirmada"),
    ("canais_promessa", "canais_promessa.html",
     "https://www.fortaleza.ce.gov.br/noticias/prefeitura-de-fortaleza-comeca-2026-reforcando-o-trabalho-preventivo-de-limpeza-de-lagoas-e-canais",
     "não confirmada"),
    ("banco_mundial", "banco_mundial.pdf",
     "https://documents.worldbank.org/curated/en/099071026170533864/pdf/BOSIB-e1876fc8-071e-4239-8063-5a0167d46490.pdf",
     "não confirmada (documento público do Banco Mundial)"),
    ("bueiros", "bueiros.xml", EPMC + "PMC5505146/fullTextXML", "CC BY 4.0"),
    ("ahmedabad", "ahmedabad.xml", EPMC + "PMC6236972/fullTextXML", "CC BY 4.0"),
    ("montreal", "montreal.xml", EPMC + "PMC5089885/fullTextXML", "domínio público (indicado no artigo)"),
    ("heraclito_promessa", "heraclito_promessa.html",
     DN + "obra-da-heraclito-graca-sera-entregue-ate-30-de-abril-mas-nao-vai-acabar-com-alagamentos-diz-evandro-1.3613775", IMPRENSA),
    ("heraclito_entrega", "heraclito_entrega.html",
     DN + "avenida-heraclito-graca-e-liberada-para-transito-apos-obras-de-drenagem-e-requalificacao-1.3645547", IMPRENSA),
    ("decreto", "decreto.html",
     DN + "fortaleza-cria-plano-com-rotas-de-fuga-abrigos-e-possivel-suspensao-de-aulas-devido-ao-el-nino-1.3808270", IMPRENSA),
    ("salas_promessa", "salas_promessa.html",
     DN + "todas-as-salas-de-aula-da-rede-publica-de-fortaleza-terao-ar-condicionado-ate-2028-promete-evandro-1.3612001", IMPRENSA),
    ("heraclito_2026", "heraclito_2026.html",
     OP + "reportagens-especiais/pajeu-redivivo/2026/03/18/pajeu-e-alagamentos-na-heraclito-graca-o-que-mudou.html", IMPRENSA),
    ("salas_situacao", "salas_situacao.html",
     OP + "jornal/cidades/2026/12/10/fortaleza-antecipa-fim-do-calendario-da-educacao-infantil-para-obras-de-climatizacao.html", IMPRENSA),
    ("protocolo", "protocolo.html",
     OP + "colunistas/vertical/2026/12/09/prefeitura-inicia-elaboracao-de-novo-protocolo-de-calor-extremo-em-fortaleza.html", IMPRENSA),
    ("estacoes_promessa", "estacoes_promessa.html",
     OP + "jornal/cidades/2026/11/09/plano-de-enfrentamento-ao-el-nino-tera-avisos-por-mensagens-e-hidratacao-em-hospitais.html", IMPRENSA),
    ("estacoes_situacao", "estacoes_situacao.html",
     OP + "jornal/farol/2026/11/22/fortaleza-passa-de-11-para-20-estacoes-de-monitoramento-meteorologico.html", IMPRENSA),
    ("palmeiras", "palmeiras.html",
     "https://ointrigante.com.br/prefeito-sarto-entrega-1a-etapa-do-proinfra-no-palmeiras-com-urbanizacao-de-sete-ruas-e-nova-areninha/", IMPRENSA),
    ("ancuri", "ancuri.html", "https://www.portalin.com.br/in-connection/sarto-entrega-obras-de-urbanizacao-no-bairro-ancuri/", IMPRENSA),
    ("heraclito_buraco", "heraclito_buraco.html",
     OP + "jornal/cidades/2026/05/19/buraco-se-abre-na-heraclito-graca-durante-chuvas-do-fim-de-semana-em-fortaleza.html", IMPRENSA),
    ("canais_imprensa", "canais_imprensa.html",
     "https://gcmais.com.br/noticias/2026/11/04/fortaleza-retira-58-mil-toneladas-de-lixo-de-canais-e-lagoas-em-2026", IMPRENSA),
]
MODELOS = {"construiu": "claude-opus-5-6 (effort low)", "corrigiu": "claude-opus-5-6 (effort medium)"}


def baixar(fonte):
    ident, nome, url, licenca = fonte
    destino = RAW / nome
    for tentativa in range(3):
        try:
            pedido = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(pedido, timeout=40) as r:
                corpo, status = r.read(), r.status
            destino.write_bytes(corpo)
            return dict(id=ident, url=url, arquivo=f"raw/{nome}", http_status=status, bytes=len(corpo),
                        sha256=hashlib.sha256(corpo).hexdigest(), licenca=licenca,
                        coletado_em_utc=dt.datetime.now(dt.UTC).isoformat(timespec="seconds"))
        except (urllib.error.URLError, TimeoutError) as erro:
            falha = str(erro)
            time.sleep(2)
    return dict(id=ident, url=url, erro=falha)


def por_site(lista):
    saida = []
    for f in lista:
        saida.append(baixar(f))
        time.sleep(1.2)
    return saida


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    manifesto = BASE / "manifesto.json"
    antes = {c["id"]: c for c in json.loads(manifesto.read_text("utf8"))["coletas"]} if manifesto.exists() else {}
    if "--de-novo" in sys.argv:
        antes = {}
    faltam = [f for f in FONTES if "sha256" not in antes.get(f[0], {}) or not (RAW / f[1]).exists()]
    sites = {}
    for f in faltam:
        sites.setdefault(f[2].split("/")[2], []).append(f)
    with cf.ThreadPoolExecutor(8) as ex:
        for grupo in ex.map(por_site, sites.values()):
            antes.update({c["id"]: c for c in grupo})
    ordem = [antes[f[0]] for f in FONTES]
    manifesto.write_text(json.dumps({"modelos": MODELOS, "coletas": ordem}, ensure_ascii=False, indent=1) + "\n", "utf8")
    erros = [c for c in ordem if "erro" in c]
    print(f"{len(ordem) - len(erros)} de {len(ordem)} fontes guardadas")
    for c in erros:
        print("FALHOU", c["id"], c["erro"])


if __name__ == "__main__":
    main()

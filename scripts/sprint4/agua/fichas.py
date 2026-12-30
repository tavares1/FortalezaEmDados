# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Gera fichas.json, a conferência de cadastro e a cronologia dos pontos de água. Todo número vem dos CSVs.
Rode depois de montar_refugios.py e praias.py. Uso: uv run scripts/sprint4/agua/fichas.py"""
import csv
import json
import math
from itertools import combinations
from pathlib import Path

DIR = Path(__file__).resolve().parents[3] / "data/sprint4/agua"
D = "data/sprint4/agua/"
CONSULTA = "2026-12-29"
NUM = {2: "dois", 3: "três", 4: "quatro"}


def ler(n):
    with (DIR / n).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def gravar(n, campos, linhas):
    with (DIR / n).open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(campos)
        w.writerows(linhas)


OP, DN = "https://www.opovo.com.br/", "https://diariodonordeste.verdesmares.com.br/"
CUCA = "https://www.fortaleza.ce.gov.br/noticias/prefeitura-de-fortaleza-oferta-quase-7-mil-vagas-gratuitas-para-cursos-e-atividades-da-rede-cuca-em-agosto"
CONF = [
    ("Biblioteca Pública Estadual (Bece)", "igual", "site oficial", "https://bece.cultura.ce.gov.br/"),
    ("Hub Cultural Porto Dragão", "igual", "site oficial", "https://hubportodragao.cultura.ce.gov.br/"),
    ("Estação das Artes", "igual", "site oficial", "https://www.institutomirante.org/estacao-das-artes/"),
    ("Pinacoteca do Ceará", "igual", "site oficial", "https://pinacotecadoceara.org.br/"),
    ("Museu da Imagem e do Som", "igual", "site oficial", "https://mis-ce.org.br/"),
    ("Museu de Arte da UFC", "igual", "site oficial", "https://mauc.ufc.br/pt/"),
    ("Memorial do Ministério Público", "igual", "site oficial", "https://memorial.mpce.mp.br/"),
    ("Centro Cultural Bom Jardim", "sem horário no cadastro", "site oficial", "https://ccbj.org.br/sobre-nos/contato/"),
    ("Centro Dragão do Mar", "sem horário no cadastro", "site oficial", "https://dragaodomar.org.br/funcionamento/"),
    ("Porto Iracema das Artes", "sem horário no cadastro", "site oficial", "https://portoiracemadasartes.org.br/expediente/"),
] + [(f"Cuca {u}", "comparação não segura", "aviso da Prefeitura, que trata do atendimento", CUCA) for u in ("Barra", "Mondubim", "Jangurussu", "José Walter", "Pici")] + [
    ("Biblioteca Dolor Barreira", "cadastro diz aberto, está fechado", "O POVO, com aviso oficial", OP + "vidaearte/2026/12/07/obra-da-biblioteca-dolor-barreira-comeca-no-1-semestre-de-2027.html"),
    ("Museu do Ceará", "cadastro diz aberto, está fechado", "O POVO, com nota oficial", OP + "vidaearte/2026/12/10/com-obra-finalizada-museu-do-ceara-aguarda-previsao-de-retorno.html"),
]
DESERTO = "https://pncp.gov.br/pncp-api/v1/orgaos/07954605000160/compras/2024/569/arquivos/6"
CRONO = [
    ("2023-09", "instalado", "Primeiro ponto de água e névoa, na Beira-Mar", "imprensa: Diário do Nordeste", DN + "ceara/xiringadores-sao-removidos-das-ruas-de-fortaleza-e-prefeitura-quer-pagar-r-163-milhoes-em-novos-1.3584483"),
    ("2023-09-26", "anunciado", "Prefeito anuncia mais quatro", "imprensa: Portal IN", "https://www.portalin.com.br/in-connection/sarto-anuncia-instalacao-de-quatro-novos-xiringadores-e-plantio-de-arvores-na-malha-cicloviaria/"),
    ("2024-06-07", "mapeado", "Mapa oficial com 10 pontos no portal da Prefeitura", "documento oficial", "https://dados.fortaleza.ce.gov.br/dataset/xiringadores"),
    ("2024-08-23", "licitado", "Credenciamento 010/2024, para 150 estações", "documento oficial", "https://pncp.gov.br/app/editais/07954605000160/2024/569"),
    ("2024-11-19", "retirado", "Os oito pontos do piloto já tinham sido retirados", "imprensa: O POVO, com nota oficial", OP + "noticias/fortaleza/2024/11/19/prefeitura-diz-que-xiringados-foram-retirados-para-nova-licitacao-avaliada-em-rs-16-milhoes.html"),
    ("2024-12-26", "sem interessados", "Credenciamento declarado deserto: nenhuma empresa se inscreveu", "documento oficial", DESERTO),
    ("2026-12-07", "anunciado", "Prefeito promete bebedouros a partir da segunda quinzena de janeiro de 2027", "imprensa: O POVO", "https://mais.opovo.com.br/jornal/cidades/2026/12/07/fortaleza-tera-corredores-verdes-em-quatro-avenidas-em-2027-veja-quais.html"),
    ("2026-12-15", "sugerido", "Câmara aprova indicação de bebedouros públicos, sem força de lei", "imprensa: O POVO", OP + "noticias/politica/2026/12/16/pe-julio-lancellotti-pede-e-fortaleza-aprova-bebedouros-publicos.html"),
]


def main():
    gravar("conferencia_cadastro.csv", ["lugar", "resultado", "conferido_em", "url"], CONF)
    gravar("pontos_agua_cronologia.csv", ["data", "passo", "o_que_houve", "tipo_de_fonte", "url"], CRONO)
    R = [r for r in ler("refugios.csv") if r["entra_na_conta"] == "sim"]
    T = {(t["grupo"], t["momento"]): {k: int(v) for k, v in t.items() if v.isdigit()} for t in ler("refugios_por_horario.csv")}
    L, C, P = "lugares sem postos", "só os cobertos, sem postos nem terminais", "postos de saúde"
    ab = lambda m, g=L: T[g, m]["minimo_aberto"]
    mx = lambda m, g=L: T[g, m]["maximo_aberto"]
    n = T[L, "ter_15h"]["total"]
    dom = [r for r in R if r["dom_15h"] == "aberto" and r["coberto"] == "sim"]
    km = max(math.hypot((float(a["lon"]) - float(b["lon"])) * 111.2 * math.cos(math.radians(3.75)), (float(a["lat"]) - float(b["lat"])) * 111.2) for a, b in combinations(dom, 2))
    S, TR = ler("praias_semanas.csv"), ler("praias_trechos.csv")
    parques20 = sum(r["ter_20h"] == "aberto" and r["tipo"].startswith("parque") for r in R)
    priv = [r["nome"] for r in ler("refugios.csv") if r["tipo"] == "museu privado gratuito" and r["dom_15h"] == "aberto"]
    sempre = [t["trecho"] for t in TR if t["semanas_proprio"] == t["semanas_lidas"]]
    nunca = [t["trecho"] for t in TR if t["semanas_proprio"] == "0"]
    mai = [int(s["proprios"]) for s in S if "2026-05" in s["semana_ate"]]
    dez = [int(s["proprios"]) for s in S if s["semana_ate"] >= "2026-11-15"]
    conf = lambda s: sum(c[1].startswith(s) for c in CONF)
    postos26 = lambda s: sum(r["aberto_2026_12_26_15h"] == s and r["tipo"] == "posto de saúde" for r in R)
    jesus = next(t["semanas_lidas"] for t in TR if "Bom Jesus" in t["trecho"])
    dia = lambda s: f"{s[8:]}/{s[5:7]}"
    reg = "Horário publicado, não visita ao local. Aberto não quer dizer fresco: só a Pinacoteca tem climatização confirmada."
    F = [
        dict(id="S4-AGUA-01", frase=f"Numa terça às 15h, {ab('ter_15h')} de {n} lugares públicos e gratuitos da nossa lista abrem, pelo horário publicado. Às 20h, são {ab('ter_20h')}, {NUM[parques20]} deles parques. No domingo às 15h, {ab('dom_15h')}. Se todos os de horário incerto também abrissem, seriam {mx('ter_15h')}, {mx('ter_20h')} e {mx('dom_15h')}.",
             valor=ab("dom_15h"), unidade=f"lugares abertos, de {n}", periodo="horário regular, consultado em 29 e 30/12/2026", tipo="CALCULADO",
             forca="Moderada: a terça às 15h fica na frente mesmo no pior caso; a noite e o domingo têm faixas largas e podem empatar entre si.",
             limite=f"{reg} A lista não é completa: praças, parques sem horário publicado, bibliotecas comunitárias e museus privados ficaram fora. No Dragão do Mar, a terça só tem o complexo aberto: museus e biblioteca não abrem. Os 134 postos de saúde são contados à parte: fecham às 19h em dia útil e abrem em rodízio no domingo.",
             fonte_nome="Sites oficiais dos equipamentos, Mapa Cultural do Ceará, Fortaleza em Mapas e Prefeitura", fonte_url="https://mapacultural.secult.ce.gov.br/", ressalva_curta="Horário publicado; aberto não quer dizer fresco", dados=D + "refugios_por_horario.csv"),
        dict(id="S4-AGUA-02", frase=f"No domingo às 15h, {len(dom)} lugares públicos e cobertos da nossa lista têm abertura confirmada. Todos ficam a menos de {math.ceil(km)} km uns dos outros, entre o Centro, a Praia de Iracema e o Meireles. Fora dali, a lista tem parques abertos. Há também museus privados gratuitos, como o da Fotografia, na Varjota.",
             valor=len(dom), unidade="lugares públicos e cobertos abertos", periodo="horário regular, consultado em 29 e 30/12/2026", tipo="CALCULADO",
             forca="Moderada: vale para os horários confirmados.",
             limite=f"Só entram na conta lugares públicos, com os dois centros culturais de bancos públicos. {NUM[len(priv)].capitalize()} museus privados gratuitos também abrem no domingo às 15h: {' e '.join(priv)}. Os Cucas da Barra e do Jangurussu aparecem abertos no domingo em um cadastro e fechados em outro. Se abrirem, a concentração diminui. Terminais têm horário não informado.",
             fonte_nome="Sites oficiais e Mapa Cultural do Ceará", fonte_url="https://mapacultural.secult.ce.gov.br/", ressalva_curta="Dois Cucas têm horário de domingo contraditório", dados=D + "refugios.csv"),
        dict(id="S4-AGUA-03", frase=f"Conferimos {len(CONF)} lugares. Em {conf('igual')}, o cadastro batia com o site oficial; {conf('sem')} não tinham horário; nos {conf('comp')} Cucas, a comparação não é segura. {NUM[conf('cadastro')].capitalize()} apareciam com horário, mas estavam fechados, segundo a imprensa: a Biblioteca Dolor Barreira, à espera de reforma, e o Museu do Ceará, com obra concluída e reabertura sem data.",
             valor=conf('igual'), unidade=f"lugares com horário igual, de {len(CONF)}", periodo="consulta em 29/12/2026", tipo="OBSERVADO", forca="Moderada: 15 conferidos em página oficial; os 2 fechados, segundo a imprensa, com nota oficial.",
             limite="Contexto, não achado principal. Os lugares não foram sorteados: o resultado não vale para o cadastro inteiro. Nos cinco Cucas, a página oficial fala do horário de atendimento, que pode ser menor que o do prédio.",
             fonte_nome="Sites oficiais, Prefeitura e O POVO, comparados com Mapa Cultural e Fortaleza em Mapas", fonte_url="https://mapacultural.secult.ce.gov.br/", ressalva_curta="Contexto: amostra escolhida, não sorteada", dados=D + "conferencia_cadastro.csv"),
        dict(id="S4-AGUA-04", frase=f"Em 26 de dezembro, sábado em que Fortaleza atingiu o nível de emergência por calor na escala do Observatório, segundo a imprensa, a Biblioteca Estadual (9h às 17h) e a Pinacoteca (12h às 20h) anunciaram abertura no horário normal. Dos {T[P, 'ter_15h']['total']} postos de saúde, {postos26('aberto') + postos26('só vacina')} estavam na lista de abertos, {postos26('só vacina')} só para vacinação.",
             valor=2, unidade="lugares com abertura anunciada para o dia", periodo="26/12/2026", tipo="OBSERVADO", forca="Moderada: horários em aviso oficial de cada lugar; não houve visita.",
             limite="Era o horário normal, não resposta ao alerta. É o que foi anunciado: não sabemos se houve mudança no dia nem quantas pessoas usaram. O Museu da Imagem e do Som também anunciou reabertura do casarão nesse dia. O Hub Porto Dragão estava em recesso.",
             fonte_nome="Bece, Pinacoteca do Ceará e Diário do Nordeste", fonte_url="https://bece.cultura.ce.gov.br/bece-tera-horario-de-funcionamento-especial-em-dezembro/", ressalva_curta="Era o horário normal, não uma resposta ao alerta", dados=D + "refugios.csv"),
        dict(id="S4-AGUA-05", frase=f"Em {len(S)} semanas de 2026 com lista de trechos publicada em jornal, só {NUM[len(sempre)]} trechos estiveram sempre próprios para banho: o Aterrinho, em Iracema, e a rua José Vilar, no Meireles. {NUM[len(nunca)].capitalize()} nunca estiveram: {NUM[sum('Mucuripe' in t for t in nunca)]} no Mucuripe e a foz do Rio Ceará.",
             valor=len(sempre), unidade="trechos sempre próprios, de 33", periodo=f"{len(S)} semanas entre {dia(S[0]['semana_ate'])} e {dia(S[-1]['semana_ate'])}/2026", tipo="CALCULADO", forca="Moderada: em duas semanas com dois jornais, as listas coincidem em todos os trechos.",
             limite=f"Boletins da Semace reproduzidos por jornais; o site oficial bloqueia acesso automático. Não achamos lista completa em março, julho, setembro e outubro. Nem toda lista traz os 33 trechos: a rua Bom Jesus aparece em {jesus} semanas. No começo de abril, o jornal anuncia 16 trechos próprios e lista 15: usamos a lista. O passado não autoriza banho hoje: vale o boletim da semana.",
             fonte_nome="Semace, segundo Blog do Eliomar, O Estado CE e iBand CE", fonte_url=S[-1]["url"], ressalva_curta="Série com falhas; antes do banho, veja o boletim da semana", dados=D + "praias_trechos.csv"),
        dict(id="S4-AGUA-06", frase=f"Em 2026, a praia mudou muito ao longo do ano. Nos boletins de maio, de {min(mai)} a {max(mai)} trechos estavam próprios para banho. De meados de novembro ao fim de dezembro, foram de {min(dez)} a {max(dez)}, dos 33 monitorados.",
             valor=max(dez), unidade="trechos próprios (máximo do fim do ano)", periodo="maio e 15/11 a 27/12/2026", tipo="CALCULADO", forca="Moderada: cinco boletins em maio e seis no fim do ano.",
             limite="Notícias associam a piora às chuvas; não medimos a chuva aqui. É um ano só. Este dado contraria em parte a frase central: no auge do calor, a praia estava mais liberada.",
             fonte_nome="Semace, segundo Blog do Eliomar, O Estado CE e iBand CE", fonte_url=S[-1]["url"], ressalva_curta="Um ano só, com semanas sem boletim", dados=D + "praias_semanas.csv"),
        dict(id="S4-AGUA-07", frase="A Prefeitura abriu em 2024 um edital para 150 pontos de água e névoa. Nenhuma empresa se inscreveu, diz o aviso oficial de 26 de dezembro daquele ano. Os do piloto já tinham saído das ruas, segundo a imprensa. Bebedouros foram prometidos para janeiro de 2027.",
             valor=150, unidade="pontos previstos no edital sem interessados", periodo="ago a dez/2024", tipo="OBSERVADO", forca="Forte para o edital (documento oficial); moderada para retirada e nova promessa (imprensa).",
             limite="Não achamos registro de outro ponto instalado depois, o que não prova que não exista. O edital previa custo da empresa, não da Prefeitura. A imprensa fala em oito totens; o mapa oficial tem dez pontos.",
             fonte_nome="Portal Nacional de Contratações Públicas, Credenciamento 010/2024; O POVO", fonte_url=DESERTO, ressalva_curta="Não achamos novos pontos; isso não prova que não existam", dados=D + "pontos_agua_cronologia.csv"),
    ]
    base = dict(capitulo=2, lugar="Fortaleza", consulta=CONSULTA, licenca="Não confirmada; usamos só fatos, com citação da fonte")
    ordem = ["id", "capitulo", "frase", "valor", "unidade", "periodo", "lugar", "tipo", "forca", "limite", "fonte_nome", "fonte_url", "consulta", "licenca", "ressalva_curta", "dados"]
    F = [{k: (base | f)[k] for k in ordem} for f in F]
    assert len(sempre) == 2 and len(nunca) == 3 and "Barra do Ceará, foz do Rio Ceará" in nunca, (sempre, nunca)
    assert ab("dom_15h", C) == len(dom) and ab("ter_20h", P) == 0 and "Museu da Fotografia Fortaleza" in priv
    (DIR / "fichas.json").write_text(json.dumps(F, ensure_ascii=False, indent=1), "utf-8")
    for f in F:
        print(f["id"], f["frase"])
    print(sempre, nunca, round(km, 2))


if __name__ == "__main__":
    main()

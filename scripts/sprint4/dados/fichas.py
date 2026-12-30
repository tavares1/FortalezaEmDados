# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Escreve fichas.json a partir de resumo.json. Nenhum número é digitado aqui."""
import json
from pathlib import Path
from avisos import AVISOS, GENERICO, SABADOS, TODOS, URLS

DIR = Path(__file__).resolve().parents[3] / "data/sprint4/dados"
R = json.loads((DIR / "resumo.json").read_text("utf-8"))
X = json.loads((DIR / "resumo_refugios.json").read_text("utf-8"))
D = X["cobertura"]["dom_15h_1000"]
G, C, P, S = R["agua"], R["ciclovias"], R["postos"], R["fim_de_semana"]
A, OITO, SEMBM = (G[k + "_1000"] for k in ("pontos_de_agua_2024", "oito_confirmados_pela_imprensa", "sem_os_dois_da_beira_mar"))
U, U500 = P["dia_util_1000"], P["dia_util_500"]
n0 = lambda x: f"{x:.0f}"
RETA = "Distância em linha reta, do centro do hexágono ao ponto: o caminho a pé é maior. População de 2022."
IBGE = " IBGE, Censo 2022: licença PENDENTE_VERIFICACAO."
PORTAL = "Xiringadores: não informada no catálogo do portal." + IBGE
FMLIC = "Fortaleza em Mapas: uso com citação da fonte, conforme a página da API; licença não padronizada." + IBGE
OUT = next(x for x in AVISOS if x["sabado"] == "10-24")
MUT = [v[0] for k, v in SABADOS.items() if k not in ("01-10", "03-28")]
AGENDADOS = [S["sabados_com_nomes"][k]["total"] for k in ("02-28", "08-22")]
AGUA = "Frente água (refugios.csv, consulta em 29/12/2026): sites oficiais, Mapa Cultural do Ceará e Prefeitura; Prefeitura de Fortaleza, Fortaleza em Mapas; IBGE, Censo 2022"
AGUALIC = "Horários: só os fatos foram usados. Parte das coordenadas: OpenStreetMap, ODbL. " + FMLIC
ANDA = "Distância em linha reta, do centro do hexágono ao ponto: o caminho a pé é maior. População de 2022. "


def fx(k, col="total", un="%"):
    """Faixa do confirmado ao possível, já arredondada; um número só quando os dois coincidem."""
    a, b = (n0(X["cobertura"][k][m][col]) for m in ("min", "max"))
    if a == b: return f"{a}{un}"
    return f"menos de 1{un} a {b}{un}" if a == "0" else f"{a}{un} a {b}{un}"


def ficha(id_, cap, frase, valor, un, per, tipo, forca, limite, fonte, url, lic, curta, dados, **mais):
    return dict(id=f"S4-DADOS-{id_:02d}", capitulo=cap, frase=frase, valor=valor, unidade=un, periodo=per, lugar="Fortaleza",
                tipo=tipo, forca=forca, limite=limite, fonte_nome=fonte, fonte_url=url, consulta="2026-12-29", licenca=lic,
                ressalva_curta=curta, dados=f"data/sprint4/dados/{dados}") | mais


# A ficha 02 (ciclovias) foi retirada na auditoria; o número não é reaproveitado.
fichas = [
    ficha(1, 2, f"Um mapa da Prefeitura de 2024 marcava dez pontos de água na rua. Nos lugares de maior renda, {n0(A['renda_5_maior'])}% dos moradores estavam a até 1 km de um deles. Nos de menor renda, {n0(A['renda_1_menor'])}%.",
          A["renda_5_maior"], "% dos moradores dos lugares de maior renda", "mapa publicado em jun/2024", "CALCULADO",
          "Moderada: a diferença aparece em 500 m, 800 m e 1 km, mas são poucos pontos.",
          RETA + f" Segundo a imprensa, só oito pontos foram instalados, e todos saíram em 2024. Só com esses oito, são {n0(OITO['renda_5_maior'])}% na maior renda e {n0(OITO['renda_1_menor'])}% na menor. Sem os dois pontos da Beira-Mar, a maior renda cai para {n0(SEMBM['renda_5_maior'])}%. "
          "Os pontos foram instalados perto de ciclovias. Em sorteios nessa rede, a diferença média foi menor que a do mapa, mas o acaso não pode ser descartado. Não prova intenção de excluir.",
          "Prefeitura de Fortaleza, Dados Abertos (Xiringadores); IBGE, Censo 2022", "https://dados.fortaleza.ce.gov.br/dataset/xiringadores", PORTAL,
          "Segundo a imprensa, só oito foram instalados, e saíram em 2024", "pontos_agua_por_renda.csv"),
    ficha(3, 5, f"Em dia de semana, o posto de saúde está perto: {n0(U['total'])}% dos moradores têm um a até 1 km. Nos lugares de menor renda, são {n0(U['renda_1_menor'])}%. Nos de maior renda, {n0(U['renda_5_maior'])}%.",
          U["total"], "% dos moradores", "postos de 2026, população de 2022", "CALCULADO",
          "Forte para a distância: medir de cada endereço dá quase o mesmo.",
          RETA + f" A até 500 m, a cobertura cai para {n0(U500['total'])}%. Perto não quer dizer com vaga, médico ou sala fresca. A página oficial informa das 7h às 19h; que isso vale de segunda a sexta está em notícia da Prefeitura de 2019.",
          "Prefeitura de Fortaleza, Fortaleza em Mapas (UAPS) e Canal Saúde; IBGE, Censo 2022", "https://mapas.fortaleza.ce.gov.br/api/v1/geojson?id=824", FMLIC,
          "Distância em linha reta; perto não garante atendimento", "postos_por_renda.csv"),
    ficha(4, 5, f"No domingo, a Prefeitura anuncia poucos postos. Em {S['avisos_achados']} dos {S['domingos_do_ano']} domingos de 2026, achamos aviso com atendimento clínico: de {S['postos_min']} a {S['postos_max']} dos {S['total_postos']} postos. Nos {S['domingos']} com os nomes, entre {n0(S['cobertura_min'])}% e {n0(S['cobertura_max'])}% dos moradores tinham um deles a até 1 km; o valor do meio é {n0(S['cobertura_mediana'])}%. O Carnaval fica à parte: só vacina e farmácia, em dois postos. Em dia de semana, com todos os postos, são {n0(U['total'])}%.",
          S["cobertura_max"], "% dos moradores, no melhor dos domingos com nomes", f"{S['domingos']} domingos, de 22/2 a 27/12/2026", "CALCULADO",
          "Forte para o que foi anunciado: são quase todos os domingos do ano. Não prova que o posto abriu.",
          f"Fica fora da conta o posto que só tinha vacina, só farmácia ou os dois. É o caso do Carnaval: dois postos, com {n0(S['carnaval']['cobertura'])}% dos moradores a até 1 km. Isso não quer dizer cidade sem atendimento: as UPAs seguiram abertas. "
          f"Em {len(GENERICO)} dos {S['domingos']} domingos, o aviso promete atendimento ou serviços de saúde, sem citar consulta; sem eles, a faixa não muda, e o valor do meio segue em {n0(S['sem_avisos_genericos']['cobertura_mediana'])}%. "
          f"Vale para o domingo, não para todo sábado: em {len(MUT)} sábados houve mutirão em {min(MUT)} a {max(MUT)} postos, quase tudo com hora marcada. Em 26/9 e 17/10, eles também entregavam remédios. Nos dois mutirões com nomes, pelo menos {n0(min(AGENDADOS))}% e {n0(max(AGENDADOS))}% dos moradores tinham um posto a até 1 km, para quem tinha hora. "
          + RETA + f" Não é média do ano. Em {S['domingos_sem_aviso']} domingos não achamos aviso, o que não quer dizer posto fechado. O aviso de 2 e 3/5 não traz os nomes: entra só na contagem de postos. O POVO não foi lido por script, porque o site veda robôs. Anunciado não é conferido na porta. Não conta as UPAs, que abrem 24 horas para urgência.",
          "Prefeitura de Fortaleza, avisos de fevereiro a dezembro de 2026, e Fortaleza em Mapas (UAPS); IBGE, Censo 2022",
          OUT["fonte"], FMLIC + " Notícias: só os fatos foram usados.", "Domingos anunciados, não conferidos; houve sábados de mutirão; UPA abre 24 horas",
          "postos_dia_util_x_fim_de_semana.csv", valor_min=S["cobertura_min"], valor_max=S["cobertura_max"], valor_mediana=S["cobertura_mediana"], valor_comparacao=U["total"],
          tabela_completa="data/sprint4/dados/avisos_fins_de_semana_2026.csv",
          outras_fontes=sorted(({x["fonte"] for x in TODOS} | {u for k, u in URLS.items() if k.endswith("_sabado")}) - {OUT["fonte"]})),
    ficha(5, 2, f"Reunimos {X['lugares_cobertos']} lugares públicos, gratuitos e cobertos, fora os postos de saúde. Numa terça às 15h, {fx('ter_15h_1000')} dos moradores têm um deles aberto a até 1 km. No domingo às 15h, {fx('dom_15h_1000')}. Somando os postos, a terça chega a {fx('ter_15h_com_postos_1000')}.",
          D["min"]["total"], "% dos moradores, no domingo às 15h", "horário regular, consultado em 29/12/2026", "CALCULADO",
          "Moderada: a queda do domingo aparece em 500 m, 1 km e 2 km, mas a lista de lugares não é completa.",
          ANDA + f"O menor número conta só abertura confirmada; o maior soma os lugares sem horário informado ou com fontes que divergem. "
          f"Com parques e terminais, o domingo vai a {fx('dom_15h_lista_borda_1000')}, e a terça, a {fx('ter_15h_lista_borda_1000')}; no maior número, o parque é medido pela borda. "
          f"Posto não é refúgio garantido: pode não ter sala fresca nem lugar para esperar. Com os postos anunciados em {S['domingos']} domingos, o domingo vai a {fx('dom_15h_com_postos_anunciados_1000')}. "
          f"Se todos os {X['lugares_cobertos']} abrissem no domingo, seriam {n0(X['todos_abertos_1000']['total'])}%. Praças ficam fora: {n0(X['ao_ar_livre']['pracas_1000']['total'])}% têm uma a até 1 km, sem garantia de sombra ou água.",
          AGUA, "https://mapas.fortaleza.ce.gov.br/api/v1/geojson?id=824", AGUALIC, "Lista não completa; coberto não quer dizer fresco; praças e parques ficam fora",
          "refugios_por_horario_x_renda.csv", valor_min=D["min"]["total"], valor_max=D["max"]["total"],
          valor_comparacao=X["cobertura"]["ter_15h_1000"]["min"]["total"]),
    ficha(6, 2, f"Cerca de {n0(X['grupo_do_calor'] / 1000)} mil pessoas vivem em lugares de menor renda onde metade ou mais dos moradores não tem árvore na quadra. No domingo às 15h, no máximo {n0(D['max']['grupo_do_calor'])}% delas têm um lugar coberto da nossa lista aberto a até 1 km: de {n0(X['pessoas_domingo']['min'] / 1000)} mil a {n0(X['pessoas_domingo']['max'] / 1000)} mil pessoas.",
          D["max"]["grupo_do_calor"], "% dos moradores desses lugares, no máximo", "horário regular, consultado em 29/12/2026; população de 2022", "CALCULADO",
          "Moderada: a lista de lugares não é completa, e o maior número depende de horários não confirmados.",
          ANDA + f"A faixa vai de {fx('dom_15h_1000', 'grupo_do_calor')}: o menor número conta só abertura confirmada. Menor renda são os dois quintos de baixo, pela renda média do lugar, e não da pessoa. A lista não inclui postos. "
          f"Com parques e terminais, são {fx('dom_15h_lista_borda_1000', 'grupo_do_calor')}; no maior número, o parque é medido pela borda. Na terça às 15h, os cobertos chegam a {fx('ter_15h_1000', 'grupo_do_calor')}. "
          f"A até 2 km, no domingo, são {fx('dom_15h_2000', 'grupo_do_calor')}. Não mede quem passou mal nem quem usa esses lugares.",
          AGUA, "https://mapas.fortaleza.ce.gov.br/api/v1/geojson?id=824", AGUALIC, "Lista não completa; parques ficam fora; não mede quem adoeceu",
          "refugios_por_horario_x_renda.csv", valor_min=D["min"]["grupo_do_calor"], valor_max=D["max"]["grupo_do_calor"]),
]
assert [S["sem_avisos_genericos"][c] for c in ("cobertura_min", "cobertura_max")] == [S["cobertura_min"], S["cobertura_max"]], "o texto diz que a faixa não muda"
for f in fichas:
    assert len(f["ressalva_curta"]) <= 90, f["id"]
(DIR / "fichas.json").write_text(json.dumps(fichas, ensure_ascii=False, indent=1), "utf-8")
for f in fichas: print(f["id"], f["frase"])

# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Monta fichas.json a partir de resultados.json e dos CSVs. Nenhum número é digitado.

Uso: uv run scripts/sprint4/saude/03_fichas.py
"""
import csv, json, math, re
from pathlib import Path

BASE = Path(__file__).resolve().parents[3] / "data/sprint4/saude"
R = json.loads((BASE / "resultados.json").read_text("utf8"))
M = {f["arquivo"]: f for f in json.loads((BASE / "manifesto.json").read_text("utf8"))["fontes"]}
ler = lambda n: list(csv.DictReader(open(BASE / n, encoding="utf8")))


def br(x, casas=1):
    s = f"{x:,.{casas}f}" if casas else f"{x:,.0f}"
    s = s.replace(",", "~").replace(".", ",").replace("~", ".")
    return s[:-2] if s.endswith(",0") else s


def ficha(n, arq, valor, **k):
    f = M[arq]
    return {"id": f"S4-SAUDE-{n:02d}", "capitulo": 5, "valor": valor, "valor_texto": br(valor), "fonte_url": f["url"],
            "consulta": f["consulta"][:10], "sha256": f["sha256"], "licenca": f["licenca"], "profissional_saude": "pendente", **k}


C, L, K = R["calendario"], R["leptospirose"], R["calor"]
T = {(t["intervalo"], t["lugar"]): t for t in ler("leptospirose_tempos.csv")}
at = lambda l, k="mediana_dias": br(float(T["Do primeiro sintoma ao atendimento", l][k]))
serv = next(r for r in ler("diarreia_quem_notifica.csv") if r["ano"] == "2025")
SINAN, SIM = "Ministério da Saúde, SINAN (arquivos públicos do DATASUS)", "Ministério da Saúde, SIM (arquivos públicos do DATASUS)"
SIMDA = "Secretaria Municipal da Saúde de Fortaleza, SIMDA"
v = lambda n: br(C[n]["fev_mai_media"])
TEMPORADA = ("Diarreia", "Dengue", "Chikungunya", "Leptospirose")
assert all(C[n]["fev_mai_media"] > 50 for n in TEMPORADA)   # "mais da metade"
junho = {r["doenca"]: float(r["media_pct"]) for r in ler("calendario.csv") if r["mes"] == "6"}
assert min(junho["Dengue"], junho["Chikungunya"]) > 11      # "seguem altas em junho": bem acima de 1/12 do ano
hosp = int(serv["hospital_municipal"]) + int(serv["hospital_estadual_ou_federal"])
tot = sum(int(x) for k, x in serv.items() if k != "ano")
assert hosp == tot                                          # "todos os registros"
fo, dc = L["fortaleza"], L["demais_capitais"]
antes, agora = L["2015_2019"], L["2020_2024"]
assert agora["fortaleza"]["letalidade"] - agora["brasil"]["letalidade"] < antes["fortaleza"]["letalidade"] - antes["brasil"]["letalidade"]   # "diminuiu"
cap = {r["lugar"]: float(r["letalidade"]) for r in ler("leptospirose_capitais.csv") if r["letalidade"] != "oculto"}
assert all(fo["ic_menor"] <= cap[x] <= fo["ic_maior"] for x in ("Rio de Janeiro", "Belém", "Salvador"))   # "parecida"
assert C["Escorpião"]["anos_retirados"] == [2017]
UFS = "Aracaju, Belém, Cuiabá, João Pessoa, Maceió, Manaus, Natal, Porto Alegre, Recife, Rio de Janeiro, Salvador, São Luís, São Paulo e Teresina"
assert sorted(re.split(", | e ", UFS)) == sorted(r["capital"] for r in ler("calor_mortes_capitais.csv") if r["capital"] != "Fortaleza" and "somadas" not in r["capital"])

F = [
    ficha(1, "diarreia_2025.html", C["Diarreia"]["fev_mai_media"], unidade="% dos registros de diarreia do ano entre fevereiro e maio", periodo="2015 a 2025", lugar="Fortaleza",
          frase=f"Mais da metade dos registros do ano se concentra, em média, de fevereiro a maio: diarreia, {v('Diarreia')}%; dengue, {v('Dengue')}%; "
                f"chikungunya, {v('Chikungunya')}%; leptospirose, {v('Leptospirose')}%. Dengue e chikungunya seguem altas em junho.",
          tipo="CALCULADO", forca=f"Moderada: o padrão se repete na maioria dos {C['Diarreia']['anos']} anos, mas a leptospirose tem poucos casos por ano",
          limite=f"Não prova que a chuva causa os casos nem diz quantos haverá em 2027. É a parte do ano, não o tamanho do problema. Fora desses meses também há casos: em junho estão {br(junho['Dengue'])}% dos registros de dengue e {br(junho['Chikungunya'])}% dos de chikungunya.",
          fonte_nome=SIMDA + "; leptospirose: " + SINAN, ressalva_curta="Mostra a época do ano, não a causa. Há casos o ano todo.", dados="data/sprint4/saude/calendario.csv", liga_com=["CHUVA"]),
    ficha(2, "LEPTBR24.dbc", fo["letalidade"], unidade="mortes por 100 casos confirmados", periodo="2015 a 2024", lugar="Fortaleza (moradores)",
          frase=f"Leptospirose é rara, mas grave: de 2015 a 2024, morreram {fo['mortes']} dos {fo['casos']} moradores com a doença confirmada, cerca de {fo['letalidade']:.0f} em cada 100. "
                f"Nas demais capitais somadas, foram {math.floor(dc['letalidade'])} a {math.ceil(dc['letalidade'])}; Rio, Belém e Salvador têm proporção parecida com a daqui.",
          tipo="CALCULADO", forca=f"Moderada: {fo['mortes']} mortes em {fo['casos']} casos; margem de {br(fo['ic_menor'])} a {br(fo['ic_maior'])}",
          limite=f"Não diz que o atendimento é pior. Casos leves podem não ser achados, o que aumenta a conta. A diferença para o Brasil diminuiu: de 2015 a 2019, "
                 f"{br(antes['fortaleza']['letalidade'])} aqui e {br(antes['brasil']['letalidade'])} no país; de 2020 a 2024, {br(agora['fortaleza']['letalidade'])} e {br(agora['brasil']['letalidade'])}.",
          fonte_nome=SINAN, ressalva_curta="Casos leves podem não ser achados, e isso aumenta a proporção.", dados="data/sprint4/saude/leptospirose_capitais.csv", liga_com=["CHUVA"]),
    ficha(3, "LEPTBR24.dbc", float(T["Do primeiro sintoma ao atendimento", "Fortaleza"]["mediana_dias"]), unidade="dias do primeiro sintoma ao atendimento registrado (mediana)", periodo="2015 a 2024", lugar="Fortaleza (moradores)",
          frase=f"Em metade dos casos confirmados de leptospirose, o atendimento registrado na ficha ocorreu {at('Fortaleza')} dias ou mais depois do primeiro sintoma; "
                f"nas demais capitais, a mediana é {at('Demais capitais somadas')}. Pode não ter sido a primeira busca por ajuda.",
          tipo="CALCULADO", forca=f"Moderada: data preenchida em {at('Fortaleza', 'casos_com_data')} de {at('Fortaleza', 'casos')} casos; a data do sintoma depende da memória",
          limite=f"Não diz que a pessoa demorou: em {br(L['atendimento_no_dia_da_internacao_pct'])}% dos internados com as duas datas, a do atendimento é a da internação. Quem morreu não foi atendido mais tarde (mediana de {at('Fortaleza, quem morreu')} dias).",
          fonte_nome=SINAN, ressalva_curta="A data costuma ser a da internação, não a da primeira busca por ajuda.", dados="data/sprint4/saude/leptospirose_tempos.csv", liga_com=["AGUA", "SOCIAL"]),
    ficha(4, "DOCE2025.dbc", K["fortaleza"][1], unidade="mortes com código de efeito do calor", periodo="2023 a 2025", lugar="Fortaleza (moradores)",
          frase=f"O calor não aparece nos registros de morte: {'nenhuma' if K['fortaleza'][1] == 0 else br(K['fortaleza'][1])} das {br(K['fortaleza'][0], 0)} mortes de moradores tem código de efeito do calor. "
                f"Não é só aqui: em outras {K['capitais'] - 1} capitais juntas, foram {K['outras'][1].replace('<', 'menos de ')} em {br(K['outras'][0], 0)}.",
          tipo="CALCULADO", forca="Forte para dizer que o registro não enxerga; não serve para dizer quantas pessoas morreram",
          limite=f"Não prova que ninguém morreu de calor, nem que Fortaleza registra pior. As outras capitais são as dos estados baixados, não todas: {UFS}.",
          fonte_nome=SIM, ressalva_curta="Zero no registro não quer dizer zero mortes por calor.", dados="data/sprint4/saude/calor_mortes_capitais.csv", liga_com=["CALOR"]),
    ficha(5, "escorpiao_2025.html", C["Escorpião"]["fev_mai_media"], unidade="% dos registros do ano entre fevereiro e maio", periodo="2015 a 2025, sem 2017", lugar="Fortaleza",
          frase=f"Escorpião é cuidado do ano inteiro: de fevereiro a maio estão, em média, {v('Escorpião')}% dos acidentes registrados, quase o mesmo que os 33% esperados se não houvesse época.",
          tipo="CALCULADO", forca=f"Moderada: {br(C['Escorpião']['casos'], 0)} registros em {C['Escorpião']['anos']} anos",
          limite="O ano de 2017 ficou fora da conta porque falta quase todo o mês de setembro. Não diz que a chuva não tem efeito em nenhum lugar ou semana. Quem não procura atendimento não entra.",
          fonte_nome=SIMDA, ressalva_curta="Só conta quem foi atendido e registrado.", dados="data/sprint4/saude/calendario.csv", liga_com=["CHUVA"]),
    ficha(7, "diarreia_servico_2025.html", tot, unidade="registros de diarreia, todos de hospitais", periodo="2025", lugar="Fortaleza", uso="nota de método",
          frase=f"Em 2025, todos os {br(tot, 0)} registros do painel público de diarreia vieram de hospitais. Os postos podem registrar em outro sistema.",
          tipo="CALCULADO", forca="Forte sobre o painel público; não descreve outros sistemas da vigilância",
          limite="Vale para 2025: em outros anos houve registro de posto. Não diz que os postos deixaram de atender. Não use o painel para dizer se a diarreia aumentou.",
          fonte_nome=SIMDA, ressalva_curta="Os postos podem registrar em outro sistema, que não achamos aberto.", dados="data/sprint4/saude/diarreia_quem_notifica.csv", liga_com=["DADOS"]),
]
for f in F:
    assert len(f["ressalva_curta"]) <= 90, f["id"]
(BASE / "fichas.json").write_text(json.dumps(F, ensure_ascii=False, indent=1), encoding="utf8")
for f in F: print(f["id"], "|", f["frase"], "|", f["forca"], "|", f["limite"])

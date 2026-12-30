# /// script
# requires-python = ">=3.11"
# dependencies = ["pypdf==5.1.0"]
# ///
"""Calcula obras.csv, promessas.csv, estudos.csv, acoes.csv e fichas.json a partir de raw/."""
import csv
import datetime as dt
import html
import json
import pathlib
import re

import pypdf

BASE = pathlib.Path(__file__).resolve().parents[3] / "data/sprint4/gasto"
RAW = BASE / "raw"
CHUVA_INI, CHUVA_FIM = dt.date(2027, 2, 1), dt.date(2027, 5, 31)
# Obras de 2026: nome curto e bairro, tirados do texto do cadastro (conferidos por testar.py).
SEM_BAIRRO = "não informado no cadastro"
NOMES = {
    "CE20261809373": ("Entorno do Residencial Santa Mônica", SEM_BAIRRO),
    "CE20261863395": ("Entorno do Residencial Luiz Gonzaga II", SEM_BAIRRO),
    "CE20261865296": ("Entorno do Residencial Guajiru I", SEM_BAIRRO),
    "CE20261880197": ("Comunidades Ana Beatriz, São Francisco, Gereba e Presidente Costa e Silva", "Jangurussu; Barroso; Passaré; José Walter"),
    "CE20261880216": ("Ruas de Vila Velha e Quintino Cunha", "Vila Velha; Quintino Cunha"),
    "CE20261879678": ("Ruas de Parque Dois Irmãos e Passaré", "Parque Dois Irmãos; Passaré"),
    "CE20261893109": ("Ruas de Planalto Ayrton Senna e José Walter", "Planalto Ayrton Senna; José Walter"),
    "CE20261893097": ("Ruas de Alto da Balança, Praia do Futuro II e Jardim das Oliveiras", "Alto da Balança; Praia do Futuro II; Jardim das Oliveiras"),
    "CE20261898369": ("Ruas do Mondubim", "Mondubim"),  # as lagoas do mesmo contrato são urbanização, não drenagem
    "CE20261948108": ("Avenida Parsifal Barroso", "José Walter"),
}


def texto(nome):
    t = (RAW / nome).read_text("utf8", "ignore")
    t = re.sub(r"(?s)<(script|style|ref-list).*?</\1>", "", t)
    return re.sub(r"\s+", " ", html.unescape(re.sub("<[^>]+>", " ", t)))


def achar(padrao, t):
    m = re.search(padrao, t)
    if not m:
        raise SystemExit(f"não achei no texto: {padrao}")
    return [float(g.replace(",", "")) if re.fullmatch(r"[\d,.]*\d", g) else g for g in m.groups()]


def pt(x, casas=1):
    return f"{x:,.{casas}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def gravar(nome, linhas):
    with open(BASE / nome, "w", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(linhas)


# ---------- 1. obras
obras = []
for ano in range(2019, 2027):
    for r in json.loads((RAW / f"obras_{ano}.json").read_text("utf8"))["elements"]:
        if ano >= 2023 and "DRENAGEM" in (r["descricao_obra_servico"] or ""):
            ini, fim = (dt.date.fromisoformat(r[c][:10]) for c in ("data_inicio_obra", "data_fim_obra"))
            obras.append(dict(registro=r["numero_registro_obra"], cadastro=ano, inicio=ini, fim_previsto=fim, valor=r["valor_total_obra"]))
obras.sort(key=lambda o: (o["fim_previsto"], o["registro"]))
novas = [o for o in obras if o["cadastro"] == 2026]
antigas = [o for o in obras if o["cadastro"] < 2026]
# Só o necessário para o gráfico: a licença do cadastro não foi localizada.
gravar("obras.csv", [dict(obra=NOMES[o["registro"]][0], bairro=NOMES[o["registro"]][1], inicio=o["inicio"],
                          fim_previsto=o["fim_previsto"], valor_reais=f"{o['valor']:.2f}") for o in novas])
antes = [o for o in novas if o["fim_previsto"] < CHUVA_INI]
depois = [o for o in novas if o["fim_previsto"] > CHUVA_FIM]
soma = lambda l: sum(o["valor"] for o in l)
prazo_longo = [o for o in novas if (o["fim_previsto"] - o["inicio"]).days >= 365]
de_2023 = [o for o in obras if o["cadastro"] == 2023]
antes_2024 = [o for o in de_2023 if o["fim_previsto"] < dt.date(2024, 2, 1)]
assert not any(o["cadastro"] == 2025 for o in obras)

# ---------- 2. canais, árvores, Heráclito Graça, Ancuri
canais_ok, canais_total = map(int, achar(r"Canais (\d+) / (\d+)", texto("canais.html")))
prometidos = int(achar(r"tem (\d+) canais cadastrados", texto("canais_promessa.html"))[0])
pdf = " ".join(p.extract_text() for p in pypdf.PdfReader(RAW / "banco_mundial.pdf").pages)
arv_ini, arv_meta = map(int, achar(r"increase from ([\d,]+) in 2025 to\s+([\d,]+) in\s+2028", re.sub(r"\s+", " ", pdf)))
hera = next(o for o in obras if o["registro"] == "CE20231317962")
hera_entrega = dt.date(2025, 4, 30)
atraso = (hera_entrega - hera["fim_previsto"]).days
canais_imprensa = int(achar(r"alcançou (\d+) canais", texto("canais_imprensa.html"))[0])
ancuri = next(o for o in obras if o["registro"] == "CE20231212088")
t_anc = texto("ancuri.html")
anc_dia = dt.datetime.strptime(achar(r"Redação (\d\d/\d\d/\d{4}) .{0,120}entregou, neste sábado, 13,", t_anc)[0], "%d/%m/%Y").date()
anc_ruas = int(achar(r"urbanização completa de (\d+) ruas da comunidade, que receberam os serviços de sistema de drenagem", t_anc)[0])
anc_folga = (dt.date(anc_dia.year, 2, 1) - anc_dia).days
prazo_planos = dt.date(2026, 11, 25) + dt.timedelta(20)
prazo_protocolo = dt.date(2026, 12, 9) + dt.timedelta(90)

manif = {c["id"]: c for c in json.loads((BASE / "manifesto.json").read_text("utf8"))["coletas"]}
url = lambda i: manif[i]["url"]
VEICULO = {"diariodonordeste.verdesmares.com.br": "Diário do Nordeste", "mais.opovo.com.br": "O POVO", "www.opovo.com.br": "O POVO", "ointrigante.com.br": "O Intrigante", "gcmais.com.br": "GCMais",
           "www.fortaleza.ce.gov.br": "Prefeitura de Fortaleza", "observatorio.fortaleza.ce.gov.br": "Observatório de Riscos Climáticos de Fortaleza", "documents.worldbank.org": "Banco Mundial"}
veiculo = lambda i: VEICULO[url(i).split("/")[2]]

# ---------- 3. promessas (trecho = texto literal na página guardada)
P = [
    ("Entregar a drenagem da Avenida Heráclito Graça", "devem ser entregues até 30 de abril", "2025-04-30",
     "cumprida", f"No último prazo anunciado. Avenida liberada em 30/04/2025, segundo o Diário do Nordeste, {atraso} dias depois do fim previsto no cadastro ({hera['fim_previsto']:%d/%m/%Y}). A previsão inicial era de 10 meses.",
     "heraclito_promessa", "heraclito_entrega", "imprensa"),
    ("Instalar mais nove estações de tempo", "outras nove devem ser instaladas até o fim deste mês", "2026-11-30",
     "cumprida", "A cidade passou de 11 para 20 estações, segundo O POVO em 22/11/2026.",
     "estacoes_promessa", "estacoes_situacao", "imprensa"),
    ("Limpar de novo todos os canais", "devem receber o serviço de limpeza novamente neste ano", "2026-12-31",
     "em andamento", f"{canais_ok} de {canais_total} canais com limpeza concluída registrada até 29/12/2026. Em novembro, o GCMais falou em {canais_imprensa} canais alcançados.",
     "canais_promessa", "canais", "oficial"),
    ("Cada secretaria entregar seu plano contra o El Niño", "os órgãos municipais têm até 20 dias", prazo_planos.isoformat(),
     "sem informação", "Não achamos os planos nem o texto oficial do Decreto 16.752. Data contada da publicação, em dias corridos.",
     "decreto", "decreto", "imprensa"),
    ("Apresentar novo protocolo de calor", "o grupo terá prazo de até noventa dias", prazo_protocolo.isoformat(),
     "em andamento", "Prazo ainda não venceu. Data contada de 09/12/2026, em dias corridos. Já existe um protocolo em vigor.",
     "protocolo", "protocolo", "imprensa"),
    ("Entregar as outras 53 ruas do Conjunto Palmeiras", "serão entregues no primeiro semestre de 2025", "2025-06-30",
     "sem informação", "Em 07/2024 foram entregues 7 ruas. Não achamos notícia da entrega final.",
     "palmeiras", "palmeiras", "imprensa"),
    ("Ar-condicionado em todas as salas da rede municipal", "todas as salas de aula das escolas da rede municipal de ensino terão ar-condicionado",
     "2028-12-31", "em andamento", "Em dezembro de 2026, a secretaria falou em 40% das escolas. Escola não é o mesmo que sala.",
     "salas_promessa", "salas_situacao", "imprensa"),
    (f"Chegar a {pt(arv_meta, 0)} árvores nos pontos mais quentes", "will increase from 39,000 in 2025 to 250,000 in 2028", "2028-01-31",
     "em andamento", f"O ponto de partida informado é {pt(arv_ini, 0)}, em dezembro de 2025. Não achamos a contagem atual.",
     "banco_mundial", "banco_mundial", "oficial"),
]
promessas = [dict(promessa=a, texto_original=b, prazo=c, situacao=d, detalhe=e, veiculo_do_texto=veiculo(f), fonte_prazo=url(f), veiculo_da_situacao=veiculo(g), fonte_situacao=url(g), origem=h, consulta="2026-12-29")
             for a, b, c, d, e, f, g, h in sorted(P, key=lambda x: x[2])]
gravar("promessas.csv", promessas)
conta = {s: sum(p["situacao"] == s for p in promessas) for s in ("cumprida", "em andamento", "vencida", "sem informação")}

# ---------- 4. estudos
b = texto("bueiros.xml")
n_b, agua_antes, agua_depois = [achar(p, b)[0] for p in (r"intervention on (\d+) storm drains", r"water accumulated in \d+ \(([\d.]+)%\) of the storm drains, and", r"water accumulated in \d+ \(([\d.]+)%\) of the storm drains \(")]
am = achar(r"estimated ([\d,]+) \(95% CI (\d+)[–-]([\d,]+)\) average annualized", texto("ahmedabad.xml"))
mo = achar(r"during hot days by ([\d.]+) deaths per day \(95% CI: ([–-][\d.]+), ([\d.]+)\)", texto("montreal.xml"))
mo_min = float(mo[1].replace("–", "-"))
E = [
    ("Fechar com concreto o fundo dos bueiros que juntavam água e pôr uma tela na saída", "Salvador, Brasil", "2015 e 2016", "bueiros com água parada (%)", agua_antes, agua_depois, "", "",
     f"Antes e depois nos mesmos {n_b:.0f} bueiros, sem grupo de comparação", "Mediu água e mosquito, não casos de dengue nem alagamento. Bairro de renda alta", "bueiros"),
    ("Plano de calor com alertas, orientação e preparo da saúde", "Ahmedabad, Índia", "2007-2010 e 2014-2015", "mortes a menos por ano (estimativa)", "", am[0], am[1], am[2],
     "Antes e depois, em uma cidade", "Sem o ano de 2010, de onda de calor, o resultado deixa de ser estatisticamente significativo", "ahmedabad"),
    ("Plano de calor que amplia o horário de piscinas e abre abrigos frescos", "Montreal, Canadá", "2000-2007", "mortes a menos por dia quente (estimativa)", "", mo[0], mo_min, mo[2],
     "Compara dias quentes e não quentes, antes e depois do plano", "A margem inclui zero: pode não ter havido efeito. Entre idosos o sinal foi mais claro", "montreal"),
]
estudos = [dict(zip(("medida", "lugar", "periodo", "indicador", "antes", "resultado", "margem_min", "margem_max", "tipo_de_estudo", "limite"), e[:10])) |
           {"revista": {"bueiros": "Parasites & Vectors, 2017", "ahmedabad": "Journal of Environmental and Public Health, 2018", "montreal": "Environmental Health Perspectives"}[e[10]]} |
           {"fonte": {"bueiros": "https://doi.org/10.1186/s13071-017-2266-6", "ahmedabad": "https://doi.org/10.1155/2018/7973519", "montreal": "https://doi.org/10.1289/ehp203"}[e[10]]} for e in E]
gravar("estudos.csv", estudos)

# ---------- 5. ações até fevereiro
gravar("acoes.csv", [
    dict(acao="Limpar primeiro os canais sem limpeza concluída no registro, começando pelos que já transbordaram", quem="Defesa Civil e secretarias regionais",
         lacuna=f"{canais_total - canais_ok} de {canais_total} canais sem conclusão registrada em 2026. Em novembro, o GCMais falou em {canais_imprensa} canais alcançados: o registro pode estar atrasado", origem="gasto (promessas.csv)"),
    dict(acao="Informar, obra por obra, que trecho já escoa água e que proteção provisória haverá na chuva", quem="Secretaria da Infraestrutura",
         lacuna=f"{len(novas) - len(antes)} de {len(novas)} obras com fim previsto depois do início da chuva", origem="gasto (obras.csv)"),
    dict(acao="Publicar os planos das secretarias, com responsável e telefone", quem="Defesa Civil e comitê do El Niño",
         lacuna="Planos com prazo estimado em 15/12/2026 não encontrados", origem="gasto (promessas.csv)"),
    dict(acao="Oferecer água e sombra na rua antes do nível máximo do protocolo", quem="Defesa Civil, Direitos Humanos e Saúde",
         lacuna="O protocolo só prevê tendas e água no nível 5", origem="social (S4-SOCIAL-03)"),
    dict(acao="Antes da volta às aulas, listar as salas sem ar e sem ventilador e levar as turmas para as mais frescas", quem="Secretaria da Educação",
         lacuna="No Censo Escolar de 2025, 74,5% das salas municipais não eram climatizadas", origem="calor (S4-CALOR-01)"),
])

# ---------- 6. fichas
TCE = manif["obras_2026"]
comum = lambda **k: dict(consulta="2026-12-29", capitulo=6, **k)
assert len(antes) == 1 and antes[0] is min(novas, key=lambda o: o["valor"])
fichas = [
    comum(id="S4-GASTO-01", frase=f"Das {len(novas)} obras com drenagem iniciadas em 2026, só uma, a de menor valor, tem fim previsto antes de fevereiro, quando começa a chuva de 2027. Não é novidade: em 2023, {len(antes_2024)} de {len(de_2023)} acabariam antes da chuva seguinte.",
          valor=len(antes), unidade=f"obra, de {len(novas)}", periodo="obras iniciadas em 2026", lugar="Fortaleza", tipo="CALCULADO", forca="moderada",
          limite=f"Não diz que as obras estão atrasadas, nem que nenhum trecho funciona antes do fim. Prazo longo é comum: {len(prazo_longo)} das {len(novas)} têm um ano ou mais. O cadastro não traz obra com drenagem em 2025. O valor inclui asfalto e urbanização.",
          fonte_nome="Tribunal de Contas do Ceará, cadastro de obras municipais (SIM)", fonte_url=url("obras_2026"), licenca=TCE["licenca"],
          ressalva_curta="Trechos podem funcionar antes. O cadastro não traz obra com drenagem em 2025.", dados="data/sprint4/gasto/obras.csv",
          extra=dict(total=len(novas), valor_total_milhoes=round(soma(novas) / 1e6, 1), terminam_depois_de_maio=len(depois), valor_depois_de_maio_milhoes=round(soma(depois) / 1e6, 1),
                     primeiro_fim_depois_de_maio=min(o["fim_previsto"] for o in depois).isoformat(), ultimo_fim=max(o["fim_previsto"] for o in novas).isoformat(),
                     prazo_de_um_ano_ou_mais=len(prazo_longo), obras_2023=len(de_2023), obras_2023_antes_da_chuva=len(antes_2024))),
    comum(id="S4-GASTO-02", frase=f"O reservatório da Avenida Heráclito Graça foi entregue em abril de 2025, {atraso} dias depois do fim previsto e já perto do fim da chuva daquele ano, segundo a imprensa. Ficou pronto para a chuva de 2026, mas atende só chuva pequena e média, segundo a Prefeitura.",
          valor=atraso, unidade="dias depois do fim previsto", periodo=f"{hera['fim_previsto']:%d/%m/%Y} a {hera_entrega:%d/%m/%Y}", lugar="Avenida Heráclito Graça, Aldeota e Centro", tipo="CALCULADO", forca="moderada",
          limite="Em maio de 2026, segundo O POVO, um buraco se abriu na via e a galeria passou por reparo. Não achamos medição de alagamento. No dia da entrega, o Diário do Nordeste disse que um reservatório sob a praça ainda estava em acabamento.",
          fonte_nome="Diário do Nordeste, 30/04/2025; O POVO, 18/03/2026 e 19/05/2026; cadastro do Tribunal de Contas", fonte_url=url("heraclito_entrega"), licenca="imprensa: só citação curta",
          ressalva_curta="A data vem da imprensa. Não achamos medição de alagamento antes e depois.", dados=None,
          extra=dict(capacidade_m3=int(achar(r"acumular (\d+) mil m", texto("heraclito_entrega.html"))[0] * 1000), fonte_limite=url("heraclito_2026"), fonte_buraco=url("heraclito_buraco"))),
    comum(id="S4-GASTO-03", frase=f"Uma obra que chegou antes da chuva, segundo a imprensa: no Ancuri, {anc_ruas} ruas com drenagem foram entregues em {anc_dia.day} de janeiro de {anc_dia.year}, {anc_folga} dias antes da chuva.",
          valor=anc_folga, unidade=f"dias antes de 1º de fevereiro de {anc_dia.year}", periodo="janeiro de 2024", lugar="Ancuri", tipo="CALCULADO", forca="fraca",
          limite=f"Não prova que as ruas deixaram de alagar: não achamos medição. A entrega foi {(anc_dia - ancuri['fim_previsto']).days} dias depois do fim previsto no cadastro. Ligamos a notícia ao cadastro pelo bairro e pelo valor.",
          fonte_nome="Portal IN, 13/01/2024; cadastro do Tribunal de Contas", fonte_url=url("ancuri"), licenca="imprensa: só citação curta",
          ressalva_curta="Uma só notícia, com dado da Prefeitura. Não achamos medição de alagamento.", dados=None,
          extra=dict(ruas=anc_ruas, valor_cadastro_milhoes=round(ancuri["valor"] / 1e6, 1), dias_depois_do_fim_previsto=(anc_dia - ancuri["fim_previsto"]).days)),
    comum(id="S4-GASTO-04", uso="contexto, sem destaque nem placar", frase=f"De {len(promessas)} promessas que escolhemos acompanhar, {conta['cumprida']} foram cumpridas no último prazo anunciado, uma delas depois de atraso. Outras {conta['em andamento']} estão em andamento, e de {conta['sem informação']} não achamos a situação.",
          valor=conta["cumprida"], unidade=f"promessas cumpridas no último prazo, de {len(promessas)}", periodo="situação em 29/12/2026", lugar="Fortaleza", tipo="CALCULADO", forca="fraca",
          limite="Não é nota da gestão: as promessas foram escolhidas por nós e têm tamanhos diferentes. 'Sem informação' não quer dizer descumprida.",
          fonte_nome="Prefeitura, Banco Mundial e imprensa (ver tabela)", fonte_url=url("canais"), licenca="várias; ver tabela e manifesto",
          ressalva_curta="Escolha nossa, não amostra. A maioria dos prazos vem da imprensa.", dados="data/sprint4/gasto/promessas.csv", extra=conta),
    comum(id="S4-GASTO-05", frase=f"Em Salvador, uma obra simples, com concreto no fundo dos bueiros e uma tela na saída, reduziu de {pt(agua_antes)}% para {pt(agua_depois)}% os que juntavam água parada.",
          valor=agua_depois, unidade="% dos bueiros com água parada", periodo="2015 (antes) e 2016 (depois)", lugar="Salvador, um bairro", tipo="OBSERVADO", forca="moderada",
          limite="Não mediu casos de dengue nem alagamento. Não houve bairro de comparação, e o bairro estudado é de renda alta. Fortaleza precisaria vistoriar antes de copiar.",
          fonte_nome="Parasites & Vectors, 2017", fonte_url="https://doi.org/10.1186/s13071-017-2266-6", licenca="CC BY 4.0",
          ressalva_curta=f"São {n_b:.0f} bueiros de um bairro de renda alta, sem comparação. Não mediu dengue.", dados="data/sprint4/gasto/estudos.csv", extra=dict(antes=agua_antes, bueiros=int(n_b))),
    comum(id="S4-GASTO-06", frase=f"Um plano de calor pode ter evitado mortes: em Ahmedabad, na Índia, a estimativa é de {pt(am[0], 0)} mortes a menos por ano, com margem larga, de {pt(am[1], 0)} a {pt(am[2], 0)}.",
          valor=am[0], unidade="mortes a menos por ano (estimativa)", periodo="2014-2015 contra 2007-2010", lugar="Ahmedabad, Índia", tipo="CALCULADO", forca="fraca",
          limite="Compara antes e depois: outros fatores podem explicar a queda. Não dá para transportar o número para Fortaleza. Em Montreal, um estudo com comparação melhor teve margem que inclui zero.",
          fonte_nome="Journal of Environmental and Public Health, 2018", fonte_url="https://doi.org/10.1155/2018/7973519", licenca="CC BY 4.0",
          ressalva_curta="Sem o ano de 2010, o resultado deixa de ser estatisticamente significativo.", dados="data/sprint4/gasto/estudos.csv",
          extra=dict(minimo=am[1], maximo=am[2], montreal_mortes_a_menos_por_dia_quente=mo[0], montreal_minimo=mo_min, montreal_maximo=mo[2])),
]
achar(r"(None|none) of the differences was statistically significant", texto("ahmedabad.xml"))
(BASE / "fichas.json").write_text(json.dumps(fichas, ensure_ascii=False, indent=1) + "\n", "utf8")
print(f"{len(obras)} obras ({len(novas)} de 2026, {len(antigas)} de 2023-2024); {len(fichas)} fichas; promessas {conta}; canais {canais_ok}/{canais_total}, prometidos {prometidos}")
for f in fichas:
    print(f["id"], f["valor"], "|", f["frase"], f.get("extra", ""), len(f["ressalva_curta"]))

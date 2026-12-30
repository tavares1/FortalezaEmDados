# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Refaz os números por outro caminho. `--plantar` põe erros em cópias temporárias e conta os que são pegos."""
import concurrent.futures
import csv
import datetime as dt
import hashlib
import html
import json
import pathlib
import re
import shutil
import sys
import tempfile
import unicodedata
from decimal import Decimal

RAIZ = pathlib.Path(__file__).resolve().parents[3]
BASE, REPORT = RAIZ / "data/sprint4/gasto", RAIZ / "reports/sprint4/gasto.md"
POR_EXTENSO = r"dois|duas|três|quatro|cinco|seis|sete|oito|nove|dez|onze|doze"


def limpo(t):
    t = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style)[^>]*>.*?</\1>", "", t)))
    return " ".join(t.split())


def simples(t):
    t = unicodedata.normalize("NFD", t).encode("ascii", "ignore").decode().upper()
    return " ".join(t.replace("MODUBIM", "MONDUBIM").split())


def sobra(t, modelos):
    """Tira do texto cada trecho esperado e devolve (trechos ausentes, números que ninguém conferiu)."""
    ausentes = [m for m in modelos if m not in t]
    for m in sorted(modelos, key=len, reverse=True):
        t = t.replace(m, " ")
    return ausentes, re.findall(rf"\d[\d.,/]*|\b(?:{POR_EXTENSO})\b", t, re.I)


def testar(base, report=REPORT, contagem=True):
    raw, erros, n = base / "raw", [], 0

    def ok(nome, cond):
        nonlocal n
        n += 1
        if not cond:
            erros.append(nome)

    ler = lambda f: list(csv.DictReader(open(base / f, encoding="utf8")))
    fichas = {f["id"][-2:]: f for f in json.loads((base / "fichas.json").read_text("utf8"))}
    manif = json.loads((base / "manifesto.json").read_text("utf8"))["coletas"]
    for c in manif:
        ok(f"hash {c['id']}", hashlib.sha256((base / c["arquivo"]).read_bytes()).hexdigest() == c["sha256"])

    # obras: lê o JSON como texto, registro a registro, sem usar o parser nem datas do construtor
    achadas = {}
    for ano in range(2023, 2027):
        for bloco in re.findall(r"\{[^{}]*\"numero_registro_obra\"[^{}]*\}", (raw / f"obras_{ano}.json").read_text("utf8")):
            pega = lambda c: re.search(rf'"{c}":"?([^",}}]*)', bloco).group(1)
            desc = re.search(r'"descricao_obra_servico":"([^"]*)', bloco)
            if desc and "DRENAGEM" in desc.group(1):
                achadas[pega("numero_registro_obra")] = (ano, pega("data_inicio_obra")[:10], pega("data_fim_obra")[:10], Decimal(pega("valor_total_obra")), simples(desc.group(1)))
    n25 = (raw / "obras_2025.json").read_text("utf8").count('"numero_registro_obra"')
    novas = [a for a in achadas.values() if a[0] == 2026]
    chave = lambda i, f, v: (i, f, Decimal(v))
    do_bruto, obras = {chave(*a[1:4]): a[4] for a in novas}, ler("obras.csv")
    ok("obras: só as colunas do gráfico", list(obras[0]) == ["obra", "bairro", "inicio", "fim_previsto", "valor_reais"])
    ok("obras: mesmas datas e valores do cadastro", len(obras) == len(novas) and {chave(o["inicio"], o["fim_previsto"], o["valor_reais"]) for o in obras} == set(do_bruto))
    for o in obras:
        d = do_bruto.get(chave(o["inicio"], o["fim_previsto"], o["valor_reais"]), "")
        nome = [w for w in re.findall(r"\w+", simples(o["obra"])) if w not in ("RUAS", "DE", "DO", "E", "COMUNIDADES")]
        ok(f"obra {o['obra']}: nome no cadastro", all(w in d for w in nome))
        sem = o["bairro"] == "não informado no cadastro"
        ok(f"obra {o['obra']}: bairro no cadastro", "BAIRRO" not in d if sem else all(simples(b) in d and "LAGOA" not in d.split(simples(b))[0][-60:] for b in o["bairro"].split("; ")))
    dia = lambda s: dt.date(*map(int, s.split("-"))).toordinal()
    mi = lambda l: f"{sum(a[3] for a in l) / 10**6:.1f}".replace(".", ",")
    O = dict(n=len(novas), antes=sum(a[2] < "2027-02" for a in novas), chuva=sum("2027-02" <= a[2] < "2027-06" for a in novas),
             depois=sum(a[2] > "2027-06" for a in novas), longo=sum(dia(a[2]) - dia(a[1]) >= 365 for a in novas),
             n23=sum(a[0] == 2023 for a in achadas.values()), antes23=sum(a[0] == 2023 and a[2] < "2024-02" for a in achadas.values()),
             longo23=sum(a[0] == 2023 and dia(a[2]) - dia(a[1]) >= 365 for a in achadas.values()),
             total=mi(novas), tarde=mi([a for a in novas if a[2] > "2027-06"]), menor=f"{min(a[3] for a in novas) / 1000:.0f}",
             resto=sum(a[0] < 2026 for a in achadas.values()) - 3)  # 3 = Heráclito Graça, Ancuri e Palmeiras
    ok("cadastro sem drenagem em 2025", not any(a[0] == 2025 for a in achadas.values()))
    ok("a única antes da chuva é a de menor valor", O["antes"] == 1 and min(novas, key=lambda a: a[2]) == min(novas, key=lambda a: a[3]))

    # notícias: cada fato usado está na página guardada
    pag = lambda f: limpo((raw / f).read_text("utf8", "ignore"))
    atraso = dia("2025-04-30") - dia(achadas["CE20231317962"][2])
    anc = re.search(r"(\d\d)/(\d\d)/(\d{4}) .{0,120}neste sábado, 13", pag("ancuri.html")).groups()
    anc_dia = f"{anc[2]}-{anc[1]}-{anc[0]}"
    A = dict(ruas=re.search(r"pavimentadas (\d+) ruas, com drenagem", pag("ancuri.html")).group(1), folga=dia("2024-02-01") - dia(anc_dia), atraso=dia(anc_dia) - dia(achadas["CE20231212088"][2]))
    ok("Ancuri: valor do cadastro bate com a notícia", "2,1 milhões" in pag("ancuri.html") and int(achadas["CE20231212088"][3] / 10**5) == 21)
    for arq, trechos in {
        "heraclito_entrega.html": ["30 de Abril de 2025", "quarta-feira (30)", "14 mil m", "sob a praça segue em fase de acabamento"],
        "heraclito_2026.html": ["pequena e média intensidade", "totalmente entregue em abril de 2025"],
        "heraclito_buraco.html": ["um buraco se abriu", "fuga da galeria de drenagem", "finalizadas em abril de 2025"],
        "heraclito_promessa.html": ["previsão inicial era de entregar a obra em 10 meses"],
        "palmeiras.html": ["90% do novo sistema de drenagem", "sete primeiras vias", "mais 53 ruas", "(03/07)"],
        "canais_imprensa.html": ["alcançou 138 canais"],
        "estacoes_situacao.html": ["de 11 para 20 estações", "22/11/2026"],
        "salas_situacao.html": ["40% das escolas"], "decreto.html": ["16.752", "quarta-feira (25)"], "protocolo.html": ["09/12/2026"],
    }.items():
        for x in trechos:
            ok(f"{arq}: {x}", x in pag(arq))

    # promessas
    prom, urls = ler("promessas.csv"), {c["url"]: c for c in manif}
    for p in prom:
        ok(f"promessa com fonte: {p['promessa']}", p["fonte_prazo"] in urls and p["fonte_situacao"] in urls)
        arq = urls.get(p["fonte_prazo"], {}).get("arquivo", "")
        if arq.endswith("html"):
            ok(f"texto original na página: {p['promessa']}", p["texto_original"] in limpo((base / arq).read_text("utf8", "ignore")))
    ok("promessas: todo texto original tem o nome de quem publicou", all(p["veiculo_do_texto"] and p["veiculo_da_situacao"] for p in prom))
    conta = {}
    for p in prom:
        conta[p["situacao"]] = conta.get(p["situacao"], 0) + 1
    ok("vencida exige documento", all(p["origem"] == "oficial" for p in prom if p["situacao"] == "vencida"))
    can = limpo((raw / "canais.html").read_text("utf8", "ignore"))
    linha = next(p for p in prom if "canais" in p["promessa"])["detalhe"]
    a, b = map(int, re.search(r"Canais (\d+) / (\d+)", can).groups())
    ok("canais: soma com lagoas fecha o total da página", f"{a + 31} de {b + 72} recursos em 2026" in can)
    # prazo, situação e trechos com número de cada promessa, na ordem do prazo
    esperado = [
        ("2025-04-30", "cumprida", ["No último prazo anunciado", "30/04/2025", f"{atraso} dias depois", "11/09/2024", "10 meses"]),
        ("2025-06-30", "sem informação", ["outras 53 ruas", "Em 07/2024 foram entregues 7 ruas"]),
        ("2026-11-30", "cumprida", ["mais nove estações", "de 11 para 20 estações", "22/11/2026"]),
        ("2026-12-15", "sem informação", ["Decreto 16.752"]),
        ("2026-12-31", "em andamento", [f"{a} de {b} canais", "29/12/2026", "138 canais alcançados"]),
        ("2027-03-09", "em andamento", ["09/12/2026"]),
        ("2028-01-31", "em andamento", ["250.000 árvores", "39.000, em dezembro de 2025"]),
        ("2028-12-31", "em andamento", ["Em dezembro de 2026", "40% das escolas"]),
    ]
    ok("promessas: quantidade", len(prom) == len(esperado))
    for p, (prazo, sit, trechos) in zip(prom, esperado):
        falta, solto = sobra(p["promessa"] + " | " + p["detalhe"], trechos)
        ok(f"promessa {p['promessa']}: prazo, situação e números {falta + solto}", (p["prazo"], p["situacao"]) == (prazo, sit) and not falta and not solto)
    # o detalhe inteiro: o teste de números não vê palavra trocada
    inteiro = [
        f"No último prazo anunciado. Avenida liberada em 30/04/2025, segundo o Diário do Nordeste, {atraso} dias depois do fim previsto no cadastro (11/09/2024). A previsão inicial era de 10 meses.",
        "Em 07/2024 foram entregues 7 ruas. Não achamos notícia da entrega final.", "A cidade passou de 11 para 20 estações, segundo O POVO em 22/11/2026.",
        "Não achamos os planos nem o texto oficial do Decreto 16.752. Data contada da publicação, em dias corridos.",
        f"{a} de {b} canais com limpeza concluída registrada até 29/12/2026. Em novembro, o GCMais falou em 138 canais alcançados.",
        "Prazo ainda não venceu. Data contada de 09/12/2026, em dias corridos. Já existe um protocolo em vigor.",
        "O ponto de partida informado é 39.000, em dezembro de 2025. Não achamos a contagem atual.",
        "Em dezembro de 2026, a secretaria falou em 40% das escolas. Escola não é o mesmo que sala."]
    for p, d in zip(prom, inteiro):
        ok(f"promessa {p['promessa']}: detalhe inteiro", p["detalhe"] == d)
    ok("promessas: data da consulta", all(p["consulta"] == "2026-12-29" for p in prom))
    acoes = ler("acoes.csv")
    lac = [l["lacuna"] for l in acoes]
    # salas: conta nossa, com os totais da frente calor; as fichas citadas têm de existir e dizer o mesmo
    sala = next(r for r in csv.DictReader(open(RAIZ / "data/sprint4/calor/escolas_climatizacao_2024_2025.csv", encoding="utf8")) if (r["ano"], r["rede"]) == ("2025", "Municipal"))
    sem_ar = f"{100 - 100 * int(sala['salas_climatizadas']) / int(sala['salas_utilizadas']):.1f}".replace(".", ",")
    outra = lambda frente, i: next(f["frase"] for f in json.loads((RAIZ / f"data/sprint4/{frente}/fichas.json").read_text("utf8")) if f["id"] == i)
    ok("ações: origem", [l["origem"] for l in acoes] == ["gasto (promessas.csv)", "gasto (obras.csv)", "gasto (promessas.csv)", "social (S4-SOCIAL-03)", "calor (S4-CALOR-01)"])
    ok("ação das salas: conta e ficha do calor", lac[4] == f"No Censo Escolar de 2025, {sem_ar}% das salas municipais não eram climatizadas" and "Censo Escolar de 2025" in outra("calor", "S4-CALOR-01"))
    ok("ação da água: ficha do social", lac[3] == "O protocolo só prevê tendas e água no nível 5" and "nível 5, o das tendas e da água em pontos públicos" in outra("social", "S4-SOCIAL-03"))
    for l, trechos in zip(lac, [[f"{b - a} de {b} canais", "em 2026", "138 canais alcançados"], [f"{O['n'] - O['antes']} de {O['n']} obras"], ["15/12/2026"], ["nível 5"], ["Censo Escolar de 2025", f"{sem_ar}% das salas"]]):
        falta, solto = sobra(l, trechos)
        ok(f"ação: {l[:40]} {falta + solto}", not falta and not solto)

    # estudos: refaz a partir das contagens, não das porcentagens
    e = ler("estudos.csv")
    ok("bueiros", [float(e[0]["antes"]), float(e[0]["resultado"])] == [round(100 * 48 / 52, 1), round(100 * 5 / 52, 1)]
       and "in 48 (92.3%)" in limpo((raw / "bueiros.xml").read_text("utf8")))
    ah = limpo((raw / "ahmedabad.xml").read_text("utf8"))
    ok("Ahmedabad: total de dois anos dividido por 2", "2380 (324–4435)" in ah and [float(e[1][k]) for k in ("resultado", "margem_min", "margem_max")] == [2380 / 2, 324 / 2, 2217.5 + .5])
    ok("Montreal: margem inclui zero", float(e[2]["margem_min"]) < 0 < float(e[2]["margem_max"]) and float(e[2]["resultado"]) == round((float(e[2]["margem_min"]) + float(e[2]["margem_max"])) / 2, 2))

    ok("Montreal: valores no artigo", "2.52 deaths per day (95% CI: –0.34, 5.38)" in limpo((raw / "montreal.xml").read_text("utf8")) and [e[2][k] for k in ("resultado", "margem_min", "margem_max")] == ["2.52", "-0.34", "5.38"])
    ok("Ahmedabad: sem 2010 perde significância", "2010 data were removed" in ah and "none of the differences was statistically significant" in ah and e[1]["limite"].startswith("Sem o ano de 2010") and e[1]["limite"].endswith("o resultado deixa de ser estatisticamente significativo"))
    bue = limpo((raw / "bueiros.xml").read_text("utf8"))
    ok("bueiros: tela e renda alta", "metal mesh" in bue and "high socioeconomic level neighborhood" in bue)

    # fichas: a frase inteira, o valor, o extra e todo número dos outros textos
    cum, anda, seminfo = conta.get("cumprida", 0), conta.get("em andamento", 0), conta.get("sem informação", 0)
    F = {
        "01": (1, f"Das {O['n']} obras com drenagem iniciadas em 2026, só uma, a de menor valor, tem fim previsto antes de fevereiro, quando começa a chuva de 2027. Não é novidade: em 2023, {O['antes23']} de {O['n23']} acabariam antes da chuva seguinte.",
               [f"{O['longo']} das {O['n']} têm um ano ou mais", "não traz obra com drenagem em 2025", f"obra, de {O['n']}", "obras iniciadas em 2026", "Não diz que as obras estão atrasadas"],
               dict(total=O["n"], valor_total_milhoes=float(O["total"].replace(",", ".")), terminam_depois_de_maio=O["depois"], valor_depois_de_maio_milhoes=float(O["tarde"].replace(",", ".")),
                    primeiro_fim_depois_de_maio=min(a[2] for a in novas if a[2] > "2027-06"), ultimo_fim=max(a[2] for a in novas), prazo_de_um_ano_ou_mais=O["longo"], obras_2023=O["n23"], obras_2023_antes_da_chuva=O["antes23"])),
        "02": (atraso, f"O reservatório da Avenida Heráclito Graça foi entregue em abril de 2025, {atraso} dias depois do fim previsto e já perto do fim da chuva daquele ano, segundo a imprensa. Ficou pronto para a chuva de 2026, mas atende só chuva pequena e média, segundo a Prefeitura.",
               ["Em maio de 2026, segundo O POVO, um buraco se abriu na via e a galeria passou por reparo", "Não achamos medição de alagamento.", "11/09/2024 a 30/04/2025", "Diário do Nordeste, 30/04/2025; O POVO, 18/03/2026 e 19/05/2026", "dias depois do fim previsto"], dict(capacidade_m3=14000)),
        "03": (A["folga"], f"Uma obra que chegou antes da chuva, segundo a imprensa: no Ancuri, {A['ruas']} ruas com drenagem foram entregues em 13 de janeiro de 2024, {A['folga']} dias antes da chuva.",
               [f"A entrega foi {A['atraso']} dias depois do fim previsto", "Não prova que as ruas deixaram de alagar", "dias antes de 1º de fevereiro de 2024", "| janeiro de 2024", "Portal IN, 13/01/2024"], dict(ruas=int(A["ruas"]), valor_cadastro_milhoes=2.2, dias_depois_do_fim_previsto=A["atraso"])),
        "04": (cum, f"De {len(prom)} promessas que escolhemos acompanhar, {cum} foram cumpridas no último prazo anunciado, uma delas depois de atraso. Outras {anda} estão em andamento, e de {seminfo} não achamos a situação.",
               ["Não é nota da gestão", f"promessas cumpridas no último prazo, de {len(prom)}", "situação em 29/12/2026"], {k: conta.get(k, 0) for k in ("cumprida", "em andamento", "vencida", "sem informação")}),
        "05": (9.6, "Em Salvador, uma obra simples, com concreto no fundo dos bueiros e uma tela na saída, reduziu de 92,3% para 9,6% os que juntavam água parada.",
               ["Não mediu casos de dengue nem alagamento", "renda alta", "São 52 bueiros", "2015 (antes) e 2016 (depois)", "Parasites & Vectors, 2017"], dict(antes=92.3, bueiros=52)),
        "06": (1190, "Um plano de calor pode ter evitado mortes: em Ahmedabad, na Índia, a estimativa é de 1.190 mortes a menos por ano, com margem larga, de 162 a 2.218.",
               ["Sem o ano de 2010, o resultado deixa de ser estatisticamente significativo.", "2014-2015 contra 2007-2010", "Não dá para transportar o número", "margem que inclui zero", "Public Health, 2018"],
               dict(minimo=162, maximo=2218, montreal_mortes_a_menos_por_dia_quente=2.52, montreal_minimo=-0.34, montreal_maximo=5.38)),
    }
    ok("fichas: as seis esperadas", set(fichas) == set(F))
    for i, (valor, frase, trechos, extra) in F.items():
        f = fichas.get(i)
        if not f:
            continue
        ok(f"ficha {i}: valor", f["valor"] == valor)
        ok(f"ficha {i}: frase", f["frase"] == frase)
        ok(f"ficha {i}: extra", {k: v for k, v in f["extra"].items() if not str(v).startswith("http")} == extra)
        ok(f"ficha {i}: endereços no manifesto ou DOI", all(u in urls or u.startswith("https://doi.org/") for u in [f["fonte_url"], *(v for v in f["extra"].values() if str(v).startswith("http"))]))
        falta, solto = sobra(" | ".join(f[k] for k in ("unidade", "periodo", "lugar", "limite", "ressalva_curta", "fonte_nome")), trechos)
        ok(f"ficha {i}: outros textos {falta + solto}", not falta and not solto)

    # report: todo número, em algarismo ou por extenso, precisa estar em um trecho conferido
    rep = re.sub(r"\]\([^)]*\)", "]", report.read_text("utf8")).replace("**", "").replace("[", "").replace("]", "").replace("`", "")
    m = re.search(r"(\d+) de (\d+) testes passaram, e (\d+) de (\d+) erros plantados", rep)
    ok("report: contagem de erros plantados", m and m.group(3) == m.group(4) == str(len(CASOS)))
    trechos = [
        "Sprint 4, gasto", "Consultas em 29/12/2026", "em 2024 uma obra no Ancuri chegou antes da chuva, segundo a imprensa", "iniciadas em 2026 só termina depois da chuva de 2027",
        f"Das {O['n']} obras com drenagem iniciadas em 2026 no cadastro", "só uma tem fim previsto antes de fevereiro", f"R$ {O['menor']} mil",
        f"{EXTENSO[O['chuva']]} terminam durante a chuva, em março e abril", f"{EXTENSO[O['depois']]} terminam depois, entre setembro de 2027 e agosto de 2028",
        f"R$ {O['tarde']} milhões dos R$ {O['total']} milhões", f"em 2023, {O['antes23']} de {O['n23']} obras com drenagem acabariam antes da chuva seguinte",
        f"Das {O['n']} de 2026, {O['longo']} têm prazo de um ano ou mais", "não traz obra com drenagem em 2025", f"Datas e valor das {O['n']} estão",
        f"No Ancuri, {A['ruas']} ruas com drenagem foram entregues em 13 de janeiro de 2024, {A['folga']} dias antes da chuva, segundo o Portal IN", f"O fim previsto era {A['atraso']} dias antes da entrega",
        f"foi entregue em abril de 2025, {atraso} dias depois do fim previsto e já perto do fim da chuva daquele ano, segundo o Diário do Nordeste", "Ficou pronto para a chuva de 2026, mas atende só chuva pequena e média",
        "Em maio de 2026, segundo O POVO, um buraco se abriu na via", "90% da nova drenagem estava pronta em julho de 2024, quando 7 ruas foram entregues",
        f"Das outras {O['resto']} obras com drenagem de 2023 e 2024, não achamos confirmação de entrega",
        f"De {len(prom)} promessas que escolhemos acompanhar, {cum} foram cumpridas no último prazo anunciado, uma delas depois de atraso", "previsão inicial de 10 meses",
        f"Outras {anda} estão em andamento, e de {seminfo} não achamos a situação", f"{a} de {b} com limpeza concluída em 2026", "falou em 138 alcançados",
        "tinha esse nome até 2025 não existe em 2026", "tela na saída de 52 bueiros", "de 92,3% para 9,6%", "1.190 mortes a menos por ano; margem de 162 a 2.218",
        "Sem o ano de 2010, deixa de ser estatisticamente significativo", "2,52 mortes a menos por dia quente; a margem inclui zero", 
        f"{b - a} de {b} canais sem conclusão; o GCMais fala em 138 alcançados", f"{O['n'] - O['antes']} de {O['n']} obras", "uma obra pequena de 2026",
        f"guarda {len(manif)} fontes", m.group(0) if m else "contagem de testes", f"só {n25} obras municipais em 2025", "Decreto 16.752", "o buraco de maio de 2026",
        f"Vale para {O['longo']} de {O['n']} em 2026, mas só para {O['longo23']} de {O['n23']} em 2023",
    ] + [f"S4-GASTO-{i}" for i in F] + [f"\n## {i}. " for i in range(1, 7)]
    falta, solto = sobra(rep, trechos)
    ok(f"report: trechos ausentes {falta}", not falta)
    ok(f"report: números sem conferência {solto}", not solto)
    ok("report: até 900 palavras", sum(bool(re.search(r"\w", w)) for w in report.read_text("utf8").split()) <= 900)

    # formato e privacidade
    campos = "id capitulo frase valor unidade periodo lugar tipo forca limite fonte_nome fonte_url consulta licenca ressalva_curta dados".split()
    for f in fichas.values():
        ok(f"{f['id']}: campos", all(c in f for c in campos) and len(f["ressalva_curta"]) <= 90 and f["tipo"] in ("OBSERVADO", "CALCULADO", "INFERIDO"))
        ok(f"{f['id']}: data da consulta", f["consulta"] == "2026-12-29")
        ok(f"{f['id']}: arquivo do gráfico", not f["dados"] or (base / pathlib.Path(f["dados"]).name).exists())
    publico = " ".join((base / f).read_text("utf8") for f in ("obras.csv", "promessas.csv", "estudos.csv", "acoes.csv", "fichas.json"))
    ok("sem CPF, CNPJ ou e-mail", not re.search(r"\d{3}\.\d{3}\.\d{3}-\d\d|\d\d\.\d{3}\.\d{3}/\d{4}|[\w.]+@[\w.]+", publico))
    if contagem:
        ok("report: contagem de testes", m and m.group(1) == m.group(2) == str(n + 1))
    return n, erros


def troca(arq, a, b):
    def f(base):
        t = (base / arq).read_text("utf8")
        assert a in t, (arq, a)
        (base / arq).write_text(t.replace(a, b, 1), "utf8")
    return f


def apaga_obra(base):
    l = (base / "obras.csv").read_text("utf8").splitlines(True)
    (base / "obras.csv").write_text("".join(x for x in l if "Quintino" not in x), "utf8")


EXTENSO = {2: "Duas", 7: "Sete"}
CASOS = {
    "data de fim adiantada em uma obra": troca("obras.csv", "2028-08-11", "2027-01-11"),
    "uma obra apagada": apaga_obra,
    "valor de obra com dígito trocado": troca("obras.csv", "37834398.17", "37384398.17"),
    "bairro que não está no cadastro": troca("obras.csv", "; Quintino Cunha", "; Messejana"),
    "lagoa volta como bairro da drenagem": troca("obras.csv", "Mondubim,Mondubim", "Mondubim,Paupina; Mondubim"),
    "promessa virou vencida sem documento": troca("promessas.csv", "sem informação", "vencida"),
    "frase original alterada": troca("promessas.csv", "até 20 dias", "até 30 dias"),
    "canais limpos inflados": troca("promessas.csv", "94 de 163", "138 de 163"),
    "número trocado no detalhe da promessa": troca("promessas.csv", "de 11 para 20", "de 11 para 30"),
    "margem do estudo escondida": troca("estudos.csv", "-0.34", "0.34"),
    "bruto alterado depois da coleta": troca("raw/canais.html", "163", "164"),
    "ficha 01: total na frase": troca("fichas.json", "Das 10 obras", "Das 12 obras"),
    "ficha 01: extra": troca("fichas.json", "213.5", "231.5"),
    "ficha 02: dias na frase": troca("fichas.json", "231 dias depois", "131 dias depois"),
    "ficha 02: segura toda chuva": troca("fichas.json", "atende só chuva pequena e média", "atende toda chuva"),
    "ficha 03: ruas na frase": troca("fichas.json", "18 ruas", "81 ruas"),
    "ficha 05: tira o limite do estudo": troca("fichas.json", "Não mediu casos de dengue", "Mediu casos de dengue"),
    "ficha 06: margem na frase": troca("fichas.json", "de 162 a", "de 612 a"),
    "laudo R2: Ahmedabad segue significativo sem 2010": troca("estudos.csv", "deixa de ser estatisticamente", "segue estatisticamente"),
    "laudo R2: data da consulta da ficha": troca("fichas.json", '"consulta": "2026-12-29"', '"consulta": "2025-12-29"'),
    "laudo R2: detalhe de promessa invertido": troca("promessas.csv", "Prazo ainda não venceu", "Prazo já venceu"),
    "ação: salas sem climatização": troca("acoes.csv", "74,5%", "47,5%"),
    "report: valor em milhões": troca("report.md", "213,5", "215,3"),
    "report: número por extenso": troca("report.md", "Sete terminam", "Oito terminam"),
    "report: número novo sem fonte": troca("report.md", "## 4. O dinheiro", "Foram 77 ruas.\n\n## 4. O dinheiro"),
}


def um_caso(nome):
    with tempfile.TemporaryDirectory() as d:
        copia = pathlib.Path(d) / "gasto"
        shutil.copytree(BASE, copia)
        shutil.copy(REPORT, copia / "report.md")
        CASOS[nome](copia)
        return nome, testar(copia, copia / "report.md", False)[1]


def plantar():
    assert not testar(BASE, contagem=False)[1], "os arquivos sem erro já falham"
    with concurrent.futures.ProcessPoolExecutor(4) as grupo:
        res = list(grupo.map(um_caso, CASOS))
    for nome, erros in res:
        print("pego  " if erros else "PASSOU", nome, "->", erros[:2])
    pegos = sum(bool(e) for _, e in res)
    print(f"{pegos} de {len(CASOS)} erros plantados foram pegos")
    return pegos == len(CASOS)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    if "--plantar" in sys.argv:
        sys.exit(not plantar())
    n, erros = testar(BASE)
    print(f"{n - len(erros)} de {n} testes passaram")
    for e in erros:
        print("FALHOU", e)
    sys.exit(bool(erros))

"""Os sete gráficos. Cada função devolve o desenho, a legenda e a tabela.

O texto fica em HTML, para não encolher no celular. O desenho fica em SVG."""
import datetime as dt
import json
import re
from html import escape as e
from statistics import median

from comum import CHUVA, DADOS, MESES, inteiro, ler_csv, num


def usa(nome, classe="i", extra=""):
    return f'<svg class="{classe}" aria-hidden="true"{extra}><use href="#{nome}"/></svg>'


def tabela(cabecalho, linhas, legenda, nota=""):
    th = "".join(f'<th scope="col">{e(c)}</th>' for c in cabecalho)
    tr = "".join("<tr>" + "".join((f'<th scope="row">{e(str(c))}</th>' if i == 0 else f"<td>{e(str(c))}</td>") for i, c in enumerate(l)) + "</tr>" for l in linhas)
    return f'<details class="tab"><summary>Ver em tabela</summary><div class="rola" tabindex="0" role="region" aria-label="{e(legenda)}"><table><caption>{e(legenda)}</caption><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>{f'<p class="nota">{e(nota)}</p>' if nota else ""}</details>'


def parede(sequencia, nome, alt):
    """Parede de 100 blocos, 20 por 5, cheia de cima para baixo e da esquerda para a direita."""
    assert len(sequencia) == 100
    u = "".join(f'<use href="#{s}" x="{i // 5 * 64}" y="{i % 5 * 64}" width="64" height="64"/>' for i, s in enumerate(sequencia))
    return f'<svg class="parede" data-parede="{nome}" viewBox="0 0 1280 320" role="img" aria-label="{e(alt)}">{u}</svg>'


def regua():
    """A régua que une os capítulos 4 a 6: doze meses, com gota na estação chuvosa."""
    b = "".join(f'<span>{usa("vao-chuva" if m in CHUVA else "bloco", "mes")}<abbr title="{n}">{n[0].upper()}</abbr><i>{n[:3]}</i></span>' for m, n in enumerate(MESES, 1))
    return f'<div class="regua" aria-hidden="true">{b}</div>'


LEG_CHUVA = f'<span>{usa("vao-chuva")}Estação chuvosa, de fevereiro a maio</span>'


def domingos():
    """Os 52 domingos do ano: (data do domingo, linha do aviso)."""
    saida = []
    for r in ler_csv("data/sprint4/dados/avisos_fins_de_semana_2026.csv"):
        d, m, a = r["fim_de_semana"].split(" e ")[1].split("/")
        saida.append((dt.date(int(a), int(m), int(d)), r))
    return saida


ALTO_DOM = 80


def tira(util):
    """Uma coluna por domingo, na escala de 0 a 100. Sem medida vira linha pontilhada, nunca zero. Caso à parte vira linha cheia."""
    D = domingos()
    n, b, meses = len(D), "", ""
    for i, (d, r) in enumerate(D):
        if r["moradores_ate_1km_pct"]:
            h = float(r["moradores_ate_1km_pct"]) / 100 * ALTO_DOM
            b += f'<rect class="dom" data-dom="{r["fim_de_semana"]}" x="{(i + .14) / n * 100:.2f}%" width="{72 / n:.2f}%" y="{ALTO_DOM - h:.2f}" height="{h:.2f}"/>'
        else:
            classe = "parte" if r["estado"] == "caso_a_parte" else "falta"
            b += f'<line class="{classe}" x1="{(i + .5) / n * 100:.2f}%" x2="{(i + .5) / n * 100:.2f}%" y1="4" y2="{ALTO_DOM}"/>'
        if i == 0 or D[i - 1][0].month != d.month:
            meses += f'<span style="left:{i / n * 100:.2f}%"><abbr title="{MESES[d.month - 1]}">{MESES[d.month - 1][0].upper()}</abbr><i>{MESES[d.month - 1][:3]}</i></span>'
    y = ALTO_DOM - float(util) / 100 * ALTO_DOM
    medidos = [float(r["moradores_ate_1km_pct"]) for _, r in D if r["moradores_ate_1km_pct"]]
    alt = f"Em {len(medidos)} de {n} domingos deu para medir: de {inteiro(min(medidos))} a {inteiro(max(medidos))} em cada 100 moradores. Em dia de semana, {inteiro(util)}"
    return f'<div class="tira"><p><b>Os {n} domingos de {D[0][0].year}, um a um.</b> Linha tracejada: dia de semana, {inteiro(util)}</p><svg height="{ALTO_DOM}" role="img" aria-label="{e(alt)}">{b}<line class="util" x1="0" x2="100%" y1="{y:.1f}" y2="{y:.1f}"/></svg><div class="meses" aria-hidden="true">{meses}</div></div>'


def postos():
    L = ler_csv("data/sprint4/dados/postos_dia_util_x_fim_de_semana.csv")
    util = next(r for r in L if r["grupo"] == "dia_util")
    dom = {r["quando"]: r for r in L if r["fim_de_semana"] == "True"}
    val = [float(r["total"]) for r in dom.values() if r["estado"] == "conta"]
    u, meio, lo, hi = inteiro(util["total"]), inteiro(median(val)), inteiro(min(val)), inteiro(max(val))
    ab, fe = "vao-fora", "porta-fechada"
    p1 = parede([ab] * u + [fe] * (100 - u), "util", f"{u} de 100 portas abertas")
    p2 = parede([ab] * meio + [fe] * (100 - meio), "dom", f"{meio} de 100 portas abertas. Em metade dos domingos, foram {meio} ou menos")
    d = f'''<div class="fachada"><div><p class="rot"><b>{u} em 100</b> <span>de segunda a sexta</span></p>{p1}</div>
<div><p class="rot"><b>{meio} em 100</b> <span>ou menos, em metade dos domingos</span></p>{p2}</div></div>{tira(util["total"])}'''
    A = domingos()
    conta = lambda estado: sum(r["estado"] == estado for _, r in A)
    sem_aviso, sem_nomes, partes = conta("sem_aviso"), conta("conta_sem_nomes"), [r for _, r in A if r["estado"] == "caso_a_parte"]
    assert len(val) + sem_aviso + sem_nomes + len(partes) == len(A)
    falta = f"Não achamos o aviso ({sem_aviso})" + (f" ou os nomes dos postos ({sem_nomes})" if sem_nomes else "")
    leg = (f'<span>{usa(ab)}Tem posto aberto a até 1 km</span><span>{usa(fe)}Não tem</span>'
           f'<span><svg class="i fundo" aria-hidden="true"><line class="falta" x1="50%" x2="50%" y1="2" y2="22"/></svg>{falta}</span>'
           + "".join(f'<span><svg class="i fundo" aria-hidden="true"><line class="parte" x1="50%" x2="50%" y1="2" y2="22"/></svg>{e(r["ocasiao"].split(";")[0])}, fora da conta: {e(r["servico"])}</span>' for r in partes))
    pct = lambda v: num(v, 1) + "%"
    linhas = [[util["quando"], util["postos_abertos"], pct(util["total"]), pct(util["renda_1_menor"]), pct(util["renda_5_maior"]), ""]]
    for _, r in A:
        c = dom.get(r["fim_de_semana"])
        if r["estado"] == "caso_a_parte":
            linhas.append([r["fim_de_semana"], f'{r["postos_fora_da_conta"]}, fora da conta', f'{pct(r["caso_a_parte_pct"])}, fora da conta', "", "", r["ocasiao"]])
            continue
        nada = "não medimos: faltam os nomes" if r["postos_no_domingo"] else "não achamos"
        linhas.append([r["fim_de_semana"], r["postos_no_domingo"] or "não achamos", *([pct(c[k]) for k in ("total", "renda_1_menor", "renda_5_maior")] if c else [nada, "", ""]), r["ocasiao"]])
    tab = tabela(["Quando", "Postos no domingo", "Moradores com um a até 1 km", "Menor renda", "Maior renda", "Ocasião"], linhas, "Moradores com posto anunciado como aberto a até 1 km")
    sub = f"Cada porta é 1 em cada 100 moradores. Nos {len(val)} domingos medidos, foram de {lo} a {hi}."
    assert hi < 25 and u > 75  # se mudar, o título precisa mudar
    return dict(titulo="O posto é perto de segunda a sexta. No domingo, para poucos", id="postos", ficha="S4-DADOS-04", desenho=d, legenda=leg, tabela=tab, sub=sub, csv="postos_dia_util_x_fim_de_semana.csv")


def salas():
    L = [r for r in ler_csv("data/sprint4/calor/escolas_climatizacao_2024_2025.csv")]
    m = next(r for r in L if r["ano"] == "2025" and r["rede"] == "Municipal")
    # Direto da contagem: arredondar o 25,5% já arredondado daria um bloco a mais.
    n = inteiro(100 * int(m["salas_climatizadas"]) / int(m["salas_utilizadas"]))
    d = parede(["vao-refrescar"] * n + ["vao-calor"] * (100 - n), "salas", f"{n} de 100 salas climatizadas")
    d = f'<p class="rot"><b>{n} em 100</b> salas eram climatizadas</p>{d}'
    leg = f'<span>{usa("vao-refrescar")}Sala climatizada</span><span>{usa("vao-calor")}Sala sem climatização</span>'
    tab = tabela(["Rede e ano", "Salas usadas", "Salas climatizadas", "Parte das salas", "Escolas com ao menos uma"],
                 [[f'{r["rede"]}, {r["ano"]}', num(r["salas_utilizadas"]), num(r["salas_climatizadas"]), num(r["pct_salas_clim"], 1) + "%", num(r["pct_esc_ge1_clim"], 1) + "%"] for r in L if r["rede"] in ("Municipal", "Estadual", "Privada")],
                 "Salas climatizadas em Fortaleza, por rede")
    assert 22 < n < 28
    return dict(titulo="Só cerca de um quarto das salas municipais era climatizado em 2025", id="salas", ficha="S4-CALOR-01", desenho=d, legenda=leg, tabela=tab, sub="Cada bloco é 1 em cada 100 salas usadas pela rede municipal em 2025.", csv="escolas_climatizacao_2024_2025.csv")


MOMENTOS = [("ter_15h", "Terça, 15h"), ("ter_20h", "Terça, 20h"), ("sab_15h", "Sábado, 15h"), ("dom_15h", "Domingo, 15h")]
TETO = 25  # fim do eixo, em % dos moradores


def refugios():
    L = [r for r in ler_csv("data/sprint4/dados/refugios_por_horario_x_renda.csv") if r["conjunto"] == "só cobertos, sem postos" and r["distancia_m"] == "1000"]
    pega = lambda m, f: next(r for r in L if r["momento"] == m and r["faixa"] == f)
    todos = json.loads((DADOS / "dados/resumo_refugios.json").read_text(encoding="utf-8"))["todos_abertos_1000"]["total"]
    x = lambda v: f"{float(v) / TETO * 100:.2f}%"
    linhas, tab = "", []
    for m, nome in MOMENTOS:
        a, b = pega(m, "min"), pega(m, "max")
        lo, hi = float(a["total"]), float(b["total"])
        rot = f"{num(lo)}%" if inteiro(lo) == inteiro(hi) else f"{num(lo)}% a {num(hi)}%"
        faixa = f'<rect class="talvez" x="{x(lo)}" width="{x(hi - lo)}" y="6" height="28"/>' if hi > lo else ""
        linhas += f'<li><span class="nome">{nome}</span><span class="val">{rot}</span><svg class="trilho" height="40" aria-hidden="true"><line class="eixo" x1="0" x2="0" y1="0" y2="40"/><rect class="certo" data-ref="{m}" x="0" width="{x(lo)}" y="6" height="28"/>{faixa}<line class="ref" x1="{x(todos)}" x2="{x(todos)}" y1="0" y2="40"/></svg></li>'
        quantos = a["lugares"] if a["lugares"] == b["lugares"] else f'{a["lugares"]} a {b["lugares"]}'
        tab.append([nome, quantos, rot])
    tab.append(["Se todos abrissem", todos_lugares(), f"{num(todos)}%"])
    d = f'<p class="marca-ref" style="--x:{x(todos)}"><span>Se todos abrissem: <b>{num(todos)}%</b></span></p><ul class="barras">{linhas}</ul>'
    leg = '<span><svg class="i" aria-hidden="true"><rect class="certo" width="100%" height="100%"/></svg>Abertura confirmada</span><span><svg class="i" aria-hidden="true"><rect class="talvez" width="100%" height="100%"/></svg>Pode estar aberto: horário incerto</span>'
    assert float(pega("dom_15h", "max")["total"]) < 10
    return dict(titulo="No domingo, poucos têm um lugar coberto aberto por perto", id="refugios", ficha="S4-DADOS-05", desenho=d, legenda=leg, tabela=tabela(["Quando", "Lugares abertos", "Moradores com um a até 1 km"], tab, "Lugares públicos, gratuitos e cobertos, sem contar os postos"),
                sub=f"Parte dos moradores com um lugar coberto aberto a até 1 km, em linha reta. A escala vai de 0 a {TETO}%.", csv="refugios_por_horario_x_renda.csv")


def todos_lugares():
    return json.loads((DADOS / "dados/resumo_refugios.json").read_text(encoding="utf-8"))["lugares_cobertos"]


def tem_agua(r):
    t = (r["trecho"] + " ").lower()
    return "água" in t or "hidrata" in t


# Siglas do protocolo em palavras comuns. Sentido conferido no PDF: ZEIS (p. 33), casas de repouso (p. 42),
# AGEFIS, que faz a inspeção presencial (p. 41 e 42), e equipe de desastres da Saúde (p. 39 e 60).
COMUM = {
    "Educação (SME)": "Educação",
    "Saúde: postos (UAPS)": "Postos de saúde",
    "Saúde do Trabalhador": "Saúde do trabalhador",
    "Ponto focal das ZEIS": "Contato da Prefeitura com essas áreas",
    "Vigilância Sanitária e AGEFIS": "Vigilância sanitária e fiscalização",
    "Saúde (VIGIDESASTRES) articula a Assistência Social": "Equipe de desastres da Saúde chama a assistência social",
    "Articulação das ZEIS": "Contato da Prefeitura com essas áreas",
    "Saúde (VIGIDESASTRES) apoia": "Equipe de desastres da Saúde apoia",
    "lideranças comunitárias (voluntárias)": "lideranças voluntárias de áreas de moradia popular",
    "idosos em instituições (ILPI)": "idosos em casas de repouso",
    "comunidades das ZEIS atingidas": "áreas de moradia popular atingidas",
}
COLCHETE = {"ILPI": "ILPI [casas de repouso para idosos]", "ZEIS": "ZEIS [áreas de moradia popular]", "SDHDS": "SDHDS, secretaria municipal"}


def comum(texto):
    novo = COMUM.get(texto, texto)
    assert not re.search(r"[A-Z]{3,}", novo), f"sigla sem tradução: {texto}"
    return novo


def explicar(trecho):
    """Citação do protocolo: a sigla fica e o sentido vai entre colchetes."""
    return re.sub(r"\b(ILPI|ZEIS)\b", lambda m: COLCHETE[m[1]], trecho)


def escada(fs):
    L = [{**r, "quem_age": comum(r["quem_age"]), "para_quem": comum(r["para_quem"])} for r in ler_csv("data/sprint4/social/protocolo_niveis_acoes.csv")]
    passos = ""
    for n in "12345":
        itens = "".join(f'<li>{usa("vao-chuva") if tem_agua(r) else ""}<span><b>{e(r["para_quem"][0].upper() + r["para_quem"][1:])}</b> {e(r["quem_age"])}</span></li>' for r in L if r["nivel"] == n)
        extra = f'<p class="dias">Em 2026: {num(fs["S4-SOCIAL-03"]["valor"])} dia</p>' if n == "5" else ""
        passos += f'<li style="--n:{n}"><div class="na-sombra"><p class="nivel">Nível {n}</p><ul>{itens}</ul>{extra}</div></li>'
    d = f'<ol class="escada" data-escada>{passos}</ol><p class="rua">{usa("porta-fechada")}<span><b>Quem vive na rua</b> está entre os grupos prioritários, mas não é citado em nenhuma ação dos cinco níveis.</span></p>'
    leg = f'<span>{usa("vao-chuva")}A ação fala em água ou hidratação</span><span>Áreas de moradia popular: as que o Plano Diretor reconhece como zonas especiais.</span>'
    tab = tabela(["Nível", "Para quem", "Quem age", "O que diz o texto", "Página"], [[r["nivel"], r["para_quem"], r["quem_age"], explicar(r["trecho"]), r["pagina_impressa"]] for r in L], "Ações do protocolo de calor que lemos, por nível")
    assert any(r["nivel"] == "1" and r["para_quem"] == "estudantes" and tem_agua(r) for r in L)
    assert [r["nivel"] for r in L if "pontos públicos" in r["trecho"]] == ["5"]
    return dict(titulo="A água chega à escola no nível 1. Aos pontos públicos, só no 5", id="escada", ficha="S4-SOCIAL-01", desenho=d, legenda=leg, tabela=tab, sub="Para quem é cada ação e quem age, do nível mais leve ao mais grave. Protocolo de novembro de 2026.", csv="protocolo_niveis_acoes.csv")


def limpeza():
    L = ler_csv("data/sprint4/chuva/limpeza_canais_comparativo.csv")
    v = [int(r["orc_2025_conclusoes_ano"]) for r in L]
    alto = max(-(-x // 5) for x in v)
    cols = ""
    for m, x in enumerate(v, 1):
        q = "".join(f'<rect x="{i % 5 * 10 + 1}" y="{(alto - 1 - i // 5) * 10 + 1}" width="8" height="8"/>' for i in range(x))
        cols += f'<li class="{"agua" if m in CHUVA else ""}"><span class="so-leitor">{MESES[m - 1]}: </span><b>{x}</b><svg data-limpeza="{m}" viewBox="0 0 50 {alto * 10}" aria-hidden="true">{q}</svg></li>'
    d = f'<div class="doze"><ol class="pilhas">{cols}</ol>{regua()}</div>'
    leg = f'<span><svg class="i" viewBox="0 0 24 24" aria-hidden="true"><rect class="tijolo" x="6" y="6" width="12" height="12"/></svg>Uma limpeza concluída</span>{LEG_CHUVA}'
    cols_ano = ("orc_2024_conclusoes", "orc_2025_conclusoes_ano", "orc_2026_conclusoes_ate_29dez")
    vazios = [MESES[i] for i, r in enumerate(L) if int(r[cols_ano[2]]) == 0]
    nota = f"Em {', '.join(vazios[:-1])} e {vazios[-1]} de 2026, a fonte não traz nenhuma limpeza concluída. Pode ser atraso no registro, e não falta de limpeza." if len(vazios) > 1 else ""
    tab = tabela(["Mês", "2024", "2025", "2026, até 29/12"], [[MESES[i].capitalize(), *(r[c] if int(r[c]) else "nenhuma registrada" for c in cols_ano)] for i, r in enumerate(L)] + [["Total"] + [str(sum(int(r[c]) for r in L)) for c in cols_ano]], "Limpezas de canais e lagoas concluídas por mês", nota)
    assert sum(v[m - 1] for m in CHUVA) * 2 > sum(v)
    return dict(titulo="Em 2025, mais da metade das limpezas terminou já na estação chuvosa", id="limpeza", ficha="S4-CHUVA-03", desenho=d, legenda=leg, tabela=tab, sub=f"Cada quadrado é uma das {sum(v)} limpezas de canal ou lagoa concluídas em 2025, no mês em que terminou.", csv="limpeza_canais_comparativo.csv")


ALTO, MAXPCT = 96, 30


def doencas():
    L = ler_csv("data/sprint4/saude/calendario.csv")
    y = lambda p: f"{float(p) / MAXPCT * ALTO:.1f}"
    linhas, tab = "", []
    for nome in ("Leptospirose", "Diarreia", "Dengue", "Chikungunya"):
        rs = sorted((r for r in L if r["doenca"] == nome), key=lambda r: int(r["mes"]))
        soma = sum(float(r["media_pct"]) for r in rs if int(r["mes"]) in CHUVA)
        assert soma > 50
        b = f'<rect class="tempo" x="{100 / 12:.3f}%" width="{100 / 3:.3f}%" y="0" height="{ALTO}"/>'
        for r in rs:
            m = int(r["mes"])
            h, a, z = float(y(r["media_pct"])), float(y(r["p25"])), float(y(r["p75"]))
            b += f'<rect class="{"b agua" if m in CHUVA else "b"}" data-doenca="{nome}-{m}" x="{(m - 1 + .14) / 12 * 100:.2f}%" width="{.72 / 12 * 100:.2f}%" y="{ALTO - h:.1f}" height="{h:.1f}"/>' + "".join(f'<line class="{k}" x1="{(m - .5) / 12 * 100:.2f}%" x2="{(m - .5) / 12 * 100:.2f}%" y1="{ALTO - z:.1f}" y2="{ALTO - a:.1f}"/>' for k in ("halo", "faixa"))
        igual = ALTO - 100 / 12 / MAXPCT * ALTO
        linhas += f'<li><p><b>{nome}</b> <span>{num(soma, 1).removesuffix(",0")}% de fevereiro a maio</span></p><svg height="{ALTO}" aria-hidden="true">{b}<line class="ref" x1="0" x2="100%" y1="{igual:.1f}" y2="{igual:.1f}"/><line class="eixo" x1="0" x2="100%" y1="{ALTO}" y2="{ALTO}"/></svg></li>'
        tab += [[f"{nome}, {MESES[int(r['mes']) - 1]}", num(r["media_pct"], 1) + "%", f'{num(r["p25"], 1)}% a {num(r["p75"], 1)}%'] for r in rs]
    d = f'<div class="doze">{regua()}<ul class="doencas">{linhas}</ul></div>'
    leg = '<span><svg class="i" aria-hidden="true"><rect class="b agua" x="25%" width="50%" height="100%"/></svg>Média do mês</span><span><svg class="i" aria-hidden="true"><line class="faixa" x1="50%" x2="50%" y1="2" y2="22"/></svg>Faixa da metade central dos anos</span><span><svg class="i" aria-hidden="true"><line class="ref" x1="0" x2="100%" y1="50%" y2="50%"/></svg>' + num(100 / 12, 1) + '%: se todo mês fosse igual</span>' + LEG_CHUVA
    return dict(titulo="As quatro doenças pesam mais de fevereiro a maio", id="doencas", ficha="S4-SAUDE-01", desenho=d, legenda=leg, tabela=tabela(["Doença e mês", "Média", "Faixa"], tab, "Parte dos registros do ano em cada mês, de 2015 a 2025"),
                sub="Que parte dos registros do ano cai em cada mês. Média de 2015 a 2025.", csv="calendario.csv")


T0, T1 = dt.date(2026, 1, 1), dt.date(2028, 12, 31)


def pos(d):
    return (d - T0).days / (T1 - T0).days * 100


def obras(hoje):
    L = sorted(ler_csv("data/sprint4/gasto/obras.csv"), key=lambda r: r["fim_previsto"])
    D = dt.date.fromisoformat
    chuvas = [(dt.date(a, 2, 1), dt.date(a, 5, 31)) for a in (2026, 2027, 2028)]
    fundo = "".join(f'<rect class="tempo" x="{pos(a):.2f}%" width="{pos(b) - pos(a):.2f}%" y="0" height="100%"/>' for a, b in chuvas)
    proxima = chuvas[1][0]
    linhas, tab = "", []
    br = lambda d: f"{MESES[d.month - 1][:3]}. {d.year}" if d.month != 5 else f"maio {d.year}"
    for r in L:
        a, b = D(r["inicio"]), D(r["fim_previsto"])
        antes = b < proxima
        linhas += f'<li class="{"antes" if antes else ""}"><p><span>{e(r["obra"])}</span> <b>{br(b)}{", antes da chuva" if antes else ""}</b></p><svg height="22" aria-hidden="true">{fundo}<rect class="obra" data-obra="{r["inicio"]}|{r["fim_previsto"]}" x="{pos(a):.2f}%" width="{pos(b) - pos(a):.2f}%" y="4" height="14"/><line class="halo" x1="{pos(hoje):.2f}%" x2="{pos(hoje):.2f}%" y1="0" y2="22"/><line class="hoje" x1="{pos(hoje):.2f}%" x2="{pos(hoje):.2f}%" y1="0" y2="22"/></svg></li>'
        tab.append([r["obra"], a.strftime("%d/%m/%Y"), b.strftime("%d/%m/%Y"), "sim" if antes else "não"])
    topo = "".join(f'<span style="left:{pos(a):.2f}%;width:{pos(b) - pos(a):.2f}%">{usa("vao-chuva")}<b>{a.year}</b></span>' for a, b in chuvas)
    d = f'<div class="gantt"><div class="topo" aria-hidden="true">{topo}</div><ol>{linhas}</ol></div>'
    leg = f'<span><svg class="i" aria-hidden="true"><rect class="obra" y="6" width="100%" height="12"/></svg>Do início ao fim previsto</span><span class="antes"><svg class="i" aria-hidden="true"><rect class="obra" y="6" width="100%" height="12"/></svg>Fim antes da chuva</span><span><svg class="i" aria-hidden="true"><line class="hoje" x1="50%" x2="50%" y1="0" y2="24"/></svg>Data da consulta, {hoje.strftime("%d/%m/%Y")}</span>{LEG_CHUVA}'
    n = sum(l[3] == "sim" for l in tab)
    assert n == 1
    return dict(titulo=f"Só uma das {len(L)} obras deve acabar antes da chuva de {proxima.year}", id="obras", ficha="S4-GASTO-01", desenho=d, legenda=leg, tabela=tabela(["Obra", "Início", "Fim previsto", "Antes da chuva de 2027"], tab, "Obras com drenagem iniciadas em 2026"),
                sub=f"As {len(L)} obras com drenagem iniciadas em 2026. A data é o fim previsto no cadastro.", csv="obras.csv")

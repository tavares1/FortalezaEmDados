# /// script
# requires-python = ">=3.11"
# dependencies = ["datasus-dbc==0.1.3", "numpy==2.2.1"]
# ///
"""Calcula os números da frente S4-saude a partir de raw/ e grava só agregados.

As tabelas completas ficam em raw/completo/, fora do git. publicar() grava as de uso público:
contagem de 1 a 9 vira "<10", e o número que deixaria refazer essa conta vira "oculto" ou sai.

Uso: uv run scripts/sprint4/saude/02_calcular.py
"""
import csv, html, json, math, re
from concurrent.futures import ProcessPoolExecutor
from datetime import date, timedelta
import numpy as np
from comum import BASE, CAPITAIS, FOR, RAW, ler, wilson

ANOS = range(2015, 2026)          # anos completos e encerrados
LEP = range(2015, 2025)           # leptospirose: só arquivos finais
r1 = lambda x: round(float(x), 1)


COMPLETO = RAW / "completo"
TAB = {}                          # tabelas completas, por nome


def grava(nome, linhas, pasta=COMPLETO):
    TAB.setdefault(nome, linhas)
    with open(pasta / nome, "w", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, linhas[0].keys()); w.writeheader(); w.writerows(linhas)


# ---------- o que pode sair ----------
POUCO, OCULTO, NA_SOMA = "<10", "oculto", "só na soma"
pouco = lambda x: 1 <= x <= 9


def publicar(R):
    """Oculta contagens de 1 a 9, de forma direta e por subtração, porcentagem ou outra tabela."""
    P = {n: [dict(x) for x in L] for n, L in TAB.items() if n != "leptospirose_por_ano.csv"}   # quase todos os anos têm menos de 10 mortes
    # Leptospirose tem poucos casos por ano: o menor e o maior mês devolvem a contagem do mês.
    for x in P["calendario.csv"]:
        if x["doenca"] == "Leptospirose": x |= {"p25": math.floor(x["p25"] + .5), "p75": math.floor(x["p75"] + .5), "menor": OCULTO, "maior": OCULTO}
    tela = {x["ano"]: sum(v for k, v in x.items() if k != "ano") for x in P["diarreia_quem_notifica.csv"]}
    for x in P["calendario_por_ano.csv"]:
        # A média dos anos devolveria os dois anos com menos de 10: a coluna sai inteira nesta doença.
        if x["doenca"] == "Leptospirose": x["fev_mai_pct"] = OCULTO
        if x["doenca"] == "Diarreia" and pouco(abs(x["casos"] - tela[x["ano"]])): x["casos"] = OCULTO   # duas telas quase iguais
    for x in P["diarreia_quem_notifica.csv"]:
        x |= {k: POUCO for k, v in x.items() if k != "ano" and pouco(v)}
    G = []
    for x in P["diarreia_gravidade.csv"]:   # só porcentagens; com célula pequena, a parte maior também some
        q = ("plano_a", "plano_b", "plano_c", "sem_plano"); tem = any(pouco(x[k]) for k in q)
        G.append({"ano": x["ano"], **{k + "_pct": POUCO if pouco(x[k]) else OCULTO if tem and k == "plano_a" else r1(100 * x[k] / x["registros"]) for k in q},
                  "menores_de_5_pct": x["menores_de_5_pct"]})
    P["diarreia_gravidade.csv"] = G
    C = []
    for x in P["leptospirose_capitais.csv"]:
        y = {k: v for k, v in x.items() if not k.startswith("int_")}
        if pouco(x["mortes"]): y |= {"mortes": POUCO, "letalidade": OCULTO, "ic_menor": OCULTO, "ic_maior": OCULTO}
        if pouco(x["casos"] - x["int_casos"]): y["internados_pct"] = OCULTO
        C.append(y)
    P["leptospirose_capitais.csv"] = sorted(C, key=lambda x: -x["letalidade"] if x["letalidade"] != OCULTO else 0)
    L = R["leptospirose"]; inter = L["fortaleza_internados"]["casos"]
    P["leptospirose_tempos.csv"] = [x | {"casos_com_data": OCULTO if pouco(x["casos"] - x["casos_com_data"]) or (x["lugar"] == "Fortaleza" and pouco(inter - x["casos_com_data"])) else x["casos_com_data"]}
        for x in P["leptospirose_tempos.csv"] if x["intervalo"].endswith("atendimento") or not x["lugar"].startswith("Fortaleza,")]
    # Código de calor só para Fortaleza e para a soma das outras: valor por capital, mesmo zero, estreitaria os demais.
    K = R["calor"]; outras = [x for x in P["calor_mortes_capitais.csv"] if x["capital"] != "Fortaleza"]
    for x in outras: x["com_codigo_de_calor"] = NA_SOMA
    P["calor_mortes_capitais.csv"].append({"capital": f"Outras {len(outras)} capitais somadas", "mortes": K["outras"][0], "com_codigo_de_calor": POUCO})
    for n, linhas in P.items(): grava(n, linhas, BASE)

    total = K["outras"][1]
    assert pouco(total) and total * K["fortaleza"][0] / K["outras"][0] < 1
    cal = {d: {k: v for k, v in x.items() if d != "Leptospirose" or "_sem_" not in k} for d, x in R["calendario"].items()}
    S = {"calendario": cal, "diarreia": {k: R["diarreia"][k] for k in ("registros", "plano_a_pct")},
         "leptospirose": {**{k: L[k] for k in ("fortaleza", "brasil", "demais_capitais", "resto_do_ceara", "so_exame", "so_desfecho_conhecido", "homens_pct")},
             "demais_capitais_sem_rio_branco_pct_aproximado": round(L["demais_capitais_sem_rio_branco"]["letalidade"]),
             **{p: {k: L[p][k] for k in ("fortaleza", "brasil")} for p in ("2015_2019", "2020_2024")},
             "atendimento_no_dia_da_internacao_pct": L["atendimento_no_dia_da_internacao"]["pct"]},
         "calor": {k: K[k] for k in ("fortaleza", "capitais", "ceara_inteiro", "fortaleza_2026_parcial", "ultima_morte_2026")} |
                  {"outras": [K["outras"][0], POUCO], "esperado_se_como_as_outras": "menos de 1"}}
    (BASE / "resultados.json").write_text(json.dumps(S, ensure_ascii=False, indent=1), encoding="utf8")


# ---------- calendário ----------
def simda(arq):
    """12 totais mensais da linha TOTAL, conferidos com o total do ano."""
    t = (RAW / arq).read_text("utf8", "replace")
    t = re.sub(r"(?is)<(script|style|select).*?</\1>", "", t)
    for l in re.findall(r"(?is)<tr.*?</tr>", t):
        c = [html.unescape(re.sub("<[^>]+>", " ", x)).split() for x in re.findall(r"(?is)<t[hd][^>]*>.*?</t[hd]>", l)]
        if c and c[0] and c[0][0] == "TOTAL" and len(c) >= 14:
            v = [int(x[0]) for x in c[1:14]]
            assert sum(v[:12]) == v[12], (arq, v)
            return v[:12]
    raise ValueError(arq)


def simda_js(arq):
    """Dengue: a tela traz a tabela em `var dados`, com os nomes na mesma ordem."""
    t = (RAW / arq).read_text("utf8", "replace")
    dados = json.loads(re.search(r"var dados =\s*(\[\[.*?\]\])", t, re.S)[1])
    nomes = re.findall(r"'([^']+)'", re.search(r"\['FORTALEZA'.*?\]|\[[^\[\]]*'FORTALEZA'[^\[\]]*\]", t, re.S)[0])
    v = [int(x) for x in dados[nomes.index("FORTALEZA")][:12]]
    assert len(v) == 12 and sum(v) > 0, arq
    return v


def tabela(arq):
    """Linhas de tabela como listas de texto; números repetidos na célula viram um só."""
    t = re.sub(r"(?is)<(script|style|select).*?</\1>", "", (RAW / arq).read_text("utf8", "replace"))
    out = []
    for l in re.findall(r"(?is)<tr.*?</tr>", t):
        c = [" ".join(html.unescape(re.sub("<[^>]+>", " ", x)).split()) for x in re.findall(r"(?is)<t[hd][^>]*>.*?</t[hd]>", l)]
        if c: out.append([c[0]] + [x.split()[0] if x else "" for x in c[1:]])
    return out


def linha_fortaleza(arq):
    c = next(c for c in tabela(arq) if c[0] == "FORTALEZA"); v = [int(x) for x in c[1:14]]
    assert sum(v[:12]) == v[12], arq
    return v[:12]


def telas_simda():
    """Diarreia por gravidade, idade e serviço; leptospirose por serviço e contra o SINAN."""
    plano, serv, inv, ls = [], [], {}, {}
    for a in ANOS:
        v = [int(x) for x in next(c for c in tabela(f"diarreia_plano_{a}.html") if c[0].startswith("TOTAL"))[1:12]]
        assert abs(sum(v[:4]) - v[4]) <= 5 and v[4] == v[10] and abs(sum(v[5:10]) - v[4]) <= 5, (a, v)
        plano.append({"ano": a, "registros": v[4], "plano_a": v[0], "plano_b": v[1], "plano_c": v[2], "sem_plano": v[3],
                      "menores_de_5_pct": r1(100 * (v[5] + v[6]) / v[4]) if min(v[5] + v[6], v[4] - v[5] - v[6]) >= 10 else "oculto", "plano_a_pct": r1(100 * v[0] / v[4])})
        q = {"hospital_municipal": 0, "hospital_estadual_ou_federal": 0, "posto": 0, "outros": 0}
        for c in tabela(f"diarreia_servico_{a}.html"):
            if len(c) > 13 and c[13].isdigit() and not c[0].startswith("TOTAL"):
                k = "hospital_municipal" if "MUNICIPAL" in c[0] else "hospital_estadual_ou_federal" if "ESTADUAL" in c[0] else "posto" if "UAPS" in c[0] else "outros"
                q[k] += int(c[13])
            elif len(c) > 13 and c[0].startswith("TOTAL"): geral = int(c[13])
        assert sum(q.values()) == geral, (a, "diarreia por serviço", q, geral)
        serv.append({"ano": a, **q})
        c = next(c for c in tabela(f"leptospirose_investigacao_{a}.html") if c[0] == "FORTALEZA"); inv[a] = (int(c[1]), int(c[7]))
        # Hospital estadual e federal vêm em grupo (título, unidades, TOTAL); os outros tipos, em uma linha só.
        grupo, soma, geral = False, 0, None
        for c in tabela(f"leptospirose_servico_{a}.html"):
            if len(c) == 1: grupo = True
            elif c[0] == "TOTAL GERAL": geral = int(c[1])
            elif len(c) > 5 and c[1].isdigit() and (c[0].startswith("TOTAL ") or not grupo):
                k = c[0].removeprefix("TOTAL "); ls[k] = ls.get(k, 0) + int(c[1]); soma += int(c[1]); grupo = False
        assert soma == geral, (a, "leptospirose por serviço", soma, geral)
    return plano, serv, inv, ls


def furado(v):
    """Ano com mês faltando: 500 casos ou mais e um mês com menos de um quinto dos dois vizinhos."""
    return sum(v) >= 500 and any(v[i] < min(v[i - 1], v[i + 1]) / 5 for i in range(1, 11))


def resumo(nome, por_ano):
    fora = [a for a in ANOS if furado(por_ano[a])]
    anos = [a for a in ANOS if a not in fora]
    A = np.array([por_ano[a] for a in anos], float)
    P = 100 * A / A.sum(1, keepdims=True)
    cal = [{"doenca": nome, "mes": i + 1, "media_pct": r1(P[:, i].mean()), "p25": r1(np.percentile(P[:, i], 25)),
            "p75": r1(np.percentile(P[:, i], 75)), "menor": r1(P[:, i].min()), "maior": r1(P[:, i].max()),
            "anos": len(A)} for i in range(12)]
    anual = [{"doenca": nome, "ano": a, "casos": int(A[k].sum()), "fev_mai_pct": r1(P[k, 1:5].sum()),
              "mes_pico": int(A[k].argmax()) + 1} for k, a in enumerate(anos)]
    fm = P[:, 1:5].sum(1)
    s4 = [k for k, a in enumerate(anos) if not 2020 <= a <= 2023]
    sem = [k for k, a in enumerate(anos) if a not in (2020, 2021)]
    return cal, anual, {"fev_mai_media": r1(fm.mean()), "fev_mai_menor": r1(fm.min()), "fev_mai_maior": r1(fm.max()),
        "fev_mai_sem_2020_2021": r1(fm[sem].mean()), "anos_acima_de_um_terco": int((fm > 100 / 3).sum()),
        "anos_pico_fev_mai": sum(2 <= x["mes_pico"] <= 5 for x in anual), "fev_mai_sem_2020_a_2023": r1(fm[s4].mean()), "anos_retirados": fora, "anos": len(A), "casos": int(A.sum())}


# ---------- leptospirose ----------
CL = ["ID_MN_RESI", "SG_UF", "CLASSI_FIN", "EVOLUCAO", "ATE_HOSP", "CRITERIO", "DT_SIN_PRI", "DT_NOTIFIC", "CLI_DT_ATE",
      "ATE_DT_INT", "NU_IDADE_N", "CS_SEXO"] + ["ANT_CB_" + x for x in "LAM CRI CAI FOS SIN PLA COR ROE GRA TER LIX".split()]


def lepto(a):
    d = ler(f"LEPTBR{a % 100}", CL)
    k = d["CLASSI_FIN"] == "1"
    d = {c: v[k] for c, v in d.items()}
    d["ano"] = np.full(k.sum(), a)
    return d


def dias(a, b):
    out = []
    for x, y in zip(a, b):
        try:
            n = (date(int(y[:4]), int(y[4:6]), int(y[6:])) - date(int(x[:4]), int(x[4:6]), int(x[6:]))).days
            out.append(n if 0 <= n <= 180 else np.nan)
        except ValueError:
            out.append(np.nan)
    return np.array(out, float)


def let(ob, k):
    n, x = int(k.sum()), int((ob & k).sum()); i = wilson(x, n)
    return {"casos": n, "mortes": x, "letalidade": r1(100 * x / n), "ic_menor": r1(i[0]), "ic_maior": r1(i[1])}


# ---------- mortes ----------
CO = ["CODMUNRES", "CAUSABAS", "LINHAA", "LINHAB", "LINHAC", "LINHAD", "LINHAII", "DTOBITO"]


def obitos(nome):
    d = ler(nome, CO); s = d["CAUSABAS"].astype("U200")
    for c in CO[2:7]:
        s = np.char.add(np.char.add(s, "|"), d[c])
    tem = lambda c: np.char.find(s, c) >= 0
    cal = tem("T67") | tem("X30"); a27 = np.char.startswith(d["CAUSABAS"], "A27")
    res = {m: [int((q := d["CODMUNRES"].astype("U6") == m).sum()), int((q & cal).sum()), int((q & a27).sum())]
           for m in CAPITAIS if (d["CODMUNRES"].astype("U6") == m).any()}
    q = d["CODMUNRES"].astype("U6") == FOR
    ult = max((x[4:] + x[2:4] for x in d["DTOBITO"][q]), default="") if q.any() else ""
    return nome, res, len(s), int(cal.sum()), ult


def main():
    R = {}; COMPLETO.mkdir(exist_ok=True)
    sim = [f"DOCE{a}" for a in ANOS] + ["DOCE2026"] + sorted(p.stem for p in RAW.glob("DO*.dbc") if not p.stem.startswith("DOCE"))
    with ProcessPoolExecutor(6) as ex:
        L = list(ex.map(lepto, LEP)); L25 = ex.submit(lepto, 2025)
        O = list(ex.map(obitos, sim))
        L25 = L25.result()

    # 1 calendário
    lm = {}
    for d in L + [L25]:
        k = d["ID_MN_RESI"] == FOR; v = [0] * 12
        for x in d["DT_SIN_PRI"][k]:
            if x: v[int(x[4:6]) - 1] += 1
        lm[int(d["ano"][0])] = v
    B = {"Leptospirose": lm, "Diarreia": {a: simda(f"diarreia_{a}.html") for a in ANOS},
         "Dengue": {a: simda_js(f"dengue_{a}.html") for a in ANOS}, "Chikungunya": {a: linha_fortaleza(f"chikungunya_{a}.html") for a in ANOS},
         "Escorpião": {a: simda(f"escorpiao_{a}.html") for a in ANOS}}
    cal, anual, R["calendario"] = [], [], {}
    for n, v in B.items():
        c, a, R["calendario"][n] = resumo(n, v); cal += c; anual += a
    grava("calendario.csv", cal); grava("calendario_por_ano.csv", anual)

    plano, serv, inv, ls = telas_simda()
    grava("diarreia_gravidade.csv", plano); grava("diarreia_quem_notifica.csv", serv)
    n = sum(ls.values()); fica = {k: z for k, z in ls.items() if z >= 10 and k != "OUTROS"}
    fica = dict(sorted(fica.items(), key=lambda x: -x[1])) | {"OUTROS SERVIÇOS": n - sum(fica.values())}
    NS = {"UAPS": "Posto de saúde", "UNIDADE PRONTO ATENDIMENTO": "UPA"}
    grava("leptospirose_quem_notifica.csv", [{"servico": NS.get(k, k.capitalize()), "notificados": z, "notificados_pct": r1(100 * z / n)}
                                             for k, z in fica.items()] + [{"servico": "Total", "notificados": n, "notificados_pct": 100.0}])
    t = sum(x["registros"] for x in plano)
    R["diarreia"] = {"registros": t, "plano_a_pct": r1(100 * sum(x["plano_a"] for x in plano) / t), "plano_c": sum(x["plano_c"] for x in plano)}

    # 2 letalidade
    D = {c: np.concatenate([d[c] for d in L]) for c in L[0]}
    F = D["ID_MN_RESI"] == FOR; ob = D["EVOLUCAO"] == "2"; ho = D["ATE_HOSP"] == "1"; T = np.ones(len(F), bool)
    cap = []
    for m, n in CAPITAIS.items():
        k = D["ID_MN_RESI"] == m
        if k.sum() >= 100 and (k & ho).sum() >= 50:
            h = let(ob, k & ho)
            cap.append({"lugar": n, **let(ob, k), "internados_pct": r1(100 * (k & ho).sum() / k.sum()), **{"int_" + x: y for x, y in h.items()}})
    kc = np.isin(D["ID_MN_RESI"], list(CAPITAIS))
    for n, k in (("Demais capitais somadas", kc & ~F), ("Brasil", T)):
        h = let(ob, k & ho); cap.append({"lugar": n, **let(ob, k), "internados_pct": r1(100 * (k & ho).sum() / k.sum()), **{"int_" + x: y for x, y in h.items()}})
    cap.sort(key=lambda x: -x["letalidade"]); grava("leptospirose_capitais.csv", cap)
    lp = {"fortaleza": let(ob, F), "fortaleza_internados": let(ob, F & ho), "brasil": let(ob, T), "brasil_internados": let(ob, ho),
          "demais_capitais": let(ob, kc & ~F), "demais_capitais_internados": let(ob, kc & ~F & ho),
          "demais_capitais_sem_rio_branco": let(ob, kc & ~F & (D["ID_MN_RESI"] != "120040")),
          "resto_do_ceara": let(ob, (D["SG_UF"] == "23") & ~F)}
    fora = [let(ob, F & (D["ano"] != a))["letalidade"] for a in LEP]
    lp["tirando_um_ano"] = [min(fora), max(fora)]
    lp["sem_2016_2018_2019"] = let(ob, F & ~np.isin(D["ano"], [2016, 2018, 2019]))
    for n, i, f in (("2015_2019", 2015, 2019), ("2020_2024", 2020, 2024)):
        q = (D["ano"] >= i) & (D["ano"] <= f)
        lp[n] = {"fortaleza": let(ob, F & q), "brasil": let(ob, q), "fortaleza_internados": let(ob, F & q & ho), "brasil_internados": let(ob, q & ho),
                 "demais_capitais_internados": let(ob, kc & ~F & q & ho)}
    lp["so_exame"] = {"fortaleza": let(ob, F & (D["CRITERIO"] == "1")), "brasil": let(ob, D["CRITERIO"] == "1")}
    conh = np.isin(D["EVOLUCAO"], ["1", "2", "3"]); lp["so_desfecho_conhecido"] = {"fortaleza": let(ob, F & conh), "brasil": let(ob, conh)}
    simf = {n: r[FOR][2] for n, r, *_ in O if FOR in r}
    linhas = [{"ano": a, "confirmados_sinan": int((F & (D["ano"] == a)).sum()), "mortes_sinan": int((F & ob & (D["ano"] == a)).sum()),
               "mortes_sim": simf[f"DOCE{a}"], "confirmados_simda": inv[a][0], "mortes_simda": inv[a][1]} for a in LEP]
    grava("leptospirose_por_ano.csv", linhas)
    ms = sum(x["mortes_sim"] for x in linhas); i = wilson(ms, int(F.sum()))
    lp["outro_caminho_sim"] = {"mortes_sim": ms, "razao": r1(100 * ms / F.sum()), "ic_menor": r1(i[0]), "ic_maior": r1(i[1])}
    lp["mesma_contagem_simda"] = {"anos_iguais": sum(x["confirmados_sinan"] == x["confirmados_simda"] for x in linhas),
        "confirmados_simda": sum(x["confirmados_simda"] for x in linhas), "mortes_simda": sum(x["mortes_simda"] for x in linhas)}
    NOM = dict(zip(CL[12:], ["Água ou lama de enchente", "Criação de animais", "Caixa d'água", "Fossa, caixa de gordura ou esgoto",
        "Local com sinais de roedores", "Plantio ou colheita", "Rio, córrego, lagoa ou represa", "Contato direto com roedor",
        "Armazenamento de grãos", "Terreno baldio", "Lixo ou entulho"]))
    ex_ = [{"exposicao": NOM[c], "fortaleza_pct": r1(100 * (D[c][F] == "1").mean()) if (D[c][F] == "1").sum() >= 10 else "oculto", "brasil_pct": r1(100 * (D[c] == "1").mean())} for c in CL[12:]]
    grava("leptospirose_exposicao.csv", sorted(ex_, key=lambda x: -(x["fortaleza_pct"] if x["fortaleza_pct"] != "oculto" else 0)))
    lp["homens_pct"] = r1(100 * (D["CS_SEXO"][F] == "M").mean())
    R["leptospirose"] = lp

    # 3 tempos
    tp = []
    for n, c in (("Do primeiro sintoma ao atendimento", "CLI_DT_ATE"), ("Do primeiro sintoma à internação", "ATE_DT_INT"), ("Do primeiro sintoma à notificação", "DT_NOTIFIC")):
        x = dias(D["DT_SIN_PRI"], D[c]); ok = ~np.isnan(x)
        for l, k in (("Fortaleza", F), ("Fortaleza, quem morreu", F & ob), ("Fortaleza, demais casos", F & ~ob), ("Demais capitais somadas", kc & ~F), ("Brasil", T)):
            v = x[k & ok]
            tp.append({"intervalo": n, "lugar": l, "casos_com_data": len(v), "casos": int(k.sum()), "mediana_dias": r1(np.median(v)), "p25": r1(np.percentile(v, 25)),
                       "p75": r1(np.percentile(v, 75)), "depois_de_7_dias_pct": r1(100 * (v > 7).mean())})
    grava("leptospirose_tempos.csv", tp)
    j = F & ho & (D["ATE_DT_INT"] != "") & (D["CLI_DT_ATE"] != "")
    lp["atendimento_no_dia_da_internacao"] = {"internados_com_as_duas_datas": int(j.sum()), "pct": r1(100 * (D["CLI_DT_ATE"] == D["ATE_DT_INT"])[j].mean())}

    # 4 calor
    S = {}
    for n, r, *_ in O:
        a = int(n[4:])
        if 2023 <= a <= 2025:
            for m, v in r.items():
                s = S.setdefault(m, [0, 0]); s[0] += v[0]; s[1] += v[1]
    uf = {n[2:4] for n, *_ in O}
    COD = dict(zip("CE AL BA MA PB PE PI RN SE RJ SP RS PA AM MT".split(), "23 27 29 21 25 26 22 24 28 33 35 43 15 13 51".split()))
    S = {m: v for m, v in S.items() if m[:2] in {COD[u] for u in uf}}
    linhas = [{"capital": CAPITAIS[m], "mortes": v[0], "com_codigo_de_calor": v[1]} for m, v in S.items()]
    linhas.sort(key=lambda x: x["capital"]); grava("calor_mortes_capitais.csv", linhas)
    om, oc = sum(v[0] for m, v in S.items() if m != FOR), sum(v[1] for m, v in S.items() if m != FOR)
    smr = [v for m, v in S.items() if m not in (FOR, "330455")]
    f = lambda c, m: (lambda e: {"esperado": round(e, 2), "chance_de_zero_pct": r1(100 * math.exp(-e))})(S[FOR][0] * c / m)
    o26 = next(o for o in O if o[0] == "DOCE2026")
    R["calor"] = {"fortaleza": S[FOR], "outras": [om, oc], "capitais": len(S), "capitais_com_zero": sum(v[1] == 0 for v in S.values()),
                  "se_como_as_outras": f(oc, om), "se_como_as_outras_sem_rio": f(sum(v[1] for v in smr), sum(v[0] for v in smr)),
                  "ceara_inteiro": sum(o[3] for o in O if o[0] in ("DOCE2023", "DOCE2024", "DOCE2025")),
                  "fortaleza_2026_parcial": o26[1][FOR][:2], "ultima_morte_2026": o26[4]}

    (COMPLETO / "resultados.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf8")
    publicar(R)


if __name__ == "__main__":
    main(); print("Tabelas completas em raw/completo/; versões públicas gravadas.")

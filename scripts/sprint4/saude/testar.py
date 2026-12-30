# /// script
# requires-python = ">=3.11"
# dependencies = ["dbfread==2.0.7"]
# ///
"""Refaz os números por outro caminho e confere TUDO o que é publicado.

1. Contas refeitas do bruto: leptospirose por dbfread, linha a linha; mortes por busca
   do código em bytes no registro inteiro (menos CAUSABAS_O, a causa original trocada na
   revisão); calendário pela soma dos bairros e, em dengue e chikungunya, também contra o
   InfoDengue; serviços pela diferença até o total da tela. Não importa 02_calcular.py.
2. Cada célula de cada CSV e cada número de resultados.json é comparado.
3. Textos: cada trecho com número, já com o nome ao lado, é montado com a conta refeita e
   tem de estar na ficha e no report. Número que sobrar no texto sem conferência é erro.
4. Privacidade: nenhuma contagem de 1 a 9 sai, nem direto, nem por total menos partes, por
   porcentagem com denominador publicado ou por outra tabela. Vale para CSVs, JSON, fichas,
   report e docs/sprints/sprint-4/exploracao/SAUDE.md. As tabelas completas ficam em raw/.
Uso: uv run testar.py            confere os arquivos do repositório
     uv run testar.py --plantar  planta vazamentos e erros em cópia temporária e conta os pegos
"""
import csv, html, io, json, math, re, shutil, statistics as st, sys, tempfile
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
from dbfread import DBF, FieldParser

RAIZ = Path(__file__).resolve().parents[3]
BASE, REPORT = RAIZ / "data/sprint4/saude", RAIZ / "reports/sprint4/saude.md"
EXPL = RAIZ / "docs/sprints/sprint-4/exploracao/SAUDE.md"
RAW = BASE / "raw"
FOR, ANOS = "230440", range(2015, 2026)
CAP = {"110020": "Porto Velho", "120040": "Rio Branco", "130260": "Manaus", "140010": "Boa Vista", "150140": "Belém", "160030": "Macapá",
       "172100": "Palmas", "211130": "São Luís", "221100": "Teresina", FOR: "Fortaleza", "240810": "Natal", "250750": "João Pessoa",
       "261160": "Recife", "270430": "Maceió", "280030": "Aracaju", "292740": "Salvador", "310620": "Belo Horizonte", "320530": "Vitória",
       "330455": "Rio de Janeiro", "355030": "São Paulo", "410690": "Curitiba", "420540": "Florianópolis", "431490": "Porto Alegre",
       "500270": "Campo Grande", "510340": "Cuiabá", "520870": "Goiânia", "530010": "Brasília"}
UF15 = "23 27 29 21 25 26 22 24 28 33 35 43 15 13 51".split()
EXP = {"LAM": "Água ou lama de enchente", "SIN": "Local com sinais de roedores", "LIX": "Lixo ou entulho", "ROE": "Contato direto com roedor",
       "CRI": "Criação de animais", "FOS": "Fossa, caixa de gordura ou esgoto", "TER": "Terreno baldio", "COR": "Rio, córrego, lagoa ou represa",
       "CAI": "Caixa d'água", "GRA": "Armazenamento de grãos", "PLA": "Plantio ou colheita"}
TEMPO = {"Do primeiro sintoma ao atendimento": "CLI_DT_ATE", "Do primeiro sintoma à internação": "ATE_DT_INT", "Do primeiro sintoma à notificação": "DT_NOTIFIC"}


class Txt(FieldParser):
    def parse(self, f, d): return d.decode("latin1").strip("\0 ")


def dia(s):
    try: return datetime.strptime(s, "%Y%m%d")
    except ValueError: return None


# ---------- bruto ----------
def lep(a):
    out = []
    for r in DBF(RAW / f"LEPTBR{a}.dbf", parserclass=Txt):
        if r["CLASSI_FIN"] != "1": continue
        i, t = dia(r["DT_SIN_PRI"]), {}
        for k in TEMPO.values():
            f = dia(r[k])
            if i and f and 0 <= (f - i).days <= 180: t[k] = (f - i).days
        out.append({"ano": 2000 + a, "m": r["ID_MN_RESI"], "uf": r["SG_UF"], "ob": r["EVOLUCAO"] == "2", "fim": r["EVOLUCAO"] in ("1", "2", "3"),
                    "h": r["ATE_HOSP"] == "1", "lab": r["CRITERIO"] == "1", "homem": r["CS_SEXO"] == "M", "mes": int(r["DT_SIN_PRI"][4:6] or 0),
                    "t": t, "exp": {k for k in EXP if r["ANT_CB_" + k] == "1"},
                    "mesma": (r["CLI_DT_ATE"] == r["ATE_DT_INT"]) if r["CLI_DT_ATE"] and r["ATE_DT_INT"] else None})
    return out


def mortes(p):
    b = p.read_bytes(); n, cab, tam = (int.from_bytes(b[i:j], "little") for i, j in ((4, 8), (8, 10), (10, 12)))
    p1, i, C = 1, 32, {}
    while b[i] != 13:
        C[b[i:i + 11].split(b"\0")[0]] = (p1, p1 + b[i + 16]); p1 += b[i + 16]; i += 32
    pos, cb, dt = C[b"CODMUNRES"][0], C[b"CAUSABAS"][0], C[b"DTOBITO"][0]; o1, o2 = C.get(b"CAUSABAS_O", (0, 0))
    tot, cal, a27, ult, uf = Counter(), Counter(), 0, "", 0
    for k in range(cab, cab + n * tam, tam):
        m = b[k + pos:k + pos + 6].decode("latin1"); tot[m] += 1
        l = b[k:k + o1] + b"|" + b[k + o2:k + tam]
        if b"T67" in l or b"X30" in l: cal[m] += 1; uf += 1
        if m == FOR:
            a27 += b[k + cb:k + cb + 3] == b"A27"; d = b[k + dt:k + dt + 8].decode("latin1"); ult = max(ult, d[4:] + d[2:4])
    return p.stem, {m: (tot[m], cal[m]) for m in CAP if tot[m]}, a27, uf, ult


def linhas(arq):
    t = re.sub(r"(?is)<(script|style|select).*?</\1>", "", (RAW / arq).read_text("utf8", "replace"))
    for l in re.split(r"(?i)<tr", t)[1:]:
        c = [html.unescape(re.sub("<[^>]+>", " ", x)).split() for x in re.findall(r"(?is)<t[hd][^>]*>(.*?)</t[hd]>", l)]
        if c: yield " ".join(c[0]), [int(x[0]) if x and x[0].isdigit() else None for x in c[1:]], len(c)


def bairros(arq):
    """Soma das linhas de bairro, sem usar a linha TOTAL."""
    s = [0] * 12
    for n, v, _ in linhas(arq):
        if len(v) >= 13 and not n.startswith("TOTAL") and None not in v[:13]: s = [x + y for x, y in zip(s, v)]
    return s


def semanas(arq):
    m = defaultdict(lambda: [0] * 12)
    for r in csv.DictReader(open(RAW / arq, encoding="utf8")):
        a, s = int(r["SE"][:4]), int(r["SE"][4:]); j = datetime(a, 1, 4)
        d = j - timedelta(days=(j.weekday() + 1) % 7) + timedelta(weeks=s - 1)   # domingo da semana 1
        m[d.year][d.month - 1] += int(float(r["casos"] or 0))
    return m


def segunda_leitura(arq):
    """Dengue: primeira lista de `dados`. Chikungunya: linha da cidade, lida como texto corrido."""
    t = (RAW / arq).read_text("utf8", "replace")
    if arq.startswith("dengue"):
        return [int(x) for x in t.split("var dados =", 1)[1].split("]", 1)[0].strip(" [").split(",")][:12]
    p = re.sub(r"<[^>]+>", " ", re.sub(r"(?is)<(script|select).*?</\1>", "", t))
    return [int(x) for x in re.search(r"FORTALEZA((?:\s+\d+){26,28})", p)[1].split()][0:24:2]


def servico_lepto(a):
    """Estaduais e federais somados unidade a unidade; o que falta até TOTAL GERAL tem de ser zero."""
    grupo, c, geral = None, Counter(), 0
    for n, v, tam in linhas(f"leptospirose_servico_{a}.html"):
        if tam == 1: grupo = n
        elif n == "TOTAL GERAL": geral = v[0]
        elif n.startswith("TOTAL "): grupo = None
        elif len(v) > 4 and v[0] is not None: c[grupo or n] += v[0]
    assert sum(c.values()) == geral, a
    return c


# ---------- contas ----------
def wil(x, n):
    """Limites de Wilson achados por bisseção, sem a fórmula fechada."""
    z2, p = 1.959964 ** 2, x / n
    f = lambda q: (p - q) ** 2 - z2 * q * (1 - q) / n
    def raiz(a, b):
        for _ in range(60):
            m = (a + b) / 2; a, b = (m, b) if f(a) * f(m) > 0 else (a, m)
        return 100 * a
    return (0.0 if x == 0 else raiz(0, p)), raiz(p, 1)


def let(L):
    n, x = len(L), sum(r["ob"] for r in L); i = wil(x, n)
    return {"casos": n, "mortes": x, "letalidade": 100 * x / n, "ic_menor": i[0], "ic_maior": i[1]}


def refazer():
    with ProcessPoolExecutor(8) as ex:
        L = [ex.submit(lep, a) for a in range(15, 26)]
        M = [ex.submit(mortes, p) for p in sorted(RAW.glob("DO*.dbf"))]
        T = [r for x in L for r in x.result()]; M = [x.result() for x in M]
    CSV, R = {}, {}
    # calendário
    lm = {a: [0] * 12 for a in ANOS}
    for r in T:
        if r["m"] == FOR and r["mes"]: lm[r["ano"]][r["mes"] - 1] += 1
    B = {"Leptospirose": lm, "Diarreia": {a: bairros(f"diarreia_{a}.html") for a in ANOS}, "Dengue": {a: segunda_leitura(f"dengue_{a}.html") for a in ANOS},
         "Chikungunya": {a: segunda_leitura(f"chikungunya_{a}.html") for a in ANOS}, "Escorpião": {a: bairros(f"escorpiao_{a}.html") for a in ANOS}}
    bom = lambda v: sum(v) < 500 or all(5 * v[i] >= min(v[i - 1], v[i + 1]) for i in range(1, 11))   # sem mês faltando
    cal, anual, R["calendario"] = [], [], {}
    for n, v in B.items():
        ok = [a for a in ANOS if bom(v[a])]; fm = {a: 100 * sum(v[a][1:5]) / sum(v[a]) for a in ok}
        for i in range(12):
            p = [100 * v[a][i] / sum(v[a]) for a in ok]; q = st.quantiles(p, n=4, method="inclusive")
            cal.append({"doenca": n, "mes": i + 1, "media_pct": st.mean(p), "p25": q[0], "p75": q[2], "menor": min(p), "maior": max(p), "anos": len(ok)})
        pico = {a: v[a].index(max(v[a])) + 1 for a in ok}
        anual += [{"doenca": n, "ano": a, "casos": sum(v[a]), "fev_mai_pct": fm[a], "mes_pico": pico[a]} for a in ok]
        R["calendario"][n] = {"fev_mai_media": st.mean(fm.values()), "fev_mai_menor": min(fm.values()), "fev_mai_maior": max(fm.values()),
            "fev_mai_sem_2020_2021": st.mean(x for a, x in fm.items() if a not in (2020, 2021)), "anos_acima_de_um_terco": sum(x > 100 / 3 for x in fm.values()),
            "anos_pico_fev_mai": sum(2 <= x <= 5 for x in pico.values()), "fev_mai_sem_2020_a_2023": st.mean(x for a, x in fm.items() if a < 2020 or a > 2023),
            "anos_retirados": [a for a in ANOS if a not in ok], "anos": len(ok), "casos": sum(sum(v[a]) for a in ok)}
    CSV["calendario.csv"], CSV["calendario_por_ano.csv"] = cal, anual
    info = {n: [st.mean(100 * v[a][i] / sum(v[a]) for a in ANOS) for i in range(12)] for n, v in (("Dengue", semanas("dengue.csv")), ("Chikungunya", semanas("chikungunya.csv")))}
    # SIMDA: serviço e gravidade
    plano, serv = [], []
    for a in ANOS:
        v = next(v for n, v, _ in linhas(f"diarreia_plano_{a}.html") if n.startswith("TOTAL"))
        cr, ad = v[5] + v[6], v[4] - v[5] - v[6]
        plano.append({"ano": a, "registros": v[4], "plano_a": v[0], "plano_b": v[1], "plano_c": v[2], "sem_plano": v[3],
                      "menores_de_5_pct": 100 * cr / v[4] if min(cr, ad) >= 10 else "oculto", "plano_a_pct": 100 * v[0] / v[4]})
        s = {n: sum(v[:12]) for n, v, _ in linhas(f"diarreia_servico_{a}.html") if len(v) >= 13 and None not in v[:13]}
        g = next(x for n, x in s.items() if n.startswith("TOTAL")); pega = lambda q: sum(x for n, x in s.items() if q in n and not n.startswith("TOTAL"))
        k = {"hospital_municipal": pega("MUNICIPAL"), "hospital_estadual_ou_federal": pega("ESTADUAL"), "posto": pega("UAPS")}
        serv.append({"ano": a, **k, "outros": g - sum(k.values())})
    CSV["diarreia_gravidade.csv"], CSV["diarreia_quem_notifica.csv"] = plano, serv
    t = sum(x["registros"] for x in plano)
    R["diarreia"] = {"registros": t, "plano_a_pct": 100 * sum(x["plano_a"] for x in plano) / t, "plano_c": sum(x["plano_c"] for x in plano)}
    ls = sum((servico_lepto(a) for a in ANOS), Counter()); n = sum(ls.values())
    NOME = {"HOSPITAL ESTADUAL": "Hospital estadual", "HOSPITAL MUNICIPAL": "Hospital municipal", "UNIDADE PRONTO ATENDIMENTO": "UPA", "HOSPITAL FEDERAL": "Hospital federal",
            "HOSPITAL PARTICULAR": "Hospital particular", "HOSPITAL FILANTROPICO": "Hospital filantropico", "UAPS": "Posto de saúde"}
    q = [(v, ls[k]) for k, v in NOME.items()] + [("Outros serviços", n - sum(ls[k] for k in NOME)), ("Total", n)]
    CSV["leptospirose_quem_notifica.csv"] = [{"servico": k, "notificados": x, "notificados_pct": 100 * x / n} for k, x in q]
    # leptospirose
    N = [r for r in T if r["ano"] <= 2024]; F = [r for r in N if r["m"] == FOR]; O = [r for r in N if r["m"] in CAP and r["m"] != FOR]
    hosp = lambda X: [r for r in X if r["h"]]; anos = lambda X, i, f: [r for r in X if i <= r["ano"] <= f]
    cap = []
    for nome, X in [(v, [r for r in N if r["m"] == m]) for m, v in CAP.items()] + [("Demais capitais somadas", O), ("Brasil", N)]:
        if len(X) >= 100 and len(hosp(X)) >= 50:
            cap.append({"lugar": nome, **let(X), "internados_pct": 100 * len(hosp(X)) / len(X), **{"int_" + k: v for k, v in let(hosp(X)).items()}})
    CSV["leptospirose_capitais.csv"] = cap
    inv = {a: next(v for n, v, _ in linhas(f"leptospirose_investigacao_{a}.html") if n == "FORTALEZA") for a in ANOS}
    a27 = {n: x for n, _, x, *_ in M}
    pa = [{"ano": a, "confirmados_sinan": len(anos(F, a, a)), "mortes_sinan": sum(r["ob"] for r in anos(F, a, a)), "mortes_sim": a27[f"DOCE{a}"],
           "confirmados_simda": inv[a][0], "mortes_simda": inv[a][6]} for a in range(2015, 2025)]
    CSV["leptospirose_por_ano.csv"] = pa
    ex_ = []
    for k, nome in EXP.items():
        x = sum(k in r["exp"] for r in F)
        ex_.append({"exposicao": nome, "fortaleza_pct": 100 * x / len(F) if x >= 10 else "oculto", "brasil_pct": 100 * sum(k in r["exp"] for r in N) / len(N)})
    CSV["leptospirose_exposicao.csv"] = ex_
    tp = []
    for nome, k in TEMPO.items():
        for lugar, X in (("Fortaleza", F), ("Fortaleza, quem morreu", [r for r in F if r["ob"]]), ("Fortaleza, demais casos", [r for r in F if not r["ob"]]), ("Demais capitais somadas", O), ("Brasil", N)):
            v = [r["t"][k] for r in X if k in r["t"]]; q = st.quantiles(v, n=4, method="inclusive")
            tp.append({"intervalo": nome, "lugar": lugar, "casos_com_data": len(v), "casos": len(X), "mediana_dias": st.median(v), "p25": q[0], "p75": q[2],
                       "depois_de_7_dias_pct": 100 * sum(x > 7 for x in v) / len(v)})
    CSV["leptospirose_tempos.csv"] = tp
    um = [let([r for r in F if r["ano"] != a])["letalidade"] for a in range(2015, 2025)]; ms = sum(x["mortes_sim"] for x in pa); i = wil(ms, len(F))
    mesma = [r["mesma"] for r in hosp(F) if r["mesma"] is not None]
    R["leptospirose"] = {"fortaleza": let(F), "fortaleza_internados": let(hosp(F)), "brasil": let(N), "brasil_internados": let(hosp(N)), "demais_capitais": let(O),
        "demais_capitais_internados": let(hosp(O)), "demais_capitais_sem_rio_branco": let([r for r in O if r["m"] != "120040"]),
        "resto_do_ceara": let([r for r in N if r["uf"] == "23" and r["m"] != FOR]), "tirando_um_ano": [min(um), max(um)],
        "sem_2016_2018_2019": let([r for r in F if r["ano"] not in (2016, 2018, 2019)]),
        **{f"{a}_{b}": {"fortaleza": let(anos(F, a, b)), "brasil": let(anos(N, a, b)), "fortaleza_internados": let(hosp(anos(F, a, b))),
                        "brasil_internados": let(hosp(anos(N, a, b))), "demais_capitais_internados": let(hosp(anos(O, a, b)))} for a, b in ((2015, 2019), (2020, 2024))},
        "so_exame": {"fortaleza": let([r for r in F if r["lab"]]), "brasil": let([r for r in N if r["lab"]])},
        "so_desfecho_conhecido": {"fortaleza": let([r for r in F if r["fim"]]), "brasil": let([r for r in N if r["fim"]])},
        "outro_caminho_sim": {"mortes_sim": ms, "razao": 100 * ms / len(F), "ic_menor": i[0], "ic_maior": i[1]},
        "mesma_contagem_simda": {"anos_iguais": sum(x["confirmados_sinan"] == x["confirmados_simda"] for x in pa),
                                 "confirmados_simda": sum(x["confirmados_simda"] for x in pa), "mortes_simda": sum(x["mortes_simda"] for x in pa)},
        "homens_pct": 100 * sum(r["homem"] for r in F) / len(F), "atendimento_no_dia_da_internacao": {"internados_com_as_duas_datas": len(mesma), "pct": 100 * sum(mesma) / len(mesma)}}
    # calor
    s = defaultdict(lambda: [0, 0])
    for n, r, *_ in M:
        if n[4:] in ("2023", "2024", "2025"):
            for m, v in r.items():
                if m[:2] in UF15: s[m][0] += v[0]; s[m][1] += v[1]
    CSV["calor_mortes_capitais.csv"] = [{"capital": CAP[m], "mortes": v[0], "com_codigo_de_calor": v[1]} for m, v in s.items()]
    om, oc = (sum(v[i] for m, v in s.items() if m != FOR) for i in (0, 1)); rj = s["330455"]
    esp = lambda c, m: {"esperado": s[FOR][0] * c / m, "chance_de_zero_pct": 100 * math.exp(-s[FOR][0] * c / m)}
    f26 = next(x for x in M if x[0] == "DOCE2026")
    R["calor"] = {"fortaleza": s[FOR], "outras": [om, oc], "capitais": len(s), "capitais_com_zero": sum(v[1] == 0 for v in s.values()), "se_como_as_outras": esp(oc, om),
        "se_como_as_outras_sem_rio": esp(oc - rj[1], om - rj[0]), "ceara_inteiro": sum(x[3] for x in M if x[0] in ("DOCE2023", "DOCE2024", "DOCE2025")),
        "fortaleza_2026_parcial": list(f26[1][FOR]), "ultima_morte_2026": f26[4]}
    V = {"csv": CSV, "R": R, "info": info, "set17": B["Escorpião"][2017]}
    V["pub"], V["Rpub"], V["volta"] = publico(V)
    return V


# ---------- o que pode sair ----------
def publico(V):
    """O que os arquivos públicos têm de trazer, escrito sem usar 02_calcular.py: (CSVs, resultados, números que não podem voltar)."""
    C, R = V["csv"], V["R"]; pq = lambda x: 0 < x < 10; X, P = "oculto", {}
    P["calendario.csv"] = [{**r, "p25": int(round(r["p25"], 1) + .5), "p75": int(round(r["p75"], 1) + .5), "menor": X, "maior": X} if r["doenca"] == "Leptospirose" else r for r in C["calendario.csv"]]
    soma = {r["ano"]: sum(r.values()) - r["ano"] for r in C["diarreia_quem_notifica.csv"]}
    perto = {a for a in ANOS if pq(abs(next(r["casos"] for r in C["calendario_por_ano.csv"] if (r["doenca"], r["ano"]) == ("Diarreia", a)) - soma[a]))}
    P["calendario_por_ano.csv"] = [{**r, "fev_mai_pct": X} if r["doenca"] == "Leptospirose" else {**r, "casos": X} if r["doenca"] == "Diarreia" and r["ano"] in perto else r for r in C["calendario_por_ano.csv"]]
    P["diarreia_quem_notifica.csv"] = [{k: "<10" if k != "ano" and pq(v) else v for k, v in r.items()} for r in C["diarreia_quem_notifica.csv"]]
    P["diarreia_gravidade.csv"] = []
    for r in C["diarreia_gravidade.csv"]:
        v = {k: r[k] for k in ("plano_a", "plano_b", "plano_c", "sem_plano")}; s = {k + "_pct": "<10" if pq(x) else 100 * x / r["registros"] for k, x in v.items()}
        if "<10" in s.values(): s["plano_a_pct"] = X
        P["diarreia_gravidade.csv"].append({"ano": r["ano"], **s, "menores_de_5_pct": r["menores_de_5_pct"]})
    P["leptospirose_capitais.csv"] = [{"lugar": r["lugar"], "casos": r["casos"], "mortes": "<10" if pq(r["mortes"]) else r["mortes"], **{k: X if pq(r["mortes"]) else r[k] for k in ("letalidade", "ic_menor", "ic_maior")},
                                       "internados_pct": X if pq(r["casos"] - r["int_casos"]) else r["internados_pct"]} for r in C["leptospirose_capitais.csv"]]
    ih, P["leptospirose_tempos.csv"] = R["leptospirose"]["fortaleza_internados"]["casos"], []
    for r in C["leptospirose_tempos.csv"]:
        if "Fortaleza, " in r["lugar"] and "atendimento" not in r["intervalo"]: continue
        d = r["casos_com_data"]; P["leptospirose_tempos.csv"].append({**r, "casos_com_data": X if pq(r["casos"] - d) or (r["lugar"] == "Fortaleza" and pq(ih - d)) else d})
    P["calor_mortes_capitais.csv"] = [{**r, "com_codigo_de_calor": r["com_codigo_de_calor"] if r["capital"] == "Fortaleza" else "só na soma"} for r in C["calor_mortes_capitais.csv"]]
    o = R["calor"]["outras"]; P["calor_mortes_capitais.csv"].append({"capital": "Outras 14 capitais somadas", "mortes": o[0], "com_codigo_de_calor": "<10" if pq(o[1]) else o[1]})
    for n in ("leptospirose_quem_notifica.csv", "leptospirose_exposicao.csv"): P[n] = C[n]
    l, k = R["leptospirose"], R["calor"]
    J = {"calendario": {d: {a: b for a, b in v.items() if not (d == "Leptospirose" and a.startswith("fev_mai_sem"))} for d, v in R["calendario"].items()},
         "diarreia": {"registros": R["diarreia"]["registros"], "plano_a_pct": R["diarreia"]["plano_a_pct"]},
         "leptospirose": {**{a: l[a] for a in ("fortaleza", "brasil", "demais_capitais", "resto_do_ceara", "so_exame", "so_desfecho_conhecido", "homens_pct")},
                          **{p: {a: l[p][a] for a in ("fortaleza", "brasil")} for p in ("2015_2019", "2020_2024")},
                          "demais_capitais_sem_rio_branco_pct_aproximado": round(l["demais_capitais_sem_rio_branco"]["letalidade"]), "atendimento_no_dia_da_internacao_pct": l["atendimento_no_dia_da_internacao"]["pct"]},
         "calor": {**{a: k[a] for a in ("fortaleza", "capitais", "ceara_inteiro", "fortaleza_2026_parcial", "ultima_morte_2026")},
                   "outras": [k["outras"][0], "<10" if pq(k["outras"][1]) else k["outras"][1]], "esperado_se_como_as_outras": "menos de 1" if k["se_como_as_outras"]["esperado"] < 1 else "?"}}
    # Números de 10 ou mais que, ao lado dos publicados, devolvem uma contagem de 1 a 9
    m = l["mesma_contagem_simda"]
    volta = {r["casos_com_data"] for r in C["leptospirose_tempos.csv"] if r["lugar"].startswith("Fortaleza")} | {r["mortes_sim"] for r in C["leptospirose_por_ano.csv"]}
    volta |= {r["casos"] for r in C["calendario_por_ano.csv"] if r["doenca"] == "Diarreia" and r["ano"] in perto} | {l["fortaleza_internados"]["mortes"], l["outro_caminho_sim"]["mortes_sim"], m["confirmados_simda"], m["mortes_simda"]}
    fica = {r[c] for r in P["leptospirose_tempos.csv"] for c in ("casos", "casos_com_data")}
    return P, J, {x for x in volta if x >= 30} - fica


# ---------- privacidade ----------
CONTA = {"calendario.csv": "", "calendario_por_ano.csv": "casos", "calor_mortes_capitais.csv": "mortes com_codigo_de_calor", "diarreia_gravidade.csv": "",
         "diarreia_quem_notifica.csv": "hospital_municipal hospital_estadual_ou_federal posto outros", "leptospirose_capitais.csv": "casos mortes",
         "leptospirose_exposicao.csv": "", "leptospirose_quem_notifica.csv": "notificados", "leptospirose_tempos.csv": "casos_com_data casos"}
LIVRE = set("doenca mes ano lugar intervalo servico exposicao capital anos mes_pico mediana_dias p25 p75 menor maior ic_menor ic_maior letalidade".split())
# Algarismos de 1 a 9 que não contam pessoas
NAO_CONTA = re.compile(r"(?m)^#+ .*$|^\d\. |\*\*\d\. |\| [5-9] \|$|\|\s*\*\*\d\*\*\s*\|$|\d+ em cada 100|\d dias|mediana é \d|contra \d dos demais|menores de 5 anos|menos de 10 |<10|<1\b|menos de 1:|"
                       r"[Ff]ichas? \d(?:(?:, | e )\d)*|fichas 1, 2, 3 e 7|capítulo \d|etapa \d|seção \d|Sprint \d|sprint-\d|\| \d\. [^|]*\||1 a 9")


def privacidade(base, textos, V):
    """Só com o que está publicado: dá para achar uma contagem de 1 a 9, direto, por subtração, por porcentagem ou por outra tabela?"""
    E = []; pq = lambda x: x is not None and 0 < abs(x) < 10
    def num(x):
        try: return float(x)
        except (TypeError, ValueError): return None
    T = {p.name: list(csv.DictReader(open(p, encoding="utf8"))) for p in base.glob("*.csv")}; J = json.loads((base / "resultados.json").read_text("utf8"))
    def cabe(p, n):
        """Contagens que a porcentagem publicada, com uma casa, permite em n pessoas."""
        return [x for x in range(max(0, int((p - .06) * n / 100)), min(n, int((p + .06) * n / 100) + 1) + 1) if abs(100 * x / n - p) <= .0501]
    def pct(q, p, n):
        c = cabe(p, int(n)) if num(p) is not None and n else []
        if c and p > 0 and (all(pq(x) for x in c) or all(pq(n - x) for x in c)): E.append(f"{q}: {p}% de {n:.0f} devolve contagem de 1 a 9")
    # 1. direto, em toda coluna de contagem; coluna nova tem de ser declarada
    for arq, L in T.items():
        if arq not in CONTA: E.append(f"{arq}: arquivo sem regra de privacidade"); continue
        for c in L[0]:
            if c in CONTA[arq].split(): E += [f"{arq} linha {i} {c}: contagem de 1 a 9" for i, r in enumerate(L, 2) if pq(num(r[c]))]
            elif c not in LIVRE and not c.endswith("_pct"): E.append(f"{arq} {c}: coluna sem regra de privacidade")
    def folhas(q, x):
        if isinstance(x, dict):
            for k, v in x.items(): yield from folhas(f"{q}/{k}", v)
        elif isinstance(x, list):
            for i, v in enumerate(x): yield from folhas(f"{q}/{i}", v)
        else: yield q, x
    for q, x in folhas("", J):
        if re.search(r"/(casos|mortes|registros)\w*$|plano_c$|confirmados|/calor/\w+/\d$|ceara_inteiro|internados_com", q) and pq(num(x)): E.append(f"resultados{q}: contagem de 1 a 9")
        if "esperado" in q and num(x) is not None: E.append(f"resultados{q}: esperado com número devolve o total de mortes por calor")
    g = lambda arq: T.get(arq, [])
    real = {(r["doenca"], str(r["ano"])): r["casos"] for r in V["csv"]["calendario_por_ano.csv"]}
    # 2. porcentagem com denominador conhecido
    for r in g("calendario_por_ano.csv"): pct(f"calendario_por_ano {r['doenca']} {r['ano']}", num(r["fev_mai_pct"]), real[r["doenca"], r["ano"]])
    lep = [r["casos"] for r in V["csv"]["calendario_por_ano.csv"] if r["doenca"] == "Leptospirose"]
    for r in g("calendario.csv"):
        ns = [v for (d, _), v in real.items() if d == r["doenca"]]
        for c in ("menor", "maior"):
            p = num(r[c]); ac = [x for n in ns for x in cabe(p, n)] if p else []
            if ac and all(pq(x) for x in ac): E.append(f"calendario {r['doenca']} mês {r['mes']} {c}: só cabe contagem de 1 a 9")
        if r["doenca"] == "Leptospirose":
            for c in ("p25", "p75"):   # média de dois anos: com uma casa decimal, sobram poucas combinações
                if num(r[c]) is not None and "." in r[c]: E.append(f"calendario Leptospirose mês {r['mes']} {c}: casa decimal deixa refazer a conta")
    if any(num(r["fev_mai_pct"]) is not None for r in g("calendario_por_ano.csv") if r["doenca"] == "Leptospirose") and num(J["calendario"]["Leptospirose"].get("fev_mai_media")) is not None:
        E.append("calendario_por_ano Leptospirose: com a média, os anos ocultos podem ser deduzidos")
    for r in g("leptospirose_capitais.csv"):
        n = num(r["casos"])
        for c in ("letalidade", "internados_pct"): pct(f"capitais {r['lugar']} {c}", num(r[c]), n)
        ni = num(r.get("int_casos")); pct(f"capitais {r['lugar']} int_letalidade", num(r.get("int_letalidade")), ni)
        if ni is not None and pq(n - ni): E.append(f"capitais {r['lugar']}: casos menos internados")
        if num(r.get("int_mortes")) is not None and num(r["mortes"]) is not None and pq(num(r["mortes"]) - num(r["int_mortes"])): E.append(f"capitais {r['lugar']}: mortes menos mortes entre internados")
    for r in g("leptospirose_exposicao.csv"): pct(f"exposição {r['exposicao']}", num(r["fortaleza_pct"]), J["leptospirose"]["fortaleza"]["casos"])
    for r in g("leptospirose_tempos.csv"): pct(f"tempos {r['intervalo']} {r['lugar']}", num(r["depois_de_7_dias_pct"]), num(r["casos_com_data"]))
    for r in g("diarreia_gravidade.csv"):
        n = next(x["registros"] for x in V["csv"]["diarreia_gravidade.csv"] if str(x["ano"]) == r["ano"])
        for c in r:
            if c.endswith("_pct"): pct(f"gravidade {r['ano']} {c}", num(r[c]), n)
        if "<10" in r.values() and num(r["plano_a_pct"]) is not None: E.append(f"gravidade {r['ano']}: o que falta para 100% devolve a célula oculta")
    # 3. total menos partes
    def resto(q, total, partes):
        v = [num(x) for x in partes]; f = total - sum(x for x in v if x is not None) if total is not None else None
        if pq(f): E.append(f"{q}: total menos partes")
    s = {r["servico"]: r["notificados"] for r in g("leptospirose_quem_notifica.csv")}; resto("quem notifica leptospirose", num(s.pop("Total", None)), s.values())
    caps = [r for r in g("leptospirose_capitais.csv") if r["lugar"] not in ("Fortaleza", "Brasil", "Demais capitais somadas")]
    for c in ("casos", "mortes"): resto(f"capitais {c}", J["leptospirose"]["demais_capitais"][c], [r[c] for r in caps])
    if any(r["com_codigo_de_calor"] != "só na soma" for r in g("calor_mortes_capitais.csv") if r["capital"] != "Fortaleza" and "somadas" not in r["capital"]): E.append("calor: uma capital de fora tem valor próprio, que estreita as outras")
    if "capitais_com_zero" in J["calor"]: E.append("calor: quantas capitais têm zero estreita a soma das outras")
    for i in TEMPO:
        t = {r["lugar"]: r for r in g("leptospirose_tempos.csv") if r["intervalo"] == i}
        for l, r in t.items(): resto(f"tempos {i} {l}: sem data", num(r["casos"]), [r["casos_com_data"]] if num(r["casos_com_data"]) is not None else [])
        if len(t) == 5: resto(f"tempos {i}: Fortaleza", num(t["Fortaleza"]["casos_com_data"]), [t[x]["casos_com_data"] for x in t if x.startswith("Fortaleza,")])
    # 4. entre tabelas: grupos contidos um no outro e telas da mesma coisa
    L = J["leptospirose"]; F = L["fortaleza"]; blocos = {}
    def acha(q, x):
        if isinstance(x, dict) and "mortes" in x and "casos" in x and "fortaleza" in q: blocos[q] = x
        elif isinstance(x, dict):
            for k, v in x.items(): acha(f"{q}/{k}", v)
    acha("", L)
    for q, b in blocos.items():
        for c in ("casos", "mortes"):
            if num(b[c]) is not None and pq(F[c] - b[c]): E.append(f"{q}: {c} do total menos {c} do grupo")
    grupo = {q: b["mortes"] for q, b in {**{k: L[k]["fortaleza"] for k in ("2015_2019", "2020_2024") if k in L}, **({"sem_2016_2018_2019": L["sem_2016_2018_2019"]} if "sem_2016_2018_2019" in L else {})}.items() if num(b["mortes"]) is not None}
    if len(grupo) == 3 and pq(grupo["sem_2016_2018_2019"] - grupo["2020_2024"]): E.append("mortes sem três anos menos mortes de 2020 a 2024")
    ip = next((num(r["internados_pct"]) for r in g("leptospirose_capitais.csv") if r["lugar"] == "Fortaleza"), None); inter = cabe(ip, F["casos"]) if ip else []
    for r in g("leptospirose_tempos.csv"):
        if r["lugar"] == "Fortaleza" and "internação" in r["intervalo"] and num(r["casos_com_data"]) is not None and any(pq(x - num(r["casos_com_data"])) for x in inter): E.append("internados menos internados com data")
    dc, sr = L["demais_capitais"]["mortes"], L.get("demais_capitais_sem_rio_branco")
    if sr and pq(dc - sr["mortes"]): E.append("demais capitais com e sem Rio Branco")
    for r in g("diarreia_quem_notifica.csv"):
        v = [num(x) for k, x in r.items() if k != "ano"]; c = next(num(x["casos"]) for x in g("calendario_por_ano.csv") if (x["doenca"], x["ano"]) == ("Diarreia", r["ano"]))
        if None not in v and c is not None and pq(c - sum(v)): E.append(f"diarreia {r['ano']}: tela por mês menos tela por serviço")
    # 5. textos: nenhum algarismo de 1 a 9 sem explicação e nenhum número que, com os publicados, devolva um
    for q, t in textos.items():
        t = re.sub(r"\]\([^)]*\)|`[^`]*`|https?://\S+", " ", t)
        for m in re.finditer(r"(?<![\d.,/–-])[1-9](?![\d%/–]|[.,]\d)", NAO_CONTA.sub(" ", t)): E.append(f"{q}: algarismo sem explicação em \"{NAO_CONTA.sub(' ', t)[max(0, m.start() - 25):m.end() + 20]}\"".replace("\n", " "))
        for m in re.finditer(r"(?<![\d.,])\d[\d.]*(?![\d%]|,\d)", t):
            x = m[0].rstrip(".").replace(".", "")
            if int(x) in V["volta"]: E.append(f"{q}: {m[0]} devolve contagem de 1 a 9 por subtração")
        for m in re.finditer(r"[Ee]ntre (?:os )?internados[^.\n]*?\d+,\d", t): E.append(f"{q}: letalidade entre internados")
        if re.search(r"esperado (?:aqui )?seria \d", t): E.append(f"{q}: esperado com número devolve o total de mortes por calor")
    return E


def textos(base, report, expl):
    f = json.loads((base / "fichas.json").read_text("utf8"))
    return {**{x["id"]: "\n".join(str(x[k]) for k in ("frase", "forca", "limite", "ressalva_curta", "unidade")) for x in f}, "report": report.read_text("utf8"), "exploração": expl.read_text("utf8")}


# ---------- conferência ----------
def br(x, casas=1, fixo=False):
    t = f"{x:,.{casas}f}".replace(",", "~").replace(".", ",").replace("~", ".")
    return t[:-2] if casas == 1 and t.endswith(",0") and not fixo else t


def trechos(V):
    """Trechos com número, montados com a conta refeita: por ficha e campo, e para o report."""
    R, C = V["R"], V["csv"]; c, l, k = R["calendario"], R["leptospirose"], R["calor"]
    t = {(x["intervalo"], x["lugar"]): x for x in C["leptospirose_tempos.csv"]}; at = lambda q, y="mediana_dias": t["Do primeiro sintoma ao atendimento", q][y]
    cap = {x["lugar"]: x["letalidade"] for x in C["leptospirose_capitais.csv"]}
    mes = lambda d, m: next(x["media_pct"] for x in C["calendario.csv"] if (x["doenca"], x["mes"]) == (d, m))
    s25 = next(x for x in C["diarreia_quem_notifica.csv"] if x["ano"] == 2025); d25 = sum(v for q, v in s25.items() if q != "ano")
    ho = s25["hospital_municipal"] + s25["hospital_estadual_ou_federal"]
    d23 = next(x for x in C["diarreia_quem_notifica.csv"] if x["ano"] == 2023); d23 = sum(v for q, v in d23.items() if q != "ano")
    m23 = next(x["casos"] for x in C["calendario_por_ano.csv"] if (x["doenca"], x["ano"]) == ("Diarreia", 2023))
    qn = {x["servico"]: x for x in C["leptospirose_quem_notifica.csv"]}
    fo, dc, ra = l["fortaleza"], l["demais_capitais"], l["2020_2024"]; fm = lambda d: br(c[d]["fev_mai_media"]); x1 = lambda v: br(v, 1, True)
    v = l["2015_2019"]; menor = ra["fortaleza"]["letalidade"] - ra["brasil"]["letalidade"] < v["fortaleza"]["letalidade"] - v["brasil"]["letalidade"]
    todos = "todos os" if ho == d25 else "NEM TODOS os"; zero = "nenhuma" if k["fortaleza"][1] == 0 else str(k["fortaleza"][1])
    meio = "Mais da metade" if all(c[d]["fev_mai_media"] > 50 for d in ("Diarreia", "Dengue", "Chikungunya", "Leptospirose")) else "Menos da metade"
    # palavras que dependem do dado: cidades dentro da margem daqui, e quem morreu atendido mais tarde ou não
    parecidas = "Rio, Belém e Salvador" if all(fo["ic_menor"] <= cap[x] <= fo["ic_maior"] for x in ("Rio de Janeiro", "Belém", "Salvador")) else "?"
    tarde = "Quem morreu não foi atendido mais tarde" if at("Fortaleza, quem morreu") <= at("Fortaleza, demais casos") else "Quem morreu foi atendido mais tarde"
    fi = {
        ("01", "frase"): [f"{meio} dos registros do ano se concentra, em média, de fevereiro a maio: diarreia, {fm('Diarreia')}%; dengue, {fm('Dengue')}%; chikungunya, {fm('Chikungunya')}%; leptospirose, {fm('Leptospirose')}%.",
                          "Dengue e chikungunya seguem altas em junho." if min(mes("Dengue", 6), mes("Chikungunya", 6)) > 11 else "?"],
        ("01", "forca"): [f"{c['Diarreia']['anos']} anos"],
        ("01", "limite"): ["haverá em 2027", f"em junho estão {br(mes('Dengue', 6))}% dos registros de dengue e {br(mes('Chikungunya', 6))}% dos de chikungunya"],
        ("02", "frase"): ["de 2015 a 2024", f"morreram {fo['mortes']} dos {fo['casos']} moradores com a doença confirmada, cerca de {fo['letalidade']:.0f} em cada 100", f"Nas demais capitais somadas, foram {math.floor(dc['letalidade'])} a {math.ceil(dc['letalidade'])}; {parecidas} têm proporção parecida com a daqui."],
        ("02", "forca"): [f"{fo['mortes']} mortes em {fo['casos']} casos; margem de {br(fo['ic_menor'])} a {br(fo['ic_maior'])}"],
        ("02", "limite"): [f"A diferença para o Brasil {'diminuiu' if menor else 'NÃO diminuiu'}: de 2015 a 2019, {br(v['fortaleza']['letalidade'])} aqui e {br(v['brasil']['letalidade'])} no país; de 2020 a 2024, {br(ra['fortaleza']['letalidade'])} e {br(ra['brasil']['letalidade'])}."],
        ("03", "frase"): [f"ocorreu {br(at('Fortaleza'))} dias ou mais depois do primeiro sintoma; nas demais capitais, a mediana é {br(at('Demais capitais somadas'))}."],
        ("03", "forca"): [f"em {at('Fortaleza', 'casos_com_data')} de {at('Fortaleza', 'casos')} casos"],
        ("03", "limite"): [f"em {br(l['atendimento_no_dia_da_internacao']['pct'])}% dos internados", f"{tarde} (mediana de {br(at('Fortaleza, quem morreu'))} dias)"],
        ("04", "frase"): [f"{zero} das {br(k['fortaleza'][0], 0)} mortes de moradores", f"em outras {k['capitais'] - 1} capitais juntas, foram {'menos de 10' if k['outras'][1] < 10 else '?'} em {br(k['outras'][0], 0)}."],
        ("05", "frase"): [f"de fevereiro a maio estão, em média, {fm('Escorpião')}% dos acidentes registrados, quase o mesmo que os 33% esperados"],
        ("05", "forca"): [f"{br(c['Escorpião']['casos'], 0)} registros em {c['Escorpião']['anos']} anos"],
        ("05", "limite"): [f"O ano de {c['Escorpião']['anos_retirados'][0]} ficou fora"],
        ("07", "frase"): [f"Em 2025, {todos} {br(d25, 0)} registros do painel público de diarreia vieram de hospitais"],
        ("07", "limite"): ["Vale para 2025"],
    }
    valor = {"01": c["Diarreia"]["fev_mai_media"], "02": fo["letalidade"], "03": at("Fortaleza"), "04": k["fortaleza"][1], "05": c["Escorpião"]["fev_mai_media"], "07": d25}
    per = {"01": "2015 a 2025", "02": "2015 a 2024", "03": "2015 a 2024", "04": "2023 a 2025", "05": "2015 a 2025, sem 2017", "07": "2025"}
    M = "Janeiro Fevereiro Março Abril Maio Junho Julho Agosto Setembro Outubro Novembro Dezembro".split()
    pico = lambda d: M[max(range(1, 13), key=lambda m: mes(d, m)) - 1]; s17 = V["set17"]; ms = l["outro_caminho_sim"]["mortes_sim"]; s3 = l["sem_2016_2018_2019"]["letalidade"]
    dif = lambda y: y["fortaleza_internados"]["letalidade"] - y["brasil_internados"]["letalidade"]
    simda = "quase o mesmo total de casos confirmados no SIMDA e no SINAN, de 2015 a 2024" if abs(l["mesma_contagem_simda"]["confirmados_simda"] - fo["casos"]) < 10 else "?"; q = lambda n: x1(qn[n]["notificados_pct"])
    rep = [f"| {d} | {x1(c[d]['fev_mai_media'])}% | {x1(c[d]['fev_mai_menor'])}% a {x1(c[d]['fev_mai_maior'])}% | {x1(mes(d, 6))}% | {pico(d)}" for d in c] + [
        f"**1. {meio} dos registros cai de fevereiro a maio.** Se fossem iguais o ano todo, seriam 33%. Médias de 2015 a 2025", "coletados em 29/12/2026 (hora local; manifesto em UTC: 2026-12-30)",
        f"De 2015 a 2024, morreram {fo['mortes']} dos {fo['casos']} moradores com a doença confirmada: {x1(fo['letalidade'])}%, com margem de {x1(fo['ic_menor'])}% a {x1(fo['ic_maior'])}%.",
        f"Nas demais capitais somadas, {x1(dc['letalidade'])}% (cerca de {l['demais_capitais_sem_rio_branco']['letalidade']:.0f}% sem Rio Branco); no Brasil, {x1(l['brasil']['letalidade'])}%.",
        f"Rio ({x1(cap['Rio de Janeiro'])}%), Belém ({x1(cap['Belém'])}%) e Salvador ({x1(cap['Salvador'])}%)",
        f"vem {br(at('Fortaleza'))} dias ou mais depois do primeiro sintoma", f"Nas demais capitais, a mediana é {br(at('Demais capitais somadas'))}.",
        f"em {x1(l['atendimento_no_dia_da_internacao']['pct'])}% dos internados", f"{zero.capitalize()} das {br(k['fortaleza'][0], 0)} mortes de moradores, de 2023 a 2025, traz os códigos T67 ou X30",
        f"Em outras {k['capitais'] - 1} capitais, as dos estados que baixamos, foram {'menos de 10' if k['outras'][1] < 10 else '?'} em {br(k['outras'][0], 0)}.", f"o esperado aqui seria {'menos de 1' if k['se_como_as_outras']['esperado'] < 1 else '?'}:",
        f"O ano de {c['Escorpião']['anos_retirados'][0]} saiu da conta: setembro tem {s17[8]} registros, contra mais de {min(s17[7], s17[9]) // 100 * 100} nos meses vizinhos",
        f"Em 2025, {todos} {br(d25, 0)} registros do painel público de diarreia vieram de hospitais",
        f"{'diminuiu' if menor else 'NÃO diminuiu'}.** De 2015 a 2019, morreram {x1(v['fortaleza']['letalidade'])}% aqui e {x1(v['brasil']['letalidade'])}% no país; de 2020 a 2024, {x1(ra['fortaleza']['letalidade'])}% e {x1(ra['brasil']['letalidade'])}%.",
        "a diferença é menor e quase some depois de 2019" if dif(l) < fo["letalidade"] - l["brasil"]["letalidade"] and dif(ra) < 2 else "?",
        "**Três anos pesam:** 2016, 2018 e 2019 puxam a proporção para cima" if s3 < fo["letalidade"] - 2 else "?", f"registro de mortes traz mais de {ms // 10 * 10} por leptospirose; o de casos, {fo['mortes']}." if ms % 10 else "?",
        f"**{tarde}:** mediana de {br(at('Fortaleza, quem morreu'))} dias, contra {br(at('Fortaleza, demais casos'))} dos demais",
        f"hospitais estaduais, {q('Hospital estadual')}% ({qn['Hospital estadual']['notificados']} de {br(qn['Total']['notificados'], 0)} notificações, 2015 a 2025); hospitais municipais, {q('Hospital municipal')}%; UPAs, {q('UPA')}%; postos, {q('Posto de saúde')}%.",
        f"Em 2023, a tela por serviço soma {d23} registros, e a tela por mês, {br(m23, 0)}.", simda,
        f"hospitais estaduais fazem {q('Hospital estadual')}% das notificações de leptospirose, não 94,8%"]
    return fi, valor, per, rep


def conferir(base, report, V):
    """Lista de divergências entre os arquivos publicados e os valores refeitos."""
    E, n = [], [0]
    def ok(q, certo, msg=""):
        n[0] += 1
        if not certo: E.append(f"{q}: {msg}")
    def ig(q, a, b, tol=0.0501):
        try: certo = abs(float(a) - float(b)) <= tol
        except (TypeError, ValueError): certo = str(a) == str(b)
        ok(q, certo, f"publicado {a}, refeito {round(b, 2) if isinstance(b, float) else b}")
    # CSVs: mesmos arquivos, linhas e células
    ok("lista de CSVs", {p.name for p in base.glob("*.csv")} == set(V["pub"]), sorted({p.name for p in base.glob("*.csv")} ^ set(V["pub"])))
    for arq, esp in V["pub"].items():
        if not (base / arq).exists(): continue
        tem = list(csv.DictReader(open(base / arq, encoding="utf8"))); ch = [k for k in esp[0] if k in ("doenca", "mes", "ano", "lugar", "intervalo", "servico", "exposicao", "capital")]
        A, B = ({tuple(str(r[k]) for k in ch): r for r in X} for X in (tem, esp))
        ok(arq + " linhas", set(A) == set(B) and len(tem) == len(esp), sorted(set(A) ^ set(B))[:3])
        for c, r in B.items():
            for k, v in r.items():
                if c in A and k not in ch: ig(f"{arq} {' '.join(c)} {k}", A[c].get(k), v)
    for r in csv.DictReader(open(base / "calendario.csv", encoding="utf8")):
        if r["doenca"] in V["info"]: ig(f"InfoDengue {r['doenca']} {r['mes']}", r["media_pct"], V["info"][r["doenca"]][int(r["mes"]) - 1], 2)
    # resultados.json, número a número
    def desce(q, a, b):
        if isinstance(b, dict):
            ok(q + " campos", isinstance(a, dict) and set(a) == set(b), sorted(set(a or {}) ^ set(b)) if isinstance(a, dict) else a)
            for k in b: desce(f"{q}/{k}", (a or {}).get(k) if isinstance(a, dict) else None, b[k])
        elif isinstance(b, list):
            ok(q + " tamanho", isinstance(a, list) and len(a) == len(b), a)
            for i, x in enumerate(b): desce(f"{q}/{i}", a[i] if isinstance(a, list) and i < len(a) else None, x)
        else: ig(q, a, b)
    desce("resultados", json.loads((base / "resultados.json").read_text("utf8")), V["Rpub"])
    # fichas
    fi, valor, per, rep = trechos(V); F = {f["id"][-2:]: f for f in json.loads((base / "fichas.json").read_text("utf8"))}
    ok("lista de fichas", list(F) == list(valor), list(F))
    man = {x["url"]: x for x in json.loads((base / "manifesto.json").read_text("utf8"))["fontes"]}
    def sobra(q, texto, frags, livres=()):
        """Todo trecho esperado está no texto e nenhum número fica sem conferência."""
        for t in frags:
            ok(q, t in texto, f"não achei: {t}"); texto = texto.replace(t, " ")
        for t in livres: texto = texto.replace(t, " ")
        s = re.findall(r"\d[\d.,]*", texto); ok(q, not s, f"número sem conferência: {s}")
    for i, f in F.items():
        if i not in valor: continue
        ig(f"ficha {i} valor", f["valor"], valor[i]); ok(f"ficha {i} valor_texto", f["valor_texto"] == br(valor[i]), f["valor_texto"]); ok(f"ficha {i} periodo", f["periodo"] == per[i], f["periodo"])
        for campo in ("frase", "forca", "limite", "ressalva_curta"): sobra(f"ficha {i} {campo}", f[campo], fi.get((i, campo), []))
        falta = [x for x in "id capitulo frase valor unidade periodo lugar tipo forca limite fonte_nome fonte_url consulta licenca ressalva_curta profissional_saude".split() if f.get(x) in (None, "")]
        ok(f"ficha {i} campos", not falta, falta); ok(f"ficha {i} ressalva", len(f["ressalva_curta"]) <= 90, len(f["ressalva_curta"]))
        m = man.get(f["fonte_url"], {}); ok(f"ficha {i} fonte", (f["sha256"], f["consulta"]) == (m.get("sha256"), m.get("consulta", "")[:10]), "não bate com o manifesto")
        ok(f"ficha {i} dados", Path(f["dados"]).name in V["pub"], f["dados"])
    # report
    t = re.sub(r"\]\([^)]*\)", "]", report.read_text("utf8")); t = re.sub(r"`[^`]*`", "", t)
    i, j = t.index("## Recados oficiais"), t.index("## Como foi feito"); t = t[:i] + re.sub(r"(?m)^\d\. ", "", t[i:j]) + t[j:]
    sobra("report", t, rep, ("capítulo 5", "**2. Lept", "**3. O at", "**4. O cal", "**5. Esc", "**7. Nota", "ficha 6", "ligue 192", "menos de 10 pessoas", "contagens de 1 a 9", "`<10`", "2015 a 2024 no SIMDA", "fichas 1, 2, 3 e 7", "fichas 4 e 5", "Sprint 5", "depois de 2019", "depois de 2023"))
    return E, n[0]


sub = lambda a, b: lambda t: t.replace(a, b, 1)
PLANTIOS = [
    ("fichas.json", sub("dengue, 56,6%", "dengue, 65,6%"), "ficha 1: dengue 65,6% na frase"),
    ("fichas.json", sub("morreram 59 dos 350", "morreram 95 dos 350"), "ficha 2: 95 mortes na frase"),
    ("fichas.json", sub("foram 10 a 11", "foram 7 a 8"), "ficha 2: outras capitais trocadas"),
    ("fichas.json", sub("ocorreu 6 dias", "ocorreu 9 dias"), "ficha 3: nove dias na frase"),
    ("fichas.json", sub("50.861 mortes", "58.061 mortes"), "ficha 4: total de mortes trocado"),
    ("fichas.json", sub("nenhuma das", "80 das"), "ficha 4: 'nenhuma' virou outro número"),
    ("fichas.json", sub("em 350 de 350 casos", "em 305 de 350 casos"), "ficha 3: datas preenchidas"),
    ("fichas.json", lambda t: re.sub(r'("id": "S4-SAUDE-02".*?"valor": )([\d.]+)', lambda m: m[1] + "19.6", t, flags=re.S), "ficha 2: valor trocado"),
    ("fichas.json", sub("diarreia, 51,4%; dengue, 56,6%", "diarreia, 56,6%; dengue, 51,4%"), "ficha 1: doenças trocadas entre si"),
    ("fichas.json", sub("Rio, Belém e Salvador têm", "Rio, Recife e Salvador têm"), "ficha 2 (laudo R2): Belém virou Recife"),
    ("saude.md", sub("Quem morreu não foi atendido", "Quem morreu foi atendido"), "report (laudo R2): 'não foi' invertido"),
    ("saude.md", sub("66,0% (875", "94,8% (875"), "report: volta o 94,8%"),
    ("saude.md", sub("Rio (17,9%)", "Rio (17,1%)"), "report: letalidade do Rio"),
    ("saude.md", sub("Coincidir com a chuva", "Em 2026 foram 900 casos. Coincidir com a chuva"), "report: número novo sem fonte"),
    ("leptospirose_quem_notifica.csv", sub("875,66.0", "875,94.8"), "CSV: parte dos estaduais"),
    ("leptospirose_capitais.csv", sub("Salvador,550", "Salvador,505"), "CSV: casos de Salvador"),
    ("leptospirose_exposicao.csv", sub("oculto", "2.3"), "CSV: exposição com menos de 10 volta a aparecer"),
    ("diarreia_quem_notifica.csv", sub("2025,246", "2025,264"), "CSV: hospital municipal em 2025"),
    ("diarreia_gravidade.csv", lambda t: re.sub(r"(2022,.*),oculto", r"\1,0.1", t), "CSV: idade com menos de 10 volta a aparecer"),
    ("calendario_por_ano.csv", sub("Leptospirose,2015,18", "Leptospirose,2015,81"), "CSV: casos de 2015"),
    ("calendario.csv", sub("Dengue,4,17.6", "Dengue,4,20.6"), "CSV: abril da dengue"),
    ("resultados.json", sub("748316", "784316"), "JSON: mortes nas outras capitais"),
]


def planta_json(caminho, f):
    """Troca um campo do JSON pelo valor calculado agora do bruto: nenhum número oculto fica escrito neste arquivo."""
    def g(t, V):
        d = json.loads(t); x = d
        for k in caminho[:-1]: x = x[k]
        x[caminho[-1]] = f(V); return json.dumps(d, ensure_ascii=False)
    return g


def planta_csv(chave, coluna, f):
    def g(t, V):
        L = list(csv.DictReader(t.splitlines()))
        for r in L:
            if all(r[k] == v for k, v in chave.items()): r[coluna] = f(V)
        s = io.StringIO(); w = csv.DictWriter(s, L[0].keys(), restval=""); w.writeheader(); w.writerows(L); return s.getvalue()
    return g


linha = lambda V, arq, **k: next(r for r in V["csv"][arq] if all(str(r[c]) == v for c, v in k.items()))
lp = lambda V: V["R"]["leptospirose"]
VAZAMENTOS = [
    ("diarreia_quem_notifica.csv", planta_csv({"ano": "2020"}, "posto", lambda V: linha(V, "diarreia_quem_notifica.csv", ano="2020")["posto"]), "direto: célula pequena volta ao CSV"),
    ("resultados.json", planta_json(["leptospirose", "fortaleza_internados"], lambda V: lp(V)["fortaleza_internados"]), "total menos parte: mortes entre internados voltam ao JSON"),
    ("calendario_por_ano.csv", planta_csv({"doenca": "Diarreia", "ano": "2025"}, "casos", lambda V: linha(V, "calendario_por_ano.csv", doenca="Diarreia", ano="2025")["casos"]), "entre tabelas: diarreia por mês contra diarreia por serviço"),
    ("leptospirose_capitais.csv", planta_csv({"lugar": "Rio Branco"}, "letalidade", lambda V: round(linha(V, "leptospirose_capitais.csv", lugar="Rio Branco")["letalidade"], 1)), "porcentagem com denominador publicado"),
    ("resultados.json", planta_json(["leptospirose", "sem_2016_2018_2019"], lambda V: lp(V)["sem_2016_2018_2019"]), "entre períodos: retirada de três anos"),
    ("calendario.csv", planta_csv({"doenca": "Leptospirose", "mes": "3"}, "menor", lambda V: round(linha(V, "calendario.csv", doenca="Leptospirose", mes="3")["menor"], 1)), "menor mês da leptospirose"),
    ("fichas.json", lambda t, V: t.replace("foram menos de 10 em", f"foram {V['R']['calor']['outras'][1]} em"), "ficha 4: total de mortes por calor"),
    ("calor_mortes_capitais.csv", planta_csv({"capital": "Teresina"}, "com_codigo_de_calor", lambda V: linha(V, "calor_mortes_capitais.csv", capital="Teresina")["com_codigo_de_calor"]), "calor: uma capital volta a ter valor próprio"),
    ("resultados.json", planta_json(["calor", "capitais_com_zero"], lambda V: V["R"]["calor"]["capitais_com_zero"]), "calor: volta o número de capitais com zero"),
    ("saude.md", lambda t, V: t.replace("traz mais de 60 por", f"traz {lp(V)['outro_caminho_sim']['mortes_sim']} por"), "report: total do outro registro de mortes"),
    ("SAUDE.md", lambda t, V: t + f"\nEm 2026, {linha(V, 'diarreia_quem_notifica.csv', ano='2020')['posto']} casos.\n", "exploração: contagem pequena no texto"),
]

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    V = refazer(); E, n = conferir(BASE, REPORT, V); P = privacidade(BASE, textos(BASE, REPORT, EXPL), V)
    print(f"{n} conferências, {len(E)} divergências"); print(*E, sep="\n")
    print(f"privacidade: {len(P)} vazamentos"); print(*P, sep="\n")
    if "--plantar" in sys.argv:
        def copia(d, arq, f):
            """Cópia com um erro. A exploração vai para uma subpasta: no Windows, saude.md e SAUDE.md são o mesmo nome."""
            (d / "x").mkdir()
            for p in [*BASE.glob("*.csv"), *BASE.glob("*.json"), REPORT]: shutil.copy(p, d)
            shutil.copy(EXPL, d / "x/SAUDE.md"); p = d / "x/SAUDE.md" if arq == "SAUDE.md" else d / arq
            t = p.read_text("utf8"); novo = f(t); assert novo != t, "plantio não alterou: " + arq
            p.write_text(novo, encoding="utf8")
        pegos = 0
        for arq, f, oque in PLANTIOS:
            with tempfile.TemporaryDirectory() as d:
                d = Path(d); copia(d, arq, f); e = [x for x in conferir(d, d / "saude.md", V)[0] if x not in E]   # só divergência nova conta
            pegos += bool(e); print("PEGO  " if e else "PASSOU", oque, "|", e[0][:110] if e else "")
        print(f"{pegos} de {len(PLANTIOS)} erros plantados foram pegos")
        vaz = 0
        for arq, f, oque in VAZAMENTOS:
            with tempfile.TemporaryDirectory() as d:
                d = Path(d); copia(d, arq, lambda t: f(t, V)); e = [x for x in privacidade(d, textos(d, d / "saude.md", d / "x/SAUDE.md"), V) if x not in P]
            vaz += bool(e); print("PEGO  " if e else "PASSOU", oque, "|", re.sub(r"\d", "#", e[0][:110]) if e else "")
        print(f"{vaz} de {len(VAZAMENTOS)} vazamentos plantados foram pegos pelo teste de privacidade")
        if pegos < len(PLANTIOS) or vaz < len(VAZAMENTOS): sys.exit(1)
    sys.exit(bool(E or P))

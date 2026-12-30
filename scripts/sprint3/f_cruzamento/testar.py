# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy==2.6.0", "pandas==3.1.2", "pyarrow==25.0.1", "h3==4.5.1"]
# ///
"""Refaz os agregados por outro caminho e confere o sigilo. Os textos ficam em testar_textos.py.

    uv run scripts/sprint3/f_cruzamento/testar.py [raiz]

Nao importa cruzar.py. Le os CSV (o cruzamento le os Parquet), refaz a superficie a partir das cenas e troca o sorteio
de linhas por pesos. Todo numero de resultados.json e comparado: numero sem conferencia e falha.
"""
import csv
import hashlib
import json
import math
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import h3
import numpy as np
import pandas as pd

RAIZ = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3]
A, C, F = (RAIZ / "data" / "sprint3" / p for p in ("a_grade", "c_superficie", "f_cruzamento"))
SIDRA = {"moradores": 2428708, "idosos_60": 365976, "criancas_0_4": 138704}  # IBGE, SIDRA 4714 e 9514 (NOVO-S3A-01)
COL = {"moradores": "pop_dasimetrica", "idosos_60": "idosos_60", "criancas_0_4": "criancas_0_4"}
falhas: list[str] = []
feitos = 0


def confere(nome: str, ok: bool, detalhe="") -> None:
    global feitos
    feitos += 1
    if not ok:
        falhas.append(f"{nome}: {detalhe}")


ler = lambda p: list(csv.DictReader(p.open(encoding="utf-8-sig", newline="")))
fl = lambda v: float(v) if v not in ("", None) else math.nan
R = json.loads((F / "resultados.json").read_text("utf-8"))

# ---------- entradas e juncao, sem pandas
expo = {r["h3_r9"]: r for r in ler(A / "exposicao_h3_r9.csv")}
lst = {r["h3_r9"]: r for r in ler(C / "lst_h3_r9.csv")}
H = sorted(expo)
tot = {g: math.fsum(fl(r[c]) for r in expo.values()) for g, c in COL.items()}
for g in COL:
    confere(f"soma municipal da S3-A, {g}", abs(tot[g] - SIDRA[g]) < .05, f"{tot[g]:.2f} contra {SIDRA[g]}")
sup3c = json.loads((C / "resultados.json").read_text("utf-8"))
confere("hexagonos da S3-C", len(lst) == sup3c["cobertura"]["hexagonos"] == R["cobertura"]["hexagonos_da_superficie"], f"{len(lst)}")
confere("hexagonos da S3-C no report 006", f"{len(lst):,}".replace(",", ".") in (RAIZ / "reports" / "006-onde-a-cidade-esquenta.md").read_text("utf-8"))
confere("hexagonos da S3-A", len(expo) == len(H) == 2661, f"{len(expo)}")
confere("S3-C contida na S3-A", set(lst) <= set(expo))
confere("S3-C e a parte com centro no municipio", set(lst) == {k for k, r in expo.items() if r["centro_contido"] == "True"})

# ---------- emissividade: a S3-C guarda as duas contas do hexagono mais quente e do contraste entre grupos
q3 = sup3c["hexagono_mais_quente"]
for c in ("dif_cidade_C", "dif_3_cenas_C", "dif_3_cenas_emissividade_unica_C"):
    confere(f"S3-C, {c} no hexagono mais quente", abs(fl(lst[q3["h3_r9"]][c]) - q3[c]) < .006, f"{lst[q3['h3_r9']][c]} contra {q3[c]}")
pq = pd.read_parquet(C / "lst_h3_r9.parquet").set_index("h3_r9")
for c in ("dif_cidade_C", "dif_3_cenas_C", "dif_3_cenas_emissividade_unica_C", "dif_sem_pixels_de_agua_C", "frac_arvore", "frac_construido"):
    confere(f"S3-C, {c} igual no CSV e no Parquet", len(pq) == len(lst) and np.allclose([fl(lst[k][c]) if k in lst else math.nan for k in pq.index], pq[c], atol=1e-6, equal_nan=True))

pe = pd.read_parquet(A / "exposicao_h3_r9.parquet").set_index("h3_r9")
for c in ("pop_dasimetrica", "idosos_60", "criancas_0_4", "renda_resp_media", "pct_moradores_sem_arvore", "area_municipio_m2"):
    confere(f"S3-A, {c} igual no CSV e no Parquet", len(pe) == len(expo) and np.allclose([fl(expo[k][c]) for k in pe.index], pe[c], atol=1e-6, equal_nan=True))

# ---------- superficie refeita das cenas
ids = [r["id"] for r in ler(C / "cenas_usadas.csv")]
obs = pd.read_parquet(C / "observacoes_h3_cena.parquet", columns=["h3_r9", "id", "dif_cidade_C"])
refeita = obs[obs["id"].isin(ids)].groupby("h3_r9")["dif_cidade_C"].median()
d = max(abs(refeita.get(k, math.nan) - fl(r["dif_cidade_C"])) for k, r in lst.items())
confere("superficie igual a mediana das cenas", d < 2e-3, f"maior diferenca {d}")

col = lambda t, c: np.array([fl(t[k][c]) if k in t else math.nan for k in H])
P, ren, arv, S = col(expo, "pop_dasimetrica"), col(expo, "renda_resp_media"), col(expo, "pct_moradores_sem_arvore"), col(lst, "dif_cidade_C")
G = {g: col(expo, c) for g, c in COL.items()}
AREA = col(expo, "area_municipio_m2") / 1e6
tem = np.isfinite(S) & np.array([lst.get(k, {}).get("poucas_observacoes") == "False" for k in H])
com = tem & np.isfinite(ren) & np.isfinite(arv) & (P > 0)
alt = {c: col(lst, c) for c in ("frac_arvore", "frac_construido", "dif_3_cenas_C", "dif_3_cenas_emissividade_unica_C", "dif_sem_pixels_de_agua_C", "dif_ic95_sup_C", "dif_ic95_inf_C")}
flag = lambda c: np.array([lst.get(k, {}).get(c) == "True" for k in H])


def corte(v, m, q):
    """Quantil por moradores, andando linha a linha."""
    par, ac = sorted((float(v[i]), i) for i in np.flatnonzero(m)), 0.0
    alvo = q * float(np.cumsum([P[i] for _, i in par])[-1])
    for t, i in par:
        ac += P[i]
        if ac >= alvo:
            return t
    return par[-1][0]


E: dict = {}  # esperado


def agr(m, publicar=True):
    if (m & (P > 0)).sum() < 10:
        return {"suprimido": "menos de 10 hexagonos com moradores"}
    s = {"hexagonos": int(m.sum()), "hexagonos_com_moradores": int((m & (P > 0)).sum()), "area_km2": math.fsum(AREA[m])}
    for g, v in G.items():
        s[g] = round(math.fsum(v[m]) / (1000 if g == "moradores" else 100)) * (1000 if g == "moradores" else 100)
        s["pct_" + g] = 100 * math.fsum(v[m]) / SIDRA[g]
    s["idosos_e_criancas"] = s["idosos_60"] + s["criancas_0_4"]
    return s


E["cobertura"] = {"hexagonos_da_exposicao": 2661, "hexagonos_da_superficie": len(lst), "com_superficie": agr(tem), "sem_superficie": agr(~tem),
                  "sem_superficie_com_centro_fora_do_municipio": sum(expo[k]["centro_contido"] == "False" for k in np.array(H)[~tem]), "com_superficie_renda_e_arvore": agr(com)}
LIM = [("mais de 2 abaixo", -99, -2), ("0,5 a 2 abaixo", -2, -.5), ("ate 0,5 de diferenca", -.5, .5), ("0,5 a 1 acima", .5, 1), ("1 a 1,5 acima", 1, 1.5), ("1,5 ou mais acima", 1.5, 99)]
em = lambda s, a, b: tem & (np.nan_to_num(s, nan=999) >= a) & (np.nan_to_num(s, nan=999) < b)
E["faixas"] = {n: agr(em(S, a, b)) for n, a, b in LIM}
confere("faixas somam a cobertura", sum(E["faixas"][n]["hexagonos"] for n, *_ in LIM) == int(tem.sum()))
E["distribuicao_por_morador_C"] = {f"p{q}": corte(S, tem, q / 100) for q in (5, 10, 25, 50, 75, 90, 95)} | {"largura_mediana_do_intervalo_do_hexagono_C": corte(alt["dif_ic95_sup_C"] - alt["dif_ic95_inf_C"], tem, .5)}
E["media_por_grupo_C"] = {g: math.fsum(v[tem] * S[tem]) / math.fsum(v[tem]) for g, v in G.items()}
RQ, AQ = [corte(ren, np.isfinite(ren), q / 5) for q in (1, 2, 3, 4)], [corte(arv, com, q / 5) for q in (1, 2, 3, 4)]
E["limiares"] = {"renda_quintis_R$": RQ, "renda_ate_50pct_R$": corte(ren, np.isfinite(ren), .5), "superficie_mais_quente_C": {str(q): corte(S, tem, 1 - q / 100) for q in (10, 20, 30)}, "sem_arvore_quintis_pct": AQ}
quente = lambda s, q: tem & np.isfinite(s) & (np.nan_to_num(s, nan=-999) >= corte(s, tem & np.isfinite(s), 1 - q / 100))
CO = {"central": (40, 50, 20), "estrito": (20, 60, 10), "amplo": (50, 40, 30), "renda_20": (20, 50, 20), "arvore_40": (40, 40, 20), "arvore_60": (40, 60, 20), "quente_10": (40, 50, 10), "quente_30": (40, 50, 30)}
E["parametros"] = {"cortes": {k: list(v) for k, v in CO.items()}, "bloco_km": 5.0, "reamostragens": 2000, "reamostragens_de_cenas": 400, "minimo_de_hexagonos": 10}
lug = {n: tem & (np.nan_to_num(ren, nan=1e9) <= corte(ren, np.isfinite(ren), r / 100)) & (np.nan_to_num(arv, nan=-1) >= a) for n, (r, a, _) in CO.items()}
E["condicoes"] = {}
for n, (r, a, q) in CO.items():
    m, h = lug[n], lug[n] & quente(S, q)
    c = E["condicoes"][n] = {"renda_ate_R$": corte(ren, np.isfinite(ren), r / 100), "sem_arvore_min_pct": a, "superficie_min_C": corte(S, tem, 1 - q / 100), "lugar": agr(m), "lugar_e_mais_quente": agr(h), "pct_esperado_se_nao_houvesse_relacao": q}
    if "suprimido" not in c["lugar_e_mais_quente"]:
        c["pct_dos_moradores_do_lugar_na_parte_quente"] = 100 * P[h].sum() / P[m].sum()
        c["pct_dos_idosos_e_criancas_que_saem"] = 100 - 100 * sum(G[g][h].sum() for g in ("idosos_60", "criancas_0_4")) / sum(G[g][m].sum() for g in ("idosos_60", "criancas_0_4"))
        fora = tem & ~quente(S, q)
        c["pct_que_sairia_na_cidade_toda"] = 100 * (G["idosos_60"][fora] + G["criancas_0_4"][fora]).sum() / (G["idosos_60"][tem] + G["criancas_0_4"][tem]).sum()
# a borda sem superficie e a unica diferenca para o numero da S3-A (50,6 mil idosos)
borda = (np.nan_to_num(ren, nan=1e9) <= corte(ren, np.isfinite(ren), .4)) & (np.nan_to_num(arv, nan=-1) >= 50)
confere("com a borda, repete o numero da S3-A", round(G["idosos_60"][borda].sum(), -2) == json.loads((A / "validacao_cidade.json").read_text("utf-8"))["retrato"]["idosos_em_areas_de_renda_menor"]["idosos_60_nelas_e_com_maioria_sem_arvore"])

# ---------- associacoes: pesos por bloco no lugar de linhas repetidas
geo = np.array([h3.cell_to_latlng(k) for k in H])
km = np.column_stack([geo[:, 1] * 111.32 * math.cos(math.radians(3.8)), geo[:, 0] * 110.57])
TRI = lug["central"]
fx = lambda v, c: sum((v > t).astype(int) for t in c)


def associar(m, y, lado=5.0, desl=(0., 0.), reps=1500):
    m = m & np.isfinite(y)
    i = np.flatnonzero(m)
    chave = [tuple(b) for b in np.floor(km[i] / lado + np.array(desl)).astype(int)]
    nomes = {b: j for j, b in enumerate(dict.fromkeys(chave))}
    b, nb = np.array([nomes[c] for c in chave]), len(nomes)
    r = np.random.default_rng(77)
    W = np.vstack([np.ones(len(i)), r.multinomial(nb, np.full(nb, 1 / nb), reps)[:, b]]) * P[i]  # linha 0 e a estimativa
    v = y[i]
    med = lambda k: (W[:, k] @ v[k]) / W[:, k].sum(1)
    pc = lambda k, h: 100 * W[:, k & h].sum(1) / W[:, k].sum(1)
    o = {}
    with np.errstate(all="ignore"):
        for nome, f in (("renda", fx(ren[i], RQ)), ("sem_arvore", fx(arv[i], AQ))):
            for q in range(5):
                o[f"{nome}_{q + 1}"] = med(f == q)
            o[f"{nome}_1_menos_5"] = o[f"{nome}_1"] - o[f"{nome}_5"]
        o["renda_5_menos_demais"] = o["renda_5"] - med(fx(ren[i], RQ) != 4)
        o["sem_arvore_1_menos_demais"] = o["sem_arvore_1"] - med(fx(arv[i], AQ) != 0)
        x1, x2 = np.log2(ren[i]), arv[i] / 10
        s = W.sum(1)
        cen = lambda z: z - (W @ z / s)[:, None]
        c1, c2, cy = cen(x1), cen(x2), cen(v)
        cov = lambda p, q: (W * p * q).sum(1) / s
        s11, s22, s12, s1y, s2y = cov(c1, c1), cov(c2, c2), cov(c1, c2), cov(c1, cy), cov(c2, cy)
        det = s11 * s22 - s12**2
        o["ajuste_dobro_da_renda"], o["ajuste_10_pontos_sem_arvore"] = (s22 * s1y - s12 * s2y) / det, (s11 * s2y - s12 * s1y) / det

        def posto(z):
            _, ini, g = np.unique(np.sort(z), return_index=True, return_inverse=True)
            ordem = np.argsort(z, kind="stable")
            t = np.add.reduceat(W[:, ordem], ini, axis=1)  # peso de cada valor distinto
            g = g[np.argsort(ordem)]
            return (np.cumsum(t, 1) - t / 2)[:, g] / s[:, None]

        def cor(p, q):
            p, q = p - (W * p).sum(1, keepdims=True) / s[:, None], q - (W * q).sum(1, keepdims=True) / s[:, None]
            return (W * p * q).sum(1) / np.sqrt((W * p * p).sum(1) * (W * q * q).sum(1))
        py = posto(v)
        o["correlacao_renda"], o["correlacao_sem_arvore"], o["correlacao_copa_vista_do_satelite"] = cor(py, posto(ren[i])), cor(py, posto(arv[i])), cor(py, posto(alt["frac_arvore"][i]))
        t, h = TRI[i], quente(y, 20)[i]
        o["triagem_media"], o["resto_media"] = med(t), med(~t)
        o["triagem_menos_resto"] = o["triagem_media"] - o["resto_media"]
        rica = fx(ren[i], RQ) == 4
        o["triagem_menos_maior_renda"], o["triagem_menos_resto_sem_maior_renda"] = med(t) - med(rica), med(t) - med(~(t | rica))
        for n in ("estrito", "amplo"):
            o[f"triagem_{n}_menos_resto"] = med(lug[n][i]) - med(~lug[n][i])
        o["pct_quente_na_triagem"], o["pct_quente_no_resto"] = pc(t, h), pc(~t, h)
        o["pct_quente_triagem_menos_resto"] = o["pct_quente_na_triagem"] - o["pct_quente_no_resto"]
    return {"hexagonos": len(i), "blocos": nb} | {k: [float(z[0]), *np.nanpercentile(z[1:], [2.5, 97.5]).tolist()] for k, z in o.items()}


urb = com & (np.nan_to_num(alt["frac_construido"]) >= .5)
CASOS = {"principal": (com, S), "blocos_3km": (com, S, 3.), "blocos_8km": (com, S, 8.), "so_cidade_construida": (urb, S), "sem_hexagonos_com_agua": (com & ~flag("tem_agua"), S),
         "sem_o_ponto_de_emissividade_baixa": (com & ~flag("emissividade_baixa"), S), "tres_cenas_emissividade_oficial": (com, alt["dif_3_cenas_C"]), "tres_cenas_emissividade_unica": (com, alt["dif_3_cenas_emissividade_unica_C"]),
         "blocos_deslocados_1": (com, S, 5., (.5, 0)), "blocos_deslocados_2": (com, S, 5., (0, .5)), "blocos_deslocados_3": (com, S, 5., (.5, .5))}


def explicada(m, com_idade):
    """Equacoes normais por bloco: retira cada decimo dos blocos somando matrizes."""
    c = [np.ones(len(H)), np.log2(ren), arv] + ([col(expo, "pct_idosos_60"), col(expo, "pct_criancas_0_4")] if com_idade else [])
    X, y, p = np.column_stack(c)[m], S[m], P[m]
    _, b = np.unique(np.floor(km[m] / 5).astype(int), axis=0, return_inverse=True)
    b, nb = b.ravel(), b.max() + 1
    XX, Xy = np.stack([(X[b == j] * p[b == j, None]).T @ X[b == j] for j in range(nb)]), np.stack([(X[b == j] * p[b == j, None]).T @ y[b == j] for j in range(nb)])
    var = p @ (y - p @ y / p.sum()) ** 2
    am, r, cv = 1 - p @ (y - X @ np.linalg.solve(XX.sum(0), Xy.sum(0))) ** 2 / var, np.random.default_rng(5), []
    for _ in range(60):
        f, e = r.permutation(nb) % 10, 0.0
        for k in range(10):
            t = f[b] == k
            e += p[t] @ (y[t] - X[t] @ np.linalg.solve(XX[f != k].sum(0), Xy[f != k].sum(0))) ** 2
        cv.append(1 - e / var)
    return {"amostra": am, "blocos_nao_vistos": float(np.mean(cv))}


# ---------- cenas sorteadas
piv = obs[obs["id"].isin(ids)].pivot(index="h3_r9", columns="id", values="dif_cidade_C").reindex(np.array(H)[tem]).to_numpy(float)
i_tem, hot = np.flatnonzero(tem), quente(S, 20)
G["idosos_e_criancas"] = G["idosos_60"] + G["criancas_0_4"]


def uma_cena(sem):
    z, r = np.full(len(H), np.nan), np.random.default_rng(9000 + sem)
    M = np.sort(piv[:, r.integers(0, piv.shape[1], piv.shape[1])], axis=1)  # NaN vai para o fim
    n = np.isfinite(M).sum(1)
    k = np.arange(len(M))
    with np.errstate(all="ignore"):
        z[i_tem] = np.where(n > 0, (M[k, np.maximum(n - 1, 0) // 2] + M[k, n // 2]) / 2, np.nan)
    o = {("f", n, g): G[g][em(z, a, b)].sum() for n, a, b in LIM for g in COL}
    ord_ = i_tem[np.argsort(z[i_tem])]
    ac = np.cumsum(P[ord_]) / P[ord_].sum()
    top = {q: tem & (z >= z[ord_[np.argmax(ac >= 1 - q / 100)]]) for q in (10, 20, 30)}
    for n, (_, _, q) in CO.items():
        o |= {("c", n, g): G[g][lug[n] & top[q]].sum() for g in G} | {("c", n, "area_km2"): AREA[lug[n] & top[q]].sum()}
    return o | {"mesmos": 100 * P[top[20] & hot].sum() / P[hot].sum(), "tri": 100 * P[top[20] & TRI].sum() / P[TRI].sum()}, top[20]


with ThreadPoolExecutor() as ex:
    fa = {n: ex.submit(associar, *a) for n, a in CASOS.items()}
    fv = {f"{n}|{s}": ex.submit(explicada, m, i) for n, i in (("renda_e_arvore", False), ("renda_arvore_e_idade", True)) for s, m in (("cidade", com), ("so_cidade_construida", urb))}
    sc = list(ex.map(uma_cena, range(400)))
    E["associacao"], E["variacao_da_superficie_explicada"] = {k: f.result() for k, f in fa.items()}, {k: f.result() for k, f in fv.items()}
ic = {k: np.percentile([o[k] for o, _ in sc], [2.5, 97.5]).tolist() for k in sc[0][0]}
for n, *_ in LIM:
    E["faixas"][n]["intervalo_por_cenas"] = {g: ic["f", n, g] for g in COL}
for n in CO:
    if "suprimido" not in E["condicoes"][n]["lugar_e_mais_quente"]:
        E["condicoes"][n]["lugar_e_mais_quente"]["intervalo_por_cenas"] = {g: ic["c", n, g] for g in (*G, "area_km2")}
frq = np.mean([h for _, h in sc], 0)
mesmo = lambda s: 100 * P[quente(s, 20) & hot].sum() / P[hot].sum()
E["acrescenta"] = {"mesmos_moradores_no_quinto_mais_quente_pct": {"cenas_sorteadas": [float(np.median([o["mesmos"] for o, _ in sc])), *ic["mesmos"]], "tres_cenas_emissividade_oficial": mesmo(alt["dif_3_cenas_C"]),
                                                                  "tres_cenas_emissividade_unica": mesmo(alt["dif_3_cenas_emissividade_unica_C"]), "sem_pixels_de_agua": mesmo(alt["dif_sem_pixels_de_agua_C"])},
                   "pct_quente_na_triagem_por_cenas": ic["tri"], "pct_dos_moradores_sempre_ou_nunca_no_quinto_mais_quente": 100 * P[tem & ((frq >= .95) | (frq <= .05))].sum() / P[tem].sum(),
                   "correlacao_superficie_e_utci_005": {"rho": .039, "pares": 260, "estacoes": 11, "ic95_se_os_pares_fossem_independentes": [-.083, .160]}}

# ---------- sigilo, refeito: o que um leitor com a tabela publica conseguiria isolar
pubt = {r["h3_r9"]: r for r in ler(A / "exposicao_h3_r9_publica.csv")}
conj = {"mun": np.ones(len(H), bool), "com": tem, "sem": ~tem, "comp": com} | {"f" + n: em(S, a, b) for n, a, b in LIM} | {"l" + n: m for n, m in lug.items()} | {"q" + n: m & quente(S, CO[n][2]) for n, m in lug.items()}
conj = {k: m for k, m in conj.items() if (m & (P > 0)).sum() >= 10}
exatas = vaza = nd = 0
for g, c in COL.items():
    esc = np.array([pubt[k][c] == "" for k in H]) & (P > 0)
    M = np.stack(list(conj.values())).astype(int)
    alvos = [(m, 1) for m in M] + [(M[i] - M[j], 2) for i in range(len(M)) for j in range(len(M)) if i != j and (M[i] >= M[j]).all()]
    nd += len(alvos)
    for m, k in alvos:
        z = np.flatnonzero((m > 0) & esc)
        if len(z) == 1:
            exatas += 1
            vaza += G[g][z[0]] > k * (1000 if g == "moradores" else 100) / 2
hab = {k: frozenset(np.flatnonzero(m & (P > 0))) for k, m in conj.items()}
passo = min(len(a - b_) for a in hab.values() for b_ in hab.values() if b_ < a)
confere("agregados encaixados diferem por 10 hexagonos ou mais", passo >= 10, passo)
E["sigilo"] = {"menor_diferenca_entre_conjuntos_encaixados_hexagonos_com_moradores": passo, "conjuntos": len(conj), "menor_conjunto_hexagonos_com_moradores": min(int((m & (P > 0)).sum()) for m in conj.values()), "diferencas_avaliadas": nd, "isolam_uma_celula_se_fossem_exatas": exatas, "isolam_uma_celula_com_o_arredondamento": int(vaza)}
confere("nenhuma diferenca revela celula", vaza == 0, vaza)
E["leia"] = R["leia"]
E["entradas_sha256"] = {k: hashlib.sha256(((A if k.startswith("expo") else C) / k).read_bytes()).hexdigest() for k in R["entradas_sha256"]}


# ---------- comparacao de tudo
def comparar(r, e, cam="") -> None:
    if isinstance(e, dict):
        confere(f"chaves de {cam or 'resultados.json'}", isinstance(r, dict) and set(r) == set(e), sorted(set(r) ^ set(e)) if isinstance(r, dict) else r)
        for k in [k for k in e if isinstance(r, dict) and k in r]:
            comparar(r[k], e[k], f"{cam}/{k}")
    elif isinstance(e, list) and len(e) in (2, 3) and ("intervalo_por_cenas" in cam or "/associacao" in cam or "por_cenas" in cam or "cenas_sorteadas" in cam):
        inf, sup = e[-2:]
        u = 1000 if cam.endswith("moradores") and "intervalo" in cam else 100 if "intervalo" in cam and "area" not in cam else .1 if "area" in cam else 1 if "pct" in cam else .01
        tol = .25 * (sup - inf) + u  # sorteios diferentes: pontas proximas, nao iguais
        confere(f"intervalo {cam}", len(r) == len(e) and abs(r[-2] - inf) <= tol and abs(r[-1] - sup) <= tol, f"{r} contra {e}")
        if len(e) == 3:
            confere(f"valor {cam}", abs(r[0] - e[0]) <= (.6 if "pct" in cam else .0051), f"{r[0]} contra {e[0]}")
    elif isinstance(e, list):
        confere(f"tamanho {cam}", len(r) == len(e))
        for i, (a, b) in enumerate(zip(r, e)):
            comparar(a, b, f"{cam}/{i}")
    elif isinstance(e, float):
        tol = .51 if "R$" in cam or cam.endswith(("parte_quente", "que_saem", "cidade_toda")) else .03 if "blocos_nao_vistos" in cam else 2 if "sempre_ou_nunca" in cam else .051 if any(t in cam for t in ("pct", "area", "/sem_arvore_q")) else .0051
        confere(cam, isinstance(r, (int, float)) and abs(r - e) <= tol, f"{r} contra {e}")
    else:
        nome = f"SHA-256 da entrada {cam}" if "sha256" in cam else cam
        confere(nome, r == e, f"{r} contra {e}")


comparar(R, E)

# ---------- tabela interna
j = pd.read_parquet(F / "juncao_h3_r9.parquet").set_index("h3_r9").reindex(H)
confere("juncao: superficie", np.allclose(j["superficie_C"], np.where(tem, S, np.nan), atol=1e-6, equal_nan=True))
confere("juncao: moradores", np.allclose(j["pop_dasimetrica"], P, atol=1e-6))
confere("juncao: triagem e quinto", (j["triagem_central"].to_numpy() == TRI).all() and (j["quinto_mais_quente"].to_numpy() == hot).all())

print("\n".join("FALHA " + f[:400] for f in falhas))
print(f"{feitos - len(falhas)} de {feitos} conferencias passaram")
sys.exit(bool(falhas))

# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy==2.6.0", "pandas==3.1.2", "pyarrow==25.0.1", "h3==4.5.1"]
# ///
"""Junta exposicao (S3-A) e superficie (S3-C) por hexagono e grava so agregados.

    uv run scripts/sprint3/f_cruzamento/cruzar.py [raiz]

Associacao entre lugares, nao causa. Superficie por volta das 9h45: nao e ar, sensacao termica nem noite.
Saidas em data/sprint3/f_cruzamento/: juncao_h3_r9.parquet (interna, fora do git) e resultados.json.
"""
import hashlib
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import h3
import numpy as np
import pandas as pd

RAIZ = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3]
A, C, F = (RAIZ / "data" / "sprint3" / p for p in ("a_grade", "c_superficie", "f_cruzamento"))
ENTRADAS = {"exposicao_h3_r9.parquet": A, "exposicao_h3_r9_publica.parquet": A, "lst_h3_r9.parquet": C,
            "observacoes_h3_cena.parquet": C, "cenas_usadas.csv": C}
GRUPOS = {"moradores": "pop_dasimetrica", "idosos_60": "idosos_60", "criancas_0_4": "criancas_0_4"}
UNIDADE = {"moradores": 1000, "idosos_60": 100, "criancas_0_4": 100}  # arredondamento da S3-A (AUDIT_S3A_R2, R2-1)
FAIXAS = [-np.inf, -2, -0.5, 0.5, 1, 1.5, np.inf]                     # juncao das faixas do mapa do report 006
NOMES = ["mais de 2 abaixo", "0,5 a 2 abaixo", "ate 0,5 de diferenca", "0,5 a 1 acima", "1 a 1,5 acima", "1,5 ou mais acima"]
# (renda: % dos moradores nos lugares de menor renda; arvore: % minimo sem arvore na quadra; quente: % dos moradores na superficie mais quente)
CORTES = {"central": (40, 50, 20), "estrito": (20, 60, 10), "amplo": (50, 40, 30), "renda_20": (20, 50, 20),
          "arvore_40": (40, 40, 20), "arvore_60": (40, 60, 20), "quente_10": (40, 50, 10), "quente_30": (40, 50, 30)}
MIN_HEX = 10          # nenhum agregado, nem diferenca entre dois agregados encaixados, com menos hexagonos habitados que isto
BLOCO_KM, REPS, REPS_CENAS, SEMENTE = 5.0, 2000, 400, 20261229


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def arred(v: float, u: int) -> int:
    return int(round(float(v) / u) * u)


def quantil(v: np.ndarray, p: np.ndarray, q: float) -> float:
    """Menor valor em que a soma dos pesos chega a q."""
    o = np.argsort(v, kind="stable")
    k = np.cumsum(p[o])
    return float(v[o][min(np.searchsorted(k, q * k[-1]), len(o) - 1)])


def media(v, p) -> float:
    return float((v * p).sum() / p.sum())


def ordem(v: np.ndarray, p: np.ndarray) -> np.ndarray:
    """Posicao media ponderada (0 a 1), com empates."""
    u, i = np.unique(v, return_inverse=True)
    s = np.bincount(i, p)
    return ((np.cumsum(s) - s / 2) / s.sum())[i]


def correl(a, b, p) -> float:
    a, b = a - media(a, p), b - media(b, p)
    return media(a * b, p) / (media(a * a, p) * media(b * b, p)) ** 0.5


# ---------- juncao
e = pd.read_parquet(A / "exposicao_h3_r9.parquet")
l = pd.read_parquet(C / "lst_h3_r9.parquet")
pub = pd.read_parquet(A / "exposicao_h3_r9_publica.parquet").set_index("h3_r9")
if not set(l["h3_r9"]) <= set(e["h3_r9"]):
    raise SystemExit("ha hexagono da S3-C fora da grade da S3-A")
x = e.merge(l, on="h3_r9", how="left", validate="one_to_one", indicator="_origem").sort_values("h3_r9").reset_index(drop=True)
x["tem_superficie"] = (x["_origem"] == "both") & ~x["poucas_observacoes"].fillna(True).astype(bool) & x["dif_cidade_C"].notna()
x["superficie_C"] = x["dif_cidade_C"].where(x["tem_superficie"])
x["faixa"] = pd.cut(x["superficie_C"], FAIXAS, labels=NOMES, right=False).astype(object)
lat, lon = np.array([h3.cell_to_latlng(c) for c in x["h3_r9"]]).T
XK, YK = lon * 111.32 * np.cos(np.radians(3.8)), lat * 110.57  # mesma conta da S3-C


def blocos(km: float, dx: float = 0, dy: float = 0) -> np.ndarray:
    return pd.factorize(pd.Series(np.floor(XK / km + dx).astype(int).astype(str)) + "_" + pd.Series(np.floor(YK / km + dy).astype(int).astype(str)))[0]


x["bloco"] = blocos(BLOCO_KM)
P = x["pop_dasimetrica"].to_numpy()
renda, sem_arv, sup = (x[c].to_numpy(float) for c in ("renda_resp_media", "pct_moradores_sem_arvore", "superficie_C"))
com_sup = x["tem_superficie"].to_numpy()
completo = com_sup & np.isfinite(renda) & np.isfinite(sem_arv) & (P > 0)
R: dict = {"leia": "So agregados: moradores em milhar; idosos e criancas em centena. Associacao entre lugares, nao causa. Renda do lugar, nao da pessoa. "
                   "Superficie por volta das 9h45, em C de diferenca para a mediana da cidade; nao e ar, sensacao termica nem noite.",
           "entradas_sha256": {n: sha(d / n) for n, d in ENTRADAS.items()},
           "parametros": {"cortes": CORTES, "bloco_km": BLOCO_KM, "reamostragens": REPS, "reamostragens_de_cenas": REPS_CENAS, "minimo_de_hexagonos": MIN_HEX}}
publicados: dict[str, np.ndarray] = {}  # todo conjunto cujas somas saem daqui, para a conferencia de sigilo


def soma(nome: str, m: np.ndarray, pct: bool = True) -> dict:
    n = int((m & (P > 0)).sum())
    if n < MIN_HEX:
        return {"suprimido": f"menos de {MIN_HEX} hexagonos com moradores"}
    publicados[nome] = m
    s = {"hexagonos": int(m.sum()), "hexagonos_com_moradores": n, "area_km2": round(float(x.loc[m, "area_municipio_m2"].sum() / 1e6), 1)}
    for g, c in GRUPOS.items():
        v = float(x.loc[m, c].sum())
        s[g] = arred(v, UNIDADE[g])
        if pct:
            s["pct_" + g] = round(v / float(x[c].sum()) * 100, 1)
    s["idosos_e_criancas"] = s["idosos_60"] + s["criancas_0_4"]
    return s


# ---------- 1. cobertura
fora = ~com_sup
R["cobertura"] = {"hexagonos_da_exposicao": len(x), "hexagonos_da_superficie": int((x["_origem"] == "both").sum()), "com_superficie": soma("com_superficie", com_sup),
                  "sem_superficie": soma("sem_superficie", fora), "sem_superficie_com_centro_fora_do_municipio": int((fora & ~x["centro_contido"]).sum()),
                  "com_superficie_renda_e_arvore": soma("completo", completo)}

# ---------- 2. moradores por faixa de superficie
R["faixas"] = {n: soma("faixa: " + n, (x["faixa"] == n).to_numpy()) for n in NOMES}
qs = {q: quantil(sup[com_sup], P[com_sup], q / 100) for q in (5, 10, 25, 50, 75, 90, 95)}
larg = (x["dif_ic95_sup_C"] - x["dif_ic95_inf_C"]).to_numpy()
R["distribuicao_por_morador_C"] = {f"p{k}": round(v, 2) for k, v in qs.items()} | {"largura_mediana_do_intervalo_do_hexagono_C": round(quantil(larg[com_sup], P[com_sup], .5), 2)}
R["media_por_grupo_C"] = {g: round(media(sup[com_sup], x.loc[com_sup, c].to_numpy()), 2) for g, c in GRUPOS.items()}

# ---------- cortes de renda, arvore e superficie
tem_renda = np.isfinite(renda)
RENDA_Q = [quantil(renda[tem_renda], P[tem_renda], q / 5) for q in (1, 2, 3, 4)]


def limiar_renda(q):  # mesma ordem de moradores que a S3-A usa nas faixas
    return quantil(renda[tem_renda], P[tem_renda], q / 100)


def lugar(r, a) -> np.ndarray:
    return (renda <= limiar_renda(r)) & (np.nan_to_num(sem_arv, nan=-1) >= a) & com_sup


def quente(s: np.ndarray, q) -> np.ndarray:
    ok = np.isfinite(s) & com_sup
    return ok & (np.nan_to_num(s, nan=-99) >= quantil(s[ok], P[ok], 1 - q / 100))


R["limiares"] = {"renda_quintis_R$": [round(v) for v in RENDA_Q], "renda_ate_50pct_R$": round(limiar_renda(50)),
                 "superficie_mais_quente_C": {str(q): round(quantil(sup[com_sup], P[com_sup], 1 - q / 100), 2) for q in (10, 20, 30)}}

# ---------- 3. superficie, renda e arvore, em blocos
fr = np.digitize(renda, RENDA_Q, right=True)
ARV = [quantil(sem_arv[completo], P[completo], q / 5) for q in (1, 2, 3, 4)]
fa = np.digitize(sem_arv, ARV, right=True)
R["limiares"]["sem_arvore_quintis_pct"] = [round(v, 1) for v in ARV]
hot20 = quente(sup, 20)
LUG = {n: lugar(r, a) for n, (r, a, _) in CORTES.items()}
TRI = LUG["central"]


def ols(X, y, p):
    w = np.sqrt(p)[:, None]
    return np.linalg.lstsq(X * w, y * w[:, 0], rcond=None)[0]


def desenho(cols):
    d = {"renda": np.log2(renda), "arvore": sem_arv / 10, "idosos": x["pct_idosos_60"].to_numpy() / 10, "criancas": x["pct_criancas_0_4"].to_numpy() / 10}
    return np.column_stack([np.ones(len(x))] + [d[c] for c in cols])


X2, COPA = desenho(("renda", "arvore")), x["frac_arvore"].to_numpy()


def medidas(k: np.ndarray, y: np.ndarray, hot: np.ndarray) -> dict:
    """Tudo que recebe intervalo por blocos. k: linhas sorteadas (com repeticao)."""
    p, v = P[k], y[k]
    d = {}
    for nome, f in (("renda", fr[k]), ("sem_arvore", fa[k])):
        for q in range(5):
            m = f == q
            d[f"{nome}_{q + 1}"] = media(v[m], p[m]) if m.any() else np.nan
        d[f"{nome}_1_menos_5"] = d[f"{nome}_1"] - d[f"{nome}_5"]
        q5 = f == (4 if nome == "renda" else 0)  # maior renda; menor parcela sem arvore
        d[f"{nome}_{5 if nome == 'renda' else 1}_menos_demais"] = media(v[q5], p[q5]) - media(v[~q5], p[~q5]) if q5.any() else np.nan
    X = X2[k]
    b = ols(X, v, p)
    d["ajuste_dobro_da_renda"], d["ajuste_10_pontos_sem_arvore"] = b[1], b[2]
    pos = ordem(v, p)
    d["correlacao_renda"], d["correlacao_sem_arvore"] = correl(pos, ordem(renda[k], p), p), correl(pos, ordem(sem_arv[k], p), p)
    d["correlacao_copa_vista_do_satelite"] = correl(pos, ordem(COPA[k], p), p)
    t, h = TRI[k], hot[k]
    d["triagem_media"], d["resto_media"] = media(v[t], p[t]), media(v[~t], p[~t])
    d["triagem_menos_resto"] = d["triagem_media"] - d["resto_media"]
    # "o resto" junta lugares opostos: separa o quinto de maior renda dos demais (AUDIT_S3F, F2)
    rica = fr[k] == 4
    d["triagem_menos_maior_renda"] = d["triagem_media"] - media(v[rica], p[rica]) if rica.any() else np.nan
    d["triagem_menos_resto_sem_maior_renda"] = d["triagem_media"] - media(v[~t & ~rica], p[~t & ~rica])
    for n in ("estrito", "amplo"):
        c = LUG[n][k]
        d[f"triagem_{n}_menos_resto"] = media(v[c], p[c]) - media(v[~c], p[~c])
    d["pct_quente_na_triagem"], d["pct_quente_no_resto"] = 100 * media(h[t], p[t]), 100 * media(h[~t], p[~t])
    d["pct_quente_triagem_menos_resto"] = d["pct_quente_na_triagem"] - d["pct_quente_no_resto"]
    return d


def com_intervalo(m: np.ndarray, y=None, km=BLOCO_KM, dx=0.0, dy=0.0, reps=REPS) -> dict:
    y = sup if y is None else y
    m = m & np.isfinite(y)
    g = blocos(km, dx, dy)
    us = np.unique(g[m])
    grup = [np.flatnonzero(m & (g == u)) for u in us]
    r = np.random.default_rng(SEMENTE)
    hot = quente(y, 20)
    ponto = medidas(np.flatnonzero(m), y, hot)
    bs = [medidas(np.concatenate([grup[i] for i in r.integers(0, len(us), len(us))]), y, hot) for _ in range(reps)]
    out = {"hexagonos": int(m.sum()), "blocos": len(us)}
    for c, v in ponto.items():
        ic = np.nanpercentile([b[c] for b in bs], [2.5, 97.5])
        # porcentagem de moradores sai inteira: com casas decimais, refaria a soma com precisao de poucas pessoas
        out[c] = [round(float(t)) if c.startswith("pct_") else round(float(t), 2) for t in (v, *ic)]
    return out


def r2_blocos(cols, m, y) -> dict:
    """Variacao explicada em blocos nao vistos: media de 20 sorteios em 10 partes, ponderada por moradores."""
    X, g = desenho(cols), blocos(BLOCO_KM)
    m = m & np.isfinite(y) & np.isfinite(X).all(axis=1)
    X, v, p, g = X[m], y[m], P[m], pd.factorize(g[m])[0]
    r, nb, cv = np.random.default_rng(SEMENTE), g.max() + 1, []
    sq = lambda z: float((p * z**2).sum())
    for _ in range(20):
        f = (r.permutation(nb) % 10)[g]
        s = np.empty(len(v))
        for k in range(10):
            s[f == k] = X[f == k] @ ols(X[f != k], v[f != k], p[f != k])
        cv.append(1 - sq(v - s) / sq(v - media(v, p)))
    return {"amostra": round(1 - sq(v - X @ ols(X, v, p)) / sq(v - media(v, p)), 3), "blocos_nao_vistos": round(float(np.mean(cv)), 3)}


urbano = completo & (x["frac_construido"].to_numpy(float) >= .5)
seco = completo & ~x["tem_agua"].fillna(False).to_numpy(bool)
sem_ponto = completo & ~x["emissividade_baixa"].fillna(False).to_numpy(bool)
un, of = (x[c].to_numpy(float) for c in ("dif_3_cenas_emissividade_unica_C", "dif_3_cenas_C"))
R3 = 400  # sensibilidade: o ponto e exato; o intervalo pode ser um pouco mais tosco
casos = {"principal": (completo,), "blocos_3km": (completo, None, 3.0), "blocos_8km": (completo, None, 8.0), "so_cidade_construida": (urbano,),
         "sem_hexagonos_com_agua": (seco,), "sem_o_ponto_de_emissividade_baixa": (sem_ponto,), "tres_cenas_emissividade_oficial": (completo, of),
         "tres_cenas_emissividade_unica": (completo, un)}
casos |= {f"blocos_deslocados_{i}": (completo, None, 5.0, dx, dy) for i, (dx, dy) in enumerate(((.5, 0), (0, .5), (.5, .5)), 1)}
MOD = {"renda_e_arvore": ("renda", "arvore"), "renda_arvore_e_idade": ("renda", "arvore", "idosos", "criancas")}


# ---------- cenas sorteadas: quanto as contagens com superficie mudam
cena = pd.read_csv(C / "cenas_usadas.csv")["id"]
o = pd.read_parquet(C / "observacoes_h3_cena.parquet", columns=["h3_r9", "id", "dif_cidade_C"])
D = o[o["id"].isin(cena)].pivot(index="h3_r9", columns="id", values="dif_cidade_C").reindex(x.loc[com_sup, "h3_r9"]).to_numpy(float)
G = {g: x[c].to_numpy() for g, c in GRUPOS.items()}
G["idosos_e_criancas"] = G["idosos_60"] + G["criancas_0_4"]


def contagens(s: np.ndarray) -> tuple[dict, np.ndarray]:
    d, f = {}, np.digitize(s, FAIXAS[1:-1])
    for i, n in enumerate(NOMES):
        m = com_sup & np.isfinite(s) & (f == i)
        d |= {f"faixa|{n}|{g}": v[m].sum() for g, v in G.items()}
    for n, (r, a, q) in CORTES.items():
        m = LUG[n] & quente(s, q)
        d |= {f"corte|{n}|{g}": v[m].sum() for g, v in G.items()}
        d[f"corte|{n}|area_km2"] = x["area_municipio_m2"].to_numpy()[m].sum() / 1e6
    h = quente(s, 20)
    d["mesmos_moradores_no_quinto_mais_quente_pct"] = 100 * P[h & hot20].sum() / P[hot20].sum()
    d["pct_quente_na_triagem"] = 100 * P[h & TRI].sum() / P[TRI].sum()
    return d, h


def sorteio_de_cenas(i: int):
    r = np.random.default_rng([SEMENTE, i])
    s = np.full(len(x), np.nan)
    M = D[:, r.integers(0, D.shape[1], D.shape[1])]
    s[com_sup] = np.nanmedian(M, axis=1)
    return contagens(s)


with ThreadPoolExecutor() as ex:
    fut = {n: ex.submit(com_intervalo, *(a + (None, BLOCO_KM, 0., 0.)[len(a) - 1:]), REPS if n == "principal" else R3) for n, a in casos.items()}
    fr2 = {(n, s): ex.submit(r2_blocos, c, m, sup) for n, c in MOD.items() for s, m in (("cidade", completo), ("so_cidade_construida", urbano))}
    sort = list(ex.map(sorteio_de_cenas, range(REPS_CENAS)))
    R["associacao"] = {n: f.result() for n, f in fut.items()}
    R["variacao_da_superficie_explicada"] = {f"{n}|{s}": f.result() for (n, s), f in fr2.items()}
SC = {k: np.nanpercentile([d[k] for d, _ in sort], [2.5, 97.5]) for k in sort[0][0]}
ic_cena = lambda k, u: [arred(v, u) for v in SC[k]]
for n in NOMES:
    if "suprimido" not in R["faixas"][n]:
        R["faixas"][n]["intervalo_por_cenas"] = {g: ic_cena(f"faixa|{n}|{g}", UNIDADE[g]) for g in GRUPOS}

# ---------- 4. condicoes somadas
R["condicoes"] = {}
IC = G["idosos_e_criancas"]
for n, (r, a, q) in CORTES.items():
    m = LUG[n]
    com = soma(f"{n}: lugar e mais quente", m & quente(sup, q))
    if "suprimido" not in com:
        com["intervalo_por_cenas"] = {g: ic_cena(f"corte|{n}|{g}", 100 if g != "moradores" else 1000) for g in G} | {"area_km2": [round(float(v), 1) for v in SC[f"corte|{n}|area_km2"]]}
    R["condicoes"][n] = {"renda_ate_R$": round(limiar_renda(r)), "sem_arvore_min_pct": a, "superficie_min_C": round(quantil(sup[com_sup], P[com_sup], 1 - q / 100), 2),
                         "lugar": soma(f"{n}: lugar", m), "lugar_e_mais_quente": com,
                         "pct_esperado_se_nao_houvesse_relacao": q}
    if "suprimido" not in com:
        R["condicoes"][n]["pct_dos_moradores_do_lugar_na_parte_quente"] = round(float(100 * P[m & quente(sup, q)].sum() / P[m].sum()))
        R["condicoes"][n]["pct_dos_idosos_e_criancas_que_saem"] = round(100 * (1 - com["idosos_e_criancas"] / R["condicoes"][n]["lugar"]["idosos_e_criancas"]))
        # quanto o mesmo filtro tiraria dos idosos e criancas da cidade toda (AUDIT_S3F, F3)
        R["condicoes"][n]["pct_que_sairia_na_cidade_toda"] = round(float(100 * (1 - IC[quente(sup, q)].sum() / IC[com_sup].sum())))

# ---------- 5. a superficie acrescenta?
freq = np.mean([h for _, h in sort], axis=0)
alt = lambda s: round(float(100 * P[quente(s, 20) & hot20].sum() / P[hot20].sum()), 1)
z, ep = np.arctanh(.039), 1 / (260 - 3) ** .5
R["acrescenta"] = {
    "mesmos_moradores_no_quinto_mais_quente_pct": {"cenas_sorteadas": [round(float(np.median([d["mesmos_moradores_no_quinto_mais_quente_pct"] for d, _ in sort])), 1)] + SC["mesmos_moradores_no_quinto_mais_quente_pct"].round(1).tolist(),
                                                   "tres_cenas_emissividade_oficial": alt(of), "tres_cenas_emissividade_unica": alt(un), "sem_pixels_de_agua": alt(x["dif_sem_pixels_de_agua_C"].to_numpy(float))},
    "pct_quente_na_triagem_por_cenas": [round(float(v)) for v in SC["pct_quente_na_triagem"]],
    "pct_dos_moradores_sempre_ou_nunca_no_quinto_mais_quente": round(float(100 * P[com_sup & ((freq >= .95) | (freq <= .05))].sum() / P[com_sup].sum()), 1),
    "correlacao_superficie_e_utci_005": {"rho": .039, "pares": 260, "estacoes": 11, "ic95_se_os_pares_fossem_independentes": [round(float(np.tanh(z + s * 1.96 * ep)), 2) for s in (-1, 1)]}}

# ---------- sigilo: alguma diferenca entre conjuntos publicados isola celula suprimida?
SUBS = {"moradores": pub["pop_dasimetrica"], "idosos_60": pub["idosos_60"], "criancas_0_4": pub["criancas_0_4"]}
publicados["municipio"] = np.ones(len(x), bool)
ns = list(publicados)
S = {"conjuntos": len(ns), "menor_conjunto_hexagonos_com_moradores": min(int((m & (P > 0)).sum()) for m in publicados.values()), "menor_diferenca_entre_conjuntos_encaixados_hexagonos_com_moradores": 0, "diferencas_avaliadas": 0, "isolam_uma_celula_se_fossem_exatas": 0, "isolam_uma_celula_com_o_arredondamento": 0}
for g, serie in SUBS.items():
    vis = serie.reindex(x["h3_r9"]).astype("Float64").to_numpy(float, na_value=np.nan)
    oculta = np.isnan(vis) & (P > 0)
    difs = [(m, 1) for m in publicados.values()]
    difs += [(publicados[a] & ~publicados[b], 2) for a in ns for b in ns if a != b and not (publicados[b] & ~publicados[a]).any()]
    for m, parcelas in difs:
        S["diferencas_avaliadas"] += 1
        if (m & oculta).sum() == 1:
            S["isolam_uma_celula_se_fossem_exatas"] += 1
            # o leitor conhece a celula so dentro de +- meia unidade por soma publicada; a celula tem de caber inteira na folga
            real = float(np.where(oculta & m, G[g], 0).sum())
            if real > UNIDADE[g] * parcelas / 2:
                S["isolam_uma_celula_com_o_arredondamento"] += 1
enc = [int((publicados[a] & ~publicados[b] & (P > 0)).sum()) for a in ns for b in ns if a != b and not (publicados[b] & ~publicados[a]).any()]
S["menor_diferenca_entre_conjuntos_encaixados_hexagonos_com_moradores"] = min(n for n in enc if n)
R["sigilo"] = S
if S["menor_diferenca_entre_conjuntos_encaixados_hexagonos_com_moradores"] < MIN_HEX:
    raise SystemExit("sigilo: dois agregados encaixados diferem por menos de 10 hexagonos habitados; reveja CORTES")
if S["isolam_uma_celula_com_o_arredondamento"]:
    raise SystemExit("sigilo: uma diferenca entre somas publicadas revela celula suprimida")

F.mkdir(parents=True, exist_ok=True)
x["quinto_mais_quente"], x["triagem_central"], x["frequencia_no_quinto_mais_quente"] = hot20, TRI, freq.round(4)
x["faixa_renda"] = np.where(tem_renda, fr + 1, 0)
x[["h3_r9", "bloco", "tem_superficie", "superficie_C", "faixa", "pop_dasimetrica", "idosos_60", "criancas_0_4", "area_municipio_m2", "renda_resp_media", "faixa_renda",
   "pct_moradores_sem_arvore", "quinto_mais_quente", "triagem_central", "frequencia_no_quinto_mais_quente"]].to_parquet(F / "juncao_h3_r9.parquet", index=False)
(F / "resultados.json").write_text(json.dumps(R, ensure_ascii=False, indent=1, default=lambda v: v.item()) + "\n", "utf-8")
print(f"ok: {len(x)} hexagonos, {int(com_sup.sum())} com superficie, {len(ns)} conjuntos publicados")

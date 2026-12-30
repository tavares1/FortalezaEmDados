# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas==2.2.3", "pyarrow==18.1.0", "h3==4.1.2", "numpy==2.1.3", "scipy==1.14.1", "pyproj==3.7.0", "shapely==2.1.0"]
# ///
"""Quem tem um lugar aberto por perto? Cruza data/sprint4/agua/refugios.csv com a população.

Se um horário mudar, este comando refaz tudo: CSV, resumo_refugios.json, fichas.json e o trecho do report.
uv run scripts/sprint4/dados/refugios.py"""
import json, re, runpy
from pathlib import Path
import numpy as np
import pandas as pd
import shapely
from shapely.geometry import shape
from avisos import AVISOS
from comum import DIR, RAIZ, RAW, T, camada, cobertura, dist, populacao

RAIOS = (500, 1000, 2000)
COLS = ["total", "renda_1_menor", "renda_2", "renda_3", "renda_4", "renda_5_maior", "grupo_do_calor"]
g, pop, q, xy = populacao()
calor = (q <= 2) & (g.pct_moradores_sem_arvore.to_numpy() >= 50)  # critério do report 009
lin, COB = [], {}


def linha(conjunto, momento, faixa, n, d):
    for c in RAIOS:
        v = cobertura(d, pop, q, c) + [100 * pop[calor & (d <= c)].sum() / pop[calor].sum()]
        lin.append({"conjunto": conjunto, "momento": momento, "faixa": faixa, "lugares": n, "distancia_m": c} | dict(zip(COLS, [round(float(x), 1) for x in v])))


def valores(conjunto, momento, faixa, c):
    r = next(x for x in lin if (x["conjunto"], x["momento"], x["faixa"], x["distancia_m"]) == (conjunto, momento, faixa, c))
    return {k: r[k] for k in COLS}


tudo = pd.read_csv(RAIZ / "data/sprint4/agua/refugios.csv")
r = tudo[tudo.entra_na_conta == "sim"].reset_index(drop=True)
# Privados gratuitos e cobertos: fora da conta principal, só para testar o resultado. Pode não haver nenhum na lista.
priv = tudo[(tudo.entra_na_conta != "sim") & (tudo.gratuito == "sim") & (tudo.coberto == "sim") & (tudo.tipo != "terminal")]
print("Gratuitos e cobertos fora da conta principal:", list(priv.nome) or "nenhum")
P = np.c_[T.transform(r.lon, r.lat)]
posto = (r.tipo == "posto de saúde").to_numpy(); coberto = (r.coberto == "sim").to_numpy()
MOM = {"ter_15h": "terça, 15h", "ter_20h": "terça, 20h", "sab_15h": "sábado, 15h", "dom_15h": "domingo, 15h"}
SEM, COM, COBR, ANUN = "toda a lista, sem postos", "toda a lista, com postos", "só cobertos, sem postos", "só cobertos, mais os postos anunciados"
COBP, PRI = "só cobertos, com postos", "só cobertos, mais os privados gratuitos"
props, uaps = camada("fm_uaps.geojson")
escala = [uaps[np.array([any(n in p["nome"] for n in a["postos"]) for p in props])] for a in AVISOS]
# Ao ar livre: outra categoria, medida até a borda. Sem dado de horário, sombra ou água.
def geom(arq):
    fs = json.loads((RAW / f"fm_{arq}.geojson").read_text("utf-8"))["features"]
    return [(f["properties"], shapely.transform(shape(f["geometry"]), lambda a: np.c_[T.transform(a[:, 0], a[:, 1])])) for f in fs]


centros = shapely.points(xy)
def ate(gs): return np.min([shapely.distance(centros, x) for x in gs], axis=0)


# Parque grande não é um ponto: usa a borda onde há desenho; o Cocó, sem desenho, ganha 1 km de folga.
DESENHO = {"Rachel de Queiroz": "RACHEL DE QUEIROZ", "Adahil": "ADAHIL", "Cidade da Criança": "LIBERDADE"}
parques = geom("parques_urbanos")


def pela_borda(s):
    d = dist(xy, P[s])
    for nome, alvo in DESENHO.items():
        if r.nome[s].str.contains(nome).any():
            gs = [x for p, x in parques if alvo in p["Nome"]]; assert len(gs) == 1, nome
            d = np.minimum(d, ate(gs))
    coco = s & r.nome.str.contains("Parque do Cocó").to_numpy()
    return np.minimum(d, np.maximum(dist(xy, P[coco]) - 1000, 0)) if coco.any() else d


for m in MOM:
    ab = (r[m] == "aberto").to_numpy()
    talvez = r[m].isin(["aberto", "divergente", "nao_informado"]).to_numpy()
    for faixa, s in (("min", ab), ("max", talvez)):
        linha(SEM, m, faixa, int((s & ~posto).sum()), dist(xy, P[s & ~posto]))
        linha(COBR, m, faixa, int((s & ~posto & coberto).sum()), dist(xy, P[s & ~posto & coberto]))
        if len(priv):
            t = priv[m].isin(["aberto"] if faixa == "min" else ["aberto", "divergente", "nao_informado"])
            linha(PRI, m, faixa, int((s & ~posto & coberto).sum() + t.sum()), dist(xy, np.r_[P[s & ~posto & coberto], np.c_[T.transform(priv.lon[t], priv.lat[t])]]))
        if faixa == "max": linha(SEM, m, "max_borda", int((s & ~posto).sum()), pela_borda(s & ~posto))
        if m.startswith("ter"):
            linha(COM, m, faixa, int(s.sum()), dist(xy, P[s]))
            linha(COBP, m, faixa, int((s & (posto | coberto)).sum()), dist(xy, P[s & (posto | coberto)]))
        else:  # no fim de semana, o posto do cadastro está em rodízio: usa os domingos com nomes, o pior e o melhor
            ds = sorted(((dist(xy, np.r_[P[s & ~posto & coberto], e]), len(e)) for e in escala), key=lambda d: pop[d[0] <= 1000].sum())
            i = 0 if faixa == "min" else -1
            n = ds[i][1] + int((s & ~posto & coberto).sum())
            linha(ANUN, m, faixa, n, ds[i][0])
TODOS = "só cobertos, se todos abrissem"
linha(TODOS, "sempre", "unica", int((~posto & coberto).sum()), dist(xy, P[~posto & coberto]))


livre = {k: [x for _, x in geom(k)] for k in ("pracas", "areninhas", "faixa_de_praia")}
for k, gs in livre.items(): linha(f"ao ar livre: {k}", "sempre", "unica", len(gs), ate(gs))

pd.DataFrame(lin).to_csv(DIR / "refugios_por_horario_x_renda.csv", index=False, encoding="utf-8")
for m in MOM:
    for c in RAIOS:
        for suf, conj in (("", COBR), ("_lista", SEM)) + ((("_com_postos", COBP), ("_lista_com_postos", COM)) if m.startswith("ter") else (("_com_postos_anunciados", ANUN),)) + ((("_com_privados", PRI),) if len(priv) else ()):
            COB[f"{m}{suf}_{c}"] = {f: valores(conj, m, f, c) for f in ("min", "max")}
        COB[f"{m}_lista_{c}"]["max_borda"] = valores(SEM, m, "max_borda", c)
        COB[f"{m}_lista_borda_{c}"] = {"min": COB[f"{m}_lista_{c}"]["min"], "max": COB[f"{m}_lista_{c}"]["max_borda"]}
dom = {"min": (r.dom_15h == "aberto").to_numpy(), "max": r.dom_15h.isin(["aberto", "divergente", "nao_informado"]).to_numpy()}
R = {"lugares": int((~posto).sum()), "lugares_cobertos": int((~posto & coberto).sum()), "grupo_do_calor": round(float(pop[calor].sum())),
     "pessoas_domingo": {f: round(float(pop[calor & (dist(xy, P[s & ~posto & coberto]) <= 1000)].sum())) for f, s in dom.items()}, "cobertura": COB,
     "todos_abertos_1000": valores(TODOS, "sempre", "unica", 1000),
     "ao_ar_livre": {f"{k}_{c}": valores(f"ao ar livre: {k}", "sempre", "unica", c) for k in livre for c in RAIOS}}
(DIR / "resumo_refugios.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), "utf-8")

# O texto afirma isto. Se um horário novo derrubar alguma linha, o script para e o texto tem de ser reescrito.
c = lambda k, f, col="total": COB[k + "_1000"][f][col]
assert c("dom_15h", "max") < c("ter_15h", "min"), "o domingo não é mais menor que a terça"
assert c("dom_15h", "max", "renda_1_menor") < c("dom_15h", "min", "renda_5_maior"), "a diferença de renda no domingo não é mais clara"
assert c("dom_15h_lista", "min") < c("ter_15h_lista", "min") and c("dom_15h_lista_borda", "max") < c("ter_15h_lista_borda", "max"), "com parques, o domingo não é mais menor"
assert c("dom_15h", "max", "grupo_do_calor") < c("ter_15h", "min", "grupo_do_calor"), "o grupo do calor não perde mais no domingo"

fichas = runpy.run_path(str(Path(__file__).with_name("fichas.py")))
fx, n0 = fichas["fx"], fichas["n0"]
nome = {"ter_15h_com_postos": "Terça, 15h, cobertos e postos", "ter_15h": "Terça, 15h, cobertos", "ter_20h": "Terça, 20h, cobertos",
        "sab_15h": "Sábado, 15h, cobertos", "dom_15h": "Domingo, 15h, cobertos",
        "ter_15h_lista_borda": "Terça, 15h, toda a lista", "dom_15h_lista_borda": "Domingo, 15h, toda a lista"}
tab = "\n".join(f"| {v} | " + " | ".join(fx(k + "_1000", col) for col in ("total", "renda_1_menor", "renda_5_maior", "grupo_do_calor")) + " |" for k, v in nome.items())
L = R["ao_ar_livre"]
privados = f"\n- **Privados gratuitos:** com {len(priv)} museus, o domingo vai a {fx('dom_15h_com_privados_1000')}." if len(priv) else ""
trecho = f"""**S4-DADOS-05 e 06 (capítulo 2). Quem tem um lugar aberto a até 1 km?** São {R['lugares']} lugares públicos e gratuitos, fora os postos; {R['lugares_cobertos']} são cobertos. O menor número é o confirmado; o maior soma horários incertos.

| Quando | Todos | Menor renda | Maior renda | Menos renda e pouca árvore |
| :--- | ---: | ---: | ---: | ---: |
{tab}

*Calculado. Força moderada.* "Toda a lista" inclui parques e terminais; no maior número, o parque conta pela borda. A última coluna são {n0(R['grupo_do_calor'] / 1000)} mil pessoas dos dois quintos de menor renda onde metade ou mais não tem árvore na quadra. No domingo, os cobertos alcançam {fx('dom_15h_500')} a 500 m e {fx('dom_15h_2000')} a 2 km. Posto não é refúgio garantido.

**O que enfraquece:**

- **Parques:** com eles, a queda do domingo é menor e incerta.
- **Praças:** {n0(L['pracas_1000']['total'])}% dos moradores têm uma a até 1 km; areninhas, {n0(L['areninhas_1000']['total'])}%; faixa de praia, {n0(L['faixa_de_praia_1000']['total'])}%. Ao ar livre, sem garantia de sombra ou água.
- **Não é só horário:** com os {R['lugares_cobertos']} cobertos abertos no domingo, seriam {n0(R['todos_abertos_1000']['total'])}%.
- **Rodízio:** com os postos anunciados, do pior ao melhor domingo, vai a {fx('dom_15h_com_postos_anunciados_1000')}.{privados}"""
rel = RAIZ / "reports/sprint4/dados.md"; t = rel.read_text("utf-8")
INI, FIM = "<!-- refugios: gerado por refugios.py -->", "<!-- fim refugios -->"
assert INI in t and FIM in t, "marcas do trecho não encontradas no report"
rel.write_text(t[:t.index(INI)] + INI + "\n" + trecho + "\n" + t[t.index(FIM):], "utf-8", newline="\n")
print(trecho)

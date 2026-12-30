# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas==2.2.3", "pyarrow==18.1.0", "h3==4.1.2", "numpy==2.1.3", "scipy==1.14.1", "pyproj==3.7.0"]
# ///
"""Cruza pontos de água e postos com a população. Saída: CSVs agregados e resumo.json.
uv run scripts/sprint4/dados/calcular.py"""
import json
from datetime import date, timedelta
import numpy as np
import pandas as pd
from avisos import A_PARTE, AVISOS, GENERICO, SABADOS, SEM_AVISO, SO_SABADO, TODOS, URLS, quando
from comum import CORTES, DIR, RAIZ, RAW, T, camada, cobertura, dist, populacao

COLS = ["total", "renda_1_menor", "renda_2", "renda_3", "renda_4", "renda_5_maior"]
g, pop, q, xy = populacao()
R = {"populacao_base": int(pop.sum()), "hexagonos": len(g)}


def tabela(grupos, arq):
    lin = []
    for nome, pts in grupos.items():
        d = dist(xy, pts)
        for c in CORTES:
            lin.append({"grupo": nome, "pontos": len(pts), "distancia_m": c} | dict(zip(COLS, np.round(cobertura(d, pop, q, c), 1))))
    t = pd.DataFrame(lin); t.to_csv(DIR / arq, index=False, encoding="utf-8")
    return {f"{r.grupo}_{r.distancia_m}": {k: float(getattr(r, k)) for k in COLS} for r in t.itertuples()}


# 1. Pontos de água do mapa antigo
pa, agua = camada("xiringadores.geojson")
nomes = [p["Nome"] for p in pa]
# O POVO (20/11/2024) lista oito totens instalados; Areninha Pirambu e Praça da Juventude só estão no mapa.
so_mapa = np.array([("Pirambu" in n) or ("Juventude" in n) for n in nomes]); orla = np.array(["Beira-Mar" in n for n in nomes])
assert so_mapa.sum() == 2 and orla.sum() == 2
R["agua"] = tabela({"pontos_de_agua_2024": agua, "oito_confirmados_pela_imprensa": agua[~so_mapa], "sem_os_dois_da_beira_mar": agua[~orla]},
                   "pontos_agua_por_renda.csv")

# 2. Efeito das ciclovias: sorteia dez pontos ao longo da rede e compara a diferença entre quintos
seg = []
for n in ("fm_ciclovias", "fm_ciclofaixas", "fm_ciclorrotas"):
    for f in json.loads((RAW / f"{n}.geojson").read_text("utf-8"))["features"]:
        ge = f["geometry"]
        for l in ([ge["coordinates"]] if ge["type"] == "LineString" else ge["coordinates"]):
            a = np.array([p[:2] for p in l], float); a = np.c_[T.transform(a[:, 0], a[:, 1])]
            seg.append(np.c_[a[:-1], a[1:]])
seg = np.vstack(seg); comp = np.hypot(seg[:, 2] - seg[:, 0], seg[:, 3] - seg[:, 1])
rng = np.random.default_rng(20261229)
i = rng.choice(len(seg), 4000, p=comp / comp.sum()); u = rng.random(4000)[:, None]
rede = seg[i, :2] * (1 - u) + seg[i, 2:] * u
perto = np.hypot(xy[:, None, 0] - rede[None, :, 0], xy[:, None, 1] - rede[None, :, 1]) <= 1000
dif = []; q1 = []; q5 = []
for _ in range(5000):
    m = perto[:, rng.choice(4000, 10, replace=False)].any(1)
    a = pop[m & (q == 1)].sum() / pop[q == 1].sum() * 100; b = pop[m & (q == 5)].sum() / pop[q == 5].sum() * 100
    dif.append(b - a); q1.append(a); q5.append(b)
obs = R["agua"]["pontos_de_agua_2024_1000"]
do = obs["renda_5_maior"] - obs["renda_1_menor"]
R["ciclovias"] = {"km_rede_2026": round(comp.sum() / 1000, 1), "sorteios": 5000,
    "dist_max_ponto_a_rede_m": round(float(dist(agua, seg[:, :2]).max())),
    "diferenca_observada_pp": round(do, 1), "diferenca_media_sorteio_pp": round(float(np.mean(dif)), 1),
    "faixa_90_pp": [round(float(x), 1) for x in np.percentile(dif, [5, 95])],
    "renda_1_media_sorteio": round(float(np.mean(q1)), 1), "renda_5_media_sorteio": round(float(np.mean(q5)), 1),
    "sorteios_com_diferenca_igual_ou_maior_pct": round(100 * float(np.mean(np.array(dif) >= do)), 1)}
pd.DataFrame([{"caso": "mapa de 2024", "renda_1_menor": obs["renda_1_menor"], "renda_5_maior": obs["renda_5_maior"]},
              {"caso": "media de 10 pontos sorteados na rede cicloviaria de 2026", "renda_1_menor": R["ciclovias"]["renda_1_media_sorteio"],
               "renda_5_maior": R["ciclovias"]["renda_5_media_sorteio"]}]).to_csv(DIR / "pontos_agua_x_ciclovias.csv", index=False, encoding="utf-8")

# 3. Postos: todos (dia de semana) e os anunciados em cada domingo com nomes
props, postos = camada("fm_uaps.geojson")
grupos = {"dia_util": postos}
COM_NOMES = sorted(AVISOS + A_PARTE, key=lambda a: a["sabado"])
for a in COM_NOMES:
    m = np.array([any(n in p["nome"] for n in a["postos"]) for p in props])
    assert m.sum() == len(a["postos"]) == a["n"], a["grupo"]
    grupos[a["grupo"]] = postos[m]
R["postos"] = tabela(grupos, "postos_por_renda.csv")
g1 = [{"grupo": "dia_util", "quando": "Dia de semana", "fim_de_semana": False, "estado": "dia_util", "ocasiao": ""}] + [
    {"grupo": a["grupo"], "quando": a["quando"], "fim_de_semana": True, "estado": a["estado"], "ocasiao": a["observacao"]} for a in COM_NOMES]
graf = pd.DataFrame([x | {"postos_abertos": len(grupos[x["grupo"]])} | R["postos"][x["grupo"] + "_1000"] for x in g1])
graf.to_csv(DIR / "postos_dia_util_x_fim_de_semana.csv", index=False, encoding="utf-8")
# Sábados em que mais postos abriram, com nomes: conta à parte. Nome fora do cadastro fica de fora: "pelo menos".
SN = json.loads((DIR / "sabados_com_nomes.json").read_text("utf-8")); regular = {a["sabado"]: a["postos"] for a in AVISOS}
sab = {}
for k, v in SN.items():
    m = np.array([p["nome"] in v["achados_no_cadastro"] or any(n in p["nome"] for n in regular.get(k, [])) for p in props])
    sab[k] = {"postos": int(m.sum()), "total": round(float(cobertura(dist(xy, postos[m]), pop, q, 1000)[0]), 1)}
tudo = graf[graf.fim_de_semana]; f = tudo[tudo.estado == "conta"]; anunciados = [a["n"] for a in TODOS if a["estado"] != "caso_a_parte"]
sem_gen = f[~f.grupo.isin([a["grupo"] for a in AVISOS if a["sabado"] in GENERICO])]
lado = lambda t: {"domingos": len(t), "postos_min": int(t.postos_abertos.min()), "postos_max": int(t.postos_abertos.max()),
                  "cobertura_min": float(t.total.min()), "cobertura_max": float(t.total.max()), "cobertura_mediana": round(float(t.total.median()), 1)}
R["fim_de_semana"] = lado(f) | {"total_postos": len(postos), "renda_1_min": float(f.renda_1_menor.min()), "renda_1_max": float(f.renda_1_menor.max()),
    "avisos_achados": len(anunciados), "domingos_sem_aviso": 52 - len(TODOS), "domingos_do_ano": 52, "postos_mediana": float(np.median(anunciados)), "com_carnaval": lado(tudo), "sem_avisos_genericos": lado(sem_gen), "carnaval": {"postos": A_PARTE[0]["n"], "cobertura": float(tudo[tudo.estado == "caso_a_parte"].total.iloc[0])}, "sabados_com_nomes": sab,
    "medianas": {c: round(float(f[c].median()), 1) for c in COLS}}
# Todos os fins de semana de 2026, inclusive os que não têm aviso achado
por = {a["sabado"]: a for a in TODOS}; cob = tudo.set_index("grupo").total; lin = []; d0 = date(2026, 1, 3)
while d0.year == 2026:
    k = f"{d0:%m-%d}"; a = por.get(k); s = SABADOS.get(k)
    assert (a is not None) != (k in SEM_AVISO + SO_SABADO), k
    fora = bool(a) and a["estado"] == "caso_a_parte"; conta = bool(a) and a["estado"] == "conta"
    lin.append({"fim_de_semana": quando(k), "estado": a["estado"] if a else "sem_aviso", "servico": a["servico"] if a else "", "postos_no_domingo": a["n"] if a and not fora else "", "postos_fora_da_conta": a["n"] if fora else "", "tem_nomes": ("sim" if a["postos"] else "não") if a else "",
                "ocasiao": a["observacao"] if a else "", "sabado_diferente": f"{s[0]} postos: {s[1]}" if s else "", "entrou_na_distancia": "sim" if conta else "não",
                "motivo": "" if conta else "só vacina e farmácia, sem atendimento clínico" if fora else "aviso sem os nomes" if a else "não achamos aviso para o domingo", "moradores_ate_1km_pct": cob[a["grupo"]] if conta else "", "caso_a_parte_pct": cob[a["grupo"]] if fora else "",
                "postos": "; ".join(a["postos"]) if a and a["postos"] else "", "link_domingo": a["fonte"] if a else "", "link_sabado": URLS[k + "_sabado"] if s else ""})
    d0 += timedelta(7)
assert len(lin) == 52
num = lambda x: f"{x}".replace(".", ",") + "%"
anexo = "\n".join(f"| {x['fim_de_semana']} | " + " | ".join([
    f"[{x['postos_no_domingo'] or x['postos_fora_da_conta']}]({x['link_domingo']})" if x["link_domingo"] else "não achamos", x["servico"] or "-", x["tem_nomes"] or "-",
    num(x["moradores_ate_1km_pct"]) if x["entrou_na_distancia"] == "sim" else f"fora da conta ({num(x['caso_a_parte_pct'])})" if x["estado"] == "caso_a_parte" else "não entrou",
    x["ocasiao"] or "-", f"[{x['sabado_diferente']}]({x['link_sabado']})" if x["link_sabado"] else "-"]) + " |" for x in lin)
(RAIZ / "reports/sprint4/dados-avisos.md").write_text(f"""# Postos anunciados em cada fim de semana de 2026

> Gerado por `calcular.py`. Consulta em 30/12/2026. A regra está em `data/sprint4/dados/REGRA_AVISOS.md`; os nomes dos postos, em `avisos_fins_de_semana_2026.csv`, na mesma pasta.

Os números são do **domingo**, com os postos anunciados com atendimento clínico. Quem só tinha vacina, só farmácia ou os dois fica fora da conta: é o caso do Carnaval, em que as UPAs seguiram abertas. "Atendimento, sem detalhe" quer dizer que o aviso não cita consulta; esses domingos contam. "Não achamos" não quer dizer que nenhum posto abriu. A última coluna mostra os sábados em que a lista era outra; eles não entram na conta.

| Fim de semana | Postos no domingo | Serviço | Tem nomes? | Moradores com um a até 1 km | Ocasião | Sábado diferente |
| :--- | ---: | :--- | :--- | ---: | :--- | :--- |
{anexo}
""", "utf-8", newline="\n")
pd.DataFrame(lin).to_csv(DIR / "avisos_fins_de_semana_2026.csv", index=False, encoding="utf-8")

(DIR / "resumo.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), "utf-8")
print(json.dumps(R, ensure_ascii=False, indent=1))

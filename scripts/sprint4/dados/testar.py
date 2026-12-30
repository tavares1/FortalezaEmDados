# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas==2.2.3", "pyarrow==18.1.0", "h3==4.1.2", "numpy==2.1.3", "scikit-learn==1.5.2", "pypdf==5.1.0"]
# ///
"""Refaz os números por outro caminho: distância na esfera, de cada endereço do Censo (e não do centro do hexágono).

uv run scripts/sprint4/dados/testar.py            # confere as saídas
uv run scripts/sprint4/dados/testar.py --plantar  # planta erros em cópias temporárias, fora do repositório
"""
import hashlib, json, re, shutil, sys, tempfile, unicodedata
from pathlib import Path
import h3
import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from pypdf import PdfReader
from sklearn.neighbors import BallTree

RAIZ = Path(__file__).resolve().parents[3]
DIR = RAIZ / "data/sprint4/dados"
S3 = RAIZ / "data/sprint3/a_grade"
TR = 6_371_008.8
Q = ["renda_1_menor", "renda_2", "renda_3", "renda_4", "renda_5_maior"]
REPORT = RAIZ / "reports/sprint4/dados.md"
# Segunda leitura das listas da Prefeitura, feita de novo a partir das imagens, sem importar `avisos.py`. Sábado: postos do domingo.
ZONA = {"02-14": "MATTOS|PIO XII", "02-21": "DOMINGOS DA S|QUEZADO|SOBREIRA|TURBAY|HERBSTER|LEMOS COELHO|MATTOS|SAMPAIO",
    "02-28": "DOMINGOS DA S|QUEZADO|LIDUINA MARIA|SOBREIRA|WALDEMAR|TURBAY|ROBERTO BRUNO|HERBSTER|LEMOS COELHO|MACIEL|MATTOS|SAMPAIO|VELOSO",
    "03-07": "DOMINGOS DA S|QUEZADO|SOBREIRA|WALDEMAR|TURBAY|RAIMUNDO PONTES|HERBSTER|LEMOS COELHO|MACIEL|REGIS|MATTOS|SAMPAIO|VELOSO",
    "03-14": "DOMINGOS DA S|QUEZADO|SOBREIRA|WALDEMAR|FRANCISCO MONTEIRO|RAIMUNDO PONTES|HERBSTER|MONTALVERNE|MACIEL|REGIS|JOSAFA|SAMPAIO|TROMBINI",
    "03-21": "ANTONIO TEIXEIRA|QUEZADO|SOBREIRA|STUDART|BEZERRA COUT|RAIMUNDO PONTES|HERBSTER|MONTALVERNE|MACIEL|REGIS|JOSAFA|SAMPAIO|TROMBINI",
    "08-08": "FACANHA|QUEZADO|CALS FILHO|RAIMUNDO PONTES|MACIEL|OSMAR", "08-29": "FACANHA|QUEZADO|CALS FILHO|FRANCISCO MONTEIRO|RAIMUNDO PONTES|MACIEL|SAMPAIO|OSMAR|SERGIO GOMES",
    "09-05": "SCHETTINI|QUEZADO|CALS FILHO|RAIMUNDO PONTES|FRANCISCO MONTEIRO|HERBSTER|REGIS|OSMAR|JOSAFA",
    "09-12": "SCHETTINI|LIDUINA MARIA|STUDART|FABIO MARTINS|FRANCISCO MONTEIRO|HERBSTER|REGIS|OSMAR|SAMPAIO",
    "09-19": "SCHETTINI|QUEZADO|CALS FILHO|BEZERRA COUT|FRANCISCO MONTEIRO|HERBSTER|REGIS|OSMAR|SAMPAIO",
    "09-26": "SCHETTINI|ANTONIO TEIXEIRA|QUEZADO|CALS FILHO|RAIMUNDO PONTES|HERBSTER|REGIS|OSMAR|SAMPAIO",
    "10-03": "SCHETTINI|FACANHA|QUEZADO|CALS FILHO|RAIMUNDO PONTES|HERBSTER|REGIS|TROMBINI|SAMPAIO",
    "10-10": "ANTONIO TEIXEIRA|FACANHA|QUEZADO|CALS FILHO|FRANCISCO MONTEIRO|HERBSTER|REGIS|OSMAR|SERGIO GOMES",
    "10-24": "SCHETTINI|FACANHA|QUEZADO|CALS FILHO|RAIMUNDO PONTES|HERBSTER|REGIS|OSMAR|TROMBINI",
    "10-31": "SCHETTINI|FACANHA|QUEZADO|CALS FILHO|RAIMUNDO PONTES|MACIEL|REGIS|OSMAR|SAMPAIO",
    "11-14": "ANTONIO TEIXEIRA|FACANHA|QUEZADO|CALS FILHO|FRANCISCO MONTEIRO|MACIEL|REGIS|OSMAR|SAMPAIO",
    "11-21": "ANTONIO TEIXEIRA|FACANHA|QUEZADO|CALS FILHO|RAIMUNDO PONTES|MACIEL|REGIS|TROMBINI|SAMPAIO",
    "11-28": "ANTONIO TEIXEIRA|SCHETTINI|QUEZADO|FABIO MARTINS|RAIMUNDO PONTES|MACIEL|REGIS|TROMBINI|JOSAFA",
    "12-05": "AIRTON|ANTONIO TEIXEIRA|SCHETTINI|FACANHA|QUEZADO|CALS FILHO|RAIMUNDO PONTES|MACIEL|REGIS|TROMBINI|SAMPAIO",
    "12-19": "ANTONIO TEIXEIRA|SCHETTINI|FACANHA|QUEZADO|STUDART|FRANCISCO MONTEIRO|HERBSTER|LEMOS COELHO|PARQUE SAO JOSE|OSMAR|JOSAFA",
    "12-26": "ANTONIO TEIXEIRA|LIDUINA MARIA|STUDART|RAIMUNDO PONTES|HERBSTER|TROMBINI"}
for ks, v in {"04-04 04-25": "AIRTON|QUEZADO|STUDART|RAIMUNDO PONTES|HERBSTER|MACIEL|ACRISIO|SAMPAIO", "04-11": "AIRTON|QUEZADO|CALS FILHO|RAIMUNDO PONTES|HERBSTER|MACIEL|ACRISIO|SAMPAIO",
              "04-18": "AIRTON|QUEZADO|CALS FILHO|FRANCISCO MONTEIRO|HERBSTER|MACIEL|ACRISIO|SAMPAIO", "05-09 05-23": "SCHETTINI|QUEZADO|STUDART|FRANCISCO MONTEIRO|HERBSTER|MACIEL|ACRISIO|SAMPAIO",
              "05-16": "SCHETTINI|QUEZADO|CALS FILHO|FRANCISCO MONTEIRO|HERBSTER|MACIEL|ACRISIO|SAMPAIO", "05-30": "SCHETTINI|QUEZADO|CALS FILHO|FRANCISCO MONTEIRO|HERBSTER|MACIEL|JOSAFA|OSMAR",
              "06-06 06-13 06-20": "SCHETTINI|QUEZADO|STUDART|RAIMUNDO PONTES|HERBSTER|MACIEL|JOSAFA|SAMPAIO", "06-27": "FACANHA|QUEZADO|STUDART|RAIMUNDO PONTES|HERBSTER|MACIEL|JOSAFA|OSMAR",
              "07-04 07-11 07-18 07-25 08-01 08-15 08-22": "FACANHA|QUEZADO|STUDART|RAIMUNDO PONTES|MACIEL|OSMAR"}.items(): ZONA |= {k: v for k in ks.split()}
CARNAVAL = ZONA.pop("02-14")  # só vacina e farmácia: caso à parte, fora da faixa
GENERICO = {"08-22", "08-29", "09-26", "10-17", "10-24"}  # aviso não cita consulta
ZONA |= {"10-17": ZONA["09-26"], "11-07": ZONA["10-31"], "12-12": ZONA["12-05"]}
MESES = "jan fev mar abr mai jun jul ago set out nov dez".split()
def par(k): a = pd.Timestamp(f"2026-{k}"); return a, a + pd.Timedelta(days=1)
def grupo(k): a, b = par(k); return f"fim_de_semana_{a.day:02d}_{b.day:02d}_{MESES[a.month - 1]}"
def data(k): a, b = par(k); return f"{a.day}{'' if a.month == b.month else f'/{a.month}'} e {b.day}/{b.month}/2026"
CONTAGEM = {k: v.count("|") + 1 for k, v in ZONA.items()} | {"05-02": 8}
MUTIRAO = {"02-28": 67, "08-22": 84, "09-26": 131, "10-17": 74, "11-28": 68}; OUTROS = {"01-10": 6, "03-28": 134}
OITO = r"^(1|2|3|4|5|6|8|10)\."; SEM_ORLA = r"^(1|3|4|5|7|8|9|10)\."


def pontos(arq, filtro=None):
    fs = json.loads((DIR / "raw" / arq).read_text("utf-8"))["features"]
    if filtro: fs = [f for f in fs if re.search(filtro, f["properties"].get("nome") or f["properties"]["Nome"])]
    return np.radians([np.ravel(f["geometry"]["coordinates"])[:2][::-1] for f in fs])


def moradores():
    g = pd.read_csv(S3 / "exposicao_h3_r9_publica.csv", dtype={"h3_r9": str})
    g = g[g.publicacao == "publicado"].sort_values("renda_resp_media", kind="stable")
    ac = g.pop_dasimetrica.cumsum() / g.pop_dasimetrica.sum()
    g["q"] = pd.cut(ac, [0, .2, .4, .6, .8, 1.0001], labels=False) + 1
    e = pd.read_parquet(S3 / "raw/insumos/enderecos.parquet").query("COD_ESPECIE == 1 and NV_GEO_COORD <= 3")
    e = e.assign(h3_r9=[h3.latlng_to_cell(a, o, 9) for a, o in zip(e.LATITUDE, e.LONGITUDE)]).merge(g.assign(calor=(g.q <= 2) & (g.pct_moradores_sem_arvore >= 50))[["h3_r9", "pop_dasimetrica", "q", "calor"]], on="h3_r9")
    e["w"] = e.pop_dasimetrica / e.groupby("h3_r9").h3_r9.transform("size")
    return e


def referencia():
    e = moradores(); xy = np.radians(e[["LATITUDE", "LONGITUDE"]].to_numpy()); ref = {}; visto = {}
    x, u = "xiringadores.geojson", "fm_uaps.geojson"
    for nome, p in ({"pontos_de_agua_2024": pontos(x), "oito_confirmados_pela_imprensa": pontos(x, OITO), "sem_os_dois_da_beira_mar": pontos(x, SEM_ORLA),
                    "dia_util": pontos(u)} | {grupo(k): pontos(u, v) for k, v in (ZONA | {"02-14": CARNAVAL}).items()}).items():
        if (z := p.tobytes()) in visto:
            for c in (500, 800, 1000): ref[nome, c] = ref[visto[z], c]
            continue
        visto[z] = nome; d = BallTree(p, metric="haversine").query(xy)[0][:, 0] * TR
        for c in (500, 800, 1000):
            s = e.w.where(d <= c, 0)
            ref[nome, c] = (len(p), [100 * s.sum() / e.w.sum()] + list(100 * s.groupby(e.q).sum() / e.w.groupby(e.q).sum()))
    for k, v in json.loads((DIR / "sabados_com_nomes.json").read_text("utf-8")).items():
        nomes = [f["properties"]["nome"] for f in json.loads((DIR / "raw" / u).read_text("utf-8"))["features"]]
        lista = [n for n in nomes if n in v["achados_no_cadastro"] or (k in ZONA and re.search(ZONA[k], n))]
        p = pontos(u, "^(" + "|".join(map(re.escape, lista)) + ")$"); d = BallTree(p, metric="haversine").query(xy)[0][:, 0] * TR
        ref["sabado", k] = len(p), 100 * e.w[d <= 1000].sum() / e.w.sum()
    ref["refugios"] = ref_refugios(e)
    return ref


def sorteio():
    """Outro sorteio: pontos a cada 50 m da rede, distância na esfera e outra semente."""
    g = pd.read_csv(S3 / "exposicao_h3_r9_publica.csv", dtype={"h3_r9": str}).query("publicacao == 'publicado'").sort_values("renda_resp_media", kind="stable")
    w = g.pop_dasimetrica.to_numpy(float); q = pd.cut(w.cumsum() / w.sum(), [0, .2, .4, .6, .8, 1.0001], labels=False) + 1
    rede = []
    for n in ("ciclovias", "ciclofaixas", "ciclorrotas"):
        for f in json.loads((DIR / f"raw/fm_{n}.geojson").read_text("utf-8"))["features"]:
            c = f["geometry"]["coordinates"]
            for l in ([c] if f["geometry"]["type"] == "LineString" else c):
                for a, b in zip(l, l[1:]):
                    m = np.hypot((a[0] - b[0]) * 110_950, (a[1] - b[1]) * 110_600)
                    k = int(m // 50) + (np.random.default_rng(len(rede)).random() < m % 50 / 50)
                    rede += [(a[1] + (b[1] - a[1]) * t, a[0] + (b[0] - a[0]) * t) for t in (np.arange(k) + .5) / max(k, 1)]
    viz = BallTree(np.radians([h3.cell_to_latlng(c) for c in g.h3_r9]), metric="haversine").query_radius(np.radians(rede), 1000 / TR)
    r = np.random.default_rng(7); q1 = []; q5 = []
    for _ in range(4000):
        u = np.unique(np.concatenate([viz[i] for i in r.integers(0, len(viz), 10)]))
        q5.append(100 * w[u][q[u] == 5].sum() / w[q == 5].sum()); q1.append(100 * w[u][q[u] == 1].sum() / w[q == 1].sum())
    return np.array(q1), np.array(q5)


def ref_refugios(e):
    """Lugares abertos, praças e parques: distância na esfera, de cada endereço (juntados a cada 11 m) ao lugar ou ao contorno."""
    b = e.assign(la=e.LATITUDE.round(4), lo=e.LONGITUDE.round(4)).groupby(["la", "lo", "q", "calor"], as_index=False).w.sum()
    xy = np.radians(b[["la", "lo"]].to_numpy()); w = b.w.to_numpy(); ref = {}
    x0 = pd.read_csv(RAIZ / "data/sprint4/agua/refugios.csv"); x = x0[x0.entra_na_conta == "sim"]; pv = x0[~x0.index.isin(x.index) & x0.gratuito.eq("sim") & x0.coberto.eq("sim") & x0.tipo.ne("terminal")]
    ps = x.tipo.str.startswith("posto"); cob = x.coberto == "sim"
    def d(p): return BallTree(p, metric="haversine").query(xy)[0][:, 0] * TR if len(p) else np.full(len(xy), 9e9)
    def lug(s): return np.radians(x.loc[s, ["lat", "lon"]].to_numpy(float))
    def poe(k, n, dist): ref[k] = n, {c: [100 * w[(dist <= c) & s].sum() / w[s].sum() for s in [w > 0] + [b.q == j for j in range(1, 6)] + [b.calor]] for c in (500, 1000, 2000)}
    def contorno(arq, filtro="."):
        fs = [f for f in json.loads((DIR / f"raw/fm_{arq}.geojson").read_text("utf-8"))["features"] if re.search(filtro, f["properties"].get("Nome", "."))]; pts = []
        for f in fs:
            if f["geometry"]["type"] == "Point": pts.append(f["geometry"]["coordinates"][:2]); continue
            for anel in (a for pol in f["geometry"]["coordinates"] for a in pol):
                a = np.array([z[:2] for z in anel], float)
                for u, v in zip(a[:-1], a[1:]):
                    k = max(1, int(np.hypot(*(v - u)) * 111_000 // 25)); pts += [u + (v - u) * t for t in np.arange(k) / k]
        return len(fs), np.radians(np.array(pts)[:, ::-1])
    aviso = [(d(p), len(p)) for p in (pontos("fm_uaps.geojson", l) for l in sorted(set(ZONA.values())))]
    borda = {r"Rachel de Queiroz": "RACHEL", "Adahil": "ADAHIL", "Cidade da Criança": "LIBERDADE"}; borda = {k: d(contorno("parques_urbanos", v)[1]) for k, v in borda.items()}
    for m in ("ter_15h", "ter_20h", "sab_15h", "dom_15h"):
        for faixa, s in (("min", x[m] == "aberto"), ("max", ~x[m].isin(["fechado", "rodizio"]))):
            tudo = d(lug(s & ~ps)); so = d(lug(s & ~ps & cob))
            poe(("toda a lista, sem postos", m, faixa), (s & ~ps).sum(), tudo); poe(("só cobertos, sem postos", m, faixa), (s & ~ps & cob).sum(), so)
            if len(pv):
                z = pv[pv[m] == "aberto"] if faixa == "min" else pv[pv[m] != "fechado"]
                poe(("só cobertos, mais os privados gratuitos", m, faixa), (s & ~ps & cob).sum() + len(z), np.minimum(so, d(np.radians(z[["lat", "lon"]].to_numpy(float)))))
            if m[:3] == "ter":
                p = d(lug(s & ps)); poe(("toda a lista, com postos", m, faixa), s.sum(), np.minimum(tudo, p)); poe(("só cobertos, com postos", m, faixa), (s & (ps | cob)).sum(), np.minimum(so, p))
            else:
                o = sorted(((np.minimum(so, a), k) for a, k in aviso), key=lambda z: w[z[0] <= 1000].sum()); f = {"min": 0, "max": -1}[faixa]
                poe(("só cobertos, mais os postos anunciados", m, faixa), (s & ~ps & cob).sum() + o[f][1], o[f][0])
        nomes = x[s & ~ps].nome; z = tudo
        for k, v in borda.items():
            if nomes.str.contains(k).any(): z = np.minimum(z, v)
        if nomes.str.contains("Parque do Cocó").any(): z = np.minimum(z, np.maximum(d(lug(x.nome == "Parque do Cocó")) - 1000, 0))
        poe(("toda a lista, sem postos", m, "max_borda"), (s & ~ps).sum(), z)
    poe(("só cobertos, se todos abrissem", "sempre", "unica"), (~ps & cob).sum(), d(lug(~ps & cob)))
    for k in ("pracas", "areninhas", "faixa_de_praia"):
        n, p = contorno(k); poe((f"ao ar livre: {k}", "sempre", "unica"), n, d(p))
    g = pd.read_csv(S3 / "exposicao_h3_r9_publica.csv", dtype={"h3_r9": str}).query("publicacao == 'publicado'").sort_values("renda_resp_media", kind="stable")
    ac = g.pop_dasimetrica.cumsum() / g.pop_dasimetrica.sum()
    return ref, {"lista": (~ps).sum(), "cobertos": (~ps & cob).sum(), "privados": len(pv), "calor": g.pop_dasimetrica[(ac <= .4) & (g.pct_moradores_sem_arvore >= 50)].sum()}


def refugios(er, d, rr):
    """Confere CSV e resumo; devolve os trechos exatos que as fichas 05 e 06 e o report têm de trazer."""
    ref, B = rr; ok = lambda c, m: None if c else er.append(m); K = Q + ["grupo_do_calor"]; maior = 0
    t = pd.read_csv(d / "refugios_por_horario_x_renda.csv"); R = json.loads((d / "resumo_refugios.json").read_text("utf-8"))
    ok({(r.conjunto, r.momento, r.faixa) for r in t.itertuples()} == set(ref) and len(t) == 3 * len(ref), "refúgios: linhas do CSV")
    V = {}
    for r in t.itertuples():
        k = r.conjunto, r.momento, r.faixa
        if k not in ref: continue
        n, v = ref[k]; meu = [r.total] + [getattr(r, c) for c in K]; x = max(abs(a - b) for a, b in zip(meu, v[r.distancia_m])); maior = max(maior, x)
        ok(n == r.lugares, f"refúgios {k}: {r.lugares} lugares, e não {n}"); ok(x <= 2.5, f"refúgios {k} {r.distancia_m} m: diferença de {x:.1f} pontos")
        ok(abs(meu[0] - v[r.distancia_m][0]) <= 1.2, f"refúgios {k} {r.distancia_m} m: total difere")
        V[(*k, r.distancia_m)] = dict(zip(["total"] + K, meu))
    for k, (_, z) in ref.items():  # linha que sumiu já virou erro acima; a referência deixa o resto da conferência seguir
        for km in z: V.setdefault((*k, km), dict(zip(["total"] + K, z[km])))
    SO, LI, CP, AN = "só cobertos, sem postos", "toda a lista, sem postos", "só cobertos, com postos", "só cobertos, mais os postos anunciados"
    v = lambda c, m, f, col="total", km=1000: V[c, m, f, km][col]
    def fx(c, m, col="total", km=1000, alto="max"):
        a, b = f"{v(c, m, 'min', col, km):.0f}", f"{v(c, m, alto, col, km):.0f}"
        return f"{a}%" if a == b else f"menos de 1% a {b}%" if a == "0" else f"{a}% a {b}%"
    um = lambda c: f"{v(c, 'sempre', 'unica'):.0f}%"
    for (c, suf) in ((SO, ""), (LI, "_lista"), (CP, "_com_postos"), (AN, "_com_postos_anunciados")):
        for m in ("ter_15h", "ter_20h", "sab_15h", "dom_15h"):
            for f in ("min", "max"):
                for km in (500, 1000, 2000):
                    if (c, m, f, km) in V: ok(R["cobertura"][f"{m}{suf}_{km}"][f] == V[c, m, f, km], f"refúgios: resumo e CSV diferem em {m}{suf}")
    for k in ("pracas", "areninhas", "faixa_de_praia"):
        for km in (500, 1000, 2000): ok(R["ao_ar_livre"][f"{k}_{km}"] == V[f"ao ar livre: {k}", "sempre", "unica", km], f"refúgios: resumo e CSV diferem em {k}")
    g, D = B["calor"], "dom_15h"; pes = [R["pessoas_domingo"][f] for f in ("min", "max")]
    ok(abs(R["grupo_do_calor"] - g) < 1 and [R["lugares"], R["lugares_cobertos"]] == [B["lista"], B["cobertos"]], "refúgios: bases do resumo")
    ok(all(abs(p / g * 100 - v(SO, D, f, "grupo_do_calor")) < 0.06 for p, f in zip(pes, ("min", "max"))), "refúgios: pessoas no domingo")
    mil = [f"{p / 1000:.0f} mil" for p in pes]; H = "grupo_do_calor"; n = B["cobertos"]; s = lambda *a: [(re.escape(z), []) for z in a]
    abre = f"Se todos os {n} abrissem no domingo, seriam {um('só cobertos, se todos abrissem')}"
    P = {"05": {"frase": s(f"Reunimos {n} lugares públicos, gratuitos e cobertos, fora os postos de saúde. Numa terça às 15h, {fx(SO, 'ter_15h')} dos moradores têm um deles aberto a até 1 km. No domingo às 15h, {fx(SO, D)}. Somando os postos, a terça chega a {fx(CP, 'ter_15h')}."),
                "limite": s(f"Com parques e terminais, o domingo vai a {fx(LI, D, alto='max_borda')}, e a terça, a {fx(LI, 'ter_15h', alto='max_borda')};", f"Com os postos anunciados em {len(ZONA)} domingos, o domingo vai a {fx(AN, D)}.", abre, f"Praças ficam fora: {um('ao ar livre: pracas')} têm uma a até 1 km"),
                "forca": s("em 500 m, 1 km e 2 km"), "ressalva_curta": []},
         "06": {"frase": s(f"Cerca de {g / 1000:.0f} mil pessoas vivem em lugares de menor renda", f"No domingo às 15h, no máximo {v(SO, D, 'max', H):.0f}% delas têm um lugar coberto da nossa lista aberto a até 1 km: de {mil[0]} a {mil[1]} pessoas."),
                "limite": s(f"A faixa vai de {fx(SO, D, H)}: o menor", f"Com parques e terminais, são {fx(LI, D, H, alto='max_borda')};", f"Na terça às 15h, os cobertos chegam a {fx(SO, 'ter_15h', H)}.", f"A até 2 km, no domingo, são {fx(SO, D, H, 2000)}."),
                "forca": [], "ressalva_curta": []}}
    val = {"05": [v(SO, D, "min"), v(SO, D, "min"), v(SO, D, "max")], "06": [v(SO, D, "max", H), v(SO, D, "min", H), v(SO, D, "max", H)]}
    lin = lambda rot, c, m, alto="max": f"| {rot} | " + " | ".join(fx(c, m, col, alto=alto) for col in ("total", Q[0], Q[4], H)) + " |"
    rep = s(lin("Terça, 15h, cobertos e postos", CP, "ter_15h"), lin("Terça, 15h, cobertos", SO, "ter_15h"), lin("Terça, 20h, cobertos", SO, "ter_20h"), lin("Sábado, 15h, cobertos", SO, "sab_15h"), lin("Domingo, 15h, cobertos", SO, D),
            lin("Terça, 15h, toda a lista", LI, "ter_15h", "max_borda"), lin("Domingo, 15h, toda a lista", LI, D, "max_borda"),
            f"São {B['lista']} lugares públicos e gratuitos, fora os postos; {n} são cobertos", f"A última coluna são {g / 1000:.0f} mil pessoas", f"No domingo, os cobertos alcançam {fx(SO, D, km=500)} a 500 m e {fx(SO, D, km=2000)} a 2 km",
            f"{um('ao ar livre: pracas')} dos moradores têm uma a até 1 km; areninhas, {um('ao ar livre: areninhas')}; faixa de praia, {um('ao ar livre: faixa_de_praia')}.",
            f"com os {n} cobertos abertos no domingo, seriam {um('só cobertos, se todos abrissem')}", f"com os postos anunciados, do pior ao melhor domingo, vai a {fx(AN, D)}")
    if B["privados"]: rep += s(f"com {B['privados']} museus, o domingo vai a {fx('só cobertos, mais os privados gratuitos', D)}")
    ok(v(SO, D, "max") < v(SO, "ter_15h", "min") and v(SO, D, "max", Q[0]) < v(SO, D, "min", Q[4]), "refúgios: o texto diz que o domingo tem menos")
    return P, val, rep, maior


def texto(er, onde, t, padroes, livres=""):
    """Cada número tem de casar com um trecho que traz o seu rótulo. Número que sobra sem conferência também é erro."""
    for pad, esperado in padroes:
        m = re.search(pad, t)
        if not m:
            er.append(f"{onde}: trecho não encontrado: {pad[:60]}"); continue
        if [float(x.replace(",", ".")) for x in m.groups()] != [float(x) for x in esperado]:
            er.append(f"{onde}: {m.groups()} não é {esperado}")
        t = t[:m.start()] + " " + t[m.end():]
    if livres: t = re.sub(livres, " ", t)
    if sobra := re.findall(r"\d+(?:[.,]\d+)*", t): er.append(f"{onde}: números sem conferência {sobra[:6]}")


def avisos(er, d, ref, f, ca):
    """Tabela dos 52 fins de semana e o anexo, contra a segunda leitura."""
    ok = lambda c, m: None if c else er.append(m)
    T = pd.read_csv(d / "avisos_fins_de_semana_2026.csv", dtype=str, keep_default_na=False); ks = [f"{x:%m-%d}" for x in pd.date_range("2026-01-03", "2026-12-26", freq="7D")]
    ok(list(T.fim_de_semana) == [data(k) for k in ks], "avisos: 52 fins de semana")
    ax = (REPORT.with_name("dados-avisos.md") if d == DIR else d / "dados-avisos.md").read_text("utf-8"); cad = [x["properties"]["nome"] for x in json.loads((DIR / "raw/fm_uaps.geojson").read_text("utf-8"))["features"]]
    val = dict(zip(f.quando, f.total)); ok(list(f.quando) == [data(k) for k in ks if k in ZONA] and list(f.grupo) == [grupo(k) for k in ks if k in ZONA], "gráfico: domingos com nomes")
    for k, r in zip(ks, T.itertuples()):
        q = data(k); n = CONTAGEM.get(k, ""); s = (MUTIRAO | OUTROS).get(k)
        cn = k == "02-14"; est = "caso_a_parte" if cn else "conta" if k in ZONA else "conta_sem_nomes" if n else "sem_aviso"
        sv = "só vacina e farmácia" if cn else "atendimento, sem detalhe" if k in GENERICO else "atendimento clínico" if n else ""
        ok(r.estado == est and r.servico == sv and r.postos_fora_da_conta == ("2" if cn else "") and r.caso_a_parte_pct == (str(ca.total.max()) if cn and len(ca) else ""), f"avisos {q}: estado")
        ok(r.postos_no_domingo == str(n) and r.tem_nomes == ("sim" if k in ZONA or cn else "não" if n else "") and r.entrou_na_distancia == ("sim" if k in ZONA else "não"), f"avisos {q}: contagem ou marca")
        ok(r.sabado_diferente.startswith(f"{s} postos: ") if s else r.sabado_diferente == "", f"avisos {q}: sábado"); ok(bool(r.link_domingo) == bool(n or cn) and bool(r.link_sabado) == bool(s), f"avisos {q}: link")
        if k in ZONA:
            ok(all(sum(z in c for c in cad if re.search(ZONA[k], c)) == 1 for z in r.postos.split("; ")) and len(r.postos.split("; ")) == n, f"avisos {q}: nomes")
            ok(r.moradores_ate_1km_pct == str(val.get(q)), f"avisos {q}: cobertura")
        cel = f"{val.get(q)}".replace(".", ",") + "%" if k in ZONA else r"fora da conta \(" + r.caso_a_parte_pct.replace(".", ",") + r"%\)" if cn else "não entrou"; m = n or (2 if cn else "")
        sb = rf"\[{s} postos: [^\]]+\]\({re.escape(r.link_sabado)}\)" if s else "-"
        ok(re.search(rf"(?m)^\| {re.escape(q)} \| " + (rf"\[{m}\]\({re.escape(r.link_domingo)}\)" if m else "não achamos") + rf" \| {sv or '-'} \| [^|]+ \| {cel} \| [^|]+ \| {sb} \|$", ax), f"anexo {q}: linha")
        g = DIR / f"raw/avisos/listas/{k}.pdf"  # onde a lista é PDF com texto, o próprio arquivo confere a leitura
        if k in ZONA and g.exists():
            tx = re.sub(r"[^A-Z]", "", unicodedata.normalize("NFD", "".join(p.extract_text() for p in PdfReader(g).pages).upper()).encode("ascii", "ignore").decode())
            ok(all(z.replace(" ", "") in tx for z in ZONA[k].replace("CALS FILHO", "CESAR CALS").split("|")), f"avisos {q}: PDF")
    return T


def historia(t, f, u, ca):
    """O parágrafo do report 010 que cita a ficha 04. Aceita outra redação, mas não outro número."""
    p = next((x for x in t.split("\n") if "[S4-DADOS-04]" in x), ""); p = re.sub(r"\]\([^)]*\)", "]", p); i = lambda x: f"{x:.0f}"; er = []
    if not p: return ["010: parágrafo da ficha 04 não encontrado"]
    fr = re.split(r"(?<=\.) (?=[A-Z])", p); a_parte = i(ca.total.max())
    pc = {n for x in fr for n in re.findall(r"(\d+(?:,\d+)?)%", x) if not (n == a_parte and "Carnaval" in x and "vacina" in x)}
    certo = {i(u.total), i(f.total.min()), i(f.total.max()), i(f.total.median())}
    if pc != certo: er.append(f"010: percentuais {sorted(pc)}, e não {sorted(certo)}")
    if not re.search(rf"\b{len(f)}\b[^.]*domingos|domingos[^.]*\b{len(f)}\b", p): er.append(f"010: faltam os {len(f)} domingos")
    return er


def conferir(d, ref, sort, report):
    er = []; ok = lambda c, m: None if c else er.append(m)
    agua = pd.read_csv(d / "pontos_agua_por_renda.csv"); postos = pd.read_csv(d / "postos_por_renda.csv")
    graf = pd.read_csv(d / "postos_dia_util_x_fim_de_semana.csv"); cic = pd.read_csv(d / "pontos_agua_x_ciclovias.csv")
    R = json.loads((d / "resumo.json").read_text("utf-8")); C, S = R["ciclovias"], R["fim_de_semana"]; maior = 0
    ok(len(agua) == 9 and len(postos) == 3 * (len(ZONA) + 2) and len(graf) == len(ZONA) + 2, "CSV: número de linhas")
    for r in pd.concat([agua, postos, graf.assign(pontos=graf.postos_abertos, distancia_m=1000)]).itertuples():
        n, v = ref[r.grupo, r.distancia_m]; meu = [r.total] + [getattr(r, c) for c in Q]
        x = max(abs(a - b) for a, b in zip(v, meu)); maior = max(maior, x)
        ok(n == r.pontos, f"{r.grupo}: número de pontos"); ok(x <= 2.5, f"{r.grupo} {r.distancia_m} m: diferença de {x:.1f} pontos")
        ok(abs(np.mean(meu[1:]) - r.total) <= 0.3, f"{r.grupo} {r.distancia_m} m: média dos quintos não fecha com o total")
        g = R["agua" if r.grupo in set(agua.grupo) else "postos"][f"{r.grupo}_{r.distancia_m}"]
        ok([g["total"]] + [g[c] for c in Q] == meu, f"{r.grupo} {r.distancia_m} m: resumo e CSV diferem")
    L = lambda t, g, c=1000: t[(t.grupo == g) & (t.distancia_m == c)].iloc[0]
    a, oito, orla = (L(agua, g) for g in ("pontos_de_agua_2024", "oito_confirmados_pela_imprensa", "sem_os_dois_da_beira_mar"))
    u, u5 = L(postos, "dia_util"), L(postos, "dia_util", 500); f = graf[graf.estado == "conta"]; ca = graf[graf.estado == "caso_a_parte"]
    ok(list(ca.quando) == [data("02-14")] and list(graf.estado).count("dia_util") == 1 and graf[graf.fim_de_semana].estado.isin(["conta", "caso_a_parte"]).all(), "gráfico: estado do Carnaval")
    q1, q5 = sort; dif = q5 - q1; do = a[Q[4]] - a[Q[0]]
    ok(list(cic.iloc[0, 1:]) == [a[Q[0]], a[Q[4]]], "ciclovias: linha do mapa"); ok(abs(cic.iloc[1, 1] - q1.mean()) <= 1.5 and abs(cic.iloc[1, 2] - q5.mean()) <= 1.5, "ciclovias: linha do sorteio")
    ok(abs(C["diferenca_observada_pp"] - do) < 0.06 and abs(dif.mean() - C["diferenca_media_sorteio_pp"]) <= 1, "sorteio: diferenças")
    cauda = (dif >= do).mean() * 100; ok(abs(cauda - C["sorteios_com_diferenca_igual_ou_maior_pct"]) <= 2, "sorteio: cauda")
    ok(dif.mean() < do and cauda > 1, "sorteio: o texto diz média menor e acaso não descartado")
    ok([S["postos_min"], S["postos_max"], S["total_postos"], S["cobertura_min"], S["cobertura_max"]] == [f.postos_abertos.min(), f.postos_abertos.max(), u.pontos, f.total.min(), f.total.max()], "resumo: fim de semana")
    med = f.total.median(); T = avisos(er, d, ref, f, ca); ge = f[~f.grupo.isin([grupo(k) for k in GENERICO])]; tc = pd.concat([f, ca])
    ok([S["domingos"], S["avisos_achados"], S["domingos_do_ano"]] == [len(ZONA), len(CONTAGEM), 52] and S["domingos_sem_aviso"] == 52 - len(CONTAGEM) - 1 and abs(S["cobertura_mediana"] - med) < 0.06, "resumo: domingos e mediana")
    ok(all([S[n][c] for c in ("domingos", "cobertura_min", "cobertura_max")] == [len(z), z.total.min(), z.total.max()] and abs(S[n]["cobertura_mediana"] - z.total.median()) < 0.06 for n, z in (("com_carnaval", tc), ("sem_avisos_genericos", ge))), "resumo: com o Carnaval e sem os avisos genéricos")
    ok([ge.total.min(), ge.total.max(), f"{ge.total.median():.0f}"] == [f.total.min(), f.total.max(), f"{med:.0f}"], "o texto diz que os avisos genéricos não mudam a faixa")
    SB = S["sabados_com_nomes"]; ok(all(SB[k]["postos"] == ref["sabado", k][0] and abs(SB[k]["total"] - ref["sabado", k][1]) <= 2.5 for k in ("01-10", "02-28", "08-22")), "resumo: sábados com nomes")

    if (d / "010.md").exists(): er += historia((d / "010.md").read_text("utf-8"), f, u, ca)
    F = {x["id"][-2:]: x for x in json.loads((d / "fichas.json").read_text("utf-8"))}
    ok(sorted(F) == ["01", "03", "04", "05", "06"], "fichas esperadas: 01, 03, 04, 05 e 06")
    PR, VR, RR, mr = refugios(er, d, ref["refugios"]); maior = max(maior, mr)
    i = lambda x: f"{x:.0f}"
    N = r"(\d+(?:,\d+)?)"; KM = r"\b1 km|às 15h|População de 2022|domingos de 2026"
    fr = {
        "01": [(rf"Prefeitura de (2024) marcava dez pontos de água na rua\. Nos lugares de maior renda, {N}% dos moradores estavam a até 1 km de um deles\. Nos de menor renda, {N}%", [2024, i(a[Q[4]]), i(a[Q[0]])])],
        "03": [(rf"Em dia de semana, .*?: {N}% dos moradores têm um a até 1 km\. Nos lugares de menor renda, são {N}%\. Nos de maior renda, {N}%", [i(u.total), i(u[Q[0]]), i(u[Q[4]])])],
        "04": [(rf"No domingo, a Prefeitura anuncia poucos postos\. Em {N} dos {N} domingos de 2026, achamos aviso com atendimento clínico: de {N} a {N} dos {N} postos\. Nos {N} com os nomes, entre {N}% e {N}% dos moradores tinham um deles a até 1 km; o valor do meio é {N}%\. O Carnaval fica à parte: só vacina e farmácia, em dois postos\. Em dia de semana, com todos os postos, são {N}%",
                [len(CONTAGEM), 52, min(CONTAGEM.values()), max(CONTAGEM.values()), u.pontos, len(ZONA), i(f.total.min()), i(f.total.max()), i(med), i(u.total)])]}
    li = {
        "01": [(rf"só oito pontos foram instalados, e todos saíram em (2024)\. Só com esses oito, são {N}% na maior renda e {N}% na menor\. Sem os dois pontos da Beira-Mar, a maior renda cai para {N}%", [2024, i(oito[Q[4]]), i(oito[Q[0]]), i(orla[Q[4]])])],
        "03": [(rf"A até (500) m, a cobertura cai para {N}%", [500, i(u5.total)]), (r"das (7)h às (19)h", [7, 19]), (r"Prefeitura de (2019)", [2019])],
        "04": [(rf"em {N} sábados houve mutirão em {N} a {N} postos, quase tudo com hora marcada\. Em (26)/(9) e (17)/(10), eles também", [len(MUTIRAO), min(MUTIRAO.values()), max(MUTIRAO.values()), 26, 9, 17, 10]),
               (rf"pelo menos {N}% e {N}% dos moradores tinham um posto a até 1 km, para quem tinha hora", sorted(float(i(SB[k]["total"])) for k in ("02-28", "08-22"))),
               (rf"Carnaval: dois postos, com {N}% dos moradores a até 1 km\. Isso não quer dizer cidade sem atendimento: as UPAs", [i(ca.total.max())]), (rf"Em {N} dos {N} domingos, o aviso promete .*?segue em {N}%", [len(GENERICO), len(ZONA), i(ge.total.median())]), (rf"Em {N} domingos não achamos aviso", [51 - len(CONTAGEM)]),
               (r"aviso de (2) e (3)/(5) não traz", [2, 3, 5]), (r"UPAs, que abrem (24) horas", [24])]}
    fo = {"01": [(r"em (500) m, (800) m e (1) km", [500, 800, 1])], "03": [], "04": []}
    cu = {"01": [(r"só oito foram instalados, e saíram em (2024)", [2024])], "03": [], "04": [(r"UPA abre (24) horas", [24])]}
    val = {"01": a[Q[4]], "03": u.total, "04": f.total.max()}
    for k in PR:
        for alvo, campo in ((fr, "frase"), (li, "limite"), (fo, "forca"), (cu, "ressalva_curta")): alvo[k] = PR[k][campo]
        val[k] = VR[k][0]
        if k in F: ok([F[k]["valor_min"], F[k]["valor_max"]] == VR[k][1:], f"ficha {k}: faixa")
    for k in fr:
        x = F.get(k)
        if not x: continue
        ok(abs(x["valor"] - val[k]) < 0.05, f"ficha {k}: valor"); ok(len(x["ressalva_curta"]) <= 90, f"ficha {k}: ressalva longa")
        ok((d / Path(x["dados"]).name).exists(), f"ficha {k}: CSV do gráfico"); ok("IBGE" in x["licenca"], f"ficha {k}: licença do IBGE")
        for campo, pad in (("frase", fr), ("limite", li), ("forca", fo), ("ressalva_curta", cu)):
            texto(er, f"ficha {k}, {campo}", x[campo], pad[k], KM)
    if "01" in F: ok("o acaso não pode ser descartado" in F["01"]["limite"], "ficha 01: falta dizer que o acaso não pode ser descartado")
    ok("O acaso não pode ser descartado." in report, "report: falta dizer que o acaso não pode ser descartado")
    if "04" in F:
        ok([F["04"][c] for c in ("valor_min", "valor_max", "valor_comparacao")] == [f.total.min(), f.total.max(), u.total] and abs(F["04"]["valor_mediana"] - med) < 0.06, "ficha 04: faixa")
        ok(F["04"]["periodo"] == f"{len(ZONA)} domingos, de 22/2 a 27/12/2026", "ficha 04: período")
        ok({F["04"]["fonte_url"], *F["04"]["outras_fontes"]} == (set(T.link_domingo) | set(T.link_sabado)) - {""}, "ficha 04: links")

    d1 = lambda x: f"{x:.1f}"; e = re.escape
    linha = lambda rot, r, extra=(): (rf"\| {rot} \|" + r" (\d+) \|" * len(extra) + rf" {N}% \| {N}% \| {N}% \|", [*extra, d1(r.total), d1(r[Q[0]]), d1(r[Q[4]])])
    rep = [linha(e("Dia de semana"), graf.iloc[0], [graf.iloc[0].postos_abertos])] + [linha(e(rot), r, [r.postos_abertos]) for rot, r in (("Menor valor: 8 e 9/8", f.loc[f.total.idxmin()]), ("Maior valor: 21 e 22/3", f.loc[f.total.idxmax()]))] + [
        *[linha(e("À parte, 14 e 15/2, Carnaval: só vacina e farmácia"), r, [r.postos_abertos]) for _, r in ca.iterrows()],
        linha(e("Valor do meio dos domingos"), f[["total", *Q]].median()),
        (rf"Em {N} dos {N} domingos de 2026 achamos aviso com atendimento clínico, em {N} a {N} postos; {N} trazem os nomes\.", [len(CONTAGEM), 52, min(CONTAGEM.values()), max(CONTAGEM.values()), len(ZONA)]),
        (rf"em {N} sábados, um mutirão abriu de {N} a {N} postos", [len(MUTIRAO), min(MUTIRAO.values()), max(MUTIRAO.values())]), (r"Em (26)/(9) foram (131) dos (134), e em (17)/(10), (74)", [26, 9, MUTIRAO["09-26"], u.pontos, 17, 10, MUTIRAO["10-17"]]),
        (rf"com três fins de semana, a faixa era de {N}% a {N}%", [10, 15]), (rf"com o Carnaval na conta, ia de {N}% a {N}%", [i(tc.total.min()), i(tc.total.max())]),
        (rf"Em {N} dos {N} domingos, o aviso não cita consulta", [len(GENERICO), len(ZONA)]),
        *RR, linha("Dez pontos do mapa", a), linha("Só os oito que a imprensa confirma", oito),
        (rf"o posto de saúde está perto: {N}% dos moradores têm um a até 1 km", [i(u.total)]), (rf"entre {N}% e {N}% tinham um deles a até 1 km, com {N}% no meio", [i(f.total.min()), i(f.total.max()), i(med)]),
        (rf"a até (500) m, a cobertura cai para {N}%", [500, i(u5.total)]), *fr["01"],
        (r"(\d+)\.(\d+) hexágonos públicos da grade, com (\d+)\.(\d+)\.(\d+) moradores", [*divmod(R["hexagonos"], 1000), *map(int, f"{R['populacao_base']:,}".split(","))]),
        (rf"aceita até {N} pontos", [2.5]),
        (r"Em março contamos (\d+) postos, e não os (12) do laudo", [CONTAGEM["03-07"], 12]), (r"cobertura a (500) m", [500])]
    t = re.sub(r"\]\([^)]*\)", "]", report); t = re.sub(r"(?s)```.*?```", " ", t).split("## Fontes")
    corpo = t[0] + (t[1][t[1].index("## O que mudou"):] if len(t) > 1 else "")
    livres = (r"S4-DADOS-\d\d(?: e 0[46])?|\(capítulo \d\)|\*\*0\d(?: e 04|, (?:segunda|terceira) rodada)?:\*\*|da ficha 04|enfraquece a 04|A 0\d |[Ff]ichas 01, 03 e 04|fichas 05 e 06|da 01\b|\b1 km|UPAs, 24 horas|29 e 30/12/2026|Censo 2022|de 2024|"
              r"\*\*[Ss]ó 2025\*\*|\"20\d\d\"|De 2016 e 2018|de 2016 a 2020|(?m:^\d\. )|`[^`]*`|Limpeza_2025")
    texto(er, "report", corpo, rep, livres)

    m = json.loads((d / "mapa_base.json").read_text("utf-8")); area = pd.read_csv(RAIZ / "data/sprint2/canonico/dim_bairro.csv").query("is_current").set_index("codigo_municipal").area_m2
    p = m["projecao"]; esc = 1 / (p["kx"] / 111_195 * np.cos(np.radians(p["lat0"])) ** -1 * p["ky"] / 111_195)
    ok(len(m["bairros"]) == 121 and (d / "mapa_base.json").stat().st_size <= 60_000, "mapa: 121 bairros e 60 KB")
    for b in m["bairros"]:
        s = 0
        for an in b["d"].split("M")[1:]:
            z = np.array([list(map(float, c.split(","))) for c in an.strip("Z").split("L")]); x, y = z.T
            s += abs(x @ np.roll(y, 1) - y @ np.roll(x, 1)) / 2
        ok(abs(s * esc / area[b["id"]] - 1) < 0.12, f"mapa: área de {b['nome']}")
    man = json.loads((d / "manifesto.json").read_text("utf-8")); ok({"construiu", "corrigiu"} <= set(man.get("modelos", {})), "manifesto: modelos")
    for c in man["coletas"]:
        ok(c.get("arquivo") and hashlib.sha256((DIR / c["arquivo"]).read_bytes()).hexdigest() == c.get("sha256_guardado", c.get("sha256")), f"manifesto: {c['id']}")
    ok("OPERADOR" not in (DIR / "raw/limpezas_2025_sem_nomes.csv").read_text("utf-8"), "nome de trabalhador no arquivo de limpezas")
    return er, maior


def csv_(arq, f):
    def g(d): t = pd.read_csv(d / arq); f(t); t.to_csv(d / arq, index=False)
    return g


def tab(f):
    """Muda a tabela de avisos como texto, para só o erro plantado aparecer."""
    def g(d): a = d / "avisos_fins_de_semana_2026.csv"; t = pd.read_csv(a, dtype=str, keep_default_na=False); f(t); t.to_csv(a, index=False)
    return g


def js(arq, f):
    def g(d): p = d / arq; t = json.loads(p.read_text("utf-8")); f(t); p.write_text(json.dumps(t, ensure_ascii=False, separators=(",", ":")), "utf-8")
    return g


def sub(t, a, b): assert a in t, f"erro não plantado: {a}"; return t.replace(a, b, 1)
def fic(k, campo, *trocas):
    def f(t):
        x = next(x for x in t if x["id"].endswith(k))
        for a, b in trocas: x[campo] = sub(x[campo], a, b)
    return js("fichas.json", f)
def arq(n, a, b): return lambda d: (d / n).write_text(sub((d / n).read_text("utf-8"), a, b), "utf-8")
def rep(a, b): return arq("report.md", a, b)
def inverte(t): t[Q] = t[Q[::-1]].to_numpy()
def soma(col, v): return lambda t: t.__setitem__(col, t[col] + v)


ERROS = {
    "AUDITOR: cobertura total 2 pontos maior": csv_("postos_por_renda.csv", soma("total", 2)),
    "AUDITOR: ficha 01 com maior e menor renda trocadas": fic("01", "frase", ("maior renda", "XX"), ("menor renda", "maior renda"), ("XX", "menor renda")),
    "AUDITOR: colunas trocadas no CSV das ciclovias": csv_("pontos_agua_x_ciclovias.csv", lambda t: t.__setitem__([Q[0], Q[4]], t[[Q[4], Q[0]]].to_numpy())),
    "AUDITOR, adaptado: número do limite da 03 vai de 44% a 64%": fic("03", "limite", ("44%", "64%")),
    "AUDITOR, adaptado: cauda do sorteio vira 0,1%": js("resumo.json", lambda t: t["ciclovias"].__setitem__("sorteios_com_diferenca_igual_ou_maior_pct", 0.1)),
    "limite da 01: oito pontos com rótulos trocados": fic("01", "limite", ("na maior renda e", "na menor renda e"), ("% na menor.", "% na maior.")),
    "número novo sem conferência na força da 04": fic("04", "forca", ("quase todos os domingos", "50 domingos")),
    "04: mínimo e máximo trocados": fic("04", "frase", ("7% e 18%", "18% e 7%")),
    "04: 87% atribuídos ao fim de semana": fic("04", "frase", ("Em dia de semana, com todos os postos", "Num domingo")),
    "report: Carnaval com o valor de março": rep("farmácia | 2 | 1,5%", "farmácia | 13 | 17,6%"),
    "NOVO: Carnaval apagado da tabela": tab(lambda t: t.drop(t.index[t.fim_de_semana.eq("14 e 15/2/2026")], inplace=True)),
    "NOVO: mutirão de 26/9 escondido": tab(lambda t: t.__setitem__("sabado_diferente", t.sabado_diferente.where(t.fim_de_semana.ne("26 e 27/9/2026"), ""))),
    "NOVO: semana sem aviso vira zero postos": tab(lambda t: t.__setitem__("postos_no_domingo", t.postos_no_domingo.replace("", "0"))),
    "NOVO: um posto trocado por outro na lista de 9/8": tab(lambda t: t.__setitem__("postos", t.postos.where(t.fim_de_semana.ne("8 e 9/8/2026"), t.postos.str.replace("CESAR CALS FILHO", "ELIEZER STUDART")))),
    "R3: Carnaval volta para a conta": tab(lambda t: t.__setitem__("estado", t.estado.replace("caso_a_parte", "conta"))),
    "R3: Carnaval sem estado próprio no gráfico": csv_("postos_dia_util_x_fim_de_semana.csv", lambda t: t.__setitem__("estado", t.estado.replace("caso_a_parte", "conta"))),
    "R3: aviso sem detalhe marcado como consulta": tab(lambda t: t.__setitem__("servico", t.servico.replace("atendimento, sem detalhe", "atendimento clínico"))),
    "R3: ficha 04 diz que o Carnaval não teve atendimento": fic("04", "limite", ("não quer dizer cidade sem", "quer dizer cidade sem")),
    "R3: Carnaval na faixa da ficha 04": fic("04", "frase", ("entre 7%", "entre 2%")),
    "AUDITOR R2: 131 vira 13 no sábado do anexo": arq("dados-avisos.md", "[131 postos", "[13 postos"),
    "AUDITOR R2: praças trocadas no resumo dos refúgios": js("resumo_refugios.json", lambda t: t["ao_ar_livre"]["pracas_1000"].__setitem__("total", 69.0)),
    "AUDITOR R2: ficha 01 com o acaso descartado": fic("01", "limite", ("o acaso não pode ser descartado", "o acaso foi descartado")),
    "AUDITOR R2: report com o acaso descartado": rep("O acaso não pode ser descartado", "O acaso foi descartado"),
    "AUDITOR R2: report 010 com a faixa antiga": arq("010.md", "entre 7%", "entre 10%"),
    "AUDITOR R2: report 010 com outro número de domingos": arq("010.md", "Nos 43 domingos", "Nos 52 domingos"),
    "NOVO: valor do meio da 04 vira 14%": fic("04", "frase", ("meio é 11%", "meio é 14%")),
    "report: 87% vira 78%": rep("87% dos moradores", "78% dos moradores"),
    "quintos de renda invertidos": csv_("pontos_agua_por_renda.csv", inverte),
    "distâncias de 500 m e 1 km trocadas": csv_("postos_por_renda.csv", lambda t: t.__setitem__("distancia_m", t.distancia_m.replace({500: 1000, 1000: 500}))),
    "um posto a menos no gráfico": csv_("postos_dia_util_x_fim_de_semana.csv", lambda t: t.__setitem__("postos_abertos", t.postos_abertos - 1)),
    "valor de uma ficha digitado errado": js("fichas.json", lambda t: t[2].__setitem__("valor", 12.0)),
    "refúgios: terça e domingo trocados no CSV": csv_("refugios_por_horario_x_renda.csv", lambda t: t.__setitem__("momento", t.momento.replace({"ter_15h": "dom_15h", "dom_15h": "ter_15h"}))),
    "refúgios: mínimo e máximo trocados": csv_("refugios_por_horario_x_renda.csv", lambda t: t.__setitem__("faixa", t.faixa.replace({"min": "max", "max": "min"}))),
    "refúgios: lista antiga, com um lugar a menos": csv_("refugios_por_horario_x_renda.csv", soma("lugares", -1)),
    "ficha 05: terça e domingo trocados": fic("05", "frase", ("Numa terça", "Num XX"), ("No domingo", "Numa terça"), ("Num XX", "No domingo")),
    "ficha 05: valor_max maior": js("fichas.json", lambda t: t[3].__setitem__("valor_max", 25.0)),
    "ficha 06: pessoas dez vezes a mais": fic("06", "frase", (" 2 mil a", " 20 mil a")),
    "report: praças viram 69%": rep("**Praças:** 96%", "**Praças:** 69%"),
    "report: menor e maior renda trocadas no domingo": rep("| menos de 1% a 5% | 8% a 11% |", "| 8% a 11% | menos de 1% a 5% |"),
    "bairro sumido do mapa": js("mapa_base.json", lambda t: t["bairros"].pop()),
    "SHA-256 trocado": js("manifesto.json", lambda t: t["coletas"][0].__setitem__("sha256", "0" * 64)),
}

# Redação proposta para o report 010. Os erros plantados partem dela, e não do arquivo, que é de outra frente.
REDACAO_010 = ("De segunda a sexta, a resposta costuma estar perto: 87% dos moradores têm um posto de saúde a até 1 km ([S4-DADOS-03](sprint4/dados.md)). No domingo, a conta muda. Nos 43 domingos de 2026 em que achamos os nomes "
               "dos postos com atendimento clínico, entre 7% e 18% dos moradores tinham um deles a essa distância, com 11% no valor do meio. O Carnaval fica à parte: dois postos abriram só para vacina e farmácia, e as UPAs seguiram abertas. "
               "Em alguns sábados, mutirões abriram muito mais postos, quase sempre com hora marcada ([S4-DADOS-04](sprint4/dados.md)).")

if __name__ == "__main__":
    (ref, sort), report = Parallel(n_jobs=2)([delayed(referencia)(), delayed(sorteio)()]), REPORT.read_text("utf-8")
    er, maior = conferir(DIR, ref, sort, report)
    print("saídas:", "OK" if not er else er, f"| maior diferença entre os dois caminhos: {maior:.1f} pontos")
    g = pd.read_csv(DIR / "postos_dia_util_x_fim_de_semana.csv"); p10 = [historia(t, g[g.estado == "conta"], g.iloc[0], g[g.estado == "caso_a_parte"]) for t in ((RAIZ / "reports/010-do-calorao-a-chuva.md").read_text("utf-8"), REDACAO_010)]
    print("report 010:", "OK" if not p10[0] else p10[0]); er += p10[0]; assert not p10[1], p10[1]
    if "--plantar" in sys.argv:
        def planta(nome, f):
            with tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                for a in DIR.iterdir():
                    if a.is_file(): shutil.copy(a, d)
                (d / "report.md").write_text(report, "utf-8"); shutil.copy(REPORT.with_name("dados-avisos.md"), d); (d / "010.md").write_text(REDACAO_010, "utf-8")
                f(d); return nome, sorted(set(conferir(d, ref, sort, (d / "report.md").read_text("utf-8"))[0]) - set(er))
        res = Parallel(n_jobs=4)(delayed(planta)(*x) for x in ERROS.items())
        for nome, e in res: print("  pego" if e else "  NÃO PEGO", "-", nome, "->", e[:1])
        print(f"{sum(bool(e) for _, e in res)} de {len(ERROS)} erros plantados foram pegos")
    sys.exit(bool(er))

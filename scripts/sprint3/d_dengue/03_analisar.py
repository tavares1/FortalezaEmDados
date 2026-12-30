# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy==2.2.6", "pandas==2.3.3"]
# ///
"""Análises da frente S3-D. Entrada: raw/derivado/. Saída versionada: resultados.json e tabelas anuais.

Uso: uv run 03_analisar.py [--base PASTA_DA_FRENTE]
"""
import argparse, importlib.util, json
from concurrent.futures import ProcessPoolExecutor
from math import comb
from pathlib import Path
import numpy as np, pandas as pd

RNG = np.random.default_rng(20261229)
CORTE_2026 = 42          # última semana de 2026 tratada como consolidada
ANOS = list(range(2010, 2026))
_s = importlib.util.spec_from_file_location("processar", Path(__file__).with_name("02_processar.py"))
_p = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_p)
FORTES, pico_oni = _p.FORTES, _p.pico_oni     # lista conferida contra o ONI em 02_processar.py
R = {}


def spearman(a, b):
    return float(a.rank().corr(b.rank()))


# ---------- dengue: situação e conciliação ----------
def situacao(info, sim, chik_i, chik_s, zika):
    t = pd.DataFrame({
        "notificados_infodengue": info.groupby("ano").casos.sum(),
        "provaveis_infodengue": info.groupby("ano").casprov.sum(),
        "notificados_sms": sim.groupby("ano").notificados.sum(),
        "confirmados_sms": sim.groupby("ano").confirmados.sum(),
        "chik_notificados_infodengue": chik_i.groupby("ano").casos.sum(),
        "chik_confirmados_sms": chik_s.groupby("ano").confirmados.sum(),
        "zika_notificados_infodengue": zika.groupby("ano").casos.sum(),
    })
    c = info[info.sem_ <= CORTE_2026].groupby("ano").casos.sum()
    cs = sim[sim.sem_ <= CORTE_2026].groupby("ano").confirmados.sum()
    fim = info[info.sem_.between(CORTE_2026 - 9, CORTE_2026)].groupby("ano").casos.sum()
    d = info[info.ano == 2026].set_index("sem_")
    seg = d.loc[27:49]
    R["situacao"] = {
        "notificados_SE1_42": c.to_dict(), "confirmados_SE1_42": cs.to_dict(),
        "posicao_2026_notificados_SE1_42": f"{int(c.rank(ascending=False)[2026])} de {len(c)}",
        "razao_2026_2025_notificados_SE1_42": c[2026] / c[2025], "razao_2026_2025_confirmados_SE1_42": cs[2026] / cs[2025],
        "notificados_SE33_42": fim.to_dict(),
        "pico_2026": {"sem": int(d.casos.idxmax()), "casos": int(d.casos.max())},
        "nivel_infodengue_max_2026": int(d.nivel.max()), "semanas_nivel_3_2026": int((d.nivel == 3).sum()),
        "provaveis_fortaleza_SE1_49_2026": float(d.loc[1:49].casprov.sum()),
        "provaveis_fortaleza_SE27_49_2026": float(seg.casprov.sum()),
        "provaveis_fortaleza_SE1_49_2025": float(info[(info.ano == 2025) & (info.sem_ <= 49)].casprov.sum()),
        "atraso": d.loc[41:, ["casos", "casos_est", "casos_est_min", "casos_est_max", "p_rt1"]].reset_index().to_dict("records"),
    }
    return t


def calendario(info, sim):
    s = info.set_index("data").casos.rolling(5, center=True).mean()
    chave = info.set_index("data")[["ano", "sem_"]]
    lin, sens = [], {1.25: [], 2.0: []}
    for a in ANOS:
        x = info[info.ano == a].set_index("sem_").casos
        ac = x.cumsum() / x.sum()
        pico_d = s[(chave.ano == a) & (chave.sem_ <= 40)].idxmax()
        jan = s[(s.index >= pico_d - pd.Timedelta(weeks=45)) & (s.index <= pico_d)]
        jan = jan[jan.index >= pd.Timestamp(a - 1, 9, 1)]
        vale = jan.idxmin()
        dep = jan[jan.index >= vale]
        ok = (dep >= 1.5 * jan.min()).rolling(4).sum().shift(-3) == 4
        ini = ok.idxmax() if ok.any() else pd.NaT
        for f in sens:      # sensibilidade da definição de início
            k = (dep >= f * jan.min()).rolling(4).sum().shift(-3) == 4
            if k.any():
                sens[f].append((k.idxmax() - pd.Timestamp(a, 1, 1)).days / 7 + 1)
        lin.append(dict(ano=a, pico_se=int(chave.sem_[pico_d]), dez_por_cento_se=int((ac >= .1).idxmax()),
                        metade_se=int((ac >= .5).idxmax()), inicio_data=str(ini.date()) if ini is not pd.NaT else None,
                        inicio_se_rel=int(round((ini - pd.Timestamp(a, 1, 1)).days / 7)) + 1 if ini is not pd.NaT else None,
                        semanas_inicio_ao_pico=(pico_d - ini).days // 7 if ini is not pd.NaT else None))
    c = pd.DataFrame(lin)
    q = lambda k: dict(zip(["min", "p25", "mediana", "p75", "max"], np.percentile(c[k].dropna(), [0, 25, 50, 75, 100]).round(1).tolist()))
    R["calendario"] = {k: q(k) for k in ("inicio_se_rel", "dez_por_cento_se", "metade_se", "pico_se", "semanas_inicio_ao_pico")}
    R["calendario"]["inicio_mediana_se_limiar_1_25x_e_2x"] = [float(np.median(sens[f]).round(1)) for f in sens]
    m = info[info.ano.between(2010, 2025)].groupby(["ano", "sem_"]).casos.sum().unstack().loc[:, 1:52]
    R["calendario"]["parcela_mediana_dos_casos_SE1_26"] = float((m.loc[:, 1:26].sum(axis=1) / m.sum(axis=1)).median())
    return c


# ---------- chuva ----------
def quadra(ch, min_dias=115):
    x = ch[ch.index.month.isin([2, 3, 4, 5])]
    g = x.groupby(x.index.year)
    return g.sum().where(g.count() >= min_dias)


def p_acaso(k, n, secos, total):
    """Chance de k ou mais secas em n anos sorteados sem reposição da própria série (taxa-base empírica)."""
    return sum(comb(secos, i) * comb(total - secos, n - i) for i in range(k, min(n, secos) + 1)) / comb(total, n)


def chuva(ch, gh, era, oni):
    q = quadra(ch)
    cid = q.mean(axis=1).rename("quadra_mm")
    base = cid.loc[1991:2020]
    t1, t2 = np.percentile(base, [100 / 3, 200 / 3])
    djf = oni[oni.SEAS == "DJF"].set_index("YR").ANOM
    pico = pico_oni(oni)

    def ext(serie, f, val):     # média entre postos com quadra completa
        x = serie[serie.index.month.isin([2, 3, 4, 5])]
        return x.groupby(x.index.year).agg(f).where(val.notna()).mean(axis=1)
    e = pd.DataFrame({"quadra_mm": cid, "postos": q.notna().sum(axis=1), "pici_mm": q["PICI"], "maior_dia_mm": ext(ch, "max", q),
                      "dias_50mm": ext(ch, lambda s: (s >= 50).sum(), q), "dias_100mm": ext(ch, lambda s: (s >= 100).sum(), q),
                      "dias_sem_chuva_1mm": ext(ch, lambda s: (s < 1).sum(), q), "oni_djf": djf.reindex(cid.index), "oni_pico": pico.reindex(cid.index)})
    qe = era[era.index.month.isin([2, 3, 4, 5])].chuva_era5
    e["era5_mm"] = qe.groupby(qe.index.year).sum()
    e["desvio_pct"] = 100 * (cid / base.mean() - 1)
    e["percentil"] = 100 * cid.rank(pct=True)
    e["classe"] = np.where(cid <= t1, "seca", np.where(cid <= t2, "normal", "chuvosa"))
    v = e.dropna(subset=["quadra_mm", "oni_djf"])
    rho = spearman(v.quadra_mm, v.oni_djf)
    bs = []
    for _ in range(2000):
        b = v.iloc[RNG.integers(0, len(v), len(v))]
        bs.append(spearman(b.quadra_mm, b.oni_djf))

    # estação antiga (GHCN), com normal própria: 1951-1976, 25 quadras válidas, sem 1961
    gd = gh.to_frame("GHCN")
    gq = quadra(gd).loc[1951:1976]
    ref = gq.GHCN.dropna()
    g1, g2 = np.percentile(ref, [100 / 3, 200 / 3])
    gx = pd.DataFrame({"quadra_mm": gq.GHCN, "desvio_pct": 100 * (gq.GHCN / ref.mean() - 1), "maior_dia_mm": ext(gd, "max", gq),
                       "dias_50mm": ext(gd, lambda s: (s >= 50).sum(), gq)})
    gx["classe"] = np.where(gx.quadra_mm <= g1, "seca", np.where(gx.quadra_mm <= g2, "normal", "chuvosa"))
    ev = [{"ano": a, "estacao": "GHCN BR028724960" if a < 1974 else "Funceme", "oni_pico": pico[a], "oni_djf": djf[a],
           **(gx if a < 1974 else e).loc[a, ["quadra_mm", "desvio_pct", "classe", "maior_dia_mm", "dias_50mm"]].to_dict()} for a in FORTES]

    # sensibilidade: mesma pergunta com outras regras, outras estações e outra referência de "seca"
    junta = pd.concat([(ref.loc[:1973] <= g1), (cid.dropna() <= t1)])
    propria = pd.concat([(ref.loc[:1973] <= g1), (cid.dropna() <= np.percentile(cid.dropna(), 100 / 3))])
    est = lambda s, n=None: (s.dropna() <= np.percentile(s.dropna() if n is None else s.loc[n[0]:n[1]].dropna(), 100 / 3))
    fim = lambda s, d: oni[oni.SEAS == s].set_index("YR").ANOM.rename(lambda y: y + d)
    ndj, ond = fim("NDJ", 1), fim("OND", 1)
    regras = [("pico do episódio >= 1,5 (principal)", junta, pico, 1.5), ("pico >= 1,4", junta, pico, 1.4), ("pico >= 1,6", junta, pico, 1.6), ("pico >= 1,8", junta, pico, 1.8),
              ("pico >= 2,0", junta, pico, 2.0), ("nov-jan >= 1,5", junta, ndj, 1.5), ("out-dez >= 1,5", junta, ond, 1.5),
              ("dez-fev >= 1,5 (regra da versão anterior)", junta, djf, 1.5), ("dez-fev >= 1,8", junta, djf, 1.8), ("dez-fev >= 2,0", junta, djf, 2.0),
              ("pico >= 1,5; seca pelo terço de 1974-2026", propria, pico, 1.5),
              ("pico >= 1,5; só Funceme, média dos postos", cid.dropna() <= t1, pico, 1.5), ("pico >= 1,5; só GHCN", ref.loc[:1973] <= g1, pico, 1.5)]
    regras += [(f"pico >= 1,5; só posto {c}", est(q[c], (1991, 2020)), pico, 1.5) for c in q]
    sens = []
    for nome, seca, ind, corte in regras:
        an = [int(a) for a in seca.index if ind.get(a, -9) >= corte]
        k, n = int(seca[an].sum()), len(an)
        sens.append({"regra": nome, "secas": k, "eventos": n, "anos": an, "taxa_base_pct": float(100 * seca.mean()), "anos_da_serie": len(seca),
                     "p_acaso": p_acaso(k, n, int(seca.sum()), len(seca)) if n else None})
    x = ch[ch.index.month.isin([2, 3, 4, 5])]
    secas = [int(a) for a in e.index[(e.classe == "seca") & cid.notna()]]
    pici = [a for a in secas if a in q.index[q.PICI.notna()]]     # quadras secas na cidade, vistas só pelo posto Pici
    R["chuva"] = {
        "normal_1991_2020_mm": base.mean(), "desvio_padrao_mm": base.std(), "limites_tercis_mm": [t1, t2],
        "ghcn_1951_1976": {"media_mm": float(ref.mean()), "limites_tercis_mm": [g1, g2], "quadras_validas": len(ref)},
        "el_nino_forte": ev, "sensibilidade_el_nino_forte": sens,
        "normal_extremos_1991_2020": e.loc[1991:2020, ["maior_dia_mm", "dias_50mm", "dias_100mm", "dias_sem_chuva_1mm"]].mean().to_dict(),
        "spearman_oni_quadra": {"rho": rho, "ic95": np.percentile(bs, [2.5, 97.5]).tolist(), "n": len(v)},
        "classes_com_oni_ge_0_5": v[v.oni_djf >= 0.5].classe.value_counts().to_dict(),
        "quadras_secas": secas, "quadras_secas_com_dia_100mm_em_algum_posto": [a for a in secas if x[x.index.year == a].max().max() >= 100],
        "quadras_secas_com_pici_completo_e_com_100mm_no_pici": [len(pici), [int(a) for a in pici if x.PICI[x.index.year == a].max() >= 100]],
        "maior_dia_por_posto_ate_2026": {c: [float(ch[c].max()), str(ch[c].idxmax().date())] for c in ch},
        "corr_quadra_total_x_dias_50mm": float(v.quadra_mm.corr(v.dias_50mm)),
    }
    return e


# ---------- clima x dengue ----------
def base_semanal(info, ch, era):
    d = pd.concat([ch.mean(axis=1).rename("chuva"), era[["tmed", "ur", "chuva_era5"]]], axis=1)
    d = d.loc["2008-12-28":]
    w = d.groupby(d.index - pd.to_timedelta((d.index.dayofweek + 1) % 7, unit="D")).agg(
        {"chuva": "mean", "tmed": "mean", "ur": "mean", "chuva_era5": "mean"})
    w["chuva"], w["chuva_era5"] = np.log1p(7 * w.chuva), np.log1p(7 * w.chuva_era5)
    k = (w.index + pd.Timedelta(days=3)).isocalendar()
    sem = np.minimum(k.week.values.astype(int), 52)
    b = info.set_index("data")
    w["y"] = np.log1p(b.casos)
    w["ano"], w["sem"] = b.ano, np.minimum(b.sem_, 52)
    w["sclim"] = sem
    w.loc[(w.ano == 2026) & (b.sem_.reindex(w.index) > CORTE_2026), "y"] = np.nan
    return w


VARS = ["tmed", "ur", "chuva"]


def desenho(sem, k=3):
    t = 2 * np.pi * np.asarray(sem, float) / 52
    return np.column_stack([f(j * t) for j in range(1, k + 1) for f in (np.sin, np.cos)])


def associacao(w, var_chuva="chuva", excluir=(), n_perm=500, guarda=True):
    vs = ["tmed", "ur", var_chuva]
    cl = w[vs] - w.groupby("sclim")[vs].transform("mean")
    m = w.y.notna() & w.ano.isin([a for a in range(2010, 2026) if a not in excluir]) & (w["sem"] <= 52)
    idx = w.index[m]
    anos = w.ano[m].astype(int).values
    X = np.column_stack([desenho(w["sem"][m]), pd.get_dummies(anos).values.astype(float)])
    Q, _ = np.linalg.qr(X)
    res = lambda v: v - Q @ (Q.T @ v)
    y = res(w.y[m].values)
    Z, nomes = [], []
    for v in vs:
        for l in range(21):
            z = cl[v].shift(l).loc[idx].values
            Z.append(res(z)); nomes.append((v, l))
    Z = np.column_stack(Z)
    Zs = Z / np.linalg.norm(Z, axis=0)
    r = Zs.T @ (y / np.linalg.norm(y))
    b = (Z * y[:, None]).sum(0) / (Z**2).sum(0) * Z.std(0)    # efeito em log por 1 dp da anomalia
    # permutação de anos inteiros: preserva a autocorrelação dentro do ano
    blocos = [np.where(anos == a)[0][:52] for a in np.unique(anos)]
    M = np.array([y[i] for i in blocos])
    ZB = np.array([Zs[i] for i in blocos])
    maxi = []
    for _ in range(n_perm):
        p = RNG.permutation(len(blocos))
        maxi.append(np.abs(np.einsum("as,asv->v", M[p], ZB) / np.linalg.norm(y)).max())
    lim = float(np.percentile(maxi, 95))
    out = pd.DataFrame(nomes, columns=["variavel", "defasagem"]).assign(r_parcial=r, pct_por_dp=100 * (np.exp(b) - 1))
    melhor = {v: out[out.variavel == v].loc[lambda x: x.r_parcial.abs().idxmax()].to_dict() for v in vs}
    resumo = {"limiar_|r|_5pct_ajustado_63_testes": lim, "maior_por_variavel": melhor,
              "acima_do_limiar": out[out.r_parcial.abs() > lim][["variavel", "defasagem", "r_parcial"]].to_dict("records")}
    if guarda:
        R["associacao"] = resumo
    return out, resumo


def preditores(w, h=0, var_chuva="chuva", anos_ref=None):
    """Anomalias do clima em relação à média de cada semana calculada SÓ com anos_ref (os anos de treino)."""
    vs = ["tmed", "ur", var_chuva]
    m = w[w.ano.isin(anos_ref)]
    med = m.groupby("sclim")[vs].mean().reindex(range(1, 53)).interpolate(limit_direction="both")
    cl = w[vs] - med.loc[w.sclim].values
    jan = [(1, 4), (5, 8), (9, 12), (13, 20)]
    out = {}
    for v in vs:
        for a, b in jan:
            a = max(a, h)
            if a <= b:
                out[f"{v}_{a}_{b}"] = cl[v].rolling(b - a + 1).mean().shift(a)
    return pd.DataFrame(out)


def media_sazonal(y, sem):
    g = pd.Series(y).groupby(np.asarray(sem)).mean().reindex(range(1, 53)).interpolate(limit_direction="both").values
    return (np.roll(g, 1) + g + np.roll(g, -1)) / 3


def ridge(X, y, a):
    mu, sd = X.mean(0), X.std(0)
    Z = (X - mu) / sd
    c = np.linalg.solve(Z.T @ Z + a * np.eye(Z.shape[1]), Z.T @ (y - y.mean()))
    return lambda N: y.mean() + (N - mu) / sd @ c


ALFAS = [1, 30, 300, 3000]


def prever(w, treino_de, teste, h, var_chuva="chuva", clima=True, y_visto=None):
    """h=0: sem casos recentes (temporada, com o clima observado). h>0: usa a anomalia de h semanas antes.

    Nada do ano de teste entra no ajuste: a climatologia sai só do treino, e saem do treino as linhas
    cuja semana de origem (h antes) cai no ano de teste. y_visto: o que se veria na data (atraso), só no teste.
    """
    P = preditores(w, h, var_chuva, treino_de) if clima else pd.DataFrame(index=w.index)
    d = w[["y", "ano", "sem"]].join(P)
    if h:
        d = d.assign(yl=w.y.shift(h), sl=w["sem"].shift(h), al=w.ano.shift(h), yv=(w.y if y_visto is None else y_visto).shift(h))
    d = d.dropna()
    te, tr = d[d.ano == teste], d[d.ano.isin(treino_de)]
    if h:
        tr = tr[tr.al != teste]
    assert teste not in set(tr.ano)
    saz = media_sazonal(tr.y.values, tr["sem"].values)
    f = lambda q, s="sem": saz[q[s].astype(int).values - 1]
    ref = f(te)
    alvo = tr.y.values - f(tr)
    ptr, pte, phi, cl = np.zeros(len(tr)), np.zeros(len(te)), 0.0, np.zeros(len(te))
    if h:
        a_tr, a_te = tr.yl.values - f(tr, "sl"), te.yv.values - f(te, "sl")
        phi = (a_tr @ alvo) / (a_tr @ a_tr)
        ptr, pte = phi * a_tr, phi * a_te
    if clima:
        Xt, r = tr[P.columns].values, alvo - ptr
        anos = tr.ano.values
        erros = []
        for a in ALFAS:       # penalidade escolhida só dentro do treino, por ano
            e = 0
            for k in np.unique(anos):
                m = anos != k
                e += ((ridge(Xt[m], r[m], a)(Xt[~m]) - r[~m]) ** 2).sum()
            erros.append(e)
        cl = ridge(Xt, r, ALFAS[int(np.argmin(erros))])(te[P.columns].values)
    return pd.DataFrame({"ano": teste, "obs": te.y, "sazonal": ref, "sazonal_clima": ref + pte + cl, "persistencia": ref + pte})


def avaliar(p, a, b, n=4000):
    ea, eb = (p[a] - p.obs) ** 2, (p[b] - p.obs) ** 2
    g = pd.DataFrame({"ano": p.ano, "a": ea, "b": eb}).groupby("ano").agg(["sum", "count"])
    A, B, N = g["a"]["sum"].values, g["b"]["sum"].values, g["a"]["count"].values
    ix = RNG.integers(0, len(A), (n, len(A)))
    sk = 1 - np.sqrt(A[ix].sum(1) / B[ix].sum(1))
    return {"rmse_modelo": float(np.sqrt(A.sum() / N.sum())), "rmse_referencia": float(np.sqrt(B.sum() / N.sum())),
            "ganho_pct": float(100 * (1 - np.sqrt(A.sum() / B.sum()))), "ganho_ic95": (100 * np.percentile(sk, [2.5, 97.5])).tolist(),
            "anos_melhores": f"{int((A < B).sum())} de {len(A)}"}


def loo(w, h, anos=ANOS, **k):
    return pd.concat([prever(w, [a for a in anos if a != t], t, h, **k) for t in anos])


def passado(w, h, **k):
    return pd.concat([prever(w, [a for a in ANOS if a < t], t, h, **k) for t in range(2017, 2026)])


def atraso(w, info):
    """Quanto sobra do ganho de 4 semanas quando os casos recentes ainda não foram digitados."""
    out = {"dado consolidado (teto)": avaliar(loo(w, 4, clima=False), "persistencia", "sazonal")}
    for d in (1, 2, 3, 4):       # usa só casos de d semanas atrás: a distância até o alvo passa a ser 4 + d
        out[f"espera {d} sem"] = avaliar(loo(w, 4 + d, clima=False), "persistencia", "sazonal")
    for dp in (0.25, 0.35, 0.45):     # estimativa do InfoDengue com erro lognormal; dp das faixas das SE 48 a 50 de 2026
        ps = [loo(w, 4, clima=False, y_visto=w.y + RNG.normal(0, dp, len(w))) for _ in range(20)]
        out[f"estimativa com erro dp {dp}"] = {"ganho_pct": float(np.mean([avaliar(p, "persistencia", "sazonal", 1)["ganho_pct"] for p in ps]))}
    for c in (0.35, 0.50, 0.72):      # contagem crua, sem corrigir: fração digitada nas SE 49, 48 e 47 de 2026
        out[f"contagem crua com {100 * c:.0f}% digitado"] = {"ganho_pct": avaliar(loo(w, 4, clima=False, y_visto=np.log1p(c * np.expm1(w.y))), "persistencia", "sazonal", 1)["ganho_pct"]}
    # espera E digitação parcial juntas, com a curva do retrato de 29/12/2026 (SE 50 é a última publicada; SE 51, a última encerrada)
    d = info[info.ano == 2026].set_index("sem_")
    for ultima in (50, 51):
        for k in range(ultima - 50, 5):
            s = d.loc[ultima - k]
            c, dp = s.casos / s.casos_est, np.log(s.casos_est_max / s.casos_est_min) / 3.92
            v = avaliar(loo(w, 4 + k, clima=False, y_visto=np.log1p(c * np.expm1(w.y))), "persistencia", "sazonal")
            est = [avaliar(loo(w, 4 + k, clima=False, y_visto=w.y + RNG.normal(0, dp, len(w))), "persistencia", "sazonal", 1)["ganho_pct"] for _ in range(20)]
            out[f"espera {k} sem desde a SE {ultima}, digitação parcial"] = {"pct_digitado": 100 * c, "contagem_crua": v["ganho_pct"], "contagem_crua_ic95": v["ganho_ic95"],
                                                                            "dp_estimativa": dp, "estimativa_com_erro": float(np.mean(est))}
    return out


def _tarefa(a):
    f, w, h, k = a
    return globals()[f](w, h, **k)


def validacao(w, info):
    sem_covid = [a for a in ANOS if a not in (2020, 2021)]
    tar = {("deixa_um_ano_fora", h): ("loo", w, h, {}) for h in (0, 4, 8, 12)}
    tar |= {("so_passado", h): ("passado", w, h, {}) for h in (0, 4, 8, 12)}
    tar |= {("chuva ERA5", 0): ("loo", w, 0, {"var_chuva": "chuva_era5"}), ("sem 2020-2021", 0): ("loo", w, 0, {"anos": sem_covid})}
    with ProcessPoolExecutor(4) as ex:
        res = dict(zip(tar, ex.map(_tarefa, tar.values())))
    out = {}
    for (nome, h), p in res.items():
        if nome in ("chuva ERA5", "sem 2020-2021"):
            out[f"sensibilidade|temporada|{nome}"] = avaliar(p, "sazonal_clima", "sazonal")
        elif h == 0:
            out[f"{nome}|temporada|sazonal+clima vs sazonal"] = avaliar(p, "sazonal_clima", "sazonal")
        else:
            out[f"{nome}|{h}sem|persistencia vs sazonal"] = avaliar(p, "persistencia", "sazonal")
            out[f"{nome}|{h}sem|persistencia+clima vs persistencia"] = avaliar(p, "sazonal_clima", "persistencia")
    R["validacao"] = out
    R["ganho_4sem_com_atraso"] = atraso(w, info)


# ---------- escala anual e cenários ----------
def anual(info, e):
    tot = info[info.sem_ <= 52].groupby("ano").casos.sum().loc[2010:2025]
    y = np.log(tot)
    res = {}
    for nome, x in {"quadra_mm": e.quadra_mm, "oni_djf": e.oni_djf, "total_ano_anterior": np.log(tot).shift(1)}.items():
        d = pd.concat([y.rename("y"), x.rename("x")], axis=1).dropna()
        er, e0 = [], []
        for a in d.index:
            t = d.drop(a)
            b = np.polyfit(t.x, t.y, 1)
            er.append((np.polyval(b, d.x[a]) - d.y[a]) ** 2); e0.append((t.y.mean() - d.y[a]) ** 2)
        res[nome] = {"n": len(d), "spearman": float(spearman(d.y, d.x)), "ganho_loo_pct": float(100 * (1 - np.sqrt(sum(er) / sum(e0))))}
    cls = e.classe.reindex(tot.index)
    fx = {c: {"anos": [int(a) for a in tot.index[cls == c]], "min": int(tot[cls == c].min()), "mediana": float(tot[cls == c].median()), "max": int(tot[cls == c].max())} for c in ("seca", "normal", "chuvosa")}
    R["anual"] = {"preditores": res, "notificados_por_classe_de_quadra": fx,
                  "faixa_historica_2010_2025": dict(zip(["min", "p10", "p25", "mediana", "p75", "p90", "max"], np.percentile(tot, [0, 10, 25, 50, 75, 90, 100]).tolist()))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", type=Path, default=Path(__file__).resolve().parents[3] / "data/sprint3/d_dengue")
    base = ap.parse_args().base
    D = base / "raw/derivado"
    le = lambda n: pd.read_csv(D / n).rename(columns={"sem": "sem_"})
    info, chi, zik = (le(f"infodengue_{d}.csv") for d in ("dengue", "chikungunya", "zika"))
    for x in (info, chi, zik):
        x["data"] = pd.to_datetime(x.data)
    sd, sc = le("simda_dengue.csv"), le("simda_chikungunya.csv")
    ch = pd.read_csv(D / "chuva_postos.csv", index_col=0, parse_dates=True)
    gh = pd.read_csv(D / "chuva_ghcn.csv", index_col=0, parse_dates=True).mm
    era = pd.read_csv(D / "era5.csv", index_col=0, parse_dates=True)
    oni = pd.read_csv(D / "oni.csv")
    t = situacao(info, sd, chi, sc, zik)
    cal = calendario(info, sd)
    e = chuva(ch, gh, era, oni)
    w = base_semanal(info, ch, era)
    assoc, _ = associacao(w)
    R["associacao_sensibilidade"] = {"chuva_era5": associacao(w, "chuva_era5", guarda=False)[1],
                                     "sem_2020_2021": associacao(w, excluir=(2020, 2021), guarda=False)[1]}
    validacao(w, info)
    anual(info, e)
    dg = pd.read_csv(D / "diagrama_2026.csv").dropna()
    R["diagrama_sms_2026"] = {"semanas_com_dado": len(dg), "semanas_acima_do_limite": int((dg.incidencia > dg.limite).sum()),
                              "limite_maximo": dg.loc[dg.limite.idxmax(), ["sem", "limite"]].to_dict(), "semanas_acima_da_media": dg["sem"][dg.incidencia > dg.media].astype(int).tolist(),
                              "pico": dg.loc[dg.incidencia.idxmax()].to_dict()}
    s = pd.read_csv(D / "sorotipos_2026.csv").iloc[0]
    R["sorotipos_2026"] = {**s.to_dict(), "pct_denv3": 100 * s["DENV-3"] / s["total"], "pct_denv2": 100 * s["DENV-2"] / s["total"]}
    # Ceará: Tabela 1 da Nota Informativa 15/2026 (lida na imagem do PDF). População de Fortaleza: FACT-001.
    f49, pop = R["situacao"]["provaveis_fortaleza_SE1_49_2026"], _p.POP
    R["ceara"] = {"provaveis_2026_SE1_49": 19962, "provaveis_2025_SE1_49": 5310, "incidencia_2026": 215.4, "SE27_49_2026": 10984, "SE27_49_2025": 1835,
                  "fortaleza_pct_dos_casos": 100 * f49 / 19962, "fortaleza_pct_da_populacao": 100 * pop / (19962 / 215.4e-5),
                  "fortaleza_incidencia": 1e5 * f49 / pop}
    t.to_csv(base / "arboviroses_por_ano.csv", float_format="%.0f")
    cal.to_csv(base / "calendario_por_ano.csv", index=False)
    e.round({c: 2 if c.startswith("oni") else 1 for c in e.select_dtypes("number")}).to_csv(base / "quadra_chuvosa_por_ano.csv", index_label="ano")
    assoc.round(3).to_csv(base / "associacao_por_defasagem.csv", index=False)
    lim = lambda o: ({str(k): lim(v) for k, v in o.items()} if isinstance(o, dict) else [lim(v) for v in o] if isinstance(o, (list, tuple))
                     else round(float(o), 3) if isinstance(o, (float, np.floating)) else int(o) if isinstance(o, np.integer) else o)
    (base / "resultados.json").write_text(json.dumps(lim(R), ensure_ascii=False, indent=1), "utf-8")
    print("ok: resultados.json")


if __name__ == "__main__":
    main()

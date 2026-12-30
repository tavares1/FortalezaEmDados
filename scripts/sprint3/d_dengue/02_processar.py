# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy==2.2.6", "pandas==2.3.3"]
# ///
"""Lê os brutos da coleta atual e monta séries semanais e diárias limpas.

Saída em raw/derivado/ (fora do git: as fontes SMS, Funceme e InfoDengue não têm
licença confirmada e a série completa equivaleria a redistribuir).
Uso: uv run 02_processar.py [--base PASTA_DA_FRENTE]
"""
import argparse, gzip, hashlib, html, io, json, re, zipfile
from pathlib import Path
import numpy as np, pandas as pd

POSTOS = {"47": "FUNCEME", "363": "PICI", "311": "AGUA FRIA", "362": "CASTELAO", "364": "MESSEJANA"}
ANOS_DENGUE = range(2007, 2027)
POP = 2582360            # população de Fortaleza, FACT-001


# quadras após El Niño forte: pico do ONI de 1,5 ou mais, a mesma lista de 9 episódios da frente S3-B
FORTES = [1958, 1966, 1973, 1983, 1992, 1998, 2010, 2016, 2024]
DESTOANTES = {(2010, "MESSEJANA")}     # divergência real no arquivo da Funceme: 345 mm contra 725 mm nos outros postos


class ErroDados(Exception):
    pass


def exigir(cond, msg):
    if not cond:
        raise ErroDados(msg)


def conferir_manifesto(base):
    m = json.loads((base / "manifesto_fontes.json").read_text("utf-8"))
    run = m["coleta_atual"]
    itens = {i["arquivo"]: i for i in m["fontes"] if i["coleta"] == run}
    for n, i in itens.items():
        p = base / "raw" / run / n
        exigir(p.exists(), f"arquivo ausente: {n}")
        exigir(hashlib.sha256(p.read_bytes()).hexdigest() == i.get("sha256"), f"hash diferente do manifesto: {n}")
    return base / "raw" / run


def infodengue(pasta, d):
    df = pd.read_csv(pasta / f"infodengue_{d}.csv")
    col = ["data_iniSE", "SE", "casos", "casos_est", "casos_est_min", "casos_est_max", "casprov", "p_rt1", "Rt",
           "nivel", "municipio_nome", "pop"]
    exigir(not set(col) - set(df.columns), f"{d}: faltam colunas {set(col) - set(df.columns)}")
    exigir(set(df.municipio_nome) == {"Fortaleza"}, f"{d}: município errado")
    df = df[col].assign(data=pd.to_datetime(df.data_iniSE)).sort_values("data").reset_index(drop=True)
    exigir((df.data.dt.dayofweek == 6).all(), f"{d}: semana não começa no domingo")
    exigir(df.SE.is_unique and (df.data.diff().dropna().dt.days == 7).all(), f"{d}: semanas faltando ou repetidas")
    df["ano"], df["sem"] = df.SE // 100, df.SE % 100
    # a quarta-feira da semana define o ano epidemiológico
    exigir(((df.data + pd.Timedelta(days=3)).dt.year == df.ano).all(), f"{d}: SE e data não combinam")
    exigir((df.casos >= 0).all(), f"{d}: casos negativos")
    exigir((df.casos_est + 0.5 >= df.casos_est_min).all() and (df.casos_est <= df.casos_est_max + 0.5).all(), f"{d}: intervalo incoerente")
    if d == "dengue":
        exigir(df.ano.min() == 2010 and df.ano.max() == 2026, "dengue: período inesperado")
        exigir((df.casprov.fillna(0) <= df.casos).all(), "dengue: prováveis acima de notificados")
        n = df[df.ano == 2026].set_index("sem").nivel
        exigir((n.loc[[21, 22, 23]] == 3).all(), "dengue: semanas 21 a 23 de 2026 sem o nível laranja já auditado")
    fim = df.tail(3)
    exigir(d == "zika" or (fim.casos_est > 1.05 * fim.casos).all(), f"{d}: o estimado das 3 últimas semanas não corrige o atraso")
    return df


def tabela(txt, k=0):
    tb = re.findall(r"(?is)<table.*?</table>", txt)
    exigir(len(tb) > k, "tabela HTML ausente")
    out = []
    for r in re.split(r"(?i)<tr", tb[k]):
        c = [re.sub(r"\s+", " ", html.unescape(re.sub("<[^>]+>", "", x))).strip()
             for x in re.findall(r"(?is)<t[hd][^>]*>(.*?)</t[hd]>", r)]
        if c:
            out.append(c)
    return out


def simda(pasta, d, anos):
    linhas = []
    for a in anos:
        t = (pasta / f"simda_{d}_semana_{a}.html").read_text("utf-8", errors="replace")
        exigir(re.findall(r'<option value="(20\d\d)" selected', t) == [str(a)], f"SIMDA {d} {a}: ano da página difere")
        tb = tabela(t)
        exigir([x.lower() for x in tb[0]] == ["semana", "notificados", "confirmado clinico", "confirmado laboratorio"],
               f"SIMDA {d} {a}: cabeçalho mudou: {tb[0]}")
        for r in tb[1:]:
            if len(r) == 4 and r[0].isdigit():
                linhas.append([a] + [int(re.sub(r"[.,]", "", x) or 0) for x in r])
    df = pd.DataFrame(linhas, columns=["ano", "sem", "notificados", "conf_clinico", "conf_lab"])
    df["confirmados"] = df.conf_clinico + df.conf_lab
    exigir(not df.duplicated(["ano", "sem"]).any(), f"SIMDA {d}: semanas repetidas")
    n = df.groupby("ano")["sem"].nunique()
    exigir((n.loc[: 2025] == 52).all(), f"SIMDA {d}: ano fechado sem 52 semanas")
    exigir((df.confirmados <= df.notificados).mean() > 0.99, f"SIMDA {d}: confirmados acima de notificados")
    return df


def sms_extras(pasta):
    """Diagrama de controle (incidência de confirmados por 100 mil) e amostras com sorotipo em 2026."""
    t = (pasta / "simda_dengue_diagrama.html").read_text("utf-8", errors="replace")
    exigir("Diagrama de controle 2026" in t, "diagrama: ano mudou")
    tb = tabela(t, 1)
    exigir(tb[0][0] == "Semana" and tb[0][2] == "Limite" and len(tb[0]) == 4, "diagrama: cabeçalho mudou")
    d = pd.DataFrame([[float(x) if x else np.nan for x in r] for r in tb[1:]], columns=["sem", "media", "limite", "incidencia"])
    exigir(len(d) == 52 and (d.limite > d.media).all(), "diagrama: tabela incompleta ou colunas trocadas")
    exigir("Dados confirmados + prováveis" in t, "diagrama: a definição de caso mudou")
    t = (pasta / "simda_dengue_sorotipo_2026.html").read_text("utf-8", errors="replace")
    exigir("FORTALEZA, 2026" in t, "sorotipo: ano mudou")
    tb = tabela(t)
    exigir(tb[1] == ["DENV 1", "DENV 2", "DENV 3", "DENV 4", "TOTAL"] and tb[-1][0] == "TOTAL", "sorotipo: cabeçalho mudou")
    s = [int(x.split()[0]) for x in tb[-1][1:]]
    exigir(sum(s[:4]) == s[4], "sorotipo: soma não fecha")
    bairros = [[int(x.split()[0]) for x in r[1:]] for r in tb[2:-1] if len(r) == 6]
    exigir(np.array(bairros).sum(axis=0).tolist() == s, "sorotipo: soma dos bairros difere do total")
    # contagens já auditadas em 29/12/2026: em nova coleta podem crescer, não encolher
    exigir(all(x >= 0.9 * m for x, m in zip(s, (7, 271, 19, 1))) and s[1] > s[2] > s[0], f"sorotipo: contagens abaixo das já auditadas ou fora de ordem: {s}")
    return d, pd.DataFrame([s], columns=["DENV-1", "DENV-2", "DENV-3", "DENV-4", "total"])


def conferir_diagrama(d, sim, info):
    """Refaz a incidência do diagrama. A página usa confirmados + prováveis: nas semanas já encerradas
    isso é quase só confirmado (SIMDA); nas recentes, compara com os prováveis do InfoDengue."""
    j = d.merge(sim[sim.ano == 2026], on="sem").merge(info[info.ano == 2026][["sem", "casprov"]], on="sem").dropna(subset=["incidencia"])
    exigir(len(j) >= 45, f"diagrama: só {len(j)} semanas de 2026 com dado")
    conf, prov = 1e5 * j.confirmados / POP, 1e5 * j.casprov / POP
    v = j["sem"] <= 38
    dif = (j.incidencia - conf)[v].abs().max()
    exigir(dif <= 0.6, f"diagrama não bate com os confirmados do SIMDA (diferença de {dif:.1f} por 100 mil)")
    razao = j.incidencia[v].sum() / conf[v].sum()
    exigir(abs(razao - 1) < 0.05, f"diagrama e SIMDA somam diferente até a SE 38 (razão {razao:.2f})")
    exigir((j.incidencia >= conf - 0.6).all(), "diagrama abaixo dos confirmados do SIMDA")
    razao = j.incidencia[~v].sum() / prov[~v].sum()
    exigir(0.7 < razao < 1.3, f"diagrama e prováveis do InfoDengue divergem nas semanas recentes (razão {razao:.2f})")


def conciliar(info, sim):
    """Cruza notificados InfoDengue x SIMDA por semana: pega troca de arquivo, deslocamento ou inflação de um ano."""
    j = info.merge(sim, on=["ano", "sem"])
    a = j[(j.ano == 2026) & (j["sem"] <= 42)]     # semanas de 2026 já consolidadas nas duas fontes
    exigir(len(a) == 42, "2026: faltam semanas até a SE 42")
    rz = a.casos.sum() / a.notificados.sum()
    exigir(0.93 < rz < 1.07, f"2026: InfoDengue e SIMDA não concordam até a SE 42 (razão {rz:.2f})")
    r26 = np.corrcoef(a.casos, a.notificados)[0, 1]
    exigir(r26 > 0.98, f"2026: semanas não concordam (r={r26:.3f})")
    exigir((a.casos_est / a.casos).between(0.98, 1.05).all(), "2026: estimado longe do registrado em semana já consolidada")
    j = j[j.ano <= 2025]
    r = np.corrcoef(np.log1p(j.casos), np.log1p(j.notificados))[0, 1]
    razao = j.groupby("ano")[["casos", "notificados"]].sum()
    razao = razao.casos / razao.notificados
    exigir(r > 0.95, f"InfoDengue e SIMDA não concordam (r={r:.3f})")
    # de 2011 em diante a razão real vai de 0,98 a 1,06; só 2010 destoa (1,36), sem explicação localizada
    fora = razao[~razao.between(0.9, 1.1) & (razao.index != 2010)]
    exigir(fora.empty and 1.2 < razao[2010] < 1.5, f"razão InfoDengue/SIMDA fora da faixa: {razao.round(2).to_dict()}")
    return float(r), razao


def conferir_chik(sc):
    """Chikungunya confirmada: SIMDA contra o texto do Plano de Contingência 2026 da SMS."""
    tot = sc.groupby("ano").confirmados.sum()
    for a, v in {2016: 17810, 2017: 61827, 2022: 20498}.items():
        exigir(abs(tot[a] / v - 1) < 0.01, f"chikungunya {a}: SIMDA {tot[a]} x Plano SMS {v}")


def funceme(pasta):
    z = zipfile.ZipFile(pasta / "funceme_postos.zip")
    series = {}
    for cod, nome in POSTOS.items():
        df = pd.read_csv(io.BytesIO(z.read(f"{cod}.txt")), sep=";", encoding="latin1")
        dias = [f"Dia{i}" for i in range(1, 32)]
        exigir(not {"Municipios", "Postos", "Anos", "Meses", "Total", *dias} - set(df.columns), f"posto {cod}: colunas mudaram")
        exigir(set(df.Municipios) == {"Fortaleza"}, f"posto {cod}: não é de Fortaleza")
        exigir(nome.split()[0] in df.Postos.iloc[0].upper(), f"posto {cod}: nome inesperado {df.Postos.iloc[0]}")
        # total mensal publicado x soma dos dias: pega erro de unidade ou de coluna
        soma = df[dias].where(df[dias] < 800).sum(axis=1)
        exigir(((soma - df.Total).abs() < 1).mean() > 0.95, f"posto {cod}: total mensal não bate com a soma dos dias")
        lg = df.melt(["Anos", "Meses"], dias, "d", "mm")
        lg["data"] = pd.to_datetime(dict(year=lg.Anos, month=lg.Meses, day=lg.d.str[3:].astype(int)), errors="coerce")
        lg = lg.dropna(subset=["data"])
        exigir(not lg.duplicated("data").any(), f"posto {cod}: dia repetido")
        s = lg.set_index("data").mm.sort_index()
        s = s.where(s < 800)  # 999 = falha; 888 = dia inexistente
        exigir(s.max() < 400 and s.min() >= 0, f"posto {cod}: chuva diária impossível ({s.max()})")
        series[nome] = s
    ch = pd.DataFrame(series).loc["1974-01-01":"2026-12-26"]
    q = ch["PICI"][ch.index.month.isin([2, 3, 4, 5]) & (ch.index.year >= 1991) & (ch.index.year <= 2020)]
    media = q.groupby(q.index.year).sum().mean()
    exigir(700 < media < 1500, f"quadra média do Pici fora do plausível: {media:.0f} mm (unidade?)")
    # cada posto contra a média dos outros, por quadra: pega erro em um só ano
    w = ch[ch.index.month.isin([2, 3, 4, 5]) & (ch.index.year >= 2010)]
    w = w.groupby(w.index.year).sum().where(w.groupby(w.index.year).count() >= 115)
    for c in w:
        rz = (w[c] / w.drop(columns=c).mean(axis=1)).dropna()
        fora = {int(a): round(float(v), 2) for a, v in rz.items() if not 0.6 < v < 1.7 and (int(a), c) not in DESTOANTES}
        exigir(not fora, f"posto {c} destoa dos outros na quadra: {fora}")
    return ch


def ghcn(pasta):
    df = pd.read_csv(io.BytesIO(gzip.decompress((pasta / "ghcn_BR028724960.csv.gz").read_bytes())), header=None, usecols=[0, 1, 2, 3, 5],
                     names=["id", "data", "el", "v", "q"], dtype={"q": str})
    df = df[(df.el == "PRCP") & df.q.isna()]
    exigir(set(df.id) == {"BR028724960"}, "GHCN: estação errada")
    s = pd.Series(df.v.values / 10, index=pd.to_datetime(df.data.astype(str)))
    exigir(s.max() < 400, "GHCN: unidade errada")
    return s.sort_index()


def conferir_ghcn(gh, ch):
    """As duas redes se sobrepõem em 1974-1976: pega ano ou unidade trocados na estação antiga."""
    m = pd.concat([x.resample("MS").sum(min_count=25) for x in (gh, ch["FUNCEME"])], axis=1).loc["1974":"1976"].dropna()
    r = m.corr().iloc[0, 1]
    rz = m.iloc[:, 0].sum() / m.iloc[:, 1].sum()
    exigir(len(m) >= 30 and r > 0.9 and 0.7 < rz < 1.4, f"GHCN e Funceme não concordam em 1974-1976 (r={r:.2f}, razão {rz:.2f})")
    q = gh[gh.index.month.isin([2, 3, 4, 5])]
    q = q.groupby(q.index.year).sum()
    for a, v in {1958: 390.6, 1966: 748.6, 1973: 661.3}.items():     # quadras já auditadas, antes da Funceme
        exigir(abs(q[a] / v - 1) < 0.01, f"GHCN {a}: quadra de {q[a]:.0f} mm, auditada em {v} mm")
    return r


def era5(pasta):
    j = json.loads((pasta / "openmeteo_era5_fortaleza.json").read_text("utf-8"))
    u = j["daily_units"]
    exigir(u["precipitation_sum"] == "mm" and u["temperature_2m_mean"] == "°C" and u["relative_humidity_2m_mean"] == "%", "ERA5: unidade mudou")
    exigir(abs(j["latitude"] + 3.73) < 0.2 and abs(j["longitude"] + 38.52) < 0.2, "ERA5: ponto errado")
    df = pd.DataFrame(j["daily"]).assign(data=lambda x: pd.to_datetime(x.time)).set_index("data").drop(columns="time")
    exigir(df.index.is_unique and (df.index.to_series().diff().dropna().dt.days == 1).all(), "ERA5: dias faltando")
    exigir(df.temperature_2m_mean.dropna().between(20, 34).all(), "ERA5: temperatura fora do plausível para Fortaleza")
    exigir(df.relative_humidity_2m_mean.dropna().between(30, 100).all(), "ERA5: umidade fora do plausível")
    return df.rename(columns={"precipitation_sum": "chuva_era5", "temperature_2m_mean": "tmed", "temperature_2m_max": "tmax",
                              "temperature_2m_min": "tmin", "relative_humidity_2m_mean": "ur"})


def pico_oni(df):
    """Maior ONI de cada episódio (JJA a MAM), indexado pelo ano da quadra chuvosa seguinte."""
    ini = ["JJA", "JAS", "ASO", "SON", "OND", "NDJ"]
    d = df[df.SEAS.isin(ini + ["DJF", "JFM", "FMA", "MAM"])]
    return d.groupby(d.YR + d.SEAS.isin(ini)).ANOM.max()


def oni(pasta):
    df = pd.read_csv(pasta / "noaa_oni.txt", sep=r"\s+")
    exigir(list(df.columns) == ["SEAS", "YR", "TOTAL", "ANOM"], "ONI: colunas mudaram")
    exigir(df.ANOM.abs().max() < 4, "ONI: valor impossível")
    # total menos anomalia é a climatologia da estação do ano: varia menos de 0,6 °C entre décadas
    cl = (df.TOTAL - df.ANOM).groupby(df.SEAS)
    exigir((cl.max() - cl.min()).max() < 0.7, "ONI: anomalia não combina com o total (sinal ou valor trocado)")
    pico = pico_oni(df)
    fortes = [int(a) for a in pico.index[pico >= 1.5] if a <= 2026]
    exigir(fortes == FORTES, f"ONI: lista de El Niños fortes mudou: {fortes}")
    return df


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", type=Path, default=Path(__file__).resolve().parents[3] / "data/sprint3/d_dengue")
    base = ap.parse_args().base
    pasta = conferir_manifesto(base)
    out = base / "raw/derivado"
    out.mkdir(exist_ok=True)
    info = {d: infodengue(pasta, d) for d in ("dengue", "chikungunya", "zika")}
    sd, sc = simda(pasta, "dengue", ANOS_DENGUE), simda(pasta, "chikungunya", range(2016, 2027))
    conferir_chik(sc)
    r, razao = conciliar(info["dengue"], sd)
    ch, era, gh = funceme(pasta), era5(pasta), ghcn(pasta)
    r_gh = conferir_ghcn(gh, ch)
    # chuva observada x reanálise: pega série trocada ou deslocada
    mm = pd.concat([ch.mean(axis=1).rename("f"), era.chuva_era5], axis=1).loc["1998":"2025"].resample("MS").sum()
    r_ch = mm.corr().iloc[0, 1]
    exigir(r_ch > 0.8, f"chuva Funceme e ERA5 não concordam (r mensal={r_ch:.2f})")
    for d, x in info.items():
        x.to_csv(out / f"infodengue_{d}.csv", index=False)
    diag, soro = sms_extras(pasta)
    conferir_diagrama(diag, sd, info["dengue"])
    diag.to_csv(out / "diagrama_2026.csv", index=False)
    soro.to_csv(out / "sorotipos_2026.csv", index=False)
    sd.to_csv(out / "simda_dengue.csv", index=False)
    sc.to_csv(out / "simda_chikungunya.csv", index=False)
    ch.to_csv(out / "chuva_postos.csv")
    gh.rename("mm").to_csv(out / "chuva_ghcn.csv", index_label="data")
    era.to_csv(out / "era5.csv")
    oni(pasta).to_csv(out / "oni.csv", index=False)
    print(f"ok: {pasta.name}; r semanal InfoDengue x SIMDA={r:.3f}; r mensal Funceme x ERA5={r_ch:.2f}; r mensal GHCN x Funceme 1974-76={r_gh:.2f}")
    print("razão InfoDengue/SIMDA por ano:", razao.round(2).to_dict())


if __name__ == "__main__":
    main()

# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy==2.2.6", "pandas==2.3.3"]
# ///
"""Testes da frente S3-D: âncoras externas, recontagem, controle positivo do modelo e erros plantados.

Uso: uv run 04_testar.py            tudo, em paralelo
     uv run 04_testar.py --reais    só os testes sobre a base real (só leitura)
     uv run 04_testar.py --plantar  só os erros plantados, em cópias temporárias fora do repositório
"""
import argparse, gzip, hashlib, importlib.util, io, json, re, shutil, sys, tempfile, time, zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd

AQUI = Path(__file__).resolve().parent
BASE = AQUI.parents[2] / "data/sprint3/d_dengue"


def mod(n):
    s = importlib.util.spec_from_file_location(n[3:], AQUI / f"{n}.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def checar(base):
    """Relê os brutos e compara com âncoras de outra fonte. Levanta exceção se algo não bate."""
    p = mod("02_processar")
    pasta = p.conferir_manifesto(base)
    info = {d: p.infodengue(pasta, d) for d in ("dengue", "chikungunya", "zika")}
    sd = p.simda(pasta, "dengue", p.ANOS_DENGUE)
    p.conferir_chik(p.simda(pasta, "chikungunya", range(2016, 2027)))
    p.conciliar(info["dengue"], sd)
    diag, _ = p.sms_extras(pasta)
    p.conferir_diagrama(diag, sd, info["dengue"])
    ch, era, oni = p.funceme(pasta), p.era5(pasta), p.oni(pasta)
    p.conferir_ghcn(p.ghcn(pasta), ch)
    # confirmados por ano no Plano de Contingência 2026 da SMS (PDF, texto lido à parte)
    plano = {2008: 31553, 2011: 34507, 2012: 39052, 2019: 3930, 2022: 17701, 2023: 4942}
    tot = sd.groupby("ano").confirmados.sum()
    for a, v in plano.items():
        p.exigir(abs(tot[a] / v - 1) < 0.01, f"confirmados {a}: SIMDA {tot[a]} x Plano SMS {v}")
    djf = oni[oni.SEAS == "DJF"].set_index("YR").ANOM
    p.exigir(djf[1998] > 2 and djf[2016] > 2 and djf[2024] > 1.5 and djf[2011] < -1, "ONI: anos conhecidos não batem")
    # ERA5: em Fortaleza o fim do ano é mais quente que o meio do ano, e a quadra concentra a chuva
    m = era.loc["1991":"2020"].groupby(era.loc["1991":"2020"].index.month).mean()
    p.exigir(m.tmed[12] > m.tmed[7] and m.chuva_era5[[3, 4]].mean() > 5 * m.chuva_era5[[9, 10, 11]].mean(), "ERA5: ciclo anual trocado")
    c = ch.loc["1991":"2020"].mean(axis=1)
    c = c.groupby(c.index.month).mean()
    p.exigir(c[[2, 3, 4, 5]].sum() > 0.6 * c.sum(), "Funceme: quadra não concentra a chuva")
    mm = pd.concat([ch.mean(axis=1), era.chuva_era5], axis=1).loc["1998":"2025"].resample("MS").sum()
    p.exigir(mm.corr().iloc[0, 1] > 0.8, "Funceme e ERA5 não concordam")
    return info["dengue"], sd, ch, era


def base_w():
    info, sd, ch, era = checar(BASE)
    a = mod("03_analisar")
    return a, a.base_semanal(info.rename(columns={"sem": "sem_"}), ch, era), info, sd


def t_recontagem():
    a, w, info, sd = base_w()
    ano = pd.read_csv(BASE / "arboviroses_por_ano.csv").set_index("ano")
    assert ano.notificados_infodengue[2026] == info[info.ano == 2026].casos.sum()
    assert ano.confirmados_sms[2026] == sd[sd.ano == 2026].confirmados.sum() == 1608, "difere do consolidado do SIMDA"
    # quadra de 2024 no Pici somada por outro caminho, na coleta atual do manifesto
    run = json.loads((BASE / "manifesto_fontes.json").read_text("utf-8"))["coleta_atual"]
    z = zipfile.ZipFile(BASE / "raw" / run / "funceme_postos.zip")
    t = sum(float(l.split(";")[6]) for l in z.read("363.txt").decode("latin1").splitlines()[1:] if l.split(";")[4] == "2024" and l.split(";")[5] in "2345")
    q = pd.read_csv(BASE / "quadra_chuvosa_por_ano.csv").set_index("ano")
    assert abs(q.pici_mm[2024] - t) < 1, (q.pici_mm[2024], t)
    c = json.loads((BASE / "resultados.json").read_text("utf-8"))["chuva"]
    p = c["sensibilidade_el_nino_forte"][0]
    assert (p["secas"], p["eventos"]) == (7, 9) and sum(e["classe"] == "seca" for e in c["el_nino_forte"]) == 7
    return f"PASSOU leitura, conciliação, âncoras externas e recontagem (coleta {run})"


def _vaza(a, w):
    """True se mexer no ano de teste (ou no futuro) muda o que o modelo aprende."""
    rng = np.random.default_rng(1)
    for h in (4, 8, 12):       # casos do ano de teste trocados: referência sazonal e ajuste não podem mudar
        x = w.assign(y=w.y.where(w.ano != 2015, w.y + rng.normal(3, 1, len(w))))
        ano = [k for k in a.ANOS if k != 2015]
        visto = w.y            # o dado visto na data é o mesmo nos dois casos: só o ajuste poderia mudar
        p, q = (a.prever(k, ano, 2015, h, y_visto=visto) for k in (w, x))
        if not np.allclose(p[["sazonal", "persistencia", "sazonal_clima"]], q[["sazonal", "persistencia", "sazonal_clima"]]):
            return True
    f = w.ano > 2018           # clima do futuro trocado: a previsão feita só com o passado não pode mudar
    x = w.assign(**{v: w[v].where(~f, w[v] + 5) for v in ("tmed", "ur", "chuva")})
    p, q = (a.prever(k, list(range(2010, 2018)), 2018, 0) for k in (w, x))
    return not np.allclose(p.sazonal_clima, q.sazonal_clima)


def t_vazamento():
    a, w, *_ = base_w()
    assert not _vaza(a, w), "há vazamento do ano de teste"
    # os dois vazamentos da versão auditada, recolocados: o teste tem de acusar cada um
    orig = a.preditores
    a.preditores = lambda w, h, v, anos: orig(w, h, v, [*a.ANOS, 2026])
    assert _vaza(a, w), "o teste não viu a climatologia com o futuro"
    a.preditores = orig
    fonte = (AQUI / "03_analisar.py").read_text("utf-8")
    alvo = "tr = tr[tr.al != teste]"
    assert fonte.count(alvo) == 1
    m = {"__name__": "x", "__file__": str(AQUI / "03_analisar.py")}
    exec(compile(fonte.replace(alvo, "pass"), "vazado", "exec"), m)
    assert _vaza(type("M", (), {"ANOS": m["ANOS"], "prever": staticmethod(m["prever"])}), w), "o teste não viu as linhas de fronteira"
    return "PASSOU sem vazamento; os 2 vazamentos antigos, recolocados, são detectados"


def t_controle(ef):
    """Controle positivo: se o clima mandasse na dengue com esta força, o método veria?"""
    a, w, *_ = base_w()
    z = w.tmed - w.groupby("sclim").tmed.transform("mean")
    z = (z / z.std()).rolling(4).mean().shift(5).fillna(0)
    x = w.assign(y=w.y + ef * z)
    _, s = a.associacao(x, n_perm=200, guarda=False)
    v = a.avaliar(a.loo(x, 0), "sazonal_clima", "sazonal")
    achou = any(i["variavel"] == "tmed" for i in s["acima_do_limiar"])
    if ef == 0.8:
        assert achou and v["ganho_ic95"][0] > 0, "o método não vê nem um efeito forte"
    return f"PASSOU controle positivo, {100 * (np.exp(ef) - 1):+.0f}% por dp: associação detectada={achou}; ganho={v['ganho_pct']:.1f}% IC95 {np.round(v['ganho_ic95'], 1)}"


def t_repeticao():
    """Refaz 02 e 03 em cópia temporária e compara com o que está na pasta."""
    import subprocess
    with tempfile.TemporaryDirectory(prefix="s3d_") as t:
        b = Path(t)
        _copia(b, ())
        for s in ("02_processar.py", "03_analisar.py"):
            subprocess.run([sys.executable, str(AQUI / s), "--base", t], check=True, capture_output=True)
        nomes = ["resultados.json", "arboviroses_por_ano.csv", "calendario_por_ano.csv", "quadra_chuvosa_por_ano.csv", "associacao_por_defasagem.csv"]
        dif = [n for n in nomes if (b / n).read_bytes() != (BASE / n).read_bytes()]
        assert not dif, f"não se repetem: {dif}"
    return f"PASSOU repetição: {len(nomes)} arquivos idênticos byte a byte"


# ---------- erros plantados ----------
def _zip(b, f):
    z, s = zipfile.ZipFile(io.BytesIO(b)), io.BytesIO()
    with zipfile.ZipFile(s, "w", zipfile.ZIP_DEFLATED) as o:
        for i in z.namelist():
            o.writestr(i, f(i, z.read(i)))
    return s.getvalue()


def _pol(b):     # mm gravados como polegadas em todos os campos, inclusive o total
    def f(i, x):
        if i not in ("363.txt",):
            return x
        ls = x.decode("latin1").splitlines()
        return "\n".join([ls[0]] + [";".join(c[:6] + [f"{float(v) / 25.4:.3f}" if float(v) < 800 or k == 0 else v for k, v in enumerate(c[6:])]) for c in (l.split(";") for l in ls[1:])]).encode("latin1")
    return _zip(b, f)


def _json(b, f):
    j = json.loads(b); f(j); return json.dumps(j).encode()


def _col(b, a, c):
    df = pd.read_csv(io.BytesIO(b)); df[[a, c]] = df[[c, a]].values
    return df.to_csv(index=False).encode()


def _diag(b, f):
    """Mexe só na coluna de incidência da tabela de 2026 (a segunda da página)."""
    t = b.decode("utf-8", "surrogateescape")
    tb = list(re.finditer(r"(?is)<table.*?</table>", t))[1]
    cel = []
    for r in re.finditer(r"(?is)<tr.*?(?=<tr|</table>)", tb[0]):
        c = list(re.finditer(r"(?is)(<td[^>]*>)(.*?)(</td>)", r[0]))
        if len(c) == 4:
            cel.append((r.start() + c[3].start(2), r.start() + c[3].end(2), c[3][2]))
    vals = [re.sub(r"[^\d.]", "", c[2]) for c in cel]
    novo = [str(f(v)) if v else v for v in vals] if f else vals[3:] + [""] * 3
    s = tb[0]
    for (i, j, _), v in reversed(list(zip(cel, novo))):
        s = s[:i] + v + s[j:]
    return (t[:tb.start()] + s + t[tb.end():]).encode("utf-8", "surrogateescape")


def _csv(b, f, c):
    df = pd.read_csv(io.BytesIO(b)); df[c] = f(df)
    return df.to_csv(index=False).encode()


def _est(b):
    df = pd.read_csv(io.BytesIO(b)); m = df.SE.between(202647, 202650)
    for c in ("casos_est", "casos_est_min", "casos_est_max"):
        df[c] = df[c].where(~m, df.casos)
    return df.to_csv(index=False).encode()


def _soro(b, so_total):
    """Troca as células de DENV-1 e DENV-3 nas linhas de dados (ou só na do total)."""
    def linha(m):
        c = list(re.finditer(r"(?is)<t[dh][^>]*>.*?</t[dh]>", m[0]))
        if len(c) != 6 or (so_total and "TOTAL" not in c[0][0]):
            return m[0]
        s = m[0]
        return s[:c[1].start()] + c[3][0] + s[c[1].end():c[3].start()] + c[1][0] + s[c[3].end():]
    return re.sub(r"(?is)<tr.*?(?=<tr|</table>)", linha, b.decode("utf-8", "surrogateescape")).encode("utf-8", "surrogateescape")


def _infla(b, ano=2026, x=1.5):
    df = pd.read_csv(io.BytesIO(b)); m = df.SE // 100 == ano
    for c in ("casos", "casos_est", "casos_est_min", "casos_est_max"):
        df[c] = df[c].astype(float).where(~m, (df[c] * x).round())
    return df.to_csv(index=False).encode()


def _oni(b, est, ano, f):
    return re.sub(rf"(?m)^(\s*{est}\s+{ano}\s+\S+\s+)(\S+)".encode(), lambda m: m[1] + f"{f(float(m[2])):.2f}".encode(), b)


def _metade(b):
    def f(i, x):
        if i != "362.txt":
            return x
        ls = [l.split(";") for l in x.decode("latin1").splitlines()]
        return "\n".join(";".join(c[:6] + [f"{float(v) / 2:.2f}" if float(v) < 800 or k == 0 else v for k, v in enumerate(c[6:])] if c[4] == "2024" else c) for c in ls).encode("latin1")
    return _zip(b, f)


def _desloca(b, n=26):
    df = pd.read_csv(io.BytesIO(b)); df["casos"] = df.casos.shift(n, fill_value=0); df["casprov"] = 0
    df["casos_est"] = df["casos_est_min"] = df["casos_est_max"] = df.casos
    return df.to_csv(index=False).encode()


def _f(d):
    d["temperature_2m_mean"] = [None if v is None else v * 1.8 + 32 for v in d["temperature_2m_mean"]]


def _sem6(d):
    for k in ("precipitation_sum", "temperature_2m_mean"):
        d[k] = d[k][182:] + d[k][:182]


ERROS = {
    "arquivo: chikungunya no lugar da dengue": ("infodengue_dengue.csv", lambda b, p: (p / "infodengue_chikungunya.csv").read_bytes()),
    "arquivo: posto 363 trocado por outro município": ("funceme_postos.zip", lambda b, p: _zip(b, lambda i, x: zipfile.ZipFile(io.BytesIO(b)).read("1.txt") if i == "363.txt" else x)),
    "coluna: casos trocados por prováveis": ("infodengue_dengue.csv", lambda b, p: _col(b, "casos", "casprov")),
    "coluna: notificados e confirmados trocados no SIMDA 2012": ("simda_dengue_semana_2012.html", lambda b, p: re.sub(rb"(<td>\d+</td>\s*)(<td>[\d.,]+</td>)(\s*)(<td>[\d.,]+</td>)", rb"\1\4\3\2", b)),
    "unidade: chuva do Pici em polegadas": ("funceme_postos.zip", lambda b, p: _pol(b)),
    "unidade: temperatura em Fahrenheit": ("openmeteo_era5_fortaleza.json", lambda b, p: _json(b, lambda j: _f(j["daily"]))),
    "período: página SIMDA de 2021 no lugar de 2022": ("simda_dengue_semana_2022.html", lambda b, p: (p / "simda_dengue_semana_2021.html").read_bytes()),
    "período: casos deslocados 26 semanas": ("infodengue_dengue.csv", lambda b, p: _desloca(b)),
    "período: clima deslocado 6 meses": ("openmeteo_era5_fortaleza.json", lambda b, p: _json(b, lambda j: _sem6(j["daily"]))),
    "arquivo alterado sem atualizar o manifesto": ("noaa_oni.txt", None),
    # os 4 da auditoria (AUDIT_S3D, item 10)
    "auditor: incidência de 2026 zerada no diagrama": ("simda_dengue_diagrama.html", lambda b, p: _diag(b, lambda v: 0.0)),
    "auditor: InfoDengue 2026 inflado em 50%": ("infodengue_dengue.csv", lambda b, p: _infla(b)),
    "auditor: sinal do ONI dez-fev 2024 invertido": ("noaa_oni.txt", lambda b, p: _oni(b, "DJF", 2024, lambda v: -v)),
    "auditor: casos deslocados 2 semanas": ("infodengue_dengue.csv", lambda b, p: _desloca(b, 2)),
    # os 6 da segunda auditoria (AUDIT_S3D_R2, seção 4); o primeiro em duas versões
    "auditor 2: DENV-1 e DENV-3 trocados na tabela toda": ("simda_dengue_sorotipo_2026.html", lambda b, p: _soro(b, False)),
    "auditor 2: DENV-1 e DENV-3 trocados só no total": ("simda_dengue_sorotipo_2026.html", lambda b, p: _soro(b, True)),
    "auditor 2: níveis de alerta de 2026 todos verdes": ("infodengue_dengue.csv", lambda b, p: _csv(b, lambda d: d.nivel.where(d.SE // 100 != 2026, 1), "nivel")),
    "auditor 2: estimados das SE 47 a 50 iguais aos registrados": ("infodengue_dengue.csv", lambda b, p: _est(b)),
    "auditor 2: InfoDengue 2022 com +40%": ("infodengue_dengue.csv", lambda b, p: _infla(b, 2022, 1.4)),
    "auditor 2: chuva de 1966 na GHCN multiplicada por 1,5": ("ghcn_BR028724960.csv.gz", lambda b, p: gzip.compress(re.sub(rb"(?m)^(BR\d+,1966\d{4},PRCP,)(\d+)", lambda m: m[1] + str(round(1.5 * int(m[2]))).encode(), gzip.decompress(b)))),
    "auditor 2: chikungunya de 2017, confirmados clínicos pela metade": ("simda_chikungunya_semana_2017.html", lambda b, p: re.sub(rb"(<td>\d+</td>\s*<td>[\d.,]+</td>\s*<td>)([\d.,]+)(</td>)", lambda m: m[1] + str(int(re.sub(rb"[.,]", b"", m[2])) // 2).encode() + m[3], b)),
    # novos do construtor
    "novo: confirmados por laboratório de 2026 dobrados no SIMDA": ("simda_dengue_semana_2026.html", lambda b, p: re.sub(rb"(<td>\d+</td>\s*<td>[\d.,]+</td>\s*<td>[\d.,]+</td>\s*<td>)(\d+)(</td>)", lambda m: m[1] + str(2 * int(m[2])).encode() + m[3], b)),
    "novo: estação antiga (GHCN) com o ano deslocado em 1": ("ghcn_BR028724960.csv.gz", lambda b, p: gzip.compress(re.sub(rb"(?m)^(BR\d+,)(\d{4})", lambda m: m[1] + str(int(m[2]) + 1).encode(), re.sub(rb"(?m)^BR\d+,\d{4}0229.*\n", b"", gzip.decompress(b))))),
    "novo: chuva do Castelão pela metade só em 2024": ("funceme_postos.zip", lambda b, p: _metade(b)),
    "novo: ONI de 2009/10 rebaixado 0,1 (tira 2010 da lista)": ("noaa_oni.txt", lambda b, p: _oni(b, "NDJ", 2009, lambda v: v - 0.1)),
    "novo: diagrama de 2026 adiantado 3 semanas": ("simda_dengue_diagrama.html", lambda b, p: _diag(b, None)),
}


def _copia(b, fora=("*.pdf",)):
    m = json.loads((BASE / "manifesto_fontes.json").read_text("utf-8"))
    run = m["coleta_atual"]
    p = b / "raw" / run
    shutil.copytree(BASE / "raw" / run, p, ignore=shutil.ignore_patterns(*fora))
    m["fontes"] = [i for i in m["fontes"] if i["coleta"] == run and (p / i["arquivo"]).exists()]
    (b / "manifesto_fontes.json").write_text(json.dumps(m), "utf-8")
    return m, p


def plantar(nome):
    arq, f = ERROS[nome]
    with tempfile.TemporaryDirectory(prefix="s3d_") as t:
        b = Path(t)
        m, p = _copia(b)
        checar(b) if nome == next(iter(ERROS)) else None      # a cópia sem erro tem de passar
        orig = (p / arq).read_bytes()
        novo = f(orig, p) if f else orig + b"\n"
        assert novo != orig, f"{nome}: o erro não foi plantado"
        (p / arq).write_bytes(novo)
        if f:   # o hash é refeito: o erro tem de ser pego pelo conteúdo
            next(i for i in m["fontes"] if i["arquivo"] == arq)["sha256"] = hashlib.sha256(novo).hexdigest()
        (b / "manifesto_fontes.json").write_text(json.dumps(m), "utf-8")
        try:
            checar(b)
            return False, f"PASSOU BATIDO {nome}"
        except Exception as e:
            ok = type(e).__name__ == "ErroDados"      # quebra por outro motivo não conta como detecção
            return ok, f"{'PEGO   ' if ok else 'QUEBROU'} {nome} -> {type(e).__name__}: {str(e)[:120]}"


def real(a):
    nome, arg = a
    try:
        return True, globals()[nome](*arg)
    except Exception as e:
        return False, f"FALHOU {nome}{arg}: {type(e).__name__}: {e}"


REAIS = [("t_recontagem", ()), ("t_vazamento", ()), ("t_repeticao", ()), ("t_controle", (0.2,)), ("t_controle", (0.4,)), ("t_controle", (0.6,)), ("t_controle", (0.8,))]

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--plantar", action="store_true")
    ap.add_argument("--reais", action="store_true")
    o = ap.parse_args()
    t0 = time.time()
    with ProcessPoolExecutor(5) as ex:
        fr = [ex.submit(real, x) for x in REAIS] if not o.plantar else []
        fp = [ex.submit(plantar, n) for n in ERROS] if not o.reais else []
        rr, rp = [x.result() for x in fr], [x.result() for x in fp]
    for _, msg in rr + rp:
        print(msg)
    print(f"{sum(k for k, _ in rr)} de {len(rr)} testes reais; {sum(k for k, _ in rp)} de {len(rp)} erros plantados detectados; {time.time() - t0:.0f} s")
    sys.exit(not all(k for k, _ in rr + rp))

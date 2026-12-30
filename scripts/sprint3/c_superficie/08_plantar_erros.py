# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy==2.6.0", "pandas==3.1.2", "pyarrow==25.0.1"]
# ///
"""Planta erros em copias fora do repositorio e confere se 07_testar.py acusa cada um.

    uv run scripts/sprint3/c_superficie/08_plantar_erros.py

Os testes de SHA-256 citado nao contam como deteccao: eles acusam qualquer arquivo regravado.
As copias dividem a releitura do bruto e as contas so quando as entradas tem o mesmo SHA-256 (ver --guardar em 07_testar.py).
"""
import json
import os
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
BASE = RAIZ / "data" / "sprint3" / "c_superficie"
REPORT, FATOS = RAIZ / "reports" / "006-onde-a-cidade-esquenta.md", RAIZ / "reports" / "facts" / "propostas" / "S3C.md"
NAO_CONTA = "SHA-256 citados"


def tabela(d: Path, f) -> None:
    t = f(pd.read_parquet(d / "lst_h3_r9.parquet"))
    t.to_parquet(d / "lst_h3_r9.parquet", index=False)
    t.to_csv(d / "lst_h3_r9.csv", index=False)


def arquivo_trocado(d: Path) -> None:
    a = sorted((d / "raw").glob("landsat_*/*_st.npz"))
    dados = a[1].read_bytes()
    a[0].unlink()  # quebra o hardlink antes de gravar; o original nao e tocado
    a[0].write_bytes(dados)


def coluna_trocada(d: Path) -> None:
    tabela(d, lambda t: t.rename(columns={"frac_arvore": "frac_construido", "frac_construido": "frac_arvore"})[t.columns])


def unidade_kelvin(d: Path) -> None:
    tabela(d, lambda t: t.assign(lst_mediana_C=t["lst_mediana_C"] + 273.15))


def unidade_metros(d: Path) -> None:
    tabela(d, lambda t: t.assign(dist_mar_km=t["dist_mar_km"] * 1000))


def periodo_trocado(d: Path) -> None:
    u = pd.read_csv(d / "cenas_usadas.csv")
    u["data"] = (pd.to_datetime(u["data"]) - pd.DateOffset(years=1)).dt.strftime("%Y-%m-%d")
    u.to_csv(d / "cenas_usadas.csv", index=False)


def hexagono_deslocado(d: Path) -> None:
    """Cada valor vai para o hexagono seguinte da lista: contagem e chaves continuam certas."""
    def f(t):
        v = t.drop(columns="h3_r9").shift(1).bfill()
        return pd.concat([t[["h3_r9"]], v.astype(t.drop(columns="h3_r9").dtypes)], axis=1)
    tabela(d, f)


def sinal_trocado(d: Path) -> None:
    tabela(d, lambda t: t.assign(dif_cidade_C=-t["dif_cidade_C"], dif_ic95_inf_C=-t["dif_ic95_sup_C"], dif_ic95_sup_C=-t["dif_ic95_inf_C"]))


def escala_errada(d: Path) -> None:
    """Deslocamento de 1 K na LST das observacoes (constante digitada errada)."""
    o = pd.read_parquet(d / "observacoes_h3_cena.parquet")
    o["lst_C"] += 1
    o.to_parquet(d / "observacoes_h3_cena.parquet", index=False)


def nas_observacoes(d: Path, f) -> None:
    o = pd.read_parquet(d / "observacoes_h3_cena.parquet")
    f(o)
    o.to_parquet(d / "observacoes_h3_cena.parquet", index=False)


# --- os tres da auditoria (AUDIT_S3C, item 11)
def auditoria_a1_resultados(d: Path) -> None:
    r = json.loads((d / "resultados.json").read_text(encoding="utf-8"))
    r["anos"]["principal_controlada"]["ano_2026"] |= {"C": 2.5, "ic95_C": [1.2, 3.8]}
    r["contraste"]["arvore_50_sem_mangue"]["diferenca_C"][0] = -1.2
    p = r["associacoes"]["principal"]
    p["r2_blocos"], p["associacoes_C"]["agua10"][0], p["associacoes_C"]["dist_mar_km"][0] = 0.15, 0.5, 0.8
    (d / "resultados.json").write_text(json.dumps(r, indent=1, ensure_ascii=False), encoding="utf-8")


def auditoria_a2_lst_ic_mangue(d: Path) -> None:
    tabela(d, lambda t: t.assign(lst_mediana_C=t["lst_mediana_C"] + 3, dif_ic95_inf_C=t["dif_ic95_inf_C"] - 5, dif_ic95_sup_C=t["dif_ic95_sup_C"] + 5, frac_mangue=0.0, st_qa_mediana_K=0.0))


def auditoria_a3_vies_08(d: Path) -> None:
    nas_observacoes(d, lambda o: o.__setitem__("dif_cidade_C", o["dif_cidade_C"] + 0.8))
    tabela(d, lambda t: t.assign(dif_cidade_C=t["dif_cidade_C"] + 0.8))


# --- tres novos
def numero_do_report(d: Path) -> None:
    p = d / REPORT.name
    a = p.read_text(encoding="utf-8")
    b = a.replace("| 168 | -4,5 °C", "| 168 | -5,4 °C")  # -5,4 existe em outra linha: so a conferencia por linha pega
    assert a != b
    p.write_text(b, encoding="utf-8")


def agua_por_solo_nas_duas_tabelas(d: Path) -> None:
    """Agua e solo exposto trocados do mesmo jeito em camadas e lst: as tabelas concordam entre si e a soma segue 1."""
    f = lambda t: t.rename(columns={"frac_agua": "frac_solo_exposto", "frac_solo_exposto": "frac_agua"})[t.columns]
    f(pd.read_parquet(d / "camadas_h3_r9.parquet")).to_parquet(d / "camadas_h3_r9.parquet", index=False)
    tabela(d, lambda t: f(t).assign(tem_agua=lambda x: x["frac_agua"] > 0.05))


def vies_so_na_borda(d: Path) -> None:
    """+0,3 C so nos hexagonos cortados pela divisa, que a suite antiga pulava."""
    t = pd.read_parquet(d / "lst_h3_r9.parquet")
    borda = set(t.loc[t["n_pixels"] < 130, "h3_r9"])

    def f(o):
        o.loc[o["h3_r9"].isin(borda), ["lst_C", "dif_cidade_C"]] += 0.3
    nas_observacoes(d, f)
    c = ["lst_mediana_C", "dif_cidade_C", "dif_ic95_inf_C", "dif_ic95_sup_C"]
    t.loc[t["h3_r9"].isin(borda), c] += 0.3
    tabela(d, lambda _: t)


# --- os que a rodada 2 da auditoria plantou e a suite nao pegava (AUDIT_S3C_R2, D2)
def trocar(d: Path, nome: str, a: str, b: str) -> None:
    p = d / nome
    s = p.read_text(encoding="utf-8")
    assert a in s, a
    p.write_text(s.replace(a, b), encoding="utf-8")


def rodada2_resumo_8_graus(d: Path) -> None:
    trocar(d, REPORT.name, "cerca de 5 °C mais fria", "cerca de 8 °C mais fria")


def rodada2_68_e_62_por_cento(d: Path) -> None:
    trocar(d, REPORT.name, "cerca de 28% com blocos de 3 km e 22% com", "cerca de 68% com blocos de 3 km e 62% com")


def rodada2_fato_12(d: Path) -> None:
    trocar(d, FATOS.name, "0,97: -4,1 °C", "0,97: -1,4 °C")


def rodada2_tabela_de_cenas(d: Path) -> None:
    trocar(d, REPORT.name, "| 7 | 42 |", "| 12 | 42 |")


def rodada2_ic_do_mais_quente(d: Path) -> None:
    """Intervalo estreitado do mesmo jeito em tabela, JSON, report e fatos."""
    r = json.loads((d / "resultados.json").read_text(encoding="utf-8"))
    h = r["hexagono_mais_quente"]
    h["ic95_C"] = [7.6, 7.8]
    (d / "resultados.json").write_text(json.dumps(r, indent=1, ensure_ascii=False), encoding="utf-8")
    tabela(d, lambda t: t.assign(dif_ic95_inf_C=t["dif_ic95_inf_C"].mask(t["h3_r9"] == h["h3_r9"], 7.6), dif_ic95_sup_C=t["dif_ic95_sup_C"].mask(t["h3_r9"] == h["h3_r9"], 7.8)))
    for n in (REPORT.name, FATOS.name):
        trocar(d, n, "(+7,29 a +7,93)", "(+7,60 a +7,80)")


def rodada2_conclusao_trocada(d: Path) -> None:
    trocar(d, "resultados.json", "nao da para dizer se 2026 foi diferente", "2026 foi mais frio")


def rodar(f) -> dict:
    d = Path(tempfile.mkdtemp(prefix="s3c_"))
    try:
        shutil.copytree(BASE, d, dirs_exist_ok=True, copy_function=lambda a, b: os.link(a, b) if "raw" in Path(a).parts else shutil.copy2(a, b))
        for a in (REPORT, FATOS):
            shutil.copy2(a, d)
        if f:
            f(d)
        p = subprocess.run(["uv", "run", str(AQUI / "07_testar.py"), str(d), str(d / REPORT.name), str(d / FATOS.name), "--guardar", str(GUARDA)], capture_output=True, text=True, encoding="utf-8", errors="replace",
                           env={**os.environ, "S3C_PROCESSOS": "2" if f else "8", "S3C_GUARDAR_CONTAS": "" if f else "1", "OPENBLAS_NUM_THREADS": "1", "PYTHONIOENCODING": "utf-8"})
        ruins = [l[6:].split(" [")[0].strip() for l in p.stdout.splitlines() if l.startswith("FALHA")]
        return {"erro": f.__name__ if f else "copia_sem_erro", "codigo": p.returncode, "detectado_por": [r for r in ruins if NAO_CONTA not in r],
                "quebra": p.stderr.strip().splitlines()[-1] if p.returncode and "testes passaram" not in p.stdout else ""}
    finally:
        shutil.rmtree(d)


casos = [arquivo_trocado, coluna_trocada, unidade_kelvin, unidade_metros, periodo_trocado, hexagono_deslocado, sinal_trocado, escala_errada,
         auditoria_a1_resultados, auditoria_a2_lst_ic_mangue, auditoria_a3_vies_08, numero_do_report, agua_por_solo_nas_duas_tabelas, vies_so_na_borda,
         rodada2_resumo_8_graus, rodada2_68_e_62_por_cento, rodada2_fato_12, rodada2_tabela_de_cenas, rodada2_ic_do_mais_quente, rodada2_conclusao_trocada]
GUARDA = Path(tempfile.mkdtemp(prefix="s3c_bruto_"))
try:
    res = [rodar(None)]  # a copia sem erro vem primeiro e deixa pronta a releitura do bruto
    with ThreadPoolExecutor(5) as ex:
        res += list(ex.map(rodar, casos))
finally:
    shutil.rmtree(GUARDA)
for r in res:
    print(r["erro"], "| codigo", r["codigo"], "|", len(r["detectado_por"]), "testes acusaram |", "; ".join(r["detectado_por"][:4]), r["quebra"])
pegos = sum(bool(r["detectado_por"]) and r["codigo"] == 1 and not r["quebra"] for r in res[1:])
(BASE / "erros_plantados.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
print("detectados", pegos, "de", len(casos), "| copia sem erro:", "passou" if res[0]["codigo"] == 0 else "FALHOU")
raise SystemExit(not (res[0]["codigo"] == 0 and pegos == len(casos)))

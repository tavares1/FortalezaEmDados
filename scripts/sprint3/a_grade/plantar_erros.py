# /// script
# requires-python = ">=3.11"
# dependencies = ["geopandas==1.1.3", "pandas==2.3.3", "pyarrow==25.0.1", "numpy==2.4.6"]
# ///
"""Planta erros em copias fora do repositorio e confere se testar.py os detecta.

    uv run scripts/sprint3/a_grade/plantar_erros.py

O repositorio nao e tocado. Os insumos brutos sao copiados junto em cada caso.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
ORIG = AQUI.parents[2] / "data" / "sprint3" / "a_grade"
E9 = "exposicao_h3_r9"


def salvar(d: Path, x: pd.DataFrame) -> None:
    x.to_parquet(d / f"{E9}.parquet", index=False)
    x.to_csv(d / f"{E9}.csv", index=False, encoding="utf-8")


def tabela(f):
    def g(d: Path):
        x = pd.read_parquet(d / f"{E9}.parquet")
        x = f(x)
        salvar(d, x)
    return g


def troca(a, b):
    return tabela(lambda x: x.rename(columns={a: b, b: a})[list(x.columns)])


def embaralha(x):
    r = np.random.default_rng(1)
    i = x.index[(x["ser"] == 7) & (x["pop_dasimetrica"] > 0)]
    c = [k for k in x.columns if k in ("pop_dasimetrica", "densidade_hab_km2", "enderecos_residenciais", "area_municipio_m2")]
    x.loc[i, c] = x.loc[r.permutation(i), c].to_numpy()
    return x


def arquivo_trocado(d: Path):
    shutil.copy(d / "grade_h3_r8.parquet", d / "grade_h3_r9.parquet")


def bruto_trocado(d: Path):
    man = json.loads((d / "manifesto_coleta.json").read_text("utf-8"))["coletas"]
    p = {e["id"]: d / e["arquivo"] for e in man}
    shutil.copy(p["setor_basico"], p["setor_demografia"])


def grade_em_km2(d: Path):
    g = gpd.read_parquet(d / "grade_h3_r9.parquet")
    g["area_municipio_m2"] /= 1e6
    g.to_parquet(d / "grade_h3_r9.parquet", index=False)


def n1_renda_invertida(x):
    """AUDIT_S3A N1: inverte a ordem espacial da renda e reescala para manter a media municipal."""
    m = x["renda_resp_media"].notna()
    r, p = x.loc[m, "renda_resp_media"], x.loc[m, "domicilios_ocupados"]
    nova = pd.Series(np.sort(r)[::-1][r.rank(method="first").astype(int) - 1], index=r.index)
    x.loc[m, "renda_resp_media"] = nova * (r * p).sum() / (nova * p).sum()
    return x


def n3_area_zerada_no_csv(d: Path):
    g = pd.read_csv(d / "grade_h3_r9.csv", dtype={"h3_r9": str, "bairro_id": str})
    g.assign(area_municipio_m2=0).to_csv(d / "grade_h3_r9.csv", index=False)


def troca_entre_dois(x):
    """Move idosos de 80+ entre dois hexagonos grandes; total e hierarquia seguem validos."""
    i, j = x["idosos_80"].nlargest(2).index
    x.loc[i, "idosos_80"] -= 20
    x.loc[j, "idosos_80"] += 20
    k = [i, j]
    x.loc[k, "pct_idosos_80"] = (x.loc[k, "idosos_80"] / x.loc[k, "pop_dasimetrica"] * 100).round(2)
    return x


def publica(f):
    def g(d: Path):
        p, x = pd.read_parquet(d / f"{E9}_publica.parquet"), pd.read_parquet(d / f"{E9}.parquet")
        p = f(p, x)
        p.to_parquet(d / f"{E9}_publica.parquet", index=False)
        p.to_csv(d / f"{E9}_publica.csv", index=False, encoding="utf-8")
    return g


def taxa_vazada(p, x):
    m = p["idosos_80_marca"] == "< 5"
    p.loc[m, "pct_idosos_80"] = x.loc[m, "pct_idosos_80"].round(1)
    return p


def sem_complemento(p, x):
    """Devolve as linhas ocultas so por complemento: a celula vizinha volta a sair por subtracao."""
    m = (p["publicacao"] == "suprimido") & (x["domicilios_ocupados"] >= 10) & ~x["enderecos_residenciais"].between(1, 9)
    p.loc[m, "publicacao"] = "publicado"
    for c in ("pop_dasimetrica", "domicilios_ocupados", "enderecos_residenciais"):
        p.loc[m, c] = x.loc[m, c].round().astype("Int64")
    return p


def endereco_vazado(p, x):
    m = p["publicacao"] == "suprimido"
    p.loc[m, "enderecos_residenciais"] = x.loc[m, "enderecos_residenciais"].astype("Int64")
    return p


def m1(p, x):
    """AUDIT_S3A_R2, R2-M1: so na tabela publica."""
    r = p["renda_resp_media"].dropna()
    p.loc[r.index, "renda_resp_media"] = pd.array(np.sort(r)[::-1][r.rank(method="first").astype(int) - 1], dtype="Int64")
    p["pop_dasimetrica"] *= 2
    p["pct_moradores_sem_arvore"] = 100 - p["pct_moradores_sem_arvore"]
    return p


def m2(p, x):
    p.loc[p.index[p["pct_agua_rede_geral"].notna()][0], "pct_agua_rede_geral"] = 1.0
    p.loc[p["ser"] == 1, "ser"] = 2
    return p


def no_json(f):
    def g(d: Path):
        q = d / "validacao_cidade.json"
        v = json.loads(q.read_text("utf-8"))
        f(v)
        q.write_text(json.dumps(v, ensure_ascii=False, indent=2), "utf-8")
    return g


def m4(v):
    v["renda"]["media_ponderada_dos_setores"] = 9999.0
    v["retrato"]["idosos_em_areas_de_renda_menor"]["idosos_60_nas_duas_faixas_de_menor_renda"] = 1
    v["distorcao_populacao"]["area_do_setor"]["pessoas_realocadas_vs_dasimetrico"] = 1
    v["retrato"]["visao_publica"]["linhas_suprimidas"] = 0


def cortes_exatos(v):
    x = pd.read_parquet(ORIG / f"{E9}.parquet")  # calculado na hora: o valor exato nao pode ficar escrito aqui
    for c in (45, 55):
        v["retrato"]["sensibilidade_maioria_sem_arvore"][f"corte_{c}pct"]["populacao"] = round(
            float(x.loc[x["pct_moradores_sem_arvore"] >= c, "pop_dasimetrica"].sum()))


def resto_vazado(p, x):
    """Desfaz a supressao simetrica de agua e arvore (R2-2)."""
    for c, t in (("moradores_sem_arvore", "pct_moradores_sem_arvore"), ("domicilios_sem_agua_encanada_dentro", "pct_agua_encanada_dentro")):
        m = p[c + "_marca"] == "resto < 5"
        assert m.any()
        p.loc[m, c], p.loc[m, t], p.loc[m, c + "_marca"] = x.loc[m, c].round().astype("Int64"), x.loc[m, t].round(1), ""
    return p


CASOS = {
    "coluna: idosos_60 e criancas_0_4 trocadas": troca("idosos_60", "criancas_0_4"),
    "coluna: rateio por area no lugar do dasimetrico": troca("pop_dasimetrica", "pop_rateio_area"),
    "unidade: area do municipio em km2 na grade": grade_em_km2,
    "unidade: renda em centavos": tabela(lambda x: x.assign(renda_resp_media=x["renda_resp_media"] * 100)),
    "periodo: populacao levada para a estimativa de 2026": tabela(lambda x: x.assign(
        pop_dasimetrica=x["pop_dasimetrica"] * 2_582_360 / 2_428_708)),
    "arquivo: grade res 8 no lugar da res 9": arquivo_trocado,
    "arquivo: bruto Basico no lugar do Demografia": bruto_trocado,
    "sigilo: X lido como zero nos 80+": tabela(lambda x: x.assign(idosos_80=x["idosos_80"] * 53_912 / 54_683)),
    "sentido: com arvore no lugar de sem arvore": tabela(lambda x: x.assign(
        pct_moradores_sem_arvore=100 - x["pct_moradores_sem_arvore"])),
    "lugar: populacao embaralhada dentro da SER 7": tabela(embaralha),
    "N1 da auditoria: renda invertida no espaco, media mantida": tabela(n1_renda_invertida),
    "N2 da auditoria: rede geral invertida, sem agua zerado, 80+ com valor de 0 a 4": tabela(lambda x: x.assign(
        pct_agua_rede_geral=100 - x["pct_agua_rede_geral"], domicilios_sem_agua_encanada_dentro=0.0, pct_idosos_80=x["pct_criancas_0_4"])),
    "N3 da auditoria: area zerada so no CSV da grade": n3_area_zerada_no_csv,
    "N4 da auditoria: coberturas zeradas e pop_sens_max 999999": tabela(lambda x: x.assign(
        cobertura_renda=0.0, cobertura_arvore=0.0, pop_sens_max=999999.0)),
    "novo: 20 idosos de 80+ trocados entre dois hexagonos": tabela(troca_entre_dois),
    "novo, publica: taxa de 80+ a mostra onde a contagem e < 5": publica(taxa_vazada),
    "novo, publica: sem a supressao complementar": publica(sem_complemento),
    "novo, publica: enderecos a mostra nas linhas suprimidas": publica(endereco_vazado),
    "R2-M1 da auditoria, publica: renda e arvore invertidas, populacao em dobro": publica(m1),
    "R2-M2 da auditoria, publica: rede geral de 1% e SER 1 virando 2": publica(m2),
    "R2-M3 da auditoria: coberturas todas vazias": tabela(lambda x: x.assign(**{c: np.nan for c in x if c.startswith("cobertura_")})),
    "R2-M4 da auditoria: agregados do JSON corrompidos": no_json(m4),
    "R2-1: cortes de 45% e 55% sem arredondar": no_json(cortes_exatos),
    "R2-2: outro lado de agua e arvore a mostra": publica(resto_vazado),
    "controle: nenhuma alteracao": lambda d: None,
}


def rodar(item) -> dict:
    nome, f = item
    with tempfile.TemporaryDirectory(prefix="s3a_erro_") as t:
        d = Path(t) / "a_grade"
        shutil.copytree(ORIG, d)
        f(d)
        r = subprocess.run(["uv", "run", "-q", str(AQUI / "testar.py")],
                           env={**os.environ, "S3A_DIR": str(d), "PYTHONUTF8": "1"}, capture_output=True, text=True, encoding="utf-8")
        falhas = sorted(set(re.findall(r"^FAILED \S+::(\S+)", r.stdout, re.M)))
        return {"erro": nome, "saida": r.returncode, "resumo": r.stdout.strip().splitlines()[-1], "testes_que_falharam": falhas}


def main() -> int:
    with ThreadPoolExecutor(4) as ex:  # 4 por vez para nao esgotar a memoria
        res = list(ex.map(rodar, CASOS.items()))
    for r in res:
        print(("LIMPO    " if r["saida"] == 0 else "DETECTADO"), r["erro"], "|", r["resumo"], "|", ", ".join(r["testes_que_falharam"]))
    (ORIG / "erros_plantados.json").write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", "utf-8")
    bom = all((r["saida"] == 0) == r["erro"].startswith("controle") for r in res)
    return 0 if bom else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())

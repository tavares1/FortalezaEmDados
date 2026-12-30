# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy==2.6.0", "pandas==3.1.2", "pyarrow==25.0.1", "h3==4.5.1"]
# ///
"""Planta erros em copias fora do repositorio e confere se testar.py ou testar_textos.py acusa cada um.

    uv run scripts/sprint3/f_cruzamento/plantar_erros.py

Nos erros de dado e de codigo, o cruzamento e refeito na copia; nos de modelo, os textos sao gerados de novo.
SHA-256, texto diferente do modelo e frase desmentida nao contam: acusariam qualquer mudanca. Nos erros de dado e de
codigo, so contam as conferencias de testar.py. Se a copia sem erro falhar, nenhuma deteccao e gravada.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
S3 = Path("data") / "sprint3"
LEVAR = [S3 / "a_grade" / n for n in ("exposicao_h3_r9.parquet", "exposicao_h3_r9.csv", "exposicao_h3_r9_publica.parquet", "exposicao_h3_r9_publica.csv", "validacao_cidade.json")]
LEVAR += [S3 / "c_superficie" / n for n in ("lst_h3_r9.parquet", "lst_h3_r9.csv", "observacoes_h3_cena.parquet", "cenas_usadas.csv", "resultados.json")]
LEVAR += [S3 / "f_cruzamento" / n for n in (".gitignore", "resultados.json", "juncao_h3_r9.parquet")]
LEVAR += [Path("reports") / n for n in ("006-onde-a-cidade-esquenta.md", "008-o-que-fazer-no-calor.md", "005-calor-e-el-nino.md", "facts/propostas/S3F.md", "facts/propostas/S3F_NOTAS.md")]
NAO_CONTA = ("SHA-256", "gerado", "conclusoes")
LST, EXP = S3 / "c_superficie" / "lst_h3_r9.parquet", S3 / "a_grade" / "exposicao_h3_r9.parquet"


def tabela(arq, f):
    def g(d: Path):
        f(pd.read_parquet(d / arq)).to_parquet(d / arq, index=False)
    return g


def codigo(antes, depois):
    def g(d: Path):
        p = d / "scripts" / "sprint3" / "f_cruzamento" / "cruzar.py"
        t = p.read_text("utf-8")
        if t.count(antes) != 1:
            raise ValueError(f"trecho nao encontrado uma vez: {antes}")
        p.write_text(t.replace(antes, depois), "utf-8")
    return g


def json_trocado(d: Path):
    p = d / S3 / "f_cruzamento" / "resultados.json"
    r = json.loads(p.read_text("utf-8"))
    f = r["faixas"]["1 a 1,5 acima"]
    f["idosos_60"], f["criancas_0_4"] = f["criancas_0_4"], f["idosos_60"]
    p.write_text(json.dumps(r, ensure_ascii=False, indent=1), "utf-8")


def texto(d: Path):
    p = d / "reports" / "facts" / "propostas" / "S3F_NOTAS.md"
    t = p.read_text("utf-8")
    i = t.index("sobrariam ") + len("sobrariam ")
    p.write_text(t[:i] + "9" + t[i:], "utf-8")


def outro_periodo(d: Path):
    """Superficie de julho a dezembro trocada pela de janeiro a junho."""
    o = pd.read_parquet(d / S3 / "c_superficie" / "observacoes_h3_cena.parquet", columns=["h3_r9", "id", "dif_cidade_C"])
    m = o[o["id"].str[21:25].between("0101", "0630")].groupby("h3_r9")["dif_cidade_C"].median()
    tabela(LST, lambda t: t.assign(dif_cidade_C=t["h3_r9"].map(m).fillna(t["dif_cidade_C"])))(d)


def emissividade(d: Path):
    """Contas de emissividade oficial e unica trocadas na origem, no CSV e no Parquet."""
    a, b = "dif_3_cenas_C", "dif_3_cenas_emissividade_unica_C"
    troca = lambda t: t.rename(columns={a: b, b: a})[t.columns]
    tabela(LST, troca)(d)
    c = d / LST.with_suffix(".csv")
    troca(pd.read_csv(c)).to_csv(c, index=False)


def modelo(arq, antes, depois):
    def g(d: Path):
        p = d / "scripts" / "sprint3" / "f_cruzamento" / "modelos" / arq
        t = p.read_text("utf-8")
        if t.count(antes) != 1:
            raise ValueError(f"trecho nao encontrado uma vez: {antes}")
        p.write_text(t.replace(antes, depois), "utf-8", newline="\n")
    return g


# nome: (erro, o que refazer antes do teste)
TUDO, TEXTOS, NADA = ("cruzar.py", "escrever.py"), ("escrever.py",), ()
N, FT = "S3F_NOTAS.md", "S3F.md"
LIMPA = "copia sem erro"
CASOS = {
    LIMPA: (lambda d: None, TUDO),
    "arquivo: superficie deslocada um hexagono": (tabela(LST, lambda t: t.assign(dif_cidade_C=t["dif_cidade_C"].shift(1).bfill())), TUDO),
    "arquivo: 40 hexagonos da superficie sumiram": (tabela(LST, lambda t: t.drop(t.index[1000:1040])), TUDO),
    "coluna: 60+ no lugar de 0 a 4 anos": (tabela(EXP, lambda t: t.assign(criancas_0_4=t["idosos_60"])), TUDO),
    "coluna: com arvore no lugar de sem arvore": (tabela(EXP, lambda t: t.assign(pct_moradores_sem_arvore=100 - t["pct_moradores_sem_arvore"])), TUDO),
    "unidade: superficie em Fahrenheit": (tabela(LST, lambda t: t.assign(dif_cidade_C=t["dif_cidade_C"] * 1.8)), TUDO),
    "periodo: superficie de janeiro a junho": (outro_periodo, TUDO),
    "codigo: menor renda virou maior renda": (codigo("return (renda <= limiar_renda(r))", "return (renda >= limiar_renda(r))"), TUDO),
    "codigo: medias sem o peso dos moradores": (codigo("p, v = P[k], y[k]", "p, v = np.ones(len(k)), y[k]"), TUDO),
    "codigo: intervalo sem blocos": (codigo("g = blocos(km, dx, dy)\n    us", "g = np.arange(len(x))\n    us"), TUDO),
    "codigo: somas exatas, sem arredondar": (codigo("return int(round(float(v) / u) * u)", "return int(round(float(v)))"), TUDO),
    "resultado: idosos e criancas trocados em uma faixa": (json_trocado, NADA),
    "texto: numero adulterado nas notas": (texto, NADA),
    "origem: emissividade oficial e unica trocadas": (emissividade, TUDO),
    "modelo: 0,039 vira 0,39": (modelo(N, "0,039", "0,39"), TEXTOS),
    "modelo: maior renda mais fresca vira mais quente": (modelo(N, "de maior renda se destaca, mais fresco", "de maior renda se destaca, mais quente"), TEXTOS),
    "modelo: fato 06 vira LIBERADO": (modelo(FT, "{{grau(A['triagem_menos_resto'])}} | `PENDENTE_VERIFICACAO`", "{{grau(A['triagem_menos_resto'])}} | `LIBERADO`"), TEXTOS),
    "modelo: redacao 4 vira piores lugares": (modelo(N, "Onde há mais moradores. Faltam mapas de circulação e de locais com água.", "Nos piores lugares da cidade."), TEXTOS),
    "modelo: redacao 13 troca menor por maior renda": (modelo(N, "parada, em lugares de menor renda", "parada, em lugares de maior renda"), TEXTOS),
    "modelo: some a ressalva de que nao ha prova": (modelo(N, "**Não há prova de que a superfície ajude", "**Há prova de que a superfície não ajuda"), TEXTOS),
    "modelo: valor de outra conta na frase de renda": (modelo(N, "mais fresco: {{grau(A['renda_5_menos_demais'])}}", "mais fresco: {{grau(A['sem_arvore_1_menos_demais'])}}"), TEXTOS),
}


def rodar(nome: str) -> dict:
    erro, refaz = CASOS[nome]
    with tempfile.TemporaryDirectory(prefix="s3f_") as t:
        d = Path(t)
        for a in LEVAR:
            (d / a).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(RAIZ / a, d / a)
        shutil.copytree(AQUI, d / "scripts" / "sprint3" / "f_cruzamento", ignore=shutil.ignore_patterns("__pycache__"))
        impressao = lambda: {p: hashlib.sha256(p.read_bytes()).digest() for p in d.rglob("*") if p.is_file()}
        antes = impressao()
        erro(d)
        if nome != LIMPA and impressao() == antes:
            return {"erro": nome, "detectado": False, "motivo": "o erro plantado nao mudou nenhum arquivo"}
        amb = os.environ | {"OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "PYTHONIOENCODING": "utf-8"}
        exe = lambda s: subprocess.run([sys.executable, str(d / "scripts" / "sprint3" / "f_cruzamento" / s), str(d)], capture_output=True, text=True, encoding="utf-8", env=amb)
        parou = [f"{p} parou" for p in refaz if exe(p).returncode]
        falhas = {}
        for t in ("testar.py", "testar_textos.py"):
            if refaz == TEXTOS and t == "testar.py":
                continue  # resultados.json e o mesmo da copia sem erro, que passa por testar.py
            r = exe(t)
            if "conferencias passaram" not in r.stdout:
                return {"erro": nome, "detectado": False, "motivo": f"{t} quebrou: " + r.stderr.strip().splitlines()[-1][:200]}
            falhas[t] = [x[6:].split(": ")[0] for x in r.stdout.splitlines() if x.startswith("FALHA ")]
        de_texto = nome.startswith(("texto", "modelo"))
        uteis = [x for x in falhas["testar_textos.py" if de_texto else "testar.py"] if not x.startswith(NAO_CONTA)]
        return {"erro": nome, "detectado": bool(uteis), "conferencias_que_acusaram": len(uteis), "exemplos": uteis[:3], "antes_do_teste": parou, "todas_as_falhas": sum(map(len, falhas.values()))}


if __name__ == "__main__":
    lentos_antes = sorted(CASOS, key=lambda n: -len(CASOS[n][1]))
    with ThreadPoolExecutor(max(2, (os.cpu_count() or 4) * 2 // 3)) as ex:
        res = dict(zip(lentos_antes, ex.map(rodar, lentos_antes)))
    limpa = res.pop(LIMPA)
    passou = limpa.get("todas_as_falhas") == 0
    erros = [res[n] for n in CASOS if n != LIMPA]
    saida = {"copia_sem_erro_passou": passou, "plantados": len(erros), "detectados": sum(r["detectado"] for r in erros) if passou else None, "casos": erros if passou else []}
    (RAIZ / S3 / "f_cruzamento" / "erros_plantados.json").write_text(json.dumps(saida, ensure_ascii=False, indent=1) + "\n", "utf-8")
    for r in (limpa, *erros):
        print(json.dumps(r, ensure_ascii=False))
    if not passou:
        sys.exit("a copia sem erro falhou: corrija os testes antes de contar deteccoes")
    print(f"copia sem erro passou: True; {saida['detectados']} de {saida['plantados']} erros detectados")
    sys.exit(saida["detectados"] != len(erros))

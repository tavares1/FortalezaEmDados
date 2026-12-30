"""Visao publica da exposicao por hexagono (importado por estimar.py; sem execucao propria).

Regras (AUDIT_S3A, achado A2):
1. Linha suprimida: hexagono com morador ou endereco e menos de 10 domicilios ocupados
   estimados, ou 1 a 9 enderecos. Somem todas as contagens, taxas, renda e densidade.
2. Subgrupo abaixo de 5: a contagem e a taxa ligada a ela somem; a marca diz "< 5".
   Agua encanada e arvore tem o outro lado: se menos de 5 domicilios tem agua dentro de casa, ou
   menos de 5 moradores tem arvore na quadra, somem tambem; a marca diz "resto < 5".
3. Contagens em inteiros; taxas com 1 casa.
4. Supressao complementar: se a soma por bairro, SER ou municipio permitisse achar uma celula
   oculta por subtracao, outra celula do mesmo grupo tambem e oculta.
5. A SER publica e a do bairro predominante (na tabela interna, e a de maior area). Assim bairro,
   SER e municipio ficam aninhados: com SER por area, cruzar as duas somas isolava celulas.
As somas pelo hexagono pai (h3_pai) NAO estao protegidas e nao devem ser publicadas.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parents[3] / "data" / "sprint3" / "a_grade"
FIXAS = ["h3_r9", "centro_contido", "area_m2", "area_municipio_m2", "frac_municipio", "bairro_id", "bairro_nome", "bairro_id_frac",
         "ser", "h3_pai"]
TOTAIS = ["enderecos_residenciais", "pop_dasimetrica", "domicilios_ocupados"]
# subgrupo: taxa que permitiria recalcula-lo
SUBGRUPOS = {"idosos_60": "pct_idosos_60", "idosos_80": "pct_idosos_80", "criancas_0_4": "pct_criancas_0_4",
             "moradores_sem_arvore": "pct_moradores_sem_arvore", "domicilios_sem_agua_encanada_dentro": "pct_agua_encanada_dentro"}
DOIS_LADOS = {"moradores_sem_arvore": "pop_dasimetrica", "domicilios_sem_agua_encanada_dentro": "domicilios_ocupados"}
GRUPOS = ["bairro_id", "ser"]


def recuperaveis(oculta: pd.Series, grupos: pd.DataFrame) -> pd.Series:
    """Celulas ocultas que o sistema de somas (cada bairro, cada SER e o municipio) determina.
    Uma celula e recuperavel se o seu vetor unitario esta no espaco das linhas do sistema."""
    idx = oculta.index[oculta]
    if not len(idx):
        return pd.Series(False, index=oculta.index)
    a = np.vstack([np.ones((1, len(idx))), *(pd.get_dummies(grupos.loc[idx, g], dtype=float).to_numpy().T for g in grupos)])
    proj = np.linalg.pinv(a) @ a
    return pd.Series(np.isclose(np.diag(proj), 1, atol=1e-8), index=idx).reindex(oculta.index, fill_value=False)


def complementar(oculta: pd.Series, valor: pd.Series, grupos: pd.DataFrame, pode: pd.Series) -> pd.Series:
    """Oculta a menor celula visivel do bairro ate que nenhuma celula oculta seja recuperavel."""
    oculta = oculta.copy()
    for _ in range(len(oculta)):
        rec = recuperaveis(oculta, grupos)
        if not rec.any():
            return oculta
        i = rec.idxmax()
        for g in grupos:
            cand = valor[(grupos[g] == grupos.at[i, g]) & ~oculta & pode]
            if len(cand):
                oculta[cand.idxmin()] = True
                break
        else:
            raise ValueError("sem celula para a supressao complementar")
    raise ValueError("supressao complementar nao convergiu")


def publicar(x: pd.DataFrame) -> dict:
    r = pd.read_parquet(BASE / "rel_h3_bairro.parquet", columns=["bairro_id", "ser"]).drop_duplicates()
    x = x.assign(ser=x["bairro_id"].map(r.set_index("bairro_id")["ser"]).astype("Int64"))
    g = x[GRUPOS]
    habitado = (x["pop_dasimetrica"] > 0) | (x["enderecos_residenciais"] > 0)
    primaria = habitado & ((x["domicilios_ocupados"] < 10) | x["enderecos_residenciais"].between(1, 9))
    linha = complementar(primaria, x["pop_dasimetrica"], g, habitado)
    p = x[FIXAS].copy()
    p["publicacao"] = np.select([linha, ~habitado], ["suprimido", "sem_moradores"], "publicado")
    for c in TOTAIS:
        p[c] = x[c].round().astype("Int64").mask(linha)
    resumo = {"linhas": len(x), "linhas_suprimidas": int(linha.sum()), "por_complemento": int((linha & ~primaria).sum()),
              "moradores_nas_linhas_suprimidas": int(round(float(x.loc[linha, "pop_dasimetrica"].sum()) / 1000) * 1000),
              "sem_moradores": int((~habitado).sum()), "subgrupos": {}}
    for c, taxa in SUBGRUPOS.items():
        inteiro = x[c].round()
        # tambem oculta quando a diferenca entre 60+ e 80+ deixaria um grupo pequeno a mostra
        pequeno = habitado & ~linha & ((inteiro < 5) | ((x["idosos_60"].round() - inteiro < 5) if c == "idosos_80" else False))
        resto = pd.Series(False, index=x.index)
        if c in DOIS_LADOS:
            total, t = x[DOIS_LADOS[c]].round(), x[taxa].round(1)
            # tres contas que o leitor pode fazer com o publicado para achar o outro lado
            outro = (t if c.startswith("domicilios") else 100 - t) / 100
            pela_razao = inteiro * outro / (1 - outro).where(outro < 1)  # o denominador real e menor que o total
            resto = habitado & ~linha & ~pequeno & ((total - inteiro < 5) | (total * outro < 5) | (pela_razao < 5))
        oculta = complementar(linha | pequeno | resto, x[c], g, habitado)
        extra = oculta & ~linha & ~pequeno & ~resto
        p[c] = inteiro.astype("Int64").mask(oculta)
        p[c + "_marca"] = np.select([linha, pequeno, resto, extra], ["suprimido", "< 5", "resto < 5", "suprimido por complemento"], "")
        p[taxa] = x[taxa].round(1).mask(oculta)
        resumo["subgrupos"][c] = {"menor_que_5": int(pequeno.sum()), "resto_menor_que_5": int(resto.sum()), "por_complemento": int(extra.sum())}
    # os dois lados da rede geral, com os valores exatos e com os arredondados que o leitor tera
    lados = [d * f for d, r in ((x["domicilios_ocupados"], x["pct_agua_rede_geral"]),
                                (x["domicilios_ocupados"].round(), x["pct_agua_rede_geral"].round(1))) for f in (r / 100, 1 - r / 100)]
    rede_pequena = pd.concat(lados, axis=1).min(axis=1) < 5
    p["pct_agua_rede_geral"] = x["pct_agua_rede_geral"].round(1).mask(linha | rede_pequena)
    p["renda_resp_media"] = x["renda_resp_media"].round().astype("Int64").mask(linha)
    p["densidade_hab_km2"] = x["densidade_hab_km2"].round().astype("Int64").mask(linha)
    p.to_parquet(BASE / "exposicao_h3_r9_publica.parquet", index=False)
    p.to_csv(BASE / "exposicao_h3_r9_publica.csv", index=False, encoding="utf-8", lineterminator="\n")
    return resumo

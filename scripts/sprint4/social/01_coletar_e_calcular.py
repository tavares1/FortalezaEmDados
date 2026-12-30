# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "httpx==0.28.1",
#   "openpyxl==3.1.5",
#   "pandas==2.2.3",
#   "pypdf==5.4.0",
# ]
# ///
"""
Sprint 4 — Frente social (Capítulo 3: quando a ajuda é acionada, e para quem?)

Coleta/valida fontes primárias (salvando brutos em data/sprint4/social/raw/, fora do git),
gera manifesto.json, CSVs agregados publicáveis e data/sprint4/social/fichas.json.
Todos os números em fichas.json vêm diretamente do cálculo sobre os arquivos brutos.
Nenhum endereço sigiloso de abrigo, ponto de permanência de PSR ou dado pessoal é exportado.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import html as html_lib
import time
import unicodedata
import zipfile
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

import httpx
import openpyxl
import pandas as pd
from pypdf import PdfReader

REPO_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = REPO_ROOT / "data" / "sprint4" / "social"
RAW_DIR = DATA_DIR / "raw"
S3_CLIMA_DIR = REPO_ROOT / "data" / "sprint3" / "b_clima"
S3_PMF_RAW = S3_CLIMA_DIR / "raw" / "run_20261229T192708Z" / "pmf_observatorio"
S3_UTCI_CSV = S3_CLIMA_DIR / "analise" / "pmf_utci_diario_2026.csv"

CONSULTA_DATA = "2026-12-29"
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible)"}

FONTES_EXTERNAS = [
    {
        "id": "censo_suas_2025_cpop",
        "nome": "MDS/SNAS — Censo SUAS 2025 (Centro POP)",
        "url": "https://redesuas.mds.gov.br/censosuas/2025/3_CENTRO_POP.zip",
        "filename": "censo_suas_2025_centro_pop.zip",
        "licenca": "não confirmada (base pública MDS sem termo explícito na página)",
        "delay_s": 1.2,
    },
    {
        "id": "censo_suas_2025_acolhimento",
        "nome": "MDS/SNAS — Censo SUAS 2025 (Unidades de Acolhimento)",
        "url": "https://redesuas.mds.gov.br/censosuas/2025/4_UNIDADE_DE_ACOLHIMENTO.zip",
        "filename": "censo_suas_2025_acolhimento.zip",
        "licenca": "não confirmada (base pública MDS sem termo explícito na página)",
        "delay_s": 1.2,
    },
    {
        "id": "rma_2025_cpop",
        "nome": "MDS/SNAS — RMA Centro POP 2025 (divulg. 15/05/2026)",
        "url": "https://redesuas.mds.gov.br/censosuas/2025/RMA-novo/RMA_Centro_POP_Criterios_2025_divulgacao_150526.xlsx",
        "filename": "rma_2025_centro_pop.xlsx",
        "licenca": "não confirmada (base pública MDS sem termo explícito na página)",
        "delay_s": 1.2,
    },
    {
        "id": "obpoprua_fortaleza",
        "nome": "OBPopRua/POLOS-UFMG — Série CadÚnico PSR Fortaleza (2012–2021)",
        "url": "https://obpoprua.direito.ufmg.br/tabelas/Fortaleza.zip",
        "filename": "obpoprua_fortaleza.zip",
        "licenca": "não confirmada (repositório acadêmico UFMG sobre base MDS)",
        "delay_s": 1.2,
    },
    {
        "id": "pmf_sdhds_equipamentos",
        "nome": "Prefeitura de Fortaleza / SDHDS — Relação de Equipamentos (CKAN, fev/2024)",
        "url": "https://dados.fortaleza.ce.gov.br/dataset/ed9d1f98-dfb0-4c26-9ca8-4917dc5b6964/resource/fc0538c8-1c6b-4296-836d-082e63ec2f17/download/enderecos-dos-equipamentos-e-postos-de-atendimento-da-sdhds-csv.csv",
        "filename": "pmf_sdhds_equipamentos_2024.csv",
        "licenca": "não confirmada (campo licença ausente na página do conjunto no CKAN)",
        "delay_s": 10.5,
    },
    {"id": "pmf_aviso_carnaval_2026", "nome": "Prefeitura de Fortaleza — funcionamento no Carnaval (11/02/2026)",
     "url": "https://www.fortaleza.ce.gov.br/noticias/prefeitura-de-fortaleza-anuncia-funcionamento-dos-orgaos-publicos-durante-o-carnaval-2026",
     "filename": "pmf_aviso_carnaval_2026.html", "licenca": "não confirmada", "delay_s": 2},
    {"id": "pmf_aviso_1maio_2025", "nome": "Prefeitura de Fortaleza — funcionamento no feriado de 1º de maio (29/04/2025)",
     "url": "https://www.fortaleza.ce.gov.br/noticias/prefeitura-de-fortaleza-informa-o-funcionamento-dos-servicos-durante-o-feriado-de-1-de-maio-dia-do-trabalhador",
     "filename": "pmf_aviso_1maio_2025.html", "licenca": "não confirmada", "delay_s": 2},
    {"id": "pmf_aviso_natal_2026", "nome": "Prefeitura de Fortaleza — funcionamento no Natal (21/12/2026)",
     "url": "https://www.fortaleza.ce.gov.br/noticias/prefeitura-de-fortaleza-informa-o-funcionamento-dos-servicos-no-feriado-do-natal-24-a-27-12",
     "filename": "pmf_aviso_natal_2026.html", "licenca": "não confirmada", "delay_s": 2},
    {"id": "sdhds_pagina_psr", "nome": "Prefeitura de Fortaleza / SDHDS — página População em Situação de Rua (publicada em 2016, sem data de atualização)",
     "url": "https://desenvolvimentosocial.fortaleza.ce.gov.br/legislacoes-do-comdica/9-assistencia-social/4-populacao-em-situacao-de-rua",
     "filename": "sdhds_populacao_situacao_rua.html", "licenca": "não confirmada", "delay_s": 2},
    {"id": "pmf_publicacoes", "nome": "Observatório de Riscos Climáticos — página Publicações (versão vigente do protocolo)",
     "url": "https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/publicacoes",
     "filename": "pmf_observatorio_publicacoes.html", "licenca": "não confirmada", "delay_s": 2},
    {"id": "censo_municipal_2021", "nome": "Prefeitura de Fortaleza / SDHDS — Censo da População em Situação de Rua 2021 (cópia no MPCE)",
     "url": "https://mpce.mp.br/wp-content/uploads/2022/08/Censo-2021-Populac%CC%A7a%CC%83o-em-Situac%CC%A7a%CC%83o-de-Rua-Fortaleza.pdf",
     "filename": "censo_municipal_psr_2021.pdf", "licenca": "não confirmada", "delay_s": 2},
    {"id": "obpoprua_cnmp_2025", "nome": "OBPopRua/UFMG e CNMP — Informe técnico Ceará, CadÚnico (dez/2025)",
     "url": "https://cnmp.mp.br/portal/informes/2025/informe-tecnico-Ceara2025.html",
     "filename": "obpoprua_cnmp_ceara_dez2025.html", "licenca": "não confirmada", "delay_s": 2},
    {"id": "opovo_estacao_cuidado", "nome": "O POVO — Estado abre a Estação do Cuidado (02/10/2024)",
     "url": "https://www.opovo.com.br/noticias/fortaleza/2024/10/02/bairro-moura-brasil-recebe-equipamento-para-populacao-em-situacao-de-rua.html",
     "filename": "opovo_estacao_cuidado_2024.html", "licenca": "protegida (imprensa): só citação", "delay_s": 2, "consulta": "2026-12-30"},
    {"id": "opovo_nivel4", "nome": "O POVO — nível de emergência de calor em Fortaleza (26/12/2026)",
     "url": "https://www.opovo.com.br/noticias/fortaleza/2026/12/26/sensacao-termica-em-fortaleza-chega-a-419-c.html",
     "filename": "opovo_nivel4_2026.html", "licenca": "protegida (imprensa): só citação", "delay_s": 2},
]

FONTES_S3_LOCAL = [
    {"id": "pmf_painel_calor", "nome": "Observatório de Riscos Climáticos (PMF) — Painel de Calor, 29/12/2026, 16h27",
     "url": "https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/painel-de-calor",
     "path": S3_PMF_RAW / "painel-de-calor.html", "licenca": "não confirmada"},
    {
        "id": "pmf_protocolo_v01",
        "nome": "Prefeitura de Fortaleza — Protocolo de Calor e Saúde (V01, nov/2026)",
        "url": "https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/assets/docs/publications/V01_Publica%C3%A7%C3%A3o_Protocolo.pdf",
        "path": S3_PMF_RAW / "V01_Publicacao_Protocolo.pdf",
        "licenca": "não confirmada (verificar Lei 9.610/1998, art. 8º, IV)",
    },
    {
        "id": "pmf_relatorio_utci",
        "nome": "Prefeitura de Fortaleza / IPPLAN — Relatório Metodológico UTCI (nov/2026)",
        "url": "https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/assets/docs/utci/Relatorio-Definicao_Niveis_Calor_Saude_Fortaleza_UTCI.pdf",
        "path": S3_PMF_RAW / "Relatorio-Definicao_Niveis_Calor_Saude_Fortaleza_UTCI.pdf",
        "licenca": "não confirmada (copyright PMF/IPPLAN nos Termos de Uso)",
    },
    {
        "id": "pmf_utci_diario_2026",
        "nome": "Observatório de Riscos Climáticos (PMF) via Sprint 3-B — UTCI diário 2026",
        "url": "https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/painel-de-calor",
        "path": S3_UTCI_CSV,
        "licenca": "não confirmada (dados mantidos fora do git no Sprint 3-B; só agregados aqui)",
    },
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def ensure_raw_files() -> dict[str, dict]:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, dict] = {}
    with httpx.Client(headers=HEADERS, follow_redirects=True, timeout=30.0) as client:
        for src in FONTES_EXTERNAS:
            dest = RAW_DIR / src["filename"]
            last_mod = None
            if not dest.exists():
                r = client.get(src["url"])
                r.raise_for_status()
                dest.write_bytes(r.content)
                last_mod = r.headers.get("last-modified")
                time.sleep(src["delay_s"])
            manifest[src["id"]] = {
                "nome": src["nome"],
                "url": src["url"],
                "consulta": src.get("consulta", CONSULTA_DATA),
                "last_modified": last_mod,
                "tamanho_bytes": dest.stat().st_size,
                "sha256": sha256_file(dest),
                "licenca": src["licenca"],
                "raw_relpath": f"raw/{src['filename']}",
            }
    for src in FONTES_S3_LOCAL:
        p = src["path"]
        if not p.exists():
            raise FileNotFoundError(f"Arquivo Sprint 3 ausente: {p}")
        rel = p.relative_to(REPO_ROOT).as_posix()
        manifest[src["id"]] = {
            "nome": src["nome"],
            "url": src["url"],
            "consulta": CONSULTA_DATA,
            "tamanho_bytes": p.stat().st_size,
            "sha256": sha256_file(p),
            "licenca": src["licenca"],
            "repo_relpath": rel,
        }
    return manifest


def norm(t: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", t)).strip()


def texto_html(path: Path) -> str:
    t = path.read_text(encoding="utf-8", errors="replace")
    t = re.sub(r"<(script|style)\b.*?</\1>", " ", t, flags=re.S)
    return norm(html_lib.unescape(re.sub(r"<[^>]+>", " ", t)))


def br(x: float, casas: int = 0) -> str:
    return f"{x:,.{casas}f}".replace(",", "_").replace(".", ",").replace("_", ".")


# nível, quem age, para quem, página impressa, trecho literal (o script confere o trecho na página)
ACOES = [
    (1, "Educação (SME)", "estudantes", 53, "Manter acesso livre à água e ao banheiro"),
    (1, "Saúde: postos (UAPS)", "quem é atendido no posto", 45, "disponibilidade de água potável"),
    (1, "Saúde do Trabalhador", "trabalhadores e empregadores", 37, "orientações e atividades educativas sobre riscos do calor no trabalho"),
    (2, "Ponto focal das ZEIS", "lideranças comunitárias (voluntárias)", 54, "convidar as lideranças das ZEIS prioritárias afetadas"),
    (3, "Vigilância Sanitária e AGEFIS", "idosos em instituições (ILPI)", 34, "Intensificar as inspeções em ILPI"),
    (3, "Saúde do Trabalhador", "trabalhadores em locais inspecionados", 37, "acesso a água, descanso e local de recuperação térmica"),
    (3, "Educação (SME)", "estudantes", 53, "Ampliar lembretes e pausas de hidratação"),
    (4, "Saúde (VIGIDESASTRES) articula a Assistência Social", "não especificado", 52, "a Assistência Social (SDHDS) e outros parceiros envolvidos na resposta, conforme a necessidade"),
    (4, "Articulação das ZEIS", "comunidades das ZEIS atingidas", 55, "setores responsáveis por água, saúde, assistência"),
    (4, "Saúde: postos (UAPS)", "quem é atendido no posto", 47, "Reforçar o acolhimento e o acesso a água para usuários em atendimento"),
    (4, "Educação (SME)", "estudantes", 54, "Interromper atividades físicas intensas"),
    (5, "Saúde (VIGIDESASTRES) apoia", "locais de aglomeração ou mais quentes", 52, "Apoiar, quando definido pela coordenação da resposta, a instalação emergencial de tendas climatizadas e pontos públicos de hidratação"),
    (5, "Saúde (VIGIDESASTRES) apoia", "asilos, abrigos e creches municipais", 52, "ações de inspeção e suporte emergencial de saúde em asilos, abrigos e creches municipais"),
]


def analisar_protocolo() -> tuple[dict, pd.DataFrame]:
    """Confere cada trecho na página impressa e no bloco do nível (PDF = impressa + 8)."""
    reader = PdfReader(str(S3_PMF_RAW / "V01_Publicacao_Protocolo.pdf"))
    pg = {i - 8: norm(p.extract_text() or "") for i, p in enumerate(reader.pages, 1)}
    rows = []
    for nivel, quem, para, p, trecho in ACOES:
        if f"| {p}" not in pg[p]:
            raise ValueError(f"Página impressa {p} não confere")
        i = pg[p].find(trecho)
        if i < 0:
            raise ValueError(f"Trecho não está na p. {p}: {trecho}")
        marcas = re.findall(r"NC([1-5]) – ", pg[p][:i])
        if not marcas or int(marcas[-1]) != nivel:
            raise ValueError(f"Nível diferente na p. {p}: {trecho} -> {marcas[-1:]}")
        rows.append({"nivel": nivel, "quem_age": quem, "para_quem": para, "pagina_impressa": p, "trecho": trecho})
    acoes = " ".join(pg[p] for p in range(33, 57)).lower()
    todo = {p: t.lower() for p, t in pg.items()}
    sdhds = [int(re.findall(r"nc([1-5]) – ", acoes[:m.start()])[-1]) for m in re.finditer(r"assistência social", acoes)]
    pub = texto_html(RAW_DIR / "pmf_observatorio_publicacoes.html")
    resumo = {
        "paginas": len(pg),
        "primeiro_nivel_sdhds": min(sdhds),
        "primeiro_nivel_tendas": min(r["nivel"] for r in rows if "tendas" in r["trecho"]),
        "psr_paginas": [p for p, t in todo.items() if "situação de rua" in t],
        "psr_nas_acoes": acoes.count("situação de rua"),
        "omissoes": {k: sum(t.count(k) for t in todo.values()) for k in
                     ("centro pop", "pousada", "higiene cidadã", "catador", "entregador", "deficiência", "sozinh")},
        "so_um_protocolo_publicado": "Protocolo 1 3 publicações" in pub,
    }
    if resumo["psr_nas_acoes"] or any(resumo["omissoes"].values()) or not resumo["so_um_protocolo_publicado"]:
        raise ValueError(f"Premissa do protocolo mudou: {resumo}")
    return resumo, pd.DataFrame(rows)


def ler_painel() -> tuple[dict, dict]:
    t = (S3_PMF_RAW / "painel-de-calor.html").read_text(encoding="utf-8")
    dados = json.loads(re.search(r'id="calor-analise-dados"[^>]*>(.*?)</script>', t, re.S).group(1))
    vistas = json.loads(html_lib.unescape(re.search(r'data-vistas="([^"]*)"', t).group(1)))
    return dados, vistas


def analisar_utci_niveis() -> tuple[dict, pd.DataFrame]:
    """Piso e teto de dias por nível em 2026. O nível diário da cidade não é publicado como série."""
    r = PdfReader(str(S3_PMF_RAW / "Relatorio-Definicao_Niveis_Calor_Saude_Fortaleza_UTCI.pdf"))
    p3, p9 = norm(r.pages[2].extract_text()), norm(r.pages[8].extract_text())
    m = re.search(r"(\d+) de (\d+) dias municipais válidos.*?, (\d+) \([\d.]+%\) alcançaram NC3 ou superior e (\d+) dias alcançaram NC4; não houve NC5", p3)
    sim_nc2, sim_dias, sim_nc3, sim_nc4 = map(int, m.groups())
    mm = re.search(r"março \((\d+) dias\), janeiro \((\d+)\), dezembro \(\d+\), maio \((\d+)\) e fevereiro \((\d+)\)", p9)
    nc2_4meses = sum(map(int, mm.groups()))  # jan, fev, mar e mai de 2026

    # Estações no nível 4 na cópia do painel. "Desde" não tem definição pública: pode não ser sequência contínua.
    dados, vistas = ler_painel()
    hoje = date.fromisoformat(dados["hoje"])
    nc4 = sorted(({"estacao": e["apelido"].replace("Pf/ ", ""), "nivel": e["nivel"], "desde": f"20{a}-{me}-{d} {h}"}
                  for e in vistas["agora"] if e["nivel"] == 4
                  for d, me, a, h in [re.search(r"(\d\d)/(\d\d)/(\d\d) - (\d\d:\d\d)", e["desde"]).groups()]), key=lambda x: (x["desde"], x["estacao"]))
    ini_cidade = date.fromisoformat(nc4[1]["desde"][:10])  # a cidade exige 2 estações
    nc4_ate_28 = (hoje - ini_cidade).days
    nivel_ano = {x["id"]: x["nivel"] for x in dados["rankings"]["media"]["ano"]}

    df = pd.read_csv(S3_UTCI_CSV)
    dias = int(df["date"].nunique())
    acima46 = int((df["utci_maxima"] > 46).sum())
    if acima46 or max(nivel_ano.values()) >= 5:
        raise ValueError("Houve nível 5: rever as fichas")

    picos = {e: {date.fromisoformat(d): x for d, x in zip(g["date"], g["utci_maxima"])} for e, g in df.groupby("estacao_id")}

    def teto(prev: int, movel: bool) -> dict[int, int]:
        """Dias com 2+ estações que PODERIAM estar no nível n ou acima, usando o pico do dia.

        prev: dias anteriores exigidos no nível 4. movel: janela de 24 h que anda (painel); cada bloco toca
        dois dias do calendário, e vale o maior pico. Dia anterior sem dado conta como quente: é um teto."""
        cont = {n: defaultdict(int) for n in (2, 3, 4)}
        for g in picos.values():
            def bloco(d, k):
                return max(g.get(d - timedelta(i), 99.0) for i in ((k, k + 1) if movel else (k,)))
            for d in g:
                n4 = bloco(d, 0) >= 40 and all(bloco(d, k) >= 38 for k in range(1, prev + 1))
                n3 = n4 or (bloco(d, 0) >= 38 and all(bloco(d, k) >= 38 for k in (1, 2)))
                for n, sim in ((4, n4), (3, n3), (2, n3 or bloco(d, 0) >= 38)):
                    cont[n][d] += sim
        return {n: sum(x >= 2 for x in c.values()) for n, c in cont.items()}

    t2, t3 = teto(2, False), teto(3, True)
    base = "2026-01-01 a 2026-12-28"
    rows = [
        {"nivel": "2 ou mais", "periodo": base, "piso_dias": nc2_4meses + nc4_ate_28, "teto_regra_pdf_2_dias": t2[2], "teto_regra_painel_janela_movel": t3[2]},
        {"nivel": "3 ou mais", "periodo": base, "piso_dias": nc4_ate_28, "teto_regra_pdf_2_dias": t2[3], "teto_regra_painel_janela_movel": t3[3]},
        {"nivel": "4 ou mais", "periodo": base, "piso_dias": nc4_ate_28, "teto_regra_pdf_2_dias": t2[4], "teto_regra_painel_janela_movel": t3[4]},
        {"nivel": "5", "periodo": base, "piso_dias": 0, "teto_regra_pdf_2_dias": 0, "teto_regra_painel_janela_movel": 0},
    ]
    resumo = {
        "sim_dias": sim_dias, "sim_nc2": sim_nc2, "sim_nc3": sim_nc3, "sim_nc4": sim_nc4,
        "dias": dias, "registros": len(df), "estacoes": int(df["estacao_id"].nunique()),
        "max": float(df["utci_maxima"].max()), "piso_nc2": nc2_4meses + nc4_ate_28, "teto_nc2": t2[2],
        "teto4_pdf": t2[4], "nc4_estacoes": nc4, "nc4_inicio": ini_cidade, "nc4_hoje": hoje,
    }
    return resumo, pd.DataFrame(rows)


MESES = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()


def data_publicada(nome: str) -> date:
    """Data de publicação lida na própria página; o ano tem de bater com o nome do arquivo."""
    d, m, a = re.search(r"(\d{1,2}) de (\w+) de (\d{4}) em Fortaleza", texto_html(RAW_DIR / nome)).groups()
    if f"_{a}." not in nome:
        raise ValueError(f"{nome} foi publicado em {a}")
    return date(int(a), MESES.index(m.lower()) + 1, int(d))


def ler_avisos() -> dict:
    """O que a Prefeitura anunciou aberto em feriados. Só o Carnaval e o Natal são de 2026; o 1º de maio é de 2025."""
    arq = {"carnaval": "pmf_aviso_carnaval_2026.html", "1maio": "pmf_aviso_1maio_2025.html", "natal": "pmf_aviso_natal_2026.html"}
    t = {k: texto_html(RAW_DIR / a) for k, a in arq.items()}
    pub = {k: data_publicada(a) for k, a in arq.items()}
    for src in FONTES_EXTERNAS:
        if src["filename"] in arq.values() and data_publicada(src["filename"]).strftime("(%d/%m/%Y)") not in src["nome"]:
            raise ValueError(f"Data de publicação errada no nome da fonte: {src['id']}")
    abre = {"carnaval": len(set(re.findall(r"Pousada Social (II?) .{0,120}?Diariamente, das 20h às 7h", t["carnaval"]))) == 2,
            "natal": "permanecerão em funcionamento as Pousadas Sociais" in t["natal"]}
    hig = len(set(re.findall(r"Higiene Cidadã (\d).{0,90}?Funcionamento diário, das 8h às 17h", t["carnaval"])))
    confere = [
        re.search(r"não funcionam.{0,330}Centros Pop", t["carnaval"]),
        "sopa (16h), banho" in t["carnaval"],
        re.search(r"Refeitório Social.{0,200}Funcionamento de segunda a sexta-feira", t["1maio"]),
        "Higiene Cidadã" not in t["natal"],
    ]
    if not (all(confere) and all(abre.values()) and all(pub[k].year == 2026 for k in abre)):
        raise ValueError("Avisos de feriado mudaram")
    vagas = int(re.search(r"Capacidade para (\d+) hospedagens", texto_html(RAW_DIR / "sdhds_populacao_situacao_rua.html")).group(1))
    ec = texto_html(RAW_DIR / "opovo_estacao_cuidado_2024.html")
    if "segunda a sexta, das 8 às 17 horas; aos sábados, das 8 às 12 horas. Aos domingos, apenas o local para banho" not in ec:
        raise ValueError("Horário da Estação do Cuidado mudou")
    return {"pousada_feriados": sum(abre.values()), "pousada_vagas": vagas, "higiene_carnaval": hig,
            "pub_carnaval": pub["carnaval"], "pub_natal": pub["natal"],
            "estacao_dia": int(re.search(r"capacidade para (\d+) atendimentos diários", ec).group(1))}


def analisar_suas_e_sdhds() -> tuple[dict, pd.DataFrame, pd.DataFrame]:
    """Extrai dados agregados de Centros POP (Censo SUAS 2025 + RMA 2025),
    Acolhimento (Censo SUAS 2025) e horários agregados do cadastro SDHDS (fev/2024).
    Nenhum endereço ou nome pessoal é exportado."""
    # 1. Censo SUAS 2025 - Centro POP
    with zipfile.ZipFile(RAW_DIR / "censo_suas_2025_centro_pop.zip") as zf:
        csv_name = [n for n in zf.namelist() if "dados_gerais.csv" in n.lower()][0]
        text = zf.read(csv_name).decode("utf-8-sig", errors="replace")
        delim = ";" if text.splitlines()[0].count(";") > 5 else ","
        cpop_rows = [r for r in csv.DictReader(io.StringIO(text), delimiter=delim) if str(r.get("IBGE", "")).startswith("230440")]

    n_cpop = len(cpop_rows)
    cpop_5d_8h = sum(1 for r in cpop_rows if "5 dias" in (r.get("q2_1") or "") and "8 horas" in (r.get("q2_2") or ""))
    cpop_chuveiros = sum(int(float(r.get("q6_9") or 0)) for r in cpop_rows)
    cpop_bebedouro = sum(1 for r in cpop_rows if (r.get("q8_16") or "").strip().lower() == "sim")
    cpop_bebedouro_aberto = sum(1 for r in cpop_rows if (r.get("q8_16_1") or "").strip().lower() == "sim")  # disponível aos usuários (manual, p. 10)
    cpop_acess_abnt = sum(
        1 for r in cpop_rows
        if all("sim" in (r.get(f"q7_{k}") or "").lower() for k in (1, 2, 3, 4))
    )
    cpop_sem_acess = sum(
        1 for r in cpop_rows
        if all("não possui" in (r.get(f"q7_{k}") or "").lower() for k in (1, 2, 3, 4))
    )
    cpop_abord_noturna = sum(1 for r in cpop_rows if "ambos" in (r.get("q23") or "").lower() or "noturno" in (r.get("q23") or "").lower())

    # 2. RMA 2025. Na base tratada, o MDS apaga o Bloco I de quem passa de 2.000 pessoas no mês:
    #    somar os meses em que só uma unidade ficou subestima. A faixa usa o informado (base original), com a ressalva.
    wb = openpyxl.load_workbook(RAW_DIR / "rma_2025_centro_pop.xlsx", read_only=True, data_only=True)
    it = wb["Base tratada"].iter_rows(values_only=True)
    hdr = next(it)
    rma = pd.DataFrame([dict(zip(hdr, r)) for r in it if str(r[hdr.index("IBGE")]) == "230440"])
    for c in ("mes", "a1", "a1_original", "e1"):
        rma[c] = pd.to_numeric(rma[c])
    df_rma = rma.groupby("mes").agg(unidades_na_base_tratada=("a1", "count"), pessoas_base_tratada=("a1", "sum"),
                                    pessoas_base_original=("a1_original", "sum"), pessoas_abordadas=("e1", "sum")).astype(int).reset_index()
    df_rma = df_rma.rename(columns={"mes": "mes_2025"})

    # 3. Censo SUAS 2025 - Acolhimento (agregado por público, ZERO endereços)
    with zipfile.ZipFile(RAW_DIR / "censo_suas_2025_acolhimento.zip") as zf:
        csv_name = [n for n in zf.namelist() if "dados_gerais.csv" in n.lower()][0]
        text = zf.read(csv_name).decode("utf-8-sig", errors="replace")
        delim = ";" if text.splitlines()[0].count(";") > 5 else ","
        ac_rows = [r for r in csv.DictReader(io.StringIO(text), delimiter=delim) if str(r.get("IBGE", "")).startswith("230440")]

    def to_int(val) -> int:
        try:
            return int(float(str(val).replace(",", ".").strip()))
        except Exception:
            return 0

    adultos = [r for r in ac_rows if "adultos e fam" in (r.get("q1_1") or "").lower()]
    ad_unid = len(adultos)
    ad_vagas = sum(to_int(r.get("q10")) for r in adultos)
    ad_atual = sum(to_int(r.get("q11")) for r in adultos)
    ad_superlot = sum(1 for r in adultos if to_int(r.get("q11")) > to_int(r.get("q10")) > 0)
    ad_bebed = sum(1 for r in adultos if (r.get("q48_22") or "").strip().lower() == "sim")
    ad_vent = sum(1 for r in adultos if (r.get("q48_20") or "").strip().lower() == "sim")
    ad_ac = sum(1 for r in adultos if (r.get("q48_21") or "").strip().lower() == "sim")
    ad_psr_mod = sum(1 for r in adultos if "população de rua" in (r.get("q1_2") or "").lower())
    ad_psr_vagas = sum(to_int(r.get("q10")) for r in adultos if "população de rua" in (r.get("q1_2") or "").lower())

    idosos_ac = [r for r in ac_rows if "pessoas idosas" in (r.get("q1_1") or "").lower()]
    pcd_ac = [r for r in ac_rows if "defici" in (r.get("q1_1") or "").lower()]

    # 4. SDHDS fev/2024 CSV (somente contagem agregada por categoria e regime de horário — SEM nomes ou endereços)
    sdhds_txt = (RAW_DIR / "pmf_sdhds_equipamentos_2024.csv").read_bytes().decode("cp1252", errors="replace")
    sdhds_rows = list(csv.reader(io.StringIO(sdhds_txt), delimiter=";"))
    abrigos_24h = 0
    vagas_abrigos_24h = 0
    refeitorio_diario = 0
    convivencia_fds = 0
    convivencia_vagas = higiene_vagas = 0
    higiene_cidada_unid = 0
    central_vagas_seg_sex = 0
    for r in sdhds_rows:
        c0 = (r[0] if len(r) > 0 else "").strip().replace("\n", " ").lower()
        c5 = (r[5] if len(r) > 5 else "").strip().replace("\n", " ").lower()
        c6 = (r[6] if len(r) > 6 else "").strip().replace("\n", " ").lower()
        if ("abrigo inst" in c0 or "casa de passagem" in c0) and "24 horas" in c5:
            abrigos_24h += 1
            m_v = re.search(r"(\d+)\s*vagas", c6)
            if m_v:
                vagas_abrigos_24h += int(m_v.group(1))
        if "refeitório social" in c0 and "diariamente" in c5:
            refeitorio_diario += 1
        if "centro de convivência para população em situação de rua" in c0 and "sábado e domingo" in c5:
            convivencia_fds += 1
            convivencia_vagas = int(re.search(r"\d+", c6).group())
        if "higiene cidadã" in c0:
            higiene_cidada_unid += 1
            higiene_vagas = int(re.search(r"\d+", c6).group())  # total das três
        if "central de vagas" in c0 and "segunda" in c5:
            central_vagas_seg_sex += 1

    avisos = ler_avisos()

    resumo_tabela = [
        {"servico": "Centro POP", "fonte": "Censo SUAS 2025", "unidades": n_cpop, "vagas_ou_capacidade": cpop_chuveiros, "unidade_cap": "banheiros com chuveiro", "horario_resumo": "5 dias/sem., 8h/dia (1 unid. faz abordagem noturna)", "acessibilidade_ou_infra": f"{cpop_acess_abnt}/2 ABNT completa; bebedouro: {cpop_bebedouro}/2 têm, {cpop_bebedouro_aberto}/2 abre aos usuários"},
        {"servico": "Acolhimento Adultos e Famílias (total)", "fonte": "Censo SUAS 2025", "unidades": ad_unid, "vagas_ou_capacidade": ad_vagas, "unidade_cap": "vagas", "horario_resumo": f"{ad_atual} acolhidos na coleta ({ad_superlot} unid. acima da capacidade)", "acessibilidade_ou_infra": f"{ad_bebed}/8 bebedouro; {ad_vent}/8 ventilador; {ad_ac}/8 ar-condicionado"},
        {"servico": "Abrigos/Casa de Passagem PSR 24h", "fonte": "SDHDS CKAN fev/2024", "unidades": abrigos_24h, "vagas_ou_capacidade": vagas_abrigos_24h, "unidade_cap": "vagas/dia", "horario_resumo": "24 horas", "acessibilidade_ou_infra": "Acesso via Central de Vagas (seg-sex 8h-17h no cadastro 2024)"},
        {"servico": "Refeitório Social", "fonte": "SDHDS CKAN fev/2024", "unidades": refeitorio_diario, "vagas_ou_capacidade": "", "unidade_cap": "demanda espontânea", "horario_resumo": "Diariamente no cadastro de 2024, com sopa até 17h30; seg-sex no aviso de 1º de maio de 2025", "acessibilidade_ou_infra": "As fontes divergem"},
        {"servico": "Centro de Convivência PSR", "fonte": "SDHDS CKAN fev/2024", "unidades": convivencia_fds, "vagas_ou_capacidade": convivencia_vagas, "unidade_cap": "vagas/dia", "horario_resumo": "Seg-sex 8h-19h; sáb e dom 8h-12h", "acessibilidade_ou_infra": "Fecha ao meio-dia no fim de semana"},
        {"servico": "Espaços Higiene Cidadã", "fonte": "Aviso PMF de Carnaval de 2026; vagas: SDHDS fev/2024", "unidades": avisos["higiene_carnaval"], "vagas_ou_capacidade": higiene_vagas, "unidade_cap": f"vagas/dia (total de {higiene_cidada_unid} unidades, em 2024)", "horario_resumo": "Todos os dias, 8h-17h, no Carnaval de 2026; seg-sex em 2 das 3 unidades no cadastro de 2024", "acessibilidade_ou_infra": "Banho, kits, almoço às 11h e sopa às 16h; o aviso de Natal de 2026 não cita o serviço"},
        {"servico": "Pousadas Sociais", "fonte": "Avisos PMF de Carnaval e Natal de 2026; vagas: página SDHDS sem data", "unidades": 2, "vagas_ou_capacidade": avisos["pousada_vagas"], "unidade_cap": "pernoites", "horario_resumo": "Todos os dias, 20h-7h", "acessibilidade_ou_infra": "Só adultos, por ordem de chegada"},
        {"servico": "Estação do Cuidado (Estado)", "fonte": "O POVO, 02/10/2024; páginas do Estado bloqueadas (HTTP 403) em 30/12/2026", "unidades": 1, "vagas_ou_capacidade": avisos["estacao_dia"], "unidade_cap": "atendimentos/dia", "horario_resumo": "Seg-sex 8h-17h; sáb 8h-12h; dom só banho", "acessibilidade_ou_infra": "Horário da imprensa em 2024, sem confirmação oficial"},
        {"servico": "Acolhimento Idosos (ILPIs)", "fonte": "Censo SUAS 2025", "unidades": len(idosos_ac), "vagas_ou_capacidade": sum(to_int(r.get("q10")) for r in idosos_ac), "unidade_cap": "vagas", "horario_resumo": f"{sum(to_int(r.get('q11')) for r in idosos_ac)} acolhidos na coleta", "acessibilidade_ou_infra": "Alta complexidade"},
        {"servico": "Acolhimento Adultos com Deficiência", "fonte": "Censo SUAS 2025", "unidades": len(pcd_ac), "vagas_ou_capacidade": sum(to_int(r.get("q10")) for r in pcd_ac), "unidade_cap": "vagas", "horario_resumo": f"{sum(to_int(r.get('q11')) for r in pcd_ac)} acolhidos na coleta", "acessibilidade_ou_infra": "Alta complexidade"},
    ]

    resumo = {
        "n_cpop": n_cpop,
        "cpop_5d_8h": cpop_5d_8h,
        "cpop_chuveiros": cpop_chuveiros,
        "cpop_bebedouro": cpop_bebedouro,
        "cpop_acess_abnt": cpop_acess_abnt,
        "cpop_sem_acess": cpop_sem_acess,
        "cpop_abord_noturna": cpop_abord_noturna,
        "rma_descartados": int((df_rma["unidades_na_base_tratada"] < n_cpop).sum()),
        "rma_min": int(df_rma["pessoas_base_original"].min()),
        "rma_max": int(df_rma["pessoas_base_original"].max()),
        **avisos,
        "acolhimento_adultos_unid": ad_unid,
        "acolhimento_adultos_vagas": ad_vagas,
        "acolhimento_adultos_atual": ad_atual,
        "acolhimento_adultos_superlot": ad_superlot,
        "acolhimento_adultos_bebedouro": ad_bebed,
        "acolhimento_adultos_ventilador": ad_vent,
        "acolhimento_adultos_ar": ad_ac,
        "acolhimento_psr_mod_unid": ad_psr_mod,
        "acolhimento_psr_mod_vagas": ad_psr_vagas,
        "sdhds_abrigos_24h": abrigos_24h,
        "sdhds_vagas_abrigos_24h": vagas_abrigos_24h,
        "sdhds_refeitorio_diario": refeitorio_diario,
        "sdhds_convivencia_fds": convivencia_fds,
        "sdhds_higiene_cidada_unid": higiene_cidada_unid,
        "sdhds_central_vagas_seg_sex": central_vagas_seg_sex,
    }
    return resumo, pd.DataFrame(resumo_tabela), df_rma


def analisar_psr_cadunico() -> tuple[dict, pd.DataFrame, pd.DataFrame]:
    """Censo municipal de 2021, CadÚnico 2012-2021 e CadÚnico de dez/2025."""
    with zipfile.ZipFile(RAW_DIR / "obpoprua_fortaleza.zip") as zf:
        wb = openpyxl.load_workbook(io.BytesIO(zf.read("serie_historica_cadastro.xlsx")), read_only=False, data_only=True)
        ws = wb.active
        rows_c = [list(r) for r in ws.iter_rows(values_only=True) if any(x is not None for x in r)]

    by_yr = defaultdict(lambda: {"total_psr": 0, "atualizado_ate_24m": 0, "desatualizado_mais_24m": 0, "max_meses_sem_atualizar": 0})
    for rr in rows_c[1:]:
        meses, freq, ano = rr[1], rr[2], str(rr[3])
        if meses is None or freq is None:
            continue
        m = int(float(meses))
        f = int(float(freq))
        by_yr[ano]["total_psr"] += f
        if m <= 24:
            by_yr[ano]["atualizado_ate_24m"] += f
        else:
            by_yr[ano]["desatualizado_mais_24m"] += f
        by_yr[ano]["max_meses_sem_atualizar"] = max(by_yr[ano]["max_meses_sem_atualizar"], m)

    out_rows = []
    for yr in sorted(by_yr):
        d = by_yr[yr]
        pct = round(100.0 * d["desatualizado_mais_24m"] / d["total_psr"], 1) if d["total_psr"] else 0.0
        out_rows.append({"ano": int(yr), **d, "pct_desatualizado_mais_24m": pct})
    df_ob = pd.DataFrame(out_rows)

    r21 = df_ob.loc[df_ob["ano"] == 2021].iloc[0]
    pdf = PdfReader(str(RAW_DIR / "censo_municipal_psr_2021.pdf"))
    p18 = norm(pdf.pages[17].extract_text())
    censo = int(re.search(r"contou ([\d.]+) pessoas em situação de rua", p18).group(1).replace(".", ""))
    inf = texto_html(RAW_DIR / "obpoprua_cnmp_ceara_dez2025.html")
    cad25 = int(re.search(r"Fortaleza Metropolitana de Fortaleza Fortaleza (\d+) ", inf).group(1))
    contagens = pd.DataFrame([
        {"contagem": "Censo municipal", "referencia": "19 a 23/07/2021", "pessoas": censo, "como_conta": "Equipes nas ruas e abrigos, em cinco noites, a partir das 21h"},
        {"contagem": "Cadastro Único", "referencia": "2021", "pessoas": int(r21["total_psr"]), "como_conta": "Cadastros acumulados, inclusive os sem atualização há mais de 24 meses"},
        {"contagem": "Cadastro Único", "referencia": "dez/2025", "pessoas": cad25, "como_conta": "Cadastros acumulados"},
    ])
    resumo = {"censo21": censo, "cad21": int(r21["total_psr"]), "cad21_velho": int(r21["desatualizado_mais_24m"]), "cad25": cad25}
    return resumo, df_ob, contagens


def build_fichas(proto: dict, utci: dict, suas: dict, psr: dict, manifest: dict) -> list[dict]:
    por_extenso = {2: "duas", 3: "três", 4: "quatro", 5: "cinco", 6: "seis"}
    d1, hoje = utci["nc4_inicio"].strftime("%d/%m"), utci["nc4_hoje"].strftime("%d/%m/%Y")
    n4 = len(utci["nc4_estacoes"])
    antigas = sum(date.fromisoformat(e["desde"][:10]) <= utci["nc4_inicio"] for e in utci["nc4_estacoes"])

    def ficha(n, frase, valor, unidade, periodo, tipo, forca, limite, fonte, ressalva, dados):
        if len(ressalva) > 90:
            raise ValueError(f"Ficha {n}: ressalva com {len(ressalva)} letras")
        src = manifest[fonte]
        return {"id": f"S4-SOCIAL-{n:02d}", "capitulo": 3, "frase": frase, "valor": valor, "unidade": unidade,
                "periodo": periodo, "lugar": "Fortaleza", "tipo": tipo, "forca": forca, "limite": limite,
                "fonte_nome": src["nome"], "fonte_url": src["url"], "consulta": CONSULTA_DATA,
                "licenca": src["licenca"], "ressalva_curta": ressalva, "dados": f"data/sprint4/social/{dados}"}

    return [
        ficha(1,
              f"O protocolo de calor põe quem vive na rua entre os grupos prioritários, mas nenhuma ação dos cinco níveis cita esse grupo. "
              f"A assistência social só aparece no nível {proto['primeiro_nivel_sdhds']}, chamada pela Saúde \"conforme a necessidade\". "
              f"Tendas e água em pontos públicos ficam para o nível {proto['primeiro_nivel_tendas']}, e só se a coordenação decidir.",
              proto["primeiro_nivel_sdhds"], "primeiro nível em que a assistência social aparece", "Versão V01, nov/2026",
              "OBSERVADO", "Forte: texto das 66 páginas, com trecho e página conferidos.",
              "Mostra só o que está escrito, não o que foi feito. O nível 3 prevê medidas para \"públicos prioritários\" em geral (p. 28), sem dizer quais para quem vive na rua. Figuras podem ter escapado da busca.",
              "pmf_protocolo_v01", "Escolas têm água prevista já no nível 1. É o que está escrito, não o que foi feito.",
              "protocolo_niveis_acoes.csv"),
        ficha(2,
              f"Em {hoje}, o painel da Prefeitura mostrava {por_extenso[n4]} estações no nível 4; bastam duas para a cidade estar nele. "
              f"{por_extenso[antigas].capitalize()} marcavam esse nível desde {d1} ou antes. Nele, o protocolo prevê articular a assistência social, \"conforme a necessidade\".",
              n4, "estações no nível 4", f"{hoje}, 16h27",
              "OBSERVADO", "Moderada: leitura direta de uma cópia do painel; ele não explica se a marca \"Desde\" admite interrupção.",
              "A imprensa noticiou a entrada no nível em 26/12; não há série oficial para conferir. É o nível medido, não a resposta decretada.",
              "pmf_painel_calor", "Nível medido. O painel não mostra se a resposta foi acionada.",
              "painel_estacoes_nivel4.csv"),
        ficha(3,
              f"O nível 5, o das tendas e da água em pontos públicos, não ocorreu em nenhum dos {utci['dias']} dias medidos de 2026: "
              f"o pico foi de {br(utci['max'], 1)} °C de sensação térmica, e o nível exige mais de 46 °C por 2 horas.",
              0, "dias no nível 5", "01/01 a 28/12/2026", "CALCULADO",
              "Forte: nem o pico de 10 minutos passou de 46 °C, em nenhuma das duas regras.",
              f"A coordenação pode acionar o nível sem esse calor. Para o nível 4, faltam série oficial e dado horário. Pela regra do PDF, foram no máximo {utci['teto4_pdf']} dias, contando dia sem dado como quente.",
              "pmf_utci_diario_2026", "O protocolo é de novembro: antes disso, a conta é retroativa.",
              "utci_niveis_2026_e_simulacao.csv"),
        ficha(4,
              f"Os {suas['n_cpop']} Centros POP abrem 5 dias por semana, 8 horas por dia, e somam {suas['cpop_chuveiros']} banheiros com chuveiro. "
              f"Um deles informa não ter rampa, rota acessível nem banheiro adaptado. Em 2025, as duas unidades informaram "
              f"de {br(suas['rma_min'])} a {br(suas['rma_max'])} pessoas atendidas por mês; o MDS descartou {por_extenso[suas['rma_descartados']]} desses meses de uma delas, por passar do limite de checagem.",
              suas["n_cpop"], "Centros POP", "2025", "OBSERVADO",
              "Forte para horário e estrutura; moderada para atendimentos, por causa dos meses descartados.",
              "Atendimento não é vaga: não calcule déficit. A mesma pessoa pode contar nas duas unidades e em vários meses.",
              "censo_suas_2025_cpop", "Há outros serviços à noite e no fim de semana (ficha 05).",
              "rma_centro_pop_2025.csv"),
        ficha(5,
              "Quando o Centro POP fecha, há pernoite: as Pousadas Sociais recebem adultos todas as noites, das 20h às 7h, segundo a Prefeitura. "
              "Ela anunciou que abririam no Carnaval e no Natal de 2026.",
              suas["pousada_feriados"], "feriados de 2026 com pernoite anunciado", "Carnaval e Natal de 2026", "OBSERVADO",
              f"Moderada: dois avisos oficiais, de {suas['pub_carnaval']:%d/%m} e {suas['pub_natal']:%d/%m/%Y}; é o anúncio, não a contagem de quem dormiu lá.",
              f"Não mostra se sobrou vaga ou se alguém ficou de fora. A página da SDHDS fala em {suas['pousada_vagas']} pernoites, sem data. O aviso de Natal não dá horário nem cita a Higiene Cidadã: isso não prova que fechou.",
              "pmf_aviso_carnaval_2026", "É o anúncio oficial. Não sabemos se faltou vaga.",
              "rede_psr_suas_sdhds_2025.csv"),
        ficha(6,
              f"Quantas pessoas vivem na rua depende de como se conta. Em 2021, o censo da Prefeitura achou {br(psr['censo21'])} em cinco noites; "
              f"o Cadastro Único tinha {br(psr['cad21'])}, das quais {br(psr['cad21_velho'])} sem atualizar os dados havia mais de dois anos. Em dezembro de 2025, o cadastro somava {br(psr['cad25'])}.",
              psr["cad25"], "pessoas em situação de rua no Cadastro Único", "dez/2025", "OBSERVADO",
              "Moderada: as três contagens vêm de fonte primária, mas usam métodos diferentes.",
              "Não diga que a população de rua quadruplicou desde o censo: são métodos diferentes, e mais gente pode ter sido cadastrada. Não há número primário de 2026.",
              "obpoprua_cnmp_2025", "Censo e cadastro medem coisas diferentes. Não subtraia um do outro.",
              "contagens_psr.csv"),
    ]


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    manifest = ensure_raw_files()

    proto, df_matriz = analisar_protocolo()
    utci, df_utci = analisar_utci_niveis()
    suas, df_rede, df_rma = analisar_suas_e_sdhds()
    psr, df_psr, df_cont = analisar_psr_cadunico()

    # Salvar CSVs agregados publicáveis (sem dados pessoais ou endereços sigilosos)
    df_matriz.to_csv(DATA_DIR / "protocolo_niveis_acoes.csv", index=False, encoding="utf-8")
    df_utci.to_csv(DATA_DIR / "utci_niveis_2026_e_simulacao.csv", index=False, encoding="utf-8")
    df_rede.to_csv(DATA_DIR / "rede_psr_suas_sdhds_2025.csv", index=False, encoding="utf-8")
    df_rma.to_csv(DATA_DIR / "rma_centro_pop_2025.csv", index=False, encoding="utf-8")
    df_psr.to_csv(DATA_DIR / "cadunico_psr_fortaleza_2012_2021.csv", index=False, encoding="utf-8")
    df_cont.to_csv(DATA_DIR / "contagens_psr.csv", index=False, encoding="utf-8")
    pd.DataFrame(utci["nc4_estacoes"]).to_csv(DATA_DIR / "painel_estacoes_nivel4.csv", index=False, encoding="utf-8")

    fichas = build_fichas(proto, utci, suas, psr, manifest)
    (DATA_DIR / "fichas.json").write_text(json.dumps(fichas, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    manifest["_construcao"] = {
        "modelos": ["Gemini (primeira versão)", "Claude Opus 5.6 (fechamento e correção depois da auditoria)"],
        "auditoria": "Claude Opus 5.6, outra sessão: reports/auditoria/AUDIT_S4_social.md",
        "data": "2026-12-30",
        "correcoes": [
            "B1: o aviso de 1º de maio é de 2025, não de 2026. Arquivo e fonte renomeados; ficha 05 conta dois feriados.",
            "B2: ficha 02 não afirma mais dias seguidos; conta as estações no nível 4 em 29/12/2026.",
            "R1: ficha 01 cita os públicos prioritários do nível 3 (p. 28).",
            "R2: teto da regra do painel refeito com janela móvel (o painel fala em \"blocos consecutivos de 24 horas\"); dia anterior sem dado conta como quente. Dá 132 (PDF) e 186 (painel), não os 129 e 146 do laudo.",
            "R3: ficha 04 usa os doze meses informados e avisa do descarte.",
            "R4: entrou a Estação do Cuidado, do Estado, pela imprensa; ceara.gov.br e sps.ce.gov.br devolveram HTTP 403.",
            "R5: o teste refaz todas as colunas dos CSVs e confere todo número e data das fichas e do report.",
            "M2: bebedouro do Centro POP separa ter e abrir aos usuários.",
            "Ficha 07 (construção) retirada, com seu CSV e sua fonte: não mede trabalho ao sol.",
        ],
    }
    (DATA_DIR / "manifesto.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"OK: Gerados manifesto.json, {len(list(DATA_DIR.glob('*.csv')))} CSVs agregados e fichas.json ({len(fichas)} fichas).")
    for f in fichas:
        print(f"  {f['id']}: valor={f['valor']} | ressalva({len(f['ressalva_curta'])}c)={f['ressalva_curta']}")


if __name__ == "__main__":
    main()

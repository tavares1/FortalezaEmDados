# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Escreve fichas.json e reports/sprint4/chuva.md da frente chuva (Sprint 4).

Todo numero vem dos CSVs publicados e de resumo_analise.json, gerados por 02_analisar.py.
Palavras como "todas" e "nenhuma" so saem se o dado permitir (ver os asserts).
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DADOS = ROOT / "data" / "sprint4" / "chuva"
REPORT = ROOT / "reports" / "sprint4" / "chuva.md"
PASTA = "data/sprint4/chuva"
CONSULTA = "2026-12-29"
MESES = ["", "janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
         "agosto", "setembro", "outubro", "novembro", "dezembro"]


def ler(nome: str) -> list[dict[str, str]]:
    with (DADOS / nome).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def mil(n: float | str) -> str:
    return f"{int(float(n)):,}".replace(",", ".")


def dec(x: float | str, casas: int = 1) -> str:
    return f"{float(x):.{casas}f}".replace(".", ",")


def main() -> None:
    r = json.loads((DADOS / "resumo_analise.json").read_text("utf-8"))
    oc, li, ch, bu, ma, es = (r[k] for k in (
        "1_ocorrencias", "2_limpezas", "3_chuva_extrema", "4_bueiros", "5_erro_009", "6_esgoto_sinisa"))
    picos = ler("picos_chamados_por_ano.csv")
    ano = {x["ano"]: x for x in ler("limpeza_por_ano.csv")}
    secas = ler("chuva_forte_quadras_secas.csv")
    sit = {x["situacao"]: x["locais"] for x in ler("situacao_canais_lagoas.csv")}
    esg = es["fortaleza"]
    p3, posto = ch["painel_3postos_constante"], ch["por_posto_constante"]
    ordem = oc["orc_ordem_contagem"]
    a24, a25, a26 = ano["2024"], ano["2025"], ano["2026"]
    quintos = bu["pct_por_quinto"]
    outros = [v for k, v in quintos.items() if k != "Q5_maior_renda"]
    tipos = oc["orc_tipologia_2025_2026"]
    queda = dec(abs(li["orc_var_2026_vs_2025_pct"]))

    # As palavras das frases dependem destes fatos
    assert oc["copdc_2025_desab_conj_fev"] > oc["copdc_2025_alagamento_fev"]
    assert int(a26["conclusoes_out_dez"]) == 0
    assert p3["secas_com_50mm_algum"] == p3["secas_validas"]
    assert es["capitais_factiveis_zero"] == 1
    assert esg["economias_factiveis"] == esg["economias_factiveis_com_tratamento"]
    assert min(outros) > quintos["Q5_maior_renda"]

    f1 = (f"Em 2025, {oc['copdc_2025_alagamento_fev']} dos {oc['copdc_2025_alagamento']} chamados de alagamento vieram em "
          f"fevereiro. Os de desabamento e risco de desabamento já eram {oc['copdc_2025_desab_conj_fev']} naquele mês, "
          f"chegaram a {oc['copdc_2025_desab_conj_mar']} em março e somaram {dec(oc['copdc_2025_desab_conj_pct'])}% de "
          f"todos os chamados do ano.")
    f1_ordem = (f"O pico de alagamento veio antes do pico de risco de desabamento em {ordem['antes']} dos "
                f"{len(oc['orc_anos_completos'])} anos, no mesmo mês em {ordem['mesmo mes']} e depois em {ordem['depois']}.")
    f2 = (f"Até 29 de dezembro, as limpezas concluídas de canais e lagoas caíram de {li['orc_2025_ate_29dez']} em 2025 "
          f"para {li['orc_2026_ate_29dez']} em 2026, queda de {queda}%. Nenhuma conclusão aparece de outubro a dezembro "
          f"de 2026, mas {sit['em_andamento']} locais estavam em andamento. Em 29/12, {sit['prazo_vencido']} de "
          f"{a26['locais_cadastrados']} tinham prazo vencido.")
    f3 = (f"Em 2025, {a25['locais_com_conclusao']} de {a25['locais_cadastrados']} canais e lagoas tiveram ao menos uma "
          f"limpeza concluída. Das {a25['conclusoes']} limpezas, {a25['conclusoes_jan']} terminaram em janeiro e "
          f"{a25['conclusoes_fev_mai']} entre fevereiro e maio, já na estação chuvosa.")
    f4 = (f"Ano seco também tem chuva forte. Nas {p3['secas_validas']} estações chuvosas secas em que os mesmos 3 postos "
          f"mediram, entre {p3['periodo'].replace('-', ' e ')}, todas tiveram dia de 50 mm ou mais, e "
          f"{p3['secas_com_100mm_algum']} tiveram dia de 100 mm ou mais em algum posto.")
    f5 = (f"Em 2022, {dec(bu['pct_sem_bueiro_setores'], 0)}% dos moradores de Fortaleza ({mil(bu['sem_bueiro_setores'])} "
          f"pessoas) viviam em trecho de rua sem bueiro ou boca de lobo. Nas favelas e comunidades urbanas eram "
          f"{dec(bu['favela_pct_sem_bueiro'], 0)}%. Nos setores de maior renda eram {dec(quintos['Q5_maior_renda'], 0)}%; "
          f"nos outros 4 grupos de renda, de {dec(min(outros), 0)}% a {dec(max(outros), 0)}%.")
    f7 = (f"Em 2023, {mil(esg['economias_factiveis'])} casas, comércios e outros imóveis ou unidades de Fortaleza tinham "
          f"rede de esgoto com tratamento à disposição, mas não estavam ligados. Eram "
          f"{dec(esg['pct_factiveis_sobre_disponivel'])}% dos {mil(esg['economias_rede_disponivel_total'])} com rede "
          f"disponível.")
    f7_capitais = f"{es['capitais_factiveis_vazio']} capitais não informaram e uma informou zero."
    f6 = (f"Há dados abertos sobre onde alaga, mas parciais: marcações de 2019 no Pirambu ({ma['pirambu_features']} pontos, "
          f"{ma['pirambu_sem_descricao']} sem descrição) e no Lagamar ({ma['lagamar_features']} áreas), e o mapa de "
          f"chamados do Observatório, desde 2017. Não achamos mapa das áreas alagáveis da cidade toda.")

    def pst(n: str) -> str:
        return f"{posto[n]['secas_com_100mm']} de {posto[n]['secas_validas']}"

    por_posto = f"Pici {pst('PICI')}, Castelão {pst('CASTELAO')}, Água Fria {pst('AGUA FRIA')}"
    lic_obs = "não confirmada nos termos de uso do Observatório (citação com fonte)"
    url_obs = "https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/recursos-hidricos"

    def ficha(n: int, frase: str, valor: float, unidade: str, periodo: str, lugar: str, tipo: str, forca: str,
              limite: str, fonte: str, url: str, licenca: str, ressalva: str, dados: str) -> dict:
        assert len(ressalva) <= 90, f"ficha {n}: ressalva com {len(ressalva)} letras"
        return {"id": f"S4-CHUVA-{n:02d}", "capitulo": 4, "frase": frase, "valor": valor, "unidade": unidade,
                "periodo": periodo, "lugar": lugar, "tipo": tipo, "forca": forca, "limite": limite, "fonte_nome": fonte,
                "fonte_url": url, "consulta": CONSULTA, "licenca": licenca, "ressalva_curta": ressalva,
                "dados": f"{PASTA}/{dados}"}

    fichas = [
        ficha(1, f1, oc["copdc_2025_desab_conj_pct"], "% dos chamados da Defesa Civil em 2025", "2025", "Fortaleza",
              "CALCULADO", "moderada",
              f"O mês do chamado não prova a causa. Em janeiro, desabamento e risco já superavam alagamento "
              f"({oc['copdc_2025_desab_conj_jan']} a {oc['copdc_2025_alagamento_jan']}). A ordem de 2025 não é regra. "
              f"No Observatório, que usa outra base, a ordem varia. {f1_ordem} Um mesmo problema pode gerar vários chamados, e quem não "
              f"liga fica de fora.",
              "Defesa Civil de Fortaleza, Portal de Dados Abertos; Observatório de Riscos Climáticos",
              "https://dados.fortaleza.ce.gov.br/dataset/ocorrencias-copdc",
              "CC BY no catálogo (CSV de 2025); Observatório sem licença confirmada",
              "São chamados, não casos confirmados. O mês do chamado não prova a causa.",
              "ocorrencias_chuva_mensal.csv"),
        ficha(2, f2, li["orc_var_2026_vs_2025_pct"], "% de variação nas limpezas concluídas (2026 ante 2025, até 29/12)",
              "2025 e 2026, até 29/12", "Fortaleza (canais e lagoas cadastrados)", "CALCULADO", "moderada",
              f"Falta de registro não prova falta de serviço. O que contraria a queda: de maio a setembro foram "
              f"{a26['conclusoes_mai_set']} conclusões em 2026 e {a25['conclusoes_mai_set']} em 2025, e 2026 superou o ano "
              f"inteiro de 2024 ({a24['conclusoes']}). A alta de {dec(li['orc_alta_2025_vs_2024_pct'], 0)}% entre 2024 e 2025 "
              f"pode ser melhora do registro: em 2023 o painel mostra zero.",
              "Observatório de Riscos Climáticos de Fortaleza", url_obs, lic_obs,
              "Falta de registro não prova falta de limpeza.", "limpeza_canais_comparativo.csv"),
        ficha(3, f3, int(a25["locais_com_conclusao"]),
              f"canais e lagoas com limpeza concluída em 2025 (de {a25['locais_cadastrados']})", "2025",
              "Fortaleza (canais e lagoas cadastrados)", "OBSERVADO", "moderada",
              f"Conta ao menos uma conclusão registrada por local, não a extensão limpa nem o efeito na chuva. Não prova que "
              f"a limpeza chegou a tempo. Foram {a24['locais_com_conclusao']} locais em 2024 e {a26['locais_com_conclusao']} "
              f"em 2026, até 29/12. No portal, {li['portal_canais_fim_antes_fev']} de {li['portal_canais_total']} limpezas "
              f"de canal de 2025 terminaram antes de fevereiro.",
              "Observatório de Riscos Climáticos de Fortaleza", url_obs + "?ano=2025", lic_obs,
              "Conta limpezas registradas. Não mede extensão limpa nem se evitou alagamento.", "limpeza_por_ano.csv"),
        ficha(4, f4, p3["secas_com_50mm_algum"],
              f"estações chuvosas secas com dia de 50 mm ou mais (de {p3['secas_validas']})", p3["periodo"],
              "Fortaleza (postos Pici, Castelão e Água Fria)", "CALCULADO", "moderada",
              f"São poucos anos. Em cada posto sozinho, menos estações secas chegam a 100 mm: {por_posto}. Sem "
              f"100 mm em nenhum dos 3 postos: {' e '.join(map(str, p3['secas_sem_100mm']))}. Nas demais estações chuvosas "
              f"do painel, foram {p3['nao_secas_com_100mm_algum']} de {p3['nao_secas_validas']}. Seca é a estação de "
              f"fevereiro a maio no terço menos chuvoso de 1991 a 2020.",
              "Funceme, postos pluviométricos de Fortaleza", "https://cdn.funceme.br/calendario/postos/postos.zip",
              "não localizada (citação com fonte)", "Chuva somada por dia: não mostra se caiu em uma hora ou no dia todo.",
              "chuva_forte_quadras_secas.csv"),
        ficha(5, f5, bu["pct_sem_bueiro_setores"], "% dos moradores em trecho de rua sem bueiro ou boca de lobo", "2022",
              "Fortaleza (setores do Censo)", "CALCULADO", "forte",
              f"Mostra se existe bueiro na face de quadra, não se está limpo, se funciona ou se a rua alaga. A renda é a do "
              f"responsável pelo domicílio, e a falta não cresce em escada: o maior valor é o do grupo do meio "
              f"({dec(quintos['Q3'], 2)}%). Em {bu['setores_com_x_na_fonte']} setores o IBGE publica X no lugar do número. "
              f"A conta usa os moradores com a rua pesquisada. Nossa soma fica {abs(bu['dif_setores_vs_sidra_sem_bueiro'])} moradores abaixo do total do IBGE.",
              "IBGE, Censo Demográfico 2022 (entorno dos domicílios e renda do responsável, por setor)",
              "https://servicodados.ibge.gov.br/api/v3/agregados/6591/periodos/2022/variaveis/9598|1009598?localidades=N6[2304400]",
              "não confirmada", "Mostra se há bueiro, não se funciona. Renda é a do responsável pelo domicílio.",
              "bueiro_renda_favela.csv"),
        ficha(7, f7, int(esg["economias_factiveis"]),
              "casas, comércios e outros imóveis ou unidades com rede à disposição e sem ligação", "2023", "Fortaleza",
              "OBSERVADO", "moderada",
              f"A Cagece informou os números ao governo federal. A fonte chama cada unidade de economia: um prédio pode ter "
              f"várias. São {mil(esg['conexoes_factiveis'])} imóveis. O dado não diz o motivo de não ligar nem a renda. Não "
              f"dá para fazer ranking de capitais: {f7_capitais}",
              "Ministério das Cidades, SINISA Esgotamento Sanitário 2023 (Cagece)",
              "https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/sinisa/resultados-sinisa/SINISA_ESGOTO_Planilhas_2023_v2.zip",
              "CC BY-ND 3.0 no rodapé do portal gov.br/cidades",
              "Número informado pela Cagece. Não diz por que o imóvel não está ligado.", "resumo_analise.json"),
    ]
    (DADOS / "fichas.json").write_text(json.dumps(fichas, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    tab_picos = "\n".join(
        f"| {x['ano']}{'' if x['base_completa'] == '1' else ' (parcial)'} | {MESES[int(x['mes_pico_alagamento'])]} | "
        f"{MESES[int(x['mes_pico_risco_desabamento'])]} | {x['pico_alagamento_veio'].replace('mesmo mes', 'mesmo mês') or 'não conta'} |"
        for x in picos)
    tab_limpeza = "\n".join(
        f"| {x['ano']} | {x['conclusoes']} | {x['conclusoes_jan']} | {x['conclusoes_mai_set']} | {x['conclusoes_out_dez']} | "
        f"{x['locais_com_conclusao'] or 'sem dado'} |" for x in ano.values())
    tab_secas = "\n".join(
        f"| {x['ano']} | {dec(x['max_dia_pici_mm'])} | {dec(x['max_dia_castelao_mm'])} | {dec(x['max_dia_agua_fria_mm'])} | "
        f"{'sim' if x['teve_dia_100mm'] == '1' else 'não'} |" for x in secas)

    md = f"""# Capítulo 4: o que a chuva provoca (frente `chuva`)

> **RASCUNHO corrigido depois da auditoria.** Consulta em 29/12/2026. Números em `{PASTA}/`. Falta nova auditoria e revisão jurídica.

## 1. Desabar ou alagar?

{f1}

Isso não prova causa. No Observatório, que usa outra base, a ordem muda de ano para ano. {f1_ordem}

| Ano | Pico de alagamento | Pico de risco de desabamento | Alagamento veio |
| :--- | :--- | :--- | :--- |
{tab_picos}

Em 2026, até 16/12, os alagamentos caíram de {tipos['Alagamento']['c2025']} para {tipos['Alagamento']['c2026']} e os riscos de desabamento subiram de {mil(tipos['Risco de Desabamento']['c2025'])} para {mil(tipos['Risco de Desabamento']['c2026'])}, ante o mesmo período de 2025.

## 2. Limpeza de canais e lagoas

{f2} Falta de registro não prova falta de limpeza: o zero de outubro a dezembro de 2026 pode refletir atraso no lançamento.

**O que contraria a queda:** de maio a setembro, 2026 teve mais conclusões que 2025. A alta de {dec(li['orc_alta_2025_vs_2024_pct'], 0)}% entre 2024 e 2025 pode ser melhora do registro.

| Ano | Conclusões | Janeiro | Maio a setembro | Outubro a dezembro | Locais atendidos |
| :--- | ---: | ---: | ---: | ---: | ---: |
{tab_limpeza}

Em 2023, o painel mostra zero em todos os meses. O ano de 2026 vai até 29/12.

O portal da Prefeitura traz {li['portal_total']} serviços de 2025, até 28/11, e só {li['portal_por_tipo']['MANUAL']} exclusivamente manuais. O painel traz {a25['conclusoes']} conclusões, {li['orc_2025_execucao']['manual']} manuais. São recortes diferentes.

## 3. A limpeza veio antes da chuva?

{f3}

Só {dec(100 * int(a25['conclusoes_jan']) / int(a25['conclusoes']), 0)}% das conclusões foram em janeiro. **Não achamos, nesta frente, um caso provado de proteção que chegou na hora.**

## 4. Chuva forte em ano seco

{f4}

| Estação seca | Pici (mm) | Castelão (mm) | Água Fria (mm) | Dia de 100 mm? |
| :--- | ---: | ---: | ---: | :--- |
{tab_secas}

A tabela mostra o maior dia de cada posto. **O que enfraquece a frase:** em cada posto sozinho, menos estações secas chegam a 100 mm ({por_posto}). As demais estações chuvosas do painel tiveram 100 mm em {p3['nao_secas_com_100mm_algum']} de {p3['nao_secas_validas']}. O report 009 fala em {ch['rede_variavel_1974_2026']['secas_com_100mm']} de {ch['rede_variavel_1974_2026']['total_secas']} desde 1974: a conta confere, mas o número de postos mudou no período.

## 5. Rua sem bueiro

{f5}

A renda é a do responsável pelo domicílio. A falta não cresce em escada: o maior valor é o do grupo do meio ({dec(quintos['Q3'], 2)}%).

## 7. Esgoto disponível, sem ligação

{f7}

São {mil(esg['conexoes_factiveis'])} imóveis; a fonte conta cada unidade, chamada de economia. Entre as {es['capitais_com_factiveis_preenchido_gt0']} capitais com número acima de zero, Fortaleza tem o {es['fortaleza_rank_abs_entre_preenchidas']}º maior volume e a {es['fortaleza_rank_pct_entre_preenchidas']}ª maior proporção sobre ativas e factíveis ({dec(esg['pct_factiveis_sobre_ativas_mais_factiveis'], 2)}%). {f7_capitais} Não é ranking nacional, e a fonte não diz por que. Fonte: Ministério das Cidades, [SINISA](https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/sinisa), dados da Cagece.

## Errata do report 009 (fora da página)

A antiga ficha 6 virou esta nota. O report 009 diz que não achamos dados abertos de onde alaga. O certo é:

> {f6}

O mapa do Observatório tem {mil(ma['observatorio_alagamento_localizados'])} chamados localizados, de {mil(ma['observatorio_alagamento_total'])}. Procuramos no Fortaleza em Mapas, no portal de dados, no Observatório e no geoportal da Secretaria das Finanças. Neste, a camada `ALAGADOS_2023` está em Hidrografia e só diz `ALAGADO`: a fonte não explica se é água de chuva.

## Como foi feito e limites

- `02_analisar.py` calcula, `03_textos.py` escreve as frases e `testar.py` refaz tudo por outro caminho.
- Chamado não é caso confirmado. Vazio na fonte ficou vazio na tabela.
- **Contra a frase central:** {a25['locais_com_conclusao']} locais foram limpos em 2025, e falta bueiro também onde a renda é maior ({dec(quintos['Q5_maior_renda'], 0)}%).

## O que mudou depois da auditoria

1. Fichas 1 e 3: saíram "disparou primeiro" e "chegou na hora"; entrou a ordem ano a ano.
2. Fichas 2, 4 e 5: entraram os resultados que contrariam ou limitam cada frase.
3. Ficha 6: saiu da página e virou errata do 009.
4. Ficha 7: vazio deixou de ser zero. O mesmo erro foi corrigido nos setores do Censo e em dezembro do portal.
5. O teste agora confere frases, report, CSVs e `resumo_analise.json`.
"""
    palavras = len(" ".join(x for x in md.splitlines() if not x.startswith("|")).split())
    assert palavras <= 900, f"report com {palavras} palavras"
    REPORT.write_text(md, encoding="utf-8", newline="\n")
    print(f"OK: {len(fichas)} fichas e report com {palavras} palavras fora das tabelas.")


if __name__ == "__main__":
    main()

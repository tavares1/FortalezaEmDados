# Auditoria R2: Sprint 4, frente `chuva`

> **Data:** 30/12/2026. **Auditor:** Gemini (via Antigravity, modo alto), fora da construção e correção. **Manifesto:** construção inicial Gemini; correção pós-R1 Claude Opus 5.6.
> **Veredito:** `APROVADO_COM_RESSALVA`. Todos os bloqueantes e relevantes da R1 foram corrigidos e os números batem; restam ajustes pontuais de redação e teste.

## 1. Achados da R1

- **B1 (01):** corrigido em `fichas.json`, `chuva.md`, `010`, `picos_chamados_por_ano.csv` e `testar.py` (saíram "disparou primeiro" e "repete-se"; entrou 3/4/1 nos 8 anos).
- **B2 (03):** corrigido em `fichas.json`, `chuva.md`, `010`, `limpeza_por_ano.csv` e `testar.py` (saiu "chegou na hora"; entraram 177/235, 49 jan, 149 fev–mai).
- **B3 (04):** corrigido em `fichas.json`, `chuva.md`, `chuva_forte_quadras_secas.csv`, `010` e `testar.py`.
- **B4 (06):** saiu de `fichas.json`, virou errata do 009 em `chuva.md` (sem "naturais"), com `mapas_alagamento_abertos.csv` e `testar.py`.
- **B5 (Vazio→zero):** corrigido em `raw/esgoto_factiveis_capitais.csv` (fora do git, CC BY-ND; 12 vazias, Macapá=0), `bueiro_renda_favela.csv`, `limpeza_canais_comparativo.csv`, `limpeza_por_ano.csv`, `picos_chamados_por_ano.csv`, textos e `testar.py`.
- **R1–R3 e menor:** corrigidos ("deixando", "economias", "Trata Brasil", "sigilo" removidos; 16 em andamento, 55/235 vencidos, ressalva 202%/2023=0, renda do responsável, 54% vs 69%–73%).
- **R4:** `testar.py` passou em 2,1 s (10 CSVs, 2.525 células, 15/15 erros).

## 2. Recálculo independente

Refeito em script próprio nos brutos locais (`raw/`, `dados/raw/`, `sprint3/`).

| Item | Local | Meu valor | Status |
| :--- | :--- | :--- | :--- |
| S4-CHUVA-01 | 010, ficha, CSV | 190/259 fev; 1.455/1.972 (73,8%); mar 264; 3/4/1 | OK |
| S4-CHUVA-02 | 010, ficha, CSV | 135 vs 268 (−49,6%); out–dez 0; 16 and.; 55/235 | OK |
| S4-CHUVA-03 | 010, ficha, CSV | 177/235 (75,3%); 269 total; 49 jan (18%); 149 fev–mai | OK |
| S4-CHUVA-04 | 010, ficha, CSV | 7/7 ≥50mm; 5/7 ≥100mm; Pici 2/12, Cast 5/14, AF 4/7; 15/19 | OK |
| S4-CHUVA-05 | Ficha, CSV | 1.630.461/2.421.600 (67,33%); fav 71,56%; Q5 54,38%; Q1–Q4 68,87–72,88% | OK |
| S4-CHUVA-07 | Ficha, raw | 99.885/853.893 (11,7%); 12,35% at+fac; 82.093 imóveis; 14>0, 1=0, 12 vazias | OK |
| Errata 06 | `chuva.md`, CSV | Pirambu 13 (6 sem desc.); Lagamar 2; Obs. 1.292/1.306 | OK |

- **Limpezas 2026 vs 2025:** `orc_rh_2026.html` confirma 135 vs 268 (01/01–29/12; 2025 cheio=269) e avisa "Ausência de registro não comprova ausência de serviço". No 010 a ressalva acompanha o dado; em `chuva.md` seção 2, só no fim.
- **Saúde (1–9):** sem dados de saúde na frente. Em moradores (`bueiro_renda_favela.csv`), mínimo é 190; diferenças ante SIDRA: 158, 109, 49, 0.
- **Plantio em cópia:** 0/2 pegos por `testar.py` — (1) `"sem bueiro"`→`"com bueiro"` na ficha 05 e `chuva.md`; (2) `resumo_analise.json` alterado (99885→12345), citado em `dados` da ficha 07. Controle (135→136 no CSV) pego.

## 3. Redação exata do que mudar (não bloqueante)

1. **`reports/sprint4/chuva.md` (seção 2, relevante):** após "tinham prazo vencido.", acrescentar: **"Falta de registro não prova falta de limpeza: o zero de outubro a dezembro de 2026 pode refletir atraso no lançamento."**
2. **`reports/010-do-calorao-a-chuva.md` (linha 72, menor):** trocar `"Em 2025, desabamento e risco de desabamento foram 73,8%"` por **"Em todo o ano de 2025, desabamento e risco de desabamento foram 73,8%"** (39,2% ocorreram em jun–dez).
3. **`scripts/sprint4/chuva/testar.py` (relevante):** incluir `"sem bueiro ou boca de lobo"` em `trechos[5]` e validar os números de `resumo_analise.json`.

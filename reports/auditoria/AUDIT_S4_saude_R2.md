# Auditoria, rodada 2: frente `saude`

**Auditor:** Gemini (Google), sessão independente; construção feita por Claude.
**Veredito:** `APROVADO_COM_RESSALVA`

## 1. Rodada 1: bloqueantes e relevantes

Todos corrigidos na frente:
- **B1 (66,0% estaduais):** corrigido em `leptospirose_quem_notifica.csv`, `saude.md` e `testar.py` (soma por unidade; planta erro no CSV e texto).
- **B2 (hepatite A):** ficha 06 e `hepatite_a_idade.csv` removidos; fora de `resultados.json`, `manifesto.json` e scripts; `saude.md` registra retirada; `exploracao/SAUDE.md` mascara `<10`; `testar.py` valida fichas e CSVs.
- **R1–R5:** textos ajustados em `fichas.json` (01, 02, 03, 07), `saude.md` (junho, capitais, 2015–2019 vs 2020–2024, 90,9%, antibiótico em qualquer fase, recorte 2025) e `010-do-calorao-a-chuva.md` (cap. 5, com aviso médico).
- **R6–R7 e M1–M3:** `testar.py` confere cada número das fichas e de `saude.md`; `leptospirose_exposicao.csv` e `diarreia_gravidade.csv` ocultam `<10`; 14 capitais, corte de 2017 e modelo construtor constam nas fichas e em `manifesto.json`.

## 2. Recálculo próprio (direto de `raw/`)

| Item | Publicado | Meu cálculo | Status |
| :--- | :--- | :--- | :--- |
| S4-SAUDE-01 (010) | Diar. 51,4%; Deng. 56,6% (jun 12,2%); Chik. 51,0% (jun 14,0%); Lepto. 54,3% | 51,41%; 56,63% (12,22%); 50,99% (14,00%); 54,27% | Bate |
| S4-SAUDE-04 (010) | 0/50.861; 14 capitais: <10/748.316 | 0/50.861; <10/748.316 | Bate |
| S4-SAUDE-02 | 59/350 (16,9%; IC 13,3–21,1%); cap. 10,5%; BR 9,0% | 59/350 (16,86%; IC 13,30–21,13%); 10,54%; 8,95% | Bate |
| S4-SAUDE-03 | Mediana 6d (350/350; >7d 30,6%); cap. 5d; 90,9% | 6,0d (30,57%); 5,0d; 288/317 (90,85%) | Bate |
| S4-SAUDE-05, 07, B1 | Escorp. 35,1%; Diar. 2025: 4.067; Estad. 66,0% | 35,13% (set/17=12); 4.067; 875/1.326 (65,99%) | Bate |

## 3. Testes e erros novos

- `testar.py --plantar`: 1.175 conferências, 0 divergências, 0 vazamentos; 20/20 erros e 9/9 vazamentos pegos.
- **Erros meus em cópia:** (1) `30.6`→`33.6` em `leptospirose_tempos.csv` → **pego**; (2) `oculto`→`72.6` em `diarreia_gravidade.csv` (2015) → **pego** (conferência e privacidade); (3) erro qualitativo (`Belém`→`Recife` na ficha 02; inverter `"não foi"` em `saude.md`) → **passou**.
- **Erro novo pós-correção:** `site/dados/doencas.csv` e `site/index.html` ficaram defasados ante `calendario.csv` na faixa p25–p75 de leptospirose (fev, jun, jul). Em `saude.md`, data `29/12/2026` diverge de `2026-12-30` (UTC) em `fichas.json`.

## 4. Privacidade (1 a 9 e `LEGAL_S4.md` §2)

Nenhuma contagem de 1 a 9 sai direto em CSVs, JSONs, fichas, `saude.md`, `010` ou `exploracao/SAUDE.md`; `leptospirose_por_ano.csv` e letalidade entre internados saíram. Não recuperei valor único por subtração ou porcentagem. Dois estreitamentos parciais: (a) `internados_pct` (`leptospirose_capitais.csv`) + `32,8%` (`leptospirose_tempos.csv`) + `90,9%` (`resultados.json`) reduz internados sem data a dois candidatos; (b) seis capitais `<10` em `calor_mortes_capitais.csv` com soma `<10` encurtam a faixa possível.

## 5. O que ainda precisa mudar

1. Regerar `site/dados/doencas.csv` e `site/index.html` a partir de `calendario.csv`, trocando nas faixas de leptospirose: `"6,0% a 10,0%"` → `"6,0% a 11,0%"` (fev); `"6,0% a 15,0%"` → `"7,0% a 15,0%"` (jun); `"7,0% a 12,0%"` → `"7,0% a 13,0%"` (jul).
2. Em `reports/sprint4/saude.md` (linha 4), trocar `Dados coletados em 29/12/2026.` por `Dados coletados em 29/12/2026 (hora local; manifesto UTC: 2026-12-30).`
3. Publicar em commit limpo (`LEGAL_S4.md` §2) após revisão de profissional de saúde.

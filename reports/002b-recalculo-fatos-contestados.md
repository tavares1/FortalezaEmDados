# Report #002b — Recálculo Auditável dos Fatos Contestados e Demografia de Base (Sprint 1-C)

> **Status:** **RASCUNHO — Aguardando Audit Gate e Legal Gate** *(Rodada de correção 1 pós-laudo `AUDIT_S1C.md`)*  
> **Data de coleta e análise:** 2026-12-29  
> **Sprint / Frente:** Sprint 1-C (Analista Quantitativo)  
> **Documento de referência auditado:** [Fortaleza em Dados via MCP.txt](../ref/Fortaleza%20em%20Dados%20via%20MCP.txt)  
> **Scripts e dados reproduzíveis:** [recalc_facts.py](../scripts/sprint1/recalc_facts.py) | [test_recalc_facts.py](../scripts/sprint1/test_recalc_facts.py) | [recalc_summary.json](../data/sprint1/recalc/recalc_summary.json) | [sources_manifest.json](../data/sprint1/recalc/sources_manifest.json)  
> **Propostas ao Fact Ledger:** [S1C.md](facts/propostas/S1C.md)  
> **Aviso de governança:** Este documento é produzido pela frente de construção/recálculo e **não** constitui aprovação de `Audit Gate` nem de `Legal Gate`, que competem a agentes independentes conforme [SQUAD_ARCHITECTURE.md](../docs/governance/SQUAD_ARCHITECTURE.md).

---

## Sumário Executivo

Esta entrega recalculou de forma independente e reproduzível, a partir de fontes primárias oficiais coletadas em **29/12/2026**, os indicadores demográficos de base (`FACT-001`) e os números apoiados na citação quebrada `8. unknown_url` ou em fontes secundárias (`FACT-004`, `FACT-006`, `FACT-007` e `FACT-013`), incorporando todas as correções do laudo independente `AUDIT_S1C.md` (`B1`, `R1`–`R6` e `M1`–`M7`).

| ID | Tema | Valor na Referência | Resultado Observado em Fonte Primária / Recálculo | Status Proposto | Achado Principal |
| :--- | :--- | :--- | :--- | :---: | :--- |
| `FACT-001` | População Fortaleza (2022 e 2026) | 2.428.708 (2022) / 2.582.360 (2026) | **2.428.708** (SIDRA 4714) / **2.582.360** (SIDRA 6579) | `AUDITADO` *(proposto)* | Confirmado integralmente na API de Agregados v3 do IBGE; área oficial = **312,353 km²**. |
| `FACT-004` | Grade Uber H3 (Res 8, 9 e 10) | Res 9: 2.965 mun / 2.363 urb; Res 10: 20.758 mun / 16.538 urb | **Mun (Shapefile oficial 2022, centro):** R8=356, **R9=2.479**, **R10=17.376** (`overlap`: R8=419, R9=2.661, R10=17.868). **Urb (IBGE 2022 cortado pelo shapefile 2022, centro):** R8=283, **R9=1.972**, **R10=13.846** (`overlap`: R8=393, R9=2.388, R10=15.199). | `CONTESTADO` | **Refutado.** Os 2.965 hexágonos municipais da referência superam até a contagem por interseção (2.661). A divergência **muito provavelmente decorre** de dividir a área pela média global do H3 sem gerar a grade: em Fortaleza, cada hexágono mede **+19,43%** acima da média global no elipsoide GRS80 (`+19,96%` na área esférica do H3). |
| `FACT-006` | Déficit de área verde (parte aritmética) | 6,7% (~20,93 km²; 8,62 m²/hab em 2022) → déficit **8,22 km² (2022)** e **10,06 km² (2026)** | Com `A=312,353 km²`, `6,7%` e meta `12 m²/hab`: **20,9277 km²**; IAVH **8,62 m²/hab** (2022) e **8,10 m²/hab** (2026); déficit **8,2168 km²** (2022) e **10,0607 km²** (2026). | `PENDENTE_VERIFICACAO` *(aritmética conferida; premissas pendentes)* | **Aritmética exata**, condicionada a duas premissas externas não verificadas nesta frente: (a) redação do Art. 433 da LC nº 270/2019 (frente S1-B) e (b) origem primária do percentual de **6,7%** (levantamento jornalístico de 2017). |
| `FACT-007` | Arborização viária (Censo 2022 — Entorno) | 59,91% Fortaleza vs 66% Brasil; ~974 mil moradores sem árvore | **Moradores (SIDRA 6591):** Fortaleza **59,68%** com / **40,22%** sem (**974.085 moradores**); Brasil **65,99%** com / **33,73%** sem. **Domicílios Part. Perm. (SIDRA 9584 / Panorama 60029):** Fortaleza **59,91%**. | `CONTESTADO` *(ou `AUDITADO` após adotar redação corrigida)* | O total de **~974 mil moradores se sustenta** (974.085 exatos na Tabela 6591), mas a referência misturou denominadores (`59,91%` é domicílios; `66%` é moradores) e descreveu erroneamente como "presença binária" (o SIDRA divide em 4 faixas: 0, 1–2, 3–4 e 5+ árvores). |
| `FACT-013` | FinOps: Gemini API e BigQuery (29/12/2026 vs 01/01/2027) | Dobra 3.8/3.6 Flash em 01/01/2027; BQ SP $11,25 vs US $6,25 (+80% / -44%); inferência -83,5%; TCO $210,80 / $530,73 | **Tarifas unitárias oficiais confirmadas** (Gemini e BigQuery) + **novo aviso oficial (12/01/2027):** cache writes **1,25x** nos modelos Gemini 4 em **Standard** (desligável por requisição; **Batch fica fora por ora**). Inferência ($2.100 / $346,02): premissas **não declaradas, mas reconstruíveis por inferência** (`R1`). **TCOs ($210,80 / $530,73) seguem não reproduzíveis.** | `CONTESTADO` *(tarifas auditadas; TCO não reproduzível)* | Tarifas oficiais e percentuais (+80,00%, -44,44%, -83,52%) conferem. A economia de 83,5% mistura cache com troca de modelo (contra Hydrogen sem cache = 76,34%). Faltam SKUs de nuvem Tier 2, volumes do MVP e parâmetros de PDF para reproduzir o TCO. |

---

## 1. FACT-001 — Demografia de Base (IBGE Censo 2022 e Estimativas 2026)

### 1.1 Fatos observados em fonte primária
Consultas diretas à API de Agregados v3 do IBGE para **Fortaleza (CE)** (`CD_MUN = 2304400`), realizadas em `2026-12-29`:

- **Censo Demográfico 2022 (Tabela SIDRA `4714` — População Residente, Área territorial e Densidade demográfica):**
  - População residente (`var 93`): **2.428.708 habitantes** (idêntico à referência).
  - Área da unidade territorial (`var 6318`): **312,353 km²** (idêntico à referência).
  - Densidade demográfica (`var 614`): **7.775,52 hab./km²**.
- **Estimativas de População (Tabela SIDRA `6579` — População residente estimada, `var 9324`):**
  - 2024: **2.574.412 habitantes**
  - 2025: **2.578.483 habitantes**
  - 2026: **2.582.360 habitantes** (idêntico à referência; crescimento estimado de **+153.652 habitantes** ou **+6,3265%** frente ao Censo 2022).

### 1.2 Evidência e linhagem
- Tabela 4714: `https://servicodados.ibge.gov.br/api/v3/agregados/4714/periodos/2022/variaveis/93%7C6318%7C614?localidades=N6[2304400]` — SHA-256: `ee9e26b5d6e9de4413adaaf9d56ffaee8b952e2144fc32f8a0e9fdb6ccf469c6` ([ibge_4714_censo2022.json](../data/sprint1/recalc/raw/ibge_4714_censo2022.json)).
- Tabela 6579: `https://servicodados.ibge.gov.br/api/v3/agregados/6579/periodos/2024%7C2025%7C2026/variaveis/9324?localidades=N6[2304400]` — SHA-256: `151967bcc06cfb41ceb422154cbf79983fc9312db71ab4ef8a7df8484c2537d7` ([ibge_6579_estimativa_pop.json](../data/sprint1/recalc/raw/ibge_6579_estimativa_pop.json)).

---

## 2. FACT-004 — Contagem de Hexágonos Uber H3 (Res 8, 9 e 10) sobre Fortaleza

### 2.1 Metodologia, bibliotecas e polígonos oficiais (R2, R3, R6, M7)
- **Bibliotecas com versões fixadas (`==`) no script PEP 723:** `h3==4.5.1`, `shapely==2.2.0`, `pyproj==3.8.0`, `pyshp==3.2.0`, `numpy==2.6.0`.
- **Polígono municipal oficial (`2304400`, ano de referência 2022):** **Shapefile oficial da Malha Municipal 2022 do IBGE** (`CE_Municipios_2022.zip`, membro `CE_Municipios_2022.shp`, 2.594 vértices em SIRGAS 2000 / EPSG:4674, reproduzindo exatamente **312,3528 km²** em Albers Equivalente IBGE GRS80, vs 312,353 km² no SIDRA 4714). O recorte oficial de Fortaleza foi salvo em [fortaleza_malha_municipal_2022.geojson](../data/sprint1/recalc/fortaleza_malha_municipal_2022.geojson) (`97.712 bytes`, SHA-256 `daddd4daf57deac07a81d013f62e37e9d09af9a3af8592c21dd2c0bbae191ca0`). Não foi usada a API de Malhas simplificada (275 vértices), que perde hexágonos de borda na interseção.
- **Polígono urbano oficial:** **Áreas Urbanizadas do Brasil 2022** do IBGE (`AU_2026_AreasUrbanizadas_2022_Brasil.shp`, publicado em agosto de 2026), recortado pelo shapefile oficial da Malha Municipal 2022 (`2304400`) e filtrado em `Tipo == "Área urbanizada"` (`Densa`: 247,4711 km² + `Pouco densa`: 1,3876 km² = **248,8587 km²**, reproduzindo o indicador oficial `95335` do IBGE Panorama Municipal de **248,86 km²**). O ZIP bruto (`AreasUrbanizadas2022_Brasil.zip`, `54.451.323 bytes` > 5 MB) não foi persistido no repositório; apenas seus metadados no manifesto e o recorte leve [fortaleza_areas_urbanizadas_2022.geojson](../data/sprint1/recalc/fortaleza_areas_urbanizadas_2022.geojson) (`124.089 bytes`, SHA-256 `4817773d3bb5783feae784fb2e134bdc1358e424960c07beaa076d8e3832929f`) permanecem no repositório.
- **Critérios de inclusão H3 e validação independente por `grid_disk` (R6):**
  1. **Centro contido (`center`):** `h3.h3shape_to_cells(h3shape, res)` — inclui a célula cujo centroide cai dentro do polígono.
  2. **Interseção (`overlap`):** `h3.h3shape_to_cells_experimental(h3shape, res, contain="overlap")` — inclui qualquer célula que intersecte o polígono.
  3. **Totalmente contido (`full`):** `h3.h3shape_to_cells_experimental(h3shape, res, contain="full")` — inclui apenas células 100% internas ao polígono.
  - Nas Resoluções 8 e 9, os resultados foram validados por um **gerador independente via expansão `h3.grid_disk` + `shapely`** (que não usa `h3shape_to_cells`, detectando tanto células extras quanto faltantes), resultando em **diferença zero (`0`)** para `center`, `overlap` e `full` em todos os recortes.

### 2.2 Áreas dos polígonos oficiais em projeções adequadas

| Recorte Oficial (Ano 2022) | SIRGAS 2000 / UTM 24S (`EPSG:31984`) | Albers Equivalente IBGE (`GRS80`) | Área Geodésica (`GRS80`) | Valor Tabelado IBGE |
| :--- | :---: | :---: | :---: | :---: |
| **Município `2304400` (Shapefile oficial Malha Municipal 2022, 2.594 vértices)** | 312,1244 km² | **312,3528 km²** | 312,3528 km² | 312,353 km² (SIDRA 4714) |
| **Área Urbanizada IBGE 2022 (`Tipo == "Área urbanizada"`, recortada pelo shapefile 2022)** | 248,6761 km² | **248,8587 km²** | 248,8587 km² | 248,86 km² (Panorama 95335) |
| Todas as classes mapeadas AU 2022 dentro de Fortaleza (incl. vazios intraurbanos) | 255,2935 km² | 255,4810 km² | 255,4810 km² | — |

### 2.3 Contagens reais de hexágonos H3 vs. Referência (`8. unknown_url`)
Todos os desvios percentuais abaixo são calculados diretamente por [recalc_facts.py](../scripts/sprint1/recalc_facts.py) e registrados em [fact_004_h3_fortaleza.json](../data/sprint1/recalc/fact_004_h3_fortaleza.json) (`M6`).

| Recorte (Shapefile oficial 2022) | Res. H3 | **Centro Contido (`center`)** | **Interseção (`overlap`)** | Totalmente Contido (`full`) | Valor na Ref. (`8. unknown_url`) | Desvio da Ref. vs `center` | Desvio da Ref. vs `overlap` | Área Média Local GRS80 vs Global (Esférica H3) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Municipal (Malha 2022)** | **8** | **356** | **419** | 301 | *(não citado)* | — | — | 0,8806 vs 0,7373 km² (**+19,43%** GRS80; +19,96% esfera) |
| **Municipal (Malha 2022)** | **9** | **2.479** | **2.661** | 2.325 | 2.965 | **+19,60%** | **+11,42%** | 0,1258 vs 0,1053 km² (**+19,43%** GRS80; +19,96% esfera) |
| **Municipal (Malha 2022)** | **10** | **17.376** | **17.868** | 16.947 | 20.758 | **+19,46%** | **+16,17%** | 0,01797 vs 0,01505 km² (**+19,43%** GRS80; +19,96% esfera) |
| **Urbano IBGE 2022 (`Área urbanizada`)** | **8** | **283** | **393** | 152 | *(não citado)* | — | — | 0,8806 vs 0,7373 km² (**+19,43%** GRS80; +19,96% esfera) |
| **Urbano IBGE 2022 (`Área urbanizada`)** | **9** | **1.972** | **2.388** | 1.554 | 2.363 | **+19,83%** | **−1,05%** | 0,1258 vs 0,1053 km² (**+19,43%** GRS80; +19,96% esfera) |
| **Urbano IBGE 2022 (`Área urbanizada`)** | **10** | **13.846** | **15.199** | 12.533 | 16.538 | **+19,44%** | **+8,81%** | 0,01797 vs 0,01505 km² (**+19,43%** GRS80; +19,96% esfera) |

### 2.4 Diagnóstico da divergência da referência (R3, R4)
- **Observado:** Na projeção gnomônica icosaédrica do Uber H3, a área das células varia conforme a posição geográfica. No **elipsoide GRS80** (o mesmo das áreas oficiais do IBGE), o hexágono médio em Fortaleza mede **0,12580 km²** na Res 9 e **0,01797 km²** na Res 10 — **19,43% maior** que a média global (`0,1053325 km²` na Res 9; `0,0150475 km²` na Res 10). Usando a função esférica `h3.cell_area` (que trata a Terra como esfera), a diferença aparece como **19,96%** (`0,12635 km²` na Res 9).
- **Inferido (hipótese com evidência muito forte; fonte original `8. unknown_url` quebrada):** A divergência **muito provavelmente decorre** de a referência ter dividido as áreas tabeladas pela área média **global** do H3 sem gerar a grade sobre os polígonos reais:
  - `312,353 / 0,10533251 = 2.965,40` → **2.965** (Res 9 municipal)
  - `248,86 / 0,10533251 = 2.362,61` → **2.363** (Res 9 urbano)
  - `312,353 / 0,01504750 = 20.757,80` → **20.758** (Res 10 municipal)
  - `248,86 / 0,01504750 = 16.538,29` → **16.538** (Res 10 urbano)
- **Independência da refutação:** Mesmo sem conhecer o método exato da fonte quebrada `8. unknown_url`, a refutação de `FACT-004` é definitiva — no recorte municipal, os `2.965` (Res 9) e `20.758` (Res 10) da referência superam até a contagem máxima por interseção (`2.661` e `17.868`). Note-se que a explicação pela área local vale para o critério `center` (+19,46% a +19,83% vs +19,43% de diferença de área), mas não para `overlap` (no urbano Res 9, a referência fica 1,05% abaixo da contagem por interseção).

---

## 3. FACT-006 — Déficit de Área Verde em 2022 e 2026 (Parte Aritmética)

> **Delimitação de escopo:** A verificação normativa da redação exata do Art. 433 da LC nº 270/2019 (Código da Cidade) compete ao worker **S1-B**. Esta seção audita estritamente a **aritmética**, tratando **12 m²/hab** como premissa da referência e **6,7%** como premissa secundária de levantamento jornalístico de 2017 não auditada em fonte primária.

### 3.1 Fórmula explícita
Sejam $A_{\text{total}}$ a área territorial do município (em km²), $p_{\text{verde}} \in [0, 100]$ o percentual de área verde legalmente protegida, $P$ a população residente e $m$ a meta per capita (em m²/hab.):

$$A_{\text{verde}} = A_{\text{total}} \cdot \frac{p_{\text{verde}}}{100}, \qquad \text{IAVH} = \frac{A_{\text{verde}} \cdot 10^6}{P}, \qquad A_{\text{meta}} = \frac{P \cdot m}{10^6}$$

$$\text{Déficit} = \max\left(0,\; A_{\text{meta}} - A_{\text{verde}}\right), \qquad p_{\text{equilíbrio}} = \frac{A_{\text{meta}}}{A_{\text{total}}} \cdot 100$$

### 3.2 Reconciliação com as populações auditadas (`FACT-001`)

| Cenário | População ($P$) | Área ($A_{\text{total}}$) | $p_{\text{verde}}$ | Meta ($m$) | $A_{\text{verde}}$ (km²) | IAVH (m²/hab) | $A_{\text{meta}}$ (km²) | **Déficit (km²)** | Déficit (m²/hab) | $p_{\text{equilíbrio}}$ | Valor na Ref. |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Base 2022 (SIDRA 4714)** | 2.428.708 | 312,353 km² | 6,7% | 12,0 | **20,9277** | **8,6168** | 29,1445 | **8,2168** | 3,3832 | **9,3306%** | 20,93 km² / 8,62 / **8,22 km²** |
| **Base 2026 (SIDRA 6579)** | 2.582.360 | 312,353 km² | 6,7% | 12,0 | **20,9277** | **8,1041** | 30,9883 | **10,0607** | 3,8959 | **9,9209%** | **10,06 km²** |
| *Base 2022 (Shapefile oficial 2022)* | *2.428.708* | *312,3528 km²* | *6,7%* | *12,0* | *20,9276* | *8,6168* | *29,1445* | *8,2169* | *3,3832* | *9,3306%* | *Δ = +0,00001 km²* |
| *Base 2026 (Shapefile oficial 2022)* | *2.582.360* | *312,3528 km²* | *6,7%* | *12,0* | *20,9276* | *8,1041* | *30,9883* | *10,0607* | *3,8959* | *9,9209%* | *Δ = +0,00001 km²* |
| *Referência SBAU 2022* | *2.428.708* | *312,353 km²* | *6,7%* | *15,0* | *20,9277* | *8,6168* | *36,4306* | *15,5030* | *6,3832* | *11,6633%* | *—* |
| *Referência SBAU 2026* | *2.582.360* | *312,353 km²* | *6,7%* | *15,0* | *20,9277* | *8,1041* | *38,7354* | *17,8077* | *6,8959* | *12,4012%* | *—* |

**Conclusão aritmética:** Sob as premissas declaradas (`A = 312,353 km²`, `6,7%`, `12 m²/hab`), os números **20,93 km²**, **8,62 m²/hab**, **8,22 km² (2022)** e **10,06 km² (2026)** estão **aritmeticamente corretos**.

### 3.3 Análise de sensibilidade ao percentual de 6,7% (gerada pelo script — M6)
Cada variação de **±1,0 ponto percentual** na proporção de áreas verdes protegidas altera a oferta em **±3,1235 km²** (`±1,2861 m²/hab.` em 2022 e `±1,2096 m²/hab.` em 2026). Todas as linhas abaixo — incluindo os pontos de equilíbrio (*break-even*) — são geradas diretamente por [recalc_facts.py](../scripts/sprint1/recalc_facts.py) em [fact_006_deficit_verde.json](../data/sprint1/recalc/fact_006_deficit_verde.json):

| $p_{\text{verde}}$ (%) | Tipo | Área Verde (km²) | IAVH 2022 (m²/hab) | Déficit 2022 — Meta 12 (km²) | IAVH 2026 (m²/hab) | Déficit 2026 — Meta 12 (km²) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 4,0% | grade | 12,4941 | 5,1443 | 16,6504 | 4,8383 | 18,4942 |
| 5,0% | grade | 15,6176 | 6,4304 | 13,5268 | 6,0478 | 15,3707 |
| 6,0% | grade | 18,7412 | 7,7165 | 10,4033 | 7,2574 | 12,2471 |
| 6,5% | grade | 20,3029 | 8,3596 | 8,8416 | 7,8622 | 10,6854 |
| **6,7%** | **grade (Ref.)** | **20,9277** | **8,6168** | **8,2168** | **8,1041** | **10,0607** |
| 7,0% | grade | 21,8647 | 9,0026 | 7,2798 | 8,4669 | 9,1236 |
| 8,0% | grade | 24,9882 | 10,2887 | 4,1563 | 9,6765 | 6,0001 |
| 9,0% | grade | 28,1118 | 11,5748 | 1,0327 | 10,8861 | 2,8765 |
| **9,3306%** | **`breakeven_2022`** | 29,1445 | 12,0000 | **0,0000** | 11,2860 | 1,8438 |
| **9,9209%** | **`breakeven_2026`** | 30,9883 | 12,7592 | 0,0000 | 12,0000 | **0,0000** |
| 10,0% | grade | 31,2353 | 12,8609 | 0,0000 | 12,0956 | 0,0000 |
| 12,0% | grade | 37,4824 | 15,4330 | 0,0000 | 14,5148 | 0,0000 |

**Pendência bloqueante para promoção de `FACT-006`:** Permanece `PENDENTE_VERIFICACAO` até (1) validação jurídica do Art. 433 da LC nº 270/2019 por S1-B e (2) confirmação em fonte primária (SEUMA/Ipplan) da premissa secundária de **6,7%**.

---

## 4. FACT-007 — Arborização Viária no Censo 2022 (Pesquisa Urbanística do Entorno — SIDRA)

### 4.1 Comparativo completo por denominador (Fortaleza vs. Brasil)
Consultas diretas às tabelas oficiais SIDRA `6591`, `9583`, `9584`, `9586` e `10055` (cobertura do Entorno: **99,9%** em Fortaleza e **99,7%** no Brasil) e ao indicador `60029` do IBGE Panorama Municipal (`pesquisas/10058`).

| Tabela SIDRA / Indicador | Unidade / Denominador | Localidade | Total no Universo | **Com Árvores (1+)** | **% Com (s/ Total)** | % Com (s/ Declarados) | **Sem Árvores** | **% Sem (s/ Total)** | Não Declarado (%) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **SIDRA `6591`** | **Moradores em DPPO** | **Fortaleza (CE)** | **2.421.758** | **1.445.371** | **59,68%** | 59,74% | **974.085** | **40,22%** | 2.302 (0,10%) |
| **SIDRA `6591`** | **Moradores em DPPO** | **Brasil** | **174.162.485** | **114.931.627** | **65,99%** | 66,18% | **58.743.840** | **33,73%** | 487.018 (0,28%) |
| **SIDRA `9583`** | **Domicílios DPPO** | Fortaleza (CE) | 858.933 | 516.076 | **60,08%** | 60,14% | 342.063 | 39,82% | 794 (0,09%) |
| **SIDRA `9583`** | **Domicílios DPPO** | Brasil | 63.104.296 | 42.000.091 | **66,56%** | 66,74% | 20.932.667 | 33,17% | 171.538 (0,27%) |
| **SIDRA `9584` (Part. Perm.)** | **Domicílios Part. Permanentes** *(ocupados + vagos + ocasionais)* | **Fortaleza (CE)** | **1.031.262** | **617.855** | **59,91%** *(59,9125%)* | 59,97% | 412.379 | 39,99% | 1.028 (0,10%) |
| **SIDRA `9584` (Part. Perm.)** | **Domicílios Part. Permanentes** | Brasil | 76.476.597 | 50.721.873 | **66,32%** | 66,52% | 25.531.944 | 33,39% | 222.780 (0,29%) |
| **SIDRA `9584` (Todas esp.)** | **Domicílios totais (todas espécies)** | Fortaleza (CE) | 1.032.334 | 618.555 | **59,92%** *(59,9181%)* | 59,98% | 412.746 | 39,98% | 1.033 (0,10%) |
| **SIDRA `9584` (Todas esp.)** | **Domicílios totais (todas espécies)** | Brasil | 76.604.366 | 50.803.119 | **66,32%** | 66,51% | 25.577.261 | 33,39% | 223.986 (0,29%) |
| **SIDRA `9586`** | **Faces de quadra** | Fortaleza (CE) | 90.153 | 45.428 | **50,39%** | 50,69% | 44.190 | 49,02% | 535 (0,59%) |
| **SIDRA `9586`** | **Faces de quadra** | Brasil | 11.412.323 | 6.247.188 | **54,74%** | 55,14% | 5.082.452 | 44,53% | 82.683 (0,72%) |
| **Panorama `10058` / Ind. `60029`** | Nota oficial: `[domicílios urbanos em face de quadra com arborização / domicílios urbanos totais] x 100` | **Fortaleza (CE)** | — | — | **59,91%** *(2022)* | — | — | — | — |

> **Aviso metodológico (M2):** O indicador `60029` do IBGE Panorama também registra `74,8%` para 2010, mas **2010 e 2022 não são comparáveis diretamente** porque o IBGE alterou a metodologia da Pesquisa Urbanística do Entorno no Censo 2022 (por isso o valor de 2010 não é comparado com 2022 na tabela acima).

### 4.2 Distribuição por faixas de árvores (Fortaleza — SIDRA `6591`, moradores em DPPO — M6)
A referência afirma que o Censo 2022 Entorno captura apenas *"presença binária de árvore na face de quadra"*. **Isso é impreciso:** o SIDRA divulga **4 faixas quantitativas** (embora sem espécie, altura, volume de copa ou vitalidade). Os percentuais por faixa abaixo são gerados diretamente em [fact_007_arborizacao_entorno.json](../data/sprint1/recalc/fact_007_arborizacao_entorno.json):

| Faixa de Arborização na Face de Quadra | Moradores Fortaleza (`6591`) | % Fortaleza | Moradores Brasil (`6591`) | % Brasil |
| :--- | :---: | :---: | :---: | :---: |
| Sem árvores | **974.085** | **40,22%** | 58.743.840 | 33,73% |
| De 1 a 2 árvores | 546.371 | 22,56% | 35.608.755 | 20,45% |
| De 3 a 4 árvores | 295.336 | 12,20% | 23.478.847 | 13,48% |
| 5 ou mais árvores | 603.664 | 24,93% | 55.844.025 | 32,06% |
| Não declarado | 2.302 | 0,10% | 487.018 | 0,28% |
| **Total no universo do Entorno** | **2.421.758** | **100,00%** | **174.162.485** | **100,00%** |

### 4.3 Verificação de "974 mil moradores" e diagnóstico da mistura de denominadores (M3)
1. **Observado — "974 mil moradores" se sustenta:** a contagem direta oficial na Tabela SIDRA `6591` é exatamente **974.085 moradores** em Fortaleza vivendo em faces de quadra sem árvores.
2. **Observado — mistura de denominadores na referência:** a referência tomou **59,91%** do IBGE Cidades (Indicador `60029`, cuja nota define o denominador como **domicílios urbanos** — coincidente com `59,9125%` de domicílios particulares permanentes na Tabela `9584`), comparou com **66%** da média brasileira de **moradores** (Tabela `6591`: `65,99%` com árvores) e aplicou `1 - 59,91% = 40,09%` sobre a população total recenseada (`2.428.708`, obtendo `973.669`, a 416 pessoas de `974.085`).
3. **Diferença de universo (observado vs. inferido — M3):** observa-se uma diferença de **6.950 pessoas** entre a população residente total de Fortaleza (`2.428.708`, Tabela `4714`) e o universo de moradores em domicílios particulares permanentes ocupados (DPPO) em setores selecionados para o Entorno (`2.421.758`, Tabela `6591`). *Inferência (sem tabulação direta neste script):* essa diferença decorre de moradores fora do escopo da Tabela `6591`, como residentes em domicílios coletivos, improvisados ou setores censitários não selecionados para a pesquisa de entorno. Além disso, observa-se no SIDRA `6591` que **2.302 moradores** constam na categoria `Não declarado`.
4. **Redação auditável recomendada para `FACT-007`:** *"Censo 2022, Entorno: 59,68% dos moradores de Fortaleza no universo da pesquisa vivem em trecho de via com árvore, contra 65,99% no Brasil; 974.085 vivem em trecho sem árvore (SIDRA 6591)."*

---

## 5. FACT-013 — Preços Oficiais (Gemini API e BigQuery) e Auditoria de TCO

> **Data de corte:** **29/12/2026** (3 dias antes da virada tarifária de 01/01/2027 e 14 dias antes da mudança de *cache writes* do Gemini 4 em 12/01/2027).  
> **Evidências salvas no repositório (R5):** [gemini_pricing_extract.txt](../data/sprint1/recalc/raw/gemini_pricing_extract.txt), [gemini_caching_extract.txt](../data/sprint1/recalc/raw/gemini_caching_extract.txt) e [bigquery_pricing_extract.txt](../data/sprint1/recalc/raw/bigquery_pricing_extract.txt), todos com SHA-256 conferível em [sources_manifest.json](../data/sprint1/recalc/sources_manifest.json).

### 5.1 Preços oficiais da Gemini Developer API e política de Caching (B1, M4)
Fontes primárias consultadas em `2026-12-29`:
- **Preços:** `https://ai.google.dev/gemini-api/docs/pricing` (final: `https://aistudio.google.com/docs/pricing?auto_signin=false`) — extrato salvo SHA-256 `46a84a47b540b9ae45e60bab22a41c9a62b7527fd9eacbab72569bf83b96eed0`.
- **Context Caching:** `https://ai.google.dev/gemini-api/docs/caching` (final: `https://aistudio.google.com/docs/caching?auto_signin=false`) — extrato salvo SHA-256 `0efea87a37a2186b2bfd517fa30ce9e267310154600179aa24d6bc83b0e7a8b4`.

| Modelo (ID oficial na página) | Tier | **Vigente hoje (29/12/2026, até 31/12/2026)** (USD / 1M tokens) | **Anunciado a partir de 01/01/2027** (USD / 1M tokens) | **Anunciado a partir de 12/01/2027** | Variação vs. Ref. |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **Gemini 3.8 Flash** (`gemini-3.8-flash`) | Standard | Input **$0,75** / Output **$3,75** / Cache read **$0,075** / Storage **$0,50/h** | Input **$1,50** (+100%) / Output **$7,50** (+100%) / Cache read **$0,15** (+100%) / Storage **$1,00/h** (+100%) | Sem alteração anunciada | **Confirmado** |
| **Gemini 3.8 Flash** (`gemini-3.8-flash`) | Batch | Input **$0,375** / Output **$1,875** / Cache read **$0,0375** / Storage **$0,50/h** | Input **$0,75** (+100%) / Output **$3,75** (+100%) / Cache read **$0,075** (+100%) / Storage **$1,00/h** (+100%) | Sem alteração anunciada | **Confirmado** |
| **Gemini 3.6 Flash** (`gemini-3.6-flash`) | Standard | Input **$0,75** / Output **$3,75** / Cache read **$0,075** / Storage **$0,50/h** | Input **$1,50** (+100%) / Output **$7,50** (+100%) / Cache read **$0,15** (+100%) / Storage **$1,00/h** (+100%) | Sem alteração anunciada | **Confirmado** |
| **Gemini 3.6 Flash** (`gemini-3.6-flash`) | Batch | Input **$0,375** / Output **$1,875** / Cache read **$0,0375** / Storage **$0,50/h** | Input **$0,75** (+100%) / Output **$3,75** (+100%) / Cache read **$0,075** (+100%) / Storage **$1,00/h** (+100%) | Sem alteração anunciada | **Confirmado** |
| **Gemini Hydrogen** (`gemini-4-hydrogen`) | Standard | Input **$1,50** / Output **$7,50** / Cache read **$0,075** *(implicit caching only)* | Sem alteração em 01/01/2027 | **Cache writes = 1,25x taxa base ($1,875/1M)** com TTL mínimo de 5 min; **desligável por requisição** via `cache_control={"mode": "off"}` | **Achado novo não citado na ref.** |
| **Gemini Hydrogen** (`gemini-4-hydrogen`) | Batch | Input **$0,75** / Output **$3,75** / Cache read **$0,0375** *(implicit caching only)* | Sem alteração em 01/01/2027 | **Fora da mudança por ora** *(sem cobrança de cache write em Batch — B1 corrigido)* | **Confirmado** |
| **Gemini 3.5 Flash-Lite** (`gemini-3.5-flash-lite`) | Standard | Input **$0,30** / Output **$2,50** / Cache read **$0,03** / Storage **$1,00/h** | Sem alteração anunciada | Sem alteração anunciada | **Confirmado** |
| **Gemini 3.5 Flash-Lite** (`gemini-3.5-flash-lite`) | Batch | Input **$0,15** / Output **$1,25** / Cache read **$0,015** / Storage **$1,00/h** | Sem alteração anunciada | Sem alteração anunciada | **Confirmado** |
| **Gemini 3.1 Pro Preview** (`gemini-3.1-pro-preview`) | Standard (≤ 200k) | Input **$2,00** / Output **$12,00** / Cache read **$0,20** / Storage **$4,50/h** | Sem alteração anunciada | Sem alteração anunciada | *Consultado para reconstrução R1* |
| **Grounding (Google Search e Maps)** | Paid Tier | **5.000 req/mês grátis** (compartilhado entre Gemini 3+), depois **$14 / 1.000 req** | Sem alteração anunciada | — | **Confirmado** *(Search: teto padrão **default** de **1.500 req/dia por projeto**, aplicável apenas na **Gemini Developer API**; no Vertex AI a cota padrão é 1.000.000/dia — M4)* |

> **Esclarecimento oficial sobre 12/01/2027 (`B1` verificado diretamente em `ai.google.dev/gemini-api/docs/caching`):**
> - **Standard / interativo:** a partir de 12/01/2027, escritas em cache nos modelos Gemini 4 passam a custar **1,25x** a taxa base de entrada do tier (`$1,875/1M` no `gemini-4-hydrogen` Standard), garantindo TTL mínimo de 5 minutos para o desconto de 95% na leitura (`0,05x`).
> - **Opt-out por requisição:** é possível desligar novas escritas em cache em qualquer requisição passando `cache_control={"mode": "off"}` (pagando `1,0x` na entrada e ainda aproveitando leituras de prefixos já em cache).
> - **Isenção da Batch API (por ora):** *"Batch jobs are not part of this change and continue to use free implicit caching with no cache-write charges for now. Batch API support for the updated caching model will follow in a future update."*

### 5.2 Preços oficiais do Google BigQuery (`https://cloud.google.com/bigquery/pricing?hl=en`)
Extrato salvo em [bigquery_pricing_extract.txt](../data/sprint1/recalc/raw/bigquery_pricing_extract.txt) (SHA-256 `eaee885f0e70e75bf05e0e384ec2588f35b7ef1c9026d4aa2742f61c8f9950d3`):

| Região BigQuery | Preço On-Demand (`Queries on-demand`) | Franquia Gratuita | Custo com 2 TiB/mês escaneados (1 TiB faturável) |
| :--- | :---: | :---: | :---: |
| **Iowa (`us-central1`)** | **US$ 6,25 / TiB** | 1 TiB / mês / conta | **US$ 6,25 / mês** |
| **São Paulo (`southamerica-east1`)** | **US$ 11,25 / TiB** | 1 TiB / mês / conta | **US$ 11,25 / mês** |

### 5.3 Recálculo dos percentuais (80%, 44% e 83,5%) e reconstrução por inferência da inferência interativa (R1)
1. **Sobrepreço de `southamerica-east1` frente a `us-central1` (ref.: 80%):**
   $$\frac{11{,}25 - 6{,}25}{6{,}25} \times 100 = \mathbf{80{,}00\%} \quad \text{(exato)}$$
2. **Economia relativa ao trocar `southamerica-east1` por `us-central1` (ref.: 44%):**
   $$\frac{11{,}25 - 6{,}25}{11{,}25} \times 100 = \mathbf{44{,}4444\%} \quad \text{(arredondado na ref. para 44\%; economia de US\$ 5,00/mês para 2 TiB/mês após 1 TiB grátis)}$$
3. **Economia de inferência interativa (ref.: US$ 2.100,00 → US$ 346,02 = −83,5%):**
   $$\frac{2.100{,}00 - 346{,}02}{2.100{,}00} \times 100 = \mathbf{83{,}5229\%} \quad \text{(arredondado na ref. para 83,5\%)}$$
4. **Reconstrução por inferência (`R1` — premissas NÃO declaradas no plano, mas reconstruíveis por inferência):**
   - **Separação rigorosa:** o texto da referência não declara os tokens por sessão, a taxa de *cache hit* nem o modelo da linha de base de US$ 2.100,00. Entretanto, combinando o volume declarado (`50.000 sessões/mês`), a divisão `80/20` (`40.000` Flash-Lite / `10.000` Hydrogen) e o delta de `+US$ 7,20/mês` ao trocar o cache do Hydrogen (`$0,075/1M`) pelo 3.8 Flash pós-01/01/2027 (`$0,15/1M`, implicando `7,20 / 0,075 = 96M` tokens em cache nas `10.000` sessões = `9.600` tokens em cache por sessão), uma única combinação redonda fecha os três números **no centavo** (calculada em `reconstruct_inference_hypothesis` em [fact_013_finops_precos.json](../data/sprint1/recalc/fact_013_finops_precos.json)):
     - **Premissas inferidas (não declaradas no plano):** `12.000` tokens de entrada/sessão (`9.600` em cache = `80%` hit + `2.400` fora do cache) e `1.500` tokens de saída/sessão.
     - **Otimizado (`80/20` + cache):** `40.000` sessões no `gemini-3.5-flash-lite` (`US$ 190,32`) + `10.000` sessões no `gemini-4-hydrogen` (`US$ 155,70`) = **US$ 346,02** (com delta exato de **+US$ 7,20** se os 20% usarem `gemini-3.8-flash` com cache a `$0,15/1M`).
     - **Linha de base sem otimização (`gemini-3.1-pro-preview`, prompts ≤ 200k: `$2,00` entrada / `$12,00` saída):** `50.000 × (12.000 × $2,00 + 1.500 × $12,00) / 10^6` = **US$ 2.100,00** → economia de **83,52%**.
     - **Consequência analítica relevante:** a economia de **83,5%** mistura o efeito do cache com a **troca de modelo** (saindo de um modelo classe Pro para roteamento 80% Flash-Lite + 20% Hydrogen). Comparada ao próprio `gemini-4-hydrogen` sem cache (`US$ 1.462,50`), a economia seria de **76,34%**.

### 5.4 Auditoria de reprodutibilidade dos totais de TCO (US$ 210,80 MVP e US$ 530,73 Escala)
- **Observado:** Os totais modelados para o Tier 2 (**US$ 210,80/mês** no MVP e **US$ 530,73/mês** em Escala) — assim como **US$ 123,80/mês** no MVP Tier 1 — permanecem **NÃO reproduzíveis** a partir do texto da referência (`8. unknown_url`).
- **Premissas ausentes necessárias para reproduzir os totais de TCO (US$ 210,80 e US$ 530,73):**
  1. **Infraestrutura do Tier 2 (principal lacuna):** especificação e SKUs de Cloud Run (vCPU/RAM/duração/instâncias mínimas), PostgreSQL gerenciado (tier/vCPU/RAM/HA/IOPS para 100 GiB), Redis/Memorystore, classe e egress de 500 GiB no GCS, rede/NAT e observabilidade.
  2. **Volumes do cenário MVP:** o texto informa apenas 5.000 sessões/mês e 5.000 páginas PDF/mês para o MVP, omitindo os volumes de armazenamento (Lakehouse e PostgreSQL) e de varredura mensal no BigQuery desse cenário.
  3. **Processamento Batch de PDFs:** tokens médios por página PDF e divisão entre PDFs nativos (`gemini-3.5-flash-lite` Batch) e escaneados (`gemini-3.8-flash` / `gemini-4-hydrogen` Batch) nos 5.000 (MVP) e 15.000 (Escala) PDFs/mês.
  4. **Premissas de inferência não declaradas explicitamente no plano:** modelo de linha de base (`gemini-3.1-pro-preview` inferido em R1), tokens de entrada/saída por sessão e taxa de *cache hit* (reconstruíveis por inferência em Escala; sem confirmação de que os mesmos parâmetros foram aplicados ao MVP).
- **Notas de escopo (não confundir com lacunas de reprodução do TCO do Tier 2):**
  - A mudança de *cache write* `1,25x` em **12/01/2027** (Standard) é fator de **atualização do TCO para 2027**, não de reprodução do modelo de 2026 (e não afeta Batch por ora).
  - Armazenamento de cache por hora só se aplica a *cache explícito*; a referência fala em *cache implícito*.
  - Volume de Grounding só entra se o modelo incluir chamadas acima da cota gratuita de 5.000 req/mês (não listado entre os volumes modelados).
  - A composição dos **US$ 85,00/mês** do Tier 1 é lacuna apenas para o total de **US$ 123,80/mês** (MVP Tier 1), não para os totais do Tier 2.

---

## 6. Reprodutibilidade, Testes, Erros Plantados (R6) e Manifesto de Fontes

### 6.1 Comandos executados e resultados reais
1. **Regeneração completa dos dados:**
   ```powershell
   uv run scripts/sprint1/recalc_facts.py
   ```
   - Resultado: código de saída `0`; 14 fontes primárias retornaram HTTP `200`; todos os artefatos regenerados em [data/sprint1/recalc/](../data/sprint1/recalc/) sem nenhum arquivo > 5 MB no repositório.
2. **Testes unitários e de integridade reforçados (`R6`):**
   ```powershell
   uv run scripts/sprint1/test_recalc_facts.py
   ```
   - Resultado real: **`16 passed in 0.12s`** (`pytest 9.2.0`, `Python 3.12.10`), cobrindo fórmulas puras, reconstrução inferida R1, gerador H3 independente por `grid_disk`, extratos salvos em disco + hashes SHA-256, igualdade estrita entre extração oficial e tabela estruturada do Gemini, e guarda contra erros plantados.

### 6.2 Demonstração de detecção dos erros plantados fora do repositório (`R6`)
Para comprovar que a suíte reforçada protege os resultados publicados, cada um dos erros descritos no laudo `AUDIT_S1C.md` foi plantado individualmente em uma cópia isolada fora do repositório (`%TEMP%\s1c_mutation_test`) e submetido a `uv run test_recalc_facts.py`:

| # | Erro plantado na cópia fora do repositório | Exit | Resultado real do pytest | Testes que falharam |
| :---: | :--- | :---: | :--- | :--- |
| 1 | **Município errado** (`MUNICIPIO_IBGE = "2304401"`) | `1` | `3 failed, 13 passed in 0.21s` | `test_guard_municipio_ibge_fortaleza_2304400`, `test_guard_sidra_categories_and_raw_file_parsing`, `test_parse_sidra_entorno_extra_filter_avoids_total_collision` |
| 2 | **Preço fixo alterado para `9.99`** (`"input": 9.99` em `build_gemini_structured_comparison`) | `1` | `1 failed, 15 passed in 0.18s` | `test_guard_gemini_structured_comparison_matches_extraction_no_hardcoded_drift` |
| 3 | **Filtro urbano invertido** (`tipo != URBAN_TARGET_TIPO`) | `1` | `1 failed, 15 passed in 0.17s` | `test_guard_urban_filter_not_inverted` |
| 4 | **Coluna errada no parser do Gemini** (`cells[1]` — Free Tier — em vez de `cells[paid_col_idx]`) | `1` | `1 failed, 15 passed in 0.17s` | `test_guard_gemini_parser_selects_paid_tier_column_not_free_tier` |
| 5 | **Categoria SIDRA errada** (`"Arborização - Sem árvores"` mapeada para `"de_1_a_2"`) | `1` | `1 failed, 15 passed in 0.17s` | `test_guard_sidra_categories_and_raw_file_parsing` |
| 6 | **Fórmula de déficit alterada** (`required_area_km2 + green_area_km2`) | `1` | `3 failed, 13 passed in 0.18s` | `test_green_deficit_fortaleza_2022_and_2026`, `test_green_deficit_zero_when_above_target`, `test_green_sensitivity_includes_breakeven_and_is_monotone` |

### 6.3 Manifesto de fontes primárias (2026-12-29 — M1, M5, R5)
Todas as 14 consultas retornaram **HTTP 200** (detalhes completos em [sources_manifest.json](../data/sprint1/recalc/sources_manifest.json); barras verticais escapadas como `%7C` para integridade da tabela Markdown — `M1`):

| Fonte (`source_id`) | URL Primária | Coleta / Verificação (UTC) | Tamanho (bytes) | SHA-256 (bruto / extrato salvo) | No Repositório? |
| :--- | :--- | :---: | :---: | :--- | :---: |
| `ibge_4714_censo2022` | `https://servicodados.ibge.gov.br/api/v3/agregados/4714/periodos/2022/variaveis/93%7C6318%7C614?localidades=N6[2304400]` | 2026-12-29T17:45:51Z | 768 | `ee9e26b5d6e9de4413adaaf9d56ffaee8b952e2144fc32f8a0e9fdb6ccf469c6` | Sim (`raw/ibge_4714_censo2022.json`) |
| `ibge_6579_estimativa_pop` | `https://servicodados.ibge.gov.br/api/v3/agregados/6579/periodos/2024%7C2025%7C2026/variaveis/9324?localidades=N6[2304400]` | 2026-12-29T17:45:52Z | 284 | `151967bcc06cfb41ceb422154cbf79983fc9312db71ab4ef8a7df8484c2537d7` | Sim (`raw/ibge_6579_estimativa_pop.json`) |
| `ibge_malha_municipal_2022_ce_zip` | `https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_municipais/municipio_2022/UFs/CE/CE_Municipios_2022.zip` | down: 17:44:06Z; HEAD: 17:45:52Z | 3.431.440 | ZIP: `ce18ef19e7d993b65a6b00ea7a4442e78ac53c827dadd71e81c208accb1dcf30` / recorte: `daddd4daf57deac07a81d013f62e37e9d09af9a3af8592c21dd2c0bbae191ca0` | Recorte Fortaleza salvo (`97.712 B`) |
| `ibge_areas_urbanizadas_2022_zip` | `https://geoftp.ibge.gov.br/organizacao_do_territorio/tipologias_do_territorio/areas_urbanizadas_do_brasil/2022/Shapefile/AreasUrbanizadas2022_Brasil.zip` | down: 17:44:32Z; HEAD: 17:45:54Z | 54.451.323 | ZIP: `5e41d6c72c4d733f43f95cbe87a7a50861bf8d8032b3d158b703c5198cbdb434` / recorte: `4817773d3bb5783feae784fb2e134bdc1358e424960c07beaa076d8e3832929f` | **ZIP > 5 MB omitido**; recorte Fortaleza salvo (`124.089 B`) |
| `ibge_panorama_10058_meta` | `https://servicodados.ibge.gov.br/api/v1/pesquisas/10058/indicadores/60029%7C95335` | 2026-12-29T17:46:06Z | 834 | `006ef3a069030fb8d24c7aeb7de770299eaf6f24c4b26a930d118d2a7a396b16` | Sim |
| `ibge_panorama_10058_fortaleza` | `https://servicodados.ibge.gov.br/api/v1/pesquisas/10058/indicadores/60029%7C95335/resultados/2304400` | 2026-12-29T17:46:06Z | 784 | `5c219bbce20a8f83fe0e8863a581d72292c7fa812844f6ed44145d260fc6adb0` | Sim |
| `ibge_sidra_6591_moradores` | `https://servicodados.ibge.gov.br/api/v3/agregados/6591/periodos/2022/variaveis/9598%7C1009598?localidades=N1[all]%7CN6[2304400]&classificacao=2[6794]%7C58[95253]%7C14[200,72278,72279,72280,72281,72282]` | 2026-12-29T17:46:08Z | 6.207 | `8ac77d8f2235e3519ae6b761fc4526f086497c680d6b618c48dba8f31b0abfba` | Sim |
| `ibge_sidra_9583_domicilios_dppo` | `https://servicodados.ibge.gov.br/api/v3/agregados/9583/periodos/2022/variaveis/9599%7C1009599?localidades=N1[all]%7CN6[2304400]&classificacao=125[2932]%7C14[200,72278,72279,72280,72281,72282]` | 2026-12-29T17:46:09Z | 5.581 | `596f1b25feb438c7f1a09229f6b539bb39eb87f2cdaeae02ecfd2ed7049adcab` | Sim |
| `ibge_sidra_9584_domicilios_especie` | `https://servicodados.ibge.gov.br/api/v3/agregados/9584/periodos/2022/variaveis/9611%7C1009611?localidades=N1[all]%7CN6[2304400]&classificacao=3[59993,2504,59998]%7C14[200,72278,72279,72280,72281,72282]` | 2026-12-29T17:46:10Z | 15.867 | `fcf166726c40483a756c3ac6a2113fc30948c8a0788e7093d1220e3a2cb3c381` | Sim |
| `ibge_sidra_9586_faces` | `https://servicodados.ibge.gov.br/api/v3/agregados/9586/periodos/2022/variaveis/9488%7C1009488%7C13367%7C13368?localidades=N1[all]%7CN6[2304400]&classificacao=14[200,72278,72279,72280,72281,72282]` | 2026-12-29T17:46:11Z | 9.402 | `f605eb6b7f8ee364f39faf9d11fea79f060d5b1a332cb0d1cfe6358f60a7726a` | Sim |
| `ibge_sidra_10055_cobertura` | `https://servicodados.ibge.gov.br/api/v3/agregados/10055/periodos/2022/variaveis/13369%7C9599%7C13306?localidades=N1[all]%7CN6[2304400]` | 2026-12-29T17:46:12Z | 1.307 | `53acec3488454a94abc42e841be3736dffdbc163bb673b17095eb3ff205c21d7` | Sim |
| `gemini_pricing` | `https://ai.google.dev/gemini-api/docs/pricing` (final: `https://aistudio.google.com/docs/pricing?auto_signin=false`) | 2026-12-29T17:46:15Z | 227.741 (extrato: 8.087) | Extrato salvo: `46a84a47b540b9ae45e60bab22a41c9a62b7527fd9eacbab72569bf83b96eed0` | Sim (`raw/gemini_pricing_extract.txt`) |
| `gemini_caching` | `https://ai.google.dev/gemini-api/docs/caching` (final: `https://aistudio.google.com/docs/caching?auto_signin=false`) | 2026-12-29T17:46:19Z | 125.838 (extrato: 3.493) | Extrato salvo: `0efea87a37a2186b2bfd517fa30ce9e267310154600179aa24d6bc83b0e7a8b4` | Sim (`raw/gemini_caching_extract.txt`) |
| `bigquery_pricing` | `https://cloud.google.com/bigquery/pricing?hl=en` | 2026-12-29T17:46:20Z | 3.198.133 (extrato: 1.125) | Extrato salvo: `eaee885f0e70e75bf05e0e384ec2588f35b7ef1c9026d4aa2742f61c8f9950d3` | Sim (`raw/bigquery_pricing_extract.txt`) |

---

Fontes: IBGE, Censo Demográfico 2022, Estimativas de População, Malha Municipal 2022 e Áreas Urbanizadas 2022; páginas de preços da Google. Consultas em 29/12/2026. Cálculos próprios, sem endosso dos órgãos.

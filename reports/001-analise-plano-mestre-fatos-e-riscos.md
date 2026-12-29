# Report #001 — Análise Crítica do Plano Mestre, Fatos Estratégicos e Riscos (Sprint 0)

> **Data:** 2026-12-29  
> **Sprint:** 0 (Fundação e Leitura Crítica)  
> **Documento analisado:** [Fortaleza em Dados via MCP.txt](../ref/Fortaleza%20em%20Dados%20via%20MCP.txt)  
> **Status dos dados deste report:** Consolidado a partir do documento de referência — **todos os indicadores aguardam verificação em fonte primária na Sprint 1** (ver [FACTS_LOG.md](facts/FACTS_LOG.md)).

> **Atualização de 29/12/2026:** as Sprints 1 e 2 corrigiram vários números e premissas deste report, entre eles a grade H3, o "piso" de 12 m²/hab, a comparação da arborização, a vigência da LC nº 450/2025, as notas da ANPD e a natureza das camadas OMI. O texto abaixo é o registro da Sprint 0; vale o [FACTS_LOG.md](facts/FACTS_LOG.md).

---

## 1. Sumário Executivo

O Plano Mestre em `ref/` propõe uma arquitetura sólida e madura para integrar inteligência urbana multissetorial de Fortaleza e expô-la via Model Context Protocol (MCP). Quatro decisões estruturais merecem ser preservadas como espinha dorsal do projeto:

1. **Hierarquia estrita de coleta:** priorizar APIs REST e geosserviços OGC oficiais (CKAN, Fortaleza em Mapas, IDE-SEFIN, IBGE) → Observação da Terra → pedidos ativos via LAI/e-SIC → *web scraping* ético e LLM apenas onde não há estrutura (DOM e OSINT jornalístico).
2. **Harmonização espacial via Uber H3 + interpolação dasimétrica:** abandonar cruzamentos ingênuos por "nome de bairro" e reconciliar setores censitários, bairros, SERs e AISs na grade hexagonal H3 (Res 8, 9 e 10).
3. **Armazenamento poliglota enxuto:** Lakehouse aberto (GeoParquet / Apache Iceberg v3 + DuckDB Spatial) + PostgreSQL unificado (PostGIS, `h3-pg`, `pgvector`, Apache AGE) + camada semântica aberta (Cube Core / dbt MetricFlow), evitando o "imposto multi-banco".
4. **MCP Federado com descoberta progressiva (*Tool Search*):** aderente à especificação 2026-07-28 (Streamable HTTP stateless), evitando *context bloat* e retornando métricas certificadas com linhagem e atribuição obrigatória.

**Principal ajuste operacional recomendado (aplicado já nesta Sprint 0):** em vez de executar o plano como um bloco monolítico de 12 meses, fatiá-lo em **sprints curtas com micro-entregáveis**, governadas por um **loop agêntico com dois vetos obrigatórios** (Advogado especialista em legislação brasileira + Equipe de Auditoria de Dados), revisando a composição da squad ao término de cada ciclo.

---

## 2. Linha de Base Quantitativa de Fortaleza (Extraída da Referência)

> **Atenção:** Os valores abaixo refletem o que está registrado em `ref/Fortaleza em Dados via MCP.txt` e **estão marcados como `PENDENTE_VERIFICACAO`** até checagem nas fontes primárias (Sprint 1).

| Dimensão | Indicador / Valor na Referência | Fonte Citada na Referência | ID no Fact Ledger |
| :--- | :--- | :--- | :---: |
| População | **2.428.708 hab.** (Censo 2022) / **2.582.360 hab.** (estimativa 2026) | IBGE Cidades | `FACT-001` |
| Área | **312,353 km²** total / **248,86 km²** urbanizada | IBGE / Ref. | `FACT-002` |
| Divisões administrativas | **121 bairros**, **39 Territórios Administrativos**, **12 SERs**, **4.408 setores censitários** | Ipplan / UFC / IBGE | `FACT-002` |
| Ecossistema aberto | **~640–648 datasets** CKAN, **546+ mapas** Fortaleza em Mapas, **214 camadas** IDE-SEFIN | CKAN / Ipplan / SEFIN | `FACT-003` |
| Grade Uber H3 (Res 9) | **2.363 hexágonos** (área urbana) / **2.965** (total municipal) | Cálculo interno ref. (`8. unknown_url`) | `FACT-004` |
| Grade Uber H3 (Res 10) | **16.538 hexágonos** (área urbana) / **20.758** (total municipal) | Cálculo interno ref. (`8. unknown_url`) | `FACT-004` |
| Cobertura vegetal (ICV) | **25,15%** (78,84 km²; 36,46% densa / 63,54% menos densa) — 10 bairros menos vegetados somam **18.190,68 m² (0,02%)** | Estudo UECE (Landsat 8 / 2018) | `FACT-005` |
| Área verde legal protegida | **6,7%** (~20,93 km²; **8,62 m²/hab** em 2022) vs piso legal **12 m²/hab** (LC nº 270/2019) | Levantamento 2017 / LC nº 270/2019 | `FACT-006` |
| Arborização viária | **59,91%** em Fortaleza (vs **66%** média Brasil) → **~974 mil moradores** sem árvore no trecho de rua | IBGE Censo 2022 (Entorno) | `FACT-007` |

---

## 3. Cinco Achados e Insights Estratégicos de Alto Valor

### Achado 1 — A Ilusão das Médias na Infraestrutura Verde
Há três conceitos que o debate público costuma misturar e que **precisam ser separados em métricas distintas** na plataforma:
1. **Cobertura Vegetal Orbital (ICV ~25,15%):** detecta vegetação por satélite, mas boa parte está em lotes privados desprotegidos. Os 10 bairros menos vegetados concentram apenas **0,02%** do total (18.190,68 m²).
2. **Área Verde Legalmente Protegida (~6,7% / 8,62 m²/hab):** muito abaixo do piso legal de **12 m²/hab** do Art. 433 do Código da Cidade (LC nº 270/2019) — gerando déficit estimado de **8,22 km² (base 2022)** e **10,06 km² (base 2026)** (valores recalculáveis de forma auditável na Sprint 4).
3. **Arborização Efetiva na Via Pública (59,91%):** quase **1 milhão de fortalezenses** (~974 mil em 2022) vivem em trechos de rua sem nenhuma árvore.

**Valor imediato:** apenas cruzar Censo 2022 Entorno + áreas verdes legais + LC nº 450/2025 já rende um primeiro produto cívico de altíssimo impacto antes mesmo de integrar satélites caros ou segurança pública.

### Achado 2 — Janela Histórica de Auditoria do Novo Plano Diretor (LC nº 450/2025)
A sanção da **Lei Complementar nº 450/2025** em **27/11/2025** (619 artigos, origem PLC nº 49/2025) cria uma oportunidade única de monitoramento contínuo durante a regulamentação infralegal:
- Ampliação prevista de **~38%** na macrozona natural (ZPAs e ZUS).
- Expansão de **18%** nas APAs.
- Ampliação das **ZEIS Tipo 1 de 45 para 87** e criação das **ZEIS Tipo 4 (Reparação)**.
- Novos instrumentos (IPTU Verde, PEUC, IPTU Progressivo no Tempo) dependentes de decretos regulamentares a rastrear no DOM.

### Achado 3 — Segurança Pública: Ausência do Fogo Cruzado e o Paradoxo Faccional
O documento traz três alertas metodológicos decisivos que impedem erros grosseiros:
- **O Instituto Fogo Cruzado não opera em Fortaleza** (cobre apenas RJ, Recife, Salvador e Belém). Logo, não há API pronta desse tipo para violência armada no Ceará.
- **Granularidade restrita da SUPESP:** os dados públicos são agregados por AIS (13 indicadores + CVLI diário em 2026, com registro oficial de queda de **37,2% em CVLIs** e **44,7% em roubos** no 1º quadrimestre/2026 no Ceará). Microdados pontuais por rua/pichação ficam restritos ao sistema policial *Odin*.
- **Paradoxo estatístico e fluidez territorial:** grupos faccionais frequentemente proíbem roubos em seus próprios territórios, o que **reduz artificialmente os boletins de CVP** e pode enganar algoritmos ingênuos. Além disso, fronteiras mudam rápido (ex.: perda de territórios da GDE/745 para o CV e incorporação pelo TCP em setembro de 2025), inviabilizando rótulos estáticos por bairro.

### Achado 4 — MAUP e Versionamento Histórico (SCD Type 2)
Cruzar polígonos incompatíveis por mera proporção de área gera distorções graves — como alocar população residencial em áreas desabitadas do **Aeroporto Pinto Martins**, do **Parque Estadual do Cocó** ou das **dunas de Sabiaguaba**. Além disso, séries históricas 2010–2026 exigem versionamento `SCD Type 2` (`valid_from`, `valid_to`, `normative_act_id`), pois:
- Fortaleza mudou de **7 Regionais para 12 SERs e 39 Territórios** no fim de 2020 (LC nº 278/2019 e Decreto nº 14.899/2020);
- A SSPDS reconfigurou **AISs em 2014, 2017, 2021** e rearranjos posteriores;
- O zoneamento mudou da **LC nº 62/2009 para a LC nº 450/2025**.

### Achado 5 — Alerta FinOps Imediato (Virada Tarifária em 01/01/2027)
Como hoje é **29/12/2026**, há um gatilho financeiro em apenas **3 dias**:
- **1º de janeiro de 2027:** as tarifas promocionais citadas para Gemini 3.8/3.6 Flash dobram de **US$ 0,75 / US$ 3,75** para **US$ 1,50 / US$ 7,50** por milhão de tokens (igualando a tarifa base citada para Gemini 4 Hydrogen, porém com cache diferente).
- **Roteamento 80/20 + Context Caching:** direcionar 80% das chamadas para Flash-Lite e 20% para modelo maior com prefixo em cache corta a inferência em escala de **US$ 2.100,00 para US$ 346,02/mês (−83,5%)** segundo a modelagem da referência.
- **Arbitragem regional BigQuery:** `southamerica-east1` (US$ 11,25/TiB) custa **80% mais** que `us-central1` (US$ 6,25/TiB) — economia potencial de **44%** para dados públicos sem PII (sujeito a verificação jurídica e recálculo de preços vigentes).

---

## 4. Parecer Preliminar — Lente Jurídica (Legislação Brasileira)

| Norma / Tema | Obrigação / Risco Identificado | Medida Obrigatória no Projeto | Prioridade |
| :--- | :--- | :--- | :---: |
| **LGPD (Lei nº 13.709/2018) e ANPD (NTs nº 54/2025, nº 1/2026 e nº 20/2026)** | **Dado público não é dado livre** para raspagem irrestrita ou treinamento de IA. Tratar dados pessoais oriundos do DOM ou notícias exige base legal (Arts. 7º e 11), finalidade estrita, minimização e **RIPD (Art. 38)**. | Barrar e mascarar PII antes da camada Silver/`pgvector`; respeitar cadência de coleta (evitar sobrecarga); usar **exclusivamente Paid Tier** nas APIs de IA; elaborar RIPD antes da Fase 3. | **Crítica** |
| **LAI (Lei nº 12.527/2011) e Dec. Municipal nº 15.358/2022** | Reúso de bases públicas exige atribuição de fonte; lacunas devem ser atacadas formalmente via e-SIC/LAI (média histórica municipal citada: 7 dias de resposta vs prazo legal de 20+10 dias). | Exibir atribuição padronizada em 100% das respostas MCP e reports; protocolar pedidos e-SIC para inventário arbóreo (SEUMA/URBFOR), vetores definitivos LC nº 450/2025 (Ipplan) e agregados SUPESP. | **Alta** |
| **Licenças Abertas e Propriedade Intelectual** | Risco de contaminação de licença (*share-alike*) ao combinar bases sob **ODbL (OpenStreetMap)** com dados proprietários/derivados; obrigação de atribuição **CC-BY 4.0** (Meta/WRI CHM); distinção entre **Apache 2.0 (Cube Core)** e recursos pagos (Cube Cloud / dbt Cloud MCP). | Criar Matriz de Licenças na Sprint 1 com parecer do Advogado BR antes de fundir camadas OSM/Overture/SEFIN/Ipplan em um mesmo produto derivado. | **Alta** |
| **Direito Urbanístico Municipal** | Versionar e diferenciar regras da LC nº 62/2009 vs LC nº 450/2025 e acompanhar decretos regulamentares pós-sanção para não fornecer orientação urbanística desatualizada. | Rotular toda regra urbanística com ato normativo, data de vigência e status de regulamentação. | **Média-Alta** |
| **Responsabilidade Civil, Reputacional e Ética Territorial** | Mapas criminais ou contratos do DOM expostos sem contexto podem gerar dano reputacional, estigmatização de bairros periféricos ou erro factual grave. | Proibir rankings simplistas de periculosidade; acoplar IPV, escore de confiança e alertas de subnotificação em toda saída de segurança; exigir revisão jurídica em reports públicos. | **Alta** |

---

## 5. Laudo Preliminar — Lente de Auditoria de Dados (*Red Flags*)

Foram detectados **4 pontos de atenção críticos** no documento de referência que **precisam ser auditados na Sprint 1** antes de servirem de base para código ou orçamento:

1. **Citação quebrada (`8. unknown_url`) em números-chave:** o item 8 das referências aparece literalmente como `unknown_url`, mas sustenta cálculos centrais no texto (déficit verde em km², contagem H3, TCO de US$ 210,80 / US$ 530,73 e economias de 44% e 83,5%).  
   *Ação:* recalcular de forma independente e auditar cada fórmula e tabela oficial de preços.
2. **Disponibilidade real e autenticação de APIs/bases:** o documento afirma, entre outros pontos, que:
   - Fortaleza em Mapas v1 não exige token e pode ter instabilidades pontuais;
   - Brazil Data Cube (INPE) passou a exigir autenticação em novembro de 2026;
   - API do INMET limita consultas históricas a janelas de 6 meses;
   - Cobertura vigente do código IBGE `2304400` no Querido Diário precisa ser confirmada.  
   *Ação:* executar bateria de testes empíricos de HTTP/schema na Sprint 1.
3. **Armadilhas semânticas já mapeadas (risco de interpretação errada):**
   - **OMI (IDE-SEFIN):** registra *preços de oferta* ("pedida" do vendedor), **não** valores reais transacionados de ITBI.
   - **Censo 2022 (Entorno):** registra apenas *presença binária* de árvore na face de quadra — sem porte, espécie ou vitalidade.
   - **Meta/WRI CHM v1:** erro médio absoluto (MAE) global de **2,8 m** e mosaico combinando datas distintas (nominalmente 2018–2020), exigindo validação multitemporal com Sentinel-2.
4. **Atualidade de referências 2025–2026:** conferir os links e números exatos de LC nº 450/2025 (SAPL CMFor), Nota Técnica nº 91/2026 (IPECE), Notas Técnicas da ANPD (54/2025, 1/2026, 20/2026), especificação MCP 2026-07-28 e tabelas públicas de preços Gemini/GCP/BigQuery.

---

## 6. Proposta de Próximo Passo (Sprint 1)

**Objetivo:** *Validação Empírica de Fontes & Legal Clearance* (duração sugerida: 3–5 dias).  
**Critérios de aceite:**
1. Testar empiricamente os endpoints prioritários (Fortaleza em Mapas v1, CKAN Fortaleza, IDE-SEFIN WFS/WMS, IBGE APIs, Querido Diário `2304400`) e documentar status HTTP, formatos e latência.
2. Emitir **Matriz de Licenças & Atribuição** revisada pelo Advogado BR (com atenção especial à ODbL/OSM e ao Decreto nº 15.358/2022).
3. Redigir minutas prontas para protocolo dos **3 primeiros pedidos e-SIC/LAI** (inventário arbóreo SEUMA/URBFOR, vetores definitivos LC nº 450/2025 no Ipplan e agregados SUPESP).
4. Recalcular de forma auditável as métricas dependentes de `8. unknown_url` (déficit verde 2022/2026 e preços atuais pós-virada de 01/01/2027).
5. Publicar o **Report #002 — Mapa Real de Disponibilidade das Fontes de Fortaleza** e atualizar o [FACTS_LOG.md](facts/FACTS_LOG.md).

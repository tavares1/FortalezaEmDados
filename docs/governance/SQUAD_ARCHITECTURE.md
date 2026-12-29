# Arquitetura da Squad — Fortaleza em Dados

> **Versão:** 1.0 (Sprint 0 — 2026-12-29)  
> **Status:** Ativo — sujeito a revisão obrigatória ao término de cada sprint  
> **Base de referência:** [Fortaleza em Dados via MCP.txt](../../ref/Fortaleza%20em%20Dados%20via%20MCP.txt)

---

## 1. Princípio de Desenho

A squad do **Fortaleza em Dados** foi desenhada para ser **enxuta, modular e orientada a loop agêntico**: humanos atuam na direção estratégica, validação de valor e decisões críticas, enquanto agentes especializados executam tarefas delimitadas em sprints curtas com entregáveis pequenos.

Duas funções de controle são **obrigatórias, independentes e dotadas de poder de veto bloqueante desde o Dia 0**:

1. **Advogado(a) Especialista em Legislação Brasileira** (`Legal Gate`) — nenhuma fonte entra em produção, nenhum raspador é ativado, nenhum pedido formal é protocolado e nenhum relatório público é divulgado sem aprovação jurídica prévia.
2. **Equipe de Auditoria de Dados** (`Audit Gate`) — nenhuma métrica, tabela harmonizada, índice sintético ou ferramenta MCP é promovida para consumo sem auditoria independente de linhagem, metodologia espacial/estatística, PII e qualidade.

> **Regra de ouro:** a mesma frente que coleta ou constrói um ativo **nunca** audita ou aprova juridicamente o próprio ativo.

---

## 2. Composição Inicial (Core Squad — Sprints 0 a 3)

| Papel | Tipo / Dedicação | Escopo e Responsabilidades | Poder de Veto | Entregas Recorrentes |
| :--- | :--- | :--- | :--- | :--- |
| **Product Owner / Orquestrador Estratégico** | Núcleo (Humano) | Define micro-entregáveis, critérios de aceite, priorização de valor e conduz a cerimônia de revisão da squad ao fim de cada sprint. | Escopo / Go-No-Go de Sprint | Backlog priorizado, ata de revalidação e decisão de ajuste da squad. |
| **Advogado(a) Especialista em Legislação Brasileira** | **Obrigatório desde o Dia 0** | LGPD (Lei nº 13.709/2018) e posicionamentos da ANPD (NTs nº 54/2025, nº 1/2026 e nº 20/2026); LAI (Lei nº 12.527/2011) e Decreto Municipal nº 15.358/2022; Direito Urbanístico de Fortaleza (LC nº 450/2025 — Novo PDPS; LC nº 270/2019 — Código da Cidade; LC nº 278/2019); Propriedade Intelectual e licenças abertas (CC-BY 4.0, ODbL/OSM, Apache 2.0); Responsabilidade Civil e Reputacional. | **Sim — Legal Gate** | *Legal Clearance* por fonte de dados, minutas de pedidos e-SIC/LAI, checklist de minimização de PII, cláusulas de atribuição obrigatória e revisão jurídica de reports antes de publicação. |
| **Equipe de Auditoria de Dados** | **Obrigatório desde o Dia 0** (inicia com 1–2 frentes) | **Independência total da engenharia.** Atua em três eixos:<br>1. *Fontes & Ingestão*: verificação empírica de URLs/APIs, linhagem (SHA-256, Perfil MGB 2.0 / ISO 19115-1:2014), *schema drift* e distinções conceituais (ex.: OMI = preço de oferta, exceto `pgv_faces_quadra_valores`, que é valor fiscal; ITBI = transação declarada, com base de cálculo; Censo Entorno = faixas de quantidade de árvores, sem porte nem espécie).<br>2. *Espacial & Estatística*: controle do MAUP, validação dasimétrica na grade Uber H3 (Res 8–10), versionamento temporal SCD Type 2 (7 → 12 SERs, portarias de AIS 2014/2017/2021, LC 62/2009 → LC 450/2025) e reprodutibilidade matemática de índices (ex.: normalização min-max da NT nº 91/2026 do IPECE).<br>3. *IA, PII & Ética*: varredura anti-PII antes da camada Silver/`pgvector`, *Golden Eval Suite* (meta ≥ 95% de acurácia numérica, espacial e de citação) e auditoria anti-estigmatização territorial. | **Sim — Audit Gate** | Laudos de auditoria por sprint, atualização do [FACTS_LOG.md](../../reports/facts/FACTS_LOG.md), relatório de anomalias e aprovação de *Golden Evals*. |
| **Engenheiro(a) de Dados & Geoprocessamento** | Núcleo Técnico | Executa a hierarquia estrita de coleta (API/OGC → Sensoriamento Remoto → LAI → Scraping ético), arquitetura Medallion (Bronze/Silver/Gold), padronização SIRGAS 2000 (EPSG:4674 / 31984), GeoParquet/Iceberg v3, DuckDB Spatial, PostGIS e Uber H3. | Não (submete aos gates) | Conectores, pipelines Dagster/dbt, tabelas harmonizadas, documentação de metadados MGB 2.0. |
| **Engenheiro(a) de IA, MCP & Segurança** | Núcleo Técnico | Implementa MCP Gateway (especificação 2026-07-28, Streamable HTTP, *Progressive Tool Discovery*), camada semântica aberta (Cube Core / dbt MetricFlow), roteamento e *Context Caching* Gemini (Paid Tier), OAuth 2.1/RBAC e observabilidade OpenTelemetry. | Não (submete aos gates) | Micro-servidores MCP, definições semânticas YAML, suíte de segurança anti-*tool poisoning* e controle FinOps. |

---

## 3. Trilha de Escalabilidade da Squad (Gatilhos Objetivos)

A squad **não cresce por antecipação**, mas mediante **gatilhos objetivos** verificados na cerimônia de revisão ao final de cada sprint:

### 3.1 Expansão Jurídica (de 1 Advogado para Equipe Jurídica)

| Fase / Gatilho Objetivo | Novo Perfil Incorporado | Foco Principal | Estrutura Resultante |
| :--- | :--- | :--- | :--- |
| **Gatilho J1 — Início da Fase 2** (coleta do DOM Fortaleza, API TCE-CE, PNCP e licenças ambientais) | **Advogado(a) em Direito Administrativo, Licitações e Transparência** | Contratos públicos, atos normativos municipais, regulamentações pós-LC nº 450/2025, ritos de recursos administrativos na LAI/e-SIC e responsabilidade em análises de despesas públicas. | Dupla Jurídica (Dados/LGPD/Urbanismo + Administrativo/Transparência) |
| **Gatilho J2 — Início das Fases 3/4** (segurança pública, conflitualidade/OSINT jornalístico, abertura pública ou a pesquisadores credenciados) | **Advogado(a) em Direito Civil, Constitucional e Direitos Humanos** (+ papel formal de **DPO / Encarregado**) | Elaboração e assinatura do **RIPD (Art. 38 LGPD)**, termos de uso e adesão ética para Pesquisadores Credenciados, direito de imagem/honra/reputação em análises territoriais e salvaguardas anti-estigmatização. | **Comitê Jurídico & DPO** (3 frentes especializadas) |

### 3.2 Expansão da Auditoria de Dados

| Fase / Gatilho Objetivo | Novo Perfil Incorporado | Foco Principal |
| :--- | :--- | :--- |
| **Gatilho A1 — Entrada de dados orbitais** (Meta/WRI CHM 1 m, MapBiomas Coleção 11, Sentinel-2/Landsat) | **Auditor(a) Geoespacial & Sensoriamento Remoto** | Máscaras de nuvens, calibração temporal (ex.: mosaico CHM 2018–2020 vs Sentinel-2 recente), erro médio absoluto (MAE), cruzamento com ortofoto 1:1000 e consistência de áreas protegidas. |
| **Gatilho A2 — Entrada de índices compostos e segurança pública** (IPV NT 91/2026, conflitualidade, OSINT) | **Auditor(a) Estatístico, Ético & de Avaliação de LLMs (*Red-Teaming*)** | Testes de sensibilidade e erro ecológico, auditoria do paradoxo de subnotificação de CVP, verificação de decaimento temporal/escore de confiança e ampliação da *Golden Eval Suite* (≥ 50 perguntas multi-domínio). |

### 3.3 Papéis Sob Demanda (Ativação Pontual)

- **Pesquisador(a) Urbano / Políticas Públicas:** ativado na construção de reports temáticos de alto impacto (ex.: Déficit Verde, PDPS, IPV) e na articulação institucional/acadêmica com UFC (LEV, LEHAB, LABOCLIMA), UECE e IPECE.
- **Especialista FinOps / SecOps:** ativado antes da subida de ambiente gerenciado em nuvem (Cloud Run / PostgreSQL gerenciado / BigQuery em `us-central1`), validação de OAuth 2.1 + CIMD + RFC 9728/8707 e monitoramento de tarifas pós-01/01/2027.

---

## 4. Matriz RACI & Portões de Qualidade (Gates)

**Legenda:** `R` = Responsável (executa) | `A` = Aprovador final (Accountable) | `V` = **Veto bloqueante** | `C` = Consultado | `I` = Informado

| Artefato / Decisão | PO / Orquestrador | Advogado(a) BR (Equipe Jurídica) | Auditoria de Dados | Eng. Dados / Geo | Eng. IA / MCP |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Admissão de nova fonte de dados (API / scraping / satélite)** | A | **V** (Licença, LGPD, LAI) | **V** (Qualidade & linhagem) | R | I |
| **Ativação de raspador (ex.: DOM / OSINT)** | A | **V** (Base legal & ANPD) | C (Rate/impacto) | R | C |
| **Pedido formal via e-SIC / LAI** | A | R / **V** (Redação legal) | C (Escopo técnico) | C | I |
| **Pipeline Silver / Gold (H3, dasimetria, SCD Type 2)** | I | C (Minimização PII) | **V** (Topologia, MAUP, fórmula) | R | I |
| **Índice sintético ou métrica certificada (YAML)** | A | C (Risco reputacional) | **V** (Fórmula & erro ecológico) | R | C |
| **Nova ferramenta MCP / Server** | A | **V** (Atribuição & salvaguardas) | **V** (Golden Eval ≥ 95%) | C | R |
| **Report analítico / Fact Sheet (`reports/`)** | A | **V** (Revisão jurídica) | **V** (Checagem de fatos) | C | C |
| **Revisão e reestruturação da Squad (fim de sprint)** | A / R | C | C | I | I |

---

## 5. Regras Inegociáveis de Operação Jurídica e de Auditoria

1. **Zero PII na Silver/Vector Store:** nenhum CPF, RG, telefone, endereço residencial privado ou nome de cidadão comum pode atravessar a camada Bronze para Silver ou `pgvector`.
2. **Atribuição obrigatória na saída:** toda resposta do MCP e todo report deve citar explicitamente fonte primária, data/versão e licença aplicável (ex.: `"Fonte: Prefeitura Municipal de Fortaleza — Fortaleza em Mapas (Ipplan Fortaleza)"`).
3. **Paid Tier para APIs de IA:** qualquer processamento documental ou OSINT via API Gemini deve rodar exclusivamente em *Paid Tier*, evitando uso de dados em treinamento de modelos.
4. **Proibição de rótulos absolutos em segurança pública:** proibido publicar rankings simplistas de "bairros mais perigosos" ou atribuir controle faccional homogêneo a um bairro inteiro.
5. **Distinção rigorosa de status de fato:** nenhum número não verificado em fonte primária pode ser citado como verdade confirmada — deve constar como `PENDENTE_VERIFICACAO` no [FACTS_LOG.md](../../reports/facts/FACTS_LOG.md).

# Modelo Operacional: Sprints Curtas, Revalidação e Loop Agêntico

> **Versão:** 1.0 (Sprint 0 — 2026-12-29)  
> **Status:** Ativo  
> **Documento relacionado:** [SQUAD_ARCHITECTURE.md](SQUAD_ARCHITECTURE.md)

---

## 1. Filosofia de Micro-Entregáveis

O roadmap original de 12 meses do documento-base é macro e ambicioso demais para ser executado em grandes lotes. Neste projeto, ele é fatiado em **sprints curtas de 1 semana (ou micro-ciclos de 3 a 5 dias)** orientadas a valor incremental verificável.

Toda sprint — sem exceção — deve produzir **4 saídas obrigatórias**:

1. **Entregável Técnico ou Documental Testável:** um artefato pequeno, versionado no repositório e passível de reprodução imediata.
2. **Valor Analítico Publicável:** um report temático em `reports/` ou uma atualização substancial do [FACTS_LOG.md](../../reports/facts/FACTS_LOG.md) destacando descobertas, contradições e fatos interessantes.
3. **Parecer Jurídico (`Legal Gate`):** verificação de conformidade (LGPD, LAI, licenças, PII, atribuição, responsabilidade civil) registrada para tudo que foi tocado na sprint.
4. **Laudo de Auditoria de Dados (`Audit Gate`):** validação independente de fontes, linhagem, cálculos, premissas espaciais/estatísticas e status de confiabilidade.

---

## 2. O Loop Agêntico de 6 Estágios

```mermaid
flowchart TD
    S1["1. Scope e Squad Check<br/>(Micro-escopo, criterios de aceite e tamanho da squad)"]
    S2["2. Agentic Execution<br/>(Execucao paralela dos agentes sobre escopo restrito)"]
    S3{"3. Data Audit Loop<br/>(Fontes, linhagem, matematica, vies e PII)"}
    S4{"4. Legal Gate Loop<br/>(LGPD, ANPD, LAI, licencas e risco civil)"}
    S5["5. Value Packaging<br/>(Reports, FACTS_LOG e ADRs)"]
    S6["6. Sprint Revalidation e Squad Review<br/>(Valor gerado, premissas e right-sizing da squad)"]
    ESC["Escalonamento Humano<br/>(Decisao estrategica ou mudanca de escopo)"]

    S1 --> S2
    S2 --> S3
    S3 -- "Reprovado (ate 2 iteracoes)" --> S2
    S3 -- "Falha persistente" --> ESC
    S3 -- "Aprovado" --> S4
    S4 -- "Veto / Ajuste obrigatorio" --> S2
    S4 -- "Aprovado" --> S5
    S5 --> S6
    S6 -- "Proxima micro-sprint" --> S1
```

### Detalhamento Operacional por Estágio

| Estágio | Objetivo | Critério de Saída | Limite de Loop |
| :--- | :--- | :--- | :--- |
| **1. Scope & Squad Check** | Travar o menor entregável de maior valor, os critérios de aceite e confirmar se a squad atual cobre todos os riscos do ciclo. | Backlog da sprint fechado + papéis ativos confirmados. | 1 rodada |
| **2. Agentic Execution** | Executar coleta, validação, código, análise ou redação em paralelo com agentes especializados. | Artefatos brutos + evidências prontos para inspeção. | — |
| **3. Data Audit Loop** | Rodar verificações automatizadas e análise crítica independente (URLs reais, hashes, fórmulas, anomalias, MAUP, PII). | Laudo `APROVADO`, `APROVADO_COM_RESSALVA` ou `REPROVADO` (com feedback estruturado). | Máx. **2 retries** automáticos; na 3ª falha, escala ao humano. |
| **4. Legal Gate Loop** | Submeter fontes, rasters, raspagens, minutas LAI e textos ao Advogado BR (e equipe jurídica quando expandida). | Parecer `LIBERADO`, `LIBERADO_COM_CONDICIONANTE` ou `VETADO`. | Veto bloqueia promoção até adequação completa. |
| **5. Value Packaging** | Consolidar fatos novos, riscos e insights em report Markdown + atualização do Fact Ledger + ADRs (se houver decisão arquitetural). | Documentos linkados no repositório e prontos para leitura executiva. | 1 rodada |
| **6. Sprint Revalidation & Squad Review** | Encerrar a sprint respondendo formalmente às 4 perguntas obrigatórias abaixo. | Ata curta registrada + decisão de ajuste da squad e proposta da próxima sprint. | Obrigatório em toda sprint |

### As 4 Perguntas Obrigatórias da Revalidação de Sprint

1. **Valor:** O entregável desta sprint gerou valor concreto e utilizável hoje (não apenas preparação abstrata)?
2. **Premissas:** Alguma premissa de [Fortaleza em Dados via MCP.txt](../../ref/Fortaleza%20em%20Dados%20via%20MCP.txt) caiu por terra, mudou de preço, quebrou endpoint ou exigiu correção?
3. **Squad:** Precisamos **ativar, dividir, consolidar ou pausar** algum papel (especialmente Jurídico ou Auditoria de Dados)?
4. **Próximo passo:** Qual é o **menor próximo entregável** de maior impacto e menor risco?

---

## 3. Protocolo de Revisão da Squad (*Squad Right-Sizing Checklist*)

Ao final de cada sprint, o PO/Orquestrador aplica este checklist rápido:

- [ ] Houve fila ou gargalo no **Legal Gate**? → *Sinal para ativar o próximo especialista jurídico (Gatilho J1 ou J2).*
- [ ] Entrou novo tipo de dado (raster/satélite, PDF escaneado, série criminal ou OSINT)? → *Sinal para ativar auditoria especializada (Gatilho A1 ou A2).*
- [ ] Alguma regra de negócio ou dado exigiu conhecimento de domínio urbano/acadêmico profundo? → *Sinal para convocar Pesquisador(a) Urbano/Políticas Públicas.*
- [ ] Algum papel não entregou valor nem bloqueou risco nas últimas 2 sprints? → *Sinal para pausar ou fundir o papel.*
- [ ] O custo de inferência/infraestrutura cresceu ou aproximou-se de mudança tarifária (ex.: virada de 01/01/2027)? → *Sinal para ativar revisão FinOps.*

**Saída da revisão:** manter `CORE` ou registrar mudança explícita em [SQUAD_ARCHITECTURE.md](SQUAD_ARCHITECTURE.md) com justificativa.

---

## 4. Backlog Granular da Fase 1 em Micro-Sprints (Sprints 0 a 6)

| Sprint | Nome | Micro-Entregáveis Técnicos / Documentais | Report / Valor Gerado | Foco Jurídico | Foco Auditoria |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **0** *(Atual)* | Governança & Diagnóstico Base | `SQUAD_ARCHITECTURE.md`, `SPRINT_AND_AGENTIC_LOOP.md`, `FACTS_LOG.md` inicial | **Report #001:** Análise crítica do Plano Mestre, fatos, riscos e alertas | Parecer preliminar LGPD/ANPD/LAI/Licenças | Identificação de *red flags* (incl. citação `8. unknown_url`) |
| **1** | Validação Empírica de Fontes & *Legal Clearance* | Teste real de endpoints: Fortaleza em Mapas v1, CKAN Fortaleza, IDE-SEFIN WFS/WMS, IBGE, Querido Diário (`2304400`); minutas dos 3 primeiros pedidos e-SIC/LAI (inventário arbóreo SEUMA, vetores LC nº 450/2025 Ipplan, agregados SUPESP) | **Report #002:** Mapa Real de Disponibilidade, Esquemas e Lacunas das Fontes de Fortaleza | Matriz de Licenças & Atribuição (CC-BY 4.0, ODbL, Decreto 15.358/2022) + revisão legal das minutas e-SIC | Teste empírico de latência/status HTTP, validação de referências quebradas e checagem semântica de campos (OMI vs ITBI) |
| **2** | Espinha Dorsal Territorial & MDM Canônico | Tabela mestra dos 121 bairros (Decreto nº 14.498/2019), 39 Territórios, 12 SERs (LC nº 278/2019 / Dec. 14.899/2020) e 4.408 setores censitários em SIRGAS 2000 (EPSG:4674 / 31984) + versionamento SCD Type 2 | **Report #003:** Raio-X das Mudanças Territoriais de Fortaleza (7 → 12 SERs e impactos em séries históricas) | Verificação dos atos normativos vigentes de delimitação territorial | Validação topológica (`ST_MakeValid`), soma de áreas vs 312,353 km², chaves únicas e zero anacronismo |
| **3** | Grade Uber H3 (Res 8–10) & Piloto Dasimétrico | Geração da malha H3 sobre Fortaleza + piloto de interpolação dasimétrica (CNEFE `NV_GEO_COORD=1` + pegadas de edificações) em **1 regional piloto** antes de escalar à cidade inteira | **Report #004:** Quanto o join por "nome de bairro" distorce Fortaleza (comparativo dasimétrico vs proporcional) | Checagem de minimização de dados CNEFE/lotes (sem PII) | Conferência da contagem real de hexágonos vs ref. (Res 9/10) e auditoria de erro residual populacional |
| **4** | 1ª Vertical de Alto Valor: Diagnóstico Verde & Legal | Cruzamento Censo 2022 Entorno (arborização viária) + áreas verdes legais vs meta da LC nº 270/2019 (12 m²/hab) e SBAU (15 m²/hab) + macrozonas da LC nº 450/2025 | **Report Especial #005:** Déficit Verde de Fortaleza (bairros críticos vs média municipal) | Auditoria jurídica das metas da LC nº 270/2019 e status de regulamentação da LC nº 450/2025 | Reconciliação matemática do déficit (2022 vs 2026) e separação rigorosa: cobertura vegetal vs área verde legal vs árvore em via |
| **5** | MVP MCP Server (`mcp-geo-territorio`) | Primeiro micro-servidor MCP (Streamable HTTP) com 3–4 ferramentas âncora: `resolve_location`, `spatial_profile`, `check_zoning_pdps`, `list_data_catalog` + atribuição automática | **Report #006:** Primeiras consultas reais via agente + resultados da *Golden Eval* inicial (15 perguntas) | Verificação de cláusula de atribuição em 100% das respostas + revisão de riscos de uso | Execução da *Golden Eval* (15 perguntas contra dados oficiais; meta ≥ 95%) e testes de segurança básica |
| **6** | Revalidação de Fase & Decisão de Expansão da Squad | Auditoria consolidada do MVP + decisão Go/No-Go para Fase 2 (Clima/Satélite/DOM/Gemini Batch) + plano FinOps 2027 | **Report #007:** Balanço da Fase 1 e Arquitetura Revisada para Fase 2 | Decisão de ativação do **Gatilho J1** (Direito Administrativo/Licitações/Transparência) | Decisão de ativação do **Gatilho A1** (Auditoria Geoespacial & Sensoriamento Remoto) |

---

## 5. Definição de Pronto (DoD) para Qualquer Micro-Entregável

Um item só é marcado como concluído quando atender a todos os critérios abaixo:
- Código, dados ou documento versionado no caminho padronizado do repositório.
- Fonte primária e data de coleta explicitadas (sem links quebrados ou `unknown_url`).
- Fatos novos ou revisados registrados no [FACTS_LOG.md](../../reports/facts/FACTS_LOG.md).
- Aprovação explícita dos dois portões (`Audit Gate` e `Legal Gate`) sem pendência bloqueante.
- Nota curta de revalidação respondendo se a squad ou a sprint seguinte precisam de ajuste.

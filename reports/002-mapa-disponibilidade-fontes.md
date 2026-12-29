# Report #002 — Mapa Real de Disponibilidade, Esquemas e Lacunas das Fontes de Fortaleza (Sprint 1-A)

> **Status:** **RASCUNHO — AGUARDANDO NOVA VERIFICAÇÃO DO AUDIT GATE E PARECER DO LEGAL GATE** *(revisão 1 de 2 após laudo [AUDIT_S1A.md](auditoria/AUDIT_S1A.md))*  
> **Coletas empíricas:**
> - **Coleta 1 (inicial, arquivada):** `2026-12-29T17:38:15Z` a `17:42:01Z` (43 endpoints) — [runs/20261229T173815Z/](../data/sprint1/endpoints/runs/20261229T173815Z/)
> - **Coleta 2 (final revisada):** `2026-12-29T18:11:19Z` a `18:20:21Z` (55 endpoints) — [endpoints_results.json](../data/sprint1/endpoints/endpoints_results.json) | [endpoints_summary.csv](../data/sprint1/endpoints/endpoints_summary.csv) | [runs/20261229T181119Z/](../data/sprint1/endpoints/runs/20261229T181119Z/)  
> **Script reproduzível:** [probe_endpoints.py](../scripts/sprint1/probe_endpoints.py) (`uv run scripts/sprint1/probe_endpoints.py`)  
> **Documentos relacionados:** [CATALOGO_FONTES.md](../docs/sources/CATALOGO_FONTES.md) | [Propostas de Fatos S1-A](facts/propostas/S1A.md) | [Matriz de Licenças S1-B](../docs/legal/MATRIZ_LICENCAS_ATRIBUICAO.md)  
> **Aviso de governança:** Este documento continua como **rascunho técnico**. Nenhuma fonte, camada ou alteração de fato está aprovada para produção antes do novo laudo do **Audit Gate** e do parecer do **Legal Gate**.

---

## 1. Sumário Executivo

A validação empírica da Sprint 1-A testou **55 endpoints** na coleta final revisada (`2026-12-29T18:11:19Z`–`18:20:21Z`, complementando a coleta inicial de 43 endpoints em `17:38:15Z`–`17:42:01Z`) em **8 plataformas prioritárias** (Fortaleza em Mapas, CKAN Fortaleza, IDE-SEFIN, IBGE, Querido Diário, INPE Brazil Data Cube, INMET e SUPESP). As requisições foram exclusivamente de leitura (`GET`/`HEAD`), com cadência sequencial ≥ 1,05 s por host (inclusive em redirecionamentos), backoff exponencial (2 s, 4 s), registro de todas as tentativas, separação entre autenticação observada e inferida, e zero download de registros individuais de OMI ou ITBI.

### Panorama Consolidado (Coleta 2 — `2026-12-29T18:11:19Z` a `18:20:21Z`)

| Resultado HTTP / Rede | Qtd. Endpoints | Onde Ocorreu |
| :--- | :---: | :--- |
| **HTTP 200 (OK)** | **44** | Fortaleza em Mapas (6), CKAN Fortaleza (6), IDE-SEFIN portal/WFS/WMS/linhagens/esquemas (15), IBGE (5), Querido Diário URL atual `/cities` e `/openapi.json` (2), INPE BDC URL atual + aviso + FAQ (5), INMET catálogos/portal/ZIPs HEAD (5) |
| **HTTP 206 (Partial Content)** | **1** | INPE BDC COG Sentinel-2 NDVI (`Range: bytes=0-1023`, anônimo) |
| **HTTP 204 (No Content)** | **2** | INMET `/estacao/` sem token (janelas de 6 e 12 meses na estação `A369`) |
| **HTTP 403 (Forbidden)** | **4** | IDE-SEFIN WCS (1), IDE-SEFIN GeoNetwork (1) e SUPESP `ce.gov.br` + `supesp.ce.gov.br` sob `truststore` via WAF F5 (2) |
| **HTTP 404 (Not Found)** | **1** | INPE BDC URL legada da referência (`brazildatacube.dpi.inpe.br/stac/`) |
| **HTTP 503 (Service Unavailable)** | **1** | Querido Diário `/gazettes?territory_ids=2304400&size=5` (`no available server` após 9 tentativas; na Coleta 1 às `17:40Z` havia retornado HTTP 200 com `total_gazettes: 0`) |
| **Erro TLS / Conexão (sem HTTP)** | **2** | Querido Diário URL legada (`api.queridodiario.ok.org.br`, `SSLV3_ALERT_HANDSHAKE_FAILURE`) e SUPESP sob `certifi` padrão (`CERTIFICATE_VERIFY_FAILED`) |
| **Total sondado** | **55** | Todas as métricas reproduzíveis em [endpoints_summary.csv](../data/sprint1/endpoints/endpoints_summary.csv) |

### Principais Descobertas Empíricas (Fatos Observados)

1. **Núcleo municipal e federal respondeu nas três chamadas de 29/12/2026 (`R7`):** Os 23 endpoints principais de Fortaleza em Mapas (6), CKAN Fortaleza (6), IBGE (5) e IDE-SEFIN WFS/WMS/esquemas (6) responderam **HTTP 200** nas 3 chamadas em 29/12/2026, sem autenticação observada (latências medianas de **261,58 ms** em IBGE Localidades a **1.086,60 ms** em Fortaleza em Mapas GeoJSON `id=21`). **Atenção:** esse teste pontual de poucos minutos não comprova estabilidade contínua — estabilidade operacional exige monitoramento em dias e horários distintos. Além disso, **WCS** e **GeoNetwork** da IDE-SEFIN retornaram **HTTP 403**.
2. **Contagens de catálogo (`FACT-003`, `R1` e `R9`):**
   - **IDE-SEFIN:** O número **214** citado na referência provém da notícia oficial de **05/09/2023** (`ide-cara-nova`, catálogo de metadados naquela data — número histórico desatualizado, não erro de digitação). Em 29/12/2026, o WMS lista **358 camadas nomeadas**, **dentro das quais estão todas as 319 FeatureTypes do WFS** (`WFS - WMS = 0`, não se somam; 39 entradas são exclusivas do WMS).
   - **CKAN Fortaleza:** **640 datasets**, **12 grupos** e **44 organizações**, **incluindo ao menos 2 datasets (`audit-ds-1788124357`, `pentestread2026`) e 2 organizações (`audit-org-1788124347`, `pentest-org-2026`) com nome de teste**. Em coerência com [MATRIZ_LICENCAS_ATRIBUICAO.md](../docs/legal/MATRIZ_LICENCAS_ATRIBUICAO.md), **279 dos 640 datasets** não têm licença preenchida.
   - **Fortaleza em Mapas:** **546 mapas** em `/api/v1/maps` (124 WMS / 123 WFS no OWS).
3. **OMI camada a camada e bloqueio preventivo no ITBI (`FACT-011`, `B1`, `R2` e `R3`):**
   - As cinco camadas `OMI:*` **não são todas preço de oferta**: `ouv_preco_mercado_terreno`, `mercado_condominios_apartamento` e `mercado_condominios_salas` registram **preço de oferta** (confirmado no resumo WFS e/ou linhagem do portal); `mercado_condominios_casas` fica como **provável oferta, não confirmada** (sem resumo nem linhagem); e **`OMI:pgv_faces_quadra_valores` é valor fiscal** (vinculado ao 1º lançamento do IPTU e à LC nº 033/2006 — PGV).
   - A atualização diária do OMI tem fonte oficial para apartamentos na [página inicial da IDE-SEFIN](https://ide.sefin.fortaleza.ce.gov.br/) (`Taxa de atualização: Diário`) — frequência **declarada** para apartamentos; efetiva não verificada.
   - A camada `TRIBUTARIO:itbi_dados` registra transações declaradas com pagamento do débito extinto (linhagem no portal), traz `valor_base_calculo` (não o preço de contrato) e apresenta **risco concreto de reidentificação** (combina localização, características do imóvel, data e valores). Fica marcada como **NÃO BAIXAR REGISTROS ATÉ PARECER DO LEGAL GATE**.
4. **Querido Diário (`2304400`): zero edições, alta latência, instabilidade registrada e obstáculo de CAPTCHA (`R4` e `R5`):** A URL legada (`api.queridodiario.ok.org.br`) falha em TLS. Na URL ativa (`queridodiario.ok.org.br/api/*` → `api.queridodiario.org.br/*`), a Coleta 1 (`17:38Z`) obteve HTTP 200 com **`total_gazettes: 0`** (`gazettes: []`) e latência mediana/máxima de `9.591,18 ms / 18.628,37 ms` em `/gazettes` (e máximo de `26.110,96 ms` em `/openapi.json`). Na Coleta 2 (`18:11Z`), a instabilidade ficou gravada em `attempts_detail`: `/gazettes` retornou **HTTP 503** após 7 `ReadTimeout` e 2 `HTTP 503` (mediana `30.317,52 ms`, máximo `30.336,95 ms`), `/cities/2304400` teve 3 `ReadTimeout` em `run3` (mediana `1.500,51 ms`, máximo `30.314,43 ms`) e `/openapi.json` sofreu 8 `HTTP 503` antes de responder 200 (mediana `468,52 ms`, máximo `24.563,22 ms`). O campo `level: "1"` não prova cobertura (é *openness level* na OpenAPI); a ausência é sustentada por `total_gazettes: 0` e falta de raspador no repositório oficial, onde comentário de 07/01/2025 na [issue #612](https://github.com/okfn-brasil/querido-diario/issues/612) reporta **CAPTCHA** no DOM de Fortaleza.
5. **INPE Brazil Data Cube (`FACT-014`, `M2` e `M3`):** A URL legada (`brazildatacube.dpi.inpe.br/stac/`) retorna HTTP 404. A URL oficial atual (`https://data.inpe.br/bdc/stac/v1/`) respondeu **HTTP 200** anonimamente em 29/12/2026 (80 coleções; **228 itens/composições de 16 dias** em `S2-16D-2` sobre Fortaleza; COG NDVI Range `HTTP 206`). A autenticação foi lançada em **24/11/2026**; há divergência de um dia entre o comunicado oficial (*"até 04 de janeiro de 2027... Após o término desse prazo"*) e o [FAQ oficial](https://data.inpe.br/docs/faq/) (*"A partir de 04 de janeiro de 2027"*), recomendando concluir a migração até **03/01/2027**.
6. **INMET (`FACT-014`, `R6`, `R8`, `M1` e `M9`):** As rotas da API tiveram as **menores latências medianas da bateria** (**171,27 a 252,41 ms**). Nenhuma estação de Fortaleza consta hoje nos catálogos da API (`/estacoes/T` e `/estacoes/M`), **mas a série histórica de Fortaleza existe nos pacotes ZIP oficiais**: confirmamos `INMET_NE_CE_A305_FORTALEZA_01-01-2025_A_31-12-2025.CSV` no diretório central de `2025.zip` (90.898.634 B, `HEAD 200`), ausente em `2026.zip` (90.261.887 B, `HEAD 200`; última leitura registrada em 30/01/2025 segundo `AUDIT_S1A.md`). As rotas anônimas `/estacao/` voltaram vazias (**HTTP 204**; exigência de token é a hipótese mais provável), mantendo o limite de 6 meses como **`PENDENTE_VERIFICACAO`**.
7. **SUPESP:** Para este cliente, rede e data (29/12/2026), falha TLS sob `certifi` padrão (`CERTIFICATE_VERIFY_FAILED`) e **HTTP 403 Forbidden** via WAF F5/Volterra (`sp4-sao`) sob `truststore` do SO em `ce.gov.br` e `supesp.ce.gov.br`, sem contorno.
8. **GTFS no CKAN:** **1 dataset** (`especificacao-geral-feed-transito-gtfs-010-2025`, ETUFOR, licença `other-open`), com recurso `GTFS 03/2026` (`arquivo_google.zip`, **8.263.085 bytes**, `last_modified: 2026-04-01`, HTTP 200, SHA-256 em streaming sem gravar > 5 MB).

---

## 2. Metodologia, Controle de Qualidade e Comparativo Entre Coletas

Todos os números deste relatório constam nos arquivos de `data/sprint1/endpoints/`, gerados por [probe_endpoints.py](../scripts/sprint1/probe_endpoints.py) em duas execuções preservadas separadamente (`M7`):

| Aspecto | Coleta 1 (`runs/20261229T173815Z`) | Coleta 2 (`runs/20261229T181119Z`, canônica atual) |
| :--- | :--- | :--- |
| Janela UTC | `2026-12-29T17:38:15Z` a `17:42:01Z` | `2026-12-29T18:11:19Z` a `18:20:21Z` |
| Endpoints | 43 | 55 (removido `inmet_token_route_check` — `M9`; adicionados 13 endpoints de evidência: linhagens OMI/ITBI, notícia 2023, home/licenças IDE-SEFIN, WCS, GeoNetwork, FAQ INPE e `2025.zip`) |
| Contagens de negócio | CKAN 640/12/44, Mapas 546/124/123, IDE-SEFIN 319 WFS / 358 WMS, INPE 80 coleções / 228 itens, INMET 662 / 86 | **Idênticas** em todos os endpoints comuns |
| Mudanças observadas entre coletas | `querido_diario_atual_gazettes_2304400`: HTTP 200 (`total_gazettes: 0`) | `querido_diario_atual_gazettes_2304400`: **HTTP 503** após 9 tentativas (`7 ReadTimeout + 2 HTTP 503`), comprovando a instabilidade em `data/` (`R4` e `M6`). Seis respostas válidas mudaram de `sha256_raw` sem mudança de contagem (`fortaleza_mapas_geojson_bairros`, `inpe_bdc_stac_v1_root`, `inpe_bdc_stac_v1_collections`, `inmet_dados_historicos_portal`, `supesp_estatisticas_os_tls`, `supesp_dominio_alternativo_os_tls`), demonstrando que o hash prova a cópia salva e não a imutabilidade remota (`M8`). |
| Minimização anti-PII | `creator_user_id` presente nas 2 amostras CKAN | `creator_user_id` removido automaticamente pelo script antes de salvar `ckan_package_show_gtfs.json` e `ckan_package_search_gtfs.json`, com registro separado de `sha256_raw` e `sha256_saved` |

---

## 3. Mapa de Disponibilidade por Fonte (Observado em 29/12/2026)

```mermaid
flowchart LR
    subgraph RESPONDERAM["Responderam HTTP 200 nas 3 Chamadas (29/12/2026)"]
        FM["Fortaleza em Mapas v1 + OWS<br/>546 mapas / 124 WMS / 123 WFS"]
        CK["CKAN Fortaleza v3 + GTFS<br/>640 datasets (incl. teste) / 279 sem licenca"]
        SF["IDE-SEFIN WFS e WMS<br/>358 WMS contendo 319 WFS (WCS e GeoNetwork: 403)"]
        IB["IBGE v1 / v3 / v4<br/>Localidades, Agregados, Malhas"]
    end
    subgraph CONDICIONADAS["Condicionadas ou em Transicao"]
        INPE["INPE BDC STAC v1<br/>200/206 hoje; exigencia 04/01/2027 (FAQ) ou apos (aviso)"]
        INMET["INMET API + Portal ZIP<br/>API 204 sem token; A305 existe nos ZIPs ate 2025"]
    end
    subgraph LACUNAS["Lacunas ou Bloqueios"]
        QD["Querido Diario 2304400<br/>0 edicoes (Coleta 1), 503/Timeout (Coleta 2); CAPTCHA citado em 2025"]
        SUP["SUPESP Estatisticas<br/>TLS certifi erro + WAF F5 HTTP 403 (neste cliente/rede/data)"]
    end
```

### 3.1 Fortaleza em Mapas, CKAN Fortaleza e IBGE
- **Fortaleza em Mapas:** 6/6 endpoints responderam **HTTP 200** nas 3 chamadas (`393,83` a `1.086,60 ms` mediana; `451,58` a `1.164,01 ms` máximo). Catálogo `/api/v1/maps`: **546 mapas**; GeoServer OWS: **124 WMS / 123 WFS**; `geojson?id=21`: **121 bairros** (`830.507 B`).
- **CKAN Fortaleza:** 6/6 endpoints responderam **HTTP 200** nas 3 chamadas (`368,39` a `449,79 ms` mediana; `381,41` a `458,15 ms` máximo). Catálogo: **640 datasets** (incluindo `audit-ds-1788124357` e `pentestread2026`), **12 grupos**, **44 organizações** (incluindo `audit-org-1788124347` e `pentest-org-2026`). GTFS: 1 dataset ETUFOR (`GTFS 03/2026`, `8.263.085 B`, `last_modified: 2026-04-01`, `sha256_raw` `af67153827babe20fe022bd760bbbf7ab9c8305c9362896f6af3651dfbfb2fcc`). Coerência com `MATRIZ_LICENCAS_ATRIBUICAO.md`: 279 dos 640 datasets não têm licença preenchida.
- **IBGE:** 5/5 endpoints responderam **HTTP 200** nas 3 chamadas (`261,58` a `270,34 ms` mediana; `271,02` a `277,12 ms` máximo). Tabela 4714 (2022, `2304400`): **2.428.708 hab.**, **312,353 km²** e **7.775,52 hab./km²**. Malhas v3 (`5.097 B`) e v4 (`5.864 B`) em GeoJSON.

### 3.2 IDE-SEFIN: WFS, WMS, Lacunas (WCS/GeoNetwork), OMI e ITBI
- **Serviços OGC e metadados:** WFS (**319 FeatureTypes**, `532,88 / 580,65 ms`) e WMS (**358 camadas nomeadas**, `669,39 / 690,20 ms`) responderam HTTP 200 nas 3 chamadas; todas as 319 do WFS constam dentro das 358 do WMS. Em contrapartida, **WCS 2.0.1** (`389,74 / 399,77 ms`) e **GeoNetwork** (`650,82 / 652,17 ms`) retornaram **HTTP 403 Forbidden** (`199 B`) — lacunas reais a registrar frente ao plano mestre (`R7`). A licença geral em `/licencas` é **CC BY 4.0** com exceções (mapas de base, imagens aéreas, camadas de terceiros, brasão/marcas e código) e responsabilização LGPD por reidentificação.
- **Classificação semântica camada a camada das 5 camadas `OMI:*` (`B1` e `R2`):**

| Camada `OMI:*` | Natureza Semântica | Evidência Oficial |
| :--- | :--- | :--- |
| `OMI:ouv_preco_mercado_terreno` | **Preço de oferta** | Resumo WFS (*"preços de oferta ('de pedida' do vendedor)"*) e linhagem no portal |
| `OMI:mercado_condominios_apartamento` | **Preço de oferta** | Resumo WFS e linhagem no portal; atualização **declarada diária** na home (`Taxa de atualização: Diário`), efetiva não verificada |
| `OMI:mercado_condominios_salas` | **Preço de oferta** | Resumo WFS vazio; confirmado na linhagem do portal (*"sites de anúncios de ofertas imobiliárias"*) |
| `OMI:mercado_condominios_casas` | **Provável oferta, não confirmada** | Sem resumo no WFS e sem linhagem no portal |
| `OMI:pgv_faces_quadra_valores` | **Valor fiscal (IPTU / PGV)** | Resumo WFS e linhagem no portal (1º lançamento do IPTU; LC nº 033/2006 — PGV) |

- **Camada `TRIBUTARIO:itbi_dados` (`R3`) — NÃO BAIXAR REGISTROS ATÉ PARECER DO LEGAL GATE:**
  - A linhagem no portal comprova que consolida o *"registro histórico das transações imobiliárias com pagamento do débito extinto declaradas"* à SEFIN. O esquema (`DescribeFeatureType`, 34 campos) traz `valor_base_calculo`, **não o preço do contrato** (tratar base de cálculo como preço efetivamente pago exige prova adicional).
  - **Risco de reidentificação:** combina localização, características do imóvel, data e valores (o laudo `AUDIT_S1A.md` apontou 146.001 registros individuais sem autenticação). A combinação individualiza o imóvel e pode levar ao comprador por cruzamento, risco atribuído ao reutilizador pela página `/licencas`. Remover apenas `endereco` **não basta**: qualquer ingestão futura (somente após aprovação do Legal Gate) precisará tratar também `lote`, `quadra`, ponto geográfico, `andar`, data exata, combinações raras de valor/área e limiar mínimo de registros por agregado.

### 3.3 Querido Diário, INPE BDC, INMET e SUPESP
- **Querido Diário (`2304400`):** URL legada (`api.queridodiario.ok.org.br`) falha em TLS (`194,75 / 202,91 ms`). Na URL atual (`api.queridodiario.org.br`), a Coleta 1 registrou **`total_gazettes: 0`** (`9.591,18 / 18.628,37 ms`) e a Coleta 2 registrou **HTTP 503** e **`ReadTimeout`** em `attempts_detail` (`/gazettes`: 9 tentativas, `30.317,52 / 30.336,95 ms`; `/cities`: 5 tentativas, `1.500,51 / 30.314,43 ms`; `/openapi.json`: 9 tentativas, `468,52 / 24.563,22 ms`). A ausência de cobertura apoia-se em `total_gazettes: 0` e na inexistência de raspador no repositório oficial — não em `level: "1"`. A issue #612 relata **CAPTCHA** no DOM de Fortaleza em 07/01/2025 (`PENDENTE_VERIFICACAO`).
- **INPE BDC STAC:** URL legada retorna HTTP 404. URL oficial atual (`data.inpe.br/bdc/stac/v1/`) respondeu HTTP 200 nas 3 chamadas (`552,14` a `937,44 ms` mediana; 80 coleções; **228 itens/composições de 16 dias** em `S2-16D-2`; COG Range `HTTP 206`). Aviso oficial (24/11/2026) permite acesso anônimo "até 04/01/2027" (obrigatório após), enquanto o FAQ oficial indica exigência "a partir de 04/01/2027".
- **INMET:** Menores latências medianas da bateria (`171,27` a `252,41 ms` na API). Catálogos `/estacoes/T` (662; 14 no CE — 8 operantes, 6 em pane) e `/estacoes/M` (86; 2 no CE) não listam estação em Fortaleza. Rotas sem token `/estacao/` (6m e 12m, `A369`) voltaram vazias (**HTTP 204**; exigência de token é a hipótese mais provável). Nos pacotes ZIP oficiais, `2025.zip` (`90.898.634 B`, `HEAD 200`) **contém `INMET_NE_CE_A305_FORTALEZA_01-01-2025_A_31-12-2025.CSV`**, ausente em `2026.zip` (`90.261.887 B`, `HEAD 200`; última leitura encontrada em 30/01/2025 conforme `AUDIT_S1A.md`).
- **SUPESP:** Para este cliente, rede e data (29/12/2026), erro TLS sob `certifi` (`CERTIFICATE_VERIFY_FAILED`) e **HTTP 403** pelo WAF F5/Volterra (`sp4-sao`) sob `truststore` do SO em `ce.gov.br` (`554,69 / 574,59 ms`) e `supesp.ce.gov.br` (`647,75 / 650,59 ms`).

---

## 4. Conferência Específica de Fatos (`FACT-003`, `FACT-011` e `FACT-014`)

Todas as propostas detalhadas com URLs primárias e SHA-256 estão em [reports/facts/propostas/S1A.md](facts/propostas/S1A.md) (sem edição direta de `FACTS_LOG.md`):

| Fato | Status Proposto | Redação Revisada Proposta (alinhada a `AUDIT_S1A.md`) |
| :--- | :---: | :--- |
| **`FACT-003`** | **`CONTESTADO`** *(até reescrever)* | Em 29/12/2026, o CKAN listava 640 datasets e 44 organizações, incluindo registros de teste (`audit-ds-1788124357`, `pentestread2026`, `audit-org-1788124347`, `pentest-org-2026`); o Fortaleza em Mapas, 546 mapas; e a IDE-SEFIN, 358 camadas nomeadas no WMS, das quais 319 também no WFS. O número 214 é do catálogo de metadados em set/2023. |
| **`FACT-011`** | **`CONTESTADO`** *(até reescrever)* | As camadas OMI de terrenos, apartamentos e salas registram preços de oferta (`mercado_condominios_casas`: provável oferta, não confirmada). A de apartamentos tem atualização declarada diária (efetiva não verificada). `pgv_faces_quadra_valores` traz valores fiscais. `TRIBUTARIO:itbi_dados` registra transações declaradas com ITBI pago, com base de cálculo (não baixar registros até parecer do Legal Gate). |
| **`FACT-014`** | **`CONTESTADO`** *(desdobrar por órgão)* | **INPE:** autenticação lançada em 24/11/2026; acesso anônimo ainda funcionava em 29/12/2026, e a exigência começa em 04/01/2027 segundo o FAQ, ou após essa data segundo o aviso. **INMET (6 meses)** e **e-SIC (7 dias)**: permanecem `PENDENTE_VERIFICACAO`. |

---

## 5. O Que Ficou `PENDENTE_VERIFICACAO` (e Por Quê)

1. **Limite de janela histórica de 6 meses na API `apitempo.inmet.gov.br`:** rotas sem token voltaram vazias (HTTP 204) tanto para 6 quanto para 12 meses, e a regra somente-leitura veda criação de conta/token.
2. **Atualização efetiva das camadas OMI (`FACT-011`) e natureza de `OMI:mercado_condominios_casas`:** a frequência diária é *declarada* na home apenas para apartamentos; a efetiva não foi medida (sem download de registros individuais). `mercado_condominios_casas` não possui resumo nem linhagem no portal.
3. **Presença atual de CAPTCHA em `diariooficial.fortaleza.ce.gov.br` (`R5`):** relatada em 07/01/2025 na issue #612 do Querido Diário; situação atual em dez/2026 não verificada.
4. **Estrutura interna das planilhas da SUPESP:** bloqueio HTTP 403 pelo WAF F5/Volterra para este cliente/rede/data, sem contorno.
5. **Tempo médio de 7 dias do e-SIC Fortaleza (`FACT-014`) e conteúdo interno do ZIP GTFS:** fora do escopo desta sondagem de endpoints.
6. **Estabilidade longitudinal dos serviços:** observação feita em um único dia (29/12/2026), de uma única rede (`R7`).

---

## 6. Inferências e Recomendações Operacionais para as Próximas Sprints

> **Nota:** Os itens abaixo são **inferências técnicas** derivadas da seção 3 e dependem de aprovação nos portões de governança.

1. **Sprint 2 (Espinha Dorsal Territorial):** Fortaleza em Mapas (`geojson?id=21`, 121 bairros), IDE-SEFIN WFS (`EPSG:31984`) e IBGE responderam HTTP 200 nas 3 chamadas de 29/12/2026; medir novamente em dias/horários distintos para caracterizar estabilidade e considerar a indisponibilidade (HTTP 403) de WCS e GeoNetwork na IDE-SEFIN.
2. **INPE BDC — migrar até 03/01/2027 (`M2`):** dada a divergência entre FAQ ("a partir de 04/01/2027") e aviso ("até 04/01/2027"), provisionar *Personal Access Token* institucional em cofre de segredos até **03/01/2027** e apontar todo código para `https://data.inpe.br/bdc/stac/v1/`.
3. **DOM Fortaleza condicionado a CAPTCHA e Legal Gate (`R5`):** com `total_gazettes: 0` e instabilidade no Querido Diário, qualquer coletor próprio sobre `diariooficial.fortaleza.ce.gov.br` fica **estritamente condicionado** (a) à verificação da situação atual do CAPTCHA — **sem qualquer contorno de CAPTCHA** — e (b) à aprovação prévia do **Legal Gate** (LGPD/ANPD). Caso o CAPTCHA permaneça ativo, recorrer a acesso institucional/LAI.
4. **Estratégia climática revisada para Fortaleza (`R6`):** combinar os **ZIPs históricos do INMET (estação `A305 Fortaleza`, série 2003–jan/2025)** para linha de base histórica com **FUNCEME** e **Open-Meteo** para monitoramento recente (2025–2026 em diante), já que `A305` não consta no pacote de 2026 nem nos catálogos atuais da API do INMET.
5. **Segurança pública (SUPESP):** diante do bloqueio WAF F5 (403) e erro TLS sob `certifi`, manter foco na minuta de pedido formal via **LAI/SOU** (`docs/legal/lai/03-agregados-supesp.md`) e fontes federais estruturadas (SINESP VDE / Base dos Dados).
6. **Bloqueio preventivo em ITBI/OMI e filtragem no CKAN (`R3` e `R9`):** (a) **não baixar registros individuais de `TRIBUTARIO:itbi_dados` (nem de `OMI:*`) até parecer formal do Legal Gate**, desenhando agregação com limiar mínimo e remoção de quase-identificadores além de `endereco`; (b) no CKAN, aplicar lista branca de organizações/datasets válidos (excluindo registros de teste `audit-*` / `pentest*`) e respeitar o bloqueio sobre os 279 datasets sem licença até liberação jurídica.

---

## 7. Checklist de Portões de Qualidade

- [x] Execução reproduzível validada (`uv run scripts/sprint1/probe_endpoints.py`), preservando snapshots datados (`runs/20261229T173815Z` e `runs/20261229T181119Z`)
- [x] Todos os números, latências (mediana e máximo), tentativas, contagens e SHA-256 (`raw` e `saved`) conferidos contra `data/sprint1/endpoints/`
- [x] Zero arquivos > 5 MB persistidos, zero registros individuais de OMI/ITBI baixados e `creator_user_id` removido das amostras CKAN
- [x] Correções da Rodada 1 de auditoria aplicadas (`B1`, `R1`–`R9`, `M1`–`M9`)
- [ ] **Audit Gate (nova verificação):** *Pendente — aguardando reauditoria independente*
- [ ] **Legal Gate:** *Pendente — aguardando parecer do Advogado BR (especialmente `TRIBUTARIO:itbi_dados`, OMI, CKAN sem licença/other-open e DOM)*

---

Fontes: Prefeitura Municipal de Fortaleza - Fortaleza em Mapas (Ipplan Fortaleza), acesso via API de Dados Abertos; Portal de Dados Abertos de Fortaleza; SEFIN, IDE-SEFIN (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/); IBGE; Querido Diário (Open Knowledge Brasil); INPE; INMET; SUPESP. Consultas em 29/12/2026. Análise própria, sem endosso dos órgãos. Uma recusa de acesso automatizado não indica falha do órgão.

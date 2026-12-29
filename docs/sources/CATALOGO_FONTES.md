# Catálogo Técnico de Fontes — Fortaleza em Dados (Sprint 1-A)

> **Coleta 1 (inicial, arquivada):** `2026-12-29T17:38:15Z` a `17:42:01Z` (43 endpoints) — [runs/20261229T173815Z/](../../data/sprint1/endpoints/runs/20261229T173815Z/)  
> **Coleta 2 (final revisada pós-auditoria R1):** `2026-12-29T18:11:19Z` a `18:20:21Z` (55 endpoints) — [endpoints_results.json](../../data/sprint1/endpoints/endpoints_results.json) | [endpoints_summary.csv](../../data/sprint1/endpoints/endpoints_summary.csv) | [runs/20261229T181119Z/](../../data/sprint1/endpoints/runs/20261229T181119Z/)  
> **Script gerador:** [probe_endpoints.py](../../scripts/sprint1/probe_endpoints.py) (`uv run scripts/sprint1/probe_endpoints.py`)  
> **Status de governança:** **RASCUNHO TÉCNICO — AGUARDANDO NOVA VERIFICAÇÃO DO AUDIT GATE E PARECER DO LEGAL GATE** (nenhuma fonte abaixo está aprovada para produção).

---

## 1. Parâmetros da Coleta Empírica e Semântica de Hashes

| Parâmetro | Valor Registrado na Coleta 2 (`20261229T181119Z`) |
| :--- | :--- |
| Endpoints sondados | **55** (42 da Coleta 1 sem chave fictícia no INMET + 13 endpoints de evidência: linhagens OMI/ITBI, notícia 2023, página inicial/licenças IDE-SEFIN, WCS, GeoNetwork, FAQ INPE e `2025.zip` INMET) |
| Chamadas por endpoint (latência) | **3** (reportando **mediana** e **máximo** em ms, descontado o tempo local de espera de cadência) |
| Cadência por host | Sequencial, intervalo mínimo **1,05 s**, aplicado inclusive em **redirecionamentos** via event hook do `httpx` |
| Timeout e retentativas | Timeout **30,0 s** (conexão: 15,0 s); até **3 tentativas** por chamada com **backoff exponencial** (2 s, 4 s); cada tentativa gravada em `attempts_detail` |
| User-Agent | `Mozilla/5.0 (compatible; GenericHTTPClient/1.0)` |
| Limite de amostra persistida | **5.242.880 bytes (5 MB)** — arquivos acima disso têm apenas metadados (e SHA-256 em streaming para o GTFS) registrados |
| Minimização anti-PII | Zero registros individuais de OMI/ITBI baixados (apenas esquemas e páginas de linhagem). Nas duas amostras CKAN (`package_show` e `package_search`), o identificador técnico `creator_user_id` foi removido antes de salvar em disco |
| Semântica de SHA-256 (`M8`) | `sha256_raw` refere-se à resposta HTTP original; `sha256_saved` ao arquivo gravado em disco (diferem quando `sample_minimized=true`). **O hash comprova a integridade da cópia salva na coleta, não a imutabilidade do dado remoto** (ex.: IDs técnicos/`timeStamp` em GeoJSON e Support IDs do WAF F5 variam entre coletas) |

---

## 2. Mapa de URLs Divergentes (Referência vs. Oficial Atual)

| Plataforma | URL Citada na Referência | Resultado da URL da Referência | URL Oficial Atual Validada | Resultado da URL Atual (`2026-12-29T18:11Z`) |
| :--- | :--- | :--- | :--- | :--- |
| **Fortaleza em Mapas (GeoJSON)** | `https://mapas.fortaleza.ce.gov.br/api/v1/geojson` | Requer query param `?id=<int>` | `https://mapas.fortaleza.ce.gov.br/api/v1/geojson?id=21` | **HTTP 200** nas 3 chamadas (121 bairros, 830.507 B) |
| **IDE-SEFIN (WFS / WMS / WCS / GeoNetwork)** | `https://ide.sefin.fortaleza.ce.gov.br/geoservicos` *(portal)* | **HTTP 200** (lista URLs WMS/WFS/WCS) | WFS/WMS/WCS em `geoserver.sefin.fortaleza.ce.gov.br/geoserver/` e `geonetwork.sefin.fortaleza.ce.gov.br/` | WFS (**200**, 319) e WMS (**200**, 358); **WCS retornou HTTP 403** e **GeoNetwork retornou HTTP 403** |
| **Querido Diário (API)** | `https://api.queridodiario.ok.org.br/cities/2304400` | **Erro TLS** (`SSLV3_ALERT_HANDSHAKE_FAILURE`) | `https://queridodiario.ok.org.br/api/*` → redireciona para **`https://api.queridodiario.org.br/*`** | Coleta 1 (`17:38Z`): 200 em `/cities`, `/gazettes` (`total_gazettes: 0`) e `/openapi.json`. Coleta 2 (`18:11Z`): instabilidade registrada com **ReadTimeout** e **HTTP 503** (`/gazettes` falhou com 503 após 9 tentativas; `/cities` e `/openapi.json` responderam 200 após retentativas) |
| **INPE Brazil Data Cube (STAC)** | `https://brazildatacube.dpi.inpe.br/stac/` | **HTTP 404** (`nginx`) | **`https://data.inpe.br/bdc/stac/v1/`** | **HTTP 200** (e **206** em COG Range) em acesso anônimo em 29/12/2026; aviso diz transição "até" 04/01/2027 e FAQ diz exigência "a partir de" 04/01/2027 |
| **INMET (Séries históricas)** | `https://apitempo.inmet.gov.br/estacao/` | **HTTP 204** (resposta vazia, 0 B) | Pacotes ZIP anuais em `https://portal.inmet.gov.br/dadoshistoricos` (`2025.zip`, `2026.zip`); rota `/token/estacao/` exige chave | `2025.zip` (**HEAD 200**, 90.898.634 B, contém `A305` Fortaleza) e `2026.zip` (**HEAD 200**, 90.261.887 B, sem `A305`) |
| **SUPESP (Estatísticas SSPDS)** | `https://www.ce.gov.br/supesp/estatistica-sspds/` | `certifi`: **Erro TLS** (`CERTIFICATE_VERIFY_FAILED`); `truststore`: **HTTP 403** (WAF F5) | `https://www.supesp.ce.gov.br/estatistica-sspds/` → redireciona para `https://www.ce.gov.br/supesp/estatistica-sspds/` | **HTTP 403** (WAF F5/Volterra `sp4-sao`, para este cliente, rede e data) |

---

## 3. Catálogo Detalhado por Plataforma e Endpoint (Coleta 2 — `2026-12-29T18:11:19Z` a `18:20:21Z`)

### 3.1 Fortaleza em Mapas (Ipplan Fortaleza)

- **Disponibilidade observada:** Os 6 endpoints responderam **HTTP 200** nas 3 chamadas em 29/12/2026, sem autenticação observada.
- **Achados estruturais:** `/api/v1/maps` lista **546 mapas** (`293 MultiPolygon`, `74 Point`, `46 WMS`, `43 Polygon`, `29 MAPPFOR`, `28 MultiPoint`, `27 MultiLineString`, `6 LineString`), **9 categorias** e **60 subcategorias**. O GeoServer OWS (`/api/geoserver/ows`) expõe **124 camadas WMS** e **123 FeatureTypes WFS** em 11 workspaces.
- **Nota de hash (`M8`):** `fortaleza_mapas_geojson_bairros.geojson` mudou de `sha256_raw` entre a Coleta 1 (`66e0ac3e54deccff...`) e a Coleta 2 (`352bfaef28c7bf7c...`) mantendo os mesmos 830.507 bytes e 121 feições (variação apenas em IDs técnicos/`timeStamp`).
- **Coerência jurídica (ref. `docs/legal/MATRIZ_LICENCAS_ATRIBUICAO.md`):** termo próprio sem licença padronizada, ambíguo quanto a uso comercial — sujeito ao Legal Gate.

| ID | Endpoint | URL Testada | HTTP | Content-Type | Lat. Med. / Máx. (ms) | Tent. | Tamanho (B) | Auth Observada | Itens | Esquema (principais campos) | SHA-256 salvo / Amostra |
| :--- | :--- | :--- | :---: | :--- | :---: | :---: | :---: | :--- | :---: | :--- | :--- |
| `fortaleza_mapas_categories` | API v1 — Categories | `https://mapas.fortaleza.ce.gov.br/api/v1/categories` | 200 | `application/json` | 393,83 / 451,58 | 3 | 1.242 | `nenhuma_observada (HTTP 200)` | 9 | `id`, `name`, `description` | `1619ca6a99044b2a...` ([json](../../data/sprint1/endpoints/samples/fortaleza_mapas_categories.json)) |
| `fortaleza_mapas_subcategories` | API v1 — Subcategories | `https://mapas.fortaleza.ce.gov.br/api/v1/subcategories` | 200 | `application/json` | 547,19 / 550,87 | 3 | 8.729 | `nenhuma_observada (HTTP 200)` | 60 | `id`, `name`, `description`, `category` | `32a37e1cc88dc630...` ([json](../../data/sprint1/endpoints/samples/fortaleza_mapas_subcategories.json)) |
| `fortaleza_mapas_maps` | API v1 — Maps | `https://mapas.fortaleza.ce.gov.br/api/v1/maps` | 200 | `application/json` | 514,09 / 545,15 | 3 | 192.433 | `nenhuma_observada (HTTP 200)` | 546 | `id`, `name`, `type`, `description`, `source`, `year`, `subcategory` | `be4846b53967edf4...` ([json](../../data/sprint1/endpoints/samples/fortaleza_mapas_maps.json)) |
| `fortaleza_mapas_geojson_bairros` | API v1 — GeoJSON (`id=21`) | `https://mapas.fortaleza.ce.gov.br/api/v1/geojson?id=21` | 200 | `application/json` | 1.086,60 / 1.164,01 | 3 | 830.507 | `nenhuma_observada (HTTP 200)` | 121 | `type`, `features[].id`, `geometry.type`, 13 atributos de bairro | `352bfaef28c7bf7c...` ([geojson](../../data/sprint1/endpoints/samples/fortaleza_mapas_geojson_bairros.geojson)) |
| `fortaleza_mapas_geoserver_wms` | GeoServer OWS — WMS 1.3.0 | `https://mapas.fortaleza.ce.gov.br/api/geoserver/ows?service=WMS&version=1.3.0&request=GetCapabilities` | 200 | `text/xml; charset=UTF-8` | 506,61 / 535,56 | 3 | 391.710 | `nenhuma_observada (HTTP 200)` | 124 | `WMS_Capabilities`, `Layer.{Name,Title,Abstract,CRS}` | `38a3f65c295231b2...` ([xml](../../data/sprint1/endpoints/samples/fortaleza_mapas_geoserver_wms.xml)) |
| `fortaleza_mapas_geoserver_wfs` | GeoServer OWS — WFS 2.0.0 | `https://mapas.fortaleza.ce.gov.br/api/geoserver/ows?service=WFS&version=2.0.0&request=GetCapabilities` | 200 | `text/xml; charset=UTF-8` | 446,59 / 478,05 | 3 | 167.234 | `nenhuma_observada (HTTP 200)` | 123 | `WFS_Capabilities`, `FeatureType.{Name,Title,Abstract,DefaultCRS}` | `c57195f52fcd9f7f...` ([xml](../../data/sprint1/endpoints/samples/fortaleza_mapas_geoserver_wfs.xml)) |

---

### 3.2 CKAN Fortaleza (`dados.fortaleza.ce.gov.br`) e GTFS

- **Disponibilidade observada:** Os 6 endpoints responderam **HTTP 200** nas 3 chamadas em 29/12/2026, sem autenticação observada.
- **Achados estruturais (`R9`):** **640 datasets**, **12 grupos** e **44 organizações**, **incluindo ao menos 2 datasets (`audit-ds-1788124357`, `pentestread2026`) e 2 organizações (`audit-org-1788124347`, `pentest-org-2026`) com nome de teste** no catálogo público. Conforme levantamento jurídico em `docs/legal/MATRIZ_LICENCAS_ATRIBUICAO.md`, **279 dos 640 datasets** não possuem licença preenchida — exigindo liberação dataset a dataset no Legal Gate.
- **GTFS:** `package_search?q=gtfs` retorna **1 dataset** (`especificacao-geral-feed-transito-gtfs-010-2025`, ETUFOR, licença `other-open`), com 1 recurso ZIP (`GTFS 03/2026`, `last_modified: 2026-04-01T13:13:56.823054`, **8.263.085 bytes**, HTTP 200; não salvo por exceder 5 MB; `sha256_raw` em streaming: `af67153827babe20fe022bd760bbbf7ab9c8305c9362896f6af3651dfbfb2fcc`). Há **32 slugs** ligados a transporte/mobilidade no catálogo.
- **Minimização aplicada nas 2 amostras GTFS:** O identificador técnico `creator_user_id` foi removido pelo script antes de gravar `ckan_package_show_gtfs.json` e `ckan_package_search_gtfs.json`. Ambas as colunas `sha256_raw` (resposta HTTP original) e `sha256_saved` (arquivo minimizado em disco) constam abaixo e nos arquivos de `data/sprint1/endpoints/`.

| ID | Endpoint | URL Testada | HTTP | Content-Type | Lat. Med. / Máx. (ms) | Tent. | Tamanho (B) | Auth Observada | Itens | Minimizada? | SHA-256 original (`raw`) / salvo (`saved`) |
| :--- | :--- | :--- | :---: | :--- | :---: | :---: | :---: | :--- | :---: | :---: | :--- |
| `ckan_package_list` | `package_list` | `https://dados.fortaleza.ce.gov.br/api/3/action/package_list` | 200 | `application/json;charset=utf-8` | 378,81 / 385,91 | 3 | 19.938 | `nenhuma_observada (HTTP 200)` | 640 | Não | `6ed0b53bf0ba45f7...` ([json](../../data/sprint1/endpoints/samples/ckan_package_list.json)) |
| `ckan_group_list` | `group_list` | `https://dados.fortaleza.ce.gov.br/api/3/action/group_list` | 200 | `application/json;charset=utf-8` | 368,39 / 432,88 | 3 | 273 | `nenhuma_observada (HTTP 200)` | 12 | Não | `6cc6cc3ee23fc5de...` ([json](../../data/sprint1/endpoints/samples/ckan_group_list.json)) |
| `ckan_organization_list` | `organization_list` | `https://dados.fortaleza.ce.gov.br/api/3/action/organization_list` | 200 | `application/json;charset=utf-8` | 369,41 / 381,41 | 3 | 548 | `nenhuma_observada (HTTP 200)` | 44 | Não | `f4f2d198cb23b0d6...` ([json](../../data/sprint1/endpoints/samples/ckan_organization_list.json)) |
| `ckan_package_show_gtfs` | `package_show` (GTFS) | `https://dados.fortaleza.ce.gov.br/api/3/action/package_show?id=especificacao-geral-feed-transito-gtfs-010-2025` | 200 | `application/json;charset=utf-8` | 394,63 / 396,60 | 3 | 3.197 | `nenhuma_observada (HTTP 200)` | 1 | **Sim** (`creator_user_id` removido) | `raw`: `5f57602e9721cbf7...` / `saved`: `dd0c040ee6d768b3...` ([json](../../data/sprint1/endpoints/samples/ckan_package_show_gtfs.json)) |
| `ckan_package_search_gtfs` | `package_search` (`q=gtfs`) | `https://dados.fortaleza.ce.gov.br/api/3/action/package_search?q=gtfs&rows=10` | 200 | `application/json;charset=utf-8` | 384,08 / 384,13 | 3 | 3.213 | `nenhuma_observada (HTTP 200)` | 1 | **Sim** (`creator_user_id` removido) | `raw`: `4b881cf69db18053...` / `saved`: `f11b0f3d6fce57f9...` ([json](../../data/sprint1/endpoints/samples/ckan_package_search_gtfs.json)) |
| `ckan_gtfs_zip_head` | GTFS ZIP (`HEAD` + streaming) | `https://dados.fortaleza.ce.gov.br/dataset/d6f1e64c-aca3-4867-8f39-53b7c9c2d211/resource/7058bfbe-5ba2-45f4-9a91-af1508a7c05b/download/arquivo_google.zip` | 200 | `application/zip` | 449,79 / 458,15 | 3 | 8.263.085 | `nenhuma_observada (HTTP 200)` | — | Não (> 5 MB não salvo) | `raw` (streaming): `af67153827babe20...` |

---

### 3.3 IDE-SEFIN (`ide.sefin.fortaleza.ce.gov.br` e `geoserver.sefin.fortaleza.ce.gov.br`) — OGC, OMI e ITBI

- **Disponibilidade observada:**
  - Portal, WFS 2.0.0, WMS 1.3.0, páginas de linhagem e `DescribeFeatureType` (15 endpoints) responderam **HTTP 200** nas 3 chamadas em 29/12/2026.
  - **Lacunas observadas (`R7`):** **WCS 2.0.1** (`geoserver/wcs`) e **GeoNetwork** (`geonetwork.sefin.fortaleza.ce.gov.br/`) responderam **HTTP 403 Forbidden** (199 B) nas 3 chamadas.
- **Contagens e sobreposição (`R1`):** A notícia oficial de **05/09/2023** (`ide-cara-nova`) registrou o salto do catálogo de metadados de 44 para **214** camadas (número histórico de 2023, hoje desatualizado). Em **29/12/2026**, o WMS expõe **358 camadas nomeadas**, **dentro das quais estão todas as 319 FeatureTypes do WFS** (`WFS - WMS = 0`, não se somam; há 39 entradas exclusivas no WMS, incluindo grupos e rasters).
- **Licença (coerência jurídica):** `https://ide.sefin.fortaleza.ce.gov.br/licencas` adota **CC BY 4.0** (inclusive para fins comerciais), com exceções (mapas de base, imagens aéreas, camadas de terceiros, brasão/marcas e código) e cláusula responsabilizando pela LGPD quem cruzar bases e identificar pessoas.
- **Natureza semântica camada a camada das 5 camadas `OMI:*` (`B1` e `R2`):**

| Camada `OMI:*` | Natureza Semântica | Evidência Oficial Verificada em 2026-12-29 | Frequência Declarada |
| :--- | :--- | :--- | :--- |
| `OMI:ouv_preco_mercado_terreno` | **Preço de oferta** | Resumo WFS (*"preços de oferta ('de pedida' do vendedor)"*, desde 2015) + [linhagem no portal](https://ide.sefin.fortaleza.ce.gov.br/camadas/OMI:ouv_preco_mercado_terreno) (*"preços de terrenos ofertados... anúncios de ofertas e pesquisas em campo"*) | Não indicada na página da camada |
| `OMI:mercado_condominios_apartamento` | **Preço de oferta** | Resumo WFS (*"preços de oferta ('de pedida' do vendedor)"*, desde 2015) + [linhagem no portal](https://ide.sefin.fortaleza.ce.gov.br/camadas/OMI:mercado_condominios_apartamento) (*"pesquisas de campo e pesquisas em sites de anúncios de ofertas imobiliárias"*) | **Declarada diária** na [página inicial](https://ide.sefin.fortaleza.ce.gov.br/) (`Taxa de atualização: Diário`); efetiva não verificada (`R2`) |
| `OMI:mercado_condominios_salas` | **Preço de oferta** | Resumo WFS vazio; confirmado pela [linhagem no portal](https://ide.sefin.fortaleza.ce.gov.br/camadas/OMI:mercado_condominios_salas) (*"pesquisas de campo e pesquisas em sites de anúncios de ofertas imobiliárias"*) | Não indicada na página da camada |
| `OMI:mercado_condominios_casas` | **Provável oferta, não confirmada** | Sem resumo no WFS e sem texto de linhagem na [página do portal](https://ide.sefin.fortaleza.ce.gov.br/camadas/OMI:mercado_condominios_casas) | Não indicada |
| `OMI:pgv_faces_quadra_valores` | **Valor fiscal (IPTU / PGV)** | Resumo WFS (*"Valores unitários de terreno das faces de quadra do ano corrente"*) + [linhagem no portal](https://ide.sefin.fortaleza.ce.gov.br/camadas/OMI:pgv_faces_quadra_valores) (*"1º (primeiro) lançamento do IPTU... Lei Complementar nº 033, de 15 de dezembro de 2006 que instituiu a planta genérica de valores imobiliários"*) | Anual / exercício fiscal (versão 2020 citada na linhagem) |

- **Camada `TRIBUTARIO:itbi_dados` (`R3` — POLÍTICA OBRIGATÓRIA):**
  - **Status de coleta:** **NÃO BAIXAR REGISTROS ATÉ PARECER DO LEGAL GATE.** Na Sprint 1-A foram coletados apenas o esquema (`DescribeFeatureType`, 34 campos) e a página de linhagem, sem nenhum registro individual.
  - **Natureza e limite semântico:** A [linhagem no portal](https://ide.sefin.fortaleza.ce.gov.br/camadas/TRIBUTARIO:itbi_dados) define a base como *"registro histórico das transações imobiliárias com pagamento do débito extinto declaradas à Secretaria Municipal das Finanças (SEFIN) de Fortaleza, que resultaram no recolhimento do Imposto sobre a Transmissão de Bens Imóveis (ITBI)"*. O esquema traz `valor_base_calculo` (e `valor_imposto`), **não o preço de contrato** — tratar a base de cálculo como preço efetivamente pago exige validação adicional.
  - **Risco de reidentificação (LGPD):** Embora o esquema não inclua nome, CPF nem inscrição imobiliária, combina localização, características do imóvel, data e valores (o laudo `AUDIT_S1A.md` registrou 146.001 registros individuais acessíveis). Essa combinação individualiza o imóvel e permite identificar o comprador por cruzamento com cartórios ou bases externas — hipótese explicitamente atribuída à responsabilidade do reutilizador em `ide.sefin.fortaleza.ce.gov.br/licencas`. **Remover apenas `endereco` não basta:** eventual uso futuro (após Legal Gate) exige tratar também `lote`, `quadra`, `geom:Point`, `andar`, data exata (`data_cadastro_gi`), combinações raras de valor/área e definir limiar mínimo de registros por célula/agregado.

| ID | Endpoint | URL Testada | HTTP | Content-Type | Lat. Med. / Máx. (ms) | Tent. | Tamanho (B) | Auth Observada | Auth Inferida | Itens | SHA-256 salvo / Amostra |
| :--- | :--- | :--- | :---: | :--- | :---: | :---: | :---: | :--- | :--- | :---: | :--- |
| `ide_sefin_portal_home` | Portal — Página Inicial | `https://ide.sefin.fortaleza.ce.gov.br/` | 200 | `text/html; charset=utf-8` | 510,66 / 514,92 | 3 | 72.021 | `nenhuma_observada (HTTP 200)` | — | 41 | `059b3fe0e63cab04...` ([html](../../data/sprint1/endpoints/samples/ide_sefin_portal_home.html)) |
| `ide_sefin_noticia_2023` | Portal — Notícia 05/09/2023 | `https://ide.sefin.fortaleza.ce.gov.br/noticias/ide-cara-nova` | 200 | `text/html; charset=utf-8` | 459,82 / 467,42 | 3 | 40.528 | `nenhuma_observada (HTTP 200)` | — | 11 | `9f4685640465095d...` ([html](../../data/sprint1/endpoints/samples/ide_sefin_noticia_2023.html)) |
| `ide_sefin_licencas` | Portal — Licenças e LGPD | `https://ide.sefin.fortaleza.ce.gov.br/licencas` | 200 | `text/html; charset=utf-8` | 399,84 / 408,91 | 3 | 38.138 | `nenhuma_observada (HTTP 200)` | — | 14 | `ba8584128759ea5f...` ([html](../../data/sprint1/endpoints/samples/ide_sefin_licencas.html)) |
| `ide_sefin_portal_geoservicos` | Portal — Geoserviços | `https://ide.sefin.fortaleza.ce.gov.br/geoservicos` | 200 | `text/html; charset=utf-8` | 398,96 / 401,76 | 3 | 33.436 | `nenhuma_observada (HTTP 200)` | — | 13 | `1a88fd852faf7fc3...` ([html](../../data/sprint1/endpoints/samples/ide_sefin_portal_geoservicos.html)) |
| `ide_sefin_wfs_capabilities` | WFS 2.0.0 GetCapabilities | `https://geoserver.sefin.fortaleza.ce.gov.br/geoserver/wfs?service=WFS&version=2.0.0&request=GetCapabilities` | 200 | `application/xml` | 532,88 / 580,65 | 3 | 390.780 | `nenhuma_observada (HTTP 200)` | — | 319 | `e7c215be4d55693f...` ([xml](../../data/sprint1/endpoints/samples/ide_sefin_wfs_capabilities.xml)) |
| `ide_sefin_wms_capabilities` | WMS 1.3.0 GetCapabilities | `https://geoserver.sefin.fortaleza.ce.gov.br/geoserver/wms?service=WMS&version=1.3.0&request=GetCapabilities` | 200 | `text/xml` | 669,39 / 690,20 | 3 | 1.008.448 | `nenhuma_observada (HTTP 200)` | — | 358 | `ac77b97c1fc19b89...` ([xml](../../data/sprint1/endpoints/samples/ide_sefin_wms_capabilities.xml)) |
| `ide_sefin_wcs_capabilities` | WCS 2.0.1 GetCapabilities | `https://geoserver.sefin.fortaleza.ce.gov.br/geoserver/wcs?service=WCS&version=2.0.1&request=GetCapabilities` | **403** | `text/html; charset=iso-8859-1` | 389,74 / 399,77 | 3 | 199 | `acesso_negado (HTTP 403)` | `servico_restrito_ou_bloqueado_para_este_cliente` | — | `5b13fb5957b84ef7...` ([html](../../data/sprint1/endpoints/samples/ide_sefin_wcs_capabilities.html)) |
| `ide_sefin_geonetwork` | GeoNetwork Metadados | `https://geonetwork.sefin.fortaleza.ce.gov.br/` → `.../geonetwork/` | **403** | `text/html; charset=iso-8859-1` | 650,82 / 652,17 | 3 | 199 | `acesso_negado (HTTP 403)` | `servico_restrito_ou_bloqueado_para_este_cliente` | — | `5b13fb5957b84ef7...` ([html](../../data/sprint1/endpoints/samples/ide_sefin_geonetwork.html)) |
| `ide_sefin_camada_omi_pgv` | Linhagem `OMI:pgv_faces_quadra_valores` | `https://ide.sefin.fortaleza.ce.gov.br/camadas/OMI:pgv_faces_quadra_valores` | 200 | `text/html; charset=utf-8` | 552,44 / 553,61 | 3 | 62.523 | `nenhuma_observada (HTTP 200)` | — | 24 | `ca38bed6239bc891...` ([html](../../data/sprint1/endpoints/samples/ide_sefin_camada_omi_pgv.html)) |
| `ide_sefin_camada_omi_terreno` | Linhagem `OMI:ouv_preco_mercado_terreno` | `https://ide.sefin.fortaleza.ce.gov.br/camadas/OMI:ouv_preco_mercado_terreno` | 200 | `text/html; charset=utf-8` | 552,81 / 555,26 | 3 | 63.883 | `nenhuma_observada (HTTP 200)` | — | 25 | `8d3b2a564d8370f8...` ([html](../../data/sprint1/endpoints/samples/ide_sefin_camada_omi_terreno.html)) |
| `ide_sefin_camada_omi_apartamento` | Linhagem `OMI:mercado_condominios_apartamento` | `https://ide.sefin.fortaleza.ce.gov.br/camadas/OMI:mercado_condominios_apartamento` | 200 | `text/html; charset=utf-8` | 583,34 / 601,11 | 3 | 64.712 | `nenhuma_observada (HTTP 200)` | — | 25 | `0b3378790dcee509...` ([html](../../data/sprint1/endpoints/samples/ide_sefin_camada_omi_apartamento.html)) |
| `ide_sefin_camada_omi_salas` | Linhagem `OMI:mercado_condominios_salas` | `https://ide.sefin.fortaleza.ce.gov.br/camadas/OMI:mercado_condominios_salas` | 200 | `text/html; charset=utf-8` | 563,56 / 574,69 | 3 | 62.261 | `nenhuma_observada (HTTP 200)` | — | 25 | `8ebce5057624fdda...` ([html](../../data/sprint1/endpoints/samples/ide_sefin_camada_omi_salas.html)) |
| `ide_sefin_camada_omi_casas` | Linhagem `OMI:mercado_condominios_casas` | `https://ide.sefin.fortaleza.ce.gov.br/camadas/OMI:mercado_condominios_casas` | 200 | `text/html; charset=utf-8` | 468,22 / 475,99 | 3 | 52.949 | `nenhuma_observada (HTTP 200)` | — | 21 | `4ada6ce299a5fae3...` ([html](../../data/sprint1/endpoints/samples/ide_sefin_camada_omi_casas.html)) |
| `ide_sefin_camada_itbi_dados` | Linhagem `TRIBUTARIO:itbi_dados` | `https://ide.sefin.fortaleza.ce.gov.br/camadas/TRIBUTARIO:itbi_dados` | 200 | `text/html; charset=utf-8` | 540,67 / 571,66 | 3 | 59.013 | `nenhuma_observada (HTTP 200)` | — | 22 | `f916b53b22169dae...` ([html](../../data/sprint1/endpoints/samples/ide_sefin_camada_itbi_dados.html)) |
| `ide_sefin_omi_terreno_schema` | DescribeFeatureType `OMI:ouv_preco_mercado_terreno` | `https://geoserver.sefin.fortaleza.ce.gov.br/geoserver/wfs?service=WFS&version=2.0.0&request=DescribeFeatureType&typeNames=OMI:ouv_preco_mercado_terreno&outputFormat=application/json` | 200 | `application/json` | 385,05 / 395,62 | 3 | 2.682 | `nenhuma_observada (HTTP 200)` | — | 24 *(campos)* | `28b93bfcecf78ecf...` ([json](../../data/sprint1/endpoints/samples/ide_sefin_omi_terreno_schema.json)) |
| `ide_sefin_omi_apartamento_schema` | DescribeFeatureType `OMI:mercado_condominios_apartamento` | `https://geoserver.sefin.fortaleza.ce.gov.br/geoserver/wfs?service=WFS&version=2.0.0&request=DescribeFeatureType&typeNames=OMI:mercado_condominios_apartamento&outputFormat=application/json` | 200 | `application/json` | 399,55 / 404,28 | 3 | 4.500 | `nenhuma_observada (HTTP 200)` | — | 37 *(campos)* | `5e4b5dec1e6ae356...` ([json](../../data/sprint1/endpoints/samples/ide_sefin_omi_apartamento_schema.json)) |
| `ide_sefin_itbi_dados_schema` | DescribeFeatureType `TRIBUTARIO:itbi_dados` | `https://geoserver.sefin.fortaleza.ce.gov.br/geoserver/wfs?service=WFS&version=2.0.0&request=DescribeFeatureType&typeNames=TRIBUTARIO:itbi_dados&outputFormat=application/json` | 200 | `application/json` | 398,75 / 410,83 | 3 | 3.791 | `nenhuma_observada (HTTP 200)` | — | 34 *(campos)* | `18fb5429f560befa...` ([json](../../data/sprint1/endpoints/samples/ide_sefin_itbi_dados_schema.json)) |

---

### 3.4 IBGE (`servicodados.ibge.gov.br`)

- **Disponibilidade observada:** Os 5 endpoints responderam **HTTP 200** nas 3 chamadas em 29/12/2026, sem autenticação observada, com latências medianas baixas (**261,58 a 270,34 ms** — atrás apenas das rotas leves da API do INMET, que variaram de 171,27 a 252,41 ms; correção `M1`).
- **Valores retornados (Tabela 4714, Censo 2022, `2304400`):** `População residente = 2.428.708`, `Área da unidade territorial = 312,353 km²`, `Densidade demográfica = 7.775,52 hab./km²`.

| ID | Endpoint | URL Testada | HTTP | Content-Type | Lat. Med. / Máx. (ms) | Tent. | Tamanho (B) | Auth Observada | Itens | Esquema (principais campos) | SHA-256 salvo / Amostra |
| :--- | :--- | :--- | :---: | :--- | :---: | :---: | :---: | :--- | :---: | :--- | :--- |
| `ibge_localidades_fortaleza` | Localidades v1 (`2304400`) | `https://servicodados.ibge.gov.br/api/v1/localidades/municipios/2304400` | 200 | `application/json; charset=utf-8` | 261,58 / 271,99 | 3 | 433 | `nenhuma_observada (HTTP 200)` | 1 | `id`, `nome`, `microrregiao`, `regiao-imediata` | `68781f3d3f45c922...` ([json](../../data/sprint1/endpoints/samples/ibge_localidades_fortaleza.json)) |
| `ibge_agregados_4714_metadados` | Agregados v3 — Metadados 4714 | `https://servicodados.ibge.gov.br/api/v3/agregados/4714/metadados` | 200 | `application/json; charset=utf-8` | 266,16 / 271,02 | 3 | 657 | `nenhuma_observada (HTTP 200)` | 1 | `id`, `nome`, `URL`, `pesquisa`, `assunto`, `periodicidade`, `nivelTerritorial`, `variaveis`, `classificacoes` | `84f6da58f6b881c4...` ([json](../../data/sprint1/endpoints/samples/ibge_agregados_4714_metadados.json)) |
| `ibge_agregados_4714_fortaleza` | Agregados v3 — Valores 4714 (`2304400`) | `https://servicodados.ibge.gov.br/api/v3/agregados/4714/periodos/2022/variaveis/93\|6318\|614?localidades=N6[2304400]` | 200 | `application/json; charset=utf-8` | 262,44 / 274,39 | 3 | 768 | `nenhuma_observada (HTTP 200)` | 3 | `id`, `variavel`, `unidade`, `resultados` | `ee9e26b5d6e9de44...` ([json](../../data/sprint1/endpoints/samples/ibge_agregados_4714_fortaleza.json)) |
| `ibge_malhas_v3_fortaleza` | Malhas v3 (`2304400`, GeoJSON) | `https://servicodados.ibge.gov.br/api/v3/malhas/municipios/2304400?formato=application/vnd.geo+json` | 200 | `application/vnd.geo+json; charset=utf-8` | 262,88 / 271,99 | 3 | 5.097 | `nenhuma_observada (HTTP 200)` | 1 | `type`, `features[].id`, `geometry.type`, `properties.codarea` | `5056e714188ab643...` ([geojson](../../data/sprint1/endpoints/samples/ibge_malhas_v3_fortaleza.geojson)) |
| `ibge_malhas_v4_fortaleza` | Malhas v4 (`2304400`, GeoJSON) | `https://servicodados.ibge.gov.br/api/v4/malhas/municipios/2304400?formato=application/vnd.geo+json` | 200 | `application/vnd.geo+json; charset=utf-8` | 270,34 / 277,12 | 3 | 5.864 | `nenhuma_observada (HTTP 200)` | 1 | `type`, `features[].id`, `geometry.type`, `properties.codarea` | `06599a3720eea615...` ([geojson](../../data/sprint1/endpoints/samples/ibge_malhas_v4_fortaleza.geojson)) |

---

### 3.5 Querido Diário (Open Knowledge Brasil — Município `2304400`)

- **URL da referência (`https://api.queridodiario.ok.org.br/...`):** Falha determinística de handshake TLS nas 3 chamadas (`ConnectError: [SSL: SSLV3_ALERT_HANDSHAKE_FAILURE]`).
- **URL oficial atual (`https://queridodiario.ok.org.br/api/*` → redireciona para `https://api.queridodiario.org.br/*`):**
  - **Evidência nas duas coletas gravadas em `data/sprint1/endpoints/runs/` (`R4`):**
    - **Coleta 1 (`17:38:15Z`, `runs/20261229T173815Z`):** `/cities/2304400` retornou HTTP 200 (mediana `1.320,78 ms`, máximo `19.267,42 ms`); `/gazettes?territory_ids=2304400&size=5` retornou HTTP 200 com **`{"total_gazettes": 0, "gazettes": []}`** (mediana `9.591,18 ms`, máximo `18.628,37 ms`, SHA-256 `793fe89fb92de1ade9bb48c394cc304d35c610e14197faf9fea47ba909ac1f09`); `/openapi.json` retornou HTTP 200 (mediana `2.896,63 ms`, máximo `26.110,96 ms`).
    - **Coleta 2 (`18:11:19Z`, `runs/20261229T181119Z`):** instabilidade registrada diretamente em `attempts_detail`: `/cities/2304400` retornou HTTP 200 (mediana `1.500,51 ms`, máximo `30.314,43 ms`, 5 tentativas com 3 `ReadTimeout` na chamada 3); `/gazettes` retornou **HTTP 503 (`no available server`)** após 9 tentativas (7 `ReadTimeout` e 2 `HTTP 503`, mediana `30.317,52 ms`, máximo `30.336,95 ms`); `/openapi.json` retornou HTTP 200 (mediana `468,52 ms`, máximo `24.563,22 ms`, 9 tentativas com 8 `HTTP 503` anteriores).
- **Cobertura e obstáculo (`R5`):**
  - O campo `level: "1"` retornado por `/cities/2304400` é definido na OpenAPI apenas como `CityLevel` (*openness level*, valores `"", "0", "1", "2", "3"`, sem definição oficial dos níveis na especificação) e **não é usado aqui como prova de cobertura**.
  - A ausência de edições indexadas é sustentada por **`total_gazettes: 0`** (Coleta 1) e pela ausência de raspador de Fortaleza no repositório oficial (`github.com/okfn-brasil/querido-diario`).
  - **Obstáculo de CAPTCHA:** Comentário de `07/01/2025` na [issue #612](https://github.com/okfn-brasil/querido-diario/issues/612) informa que `diariooficial.fortaleza.ce.gov.br` era publicado *"com CAPTCHA, tornando a raspagem inviável no momento"* (situação atual do CAPTCHA: **`PENDENTE_VERIFICACAO`**). Qualquer proposta de coletor próprio fica condicionada à inexistência/remoção de CAPTCHA (**sem contorno**) e à aprovação do **Legal Gate**.

| ID | Endpoint | URL Testada → Final | HTTP | Content-Type | Lat. Med. / Máx. (ms) | Tent. (Retent.) | Tamanho (B) | Auth Observada | Itens | Erro / Instabilidade Registrada | SHA-256 salvo / Amostra |
| :--- | :--- | :--- | :---: | :--- | :---: | :---: | :---: | :--- | :---: | :--- | :--- |
| `querido_diario_ref_cities_2304400` | URL Ref. `/cities/2304400` | `https://api.queridodiario.ok.org.br/cities/2304400` | ERR | — | 194,75 / 202,91 | 3 (0) | — | `indeterminado (ConnectError)` | — | `SSLV3_ALERT_HANDSHAKE_FAILURE` | — |
| `querido_diario_atual_cities_2304400` | URL Atual `/cities/2304400` | `https://queridodiario.ok.org.br/api/cities/2304400` → `https://api.queridodiario.org.br/cities/2304400` | 200 | `application/json` | 1.500,51 / 30.314,43 | 5 (2) | 183 | `nenhuma_observada (HTTP 200)` | 1 | `status_runs=[200, 200, None]` (3 `ReadTimeout` em `run3`) | `f944ce112b359578...` ([json](../../data/sprint1/endpoints/samples/querido_diario_atual_cities_2304400.json)) |
| `querido_diario_atual_gazettes_2304400` | URL Atual `/gazettes` (`2304400`) | `https://queridodiario.ok.org.br/api/gazettes?territory_ids=2304400&size=5` → `https://api.queridodiario.org.br/gazettes?territory_ids=2304400&size=5` | **503** *(Coleta 1: 200, 0 itens)* | `text/plain; charset=utf-8` | 30.317,52 / 30.336,95 | 9 (6) | 20 | `status_http_503` | — *(Coleta 1: 0)* | 7 `ReadTimeout` + 2 `HTTP 503: no available server` | `7c92b4541725a7c9...` ([json](../../data/sprint1/endpoints/samples/querido_diario_atual_gazettes_2304400.json)) |
| `querido_diario_atual_openapi` | URL Atual `/openapi.json` | `https://queridodiario.ok.org.br/api/openapi.json` → `https://api.queridodiario.org.br/openapi.json` | 200 | `application/json` | 468,52 / 24.563,22 | 9 (6) | 45.577 | `nenhuma_observada (HTTP 200)` | 1 | `status_runs=[503, 503, 200]` (8 `HTTP 503` antes de 200) | `1193fc787c2671e4...` ([json](../../data/sprint1/endpoints/samples/querido_diario_atual_openapi.json)) |

---

### 3.6 INPE — Brazil Data Cube (STAC API e Assets COG)

- **Disponibilidade observada:**
  - URL legada (`https://brazildatacube.dpi.inpe.br/stac/`): **HTTP 404** (`nginx`).
  - URL oficial atual (`https://data.inpe.br/bdc/stac/v1/`): **HTTP 200** nas 3 chamadas em 29/12/2026 sem autenticação observada — **80 coleções** em `/collections`, **228 itens (composições de 16 dias)** em `S2-16D-2` sobre o bbox de Fortaleza (`M3`), e **HTTP 206 Partial Content** em `Range: bytes=0-1023` de um COG NDVI.
- **Divergência na data de corte (`M2`):** O comunicado oficial de 24/11/2026 (`https://data.inpe.br/autenticacao-big-bdc/`) informa transição com acesso anônimo **"até 04 de janeiro de 2027"** (*"Após o término desse prazo, a autenticação será obrigatória"*), enquanto o [FAQ oficial](https://data.inpe.br/docs/faq/) afirma que **"A partir de 04 de janeiro de 2027, a autenticação passará a ser exigida"**. Por segurança operacional, planejar a migração para token até **03/01/2027**.
- **Nota de hash (`M8`):** `inpe_bdc_stac_v1_root.json` e `inpe_bdc_stac_v1_collections.json` mudaram de hash entre Coleta 1 e Coleta 2 com o mesmo tamanho em bytes (14.745 B e 638.029 B — ordenação/serialização dinâmica no servidor STAC).

| ID | Endpoint | URL Testada | HTTP | Content-Type | Lat. Med. / Máx. (ms) | Tent. | Tamanho (B) | Auth Observada | Auth Inferida / Política Declarada | Itens | SHA-256 salvo / Amostra |
| :--- | :--- | :--- | :---: | :--- | :---: | :---: | :---: | :--- | :--- | :---: | :--- |
| `inpe_bdc_stac_ref` | URL Ref. `/stac/` | `https://brazildatacube.dpi.inpe.br/stac/` | 404 | `text/html` | 547,28 / 547,28 | 3 | 146 | `nao_encontrado (HTTP 404)` | — | — | `55f7d9e99b8e2d4e...` ([html](../../data/sprint1/endpoints/samples/inpe_bdc_stac_ref.html)) |
| `inpe_bdc_stac_v1_root` | STAC v1 Root | `https://data.inpe.br/bdc/stac/v1/` | 200 | `application/json` | 552,14 / 564,24 | 3 | 14.745 | `nenhuma_observada (HTTP 200)` | Política INPE: transição até 04/01/2027 (aviso) / exigência a partir de 04/01/2027 (FAQ) | 1 | `4f320989147f005c...` ([json](../../data/sprint1/endpoints/samples/inpe_bdc_stac_v1_root.json)) |
| `inpe_bdc_stac_v1_collections` | STAC v1 `/collections` | `https://data.inpe.br/bdc/stac/v1/collections` | 200 | `application/json` | 937,44 / 949,53 | 3 | 638.029 | `nenhuma_observada (HTTP 200)` | Política INPE: idem | 80 | `8bb5ed99d2b0c772...` ([json](../../data/sprint1/endpoints/samples/inpe_bdc_stac_v1_collections.json)) |
| `inpe_bdc_stac_v1_search_fortaleza` | STAC v1 `/search` `S2-16D-2` | `https://data.inpe.br/bdc/stac/v1/search?collections=S2-16D-2&bbox=-38.65,-3.90,-38.40,-3.68&limit=2` | 200 | `application/geo+json` | 561,51 / 563,28 | 3 | 30.368 | `nenhuma_observada (HTTP 200)` | Política INPE: idem | 228 *(composições)* | `4fc6a11d6b281d9d...` ([json](../../data/sprint1/endpoints/samples/inpe_bdc_stac_v1_search_fortaleza.json)) |
| `inpe_bdc_cog_range_anon` | COG NDVI `Range: 0-1023` | `https://data.inpe.br/bdc/data/s2-16d/v2/038/010/2026/11/17/S2-16D_V2_038010_20261117_NDVI.tif` | 206 | `image/tiff` | 552,96 / 706,44 | 3 | 1.024 | `nenhuma_observada (HTTP 206)` | Política INPE: idem | — | `raw`: `137edfb342059006...` |
| `inpe_bdc_aviso_autenticacao` | Comunicado Oficial | `https://data.inpe.br/autenticacao-big-bdc/` | 200 | `text/html; charset=UTF-8` | 818,16 / 820,60 | 3 | 81.776 | `nenhuma_observada (HTTP 200)` | — | 31 | `45f471ead8713c68...` ([html](../../data/sprint1/endpoints/samples/inpe_bdc_aviso_autenticacao.html)) |
| `inpe_bdc_faq_autenticacao` | FAQ Oficial | `https://data.inpe.br/docs/faq/` | 200 | `text/html; charset=UTF-8` | 821,60 / 935,18 | 3 | 112.046 | `nenhuma_observada (HTTP 200)` | — | 51 | `2ce41f079679afeb...` ([html](../../data/sprint1/endpoints/samples/inpe_bdc_faq_autenticacao.html)) |

---

### 3.7 INMET (`apitempo.inmet.gov.br` e `portal.inmet.gov.br`)

- **Latências (`M1`):** As rotas da API do INMET apresentaram as **menores latências medianas de toda a bateria** (**171,27 a 252,41 ms**).
- **Cobertura de Fortaleza e série histórica (`R6`):**
  - Nos catálogos da API em 29/12/2026 (`/estacoes/T`: 662 automáticas, 14 no CE — 8 `Operante`, 6 `Pane`; `/estacoes/M`: 86 convencionais, 2 no CE), **nenhuma estação de Fortaleza aparece listada**.
  - **Série histórica existente nos ZIPs oficiais:** A verificação do diretório central via `Range` no pacote `2025.zip` (90.898.634 B, `HEAD 200`) confirmou a presença de **`INMET_NE_CE_A305_FORTALEZA_01-01-2025_A_31-12-2025.CSV`**, enquanto **`2026.zip`** (90.261.887 B, `HEAD 200`) não contém arquivo de `A305`. Conforme auditoria independente (`AUDIT_S1A.md`), a estação `A305 Fortaleza` (fundada em 18/02/2003) tem última leitura registrada em **30/01/2025** (e cobertura parcial em 2024: 2.911 de 8.784 horas com dados).
- **Autenticação e limite de 6 meses (`R8` e `M9`):**
  - As rotas sem token `/estacao/` (janelas de 6 e 12 meses na estação `A369`) retornaram **HTTP 204 (resposta vazia, 0 B)** — **exigência de token é a hipótese mais provável** (reforçada pelo teste único registrado na Coleta 1 `runs/20261229T173815Z`, em que `/token/estacao/.../CHAVE_TESTE` retornou `CHAVE INVÁLIDA!`; a chamada com chave fictícia foi removida da rotina na Coleta 2 conforme `M9`).
  - O limite de janela histórica de 6 meses na API `apitempo` permanece **`PENDENTE_VERIFICACAO`** sem token válido.

| ID | Endpoint | URL Testada | HTTP | Content-Type | Lat. Med. / Máx. (ms) | Tent. | Tamanho (B) | Auth Observada | Auth Inferida | Itens | SHA-256 salvo / Amostra |
| :--- | :--- | :--- | :---: | :--- | :---: | :---: | :---: | :--- | :--- | :---: | :--- |
| `inmet_estacoes_automaticas` | `/estacoes/T` | `https://apitempo.inmet.gov.br/estacoes/T` | 200 | `application/json; charset=utf-8` | 252,41 / 260,69 | 3 | 258.721 | `nenhuma_observada (HTTP 200)` | — | 662 | `4d01a6b7ff294f5b...` ([json](../../data/sprint1/endpoints/samples/inmet_estacoes_automaticas.json)) |
| `inmet_estacoes_manuais` | `/estacoes/M` | `https://apitempo.inmet.gov.br/estacoes/M` | 200 | `application/json; charset=utf-8` | 200,31 / 211,71 | 3 | 33.855 | `nenhuma_observada (HTTP 200)` | — | 86 | `e13d809eb8080e8b...` ([json](../../data/sprint1/endpoints/samples/inmet_estacoes_manuais.json)) |
| `inmet_estacao_6m_anon` | `/estacao/` 6m (`A369`) | `https://apitempo.inmet.gov.br/estacao/2026-01-01/2026-06-30/A369` | 204 | — | 181,87 / 183,67 | 3 | 0 | `resposta_vazia (HTTP 204)` | `hipotese_provavel: rota sem token voltou vazia (204); exigencia de token e a hipotese mais provavel` | — | `raw`: `e3b0c44298fc1c14...` |
| `inmet_estacao_12m_anon` | `/estacao/` 12m (`A369`) | `https://apitempo.inmet.gov.br/estacao/2025-01-01/2025-12-31/A369` | 204 | — | 171,27 / 172,73 | 3 | 0 | `resposta_vazia (HTTP 204)` | `hipotese_provavel: rota sem token voltou vazia (204); exigencia de token e a hipotese mais provavel` | — | `raw`: `e3b0c44298fc1c14...` |
| `inmet_dados_historicos_portal` | Portal Dados Históricos | `https://portal.inmet.gov.br/dadoshistoricos` | 200 | `text/html; charset=UTF-8` | 1.008,63 / 1.104,17 | 3 | 64.328 | `nenhuma_observada (HTTP 200)` | — | 154 | `d1d9cc98cf97672a...` ([html](../../data/sprint1/endpoints/samples/inmet_dados_historicos_portal.html)) |
| `inmet_dados_historicos_2025_zip_head` | `HEAD 2025.zip` | `https://portal.inmet.gov.br/uploads/dadoshistoricos/2025.zip` | 200 | `application/zip` | 182,05 / 189,04 | 3 | 90.898.634 | `nenhuma_observada (HTTP 200)` | — | — | *(HEAD apenas; contém `A305`)* |
| `inmet_dados_historicos_2026_zip_head` | `HEAD 2026.zip` | `https://portal.inmet.gov.br/uploads/dadoshistoricos/2026.zip` | 200 | `application/zip` | 186,47 / 198,28 | 3 | 90.261.887 | `nenhuma_observada (HTTP 200)` | — | — | *(HEAD apenas; sem `A305`)* |

---

### 3.8 SUPESP / SSPDS-CE (`ce.gov.br/supesp/estatistica-sspds/`)

- **Disponibilidade observada (para este cliente, rede e data — 29/12/2026):**
  1. Sob `certifi` padrão: `ConnectError: [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate`.
  2. Sob `truststore` do SO: tanto `https://www.ce.gov.br/supesp/estatistica-sspds/` quanto `https://www.supesp.ce.gov.br/estatistica-sspds/` (redirecionado para o primeiro com cadência aplicada também no redirect — `M5`) retornam **HTTP 403 Forbidden** pelo WAF F5/Volterra (`F5 site: sp4-sao`).
- **Regra seguida:** Sem contorno de WAF; suporte IDs dinâmicos fazem o SHA-256 variar a cada resposta 403 (`M8`).

| ID | Endpoint | URL Testada → Final | TLS | HTTP | Lat. Med. / Máx. (ms) | Tent. | Tamanho (B) | Auth Observada | Auth Inferida | Erro Bruto | SHA-256 salvo / Amostra |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- | :--- | :--- | :--- |
| `supesp_estatisticas_default_tls` | Estatísticas (`certifi`) | `https://www.ce.gov.br/supesp/estatistica-sspds/` | `default_certifi` | ERR | 549,07 / 554,94 | 3 | — | `indeterminado (ConnectError)` | — | `SSL: CERTIFICATE_VERIFY_FAILED` | — |
| `supesp_estatisticas_os_tls` | Estatísticas (`truststore`) | `https://www.ce.gov.br/supesp/estatistica-sspds/` | `os_truststore` | 403 | 554,69 / 574,59 | 3 | 309 | `bloqueio_waf_403 (F5/Volterra)` | `bloqueio_waf_para_este_cliente_rede_e_data` | `HTTP 403: Error 403 - Forbidden F5 site: sp4-sao` | `7407b59f893d67af...` ([html](../../data/sprint1/endpoints/samples/supesp_estatisticas_os_tls.html)) |
| `supesp_dominio_alternativo_os_tls` | Domínio alternativo (`truststore`) | `https://www.supesp.ce.gov.br/estatistica-sspds/` → `https://www.ce.gov.br/supesp/estatistica-sspds/` | `os_truststore` | 403 | 647,75 / 650,59 | 3 | 309 | `bloqueio_waf_403 (F5/Volterra)` | `bloqueio_waf_para_este_cliente_rede_e_data` | `HTTP 403: Error 403 - Forbidden F5 site: sp4-sao` | `0295d9d002038eab...` ([html](../../data/sprint1/endpoints/samples/supesp_dominio_alternativo_os_tls.html)) |

# Laudo de Auditoria: Sprint 1-A (endpoints e catálogo de fontes)

> **Audit Gate** | 29/12/2026 | Auditor independente, sem participação na construção
> **Objeto:** `scripts/sprint1/probe_endpoints.py`, `data/sprint1/endpoints/`, `docs/sources/CATALOGO_FONTES.md`, `reports/002-mapa-disponibilidade-fontes.md`, `reports/facts/propostas/S1A.md`
> Este laudo não altera o trabalho auditado nem o `FACTS_LOG.md`, e não substitui o Legal Gate.

## 1. Veredito

**Geral: REPROVADO.** Há um bloqueante: a proposta do `FACT-011` manda rotular as cinco camadas `OMI:*` como preço de oferta, mas uma delas é a planta de valores usada no IPTU. A correção é pequena.

A coleta em si é sólida. Contagens, status e hashes conferem com os arquivos, e a reexecução reproduziu as contagens. Os problemas estão na interpretação, em um limite de latência falso e em afirmações sem registro em `data/`.

**Dado pessoal salvo:** nenhum dado de cidadão foi encontrado (seção 3, item 1).

### Por item verificado

| # | Item | Veredito |
| :---: | :--- | :--- |
| 1 | Dados pessoais e segredos | **APROVADO** |
| 2 | Script, cadência, TLS e bloqueios | **APROVADO_COM_RESSALVA** |
| 3 | Contagens CKAN, Mapas e IDE-SEFIN | **APROVADO_COM_RESSALVA** |
| 4 | OMI e ITBI | **REPROVADO** |
| 5 | Querido Diário | **APROVADO_COM_RESSALVA** |
| 6 | INPE e INMET | **APROVADO_COM_RESSALVA** |
| 7 | Rastreabilidade, generalização e coerência jurídica | **APROVADO_COM_RESSALVA** |

### Por fato

| Fato | Veredito | Status sugerido | Motivo |
| :--- | :--- | :--- | :--- |
| `FACT-003` | **APROVADO_COM_RESSALVA** | `CONTESTADO` até reescrever | Números atuais corretos. As 214 camadas eram um número oficial de 2023, não um erro (R1). |
| `FACT-011` | **REPROVADO** | `CONTESTADO` até reescrever | B1, e a atualização diária tem fonte oficial que não foi consultada (R2). |
| `FACT-014` | **APROVADO_COM_RESSALVA** | `CONTESTADO`; desdobrar por órgão | INPE confirmado. INMET (6 meses) e e-SIC (7 dias) ficam `PENDENTE_VERIFICACAO`. |
| `NOVO-S1A-01` Querido Diário | **APROVADO_COM_RESSALVA** | `PENDENTE_VERIFICACAO` até corrigir | Zero edições reproduzido, mas há latência errada (R4) e `level` sem definição (R5). |
| `NOVO-S1A-02` GTFS | **APROVADO** | `AUDITADO` | Metadados, tamanho e SHA-256 do ZIP reproduzidos. A licença `other-open` segue para o Legal Gate. |
| `NOVO-S1A-03` SUPESP | **APROVADO** | `AUDITADO`, restrito a este cliente, rede e data | Erro de TLS e HTTP 403 reproduzidos. |
| `NOVO-S1A-04` INMET | **APROVADO_COM_RESSALVA** | `AUDITADO` só com a redação da seção 4 | A ausência no catálogo é real, mas a série histórica de Fortaleza existe (R6). |
| `NOVO-S1A-05` IBGE e bairros | **APROVADO** | `AUDITADO` | 2.428.708 hab., 312,353 km² e 121 feições reproduzidos. |

## 2. Achados

### Bloqueante

**B1. Regra semântica errada para a camada `OMI:pgv_faces_quadra_valores`.**
- **Local:** `S1A.md`, `FACT-011`, observação: "Manter a trava semântica obrigatória para as 5 camadas `OMI:*` (preço de oferta)".
- **Evidência:** o resumo dessa camada, já salvo em `ide_sefin_wfs_capabilities.xml`, diz: "Valores unitários de terreno das faces de quadra do ano corrente". A [linhagem no portal](https://ide.sefin.fortaleza.ce.gov.br/camadas/OMI:pgv_faces_quadra_valores) os vincula ao lançamento do IPTU e à LC nº 033/2006, "que instituiu a planta genérica de valores imobiliários".
- **Efeito:** 70.563 registros de valor fiscal seriam apresentados como preço pedido por vendedor.
- **Correção:** aplicar a nota camada a camada:

| Camada | Natureza | Evidência oficial |
| :--- | :--- | :--- |
| `ouv_preco_mercado_terreno` | Oferta | Resumo e linhagem |
| `mercado_condominios_apartamento` | Oferta | Resumo e linhagem |
| `mercado_condominios_salas` | Oferta | Só a linhagem ("sites de anúncios de ofertas imobiliárias"); resumo vazio |
| `mercado_condominios_casas` | Provável oferta, não confirmada | Sem resumo e sem linhagem |
| `pgv_faces_quadra_valores` | Valor fiscal | Resumo e linhagem |

### Relevantes

**R1. A comparação "214 contra 319/358" mede coisas diferentes.**
- **Local:** report, seções 1 (item 2) e 4; `S1A.md`, `FACT-003`.
- **Evidência:** a [notícia da IDE-SEFIN de 05/09/2023](https://ide.sefin.fortaleza.ce.gov.br/noticias/ide-cara-nova) diz que o **catálogo de metadados** passou "de 44 para 214" camadas. Já 319 e 358 são camadas publicadas nos serviços em 2026.
- **Sobreposição:** as 319 do WFS estão todas dentro das 358 do WMS, portanto não se somam. As 39 exclusivas do WMS incluem 18 grupos que reúnem outras camadas; as demais são principalmente imagens e modelos raster.
- **Comparação adequada:** o [catálogo do portal](https://ide.sefin.fortaleza.ce.gov.br/camadas) lista hoje 358 nomes únicos, também com grupos.
- **Correção:** trocar "contradiz" por "214 em set/2023, número desatualizado; 358 entradas no catálogo em 29/12/2026, das quais 319 também no WFS".

**R2. A atualização diária do OMI tem fonte oficial.**
- **Local:** report, seções 1 (item 3), 4 e 5 (item 2); `S1A.md`, `FACT-011`.
- **Evidência:** a [página inicial da IDE-SEFIN](https://ide.sefin.fortaleza.ce.gov.br/), que é a referência 17 do plano, exibe para "Preços de Mercado de Apartamentos": "Taxa de atualização: Diário". A frente só consultou os metadados WFS.
- **Limite:** isso é a frequência **declarada** e vale para apartamentos. A atualização efetiva não foi medida, e não encontrei a mesma indicação nas páginas das outras camadas.
- **Correção:** registrar "declarada diária para apartamentos; efetiva não verificada".

**R3. O ITBI é transação declarada, mas a prova não foi citada e o risco de identificação está subestimado.**
- **Local:** catálogo, seção 3.3; report, seções 3.3 e 6 (item 6); `S1A.md`, `FACT-011`.
- **Evidência que falta:** no WFS, o resumo de `TRIBUTARIO:itbi_dados` está vazio; só há o título "Guias de ITBI". A prova está na [linhagem do portal](https://ide.sefin.fortaleza.ce.gov.br/camadas/TRIBUTARIO:itbi_dados): "registro histórico das transações imobiliárias com pagamento do débito extinto declaradas" à SEFIN.
- **Limite semântico:** o esquema traz `valor_base_calculo`, não o preço do contrato. Tratar a base de cálculo como preço pago exige prova adicional.
- **Risco:** são 146.001 registros individuais. O esquema não tem nome, CPF nem inscrição. Porém combina `endereco`, `distrito`, `quadra`, `lote`, `andar`, `area_privativa`, `data_cadastro_gi`, valores e ponto geográfico. Isso individualiza o imóvel e pode levar ao comprador por cruzamento.
- **Contexto jurídico:** a [página de licenças](https://ide.sefin.fortaleza.ce.gov.br/licencas) afirma que os dados "não contêm dados pessoais", mas responsabiliza pela LGPD quem cruzar bases e identificar pessoas.
- **Correção:** remover só `endereco` não basta. Tratar também lote, quadra, ponto, andar, data exata e combinações raras de valor e área; definir um mínimo de registros por agregado. Submeter ao Legal Gate.

**R4. Latência errada e instabilidade sem evidência salva no Querido Diário.**
- **Local:** `S1A.md`, `NOVO-S1A-01` ("latência até 9,59 s"); catálogo, seção 3.5 ("1,3 s a 9,6 s"); report, seções 1 (item 4), 2 e 7.
- **Evidência:** 9,59 s é a **mediana** de `/gazettes`. O máximo em `endpoints_results.json` é **26,11 s** (`openapi`), seguido de 19,27 s (`cities`) e 18,63 s (`gazettes`).
- **Sem registro:** os `503`, `520` e `ReadTimeout` "em testes anteriores" não constam em `data/`; a coleta entregue só tem respostas 200. Isso contradiz a seção 2, que diz que todos os números vêm exclusivamente do script, e o item marcado no checklist.
- **O fenômeno é real:** minha reexecução registrou 503 e `ReadTimeout`. Não reproduzi o 520.
- **Correção:** informar mediana e máximo, e anexar o registro dos testes preliminares ou retirar a menção.

**R5. `level: "1"` não foi explicado, e um obstáculo importante ficou de fora.**
- **Local:** catálogo, seção 3.5; report, seções 1 (item 4) e 6 (item 3); `NOVO-S1A-01`.
- **Evidência:** a OpenAPI salva define `level` como "openness level", isto é, nível de abertura. Não é medida de cobertura. Não localizei definição oficial dos valores 0 a 3. No retorno de 445 cidades de nível 1 estão capitais como Porto Velho e Rio Branco.
- **O que sustenta a ausência:** `total_gazettes: 0`, repetido na reexecução, e a falta de raspador de Fortaleza na árvore atual do [repositório oficial](https://github.com/okfn-brasil/querido-diario).
- **Obstáculo omitido:** em 07/01/2025, um comentário na [issue 612](https://github.com/okfn-brasil/querido-diario/issues/612) informou que o diário de Fortaleza é publicado "com CAPTCHA, tornando a raspagem inviável no momento". Não verifiquei se o CAPTCHA continua.
- **Limite:** tentei um teste de controle com outras cidades, mas a API respondeu 503 ou expirou.
- **Correção:** não usar `level` como prova de cobertura. Condicionar o "coletor próprio" à verificação do CAPTCHA, sem contorno.

**R6. O INMET tem série histórica de Fortaleza.**
- **Local:** report, seção 6 (item 4): usar os ZIPs "apenas como complemento regional"; `NOVO-S1A-04`.
- **A ausência é real:** não houve erro de consulta. Procurei por nome e por coordenadas nos dois catálogos (662 e 86 estações) e nada aparece em Fortaleza.
- **O que faltou:** os ZIPs oficiais trazem a estação automática **A305 Fortaleza**, fundada em 18/02/2003. Confirmei o arquivo nos pacotes de 2003, 2024 e 2025; no de 2026 ele não existe.
- **Fim da série:** em 2025 a última linha com algum dado é de **30/01/2025**. Em 2024, só 2.911 das 8.784 horas têm algum dado.
- **Limite:** não encontrei comunicado oficial sobre desativação, nem conferi os anos de 2004 a 2023.
- **Correção:** usar a redação da seção 4 e rever a recomendação climática.

**R7. Um teste de quatro minutos foi apresentado como estabilidade.**
- **Local:** report, seções 1 (item 1, "100% operacional") e 6 (item 1, "rápida, estável").
- **Evidência:** foram três chamadas seguidas por endpoint, de 17:38 a 17:42 UTC. A referência também cita WCS, que não foi testado. Minha consulta ao WCS da IDE-SEFIN recebeu **HTTP 403**, assim como o catálogo de metadados (GeoNetwork).
- **Correção:** escrever "respondeu nas três chamadas de 29/12/2026", incluir WCS e GeoNetwork como lacunas e medir em dias e horários diferentes antes de falar em estabilidade.

**R8. Inferências gravadas como observação no campo de autenticação.**
- **Local:** script, `_infer_auth_status` e `expected_auth_hint`; coluna `auth_required` do JSON e do CSV.
- **Evidência:** o texto do INPE e a leitura do HTTP 204 do INMET estão fixos no código. O 204 significa resposta sem conteúdo, não exigência de token. A rota com token valida uma chave, mas isso não prova por que a outra volta vazia.
- **Correção:** separar os campos `observado` e `inferido`. Escrever "a rota sem token voltou vazia; exigência de token é a hipótese mais provável".

**R9. O total de 640 inclui registros de teste.**
- **Local:** report, seções 1 e 3.2; `FACT-003`.
- **Evidência:** `audit-ds-1788124357` ("Audit Dataset") e `pentestread2026` ("Pentest Read 2026") estão ativos e públicos. As organizações `audit-org-1788124347` e `pentest-org-2026` entram nas 44. A matriz jurídica já alerta para essas organizações; o report, não.
- **Correção:** informar "640 registros e 44 organizações, incluindo ao menos 2 datasets e 2 organizações com nome de teste".

### Menores

| # | Local | Problema | Correção |
| :---: | :--- | :--- | :--- |
| M1 | Catálogo, 3.4 | Diz que o IBGE teve "as menores latências do conjunto". O INMET teve menores (171 a 270 ms em cinco rotas da API). | Corrigir a frase. |
| M2 | Report, seções 1 e 6; `FACT-014` | O aviso do INPE permite acesso anônimo "até" 04/01/2027; o [FAQ oficial](https://data.inpe.br/docs/faq/) exige autenticação "a partir de" 04/01/2027. | Registrar a divergência e planejar a migração até 03/01/2027. |
| M3 | Report, seção 1 (item 5) | Chama de "cenas" os 228 itens de `S2-16D-2`, que são composições de 16 dias. | Usar "itens" ou "composições". |
| M4 | Script | O backoff é linear (2 s e 4 s), mas a documentação diz exponencial. | Ajustar o código ou o texto. |
| M5 | Script, `_wait_host_cadence` | A espera considera só o host inicial. Um redirecionamento chega ao host final sem pausa, como de `supesp.ce.gov.br` para `ce.gov.br`. | Controlar o intervalo também nos redirecionamentos. |
| M6 | Script | Falhas superadas por nova tentativa somem de `raw_error`; só `attempts_total` as sugere, e ele não vai para o CSV. | Gravar cada tentativa. |
| M7 | Script | Cada execução sobrescreve a anterior. | Salvar por data e hora. |
| M8 | Hashes | Cinco respostas mudaram de hash na reexecução. Em Bairros, só mudaram IDs técnicos e `timeStamp`; atributos e geometria são iguais. | Informar que o hash prova a cópia salva, não a estabilidade do dado. |
| M9 | Script, INMET | Envia três vezes uma chave fictícia à rota autenticada. | Retirar da rotina; a evidência já existe. |

## 3. O que foi verificado

**1. Dados pessoais.** Examinei os 36 arquivos de `samples/`, o JSON e o CSV, com busca por padrões de e-mail, telefone, CPF, CNPJ, CEP, endereço, inscrição e chaves, além dos campos de contato.
- **ITBI e OMI:** os três arquivos contêm só esquema, sem registros.
- **Contatos institucionais, não pessoais:** `maintainer_email` em `ckan_package_show_gtfs.json` e `ckan_package_search_gtfs.json`; contato nos quatro XML de capacidades; e-mail e telefone em `ide_sefin_portal_geoservicos.html`.
- **Identificador técnico:** `creator_user_id` nos dois arquivos do CKAN aponta para uma conta interna. Recomendo removê-lo por minimização.
- **Segredos:** nenhum token ou chave real. `CHAVE_TESTE` é fictícia.
- **Limite:** a busca por padrões não garante achar um nome próprio solto em texto livre.

**2. Script.** Rodei uma vez, em cópia fora do repositório, a partir de 17:46 UTC.
- **Resultado:** os 43 endpoints repetiram o status selecionado e a contagem de itens.
- **Limites:** há timeout de 30 s, até três tentativas por chamada e três chamadas por endpoint, logo até nove requisições por URL. O intervalo de 1,05 s por host é aplicado, com a falha M5.
- **TLS:** a verificação nunca é desligada. O `truststore` usa os certificados do sistema e continua validando a cadeia.
- **SUPESP:** não houve contorno do WAF. Depois do 403, o script testou o domínio alternativo com o mesmo User-Agent e registrou novo 403.

**3. Contagens por consulta própria.**

| Medida | Entregue | Auditoria |
| :--- | ---: | ---: |
| CKAN, `package_list` e `package_search` | 640 | 640 |
| Fortaleza em Mapas, mapas com ID único | 546 | 546 |
| IDE-SEFIN, WFS 1.1.0 e 2.0.0 | 319 | 319 |
| IDE-SEFIN, WMS 1.1.1 e 1.3.0 | 358 | 358 |

Não há nome de camada repetido dentro de cada serviço.

**4. Querido Diário.** A documentação oficial ainda publica `api.queridodiario.ok.org.br`. O domínio oficial `queridodiario.ok.org.br` redireciona para `queridodiario.org.br` e sua API. Isso sustenta que a URL nova é oficial, embora eu não tenha encontrado anúncio da mudança.

**5. INPE.** O aviso de 24/11/2026 e o FAQ, ambos em `data.inpe.br`, confirmam a transição. A ressalva é a data exata (M2).

**6. Rastreabilidade.** SHA-256 e tamanho das amostras conferem com o JSON, e o CSV não diverge dele nos campos comparados. Todos os hashes citados nos três documentos existem no JSON. A exceção nos números é R4.

**7. Coerência jurídica.** Não encontrei contradição direta com `MATRIZ_LICENCAS_ATRIBUICAO.md`. O 403 do IBGE na matriz é do site geral; o 200 da S1-A é da API. Faltam ao report dois pontos já apurados lá: 279 dos 640 datasets não têm licença preenchida, e a IDE-SEFIN usa CC BY 4.0 com exceções.

## 4. Redação sugerida para o ledger

- **`FACT-003`:** "Em 29/12/2026, o CKAN listava 640 datasets e 44 organizações, incluindo registros de teste; o Fortaleza em Mapas, 546 mapas; e a IDE-SEFIN, 358 camadas nomeadas no WMS, das quais 319 também no WFS. O número 214 é do catálogo de metadados em set/2023."
- **`FACT-011`:** "As camadas OMI de terrenos, apartamentos e salas registram preços de oferta. A de apartamentos tem atualização declarada diária. `pgv_faces_quadra_valores` traz valores fiscais. A camada `TRIBUTARIO:itbi_dados` registra transações declaradas com ITBI pago, com base de cálculo."
- **`FACT-014` (INPE):** "A autenticação foi lançada em 24/11/2026. O acesso anônimo ainda funcionava em 29/12/2026, e a exigência começa em 04/01/2027 segundo o FAQ, ou após essa data segundo o aviso."
- **`NOVO-S1A-01`:** "Em 29/12/2026, a API do Querido Diário retornou zero edições para Fortaleza, com instabilidade."
- **`NOVO-S1A-04`:** "Em 29/12/2026, nenhuma estação de Fortaleza constava nos catálogos da API do INMET. Os ZIPs históricos incluem a A305 Fortaleza, fundada em 2003, com última leitura encontrada em 30/01/2025."

**Fatos novos propostos pela auditoria**

| ID | Fato | Status sugerido |
| :--- | :--- | :--- |
| `NOVO-AUD-S1A-01` | `TRIBUTARIO:itbi_dados` tinha 146.001 registros individuais acessíveis sem autenticação em 29/12/2026. | `AUDITADO`; jurídico `PENDENTE_REVISAO` |
| `NOVO-AUD-S1A-02` | O WCS da IDE-SEFIN, anunciado no portal, respondeu HTTP 403 em 29/12/2026. | `AUDITADO` para este cliente e data |
| `NOVO-AUD-S1A-03` | O diário de Fortaleza usava CAPTCHA em 07/01/2025, segundo o repositório do Querido Diário. | `PENDENTE_VERIFICACAO` |

## 5. Condições para aprovação

1. Corrigir B1.
2. Corrigir R1 a R9 no report, no catálogo e em `S1A.md`.
3. Levar R3 ao Legal Gate antes de baixar qualquer registro de ITBI ou OMI.

Os itens M1 a M9 podem ficar para a próxima execução do script. Não é preciso refazer a coleta para corrigir B1.

## 6. Limites desta auditoria

- Tudo foi observado em um único dia, de uma única rede.
- Nenhum registro individual de ITBI ou OMI foi baixado, só esquema, metadados e contagem.
- Não foram verificados o prazo de 7 dias do e-SIC, o limite de 6 meses do INMET, as planilhas da SUPESP nem o conteúdo do GTFS.

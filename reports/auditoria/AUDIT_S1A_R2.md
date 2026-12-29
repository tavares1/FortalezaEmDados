# Laudo de Auditoria: Sprint 1-A, segunda verificação

> **Audit Gate** | 29/12/2026 | Mesmo auditor do laudo original, sem participação na construção
> **Objeto:** versão corrigida (rodada 1 de 2) de `probe_endpoints.py`, `data/sprint1/endpoints/`, `CATALOGO_FONTES.md`, report #002 e `propostas/S1A.md`
> O laudo original, [AUDIT_S1A.md](AUDIT_S1A.md), foi preservado. Este não altera o trabalho auditado nem o `FACTS_LOG.md`, e não substitui o Legal Gate.

## 1. Veredito

**Geral: APROVADO_COM_RESSALVA. Nada bloqueia no Audit Gate.**

O bloqueante B1 foi corrigido, e a regra das cinco camadas OMI está igual no script, no JSON, no catálogo, no report e em `S1A.md`. Os achados R1 a R9 foram atendidos. Restam uma ressalva relevante e sete menores, todas sobre rastreabilidade ou texto. Nenhuma exige nova coleta.

**Dado pessoal salvo:** não encontrei dado de cidadão. O valor de `creator_user_id` não existe mais em nenhum arquivo do repositório.

| Fato | Veredito | Status sugerido, com o texto da seção 5 |
| :--- | :--- | :--- |
| `FACT-003` | **APROVADO** | `AUDITADO` |
| `FACT-011` | **APROVADO** | `AUDITADO` |
| `FACT-014` | **APROVADO**, desdobrado | INPE `AUDITADO`; INMET e e-SIC `PENDENTE_VERIFICACAO` |
| `NOVO-S1A-01` Querido Diário | **APROVADO_COM_RESSALVA** | `AUDITADO`, só com o texto da seção 5 |
| `NOVO-S1A-02` GTFS | **APROVADO** | `AUDITADO` |
| `NOVO-S1A-03` SUPESP | **APROVADO** | `AUDITADO` |
| `NOVO-S1A-04` INMET | **APROVADO** | `AUDITADO` |
| `NOVO-S1A-05` IBGE e bairros | **APROVADO** | `AUDITADO` |
| `NOVO-S1A-06` WCS e GeoNetwork | **APROVADO** | `AUDITADO` |

## 2. Situação de cada achado anterior

| Achado | Situação | Verificação |
| :--- | :--- | :--- |
| B1 Regra OMI | **Corrigido** | Mesma classificação nos cinco lugares; textos conferidos nas páginas salvas. |
| R1 Origem do 214 | **Corrigido** | Notícia de 05/09/2023 salva; 319 dentro de 358, com 39 exclusivas do WMS. |
| R2 Atualização diária | **Corrigido** | Tratada como declarada, só para apartamentos. |
| R3 ITBI | **Corrigido** | Linhagem salva, base de cálculo separada de preço, risco ampliado e coleta suspensa até o Legal Gate. |
| R4 Latência e instabilidade | **Corrigido** | Mediana e máximo conferem; falhas gravadas tentativa a tentativa. |
| R5 `level` e CAPTCHA | **Corrigido** | `level` não é mais prova de cobertura; coletor condicionado, sem contorno. |
| R6 Série A305 | **Corrigido** | Recomendação refeita. Ver N5. |
| R7 Estabilidade | **Corrigido** | Texto limitado às três chamadas; WCS e GeoNetwork incluídos. |
| R8 Observado e inferido | **Corrigido** | Campos separados no JSON e no CSV. |
| R9 Registros de teste | **Corrigido** | Dois datasets e duas organizações nomeados. |
| M1, M2, M3, M4, M5, M6, M9 | **Corrigidos** | Conferidos nos textos, no código ou na simulação da seção 4. |
| M7 Histórico por execução | **Parcial** | Ver N1. |
| M8 Significado do hash | **Parcial** | Explicação geral correta; uma causa atribuída está errada. Ver N2. |

## 3. Achados novos

### Relevante

**N1. As amostras da Coleta 1 não foram preservadas.**
- **Local:** `write_outputs` e `_save_sample_if_allowed`; `runs/20261229T173815Z/`; report, seções 2 e 7.
- **Evidência:** cada pasta de `runs/` guarda só o JSON e o CSV. As amostras ficam em `samples/`, que a Coleta 2 sobrescreveu. Dos caminhos citados no JSON da Coleta 1, nove levam hoje a um arquivo com outro hash e um não existe mais (`inmet_token_route_check`).
- **Caso mais importante:** o arquivo de `/gazettes` agora contém o texto do erro 503. A resposta com zero edições só existe no JSON e nos documentos.
- **Por que não bloqueia:** o SHA-256 de `{"total_gazettes":0,"gazettes":[]}` é exatamente o registrado na Coleta 1 (`793fe89f...`), logo o conteúdo está provado.
- **Correção:** gravar amostras por execução ou por hash. Avisar no snapshot da Coleta 1 que essas dez amostras não estão disponíveis. A próxima execução apagará as da Coleta 2 se isso não mudar.

### Menores

| # | Local | Problema | Correção |
| :---: | :--- | :--- | :--- |
| N2 | Catálogo, 3.6 | Atribui a mudança de hash do STAC a "ordenação/serialização dinâmica". Comparei `/collections` da minha execução das 17:46 UTC com a Coleta 2: há mudança real em `extent` de algumas coleções. Para a Coleta 1 não dá mais para verificar (N1). | Escrever "a causa não foi determinada; há conteúdo que muda com novas imagens". |
| N3 | Script, `_check_zip_central_dir_pattern` | Qualquer falha devolve lista vazia, igual a "arquivo ausente". Na simulação, erro 500 e servidor fora do ar deram o mesmo `[]`. A ausência da A305 em `2026.zip` é verdadeira: confirmei antes por outro método. | Registrar status e erro; usar `null` quando a leitura falhar. |
| N4 | Catálogo, 3.7 | Chama de "teste único" a consulta com chave fictícia. Foram três chamadas na Coleta 1. | Corrigir para "três chamadas". |
| N5 | Report, 6 (item 4) | Recomenda a A305 "2003–jan/2025" como linha de base sem avisar das falhas. Em 2024, só 2.911 de 8.784 horas têm algum dado, e 2004 a 2023 não foram conferidos. O catálogo cita 2024; o report, não. | Condicionar o uso a um teste de completude por ano. |
| N6 | Report, 2 e 7 | Diz que todos os números constam em `data/`. Os 279 sem licença vêm da matriz jurídica; 146.001 registros e 30/01/2025 vêm do laudo. | Escrever "salvo os atribuídos a outros documentos". |
| N7 | Report, 1 (item 1) | Conta seis endpoints em "IDE-SEFIN WFS/WMS/esquemas". São cinco: WFS, WMS e três esquemas. O total de 23 só fecha com a página de geosserviços. | Incluir a página na descrição. |
| N8 | Catálogo, 3.5; report, 1 (item 4) e 3.3 | A falta de raspador de Fortaleza no repositório oficial é citada sem evidência em `data/`. A verificação foi feita por esta auditoria. | Atribuir ao laudo ou salvar a evidência. |

## 4. O que foi verificado

**Dados pessoais.** Examinei os 47 arquivos de `samples/` e tudo em `runs/`.
- **`creator_user_id`:** o nome do campo ainda aparece como descrição de esquema e na nota de minimização. O identificador em si não foi encontrado em nenhum arquivo, inclusive no snapshot da Coleta 1.
- **ITBI e OMI:** só há esquemas, páginas de linhagem e metadados. As páginas trazem links de download, mas nenhum registro.
- **Contatos:** todos institucionais, inclusive o canal do encarregado de dados em `ide_sefin_licencas.html`. `SEU_TOKEN`, no FAQ do INPE, é texto de exemplo.
- **Limite:** a busca é por padrões e campos conhecidos; não garante achar um nome solto em texto livre.

**Números e hashes.**
- As 55 linhas do JSON somam 44 respostas 200, uma 206, duas 204, quatro 403, uma 404, uma 503 e duas sem HTTP, como no report.
- Todas as amostras atuais batem com `sha256_saved`. O JSON e o CSV principais são idênticos aos do snapshot da Coleta 2.
- No catálogo, latências, tamanhos e hashes das 55 linhas conferem. Todos os hashes citados existem em uma das coletas.
- As contagens são iguais nas duas coletas, exceto a de `/gazettes`.

**Querido Diário.** Os documentos separam corretamente as coletas: zero edições na primeira, erro na segunda. A Coleta 2 **não confirma nem nega** o zero. Também falta um teste com cidade sabidamente coberta: tentei antes e a API estava fora do ar. O resultado prova o que a API respondeu, não que o diário nunca foi indexado. A redação proposta em `S1A.md` não diz de qual coleta veio o zero; a da seção 5 corrige isso.

**Script, com servidor local simulado, fora do repositório.**

| Teste | Resultado |
| :--- | :--- |
| Redirecionamento para outro host | 1,06 s entre chamadas ao host final |
| Redirecionamento no mesmo host | 1,05 a 1,06 s entre todas as chamadas |
| Duas falhas 503 e depois 200 | Espera de 2 s e 4 s; cinco tentativas e as duas falhas gravadas |
| Falha 503 permanente | Para na terceira tentativa |
| Timeout | Três tentativas; erro gravado, sem status inventado |
| Remoção de `creator_user_id`, inclusive aninhado | Ausente no arquivo salvo |

Um dos intervalos medidos foi 1,02 s, diferença compatível com a precisão do relógio. A verificação TLS continua ligada. Não repeti a coleta completa nem consultei os serviços reais nesta rodada.

**Coerência jurídica.** Não há contradição com `MATRIZ_LICENCAS_ATRIBUICAO.md`. Os 279 datasets sem licença, a CC BY 4.0 com exceções da IDE-SEFIN e a ambiguidade do termo do Ipplan estão iguais.

**Fora do objeto, para o coordenador.** `reports/001-analise-plano-mestre-fatos-e-riscos.md` (linha 103), `SQUAD_ARCHITECTURE.md` (linha 28) e o `FACTS_LOG.md` atual ainda tratam o OMI inteiro como preço de oferta. O ledger se resolve com o texto abaixo; os outros dois precisam de nota.

## 5. Texto sugerido para o ledger

**`FACT-003` | `AUDITADO`**
> Em 29/12/2026, o CKAN de Fortaleza listava 640 datasets, 12 grupos e 44 organizações, incluindo ao menos 2 datasets e 2 organizações com nome de teste. O Fortaleza em Mapas listava 546 mapas. A IDE-SEFIN publicava 358 camadas nomeadas no WMS, das quais 319 também no WFS. O número 214 é do catálogo de metadados da IDE-SEFIN em 05/09/2023.

**`FACT-011` | `AUDITADO`** (jurídico: `PENDENTE_REVISAO`)
> Na IDE-SEFIN, as camadas OMI de terrenos, apartamentos e salas registram preços de oferta. A de casas em condomínio é provável oferta, não confirmada. `OMI:pgv_faces_quadra_valores` traz valores fiscais ligados ao IPTU. Só a camada de apartamentos tem atualização declarada diária, e a frequência efetiva não foi verificada. `TRIBUTARIO:itbi_dados` registra transações declaradas com ITBI pago e traz a base de cálculo, não o preço do contrato. Não baixar seus registros até parecer do Legal Gate.

**`FACT-014`, desdobrado em três**
> **INPE | `AUDITADO`:** A autenticação do Brazil Data Cube foi lançada em 24/11/2026. O acesso anônimo ainda funcionava em 29/12/2026. A exigência começa em 04/01/2027 segundo o FAQ, ou após essa data segundo o aviso oficial.

> **INMET | `PENDENTE_VERIFICACAO`:** O limite de 6 meses por consulta na API do INMET não foi testado. Em 29/12/2026, as rotas sem token voltaram vazias (HTTP 204).

> **e-SIC | `PENDENTE_VERIFICACAO`:** O tempo médio de resposta de 7 dias do e-SIC de Fortaleza não foi verificado.

**`NOVO-S1A-01` | `AUDITADO`**
> Em 29/12/2026, às 17:40 UTC, a API do Querido Diário respondeu zero edições para Fortaleza (2304400). Na coleta das 18:11 UTC, a mesma consulta falhou com timeout e HTTP 503, sem confirmar nem negar o resultado. Não houve teste de controle com outra cidade.

**`NOVO-S1A-02` | `AUDITADO`** (jurídico: `PENDENTE_REVISAO`)
> Em 29/12/2026, o CKAN de Fortaleza tinha 1 dataset encontrado na busca por GTFS, da ETUFOR, com licença declarada `other-open` e um ZIP de 8.263.085 bytes modificado em 01/04/2026. O conteúdo do arquivo não foi validado.

**`NOVO-S1A-03` | `AUDITADO`**
> Em 29/12/2026, a página de estatísticas da SUPESP recusou o acesso automatizado deste cliente e desta rede: erro de certificado com a lista padrão do Python e HTTP 403 com os certificados do sistema.

**`NOVO-S1A-04` | `AUDITADO`**
> Em 29/12/2026, nenhuma estação de Fortaleza constava nos catálogos da API do INMET. Os ZIPs históricos incluem a A305 Fortaleza, fundada em 18/02/2003, com última leitura encontrada em 30/01/2025. Em 2024, só 2.911 de 8.784 horas têm algum dado; os anos de 2004 a 2023 não foram conferidos.

**`NOVO-S1A-05` | `AUDITADO`**
> A tabela 4714 do IBGE (Censo 2022) informa para Fortaleza 2.428.708 habitantes, 312,353 km² e 7.775,52 hab./km². O GeoJSON de bairros do Fortaleza em Mapas tinha 121 feições em 29/12/2026.

**`NOVO-S1A-06` | `AUDITADO`** (substitui `NOVO-AUD-S1A-02`)
> Em 29/12/2026, o WCS e o GeoNetwork da IDE-SEFIN responderam HTTP 403 a este cliente e a esta rede.

**Fatos do laudo original que faltam em `S1A.md`**

**`NOVO-AUD-S1A-01` | `AUDITADO`** (jurídico: `PENDENTE_REVISAO`)
> Em 29/12/2026, `TRIBUTARIO:itbi_dados` informava 146.001 registros individuais em consulta de contagem sem autenticação.

**`NOVO-AUD-S1A-03` | `PENDENTE_VERIFICACAO`**
> Em 07/01/2025, um comentário no repositório do Querido Diário informou que o Diário Oficial de Fortaleza era publicado com CAPTCHA. A situação atual não foi verificada.

## 6. O que ainda bloqueia

- **Audit Gate:** nada. Os textos da seção 5 podem ir ao ledger.
- **Antes da próxima execução do script:** corrigir N1, para não perder as amostras da Coleta 2, e N3.
- **Legal Gate:** continua pendente. Até lá, não baixar registros de ITBI ou OMI, não usar datasets sem licença e não iniciar coletor do Diário Oficial.

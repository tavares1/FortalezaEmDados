# Laudo de Auditoria: Sprint 1-C (recálculo de fatos)

> **Audit Gate** | 29/12/2026 | Auditor independente, sem participação na construção
> **Objeto:** `reports/002b-recalculo-fatos-contestados.md`, `reports/facts/propostas/S1C.md`, `scripts/sprint1/recalc_facts.py`, `scripts/sprint1/test_recalc_facts.py`, `data/sprint1/recalc/`
> Este laudo não altera o trabalho auditado nem o `FACTS_LOG.md`, e não substitui o Legal Gate.

## 1. Veredito

**Geral: REPROVADO.** Há um bloqueante: o report inventa uma cobrança de cache em Batch que a documentação do Google nega, e a propõe como `AUDITADO`. O defeito fica restrito a `FACT-013` e `NOVO-S1C-02`. Os demais fatos se sustentam.

| Fato | Veredito | Status sugerido no ledger | Motivo |
| :--- | :--- | :--- | :--- |
| `FACT-001` População | **APROVADO** | `AUDITADO` | 2.428.708 (2022) e 2.582.360 (2026) confirmados na API do IBGE. |
| `FACT-004` Grade H3 | **APROVADO_COM_RESSALVA** | `CONTESTADO` | A refutação vale. Faltam corrigir o polígono, o percentual e o grau de certeza da causa. |
| `FACT-006` Déficit verde | **APROVADO_COM_RESSALVA** | `PENDENTE_VERIFICACAO` | A conta está certa. Os 6,7% e o Art. 433 não foram verificados aqui. |
| `FACT-007` Arborização | **APROVADO_COM_RESSALVA** | `CONTESTADO` até reescrever o texto; `AUDITADO` com a redação da seção 5 | 974.085 e a mistura de denominadores confirmados. |
| `FACT-013` FinOps | **REPROVADO** | `CONTESTADO` | Preços e percentuais corretos, mas há tarifa falsa (B1) e conclusão errada sobre a inferência (R1). |
| `NOVO-S1C-01` Área urbanizada | **APROVADO** | `AUDITADO` | 248,86 km² reproduzido com o limite municipal oficial. |
| `NOVO-S1C-02` Cache do Gemini 4 | **REPROVADO** | Não incluir como está | Contém B1. O restante da linha confere. |

## 2. Achados

### Bloqueante

**B1. Cobrança de cache write em Batch não existe na regra anunciada.**
- **Local:** report, seção 5.1, linha Hydrogen/Batch ("1,25x taxa base Batch ($0,9375/1M)"); S1C, `NOVO-S1C-02`.
- **Evidência:** a página oficial de caching, para a qual o próprio aviso de preços aponta, diz: *"Batch jobs are not part of this change and continue to use free implicit caching with no cache-write charges for now."* O valor 0,9375 também não aparece em nenhum arquivo de `data/`.
- **Correção:** remover o valor e registrar que Batch fica fora da mudança de 12/01/2027 por ora. Incluir a página de caching como fonte. Registrar que o cache write pode ser desligado por requisição.

### Relevantes

**R1. "Inferência não reproduzível" está errado.**
- **Local:** report, sumário e seções 5.3 e 5.4; S1C, `FACT-013`.
- **Evidência:** o report já deduz 9.600 tokens em cache por sessão, mas para aí. Supondo os mesmos 9.600 nas duas rotas, com 2.400 tokens de entrada fora do cache e 1.500 de saída por sessão, os dois valores fecham no centavo:
  - Otimizado: 40.000 sessões no Flash-Lite + 10.000 no Hydrogen = **US$ 346,02**.
  - Sem otimização: 50.000 × (12.000 × US$ 2 + 1.500 × US$ 12) / 1 milhão = **US$ 2.100,00**. Essas são as tarifas do Gemini 3.1 Pro Preview (prompts de até 200 mil tokens).
  - Em uma busca de 0 a 12.000 tokens de entrada (passo 100) e 0 a 2.000 de saída (passo 50), foi a única solução para US$ 346,02.
- **Limite:** é reconstrução do auditor, não premissa declarada na referência.
- **Consequência:** os 83,5% misturam cache com troca de modelo. Contra o Hydrogen sem cache (US$ 1.462,50), a economia seria de 76,3%.
- **Correção:** trocar por "premissas não declaradas, mas reconstruíveis por inferência". Manter como não reproduzíveis os totais de US$ 210,80 e US$ 530,73.

**R2. O polígono municipal é do IBGE, mas simplificado, e o ano não foi informado.**
- **Local:** report, seções 2.1 a 2.3; S1C, `FACT-004`.
- **Evidência:** o contorno da API v4 tem 275 vértices; o shapefile oficial de 2022 tem 2.594 e reproduz 312,353 km². A diferença simétrica entre eles é de 0,69 km². O contorno simplificado perde hexágonos de borda na contagem por interseção (seção 3).
- **Ano:** a API v4 devolve o mesmo arquivo com `periodo` 2022, 2024 e 2025. As contagens nos shapefiles oficiais desses três anos também são iguais entre si.
- **Correção:** usar a Malha Municipal em shapefile, declarar o ano e atualizar as contagens. A comparação v3 contra v4 não serve como validação cruzada, pois ambas são simplificadas.

**R3. O percentual de 19,96% depende de tratar a Terra como esfera.**
- **Local:** report, sumário e seção 2.4; S1C, `FACT-004`.
- **Evidência:** `h3.cell_area` usa esfera. No elipsoide GRS80, o mesmo das áreas do report, o hexágono médio na Res 9 mede 0,12580 km², **19,43%** acima da média global. O próprio `fact_004_h3_fortaleza.json` diz "~19,4%", contradizendo o report.
- **Correção:** publicar 19,4% (elipsoide), ou 19,96% com a ressalva "área esférica do H3", e alinhar o JSON.

**R4. A causa do erro da referência é inferência, mas aparece como fato.**
- **Local:** sumário do report e S1C ("Erro decorre de..."). A seção 2.4 rotula corretamente como "Inferido".
- **Evidência:** ver seção 4. A hipótese é muito forte, mas a fonte original está quebrada.
- **Correção:** escrever "muito provavelmente decorre de" nos três lugares.

**R5. As páginas de preço não foram guardadas.**
- **Local:** `sources_manifest.json`, `gemini_pricing` e `bigquery_pricing`.
- **Evidência:** os dois HTMLs têm menos de 5 MB, mas `saved_in_repo` é nulo. O hash muda a cada acesso: na reexecução, minutos depois, ambos já eram outros. Os SHA-256 publicados não podem ser conferidos.
- **Correção:** guardar o HTML ou um extrato textual com hash próprio.

**R6. Os testes não protegem os resultados publicados.**
- **Local:** `test_recalc_facts.py`; `recalc_facts.py`, linhas 358 a 374 e 1159 a 1242.
- **Evidência:** plantei seis erros em cópias do script. **Cinco passaram com 11/11:** município errado, preço fixo alterado para 9,99, filtro urbano invertido, coluna errada no parser do Gemini e categoria SIDRA errada. Só a fórmula de déficit alterada foi detectada.
- A tabela `gemini_structured_comparison` é digitada no código, não extraída da página. Os valores coincidem com a extração, mas nada compara os dois.
- A "validação independente" com Shapely só examina células que o H3 já devolveu, portanto não detecta célula faltante.
- **Correção:** testar os arquivos brutos salvos, comparar tabela fixa com extração e gerar candidatos H3 por outro caminho.

### Menores

| # | Local | Problema | Correção |
| :--- | :--- | :--- | :--- |
| M1 | S1C e report 6.2 | As barras verticais das URLs do IBGE quebram as colunas das tabelas Markdown. | Escapar como `\|` ou usar `%7C`. |
| M2 | Report 4.1 | Mostra 74,8% (2010) ao lado de 59,91% (2022) sem aviso. Segundo a cobertura do lançamento, o IBGE não comparou os dois anos porque a metodologia mudou. | Retirar ou avisar que não são comparáveis. |
| M3 | Report 4.3 | Os 6.950 moradores fora do universo são atribuídos a coletivos, improvisados e setores não selecionados sem fonte. | Rotular como inferência. |
| M4 | Report 5.1 | O teto de 1.500/dia aparece sem dizer que é o padrão, por projeto e só na Developer API. | Completar a descrição. |
| M5 | Manifesto, ZIP | `fetched_at_utc` registra a checagem de cabeçalho, não o download, que veio de cópia em cache. | Registrar as duas datas. |
| M6 | Report 3.3, 2.3 e 4.2 | Linhas de equilíbrio, desvios e percentuais por faixa foram calculados fora do script e não estão em `data/`. São deriváveis. | Gerar pelo script. |
| M7 | Script | Dependências declaradas com `>=`, embora o report cite versões exatas. | Fixar as versões. |
| M8 | `FACTS_LOG.md` (`FACT-007`) e `SQUAD_ARCHITECTURE.md` | Repetem "presença binária", que o SIDRA desmente. | Corrigir na consolidação. |

## 3. Recontagem independente

Candidatos gerados por `grid_disk` e testados com Shapely, sem usar o código auditado. Formato: centro contido / interseção.

| Recorte | Área (km²) | Res 8 | Res 9 | Res 10 |
| :--- | ---: | ---: | ---: | ---: |
| Município, API v4 (a do report) | 312,2178 | 357 / 412 | 2.482 / 2.641 | 17.370 / 17.802 |
| **Município, shapefile oficial 2022** | **312,3528** | **356 / 419** | **2.479 / 2.661** | **17.376 / 17.868** |
| Urbano 2022, cortado pela API v4 | 248,8037 | 283 / 393 | 1.973 / 2.387 | 13.846 / 15.194 |
| **Urbano 2022, cortado pelo shapefile oficial** | **248,8587** | **283 / 393** | **1.972 / 2.388** | **13.846 / 15.199** |

- As contagens do report conferem exatamente para o polígono que ele usou.
- O recorte urbano é oficial: IBGE, Áreas Urbanizadas do Brasil, ano de referência 2022, publicado em agosto de 2026.
- **Déficit (`FACT-006`):** oferta 20,9277 km²; 8,6168 e 8,1041 m²/hab; déficit de 8,2168 km² (2022) e 10,0607 km² (2026). Tudo confere.

## 4. A média global explica a divergência?

**Como hipótese, sim, com evidência muito forte. Como fato observado, não.**

- Dividir 312,353 e 248,86 pela média global resulta em 2.965,40; 2.362,61; 20.757,80; e 16.538,29. Arredondados, são os quatro números da referência.
- Usar a média arredondada (0,1053) ou a área local não reproduz os quatro.
- O tamanho local maior explica quase todo o excesso sobre o centro contido: 19,6% na Res 9 e 19,5% na Res 10 (município oficial), contra 19,43% de diferença de área.
- A explicação não vale para interseção. No urbano Res 9, a referência fica 1% **abaixo** da contagem.
- A refutação não depende da hipótese: os 2.965 hexágonos municipais superam até a contagem por interseção (2.661).

## 5. `FACT-007`: tabela SIDRA 6591

- **Universo:** moradores em domicílios particulares permanentes ocupados, em setores selecionados para a Pesquisa Urbanística do Entorno. Não é a população total.
- **Variável e período:** 9598, Censo 2022, sexo e idade no total.
- **Resultado:** 974.085 é a categoria "Arborização - Sem árvores" em Fortaleza, de 2.421.758 moradores (40,22%).
- **Mistura confirmada:** 59,91% é o indicador 60029, cuja nota define domicílios urbanos. Os 66% são moradores: 114.931.627 de 174.162.485, ou 65,99%. A matéria citada pela referência também fala em brasileiros, não em domicílios.
- **Não consegui abrir** a nota do IBGE (HTTP 403) nem li a matéria do G1. A confirmação vem do SIDRA, do título citado na referência e de resultados de busca.

**Redação sugerida:** "Censo 2022, Entorno: 59,68% dos moradores de Fortaleza no universo da pesquisa vivem em trecho de via com árvore, contra 65,99% no Brasil; 974.085 vivem em trecho sem árvore (SIDRA 6591)."

## 6. `FACT-013`: preços e TCO

Páginas oficiais consultadas em 29/12/2026. Valores em US$ por 1 milhão de tokens, entrada / saída / leitura de cache.

| Item | Hoje | Anunciado | Confere? |
| :--- | :--- | :--- | :---: |
| Gemini 3.8 e 3.6 Flash, Standard | 0,75 / 3,75 / 0,075 | 1,50 / 7,50 / 0,15 em 01/01/2027 | Sim |
| Gemini 3.8 e 3.6 Flash, Batch | 0,375 / 1,875 / 0,0375 | 0,75 / 3,75 / 0,075 em 01/01/2027 | Sim |
| Armazenamento de cache (3.8 e 3.6) | 0,50 por hora | 1,00 por hora em 01/01/2027 | Sim |
| Gemini 4 Hydrogen, Standard | 1,50 / 7,50 / 0,075 | Cache write a 1,875 em 12/01/2027 | Sim |
| Gemini 4 Hydrogen, Batch | 0,75 / 3,75 / 0,0375 | Sem cobrança de cache write por ora | **Não (B1)** |
| Gemini 3.5 Flash-Lite, Standard | 0,30 / 2,50 / 0,03 | Sem mudança anunciada | Sim |
| Gemini 3.5 Flash-Lite, Batch | 0,15 / 1,25 / 0,015 | Sem mudança anunciada | Sim |
| Busca Google (Gemini 3 ou mais novo) | 5.000 grátis/mês, depois US$ 14 por 1.000 | Teto padrão de 1.500/dia por projeto | Sim |
| BigQuery sob demanda, por TiB | Iowa 6,25; São Paulo 11,25 | 1 TiB grátis por mês | Sim |

**Percentuais:** 80% está exato. 44% é arredondamento de 44,44%. 83,5% está certo como conta (83,52%), com a ressalva de R1.

### As 8 premissas dadas como ausentes

| # | Premissa | É necessária para reproduzir o TCO? |
| :---: | :--- | :--- |
| 1 | Tokens de entrada | Sim, mas reconstruível: 12.000 por sessão, 9.600 em cache. |
| 2 | Tokens de saída | Sim, mas reconstruível: 1.500 por sessão. |
| 3 | Acerto e armazenamento de cache | Acerto sim, reconstruível: 80%. Armazenamento só com cache explícito; a referência fala em implícito. |
| 4 | Cache write de 12/01/2027 | **Não.** Serve para atualizar o TCO, não para reproduzi-lo. |
| 5 | Tokens por página de PDF e divisão entre modelos | Sim. Segue ausente. |
| 6 | Volume de Grounding | Só se o TCO o incluir. A referência não o lista entre os volumes modelados. |
| 7 | Infraestrutura do Tier 2 | **Sim, é a principal lacuna** de US$ 210,80 e US$ 530,73. |
| 8 | Composição dos US$ 85 do Tier 1 | Não para esses dois totais; só para os US$ 123,80. |

**Faltou na lista:** o modelo usado na linha de base de US$ 2.100, e os volumes de armazenamento e varredura do MVP.

## 7. Reexecução e integridade

- **Testes:** 11 de 11 passaram em cópia fora do repositório.
- **Script:** reexecutado na cópia. Resultados e arquivos brutos do IBGE idênticos. Só mudaram datas, uma nota do ZIP, e tamanho e hash das duas páginas de preço.
- **Manifesto:** os 11 arquivos brutos salvos conferem em SHA-256, tamanho e data. O hash do ZIP do IBGE também foi reproduzido em novo download.
- **Dado pessoal:** a busca por e-mail, CPF e nome do usuário não achou nada nos arquivos auditados. Os dados são agregados.

## 8. Não verificado

- Redação do Art. 433 da LC nº 270/2019 e origem dos 6,7% (fora do escopo da S1-C).
- Conteúdo exato das páginas de preço no instante da coleta original (R5).
- Composição dos totais de US$ 210,80 e US$ 530,73.

## 9. Condições para nova submissão

1. Corrigir B1 no report e em S1C.
2. Corrigir R1 a R4 no texto e atualizar as contagens de `FACT-004`.
3. Guardar a evidência de preço (R5).
4. Reforçar os testes (R6), o que pode virar tarefa da próxima sprint se o PO aceitar.

Os scripts de verificação ficaram fora do repositório, em `%TEMP%\audit_s1c\verif`.

**Fontes externas:** [preços Gemini](https://ai.google.dev/gemini-api/docs/pricing), [caching Gemini](https://ai.google.dev/gemini-api/docs/caching), [preços BigQuery](https://cloud.google.com/bigquery/pricing?hl=en), [malhas municipais IBGE](https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_municipais/), [metadados SIDRA 6591](https://servicodados.ibge.gov.br/api/v3/agregados/6591/metadados), [Agência IBGE, só via busca](https://agenciadenoticias.ibge.gov.br/agencia-noticias/2012-agencia-de-noticias/noticias/43166-censo-2022-dois-em-cada-tres-bras).

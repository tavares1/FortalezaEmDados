# Laudo de Auditoria: Sprint 1-C, rodada 2

> **Audit Gate** | 29/12/2026 | Auditor independente, o mesmo da rodada 1
> **Objeto:** reenvio da S1-C após [AUDIT_S1C.md](AUDIT_S1C.md) (laudo original preservado)
> Este laudo não altera o trabalho auditado nem o `FACTS_LOG.md`, e não substitui o Legal Gate.

## 1. Veredito

**Geral: APROVADO_COM_RESSALVA. Nada bloqueia no Audit Gate.**

O bloqueante B1 foi corrigido e os números publicados conferem. A ressalva principal é que os testes ainda deixam passar parte dos erros, e o report afirma proteção maior do que a real.

| Fato | Veredito | Status sugerido |
| :--- | :--- | :--- |
| `FACT-001` População | **APROVADO** | `AUDITADO` |
| `FACT-004` Grade H3 | **APROVADO** | `AUDITADO`, com o texto da seção 6 |
| `FACT-006` Déficit verde | **APROVADO_COM_RESSALVA** | `PENDENTE_VERIFICACAO` |
| `FACT-007` Arborização | **APROVADO** | `AUDITADO`, com o texto da seção 6 |
| `FACT-013` Preços e percentuais | **APROVADO_COM_RESSALVA** | `AUDITADO`, separado do TCO |
| `FACT-013` TCO | **APROVADO_COM_RESSALVA** | `CONTESTADO`, em linha própria |
| `NOVO-S1C-01` Área urbanizada | **APROVADO** | `AUDITADO` |
| `NOVO-S1C-02` Cache do Gemini 4 | **APROVADO** | `AUDITADO` |

## 2. Situação dos achados da rodada 1

| Achado | Situação | Verificação |
| :--- | :--- | :--- |
| B1 Cache write em Batch | **Corrigido** | O valor 0,9375 sumiu do report, de S1C e dos JSON. A isenção é citada literalmente. |
| R1 Inferência reconstruível | **Corrigido** | Rotulada como inferência no sumário, na seção 5.3, em S1C e no JSON (`INFERENCIA_RECONSTRUIDA`). |
| R2 Polígono municipal | **Corrigido** | Usa o shapefile de 2022, com 2.594 vértices e 312,3528 km². Contagens iguais às minhas. |
| R3 19,96% ou 19,43% | **Corrigido** | Os dois valores aparecem com a base de cálculo. O JSON foi alinhado. |
| R4 Causa como hipótese | **Corrigido** | "Muito provavelmente decorre" nos três lugares. |
| R5 Evidência de preço | **Corrigido** | Três extratos salvos, com hash conferido e conteúdo fiel à página. |
| R6 Testes | **Parcial** | Ver seções 3 e 4. |
| M1 a M7 | **Corrigidos** | Tabelas íntegras, aviso sobre 2010, inferência dos 6.950 rotulada, teto por projeto, duas datas no ZIP, tabelas geradas pelo script e versões fixas. |
| M8 "Presença binária" | **Aberto, fora do construtor** | Corrigir `FACTS_LOG.md` e `SQUAD_ARCHITECTURE.md` na consolidação. |

## 3. Erros plantados

Cada erro foi plantado sozinho, em cópia fora do repositório. Sem erro plantado, a suíte dá 16 de 16.

### Os seis da rodada 1

| Erro | Detectado? |
| :--- | :---: |
| Município errado | Sim |
| Preço fixo 9,99 (3.8 Flash) | Sim |
| Filtro urbano invertido | Sim |
| Coluna errada no parser do Gemini | Sim |
| Fórmula de déficit alterada | Sim |
| Categoria SIDRA errada no mapa de rótulos (versão do construtor) | Sim |
| Categoria SIDRA errada na URL (a que plantei na rodada 1) | **Não, 16 de 16** |

Meu laudo dizia só "categoria SIDRA errada", sem citar a URL. A interpretação do construtor é razoável, mas o caso original segue sem teste. Pela leitura do código, ele interromperia a execução do script, em vez de gerar número errado.

### Erros novos

| Onde | Erro | Detectado? |
| :--- | :--- | :---: |
| Script | Interseção trocada por centro contido | Sim |
| Script | Saída do 3.8 Flash em 2027 lendo o preço de hoje | Sim |
| Script | Ano errado na leitura do SIDRA | Sim |
| Script | Entrada do 3.6 Flash fixada em 9,99 | **Não** |
| Script | Saída do Hydrogen Batch lendo a tarifa Standard | **Não** |
| Script | Teto de 1.500/dia trocado por 15.000 | **Não** |
| Dados | População de 2026 adulterada | Sim |
| Dados | Extrato de preço adulterado | Sim |
| Dados | Contagem H3 Res 9 trocada de 2.479 para 2.497 | **Não** |
| Dados | Déficit de 2022 trocado de 8,2168 para 9,2168 | **Não** |
| Dados | 974.085 trocado por 794.085 no JSON de `FACT-007` | **Não** |

**Resultado:** 5 dos 11 erros novos foram detectados.

## 4. Achados desta rodada

### Relevante, não bloqueante

**R2-1. A proteção dos testes é menor do que o report afirma.**
- **Local:** report, seções 6.1 e 6.2 ("igualdade estrita entre extração oficial e tabela estruturada"; "a suíte reforçada protege os resultados publicados"); `test_recalc_facts.py`.
- **Evidência:** seis erros novos passaram. A tabela de preços é conferida em poucos campos, e os JSON de `FACT-004`, `FACT-006` e `FACT-007` não têm os valores principais verificados.
- **Efeito:** nenhum número publicado está errado por isso. O risco é de regressão futura.
- **Correção:** comparar todos os campos da tabela com a extração, recalcular os JSON a partir dos arquivos brutos e testar as URLs. Até lá, moderar as duas frases. Pode ir para a próxima sprint.

### Menores

| # | Local | Problema | Correção |
| :--- | :--- | :--- | :--- |
| R2-2 | Report 5.4 e `fact_013_finops_precos.json` | Fala em "modelo de 2026", mas a referência diz que projeta "as tarifas permanentes de 2027". | Trocar por "modelo original da referência". |
| R2-3 | Report 5.3 | Não diz que a reconstrução supõe os mesmos 9.600 tokens em cache nas duas rotas. | Declarar a suposição. |
| R2-4 | Script, `grounding_tools` e variação do 3.6 Flash | Cotas de Grounding e os 100% ainda são digitados no código. Os valores estão certos. | Extrair da página ou calcular. |

## 5. Conferências

- **Reexecução:** rodei o script corrigido fora do repositório. Resultados, recortes, arquivos do IBGE e os três extratos saíram idênticos. Só mudaram datas, além de tamanho e hash dos HTMLs dinâmicos.
- **Contagens antigas:** nenhuma sobrou no report nem em S1C.
- **Consistência:** o resumo e os cinco JSON por fato são iguais entre si. As contagens batem no report, em S1C e no JSON.
- **Hashes:** todos os arquivos e extratos salvos conferem com o manifesto. Nenhum hash citado está órfão.
- **Extratos de preço:** comparei cada campo do Gemini com a página que baixei na rodada 1. Todos constam nela, e o extrato de caching é literal. O do BigQuery saiu idêntico na reexecução, com os preços que eu já havia conferido.
- **Reconstrução dos US$ 2.100,00 e US$ 346,02:** com os modelos supostos e o mesmo cache nas duas rotas, os dois valores definem uma única solução: 2.400 tokens fora do cache e 1.500 de saída. Continua sendo inferência.
- **Dado pessoal:** nenhum encontrado.

## 6. Texto sugerido para o ledger

O status jurídico não é tratado aqui.

**`FACT-001`** | `AUDITADO`
> População de Fortaleza: **2.428.708 hab.** (Censo 2022, SIDRA 4714) e estimativa de **2.582.360 hab.** (2026, SIDRA 6579).

**`FACT-004`** | `AUDITADO`
> Malha Uber H3 em Fortaleza (h3 4.5.1; Malha Municipal IBGE 2022; Áreas Urbanizadas IBGE 2022), por centro contido: **Res 8** = 356 no município / 283 na área urbanizada; **Res 9** = 2.479 / 1.972; **Res 10** = 17.376 / 13.846. Por interseção: 419 / 393; 2.661 / 2.388; 17.868 / 15.199. Os valores da referência (2.965 / 2.363 e 20.758 / 16.538) foram refutados; muito provavelmente resultam de dividir a área pela média global do hexágono.

**`FACT-006`** | `PENDENTE_VERIFICACAO`
> Se as áreas verdes protegidas forem **6,7%** do município (20,93 km²) e a meta for **12 m²/hab**, o índice é de **8,62 m²/hab** (2022) e **8,10 m²/hab** (2026), com déficit de **8,22 km²** (2022) e **10,06 km²** (2026). Aritmética auditada; pendentes a fonte primária dos 6,7% e a redação do Art. 433 da LC nº 270/2019.

**`FACT-007`** | `AUDITADO`
> Censo 2022, Entorno: **59,68%** dos moradores de Fortaleza no universo da pesquisa vivem em trecho de via com árvore, contra **65,99%** no Brasil; **974.085** vivem em trecho sem árvore (SIDRA 6591). O índice de 59,91% refere-se a domicílios e não deve ser comparado com a média de moradores. A pesquisa informa faixas de quantidade de árvores, sem porte nem espécie.

**`FACT-013`** | `AUDITADO`
> Preços oficiais em 29/12/2026: Gemini 3.8 e 3.6 Flash Standard custam US$ 0,75 / 3,75 por 1 milhão de tokens (entrada / saída) e passam a **US$ 1,50 / 7,50 em 01/01/2027**. BigQuery sob demanda: **US$ 11,25/TiB** em `southamerica-east1` e **US$ 6,25/TiB** em `us-central1` (80% mais caro em São Paulo; 44,44% de economia em Iowa), com 1 TiB grátis por mês.

**`FACT-015`** (nova linha, TCO separado de `FACT-013`; o número é sugestão) | `CONTESTADO`
> TCO estimado na referência: US$ 210,80/mês (MVP) e US$ 530,73/mês (escala). **Não reproduzível**: faltam a infraestrutura do Tier 2, os volumes do MVP e os parâmetros de PDF. A queda da inferência de US$ 2.100,00 para US$ 346,02 (83,5%) é reconstruível **apenas por inferência**, com premissas não declaradas, e mistura cache com troca de modelo.

**`NOVO-S1C-01`** | `AUDITADO`
> Área urbanizada de Fortaleza: **248,86 km²** (IBGE, Áreas Urbanizadas do Brasil 2022), reproduzida por recorte vetorial com a Malha Municipal 2022 (248,8587 km²).

**`NOVO-S1C-02`** | `AUDITADO`
> A partir de **12/01/2027**, gravar cache nos modelos Gemini 4 custará **1,25x** a tarifa de entrada (US$ 1,875 por 1 milhão de tokens no Hydrogen Standard), com opção de desligar por requisição. A **Batch API fica fora da mudança por ora**. A busca Google na Gemini Developer API tem teto padrão de **1.500 requisições/dia por projeto**.

## 7. O que falta

- **No Audit Gate:** nada bloqueia. R2-1 a R2-4 podem ser tratados depois.
- **Fora dele:** Legal Gate; Art. 433 e origem dos 6,7%, para `FACT-006`; M8 na consolidação do ledger.

Os scripts e as cópias de verificação ficaram fora do repositório, em `%TEMP%\audit_s1c\r2` e `%TEMP%\audit_s1c\r2run`.

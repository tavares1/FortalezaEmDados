# Sprint 4, gasto: o que fica pronto antes da chuva?

> **RASCUNHO.** Corrigido depois da auditoria. Falta nova conferência e revisão jurídica. Consultas em 29/12/2026. Valores sem inflação corrigida.

**Em uma frase:** a maior parte das obras de drenagem iniciadas em 2026 só termina depois da chuva de 2027, mas em 2024 uma obra no Ancuri chegou antes da chuva, segundo a imprensa. Há coisas simples que cabem até fevereiro.

## 1. As obras

**S4-GASTO-01.** Das 10 obras com drenagem iniciadas em 2026 no [cadastro do Tribunal de Contas](https://api-dados-abertos.tce.ce.gov.br/sim/obras_municipais_servicos_engenharia?codigo_municipio=057&exercicio_orcamento=202600&data_inicio=20100101&data_fim=20261231), só uma tem fim previsto antes de fevereiro. É a de menor valor: R$ 439 mil, no entorno de um conjunto habitacional.

- Duas terminam durante a chuva, em março e abril.
- Sete terminam depois, entre setembro de 2027 e agosto de 2028. Somam R$ 213,5 milhões dos R$ 217,9 milhões. Inclui asfalto e urbanização.
- **Não é novidade:** em 2023, 2 de 12 obras com drenagem acabariam antes da chuva seguinte. Das 10 de 2026, 9 têm prazo de um ano ou mais.
- **Regra:** entra toda obra municipal cuja descrição contém "drenagem". Chuva: fevereiro a maio. O cadastro não traz obra com drenagem em 2025.
- Datas e valor das 10 estão em [`obras.csv`](../../data/sprint4/gasto/obras.csv).

**Não permite dizer** que há atraso ou que nada funciona antes do fim.

## 2. Obras entregues

**S4-GASTO-03. Uma obra que chegou antes da chuva, segundo a imprensa.** No Ancuri, 18 ruas com drenagem foram entregues em 13 de janeiro de 2024, 19 dias antes da chuva, segundo o [Portal IN](https://www.portalin.com.br/in-connection/sarto-entrega-obras-de-urbanizacao-no-bairro-ancuri/). O fim previsto era 29 dias antes da entrega. É uma notícia só.

**S4-GASTO-02.** O reservatório da Avenida Heráclito Graça foi [entregue em abril de 2025](https://diariodonordeste.verdesmares.com.br/ceara/avenida-heraclito-graca-e-liberada-para-transito-apos-obras-de-drenagem-e-requalificacao-1.3645547), 231 dias depois do fim previsto e já perto do fim da chuva daquele ano, segundo o Diário do Nordeste. Ficou pronto para a chuva de 2026, mas atende só [chuva pequena e média](https://mais.opovo.com.br/reportagens-especiais/pajeu-redivivo/2026/03/18/pajeu-e-alagamentos-na-heraclito-graca-o-que-mudou.html), segundo a Prefeitura. Em maio de 2026, segundo O POVO, [um buraco se abriu na via](https://mais.opovo.com.br/jornal/cidades/2026/05/19/buraco-se-abre-na-heraclito-graca-durante-chuvas-do-fim-de-semana-em-fortaleza.html) e a galeria passou por reparo. Não achamos medição de alagamento nesses lugares.

No Conjunto Palmeiras, [90% da nova drenagem](https://ointrigante.com.br/prefeito-sarto-entrega-1a-etapa-do-proinfra-no-palmeiras-com-urbanizacao-de-sete-ruas-e-nova-areninha/) estava pronta em julho de 2024, quando 7 ruas foram entregues, segundo O Intrigante.

Das outras 10 obras com drenagem de 2023 e 2024, não achamos confirmação de entrega. Isso não prova que faltam.

## 3. As promessas (só contexto)

**S4-GASTO-04.** De 8 promessas que escolhemos acompanhar, 2 foram cumpridas no último prazo anunciado, uma delas depois de atraso: a Heráclito Graça tinha previsão inicial de 10 meses. Outras 4 estão em andamento, e de 2 não achamos a situação. Não é nota da gestão. Prazos e fontes estão em [`promessas.csv`](../../data/sprint4/gasto/promessas.csv).

**Conflito nos canais:** o [registro da Prefeitura](https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/recursos-hidricos) mostra 94 de 163 com limpeza concluída em 2026. Em novembro, o [GCMais](https://gcmais.com.br/noticias/2026/11/04/fortaleza-retira-58-mil-toneladas-de-lixo-de-canais-e-lagoas-em-2026) falou em 138 alcançados. O registro pode estar atrasado.

## 4. O dinheiro

Não dá para comparar o gasto com drenagem entre os anos: a ação que tinha esse nome até 2025 não existe em 2026.

## 5. O que deu certo em outros lugares

| Medida | Resultado | Tipo de estudo |
| :--- | :--- | :--- |
| **S4-GASTO-05.** Simples: concreto no fundo e uma tela na saída de 52 bueiros, em [Salvador](https://doi.org/10.1186/s13071-017-2266-6) | Com água parada: de 92,3% para 9,6% | Antes e depois, sem comparação; bairro de renda alta |
| **S4-GASTO-06.** Plano de calor em [Ahmedabad](https://doi.org/10.1155/2018/7973519), Índia | 1.190 mortes a menos por ano; margem de 162 a 2.218 | Antes e depois. Sem o ano de 2010, deixa de ser estatisticamente significativo |
| Plano de calor em [Montreal](https://doi.org/10.1289/ehp203) | 2,52 mortes a menos por dia quente; a margem inclui zero | Compara dias quentes e comuns, antes e depois |

O estudo dos bueiros não mediu dengue nem alagamento. Os números de fora não valem para Fortaleza.

## 6. O que dá para fazer até fevereiro

| Ação | Quem poderia fazer | Lacuna |
| :--- | :--- | :--- |
| Limpar primeiro os canais sem conclusão no registro | Defesa Civil e regionais | 69 de 163 canais sem conclusão; o GCMais fala em 138 alcançados |
| Dizer, por obra, que trecho já escoa e que proteção provisória haverá | Infraestrutura | 9 de 10 obras |
| Publicar os planos das secretarias | Defesa Civil | Planos não encontrados |
| Levar água e sombra à rua antes do nível máximo | Defesa Civil, Direitos Humanos e Saúde | Frente social |
| Listar salas sem ar e sem ventilador antes das aulas | Educação | Frente calor |

## O que contraria a frase central

O Ancuri ficou pronto antes da chuva, segundo a imprensa, e uma obra pequena de 2026 também deve ficar. São poucos exemplos.

## Como foi feito

`coletar.py` guarda 27 fontes, com data e código de conferência. `construir.py` calcula tudo. `testar.py` refaz as contas e confere os números das fichas e deste texto: 178 de 178 testes passaram, e 25 de 25 erros plantados foram pegos.

**Limites:** o cadastro tem só 6 obras municipais em 2025, sinal de possível falha. Não achamos o texto oficial do Decreto 16.752. A licença dos dados do Tribunal de Contas não foi localizada.

## O que mudou depois da auditoria

- **Heráclito Graça:** saiu a folga antes da chuva; entraram o atraso e o buraco de maio de 2026.
- **Ancuri:** virou o exemplo de obra entregue antes da chuva, no lugar do Palmeiras.
- **Obras, promessas, Salvador e Ahmedabad:** ganharam o contexto e os limites pedidos; a tabela de obras ficou menor.
- **Discordância parcial:** o laudo diz que quase todas têm prazo de um ano ou mais. Vale para 9 de 10 em 2026, mas só para 5 de 12 em 2023.
- **Testes:** agora conferem as frases das fichas e do report.

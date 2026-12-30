# Report #006: onde a cidade esquenta mais

> **RASCUNHO.** Auditado por agentes de IA; falta a revisão jurídica. Não cite como fato confirmado.
> **Frente:** S3-C. **Dados:** satélites Landsat 8 e 9 (USGS), 2013 a 2026, coletados em 29/12/2026. **Propostas de fato:** [S3C.md](facts/propostas/S3C.md). **Versão:** ajustes finais após a [rodada 2 da auditoria](auditoria/AUDIT_S3C_R2.md).

## Em resumo

**Atenção:** aqui se mede a temperatura do chão, dos telhados e das copas das árvores, vista de cima, por volta das 9h45 da manhã. É a temperatura do chão e dos telhados, não do ar. Também não é o calor que a pessoa sente, e nada aqui fala da noite.

1. **Onde o chão e os telhados ficam mais quentes?** Em quase toda a cidade construída, e de modo parecido. O que se destaca são os lugares frescos: Parque do Cocó, manguezais, lagoas e matas. A pista do aeroporto e trechos de duna também estão entre os mais quentes. O ponto mais quente do mapa tem valor em dúvida.
2. **Lugares com mais árvores são mais frescos?** Sim, de manhã. Onde as árvores cobrem metade da área ou mais, a superfície é cerca de 5 °C mais fria do que onde quase não há árvore. Na cidade construída com alguma árvore, a diferença é de cerca de 1,4 °C. Isso compara lugares diferentes e não diz quanto uma rua mudaria com árvores novas.
3. **O que mais acompanha essas diferenças?** Árvores e água, quando se olha a cidade inteira. Dentro da cidade já construída, isso explica só uma parte pequena. O resto pode vir de telhado, cor e sombra dos prédios, que não medimos.
4. **O calor de 2026 aparece no satélite?** Não dá para dizer. Só cinco imagens de 2026 servem, a última de 23 de setembro. De outubro a dezembro, as nuvens não deixaram nenhuma imagem boa. Os dados não mostram 2026 nem mais quente nem mais frio.
5. **Este mapa mostra onde as pessoas passam mais calor?** Não. Chão quente e calor sentido são coisas diferentes. Para escolher onde agir primeiro, é preciso juntar quem mora ali, como é a casa, o ar e a umidade.

## O mapa

O mapa fica em `data/sprint3/c_superficie/mapa_lst_h3_r9.png`. Ele não está no repositório público, porque há licenças em análise. Veja como gerar em [Arquivos e como refazer](#arquivos-e-como-refazer).

Use o mapa em cor. Em preto e branco, só a faixa mais quente se reconhece, pelo ponto preto. As outras faixas quentes se confundem com as frias.

## O que contraria a hipótese da sprint

- **2026 não aparece mais quente nem mais frio.** Faltam imagens para concluir.
- **A distância do mar quase não acompanha a temperatura da superfície de manhã.** O intervalo inclui zero. Isso não quer dizer que a brisa não refresque o ar.
- **Falta de prédio não é sinônimo de frescor.** Lugares com muito solo exposto ficam 0,4 °C acima da mediana da cidade.
- **"Construção pesa pouco" seria uma leitura errada.** O número da construção depende da comparação: é pequeno contra capim, arbusto e solo exposto, e grande contra árvores.

## O que foi feito

| Tipo | O que é |
| :--- | :--- |
| **Observado** | Radiação medida pelo satélite; máscara de nuvem do USGS |
| **Calculado** | Temperatura de superfície (produto do USGS), diferença por hexágono, associações entre lugares |
| **Inferido** | Que sombra e umidade da vegetação ajudam a explicar o frescor. Este estudo não testa isso |

1. **Cenas.** Lemos as 413 passagens da órbita 217, que cobre a cidade inteira, entre 9h45 e 9h49. A órbita vizinha (216) pega só uma ponta do município e ficou fora.
2. **Escala oficial.** Temperatura em kelvin = valor × 0,00341802 + 149,0. Conferido no metadado do USGS.
3. **Nuvens.** Saíram os pixels marcados como nuvem, borda de nuvem, cirrus ou sombra, e os de incerteza (ST_QA) acima de 6 K. Uma cena só vale com metade ou mais do município visível. **Continuam dentro** os pixels de água e os de nuvem com confiança média. A tabela de estabilidade mostra o que muda sem eles.
4. **Cenas recusadas.** Cinco cenas passavam nesse corte, mas tinham nuvem não detectada: 21/02/2018, 10/04/2018, 26/01/2020, 02/07/2022 e 05/04/2025. Só a de 02/07/2022 é de julho a dezembro. A regra (5% mais frios da cidade abaixo de 22 °C) foi criada **depois** de ver as cenas. A separação é clara: as recusadas vão até 8,5 °C e a mais fria das mantidas tem 27,5 °C.
5. **Época.** O mapa usa **65 cenas de julho a dezembro**, quando chove menos e há mais cenas.
6. **Comparação na mesma cena.** Cada hexágono é comparado com a mediana da cidade na mesma cena. Assim, um dia mais quente não distorce o mapa. A mediana usa todos os pixels válidos do município, inclusive 1,36% que caem em hexágonos de borda fora da grade.
7. **Grade.** 2.479 hexágonos H3 de resolução 9, com centro dentro do município (`FACT-004`).

### Quantas cenas servem

Das 413 passagens, sobraram **88 cenas válidas** (21%). Em 2014 e 2015, só uma cena de cada ano entra no mapa.

| Ano | jan | fev | mar | abr | mai | jun | jul | ago | set | out | nov | dez | Válidas | Passagens |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2013 | · | · | · | · | · | · | 1 | 1 | 1 | · | · | 1 | 4 | 16 |
| 2014 | · | 1 | · | · | · | 2 | 1 | · | · | · | · | · | 4 | 23 |
| 2015 | · | · | · | · | · | · | · | 1 | · | · | · | · | 1 | 23 |
| 2016 | · | · | 1 | 1 | · | · | 1 | 1 | 2 | · | · | · | 6 | 22 |
| 2017 | · | · | · | · | · | 1 | 1 | 2 | 2 | · | · | · | 6 | 23 |
| 2018 | 1 | · | · | · | · | 2 | · | · | 2 | · | 1 | · | 6 | 23 |
| 2019 | · | · | · | 1 | · | · | 1 | · | · | 2 | · | · | 4 | 23 |
| 2020 | 1 | · | · | · | 1 | 1 | · | 1 | 1 | · | · | · | 5 | 23 |
| 2021 | · | · | · | · | · | 1 | 1 | 1 | 2 | 1 | · | · | 6 | 23 |
| 2022 | · | · | · | · | · | · | 2 | 2 | 1 | 2 | 1 | · | 8 | 41 |
| 2023 | · | 1 | 1 | 2 | · | 1 | 2 | 3 | 1 | 3 | 1 | · | 15 | 44 |
| 2024 | · | · | · | · | · | 1 | 2 | 2 | 2 | · | 1 | · | 8 | 44 |
| 2025 | · | 1 | · | · | · | · | · | 2 | 4 | 1 | · | · | 8 | 43 |
| 2026 | · | · | · | · | 1 | 1 | 1 | 2 | 2 | · | · | · | 7 | 42 |
| **Total** | 2 | 3 | 2 | 4 | 2 | 10 | 13 | 18 | 20 | 9 | 4 | 1 | **88** | **413** |

Cada hexágono tem de 9 a 65 observações, com mediana de 51. Nenhum ficou abaixo do mínimo de 5.

### O mapa é estável?

Cada linha refaz o mapa com outra regra e compara com o principal. A exigência de ver metade da cidade é reaplicada em cada regra.

| Mudança no método | Cenas | Correlação | Diferença típica | Maior diferença | Hexágonos que mudam de faixa |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Limite de incerteza em 5 K | 47 | 0,996 | 0,08 °C | 3,53 °C | 318 |
| Sem limite de incerteza | 88 | 0,998 | 0,09 °C | 1,47 °C | 297 |
| Sem pixels de água | 65 | 0,989 | 0,03 °C | 6,09 °C | 129 |
| Sem água e sem nuvem de confiança média | 65 | 0,988 | 0,03 °C | 6,41 °C | 139 |
| Só cenas com 70% da cidade visível | 40 | 0,997 | 0,04 °C | 3,62 °C | 210 |
| Só 2013 a 2019 | 21 | 0,972 | 0,21 °C | 7,35 °C | 682 |
| Só 2020 a 2026 | 44 | 0,996 | 0,07 °C | 3,62 °C | 265 |
| Só até 2023 | 46 | 0,993 | 0,07 °C | 4,71 °C | 271 |
| Só desde 2024 | 19 | 0,988 | 0,14 °C | 4,46 °C | 516 |

O desenho geral se mantém. No detalhe, muda: com 5 K, 318 de 2.469 hexágonos trocam de cor.

**Mudança de regra durante o trabalho.** O primeiro limite de incerteza era 5 K. Passamos para 6 K **depois** de ver dados parciais. Com 5 K, sobram 47 cenas em vez de 65, e 10 hexágonos ficam com menos de 5 observações, 9 deles a até 1 km do mar. O limite de 6 K não é uma fronteira natural: o desvio para o frio já cresce aos poucos entre 5 e 6 K e fica bem maior acima disso.

## Lugares com e sem árvores

A referência é sempre a mesma: água abaixo de 5%, árvores abaixo de 5% e construção em 80% ou mais. São 687 hexágonos, com 40,2 °C de superfície típica. "Árvores" soma as classes árvore e manguezal do WorldCover. Entre parênteses, o intervalo de 95%, sorteando blocos de 5 km.

| Grupo | Filtros | Hexágonos | Diferença para a referência |
| :--- | :--- | ---: | ---: |
| Árvores em metade da área ou mais | água < 5%, árvores ≥ 50% | 250 | -5,3 °C (-5,9 a -4,4) |
| O mesmo, sem manguezal | água < 5%, árvores ≥ 50%, manguezal < 5% | 168 | -4,5 °C (-4,8 a -4,0) |
| Cidade construída com 20% a 50% de árvores | água < 5%, árvores 20% a 50%, construção ≥ 40% | 317 | -1,4 °C (-1,7 a -1,2) |
| O mesmo, sem piso de construção | água < 5%, árvores 20% a 50% | 524 | -1,8 °C (-2,0 a -1,5) |
| O mesmo, com mais construção | água < 5%, árvores 20% a 50%, construção ≥ 60% | 127 | -1,2 °C (-1,4 a -0,9) |
| Árvores em 40% ou mais | água < 5%, árvores ≥ 40% | 367 | -4,2 °C (-4,9 a -3,4) |
| Árvores em 70% ou mais | água < 5%, árvores ≥ 70% | 132 | -6,9 °C (-7,7 a -5,5) |
| Metade ou mais, só cenas de 2013 a 2019 | água < 5%, árvores ≥ 50% | 250 | -4,7 °C (-5,7 a -4,1) |
| Metade ou mais, só cenas de 2020 a 2026 | água < 5%, árvores ≥ 50% | 250 | -5,4 °C (-6,2 a -4,4) |
| Metade ou mais, sem pixels de água | água < 5%, árvores ≥ 50% | 250 | -5,3 °C (-5,9 a -4,4) |

- **O tamanho depende do corte.** O sinal é o mesmo em todos, mas o valor vai de -4,2 °C a -6,9 °C conforme o mínimo de árvores.
- **São lugares diferentes, não um antes e depois.** Os arborizados são, em geral, parques, matas e margens de rio. O número **não** é o efeito de plantar árvores em uma rua.
- **"Sem manguezal" é aproximado.** Na validação oficial do WorldCover para a América do Sul, a classe manguezal acerta só 21,9% (± 18,6%) do manguezal que existe. Parte dele deve estar marcada como árvore comum.
- **Árvores pequenas e isoladas somem** em uma imagem de 10 m.
- **A cobertura é de 2021 e as cenas vão de 2013 a 2026.** A diferença é menor nas cenas antigas do que nas recentes. Parte disso pode vir de lugares que mudaram.

## O que acompanha as diferenças entre lugares

Regressão linear com cobertura do solo (WorldCover 2021), distância do mar e altitude. Nenhuma dessas camadas vem do Landsat. **Os números são associações entre lugares. Não são efeito nem previsão do que plantar ou construir causaria.**

Como ler: hexágonos com +10 pontos percentuais de árvores, e 10 a menos da categoria de referência, tendem a ser 0,68 °C mais frios.

| O que difere entre os lugares | Principal. Referência: capim, arbusto, lavoura, área úmida e solo exposto | Solo exposto separado. Referência: capim, arbusto, lavoura e área úmida | Referência: árvores |
| :--- | ---: | ---: | ---: |
| Árvore, +10 pontos | -0,68 °C (-0,78 a -0,55) | -0,65 °C (-0,78 a -0,51) | referência |
| Construção, +10 pontos | +0,07 °C (+0,01 a +0,14) | +0,10 °C (+0,02 a +0,17) | +0,74 °C (+0,66 a +0,81) |
| Água, +10 pontos | -0,99 °C (-1,10 a -0,89) | -0,97 °C (-1,07 a -0,86) | -0,32 °C (-0,46 a -0,17) |
| Solo exposto, +10 pontos | referência | +0,17 °C (+0,04 a +0,40) | +0,82 °C (+0,73 a +0,95) |
| Capim e arbusto, +10 pontos | referência | referência | +0,65 °C (+0,51 a +0,78) |
| Distância do mar, +1 km | +0,04 °C (-0,01 a +0,08) | +0,05 °C (0,00 a +0,09) | +0,05 °C (0,00 a +0,09) |
| Altitude, +10 m | +0,12 °C (-0,04 a +0,32) | +0,12 °C (-0,04 a +0,30) | +0,12 °C (-0,04 a +0,30) |

- **Construção e árvore andam juntas, em sentidos opostos** (correlação de -0,70). Não dá para separar bem uma da outra. Por isso, não comparamos qual "pesa mais".
- **Construção contra capim, arbusto e solo exposto:** o intervalo começa quase em zero e chega a incluí-lo quando os blocos mudam de posição. Trate como diferença muito pequena.
- **Mar e altitude:** os intervalos do modelo principal incluem zero. Trate como não distinguíveis de zero.

| Modelo | Hexágonos | Variação explicada em blocos não vistos |
| :--- | ---: | ---: |
| Modelo principal, cidade inteira | 2479 | 80% |
| Só árvore e água | 2479 | 78% |
| Só árvore | 2479 | 58% |
| Só construção | 2479 | 51% |
| Só cidade construída, blocos de 5 km | 1643 | 22% |
| Só cidade construída, blocos de 3 km | 1643 | 28% |

- **Dentro da cidade construída, o modelo explica pouco:** cerca de 28% com blocos de 3 km e 22% com blocos de 5 km, a conta mais exigente entre as testadas aqui. Com blocos de 5 km em outras posições, vai de 22% a 27%. O bom resultado geral vem do contraste entre parques, lagoas e área urbana.
- **Vizinhos se parecem.** Por isso, intervalos e testes usam blocos de 5 km. A semelhança dos erros entre vizinhos só zera perto dessa distância.
- **Sobra padrão no espaço.** Moran do resíduo: 0,41 entre vizinhos diretos. O modelo não tem tudo o que importa: faltam material e cor do telhado e sombra de prédios.

### A temperatura do satélite depende da emissividade

Emissividade é o quanto uma superfície emite de calor. O USGS precisa supor esse valor para calcular a temperatura. Ele parte de um mapa mundial de cerca de 100 m, o ASTER GED, e ajusta a parte com vegetação pelo índice de vegetação (NDVI) da própria cena. Logo, a vegetação já entra na conta da temperatura.

**Quanto isso pesa?** Refizemos a temperatura de 3 cenas (26/08/2016, 09/09/2021 e 28/09/2025) com a mesma emissividade, 0,97, em toda a cidade:

| Conta | Hexágonos | Diferença para a referência |
| :--- | ---: | ---: |
| Metade ou mais, 3 cenas, emissividade oficial | 250 | -4,6 °C (-6,0 a -3,4) |
| Metade ou mais, 3 cenas, emissividade única | 250 | -4,1 °C (-5,4 a -2,9) |

A diferença entre lugares com e sem árvores encolhe cerca de 0,5 °C, perto de um décimo. Em cada cena, sozinha, encolhe de 0,5 a 0,7 °C. O resto permanece. São só 3 cenas, então é uma ordem de grandeza.

Também testamos +0,1 de NDVI, com três origens:

| Origem do NDVI | Diferença associada |
| :--- | ---: |
| Landsat, mesmas cenas | -1,19 °C (-1,27 a -1,08) |
| Landsat, outras cenas | -1,21 °C (-1,29 a -1,10) |
| Sentinel-2, outro satélite | -1,16 °C (-1,24 a -1,04) |

As três concordam. Isso afasta ruído comum à mesma cena. **Não** afasta a emissividade, que está dentro da temperatura em todos os casos.

### O ponto mais quente do mapa

O hexágono `8980104eb37ffff` aparece +7,72 °C (+7,29 a +7,93) em relação à mediana da cidade, em 55 observações e em todos os anos. O segundo mais quente tem +3,66 °C.

- **O que há ali:** no mapa de 2021, 61% de construção e 37% de capim ou arbusto. No Sentinel-2, há superfícies grandes, claras e sem vegetação.
- **Por que o valor está em dúvida:** o cálculo usou emissividade de 0,909, contra 0,967 na mediana da cidade. É o único hexágono abaixo de 0,94. Com emissividade igual para toda a cidade, nas mesmas 3 cenas, a diferença cai de +8,24 °C para +2,35 °C.
- **Conclusão:** boa parte do excesso vem desse valor de emissividade. Não dá para saber, com dados abertos, se ele está certo hoje. O lugar segue quente nas duas contas. Não sabemos o motivo e não devemos tratar o número como calor de moradia. Ele também não aponta irregularidade nem responsável.

## 2026 e os outros anos

**Não dá para dizer se 2026 foi diferente.** Duas mudanças atrapalham a comparação:

- **Desde 01/01/2024**, o USGS usa outros dados de atmosfera no cálculo. As cenas dali em diante estão -1,6 °C (-3,0 a -0,1) em relação às anteriores. Não dá para separar essa troca de uma mudança real do tempo.
- **Landsat 9 e Landsat 8** não dão o mesmo resultado: o 9 fica +1,5 °C (+0,2 a +2,9) em relação ao 8.

Por isso, a comparação principal desconta a época do ano, a mudança de 2024 e o satélite. A segunda usa só anos com os mesmos dados de atmosfera e os mesmos meses, e também desconta época e satélite. São só 17 cenas, e o intervalo fica mais largo com outras formas de cálculo.

| Comparação | Cenas de 2026 e total | Diferença de 2026 |
| :--- | ---: | ---: |
| Principal: época, dados desde 2024 e satélite descontados | 5 de 65 | -0,5 °C (-2,8 a +1,8) |
| Só julho a setembro de 2024 a 2026 | 5 de 17 | -0,6 °C (-1,9 a +0,8) |
| Sem a cena mais fria de 2026 | 4 de 64 | +0,3 °C (-2,2 a +2,7) |
| Cenas com 35% ou mais da cidade visível | 7 de 97 | -0,4 °C (-2,1 a +1,3) |

Todos os intervalos incluem zero, e o sinal muda quando sai uma única cena (05/07/2026). A cidade varia cerca de 2 °C de uma cena para outra, já com os descontos. Cenas do mesmo ano se parecem, então a incerteza real é maior que a da tabela. A última linha é a única que inclui o fim de 2026, com duas cenas de novembro.

Este método **não permite** atribuir nada ao El Niño, à urbanização nem à mudança do clima.

## Limites

1. **Só manhãs de céu limpo.** Dias nublados e noites não aparecem. A noite importa muito para a saúde.
2. **Não mede o calor sentido.** Um estudo da Prefeitura, citado no [report 005](005-calor-e-el-nino.md), comparou 260 pares em só 11 estações e viu correlação quase nula entre superfície e sensação térmica (0,039). Mas a conta mistura datas de épocas diferentes do ano com diferenças entre lugares, e por isso não prova ausência de relação no mesmo dia. Não use este mapa sozinho para escolher onde agir.
3. **Orla, rios e lagoas misturam água e chão.** Há 157 hexágonos com mais de 5% de água. Sem os pixels de água, 64 hexágonos mudam mais de 0,5 °C, até 6,1 °C. A coluna `tem_agua` marca esses lugares, e `dif_sem_pixels_de_agua_C` traz a outra conta. A conclusão sobre a distância do mar é parecida quando se tira a faixa de 1 km da orla: +0,05 °C (0,00 a +0,10) por km.
4. **Detalhe real de cerca de 100 m.** O arquivo vem em 30 m, mas o sensor térmico é mais grosso. Uma praça pequena some.
5. **O valor absoluto é menos confiável que a diferença.** A incerteza típica por pixel (ST_QA) é de 3,9 K. O intervalo por hexágono (largura mediana de 0,44 °C) mede só a variação entre cenas. Não inclui erro fixo do lugar, como o da emissividade.
6. **Metal sem pintura costuma parecer mais frio do que está,** porque emite menos do que o cálculo supõe. Telhado escuro ou oxidado pode estar mesmo muito quente. O mapa não separa os dois casos.
7. **NDVI do Landsat:** menos de 1% dos pixels tem refletância fora da faixa oficial. Eles ficaram na conta do NDVI. Na temperatura, nenhum está fora da faixa.
8. **Altitude** vem de um modelo de superfície, que inclui prédios e copas.
9. **Nenhuma medição no chão** foi usada para validar.
10. **Não serve para listar "piores" lugares.** Use para orientar cuidado, junto com o [report 004](004-grade-e-exposicao.md).

## Arquivos e como refazer

Tudo fica em `data/sprint3/c_superficie/`. **Fora do git público até o Legal Gate:** `resultados.json`, `resumo_processamento.json`, `catalogo_cenas.csv`, `cenas.csv`, `cenas_usadas.csv`, `cenas_por_mes_ano.csv`, `lst_h3_r9.parquet` e `.csv`, `camadas_h3_r9.parquet`, `observacoes_h3_cena.parquet`, `observacoes_outras_mascaras.parquet`, `mapa_lst_h3_r9.png` e os brutos. O motivo está em [Fontes](#fontes-e-atribuição). **No repositório público ficam** os scripts, os manifestos com o SHA-256 de cada bruto e `erros_plantados.json`. Os números principais estão nas tabelas deste report. Quem tem os brutos e `catalogo_cenas.csv` gera tudo de novo em cerca de um minuto, com os passos 4 a 6. Sem eles, comece do passo 1.

| Coluna principal | Significado |
| :--- | :--- |
| `h3_r9` | Chave, texto |
| `n_observacoes` | Cenas em que o hexágono foi visto |
| `lst_mediana_C` | Temperatura de superfície, mediana das cenas (°C) |
| `dif_cidade_C` | Diferença para a mediana da cidade na mesma cena (°C). **Coluna a usar** |
| `dif_ic95_inf_C`, `dif_ic95_sup_C` | Intervalo de 95%, sorteando cenas |
| `tem_agua`, `dif_sem_pixels_de_agua_C` | Aviso de mistura com água e a conta sem ela |
| `emissividade`, `emissividade_baixa` | Emissividade usada pelo USGS (3 cenas) e aviso abaixo de 0,94 |
| `st_qa_mediana_K` | Incerteza do produto do USGS |
| `frac_*`, `ndvi_*`, `dist_mar_km`, `altitude_m` | Camadas explicativas |

```sh
uv run scripts/sprint3/c_superficie/01_catalogo.py
uv run scripts/sprint3/c_superficie/02_coletar_landsat.py                 # cerca de 50 min, 1 pedido por vez
uv run scripts/sprint3/c_superficie/03_coletar_auxiliares.py worldcover   # repetir com dem, s2, mtl e emissividade
uv run scripts/sprint3/c_superficie/04_processar.py
uv run scripts/sprint3/c_superficie/05_analisar.py
uv run scripts/sprint3/c_superficie/06_mapa.py
uv run scripts/sprint3/c_superficie/07_testar.py
uv run scripts/sprint3/c_superficie/08_plantar_erros.py
```

**Testes:** 88 de 88 passaram. Eles refazem as contas do bruto até `resultados.json`, com código próprio, em todas as cenas e em todos os hexágonos, inclusive os de borda. Também comparam com `resultados.json` as tabelas de resultado, os números calculados do texto, os 13 fatos propostos e a tabela de cenas por mês. **Não provam** números citados de outras fontes, datas e regras do método: esses só são comparados com uma lista fixa. Também não julgam se uma frase interpreta bem o número. Plantamos 20 erros em cópias fora do repositório, entre eles os 3 da rodada 1 da auditoria e 6 da rodada 2, e os 20 foram detectados.

## Fontes e atribuição

- **Landsat 8/9 Collection 2 Level-2**: courtesy of the U.S. Geological Survey, lido pelo Microsoft Planetary Computer. O USGS libera o uso. O catálogo da Microsoft traz `proprietary`, e os termos do serviço não foram lidos: `PENDENTE_VERIFICACAO`. Ver [FONTES_SPRINT3.md](../docs/legal/FONTES_SPRINT3.md).
- **Guia do produto**: USGS, [LSDS-1619, versão 6.0, maio de 2024](https://d9-wret.s3.us-west-2.amazonaws.com/assets/palladium/production/s3fs-public/media/files/LSDS-1619_Landsat8-9-Collection2-Level2-Science-Product-Guide-v6.pdf), seções 3.2 e 7.2 (emissividade, ASTER GED, NDVI e troca de dados em 2024). As páginas do site do USGS responderam HTTP 403 e não foram lidas.
- **Cobertura do solo**: © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium. Licença [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). **Alterações feitas:** recorte para Fortaleza, classes agrupadas em cinco tipos, fração de cada tipo por hexágono e distância até o mar.
- **Validação do WorldCover**: ESA, *WorldCover Product Validation Report V2.0*, tabela A2.7, conforme citado no laudo da auditoria.
- **NDVI independente**: Contains modified Copernicus Sentinel data 2023-2026. Uso livre com crédito, segundo o *Sentinel Data Legal Notice*. O canal foi o Planetary Computer, com a mesma pendência do Landsat.
- **Altitude**: produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. O anexo da ESA não foi lido: `PENDENTE_VERIFICACAO`.
- **Limite municipal**: IBGE, Malha Municipal 2022. Licença em `PENDENTE_VERIFICACAO`.
- **Grade**: H3 (Uber, Apache 2.0). Cálculos: Fortaleza em Dados.

# Laudo de Auditoria de Dados: Sprint 3-F

> **Papel:** Equipe de Auditoria de Dados. **Data:** 29/12/2026.
> **Objeto:** [`S3F.md`](../facts/propostas/S3F.md), [`S3F_NOTAS.md`](../facts/propostas/S3F_NOTAS.md), `scripts/sprint3/f_cruzamento/` e `data/sprint3/f_cruzamento/`.
> **Limite de independência:** quem audita é um agente Claude, e quem construiu também. Não participei da construção, mas dois agentes do mesmo modelo podem errar do mesmo jeito. A seção 7 lista o que vale repetir com um modelo diferente.
> **Veredito geral: `APROVADO_COM_RESSALVA`.** Nenhum achado bloqueante. São 5 ajustes relevantes e 5 menores. Os relevantes devem entrar antes de qualquer commit. Nenhum número muda.

## 1. Resumo

Refiz as contas com código próprio, a partir das tabelas da S3-A e da S3-C. Todos os números principais bateram. O problema está em algumas frases, que dizem mais do que a conta mostra, e em um teste que hoje falha.

| Item | Veredito |
| :--- | :---: |
| 1. Cobertura e moradores por faixa | `APROVADO` |
| 2. Renda e árvore | `APROVADO_COM_RESSALVA` |
| 3. Achado central | `APROVADO_COM_RESSALVA` |
| 4. "A superfície não acrescenta à triagem" | `APROVADO_COM_RESSALVA` |
| 5. 82 mil, 11,7 mil e cortes | `APROVADO_COM_RESSALVA` |
| 6. Sigilo | `APROVADO` |
| 7. Refazer, testes e erros plantados | `APROVADO_COM_RESSALVA` |
| 8. As 16 redações para o report 008 | `APROVADO_COM_RESSALVA` |
| 9. Git, licenças e status | `APROVADO_COM_RESSALVA` |

| Nº | Gravidade | Achado |
| :---: | :---: | :--- |
| **F1** | relevante | "A superfície não acrescenta" é mais forte que a prova. O certo é "não há prova de que ajude" |
| **F2** | relevante | O texto não diz que a falta de diferença pode vir da medida, nem que "o resto" mistura lugares opostos |
| **F3** | relevante | "Sairiam 86%" impressiona, mas qualquer filtro pelo quinto mais quente tira perto de 80% |
| **F4** | relevante | `refazer.py` e `plantar_erros.py` terminam com erro hoje, porque o 008 já recebeu as redações |
| **F5** | relevante | Seis redações usam condição que a fonte citada não tem, ou têm ordem ambígua |
| **F6** | menor | "Menor contra maior renda inclui zero" vale na conta principal, mas não em 5 das 11 variantes |
| **F7** | menor | "A direção, não" (não depende do corte) está errado para a diferença média: o sinal muda |
| **F8** | menor | Os testes não protegem as frases, os números fixos nem o status dos modelos |
| **F9** | menor | A situação da S3-C está desatualizada: a segunda auditoria terminou |
| **F10** | menor | Dois agregados de `resultados.json` diferem por só 6 hexágonos |

## 2. Verificações

### Item 1: cobertura e faixas

| Conta | Texto | Refeito |
| :--- | ---: | ---: |
| Moradores com superfície | 2.415 mil (99,4%) | 2.415,3 mil (99,45%) |
| Fora: moradores, 60+, 0 a 4 | 13 mil, 1,7 mil, 0,9 mil | 13,4 mil, 1,7 mil, 0,9 mil |
| Hexágonos fora, todos com centro fora do município | 182 | 182 |
| 1 °C ou mais acima: moradores, 60+, 0 a 4 | 520 mil, 84,9 mil, 27,6 mil | 519,3 mil, 84,9 mil, 27,6 mil |

As 18 células da tabela por faixa batem. As faixas somam 2.416 mil, e não 2.415 mil, só pelo arredondamento. Sorteando cenas, a soma das duas faixas mais quentes vai de 453 mil a 627 mil.

### Item 2: renda e árvore

| Comparação | Texto | Refeito, por blocos | Refeito, método mais rígido |
| :--- | ---: | ---: | ---: |
| Maior renda contra os demais | -0,68 (-0,95 a -0,26) | -0,68 (-0,97 a -0,23) | (-1,14 a -0,21) |
| Mais árvore contra os demais | -0,61 (-0,91 a -0,27) | -0,61 (-0,89 a -0,26) | (-1,01 a -0,21) |
| Menor contra maior renda | +0,44 (-0,03 a +0,80) | +0,44 (-0,08 a +0,79) | (-0,10 a +0,98) |

O método mais rígido retira um bloco por vez e usa a distribuição t.

- **22 blocos bastam?** Só como aproximação, e o texto já diz isso. Como a população é desigual, eles valem por cerca de 13. O quinto de maior renda está em 13 blocos, que valem por cerca de 6.
- **Blocos deslocados.** Em 25 posições da grade, o intervalo comum de renda e o de árvore nunca incluem zero. No método rígido, o de renda exclui zero em 18 de 25, e o de árvore, em 24 de 25. Com blocos de 10 km, os dois incluem zero nesse método, mas restam só 10 blocos.
- **Escolha depois de ver os dados.** Comparei cada um dos 10 quintos com os demais e corrigi por essa procura. As duas comparações continuam de pé (p ajustado de 0,004 e 0,005). O terceiro quinto de renda também se destaca, mais quente: +0,36 °C (p ajustado de 0,001).
- **"11 variantes".** Só 5 delas mudam os dados. As outras repetem a estimativa e mudam os blocos.
- **F6.** Menor contra maior renda exclui zero em 5 das 11 variantes do próprio construtor: blocos de 3 km, um dos deslocamentos, cidade construída e as duas de 3 cenas.

### Item 3: o achado central

Refeito: -0,03 °C (-0,27 a +0,26). O resultado resiste a tudo o que testei:

| Teste | Resultado |
| :--- | :--- |
| 20 cortes de renda (20% a 60%) e árvore (40% a 70%) | De -0,20 a +0,13. Todos incluem zero |
| 25 posições dos blocos de 5 km | Todas incluem zero |
| Blocos de 3, 8 e 10 km | Todos incluem zero |
| Emissividade única, 3 cenas | -0,06 (-0,29 a +0,22) |
| Sem hexágonos com água | -0,03 (-0,27 a +0,26) |
| Só cidade construída (50% ou mais) | 0,00 (-0,24 a +0,31) |
| Sem peso de morador | -0,08 (-0,35 a +0,21) |
| Descontando construção e copa | +0,14 (-0,05 a +0,39) |

**F2. O que falta dizer:**

- **"Sem diferença clara" não é "igual".** A conta não descarta diferença de até cerca de 0,3 °C para cada lado.
- **"O resto" mistura opostos.** Os lugares de menor renda e sem árvore são 0,51 °C mais quentes que o quinto de maior renda (0,00 a +0,85). E são 0,21 °C mais frescos que os demais lugares (-0,35 a -0,02). Escolhi essas duas comparações depois de ver os dados.
- **Pode ser efeito da medida.** O satélite passa às 9h45, vê telhado e rua juntos e entra como média de um hexágono de cerca de 12,6 hectares. O texto cita o horário e a média, mas não liga isso à falta de diferença. A medida não é cega: ela acompanha a copa vista do satélite (-0,62).

### Item 4: a superfície acrescenta?

**F1. A conclusão passa da prova.** Três motivos:

1. O próprio texto diz que renda, árvore e idade explicam só 16% da superfície. Logo, ela traz informação diferente. O que falta é saber se essa informação serve.
2. Ninguém testou resultado de saúde.
3. O 0,039 vem de 260 pares em 11 estações, ou cerca de 24 por estação. Ele mistura datas e lugares. Conferi o relatório técnico da Prefeitura, p. 8: o trecho não separa uma coisa da outra. Por isso, não prova que lugares de superfície mais quente não tenham mais sensação térmica.

**A recomendação de não usar a superfície como filtro se mantém**, por falta de prova.

Variação explicada, refeita: renda e árvore, 2,5% (de -4% a 4%, conforme a posição dos blocos). Com idade, 16,5% (de 12% a 19%). Só na cidade construída, 8% e 20%.

### Item 5: 82 mil, 11,7 mil e cortes

| Corte | Texto | Refeito | Fica fora com o filtro | Ficaria fora na cidade toda |
| :--- | ---: | ---: | ---: | ---: |
| Estrito | 28,9 mil em 15,5 km² | 28,9 mil em 15,5 km² | menos de 10 hexágonos | – |
| Central | 82 mil em 40,2 km²; 11,7 mil em 4,8 km² | 81,9 mil; 11,7 mil | 86% | 79% |
| Amplo | 143,9 mil em 69,9 km²; 41 mil em 14,1 km² | 143,9 mil; 41 mil | 72% | 69% |

- **F3.** A última coluna usa todos os idosos e crianças da cidade. A maior parte dos 86% vem do tamanho do filtro, não desses lugares.
- **F7.** A diferença média para o resto é -0,16 °C no corte estrito, -0,03 no central e +0,06 no amplo. Todas incluem zero.

### Item 6: sigilo

**Não consegui recuperar célula suprimida.** Juntei as somas da S3-F com a tabela pública da S3-A e com os totais do município. Calculei o menor e o maior valor possível de cada célula oculta: 152 de moradores, 179 de 60+ e 249 de 0 a 4 anos.

- Nenhuma célula fica determinada. O intervalo mais estreito é de 122 moradores, 12 idosos ou 23 crianças.
- **Pior caso:** supus que alguém tivesse também as somas exatas por bairro e SER, que não são publicadas. A S3-F não reduziu o intervalo mais estreito em nenhum dos três grupos. Só 2 células de crianças ficaram um pouco mais estreitas, sem serem reveladas.
- **F10.** As partes quentes dos cortes `renda_50` e `central` diferem por 6 hexágonos com moradores, abaixo do mínimo de 10 do projeto. Nenhum é célula suprimida, e o arquivo está fora do git.

### Item 7: refazer e testes

- **Refazer:** em cópia externa, as saídas ficaram **idênticas, byte a byte**, em 22 s.
- **F4. Com o 008 atual, os testes falham.** `testar.py` passa 1.174 de 1.175 e `refazer.py` termina com erro. O teste procura "DEPENDE DE" no 008, e essas marcas saíram quando as redações foram aplicadas.
- **`plantar_erros.py` também termina com erro.** A cópia sem erro não passa. E a contagem de 12 em 12 deixa de valer nessa situação, porque a falha fixa conta como detecção em qualquer caso. Com o ajuste da seção 4, a cópia limpa passou e os 12 foram detectados de verdade.

**Plantei 7 erros meus, com tudo refeito.** Não conto a falha fixa do 008.

| Erro plantado | Detectado? |
| :--- | :---: |
| Código: "o resto" inclui a própria triagem | **sim**, 12 conferências |
| Parcela sem árvore embaralhada na origem | **sim**: `escrever.py` parou e 2 conferências falharam |
| Emissividade oficial e única trocadas na origem | **não**. É dado de entrada; cabe aos testes da S3-C |
| Modelo: 0,039 vira 0,39 | **não** |
| Modelo: "mais fresco" vira "mais quente" na renda | **não** |
| Modelo: fato 06 vira LIBERADO | **não** |
| Modelo: redação 4 vira "piores lugares da cidade" | **não** |

**F8.** As contas estão bem protegidas. O texto é comparado com o próprio modelo, então um erro no modelo passa. Li os dois textos inteiros por isso, e os números fixos conferem.

### Item 8: as 16 redações

Nenhuma estigmatiza, cita bairro ou promete resultado. As de abertura, 1, 3, 5, 7, 8, 9, 13, 18 e 19 têm apoio ou já dizem o que falta. **F5**, nas outras seis:

| Medida | Problema |
| :---: | :--- |
| 2 | "Em número" e "menor renda" apontam para lados opostos: há 102,7 mil idosos no quinto de maior renda e 47,6 mil no de menor (004). Falta dizer o que vem primeiro |
| 4 | O 004 não tem circulação nem local com água |
| 10 | Nem o 004 nem o 007 têm mapa de alagamento |
| 11 | O 007 trata de casos, não de ovos. As armadilhas estão no 008 |
| 14 | O 004 só tem a idade. Ele diz que não mediu moradia nem ar-condicionado |
| 17 | Não há dado de pedestres nem de calçadas nas fontes citadas |

### Item 9: git, licenças e status

- **Iriam para o git 11 arquivos:** `S3F.md`, `S3F_NOTAS.md`, `.gitignore`, `erros_plantados.json`, 5 scripts e 2 modelos. Não têm caminho local, nome de usuário, código de hexágono nem célula suprimida.
- **Ficam fora:** `resultados.json`, `juncao_h3_r9.parquet` e `__pycache__`. Conferido com `git check-ignore`.
- **Para o Legal Gate decidir:** `resultados.json` está retido por causa do Planetary Computer, mas os dois textos trazem parte dos mesmos números. O mesmo vale para o report 006. Os termos do IBGE e do Planetary Computer continuam não lidos.
- **Nenhum fato está LIBERADO.** Correto.

## 3. Status sugerido

Todos seguem `PENDENTE_VERIFICACAO` até o Legal Gate.

| Fato | Conta | Status sugerido |
| :--- | :--- | :--- |
| `NOVO-S3F-01`, `02`, `05`, `07` | confere | `PENDENTE_VERIFICACAO`, sem ajuste |
| `NOVO-S3F-03` | confere | `PENDENTE_VERIFICACAO`; tirar "é pequena", que é opinião |
| `NOVO-S3F-04` | confere | `PENDENTE_VERIFICACAO`, com F6 |
| `NOVO-S3F-06` | confere | `PENDENTE_VERIFICACAO`, com F2 |
| `NOVO-S3F-08` | confere | `PENDENTE_VERIFICACAO`, com F3 |
| `NOVO-S3F-09` | confere | `PENDENTE_VERIFICACAO`; a observação atual já está na medida certa |

## 4. Redação exata

Os ajustes vão nos arquivos de `modelos/`, porque os textos são gerados a partir deles. `[valor]` indica o trecho automático que já existe e não muda. **Apliquei tudo em cópia externa:** 1.175 de 1.175 conferências passaram, com 899 palavras nas notas (o limite é 900), e os 12 erros plantados foram detectados.

### Em `modelos/S3F_NOTAS.md`

**F1, frase de destaque:**

> **Não há prova de que a superfície ajude a escolher onde cuidar primeiro.** Não a use como filtro. Use renda do lugar, idade e árvore na quadra.

**F2, item 1:**

> 1. **Não confirma a hipótese:** não vimos diferença clara entre lugares de menor renda e sem árvore e o resto da cidade: [valor]. No quinto mais quente estão [valor] dos seus moradores, contra [valor] no resto; a diferença inclui zero. O resto mistura lugares mais frescos e mais quentes. Pode ser efeito da medida: manhã, telhado e rua juntos, média do hexágono.

**F3, começo do item 4:**

> 4. **Filtrar pela superfície excluiria muita gente:** o quinto mais quente deixaria fora perto de 80% de um grupo qualquer. Aqui, de [valor] idosos e crianças, sobrariam [valor].

**F1, no item 5:** trocar "de só 11 estações (report 005)." por:

> de só 11 estações (report 005), misturando datas.

**F7:** trocar "O número depende muito do corte; a direção, não." por:

> O número depende muito do corte. A diferença média para o resto inclui zero nos três.

**F9, no cabeçalho:** trocar "A S3-C está em segunda auditoria." por:

> S3-C: aprovada com ressalva.

**Limite de palavras:** na linha "Refazer", apagar "Se um número desmentir uma conclusão, o script para."

**F1, última linha:**

> A superfície saiu das medidas 4, 7, 8, 13, 14 e 17 por falta de prova de que ajude.

**F5, tabela de redações:**

| Medida | Redação | Fonte |
|:--|:--|:--|
| 2 | Lugares de menor renda; entre eles, com mais pessoas de 60+ e 80+, em número. Falta cruzar com as equipes de saúde. | 004 |
| 4 | Onde há mais moradores. Faltam mapas de circulação e de locais com água. | 004 |
| 10 | Onde já alagou e há mais moradores, mesmo com previsão de pouca chuva. Falta o mapa. | 004, 007 |
| 11 | Onde ovos e casos sobem juntos, com casos de 4 semanas atrás ou a estimativa do InfoDengue. Falta dado por área. | 007, 008 |
| 14 | Telha fina, um pavimento, sem ar, com idosos ou crianças; medir dentro antes de escolher. Só a idade tem mapa. | 004 |
| 17 | Menor renda, pouca árvore na quadra, muito pedestre e calçada viável. Faltam os dois últimos dados. | 004, S3-F |

### Em `modelos/S3F.md`

- **F9:** na entrada `lst_h3_r9.parquet`, trocar "em segunda auditoria" por "aprovada com ressalva na segunda auditoria".
- **`NOVO-S3F-03`, fato:** "CALCULADO. Diferença de superfície na metade central dos moradores".
- **`NOVO-S3F-04`, observação (F6):**

> Comparação escolhida depois de ver os dados. Só 5 variantes mudam os dados; as demais mudam os blocos. O sinal se mantém nas [valor] variantes. Menor contra maior renda: [valor], inclui zero na conta principal; em 5 das 11 variantes, não

- **`NOVO-S3F-06`, fato (F2):** "CALCULADO. Superfície nos lugares de menor renda e sem árvore, contra o resto da cidade". Observação:

> Não vimos diferença clara; o intervalo inclui zero. Não confirma a hipótese da sprint. Pode ser efeito da medida (9h45, média do hexágono). Renda entre os 40% menores e metade ou mais sem árvore na quadra. Não quer dizer que ali se sinta menos calor

- **`NOVO-S3F-08`, observação (F3):**

> Sorteando cenas: [valor]. O filtro exclui [valor]% das pessoas do item 07; um quinto da cidade excluiria perto de 80% de qualquer grupo espalhado; entre os cortes, [valor]% a [valor]%. Não usar como lista de prioridade

### Em `testar.py` (F4)

Trocar o trecho que vai de `med, dep = "Abertura", set()` até `dep.add(med)` por:

```python
dep = {"Abertura"} | set(re.findall(r"^#### (\d+)\.", oito, re.M))
```

E a conferência "uma redacao para cada DEPENDE DE do 008" por:

```python
confere("16 redacoes, todas de medidas que existem no 008", len(tab) == 16 and tab <= dep, sorted(tab - dep))
```

**F8 e F10, sugestões que não testei:** conferir que nenhum status em `S3F.md` difere de `PENDENTE_VERIFICACAO`; gravar `detectados` só se a cópia sem erro passar; e tirar `renda_50` de `resultados.json` ou exigir 10 hexágonos também nas diferenças.

## 5. Efeito em outros reports

Estão fora do escopo da S3-F e não foram alterados. Repetem F1, F3 e F6. As redações abaixo não passaram pelos testes desses reports.

**Report 008, antes da lista de medidas:** trocar a frase que começa com "O calor do chão visto por satélite" por:

> O calor do chão visto por satélite ([006](006-onde-a-cidade-esquenta.md)) não entra na escolha: não há prova de que ele ajude a achar quem sente mais calor ([cruzamento](facts/propostas/S3F_NOTAS.md)).

As redações 2, 4, 10, 11, 14 e 17 já foram copiadas para o 008 e precisam do mesmo ajuste.

**Report 009, tabela "O que os dados contrariaram":**

> | Lugares de menor renda têm o chão mais quente | Não ficou claro. De manhã, os lugares de maior renda aparecem mais frescos, mas os de renda média são mais quentes que os de menor renda |

**Report 009, "Onde agir primeiro":**

> - Não recomendamos usar o calor do chão como filtro. Não há prova de que ele ajude a achar quem sente mais calor, e 86% dessas 82 mil pessoas sairiam da lista. Qualquer filtro desse tamanho tiraria perto de 80%.

## 6. O que não verifiquei

- Os brutos do Landsat e do Censo. Parti das tabelas da S3-A e da S3-C, já auditadas.
- Os 260 pares da Prefeitura, um a um. Só li o relatório; os pares não estão nele.
- Os termos do IBGE e do Planetary Computer. Não acessei a internet nesta auditoria.
- Se a superfície ajuda a prever adoecimento. Não há dado para isso no projeto.

## 7. O que mais vale repetir com um modelo diferente

1. A diferença entre lugares de menor renda e sem árvore e o resto, com método espacial que não use blocos.
2. A separação do "resto" em maior renda e demais lugares, que escolhi depois de ver os dados.
3. A tentativa de recuperar células suprimidas, com outra estratégia.
4. A leitura do 0,039: o que ele permite dizer sobre lugares, e não sobre datas.
5. A leitura das 16 redações contra as fontes, linha por linha.

# Laudo de Auditoria de Dados: report 009, rodada 1

> **Papel:** Equipe de Auditoria de Dados. **Data:** 29/12/2026.
> **Limite de independência:** o texto foi escrito pelo coordenador, um agente Claude. Quem audita também é um agente Claude. Não participei da escrita nem das frentes, mas dois agentes do mesmo modelo podem errar do mesmo jeito. A rodada 2 será feita pelo Gemini. A seção 9 lista o que vale repetir.
> **Objeto:** [`009-calor-chuva-e-dengue-o-que-sabemos.md`](../009-calor-chuva-e-dengue-o-que-sabemos.md) e as 16 linhas novas de "Onde primeiro" e "Como medir" do [`008-o-que-fazer-no-calor.md`](../008-o-que-fazer-no-calor.md).
> **Veredito geral: `REPROVADO`.** São 2 achados bloqueantes, 11 relevantes e 8 menores. Todos se corrigem com texto. Nenhuma conta precisa ser refeita.

## 1. Resumo

Os números foram copiados corretamente dos reports, e os principais batem com a fonte primária. O problema está no que algumas frases dizem sobre eles.

- **B1.** O texto diz que 82 mil idosos e crianças vivem "sem árvore na quadra". A conta é outra: eles vivem em lugares onde **metade ou mais** dos moradores não tem árvore na quadra. Parte deles tem.
- **B2.** A resposta "quem precisa de cuidado primeiro" deixa fora doentes crônicos, gestantes, lactantes e pessoas em situação de rua. O protocolo da Prefeitura põe todos na lista de prioridade.

| Item | Veredito |
| :--- | :---: |
| 1. Números, datas e afirmações | `REPROVADO` (B1) |
| 2. Ressalvas e mistura de medidas | `APROVADO_COM_RESSALVA` |
| 3. Causa | `APROVADO_COM_RESSALVA` |
| 4. Saúde pública | `REPROVADO` (B2) |
| 5. Justiça | `APROVADO_COM_RESSALVA` |
| 6. Coerência com o 008 e com a prova, e as 16 linhas | `APROVADO_COM_RESSALVA` |
| 7. "Como foi feito" | `APROVADO_COM_RESSALVA` |
| 8. Linguagem | `APROVADO_COM_RESSALVA` |
| 9. Resposta ao pedido | `APROVADO_COM_RESSALVA` |
| 10. Links, licenças e dado restrito | `APROVADO_COM_RESSALVA` |

| Nº | Gravidade | Achado |
| :---: | :---: | :--- |
| **B1** | bloqueante | "82 mil sem árvore na quadra" diz mais que a conta |
| **B2** | bloqueante | A lista de prioridade omite grupos do protocolo oficial |
| **R1** | relevante | "Muito mais quentes que o normal" exagera: foi cerca de 1 °C. E falta dizer que é um modelo |
| **R2** | relevante | Falta avisar que o termômetro do aeroporto não confirma o aquecimento da média |
| **R3** | relevante | "Não explica sozinho" sugere que o El Niño explica uma parte |
| **R4** | relevante | "Aponta para o contrário", sobre a chuva, perde a ressalva principal |
| **R5** | relevante | "Menor renda" tem dois sentidos no mesmo texto |
| **R6** | relevante | "O que pode piorar o calor" mistura causa, sintoma e exposição, e sugere causa para a falta de árvore |
| **R7** | relevante | Faltam os sinais de emergência e a vacina |
| **R8** | relevante | "Telhado claro: moderada" vale só para a temperatura interna, e o 008 manda testar |
| **R9** | relevante | A tabela diz "onde", mas não avisa que faltam os mapas |
| **R10** | relevante | O 008 diz que não usou as outras frentes. As linhas novas desmentem isso |
| **R11** | relevante | Faltam crédito das fontes e aviso de licença |
| **M1 a M8** | menor | Ver seção 7 |

## 2. Item 1: frase, fonte e conferência

"Refeito" indica conta minha, com código próprio. "Lido" indica leitura do documento salvo em `raw/`.

| Frase do 009 | Fonte | Confere? |
| :--- | :--- | :--- |
| 9º ano desde 1940, até 22/12 | 005; ERA5 bruto | **Sim.** Refeito: 27,16 °C, 9º |
| 126 noites; só 2021 teve mais | 005; ERA5 bruto | **Número sim, frase não (R1).** Com cinco janelas de cálculo minhas, 2026 fica em 2º, com 114 a 133 noites |
| Parte combina com o aquecimento de longo prazo no modelo | 005 | Sim, **sem a ressalva do aeroporto (R2)** |
| Salto de outubro a dezembro sem explicação segura | 005 | Sim: 0,50 de 0,79 °C sem explicação |
| Idosos e crianças: 1 em cada 5 | 004; tabela da S3-A | Sim. Refeito: 20,8%. **Falta dizer que é de 2022 (M1)** |
| 82 mil em lugares de menor renda e sem árvore | S3F; tabela da S3-A | **Número sim (81,9 mil), frase não (B1)** |
| Cerca de 40 km²; de 29 mil a 144 mil | S3F | Sim. Área refeita: 40,2 km². Os extremos vêm do laudo da S3-F |
| 81% de chance de El Niño forte de janeiro a março | 005; boletim da NOAA de 10/12 | Sim. Lido: forte ou muito forte, "greater than an 81% chance" |
| Pode acabar entre abril e junho | 005; tabela da NOAA | Sim: 58% de neutralidade em abril a junho |
| 7 de 9 estações secas; 2024 com +65% | 007 | Sim. **Perde ressalva (R4)** |
| Prever a dengue com o clima não foi melhor que a média | 007 | Sim. Não refiz |
| Renda e temperatura do chão | S3F e laudo da S3-F | Sim |
| 51% e 26% sem árvore na quadra | 004; tabela da S3-A | Sim. Refeito: 50,5% e 25,6%. **Ver R5** |
| Cerca de 5 °C a menos com muita árvore | 006; tabela da S3-C | Sim. Refeito: −5,3 °C, em 250 hexágonos |
| 45,3 °C, campo aberto, alguns minutos | 005; série diária extraída do painel | Sim: 15/03/2026, em duas estações |
| Fevereiro e março com os maiores picos | 005; mesma série | Sim: 45,2 e 45,3 °C. É só um ano |
| 108,5 mil idosos, 3 em cada 10 | 004; tabela da S3-A | Sim. Refeito: 108,5 mil, 29,6% |
| 86% sairiam; perto de 80% em qualquer filtro | S3F e laudo da S3-F | Sim. Refeito: sobram 11,7 mil |
| 19 medidas, com responsável, prazo e prova | 008 | Sim |
| 21 estações secas desde 1974; 10 com 100 mm | 007; postos da Funceme | Sim. Dias de 100 mm refeitos do bruto: 10 de 21 |
| Começo da subida em janeiro; pico no fim de abril | 007 | Sim: semanas 2 e 17. São medianas |
| 5 de 9 El Niños, 3 a 5 meses depois | 005; tabela de eventos | Sim |
| Nenhuma semana de 2026 acima do limite | 007; painel da SMS | Sim. Refeito do bruto: 0 de 49. **Falta "até a semana 49" (M2)** |
| 17.702 casos confirmados em 2022 | 007; painel da SMS | Sim. Refeito: 14.984 + 2.718 |
| Três semanas acima do limite em 2022 | 007; plano da SMS, figura 10 | Sim. Vi a figura: semanas 22 e 23, e a 24 por pouco |
| O texto do plano diz que não ocorreu | Plano da SMS, seção 8.1.1.3 | Sim. Lido |
| Ceará passou por epidemia em 2026 | Nota Informativa 15/2026 | Sim. Lido |
| Vírus tipo 3 voltou a ser detectado em 2026 | 007; página de circulação da SMS | Sim. O tipo 3 aparece em 2015, some e volta em 2026 |
| Regra do nível 4: dois ou três dias | 008; protocolo e painel | Sim. Lido nos dois |
| Só cinco imagens de 2026 servem | 006; lista de cenas | **Em parte (M3):** cinco no mapa, de julho a setembro; sete no ano |
| Cinco frentes, duas rodadas, quatro reprovadas | Laudos | Sim. Ver item 7 |

### B1. O que a conta dos 82 mil mostra

- **Local:** resposta 3 do resumo e segundo ponto de "Onde agir primeiro".
- **Evidência:** a regra é "metade ou mais dos moradores sem árvore na quadra" ([S3F](../facts/propostas/S3F.md), fato 07). Nos 325 hexágonos escolhidos, 64% dos moradores estão sem árvore na quadra, não 100%. Se idosos e crianças seguirem a média do lugar, seriam cerca de 52 mil, e não 82 mil. Os 52 mil são estimativa minha, só para mostrar o tamanho da diferença. Não devem ir ao texto.
- **Por que bloqueia:** é o número de destaque do resumo e será citado sozinho.

## 3. Itens 2 e 3: ressalvas e causa

Ar, sensação térmica e chão aparecem separados e com aviso. Não achei troca entre eles.

- **R1.** O corte das 126 noites é estar entre as 10% mais quentes da época. Nessas noites, a mínima ficou cerca de 1 °C acima da média da época (de 0,5 a 1,8 °C, conforme a janela). "Muito mais quentes" faz pensar em mais. A mesma frase está no 005. O 005 também avisa que, no aeroporto, outra base indica mais noites quentes em 1998.
- **R2.** O 005 diz que o termômetro do aeroporto só confirma a alta das mínimas. O 009 cita o aquecimento "nesse modelo" sem dizer isso.
- **R3.** "O El Niño não explica sozinho esse calor" dá a entender que explica uma parte. O 005 encontrou +0,02 °C no fim do ano, valor que não se distingue de zero, e diz que o método não prova causa.
- **R4.** O 007 avisa que o sinal enfraquece quando muda a definição de El Niño "forte", que só com postos da Funceme são 4 de 6, e que o resultado não é prova. O 009 diz que o histórico "aponta para o contrário".
- **R6.** A seção se chama "O que pode piorar o calor" e fala em "cada causa".
  - Noite quente e pico de sensação são o próprio calor, não causa.
  - "Falta de árvore, sobretudo onde a renda é menor" vem com números de quem tem menos árvore, não de calor. A S3-F não viu ligação clara entre falta de árvore na quadra e chão quente (+0,10, de −0,08 a +0,27). O que acompanha o chão mais fresco é a copa vista do satélite.

Não achei frase que culpe renda ou Prefeitura pelo calor.

## 4. Item 4: saúde pública

- **B2. Lista de prioridade incompleta.**
  - **Local:** resposta 3 do resumo.
  - **Evidência:** o Protocolo de Calor e Saúde (p. 8 impressa, PDF p. 16) lista idosos, crianças de 0 a 4 anos, gestantes, lactantes, doentes crônicos, trabalhadores ao sol e pessoas em situação de rua. A OMS também cita quem mora só e quem tem doença de coração, pulmão ou rim. O próprio 009 põe doentes crônicos na tabela de medidas, mas não na resposta.
  - **Por que bloqueia:** quem lê só o resumo pode achar que não está em risco.
- **R7. Faltam duas informações de segurança que os reports já têm.**
  - **Emergência:** o painel da Prefeitura manda ligar para o SAMU 192 em caso de confusão mental, desmaio ou convulsão. O 009 só diz "procure um posto".
  - **Vacina:** o 009 não desestimula a vacina, mas não fala dela. O 007 explica que a Qdenga segue na rede para 10 a 14 anos e que a pausa de junho foi de outra vacina. Sem isso, o leitor pode confundir as duas.
- **Tom:** não alarma demais. "O limite não é sinal de segurança" evita tranquilizar demais. "Não pare de guardar água se ela falta" está correto e coerente com o 008.
- **Orientação médica:** não há. O aviso está no topo.

## 5. Itens 5 e 6: justiça, coerência e as 16 linhas

**Justiça.** Nenhum bairro é citado. O texto diz que fala do lugar, não das pessoas. As oito perguntas são justas, e a 4 lembra que pode faltar só o registro. Dois ajustes menores: M4 e M5.

**Coerência com o 008.** Os oito graus de prova e os prazos batem. Dois problemas:

- **R8.** No 008, a prova do telhado é moderada "só para temperatura interna"; para saúde, nada foi achado. A ação é **testar**. O 009 diz só "Telhado claro em casas e prédios".
- **R9.** O 008 avisa que faltam os mapas de falta de água, de foco do mosquito, de alagamento e de dengue por área. O 009 usa essas condições em "Onde primeiro" sem o aviso. O leitor pensa que a lista de lugares existe.
- **As três perguntas** (renda, idade e árvore) combinam com o cruzamento, mas não alcançam doença crônica, trabalho ao sol nem situação de rua. A correção de B2 cobre isso.

**As 16 linhas do 008.** Conferi contra as fontes citadas e contra as redações pedidas no laudo da S3-F.

| Linhas | Situação |
| :--- | :--- |
| Abertura, 1, 2, 4, 5, 7, 8, 9, 10, 11, 13, 14, 17, 18, 19 | Conferem. As ressalvas pedidas em F5 entraram |
| 3 | **M6:** "das 9h às 14h" não está no 005, citado como fonte. Está no protocolo da Prefeitura (PDF p. 27) |

- **R10.** Em "Limites", o 008 ainda diz que a escolha de lugares depende das outras frentes, "cujos resultados não usei aqui", com uma única exceção, o 007. As linhas novas usam 004, 005, 006, 007 e a S3-F. A frase ficou falsa.

## 6. Itens 7 a 10

**Item 7: "Como foi feito".** Os laudos confirmam:

| Frente | Rodada 1 | Rodada 2 |
| :--- | :--- | :--- |
| S3-A | aprovada com ressalva | aprovada com ressalva |
| S3-B, S3-C, S3-D, S3-E | reprovadas | aprovadas com ressalva |
| S3-F | aprovada com ressalva | não houve |

A frase sobre "mesmo modelo" vale para as segundas rodadas da S3-C e da S3-D. Falta dizer que a **única** rodada do cruzamento também foi Claude com Claude, e que o próprio 009 foi escrito por um agente (M7). Os laudos da S3-A, S3-B e S3-E não informam o modelo do auditor: não pude verificar.

**Item 8: linguagem.** O resumo é claro, com frases curtas. O maior problema é que **o texto nunca explica o que é El Niño**. Trocas sugeridas:

| Está no texto | Troca |
| :--- | :--- |
| El Niño (primeira vez) | El Niño, o aquecimento fora do normal das águas do Oceano Pacífico |
| cravar | garantir |
| modelo global do clima | conta feita por computador com dados do mundo todo |
| muda com a régua | muda conforme a regra usada |
| auge no Pacífico | ponto mais forte do El Niño |
| limite epidêmico | limite que indica epidemia |
| Funceme, Ipplan, Cagece | órgão de meteorologia do estado; instituto de planejamento da cidade; companhia de água |
| superfície | chão e telhados |

**Pode ser mais curto?** Sim. O pico de 45,3 °C pode sair da seção de causas e ir para a linha "Fevereiro e março" do calendário. O segundo ponto da dengue repete a pergunta 1 e pode ser juntado ao primeiro. Nenhuma ressalva se perde.

**Item 9: responde ao pedido?**

| Pedido | Situação |
| :--- | :--- |
| Como o impacto aumentou na cidade | **Parcial.** Falta dizer o papel do solo construído e que não há dado de adoecimento que mostre aumento de impacto. Ver R6 |
| O que fazer nos próximos casos | Sim |
| Onde | **Parcial.** Dá critérios, não lugares, e não diz o motivo. Ver R9 |
| Por quê | **Parcial.** A tabela não traz o motivo de cada medida; o 008 traz. Aceitável em um resumo com link |
| Quanto tempo | Sim |
| Perguntas pertinentes | Sim |
| Chuva e dengue em 2027 | Sim, sem prometer. Pode citar que a chikungunya é o aumento mais claro previsto no estado (M8) |

**Item 10: links, licenças e dado restrito.**

- Todos os links do 009 e os links locais do 008 abrem arquivos que existem. Os reports ainda não estão no git; precisam entrar juntos.
- Não há caminho local, nome de usuário, código de hexágono, célula suprimida nem número da base restrita da NOAA (GSOD).
- **R11.** O 009 circula sozinho, mas não credita ninguém. ERA5 e WorldCover pedem crédito (CC BY 4.0). SIMDA/SMS, Funceme e o Observatório municipal não têm licença localizada, e os números deles (17.702 casos, chuva, 45,3 °C) estão no texto. Decidir se podem sair cabe ao Legal Gate.

## 7. Achados menores

- **M1.** Falta dizer que os moradores são do Censo 2022.
- **M2.** "Nenhuma semana de 2026" vale até a semana 49, e as últimas ainda mudam.
- **M3.** São cinco imagens no mapa, a última de 23 de setembro. No ano são sete válidas.
- **M4.** Pergunta 3: a obrigação dos planos vem da imprensa. O decreto não foi lido.
- **M5.** Pergunta 8: "quem garante" é justa, mas o 008 dirige às secretarias contratantes.
- **M6.** Medida 3 do 008: a fonte do horário está errada.
- **M7.** "Como foi feito" omite a autoria do 009 e o limite da S3-F.
- **M8.** Falta a chikungunya: 4.690 casos previstos no Ceará contra 654 na temporada anterior (007).

## 8. Redação exata

### Bloqueantes

**B1 e B2 (e M1), resposta 3 do resumo:**

> Idosos, crianças pequenas, gestantes, mulheres que amamentam, doentes crônicos, quem trabalha ao sol e quem vive na rua. Essa é a lista do protocolo da Prefeitura. Quem mora só também precisa de atenção. Idosos e crianças de até 4 anos eram 1 em cada 5 moradores no Censo de 2022. Cerca de 82 mil deles vivem em lugares de menor renda onde metade ou mais dos moradores não tem árvore na quadra. Não temos o número dos outros grupos. ([004](004-grade-e-exposicao.md), [008](008-o-que-fazer-no-calor.md), [cruzamento](facts/propostas/S3F_NOTAS.md))

**B1, segundo ponto de "Onde agir primeiro" (troca também "régua"):**

> - Cerca de 82 mil idosos e crianças vivem em lugares de menor renda onde metade ou mais dos moradores não tem árvore na quadra. Esses lugares somam cerca de 40 km². O número muda conforme a regra usada: vai de 29 mil, na mais rígida, a 144 mil, na mais ampla.

### Relevantes no 009

**R3, abertura do resumo:**

> Fortaleza está mais quente que o normal, principalmente à noite. Não dá para dizer que a culpa é do El Niño, o aquecimento fora do normal das águas do Oceano Pacífico. Ninguém consegue garantir o que virá em 2027. Mesmo assim, já se sabe quem precisa de cuidado e o que dá para fazer agora.

**R1, resposta 1:**

> 2026 não foi o ano mais quente. Até 22 de dezembro, foi o 9º desde 1940, segundo uma conta feita por computador com dados do mundo todo. O que chamou atenção foram as noites: 126 ficaram entre as mais quentes para a época, cerca de 1 °C acima da média. Nessa conta, só 2021 teve mais. ([005](005-calor-e-el-nino.md))

**R2, resposta 2:**

> Não dá para dizer isso. Parte do calor combina com o aquecimento de longo prazo visto nessa mesma conta. O termômetro do aeroporto só confirma esse aquecimento nas temperaturas mínimas. O salto de outubro a dezembro segue sem explicação segura. ([005](005-calor-e-el-nino.md))

**R4, linha da tabela "O que os dados contrariaram":**

> | Depois do calorão vem muita chuva | Não há base para dizer isso. Das 9 estações chuvosas depois de El Niño forte, 7 foram secas. Mas o sinal enfraquece quando muda a definição de "forte", e em 2024 choveu 65% acima da média |

**R5, primeiro ponto de "Onde agir primeiro":**

> - Cerca de 108,5 mil idosos, 3 em cada 10, moram nas áreas de menor renda. Aqui, são os lugares onde vivem os 40% dos moradores com menor renda média.

**R5 e R6, título e seção inteira "O que pode piorar o calor na cidade":**

> ## O que os dados mostram na cidade
>
> Não medimos quanto cada fator pesa, nem se mais gente adoeceu. O que vimos:
>
> - **Lugares muito arborizados têm o chão mais fresco.** Onde as árvores cobrem metade da área ou mais, o chão e os telhados são cerca de 5 °C mais frios de manhã do que onde há muita construção e quase nenhuma árvore. Isso compara lugares diferentes. Não quer dizer que plantar árvores baixe 5 °C na sua rua.
> - **Falta mais árvore onde a renda é menor.** No quinto da população em lugares de menor renda, 51% vivem em quadra sem árvore. No de maior renda, são 26%. Isso mostra quem tem menos sombra por perto. Não prova que ali faça mais calor.
> - **As noites foram o que mais fugiu do normal em 2026.** Não temos medição dentro das casas, e ela faz falta.

**R6, linha do calendário (recebe o pico de 45,3 °C):**

> | **Fevereiro e março** | Em 2026, foram os meses com os maiores picos de sensação térmica: até 45,3 °C ao sol, em campo aberto, por alguns minutos. Esse número junta temperatura, umidade, vento e sol. Não é a temperatura do termômetro. É só um ano de medição |

**R7, aviso no topo:**

> Isto não é orientação médica. Em caso de sintomas, procure um posto de saúde. No calor, confusão mental, desmaio ou convulsão podem ser emergência: ligue para o SAMU, 192.

**R7, novo ponto em "Dengue: o que vigiar":**

> - **Vacina:** a Qdenga é a vacina da rede para pessoas de 10 a 14 anos, segundo o plano municipal de janeiro de 2026. A pausa anunciada em junho foi de outra vacina, a Butantan-DV. Confirme no posto. ([007](007-chuva-e-dengue-2027.md))

**R8, linha do telhado:**

> | **6 a 12 meses** | Testar telhado claro em casas e prédios com pessoas vulneráveis | Telha fina, sem ar; medir dentro antes e depois | Moderada para esfriar por dentro; sem prova para a saúde |

**R9, logo depois da tabela de medidas:**

> **Ainda faltam mapas.** Não achamos dados abertos de onde falta água, onde alaga e onde a dengue sobe em cada área. Por isso damos critérios, e não uma lista de lugares.

**R11, nova seção no fim:**

> ## Fontes
>
> IBGE, Censo 2022. Copernicus/ECMWF, ERA5, via Open-Meteo (CC BY 4.0, dados adaptados). NOAA. USGS, Landsat. © ESA WorldCover 2021 (CC BY 4.0, dados adaptados), com dados Copernicus Sentinel. Prefeitura de Fortaleza: Observatório de Riscos Climáticos, Protocolo de Calor e Saúde e Secretaria da Saúde. Funceme. InfoDengue (Fiocruz/FGV). Ministério da Saúde. Endereços, datas e licenças estão em cada report. A licença de parte das fontes ainda não foi confirmada.

### Relevante no 008

**R10, em "Limites", trocar o item "A escolha de lugares está em aberto" por:**

> - **A escolha de lugares segue em aberto.** As linhas "Onde primeiro" usam os rascunhos 004, 005, 006 e 007 e o cruzamento entre moradores e calor do chão. Elas dão critérios, não uma lista de lugares. Faltam mapas de falta de água, alagamento, foco do mosquito, pedestres e embarques.

### Menores

- **M2:** "Nenhuma semana de 2026 passou dele até a semana 49, e os números das últimas semanas ainda podem mudar."
- **M2, fusão dos dois primeiros pontos da dengue:**

> - **O limite da Prefeitura não é sinal de segurança.** Nenhuma semana de 2026 passou dele até a semana 49, e os números das últimas semanas ainda podem mudar. Em 2022, ano com 17.702 casos confirmados, o gráfico oficial mostra só três semanas acima, já no pico. O texto do mesmo plano diz que isso não ocorreu em nenhuma semana de 2022 a 2025.

- **M3:** "Se o chão ficou mais quente em 2026: só cinco imagens de satélite entraram na comparação, a última de 23 de setembro."
- **M4, pergunta 3:** "**À Defesa Civil:** onde estão os planos que, segundo a imprensa, as secretarias deviam entregar em até 20 dias?"
- **M5, pergunta 8:** "**Às secretarias que contratam serviços:** quem garante água e pausa ao trabalhador terceirizado?"
- **M6, medida 3 do 008, "Onde primeiro":** "trabalho pesado ao sol (obras, limpeza urbana, entrega, agentes de rua e ambulantes), em toda a cidade, das 9h às 14h (protocolo da Prefeitura), sobretudo em fevereiro e março ([005](005-calor-e-el-nino.md))."
- **M7, "Como foi feito", a partir de "O cruzamento":**

> O cruzamento entre moradores e calor do chão passou por uma. Em parte das segundas rodadas e na do cruzamento, construtor e auditor eram do mesmo modelo, o que limita a independência. Este texto também foi escrito por um agente e passa por auditoria própria. Os laudos estão em [`auditoria/`](auditoria/). A revisão por advogado ainda falta.

- **M8, novo ponto em "Dengue: o que vigiar":**

> - **Chikungunya também preocupa.** Uma previsão nacional aponta 4.690 casos no Ceará nesta temporada, contra 654 na anterior. É do estado, não de Fortaleza, e não inclui o El Niño. ([007](007-chuva-e-dengue-2027.md))

- **Filtro de calor do chão, terceiro ponto de "Onde agir primeiro":** trocar "Qualquer filtro desse tamanho tiraria perto de 80%." por "Ficar só com o quinto mais quente da cidade tiraria perto de 80% de qualquer grupo."

## 9. Status dos fatos e o que não verifiquei

**O 009 não cria fato NOVO.** Nenhum fato está LIBERADO. Status sugerido para os que ele usa:

| Fatos | Status sugerido | Condição para uso no 009 |
| :--- | :--- | :--- |
| `NOVO-S3A-01`, `07`, `08` | `AUDITADO`, como no laudo da S3-A | Dizer "Censo 2022" e a faixa de renda (M1, R5) |
| `NOVO-S3B-04`, `08`, `10`, `12`, `14`, `15` | mantém o do laudo da S3-B | R3 no fato 12 |
| `NOVO-S3B-05`, `06` | mantém o do laudo da S3-B | R1 e R2 |
| `NOVO-S3C-03`, `07` | mantém o do laudo da S3-C | M3 no fato 07 |
| `NOVO-S3D-04`, `05`, `06`, `12`, `14`, `15`, `16` | mantém o do laudo da S3-D | M2 no 04; R4 no 12 |
| `NOVO-S3D-10`, `17` | mantém o do laudo da S3-D | Só se M8 e R7 entrarem |
| `NOVO-S3E-05`, `06`, `09`, `15`, `24`, `29` | mantém o do laudo da S3-E | R8 no 29; M4 no 24 |
| `NOVO-S3F-04`, `06`, `07`, `08` | `PENDENTE_VERIFICACAO` | **07 só com a redação de B1** |

**Não verifiquei:**

- A internet. Usei as cópias em `raw/`, de 29/12/2026. Não sei se as páginas mudaram depois.
- O teste de previsão da dengue, o calendário, os extremos de 29 mil e 144 mil e os intervalos. Valem os laudos anteriores.
- A tabela de moradores e a de satélite desde o bruto. Parti das tabelas já auditadas.
- Os totais de chuva de cada estação. Refiz só os dias de 100 mm.
- O Decreto 16.752, que o projeto não leu.
- O pedido original completo. Usei o resumo dele que veio na tarefa.

**O que mais vale o Gemini repetir:**

1. B1: a parcela de moradores sem árvore na quadra dentro dos lugares escolhidos.
2. A figura 10 do plano da SMS, lida na imagem.
3. R1: o tamanho do excesso nas 126 noites.
4. A leitura do resumo por uma pessoa de fora, sem os outros reports.

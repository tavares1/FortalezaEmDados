# Laudo de Auditoria de Dados: Sprint 3-B (clima, calor de 2026 e El Niño)

> **Nota do coordenador (29/12/2026):** esta cópia não traz os valores calculados com a base GSOD da NOAA, que restringe o repasse de dados e derivados de fora dos EUA. Vereditos, achados e conclusões não mudaram. O laudo integral fica guardado fora do repositório público.


> **Papel:** Equipe de Auditoria de Dados, independente. **Data:** 29/12/2026.
> **Objeto:** [`reports/005-calor-e-el-nino.md`](../005-calor-e-el-nino.md), [`S3B.md`](../facts/propostas/S3B.md), `scripts/sprint3/b_clima/`, `data/sprint3/b_clima/`.
> **Veredito geral: `REPROVADO`.** São 6 achados bloqueantes. Todos se corrigem com texto, uma análise adicional e testes; a coleta não precisa ser refeita.

## 1. Resumo

**O que está bem feito.** Reconstruí as séries e a análise a partir dos brutos, em cópia externa: todos os arquivos regenerados saíram idênticos, byte a byte. Com código próprio, cheguei às mesmas anomalias, posições e sequências do ERA5. As probabilidades da NOAA e do Painel El Niño conferem uma a uma. Os picos de UTCI também.

**O que reprova.** O cálculo está certo, mas várias conclusões vão além dele:

| Nº | Bloqueante | Por quê |
| :---: | :--- | :--- |
| **B1** | Aeroporto "1º lugar" e "recorde" de noites quentes | A lista de 40 anos não tem 1998 nem 2000–2004. Em 1998, a mesma estação teve mais noites acima do limiar que 2026, mesmo com menos dias medidos |
| **B2** | El Niño responderia por 27% a 40% do calor de out–dez | O modelo junta todos os meses. Só com out–dez, a parcela cai para +0,02 a +0,10 °C e não se distingue de zero |
| **B3** | "O auge tende a chegar em 2027", com base em três eventos escolhidos | De 9 El Niños fortes desde 1950, 5 seguiram esse padrão e 4 não |
| **B4** | "O primeiro semestre teve La Niña" (e "fev–mai", na proposta 04) | É falso nos arquivos da própria NOAA usados pelo report |
| **B5** | A suíte de testes não protege os números principais | 4 dos meus 5 erros plantados passaram com 15/15 testes verdes |
| **B6** | Dados diários da Prefeitura e do aeroporto estão prontos para ir ao git público | Não há licença, e a NOAA restringe a redistribuição do GSOD de fora dos EUA |

### Vereditos por item

| Item | Verificação | Veredito |
| :---: | :--- | :--- |
| 1 | Reexecução e testes | **REPROVADO** (reexecução perfeita; testes insuficientes) |
| 2 | Normal, anomalias, percentis, posições | **APROVADO_COM_RESSALVA** |
| 3 | Aeroporto (SBFZ) | **REPROVADO** |
| 4 | Tendência de longo prazo | **APROVADO_COM_RESSALVA** |
| 5 | Defasagem e "auge em 2027" | **REPROVADO** |
| 6 | Decomposição | **REPROVADO** |
| 7 | Chuva | **APROVADO_COM_RESSALVA** |
| 8 | UTCI | **APROVADO_COM_RESSALVA** |
| 9 | NOAA e Painel El Niño | **REPROVADO** só pela frase sobre La Niña (B4); probabilidades conferem |
| 10 | LST contra UTCI (ρ = 0,039) | **APROVADO_COM_RESSALVA** |
| 11 | Direito de uso | **REPROVADO** |
| 12 | Linguagem | **REPROVADO** |

## 2. Achados por item

### Item 1. Reexecução e testes: REPROVADO

**Reexecução.** Apaguei `series/`, `analise/` e `auditoria/` da cópia e rodei `04`, `05` e a suíte. Comparação com o original: nenhuma diferença nos arquivos gerados. Só faltaram, como esperado, o relatório de entrega e o resultado das mutações, que não são gerados por esses scripts. Testes: 15 de 15 aprovados.

**[B5, bloqueante] Os testes não cobrem os números de destaque.** Erros que plantei:

| Erro plantado | Resultado |
| :--- | :--- |
| A1. Posição de 2026 no ERA5 trocada de 9º/14º para 1º, e tendência de 0,125 para 0,52 | **Não detectado** (15/15) |
| A2. Noites quentes do aeroporto de 76 para 176, e sequência de 14 para 44 | **Não detectado** (15/15) |
| A3. Correlação na defasagem de 4 meses de 0,369 para 0,93, e evento 1997/98 com 9 meses de atraso | **Não detectado** (15/15) |
| A4. 2 °C somados a todas as leituras de 2026 no aeroporto | **Não detectado** (15/15) |
| A5. Limiar P90 calculado com 1961–1990 em vez de 1991–2020, com a análise refeita | Detectado, mas só porque o teste fixa a sequência em 16 noites |

- **Cálculo de verdade:** só as anomalias do ERA5 (ano, novembro e dezembro), o viés GSOD–IEM e a comparação do UTCI com o HTML bruto.
- **Valor fixo ou comparação de duas saídas do mesmo script:** extremos, defasagem, chuva de 2024 e identidade da decomposição. Esta última é verdadeira por construção.
- O teste de extremos exige que as noites passem do dobro dos dias. Isso testa a conclusão, não o cálculo.
- **Correção:** recalcular nos testes, a partir das séries, posições, P90/P95, sequências (ERA5 e aeroporto), tendência, correlações, tabela de eventos e parcelas. Incluir os meus cinco erros na suíte de mutação. Não chamar a suíte de "independente".

### Item 2. Normal, anomalias e posições: APROVADO_COM_RESSALVA

| Indicador (ERA5, 01/01 a 22/12, 87 anos) | Report | Auditoria |
| :--- | :---: | :---: |
| Temperatura média | +0,31 °C, 9º | +0,306 °C, 9º |
| Máxima | +0,16 °C, 14º | +0,159 °C, 14º |
| Mínima | +0,43 °C, 4º | +0,426 °C, 4º |
| Noites acima do P90 | 126, 2º | 126, 2º |
| Noites acima do P95 | 94, 2º | 94, 2º |
| Maior sequência de noites | 16, 3º | 16, 3º |

A janela é igual em todos os anos: 01/01 a 22/12 no ERA5 e 01/01 a 28/12 no aeroporto, sem 29 de fevereiro. Trocar a janela do aeroporto para 22/12 não muda as posições de média, máxima e mínima (5º, 14º e 2º).

- **[Relevante] R1. "Ano inteiro" e "média anual" não são os termos certos.** Faltam 9 dias. A posição ainda pode mudar: simulei os dias restantes com média entre 27,4 e 29,0 °C, e 2026 fecharia entre 7º e 9º, contra os anos completos. O 1º lugar está fora de alcance. **Correção:** usar "de 1º de janeiro a 22 de dezembro" e "posição provisória" no resumo, na tabela de decomposição ("jan–dez/26") e nas propostas 04 e 12.
- **[Menor] M1.** `eventos_el_nino_mensal.csv` traz 60,8% da chuva normal em dezembro de 2026, porque compara 22 dias com o mês cheio. O valor correto, 103,6%, está em `anomalias_mensais_2026.csv`.

### Item 3. Aeroporto (SBFZ): REPROVADO

**[B1, bloqueante] As posições do aeroporto não se sustentam.** O report fala em "1º lugar" e "recorde da estação" em "40 anos válidos". Não avisa no resumo que faltam 1998, o ano mais quente do ERA5, e o bloco 2000–2004. Também ficam fora 1973–75, 1977–79, 1992 e 1997.

O dado de 1998 estava na pasta do projeto, no GSOD, que é a mesma estação:

| Ano | Noites acima do P90 (limiar do IEM) | Dias medidos | Mínima média* |
| :---: | ---: | ---: | ---: |
| **1998** (GSOD) | *[retirado]* | *[retirado]* | *[retirado]* |
| 2006 (GSOD) | *[retirado]* | *[retirado]* | *[retirado]* |
| 2026 (IEM) | 77** | 362 | 25,5 °C |

*Média dos 12 meses. **77 no meu cálculo com dia do ano corrido; 76 com o calendário de 365 dias do report, que também reproduzi. Para 2006, o IEM dá 76 noites e o GSOD, menos: o GSOD tende a contar menos, o que torna a comparação com 1998 conservadora.

- Mesmo com bem menos dias na janela, 1998 supera 2026 com folga. Logo, "1º lugar" em noites quentes é falso para a estação.
- Pela mínima, 2026 passa de 2º para pelo menos 3º. Pela média, também perde uma posição.
- A sequência de 14 noites não pode ser chamada de recorde. Em 1998 houve uma sequência parecida, com muitos dias sem medição.
- **Termômetro em graus inteiros:** desde 2010, cerca de 97% a 100% das leituras do IEM vêm arredondadas. A regra "maior que o P90" perde os empates: a média da base dá 21 noites, quando deveriam ser cerca de 36. Com "maior ou igual", 2026 iria de 76 para 204 noites. O número absoluto depende da regra, e o empate com 2006 não tem significado.
- **Deriva:** a diferença anual para o ERA5 foi de −0,40 °C em 2011 a +0,65 °C em 2026; na base 1991–2020 a média é +0,38. Assim, cerca de 0,27 dos +0,60 °C de anomalia do aeroporto vêm da mudança dessa diferença. Isso pode ser sensor, entorno ou aquecimento local que o ERA5 não vê. Não dá para separar.

**[Relevante] R2. Não há "confirmação independente".** GSOD e IEM são o mesmo termômetro (diferença de −0,004 °C, r = 0,992). O acordo entre eles valida a leitura dos arquivos, não o clima. A tabela da seção 1 e a docstring do script `05` usam a expressão "independente".

**Correção:** retirar "1º lugar" e "recorde" do aeroporto do resumo, da seção 2 e do fato 05. Texto possível: "No aeroporto, 2026 também teve muitas noites quentes, mas a série tem falhas e mudanças; 1998 teve mais."

### Item 4. Tendência: APROVADO_COM_RESSALVA

Os valores conferem, e a autocorrelação anual do ERA5 é quase nula (0,06). O intervalo não muda.

| Período | ERA5 média (°C/década, IC 95%) | Aeroporto média |
| :--- | :---: | :---: |
| 1940–2026 | +0,125 [+0,102; +0,147] | |
| **1940–1978** | **+0,012 [−0,049; +0,073]** | |
| 1979–2026 | +0,146 [+0,093; +0,198] | |
| 1976–2026, mesmos 40 anos | +0,159 [+0,109; +0,208] | +0,048 [−0,090; +0,185] |

- **[Relevante] R3. "Fortaleza aqueceu a +0,125 °C por década" é forte demais.** É uma célula de ~28 km de um modelo, parte sobre o mar. No aeroporto, a média não tem tendência clara, e a máxima vai no sentido oposto (−0,10 contra +0,20 no ERA5 nos mesmos anos). As mínimas concordam: +0,18 no aeroporto e +0,15 no ERA5.
- **"Acelerando" não está demonstrado.** Os intervalos de 1940–2026 e 1979–2026 se sobrepõem. O que os dados mostram é estabilidade até 1978 e alta depois. A mudança coincide com a entrada em massa dos satélites na reanálise, e o report não avisa.
- O report chama o ERA5 de "base homogênea" e diz que o viés "é estável no tempo". Isso não foi testado.
- O texto omite que, no ERA5, a máxima sobe mais (+0,138) do que a mínima (+0,090), o contrário da ênfase nas noites.
- **Correção:** "Na reanálise ERA5, a área de Fortaleza aqueceu cerca de 0,15 °C por década desde 1979. O termômetro do aeroporto não confirma isso para a média e as máximas."

### Item 5. Defasagem e "auge em 2027": REPROVADO

**[Relevante] R4. Os valores p ignoram a autocorrelação.** Recalculei:

| Par (defasagem de 4 meses) | r | Variância explicada | n usado | n efetivo | p do report | p corrigido |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Média × ONI | 0,369 | 14% | 908 | 204 | 1,2×10⁻³⁰ | 5,6×10⁻⁸ |
| Média × RONI | 0,328 | 11% | 908 | 207 | 2,9×10⁻²⁴ | 1,4×10⁻⁶ |
| Mínima × ONI | 0,404 | 16% | 908 | 199 | 5,9×10⁻³⁷ | 3,2×10⁻⁹ |

A ligação é real: nenhuma de 3.000 séries simuladas a igualou, mesmo procurando a melhor entre 13 defasagens. Mas ela explica só de 11% a 16% da variação mensal. O pico é largo: a melhor defasagem fica entre 3 e 5 meses com ONI e entre 3 e 6 com RONI. "Exatamente 4 meses" não se sustenta.

**[B3, bloqueante] Seleção conveniente dos "três clássicos".** O ERA5 cobre 1940–2026, mas o report só mostra quatro eventos e resume três. Todos os que chegaram a ONI de 1,5 (sem tendência, mesmo critério do report):

| Evento | Pico ONI / RONI | Maior anomalia em Fortaleza | Atraso | Meses ≥ +0,5 °C | Jan–jun do ano seguinte |
| :--- | :---: | :---: | :---: | :---: | :---: |
| 1957/58 | 1,69 / 1,89 | +0,96 | 5 meses | 7 | +0,72 |
| **1965/66** | 1,82 / 1,99 | +0,67 | 9 meses | **1** | **−0,19** |
| **1972/73** | 1,84 / 1,97 | +0,59 | 11 meses | **2** | **−0,11** |
| 1982/83 | 2,14 / 2,40 | +0,96 | 3 meses | 5 | +0,64 |
| **1991/92** | 1,54 / 2,12 | +0,11 | sem pico | **0** | **−0,22** |
| 1997/98 | 2,37 / 2,28 | +1,47 | 4 meses | 7 | +1,12 |
| 2009/10 | 1,50 / 1,50 | +1,13 | 3 meses | 6 | +0,79 |
| 2015/16 | 2,59 / 2,25 | +0,85 | 3 meses | 5 | +0,43 |
| **2023/24** | 1,99 / 1,42 | +1,03 | **1 mês** | **1** | +0,39 |

- O padrão "pico 3 a 5 meses depois, com 5 a 7 meses de calor" aparece em 5 de 9. Em 3 de 9, o primeiro semestre seguinte foi mais frio que a tendência.
- 1991/92 tem RONI de 2,12, quase igual ao atual, e não mostrou calor. A erupção do Pinatubo, em 1991, pode ter pesado (INFERIDO).
- 2023/24 durou 1 mês pelo critério do report. O texto principal cita "8 meses", que é outro critério, sem descontar a tendência.
- O corte "RONI ≥ 2,25" é exatamente o menor valor entre os três escolhidos.

**Correção:** mostrar os 9 eventos, com regra definida antes. Trocar a resposta 3 por: "Em 5 de 9 El Niños fortes, o maior calor veio de 3 a 5 meses depois do pico do Pacífico. Isso pode ocorrer entre janeiro e maio de 2027, mas não é certo." Rever também a "implicação prática" da seção 5, a síntese da seção 4 e o fato 10.

### Item 6. Decomposição: REPROVADO

As contas conferem. Não há problema sério de colinearidade: a correlação entre tempo e índice é 0,01 (ONI) e −0,18 (RONI).

**[B2, bloqueante] A parcela do El Niño em out–dez vem de juntar todos os meses.** O modelo supõe o mesmo efeito o ano todo. Medido por trimestre, com defasagem de 4 meses e IC por sorteio de anos:

| Trimestre | Efeito por 1 °C de ONI | Efeito por 1 °C de RONI |
| :--- | :---: | :---: |
| Jan–mar | +0,18 [+0,09; +0,27] | +0,17 [+0,07; +0,27] |
| Abr–jun | +0,25 [+0,17; +0,33] | +0,25 [+0,15; +0,33] |
| Jul–set | +0,16 [+0,05; +0,26] | +0,11 [0,00; +0,24] |
| **Out–dez** | **+0,06 [−0,03; +0,13]** | **+0,02 [−0,08; +0,10]** |

| Parcela do El Niño em out–dez/2026 (total: +0,79 °C) | ONI | RONI |
| :--- | :---: | :---: |
| Report (todos os meses juntos) | +0,32 (40%) | +0,21 (27%) |
| **Auditoria (só out–dez)** | **+0,10 [−0,06; +0,23]** | **+0,02 [−0,10; +0,13]** |
| Parte sem explicação, auditoria | +0,43 | +0,50 |

Ou seja: no histórico, o El Niño quase não aparece no calor de Fortaleza em out–dez. O efeito aparece de janeiro a junho. O report conclui que o El Niño "passou a somar peso no fim de 2026", e isso não se sustenta. A maior parte do salto fica sem explicação.

- **[Relevante] R5.** A defasagem foi escolhida nos mesmos dados usados para estimar o efeito, e o intervalo não inclui essa escolha. Com ONI, a parcela vai de +0,15 (6 meses) a +0,41 (2 meses), sem que o ajuste mude quase nada (R² de 0,45 a 0,46).
- **[Relevante] R6.** Dos 0,46 de R², 0,38 já vêm só da tendência. O resíduo tem autocorrelação de 0,64 de um mês para o outro, e o bloco de 12 meses pode ser curto.
- **ONI ou RONI:** o ONI sobe junto com o aquecimento dos oceanos. O RONI desconta isso e é o índice oficial atual. Usar RONI como principal e ONI como sensibilidade.
- **Causa:** a seção 3 avisa bem que não é atribuição. O resumo contradiz o aviso com "responde por", "porque o primeiro semestre teve La Niña" e "o El Niño passou a somar peso". A sigla técnica no parêntese não resolve para o leitor comum.

**Correção:** estimar por estação do ano ou retirar os percentuais de out–dez. Texto possível: "Cerca de 0,3 °C combina com o aquecimento de longo prazo. O resto do calor do fim do ano não conseguimos explicar com segurança."

### Item 7. Chuva: APROVADO_COM_RESSALVA

| Quadra fev–mai | Funceme, postos (007) | Aeroporto, GSOD (005) | ERA5 (005) |
| :---: | :---: | :---: | :---: |
| 1983 | 59% (1 posto) | *[retirado]* | 47% |
| 1998 | 63% | sem dado | 45% |
| 2016 | 92% (−8%) | *[retirado]* | 75% |
| 2024 | 165% (+65%) | *[retirado]* | 195% |
| Média da base | 1.080 mm | *[retirado]* | 705 mm |

Os números do 005 conferem. As diferenças vêm de três coisas:

- **Lugar e método:** o ERA5 é um modelo de célula grande e acerta mal a chuva local. A correlação com os postos é 0,81.
- **Aeroporto subestimado:** em 2010–2025, o GSOD registrou bem menos chuva que os postos. No conjunto das quadras, há muitos dias com a marca "I", de chuva não informada que pode ter ocorrido, e com "H", de chuva parcial. O script soma como zero ou como total completo. A correlação com os postos é menor que a do ERA5.
- **Outra versão do ERA5 no 007:** o arquivo do 007 traz 1.152 mm em 2024, e o 005 traz 1.377 mm. O 007 consultou outro ponto e não fixou `models=era5`. É a causa provável (INFERIDO).

**[Relevante] R7. Para o público deve valer a média dos postos da Funceme**, como no 007. São medições na cidade, em vários pontos. O 005 deve citar o 007 e deixar ERA5 e aeroporto só no método. Hoje, um leitor vê 2024 como +65%, +45% ou +95%.

**[Menor] M2.** A correlação de −0,183 (p = 0,0014) usa 304 meses como se fossem independentes. Por quadra inteira (76 anos): −0,24 com RONI (p = 0,04) e −0,20 com ONI (p = 0,09). O 007 publica −0,25. A leitura "fraca" continua certa. "O peso decisivo do Atlântico" não foi medido aqui: citar a fonte do 007 ou marcar INFERIDO.

### Item 8. UTCI: APROVADO_COM_RESSALVA

| Valor | Confere? | Fonte |
| :--- | :---: | :--- |
| 45,3 °C em 15/03/2026, Mucuripe e Benfica | Sim | Dados embutidos no painel; maior de 01/01 a 28/12 |
| 42,5 °C em 18/12/2026, Pf/ Caça e Pesca | Sim | Idem; estação medida só desde 20/11 |
| 42,7 °C em 29/12, Aerolândia, 10h53 | Sim | Painel, dia parcial, nível Emergência |
| 42,18 °C, Conjunto Esperança | Sim | Relatório técnico, p. 9: "maior UTCI **horário**", set/2025 a ago/2026 |

**[Relevante] R8. A divergência tem explicação na fonte, e o report não a achou.** A página de metodologia do Observatório, já coletada no projeto, diz: "O valor de agora e a máxima registrada no dia vêm das leituras de 10 minutos" e "Os níveis, o histórico e os rankings usam a média de cada hora encerrada". Portanto, 45,3 é compatível com pico de 10 minutos, e 42,18 é média de uma hora. Os dois não se comparam. O site não nomeia o campo `maxima` do arquivo, então resta confirmar com o Ipplan. **Correção:** explicar isso no texto e não comparar 45,3 °C com os limites de 38 e 40 °C, que valem para horas.

**[Relevante] R9. O pico em "fevereiro, março e abril" está afirmado com força demais.**

- **INMET 2015–2022:** 73 de 109 horas em março e abril confere. Mas 77 das 109 horas (70,6%) são de 2020, segundo o próprio Protocolo. O report omite isso; o 008 informa.
- **Rede de 2026, máximas do painel:** abril **não** é pico. A mediana de abril é 38,6 °C, abaixo de janeiro (41,2), dezembro (40,0) e novembro (39,4). Dias com pico de 40 °C ou mais: janeiro 80%, fevereiro 76%, março 69%, dezembro 51%, **abril 19%**.
- **Rede, média horária (relatório, p. 8–9):** março 39,64, fevereiro 39,43, abril 38,83, janeiro 38,65 e dezembro 38,64. Abril fica quase igual a janeiro.
- **ERA5:** é "temperatura aparente", outro índice. Não vale como terceira prova independente de UTCI, como diz o fato 15.
- A favor: o relatório técnico tem climatologia do INMET 2014–2025 com pico em abril, março e fevereiro. Usa radiação simplificada, mas é a base mais longa. O report não a cita.
- "11 estações constantes" não procede: em março há 10, porque Messejana não tem dado e Dom Lustosa tem 17 dias.

**Texto coerente com o 008:** "Os picos mais fortes de 2026 foram em fevereiro e março. Dias de calor forte também foram comuns em dezembro e janeiro. É um ano só de rede." A "umidade alta e vento fraco" como explicação é plausível, mas INFERIDA.

**[Menor] M3.** O total "21 estações" é do painel; o histórico tem 20. O report já informa.

### Item 9. NOAA e Painel El Niño: REPROVADO (só por B4)

Conferi no original as 7 linhas da tabela: probabilidades, força, mediana e faixa de 90%. **Todas batem.** Também batem: Niño-3.4 +2,3, Niño-3 +3,6, Niño-1+2 +5,0, "maior que 81%", "1 em 4" para +2,5 °C, e 100%, 79% e 19% do Painel nº 6. Baixei ONI e RONI de novo: idênticos aos do projeto.

**"Maior valor da série" do ONI: verdade.** Set–nov/2026 tem 2,73; o segundo é nov–jan/2015–16, com 2,59. No RONI, 2,15 fica abaixo dos picos de 1983 (2,40), 1997 (2,28) e 2015 (2,25). O report diz as duas coisas, mas o resumo deveria trazer logo que, no índice oficial atual, não é recorde.

**[B4, bloqueante] "O primeiro semestre teve La Niña" é falso.**

| 2026 | DJF | JFM | FMA | MAM | AMJ | MJJ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| ONI | −0,39 | −0,21 | +0,11 | +0,46 | **+0,95** | +1,39 |
| RONI | −0,91 | −0,76 | −0,44 | −0,04 | +0,49 | +0,97 |

O limite de La Niña é −0,5. Pelo RONI, ela só aparece até jan–mar. Pelo ONI, nenhum trimestre de 2026 chega lá. O Painel nº 6 registra El Niño já em junho. O fato 04 ("fev–mai/2026 teve La Niña") também está errado. **Correção:** "2026 começou com um resto de La Niña, que acabou perto de março."

**[Menor] M4.** O resumo atribui o boletim a "INMET/INPE/FUNCEME". A Funceme participa da previsão sazonal, mas não assina o boletim. "Contribuição da Funceme" cabe; autoria, não.

### Item 10. LST contra sensação térmica: APROVADO_COM_RESSALVA

O valor existe (relatório técnico, p. 8). Ele mede se, em **260 pares** de passagem do satélite e hora de estação, os pontos com superfície mais quente também tinham UTCI maior. A resposta foi: quase nenhuma relação de ordem.

**[Relevante] R10. "Provando" está errado.** Correlação perto de zero em 260 pares não prova que são fenômenos distintos. São 11 estações, num horário fixo de passagem do Landsat, com radiação modelada para campo aberto. O mesmo parágrafo mostra ρ de 0,416 entre LST e temperatura radiante e 0,318 entre LST e ar, e o report omite. LST e UTCI são distintos por definição, não por causa desse número. O relatório diz "reforça". **Correção:** "Nos 260 pares analisados pela Prefeitura, a temperatura da superfície quase não acompanhou a sensação térmica. Por isso não usamos uma no lugar da outra."

### Item 11. Direito de uso: REPROVADO

**[B6, bloqueante]** `raw/` está fora do git, mas `series/`, `analise/` e `auditoria/` não estão. Um `git add` publicaria tudo. O manifesto ainda chama 107 arquivos do GSOD de "domínio público". O [leia-me da NOAA](https://www.ncei.noaa.gov/data/global-summary-of-the-day/doc/readme.txt) diz que, para locais fora dos EUA, os dados ou produtos derivados não devem ser fornecidos a outros usuários nem usados para reexportação de serviços comerciais.

Esta é uma triagem de auditoria. A decisão é do Legal Gate.

| Arquivo | Situação | Motivo |
| :--- | :--- | :--- |
| `series/era5_sbfz_diario.*`, `era5land_pici_diario.*` | **Pode, com condição** | CC BY 4.0, com crédito e aviso de alteração. API gratuita da Open-Meteo só para uso não comercial |
| `series/gsod_sbfz_diario.*`, `gsod_inmet82397_diario.*` | **Não pode** | Restrição da NOAA para fora dos EUA |
| `series/iem_sbfz_diario.*` | **Depende de licença** | Não consegui ler os termos: `mesonet.agron.iastate.edu` não respondeu em duas tentativas |
| `series/inmet_a305_diario.*` | **Depende de licença** | Licença não encontrada; a página do INMET deu erro 500 hoje |
| `series/ghcnd_82397_diario.*`, `ghcnd_escola_reg_diario.*` | **Depende de licença** | "Domínio público" sem prova no manifesto; dado de origem brasileira |
| `analise/pmf_utci_diario_2026.csv` | **Não pode** | Cópia integral da base diária da Prefeitura, sem licença de reuso |
| `analise/pmf_utci_estacoes_2026.csv` | **Depende de licença** | Resumo por estação da mesma base |
| `analise/sazonalidade_utci_vs_clima.csv` | **Depende de licença** | Junta UTCI municipal e ERA5; separar as colunas do ERA5 |
| `analise/enso_oni_roni_mensal.csv` | **Pode** | NOAA/CPC, domínio público |
| `analise/correlacao_defasagem_enso.csv`, `extremos_anuais_era5.csv`, `eventos_el_nino_mensal.csv` | **Pode, com condição** | Derivados de ERA5 e NOAA/CPC; levar os créditos |
| `analise/extremos_anuais_iem_sbfz.csv` | **Depende de licença** | Derivado do IEM |
| `analise/anomalias_mensais_2026.csv`, `resultados_principais.json` | **Depende de licença** | Misturam ERA5, IEM, GSOD e UTCI municipal; separar por fonte |
| `auditoria/completude_anual.csv`, `vies_*.csv`, `homogeneidade_sbfz_era5.csv`, `mudancas_metadados.csv`, `resumo_series.json` | **Depende de licença** | Só estatísticas; risco baixo, mas derivam de GSOD, IEM e INMET |
| `auditoria/relatorio_entrega_s3b.md`, `resultado_mutacoes.json` | **Não publicar como está** | Trazem caminho local com o nome de usuário do computador |
| `manifesto_fontes.json` | **Pode, após correção** | Corrigir a licença do GSOD |

**Correção:** pôr no `.gitignore`, antes de qualquer commit, `series/` (salvo ERA5), os arquivos `pmf_utci_*`, os derivados pendentes e os dois arquivos com caminho local. O leitor pode regenerar pelos scripts.

### Item 12. Linguagem: REPROVADO

**[Relevante] R11.** O resumo tem 5 blocos longos, com percentil, IC95%, RONI, SBFZ, reanálise e P90. Um morador não consegue usar. Proposta, já com as correções deste laudo:

| Pergunta | Reescrita sugerida |
| :--- | :--- |
| 1. 2026 foi o ano mais quente? | Não. Até 22 de dezembro, foi o 9º mais quente desde 1940, segundo um modelo global do clima. O que chamou atenção foram as noites: 126 foram mais quentes que o normal. Só 2021 teve mais. |
| 2. A culpa é do El Niño? | Não dá para dizer isso. Cerca de 0,3 °C combina com o aquecimento de longo prazo. O calor do fim do ano subiu além disso, e não sabemos explicar todo o resto. |
| 3. Vai piorar em 2027? | Pode. Em 5 de 9 El Niños fortes, o maior calor em Fortaleza veio de 3 a 5 meses depois do auge no Pacífico. Nos outros 4, não foi assim. |
| 4. Vai faltar chuva? | O risco de chuva abaixo da média é maior, mas não é certo. Em 2016 choveu quase o normal. Em 2024 choveu 65% a mais. A Funceme divulga a previsão em janeiro. |
| 5. Quando a sensação térmica é pior? | Em 2026, os maiores picos foram em fevereiro e março, com até 45,3 °C ao sol, por alguns minutos. Dezembro e janeiro também tiveram muitos dias fortes. |

Trocar também: "decomposição estatística", "defasagem típica", "pico defasado", "despencou", "dispara" e "3,6 vezes o esperado". Mover SBFZ, IC95%, P95, Theil-Sen e *bootstrap* para o método. Dizer sempre que o UTCI vale para campo aberto, ao sol.

## 3. Status sugerido para os fatos

| Fato | Status sugerido | Condição |
| :--- | :--- | :--- |
| `NOVO-S3B-01` (A305 fora em 2026) | `AUDITADO`, com ressalva | Coordenadas e completude conferidas. A ausência no `2026.zip` foi conferida só pelo manifesto |
| `NOVO-S3B-02` (viés entre fontes) | `AUDITADO`, com ressalva | Dizer que GSOD e IEM são a mesma estação |
| `NOVO-S3B-03` (deriva do aeroporto) | `AUDITADO`, com ressalva | Trocar "não climática" por "mudança na diferença, causa não identificada" |
| `NOVO-S3B-04` (9º e 14º) | `REPROVADO` na redação | Números certos. Corrigir La Niña (B4) e "ano inteiro" |
| `NOVO-S3B-05` (noites quentes) | `REPROVADO` na redação | A parte do ERA5 está certa. Retirar posições do aeroporto (B1) |
| `NOVO-S3B-06` (tendência) | `AUDITADO`, com ressalva | Incluir 1940–1978 e a divergência do aeroporto |
| `NOVO-S3B-07` (ONI e RONI) | `AUDITADO` | |
| `NOVO-S3B-08` (previsões NOAA) | `AUDITADO` | Escrever "81% ou mais", como no boletim |
| `NOVO-S3B-09` (Painel nº 6) | `AUDITADO` | Funceme não é autora do boletim |
| `NOVO-S3B-10` (defasagem e duração) | `REPROVADO` | B3 e R4 |
| `NOVO-S3B-11` (chuva nos El Niños) | `AUDITADO`, com ressalva | Usar os postos da Funceme como valor principal |
| `NOVO-S3B-12` (decomposição) | `REPROVADO` | B2 |
| `NOVO-S3B-13` (fonte do UTCI) | `AUDITADO`, com ressalva | Pendente no Legal Gate |
| `NOVO-S3B-14` (45,3 e 42,5 °C) | `AUDITADO`, com ressalva | Explicar 10 minutos contra média horária |
| `NOVO-S3B-15` (pico fev–abr) | `REPROVADO` na redação | Não são "três fontes independentes"; abril não foi pico nas máximas de 2026; citar o peso de 2020 |

## 4. O que é preciso para a segunda rodada

1. Corrigir B1 a B6 no report, nos fatos, nos testes e no `.gitignore`.
2. Publicar a tabela com os 9 eventos e o efeito do El Niño por trimestre.
3. Reescrever o resumo em frases simples e alinhar chuva e UTCI com os reports 007 e 008.
4. Corrigir o manifesto (licença do GSOD) e retirar os caminhos locais.

## 5. Método e limites desta auditoria

- Trabalhei em cópia fora do repositório. Conferi no fim: scripts e dados do objeto seguem iguais. Só este laudo foi criado.
- Código próprio leu os brutos do ERA5, IEM, GSOD, ONI, RONI e painel. O n efetivo soma as autocorrelações das duas séries até 120 meses. A simulação embaralha as fases do índice, com 3.000 séries. O IC por trimestre sorteia anos, com 3.000 repetições.
- **Não verifiquei:** termos do IEM e do INMET (sites sem resposta), o conteúdo atual do `2026.zip` do INMET, o cálculo interno do UTCI municipal e a causa da deriva do aeroporto.
- A comparação de 1998 usa GSOD, e a de 2026 usa IEM. É a mesma estação, com regra diária um pouco diferente: o GSOD dá mínimas 0,07 °C menores em média, o que joga contra 1998, não a favor.
- Os testes por trimestre e por evento têm amostra pequena. Eles bastam para mostrar que as conclusões do report não são firmes, não para provar o contrário.

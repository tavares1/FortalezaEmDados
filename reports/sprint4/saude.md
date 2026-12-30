# Que doença vem com a água, e quando?

> **RASCUNHO.** Feito e corrigido por agente de IA (frente `saude`, capítulo 5). Faltam nova auditoria, revisão jurídica e de profissional de saúde. Não é orientação médica.
> Dados coletados em 29/12/2026 (hora local; manifesto em UTC: 2026-12-30). Números, fontes e limites: [`fichas.json`](../../data/sprint4/saude/fichas.json).

**Resposta curta:** diarreia, dengue, chikungunya e leptospirose se concentram de fevereiro a maio, e dengue e chikungunya seguem altas em junho. Escorpião pede cuidado o ano inteiro.

## As fichas

**1. Mais da metade dos registros cai de fevereiro a maio.** Se fossem iguais o ano todo, seriam 33%. Médias de 2015 a 2025:

| Doença | De fevereiro a maio | Menor e maior ano | Só em junho | Mês mais alto, na média |
| :--- | ---: | :---: | ---: | :--- |
| Dengue | 56,6% | 31,9% a 82,8% | 12,2% | Abril |
| Leptospirose | 54,3% | 37,5% a 75,0% | 9,9% | Abril |
| Diarreia | 51,4% | 30,8% a 61,6% | 6,9% | Fevereiro |
| Chikungunya | 51,0% | 33,2% a 86,1% | 14,0% | Maio |
| Escorpião | 35,1% | 30,0% a 38,4% | 8,7% | Maio, quase igual aos outros |

É a parte do ano, não o tamanho do problema. Coincidir com a chuva não prova causa. Leptospirose são casos confirmados; o resto, notificados.

**2. Leptospirose é rara, mas grave.** De 2015 a 2024, morreram 59 dos 350 moradores com a doença confirmada: 16,9%, com margem de 13,3% a 21,1%. Nas demais capitais somadas, 10,5% (cerca de 12% sem Rio Branco); no Brasil, 9,0%. Rio (17,9%), Belém (17,8%) e Salvador (17,1%) são parecidos.

**3. O atendimento registrado vem 6 dias ou mais depois do primeiro sintoma,** em metade dos casos. Nas demais capitais, a mediana é 5. Pode não ter sido a primeira busca por ajuda: em 90,9% dos internados com as duas datas, a do atendimento é a da internação.

**4. O calor não aparece nos registros de morte.** Nenhuma das 50.861 mortes de moradores, de 2023 a 2025, traz os códigos T67 ou X30. Em outras 14 capitais, as dos estados que baixamos, foram menos de 10 em 748.316. Nesse ritmo, o esperado aqui seria menos de 1: o zero de Fortaleza não é diferente do resto.

**5. Escorpião é cuidado do ano inteiro** (tabela). O ano de 2017 saiu da conta: setembro tem 12 registros, contra mais de 200 nos meses vizinhos.

**7. Nota de método.** Em 2025, todos os 4.067 registros do painel público de diarreia vieram de hospitais. Os postos podem registrar em outro sistema.

A ficha 6 foi retirada na auditoria.

## Leptospirose: o que muda conforme a conta

- **A diferença para o Brasil diminuiu.** De 2015 a 2019, morreram 21,2% aqui e 8,7% no país; de 2020 a 2024, 12,8% e 9,3%.
- **Aqui, mais casos são internados.** Quando comparamos só internados, a diferença é menor e quase some depois de 2019.
- **Três anos pesam:** 2016, 2018 e 2019 puxam a proporção para cima.
- **Outro caminho confirma a gravidade.** O registro de mortes traz mais de 60 por leptospirose; o de casos, 59.
- Isso não mostra atendimento pior. Casos leves podem não ser achados.

## O que contraria a frase central

- **Quem morreu não foi atendido mais tarde:** mediana de 5 dias, contra 6 dos demais. Casos graves podem procurar ajuda antes.
- Não achamos, nesta frente, um caso seguro de proteção que funcionou na hora.
- Nenhuma ficha mede se o serviço estava aberto ou perto. **O capítulo mostra quando se preparar, não que a proteção falhou.**

## O que o SIMDA mostra

- **Quem notifica leptospirose:** hospitais estaduais, 66,0% (875 de 1.326 notificações, 2015 a 2025); hospitais municipais, 14,4%; UPAs, 7,0%; postos, 1,6%. Não mostra aonde a pessoa foi primeiro.
- **Diarreia:** quem informa mudou, e isso cria altas e quedas falsas. Em 2023, a tela por serviço soma 497 registros, e a tela por mês, 2.260. Não serve para tendência nem total.
- **Leptospirose:** quase o mesmo total de casos confirmados no SIMDA e no SINAN, de 2015 a 2024. Usamos o SINAN, que permite comparar cidades.

## Recados oficiais

1. **Enchente:** evite água e lama; na limpeza, use botas e luvas de borracha. [Leptospirose](https://www.gov.br/saude/pt-br/assuntos/saude-de-a-a-z/l/leptospirose)
2. **Suspeita de leptospirose:** procure um serviço de saúde em qualquer fase e conte que teve contato com situação de risco. O antibiótico é indicado em qualquer fase da doença e costuma funcionar melhor na primeira semana. Não se automedique. (mesma página)
3. **Diarreia:** lave as mãos e trate a água de beber. Criança ou idoso com diarreia deve ser atendido com urgência. [Diarreia](https://www.gov.br/saude/pt-br/assuntos/saude-de-a-a-z/d/dda)
4. **Mosquito:** vede caixas-d'água e retire recipientes que virem criadouro. [Dengue](https://www.gov.br/saude/pt-br/assuntos/saude-de-a-a-z/d/dengue)
5. **Escorpião:** feche o lixo e ponha telas nos ralos. [Escorpiões](https://www.gov.br/saude/pt-br/assuntos/saude-de-a-a-z/a/animais-peconhentos/acidentes-por-escorpioes)
6. **Calor com confusão, convulsão ou desmaio:** ligue 192 e comece a resfriar a pessoa. Não dê líquido a quem está confuso ou inconsciente. [Calor](https://www.gov.br/saude/pt-br/assuntos/noticias/2026/dezembro/ministerio-da-saude-alerta-para-aumento-do-calor-e-reforca-medidas-de-protecao-para-o-ano-novo)

## Como foi feito

Em [`scripts/sprint4/saude`](../../scripts/sprint4/saude/): `01_coletar.py`, `02_calcular.py`, `03_fichas.py` e `testar.py`, que refaz as contas por outro caminho e confere cada número das fichas e deste texto. **Licença:** não confirmada para DATASUS e SIMDA.

## O que ocultamos

Nas tabelas, `<10` marca contagens de 1 a 9 e "oculto" marca o número que deixaria refazer essa conta. O zero fica. São totais da cidade, com risco baixo; o corte é cautela. Por isso não publicamos as mortes por ano nem as mortes entre internados. O teste procura vazamentos por subtração, porcentagem e comparação entre tabelas.

## O que mudou depois da auditoria

- Corrigido: hospitais estaduais fazem 66,0% das notificações de leptospirose, não 94,8%.
- Retirada a ficha 6 e seu arquivo; recortes por idade ou exposição com menos de 10 pessoas foram ocultados.
- Reescritas as fichas 1, 2, 3 e 7; as fichas 4 e 5 ganharam limites.
- O teste agora lê os números das frases e do report.

## O que investigar na Sprint 5

- Quantas internações por doença da água e quanto custaram, por mês (SIH).
- Mortes por todas as causas nos dias mais quentes, já que o código de calor não aparece.
- Por que a letalidade da leptospirose parece menor depois de 2019.
- Doenças respiratórias e a base completa de diarreia.
- Hepatite A depois de 2023, só com grupos grandes.

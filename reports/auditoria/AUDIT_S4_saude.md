# Auditoria de dados: frente `saude`

**Auditor:** Claude Opus 5.6, sessão nova. **Construtor:** Claude (versão não registrada no manifesto). Independência parcial.

## Veredito geral: `REPROVADO`

O valor principal das sete fichas bate com o meu recálculo. Reprovo por B1 e B2.

## Ficha por ficha

| Ficha | Veredito | Meu cálculo | Correção pedida |
| :--- | :--- | :--- | :--- |
| 01 Temporada | Ressalva | Diarreia, 51,4%; junho tem 14,0% da chikungunya | R1 |
| 02 Letalidade | Ressalva | 59 em 350: 16,9% | R2 |
| 03 Dias até o atendimento | Ressalva | Mediana 6; 107 de 350 passam de 7 dias | R3 |
| 04 Calor | Aprovada | 0 em 50.861; outras 14 capitais, menos de 10 em 748.316 | M1 |
| 05 Escorpião | Aprovada | 35,1% sem 2017; 35,7% com 2017 | M2 |
| 06 Hepatite A | **Reprovada** | A conta bate; a regra e a interpretação, não | B2 |
| 07 Painel de diarreia | Ressalva | 4.067 de 4.067 | R5 |

## Bloqueantes

**B1. "Hospitais estaduais, 94,8%" está errado.** O script só soma linhas "TOTAL" e perde hospital municipal, UPA, posto e particular. Corrija `leptospirose_quem_notifica.csv` e escreva:
> "Quem notifica leptospirose: hospitais estaduais, 66,0% (875 de 1.326 notificações, 2015 a 2025); hospitais municipais, 14,4%; UPAs, 7,0%; postos, 1,6%."

**B2. Idade com menos de 10 pessoas.** Na ficha 06, no report, em `hepatite_a_idade.csv` e em `resultados.json`. E "uma proteção que chegou antes" sugere causa: em 2023, a faixa de 10 a 19 anos, quase toda velha demais para a vacina de 2014, também quase não teve casos. **Corte a ficha.** No anexo, se ficar:
> "De 2007 a 2013, 311 dos 417 casos de hepatite A eram de menores de 20 anos; de 2014 a 2023, 14 de 68. Não sabemos o motivo."

## Relevantes

**R1.** "A temporada é de fevereiro a maio" pode tranquilizar demais em junho.
> "Mais da metade dos registros do ano se concentra, em média, de fevereiro a maio: diarreia, 51,4%; dengue, 56,6%; chikungunya, 51%; leptospirose, 54,3%. Dengue e chikungunya seguem altas em junho."

**R2.** A frase omite que Fortaleza está acima das demais capitais somadas: 16,9% contra 10,5% (12,4% sem Rio Branco); entre internados, a diferença tem o mesmo sentido (valores ocultados). O limite cita só 2020 a 2024, quando a diferença entre internados some.
> "Leptospirose é rara, mas grave: de 2015 a 2024, morreram 59 dos 350 moradores com a doença confirmada, cerca de 17 em cada 100. Nas demais capitais somadas, foram 10 a 11; Rio, Belém e Salvador têm proporção parecida com a daqui."

No report, no lugar de "não se sustenta": "a diferença aparece de 2015 a 2019 e quase some de 2020 a 2024".

**R3.** "Só foi atendida" diz mais que o dado. Em 89,7% dos internados, essa data é a da internação.
> "Em metade dos casos confirmados de leptospirose, o atendimento registrado na ficha ocorreu 6 dias ou mais depois do primeiro sintoma; nas demais capitais, a mediana é 5. Pode não ter sido a primeira busca por ajuda."

**R4.** Pode desanimar quem passou de uma semana. A página citada diz mais:
> "O antibiótico é indicado em qualquer fase da doença e costuma funcionar melhor na primeira semana, segundo o Ministério da Saúde."

**R5.** Em 2017 havia registros de postos. Limite ao ano:
> "Em 2025, todos os 4.067 registros do painel público de diarreia vieram de hospitais. Os postos podem registrar em outro sistema."

**R6.** O teste não lê os números das frases (veja abaixo).

**R7. Outros CSVs com menos de 10 pessoas:** em `leptospirose_exposicao.csv`, oculte "Plantio ou colheita"; em `diarreia_gravidade.csv`, oculte `menores_de_5_pct` de 2022 ou junte 2021 e 2022.

## Menores

- **M1.** Diga que as 14 capitais são as dos estados baixados.
- **M2.** Ponha a retirada de 2017 no limite da ficha 05.
- **M3.** Registre o modelo construtor no manifesto.

## Caso contrário

Ficha 04, a mais forte: incluí Brasília, Goiânia, Campo Grande, Palmas e Curitiba. Zero em 135.794 mortes. Resistiu.

## Testes e fontes

`testar.py`: 423 conferências, 0 divergência; 7 de 7 erros do construtor pegos. **Dos meus 9, nenhum:** cinco em textos do `fichas.json` e quatro em CSVs.

Baixei de novo 8 arquivos do DATASUS e do SIMDA: SHA-256 idêntico. Os links do report abrem. Licença e consulta anotadas. Sem dado pessoal, caminho local ou nome de usuário.

## Serve à história?

Sim, com 01, 02 e 04. Cortaria a 06 e levaria a 07 para a nota de método. Os recados seguem as páginas oficiais; falta revisão de profissional de saúde.

> **Nota da coordenação, 30/12/2026:** contagens de saúde de 1 a 9 foram ocultadas neste laudo depois da checagem jurídica. Nada mais mudou.

# Auditoria S4: frente `dados`

**Auditor:** Claude (Opus 5.6). **Construtor:** Claude. Mesmo modelo: a independência é parcial. Consulta: 29 e 30/12/2026.

## Veredito geral: `APROVADO_COM_RESSALVA`

As contas estão certas. Nenhum bloqueante; quatro relevantes.

**Meu caminho:** população e renda por setor do Censo, repartidas pelos endereços, sem usar os hexágonos (2.426.278 moradores).

## Fichas

| Ficha | Veredito | Meu cálculo (1 km) | Correção |
| :--- | :--- | :--- | :--- |
| 01 | Ressalva | Maior renda 24%, menor renda 5% (ficha: 25% e 3%) | R1 |
| 02 | **Cortar** | Média do sorteio 8,3; diferença real 19,5; 7% dos sorteios iguais ou maiores (ficha: 8,8; 22,5; 5,1%) | R2 |
| 03 | Aprovada | Total 87%, menor renda 93%, maior renda 61% (ficha: 87%, 93% e 57%) | M1 |
| 04 | Ressalva | 10,8% (ficha: 11,0%) | R3 |

## Relevantes

**R1. O mapa tem dez pontos; a imprensa só confirma oito instalados.** O Diário do Nordeste (19/11/2024) diz isso, e O POVO (20/11/2024) lista os oito. Faltam Areninha do Pirambu e Praça da Juventude. "Tinham um ponto" afirma mais que o mapa. Com oito pontos, na conta da própria frente, dá 24% e 1%: a conclusão resiste. Frase pedida:

> "Um mapa da Prefeitura de 2024 marcava dez pontos de água na rua. Nos lugares de maior renda, 25% dos moradores estavam a até 1 km de um deles. Nos de menor renda, 3%."

Ressalva curta: "Segundo a imprensa, só oito foram instalados, e saíram em 2024". Levar ao limite: sem os dois pontos da Beira-Mar, os 24% da maior renda caem para 16% no meu cálculo.

**R2. "Explica só parte" é forte demais.** Entre 5% e 7% dos sorteios dão diferença igual ou maior: o acaso não está descartado. Cortar a ficha e pôr no limite da 01:

> "Os pontos foram instalados perto de ciclovias. Em sorteios nessa rede, a diferença média foi menor que a do mapa, mas o acaso não pode ser descartado."

**R3. A 04 generaliza um fim de semana e troca o termo do aviso.** O aviso de outubro fala em "vacinação, entrega de medicamentos e outros serviços". "Atendimentos regulares" está no de dezembro. Frase pedida:

> "No fim de semana, poucos postos abrem. Para 24 e 25 de outubro de 2026, a Prefeitura anunciou 9 dos 134, além de dois só para vacinação. Só 11% dos moradores tinham um dos nove a até 1 km. Contando todos os postos, que abrem em dia de semana, são 87%."

Há outras listas, não usadas:

| Fim de semana | Postos, sem os só de vacina | Até 1 km (conta da frente) |
| :--- | ---: | ---: |
| 7 e 8/3/2026 (O POVO) | 12 | 14,8% |
| 24 e 25/10/2026 (Prefeitura) | 9 | 11,0% |
| 26 e 27/12/2026 (Prefeitura, feriado) | 6 | 9,7% |

Incluir as três. Elas reforçam a ficha.

**R4. Os testes não leem o sentido das frases.** Rodei: saídas OK, diferença máxima de 2,1 pontos, 8 de 8 erros deles pegos, 5 segundos. Dos **meus 5, só 1 foi pego**.

| Erro plantado | Pego? |
| :--- | :--- |
| Cobertura total 2 pontos maior | Sim |
| Ficha 01 com "maior" e "menor renda" trocadas | Não |
| Colunas trocadas em `pontos_agua_x_ciclovias.csv` | Não |
| Limite da 04: 22% vira 62% | Não |
| Força da 02: 5,1% vira 0,1% | Não |

Correção: conferir cada número junto do seu rótulo, também em `limite`, `forca`, no CSV das ciclovias e no relatório.

## Menores

- **M1.** Na 03, pôr no limite que, a 500 m, a cobertura cai para 44%.
- **M2.** `licenca` não cita o IBGE, embora o relatório diga "pendente".
- **M3.** O manifesto não registra o modelo que construiu, regra nova da equipe.
- **M4.** O arquivo de UPAs traz 6; a Prefeitura cita 12.

## Tentativa de derrubar a mais forte

A 03 resiste: a camada consultada hoje tem os mesmos 134 postos e lugares. A 04 também: somar os postos de vacina dá 12%; 20 postos escolhidos para alcançar mais gente dariam 35%.

## Arquivos, links e gente

`fichas.json` bate com texto e CSVs. Os links abriram; o Canal Saúde confirma 7h às 19h, mas recusou uma das tentativas. Não achei dado pessoal, contagem pequena, acusação, caminho local nem nome de usuário. `raw/` está fora do git.

## Serve à história?

Sim: 03 e 04 juntas são o par mais claro da frase central, perto mas fechado. Eu cortaria a 02. **Pendente:** refúgios por horário × população, o cruzamento principal da spec; `refugios.csv` ainda não existe.

# Frente `social`, capítulo 3: quando a ajuda é acionada, e para quem?

> **RASCUNHO.** Corrigido depois da auditoria, sem nova auditoria nem revisão jurídica. Consulta em 29 e 30/12/2026. Só agregados da cidade.

**Em uma frase:** no nível 4 de calor, o protocolo prevê articular a assistência social, mas não diz o que ela deve fazer por quem vive na rua.

## As fichas

Limites e fontes: [`fichas.json`](../../data/sprint4/social/fichas.json).

1. **O protocolo cita, mas não detalha (OBSERVADO).** Quem vive na rua está entre os grupos prioritários (pp. 2 e 8), mas nenhuma ação dos cinco níveis cita esse grupo. O nível 3 fala em "públicos prioritários" em geral (p. 28).
2. **Quatro estações no nível 4 (OBSERVADO).** Era o que o painel mostrava em 29/12/2026; bastam duas. Duas marcavam esse nível desde 21/12 ou antes. A imprensa noticiou a entrada em 26/12.
3. **Nenhum dia no nível 5 em 2026 (CALCULADO).** É o nível das tendas e da água em pontos públicos. O pico foi de 45,3 °C de sensação térmica; o nível exige mais de 46 °C por 2 horas.
4. **Dois Centros POP, 5 dias por semana, 8 horas por dia (OBSERVADO).** São 10 banheiros com chuveiro. Uma unidade informa não ter acessibilidade. Em 2025, as duas informaram de 2.454 a 3.818 pessoas por mês; o MDS descartou seis desses meses de uma delas.
5. **O pernoite que funciona (OBSERVADO).** As Pousadas Sociais recebem adultos todas as noites, das 20h às 7h, segundo a Prefeitura. Ela anunciou isso para o Carnaval e o Natal de 2026.
6. **Três contagens, três respostas (OBSERVADO).** Censo municipal de 2021: 2.653 pessoas. Cadastro Único de 2021: 3.707. Cadastro de dez/2025: 11.349.

## Quem age em cada nível

| Nível | Quem age, e para quem | Página |
| :--- | :--- | :--- |
| 1 | Escolas mantêm água para alunos; postos verificam se há água | 53, 45 |
| 2 | Prefeitura convida lideranças das ZEIS, como voluntárias | 54 |
| 3 | Mais inspeções em instituições de idosos; mais pausas para água nas escolas | 34, 53 |
| 4 | Saúde articula a assistência social "conforme a necessidade"; postos reforçam a água para quem está em atendimento | 52, 47 |
| 5 | Saúde apoia tendas, água em pontos públicos e inspeção de emergência em asilos, abrigos e creches | 52 |

Mesmo no nível 5, tendas e água dependem da coordenação.

## Quantos dias em 2026

A Prefeitura não publica a série diária do nível da cidade. Piso e teto, de 01/01 a 28/12:

| Nível | Piso | Teto, regra do PDF | Teto, regra do painel |
| :--- | ---: | ---: | ---: |
| 2 ou mais | 98 | 327 | 357 |
| 3 ou mais | 8 | 266 | 345 |
| 4 ou mais | 8 | 132 | 186 |
| 5 | 0 | 0 | 0 |

- **Piso:** 8, se a marca "Desde" do painel for contínua; ele não explica isso. O nível 2 soma os dias de janeiro, fevereiro, março e maio do relatório oficial (p. 9).
- **Teto:** usa o pico de 10 minutos, mas o nível pede horas de calor. Dia anterior sem dado conta como quente.
- **Regras:** para o nível 4, o PDF pede 2 dias quentes antes; o painel pede 3, em janelas de 24 horas que andam, o que afrouxa o teto.
- A simulação oficial, de set/2025 a ago/2026, achou 3 dias no nível 4, com 11 estações. Hoje são 20: mais estações facilitam atingir o nível.
- O protocolo é de novembro. Antes disso, a conta é retroativa.

## O que contraria a frase central

- **À noite:** há pernoite todos os dias.
- **Banho:** no Carnaval de 2026, duas unidades da Higiene Cidadã abririam todos os dias, das 8h às 17h. O aviso de Natal não cita o serviço, o que não prova que fechou.
- **Estação do Cuidado, do Estado:** segundo O POVO, em 2024, abria de segunda a sexta, das 8h às 17h, e no sábado, das 8h às 12h; no domingo, só o banho. As páginas do Estado bloquearam o acesso.
- **Refeitório Social:** o cadastro municipal de 2024 traz sopa diária até 17h30; um aviso de 2025 fala só em segunda a sexta.

A falha que resta é mais estreita. No fim de semana, das 17h30 às 20h, não achamos horário publicado de serviço de porta aberta para essa população. Há abrigos 24 horas, por encaminhamento. O protocolo não cita nenhum desses serviços.

## O que os dados não permitem dizer

- Que a Prefeitura não agiu no nível 4. Segundo a imprensa, a Defesa Civil discutia água e espaços frescos com a assistência social.
- Que sobram ou faltam vagas nas Pousadas. A página oficial cita 240 pernoites, sem data.
- Que a população de rua quadruplicou: censo e cadastro contam diferente.

## Como foi feito

`01_coletar_e_calcular.py` gera tudo a partir dos brutos, listados em `manifesto.json`. `testar.py` refaz os números por outro caminho e confere fichas, CSVs e este texto. Com `--plantar`, 43 de 43 erros foram pegos.

## O que mudou depois da auditoria

- **Ficha 05:** o aviso de 1º de maio era de 2025. São dois feriados de 2026, não três.
- **Ficha 02:** saiu a sequência de dias. **Ficha 07**, da construção, saiu: não mede trabalho ao sol.
- **Fichas 01, 03 e 04:** limites e faixa de atendimentos corrigidos. Entrou a Estação do Cuidado.
- **Discordância:** o auditor achou tetos de 129 (PDF) e 146 (painel). Usamos 132 e 186: dia sem dado pode ter sido quente. O teto do painel é frouxo: o mesmo dia quente pode valer em blocos seguidos. Os dias reais não dá para calcular.
- **Teste:** deixou passar os 10 erros do auditor; foi refeito.

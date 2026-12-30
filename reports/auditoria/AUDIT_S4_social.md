# Auditoria de dados: frente `social`

**Auditor:** Claude Opus 5.6, sessão nova. **Construtores:** Gemini (primeira versão) e Claude Opus 5.6 (fechamento). Independência parcial: mesmo modelo de quem fechou.

## Veredito geral: `REPROVADO`

Reprovo por uma data errada (B1) e uma sequência que a fonte não garante (B2).

| Ficha | Veredito | Meu cálculo | Correção |
| :--- | :--- | :--- | :--- |
| 01 Protocolo | Ressalva | Li as 66 páginas: nenhuma ação cita quem vive na rua, nem por sinônimo | R1 |
| 02 Nove dias | **Reprovada** | De 21/12, 10h, a 29/12, 16h27: 8 dias e 6 horas, em 9 datas | B2 |
| 03 Nível 5 | Ressalva | Pico de 45,3 °C; zero dia confere | R2 |
| 04 Centros POP | Ressalva | 2 unidades, 5 dias, 8 horas, 5 + 5 banheiros | R3 |
| 05 Pousadas | **Reprovada** | Dois feriados de 2026, não três | B1 |
| 06 Contagens | Aprovada | 2.653; 3.707; 1.215; 11.349 | — |
| 07 Trabalho | Aprovada | 46.278 de 70.608 = 65,5%; soma 88.379 | M1 |

## Bloqueantes

**B1. O aviso de 1º de maio é de 2025.** A página traz "29 de Abril de 2025" e "nesta quinta-feira"; em 2026, a data caiu numa sexta. Valor: 2.
> "Quando o Centro POP fecha, há pernoite: as Pousadas Sociais recebem adultos todas as noites, das 20h às 7h, segundo a Prefeitura. Ela anunciou que abririam no Carnaval e no Natal de 2026."

Corrija também período, força, CSV da rede, manifesto e report. Para o banho diário, cite o Carnaval de 2026, que lista duas unidades, não três.

**B2. "9 dias seguidos" depende de uma marca sem definição.**
- **A favor:** Aerolândia marca nível 4 desde 21/12 e Caça e Pesca, desde 12/12. Os picos diários passaram de 40 °C.
- **Contra:** o painel não explica se "Desde" admite interrupção. Em 26/12, o Diário do Nordeste noticiou que a cidade "atingiu" o nível naquele dia. O POVO citou "pelo menos duas" regiões no nível, sem nomear Caça e Pesca.
- **Regra:** o painel é mais exigente (3 dias anteriores, contra 2 no PDF). Não derruba.
- **Palavra:** "deve ser chamada" exagera. O PDF diz "conforme a necessidade", e a Defesa Civil formaliza o nível (p. 32).

> "Em 29/12/2026, o painel da Prefeitura mostrava quatro estações no nível 4; bastam duas para a cidade estar nele. Duas marcavam esse nível desde 21/12 ou antes. Nele, o protocolo prevê articular a assistência social, 'conforme a necessidade'."

Valor: 4 estações. Limite: "A imprensa noticiou a entrada no nível em 26/12; não há série oficial para conferir." No report, corrija a abertura e anote no piso: "8, se a marca 'Desde' for contínua".

## Relevantes

**R1.** Acrescente ao limite (p. 28):
> "O nível 3 prevê medidas para 'públicos prioritários' em geral, sem dizer quais para quem vive na rua."

**R2.** "No máximo 118" não é teto: com a janela móvel do painel, achei 146. Recalcule a coluna e escreva:
> "Para o nível 4, não há série oficial. Pela regra do PDF, foram no máximo 129 dias."

**R3.** A faixa esconde os meses maiores.
> "Em 2025, as duas unidades informaram de 2.454 a 3.818 pessoas atendidas por mês; o MDS descartou seis desses meses de uma delas, por passar do limite de checagem."

**R4.** Falta a Estação do Cuidado, do Estado: sábado, das 8h às 12h; domingo, só banho (O POVO, 2024). Não achei porta aberta das 17h às 20h no fim de semana, mas o cadastro de 2024 traz sopa diária até 17h30.
> "No fim de semana, das 17h30 às 20h, não achamos horário publicado de serviço de porta aberta para essa população. Há abrigos 24 horas, por encaminhamento."

**R5.** O teste não confere datas nem várias colunas dos CSVs.

## Menores

- **M1.** Dê a comparação: na cidade toda, são 40,3%.
- **M2.** "2/2 bebedouro": uma unidade responde "não" em um dos dois campos.

## Testes e fontes

`testar.py` passou; 13 de 13 erros do construtor foram pegos. **Dos meus 10, nenhum:** três em `fichas.json`, dois no report e cinco em CSVs.

Baixei cinco das seis fontes citadas nas fichas: SHA-256 idêntico. O painel devolveu erro 500 em duas tentativas; usei a cópia de 29/12. Licença e consulta anotadas.

## Gente

Nenhum nome, endereço, caminho local ou usuário nos arquivos entregues. O bruto tem endereços e está fora do git.

## Serve à história?

Sim: 01, 04 e 05 corrigida formam o capítulo. Cortaria a 07, que não mede trabalho ao sol.

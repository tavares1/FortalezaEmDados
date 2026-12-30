# Auditoria S4: texto da história

**Auditor:** Claude Opus 5.6, sessão nova. **Construtor:** Claude. Independência parcial. Consulta: 30/12/2026.

## Veredito: `APROVADO_COM_RESSALVA`

Nenhum bloqueante; os números batem com as fichas. R1 a R6 entram antes de publicar.

## Ressalvas

| # | Frase | Achado | Gravidade | Redação proposta |
| :-- | :--- | :--- | :--- | :--- |
| R1 | "Onde a proteção funcionou" (Pousadas e Ancuri; chave `funcionou` no JSON) | Provam anúncio e entrega, não funcionamento | Relevante | "**Uma porta anunciada para toda noite:**" e "**Uma obra entregue antes da chuva:**" |
| R2 | "Para os outros, falta um lugar desses por perto em qualquer dia"; JSON: "Faltam lugares." | Lista incompleta não prova falta. Com os postos, a terça chega a 89% | Relevante | "Para os outros, não achamos um lugar desses a até 1 km. Contando os postos, a terça chega a 89%." JSON: "Na nossa lista, que não é completa, a maioria segue longe." |
| R3 | "Em boa parte da cidade, também faltam lugares" (nos dois) | Mesmo motivo | Relevante | "E, para a maioria, não achamos um lugar coberto, fora o posto, a até 1 km." |
| R4 | JSON: "Ao ligar para o 192, comece a resfriar a pessoa" | Não diz quando ligar | Relevante | "Confusão mental, desmaio ou convulsão no calor: ligue 192 e comece a resfriar a pessoa." (manter o resto) |
| R5 | JSON: "Evite água e lama de enchente…" | Falta buscar atendimento, que está no report | Relevante | Acrescentar: "Se adoecer, procure atendimento e conte que teve esse contato." |
| R6 | "o nível não ocorreu nenhuma vez" (nível 5) | Omite que o 4, o da assistência social, ocorreu | Relevante | "Já o nível 4 foi atingido em dezembro. Não sabemos se a assistência social foi chamada." |
| M1 | "Reunimos 35 lugares" | Dolor Barreira e Museu do Ceará estão fechados. Sem eles, 19%, não 20% | Menor | "Reunimos 35 lugares […], dois deles hoje fechados." |
| M2 | "têm um deles aberto" | Horário regular: o Porto Dragão está em recesso até 3/1 | Menor | "Pelo horário publicado, numa terça às 15h…" |
| M3 | "Em três fins de semana de 2026" | São os que achamos, não amostra | Menor | "Nos três fins de semana de 2026 com lista que achamos…" |
| M4 | JSON: "Quase toda obra nova" | A ficha só cobre drenagem | Menor | "Quase toda obra com drenagem iniciada em 2026 deve…" |
| M5 | "96% dos moradores têm uma praça" | Mapa de 2019 | Menor | Acrescentar "em mapa de 2019". |
| M6 | "foram só [menos de 10] registros" | Falta o denominador | Menor | "foram menos de 10 em 748.316 mortes." |

## S4-DADOS-05 e 06: aprovadas

**Meu caminho:** moradores de cada setor do Censo repartidos pelos endereços, sem hexágonos (2.426.445 pessoas).

| Conta, até 1 km | Ficha | Minha |
| :--- | ---: | ---: |
| Lugares cobertos | 35 | 35 |
| Terça, 15h | 17,6% | 17,6% |
| Domingo, 15h | 2,1% a 5,7% | 2,2% a 5,8% |
| Todos abertos | 19,6% | 19,6% |
| Praça, pela borda | 96,2% | 96,1% |
| 06, domingo | 0,4% a 5,2% | 0,4% a 5,4% |
| 06, pessoas | 2 mil a 24 mil | 2 mil a 25 mil |

A renda por área e o grupo da 06 (465 mil) vêm da grade da equipe: parte não independente.

**Horários abertos na fonte (12):** Bece, Dragão do Mar, Porto Dragão, Pinacoteca, MIS, Museu Ferroviário, Caixa Cultural, Estação das Artes, Belchior e Bom Jardim conferem. Incertos: Vila das Artes não diz os dias; Memorial da Resistência não mostra horário. **Cucas da Barra e do Jangurussu:** só li o bruto da equipe: o cadastro da Barra inclui domingo; o aviso municipal de 2025, não. Não achei horário de 2026. A faixa está certa.

## Links externos

- **192, resfriar, não dar líquido, água, visita a idosos:** iguais à página do Ministério, de 28/12/2026.
- **190:** confirmado pela Prefeitura, para emergências. Na busca, a imprensa de 2026 repete; uma matéria cita o 199.
- **Dengue e leptospirose:** conferem.
- **O POVO:** confere. O prazo é de até 90 dias: pode sair já na estação chuvosa.

## Report e `historia.json`

Os 22 marcadores existem e, preenchidos, dão os números do report. O JSON não traz a pergunta à Educação.

## Omissões

1. **Nível 4 (S4-SOCIAL-02).** Quatro estações o marcavam em 29/12; bastam duas. Ver R6.
2. **Nível 3 (limite da S4-SOCIAL-01).** Enfraquece "nenhuma ação cita esse grupo". Acrescentar: "O nível 3 fala em públicos prioritários, sem dizer quais medidas valem para quem vive na rua."
3. **Limpeza em 2026 (S4-CHUVA-02).** Acrescentar: "Em 2026, até 29/12, o painel registra 135 limpezas, contra 268 no mesmo período de 2025. Falta de registro não prova falta de limpeza."
4. **Parques e museus.** Com parques e terminais, o domingo vai a 7% a 25%; com museus privados gratuitos, a 4% a 8%. Citar ao menos os parques.
5. **Renda.** O texto cala que, no domingo, os cobertos alcançam menos de 1% a 5% na menor renda e 8% a 11% na maior.

## Frases proibidas

Nenhuma das sete voltou, no report ou no JSON.

## Limites deste laudo

Nas outras frentes, comparei texto e ficha, sem refazer contas. Atualize "a ficha S4-DADOS-05 não foi auditada". A revisão de profissional de saúde continua necessária.

> **Nota da coordenação, 30/12/2026:** contagens de saúde de 1 a 9 foram ocultadas neste laudo depois da checagem jurídica. Nada mais mudou.

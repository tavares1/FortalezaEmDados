# Auditoria de dados: frente `agua`

**Auditor:** Claude Opus 5.6, sessão nova. **Construtor:** Claude, com bruto do Gemini. Independência parcial.

## Veredito geral: `REPROVADO`

As contas batem com os CSVs, mas faltam dados que derrubam 02 e 05.

| Ficha | Veredito | Meu cálculo | Correção |
| :--- | :--- | :--- | :--- |
| 01 Horários | Ressalva | 27, 7 e 11 de 43; com a Caixa Cultural, 28, 7 e 12 de 44 | R1 |
| 02 Domingo | **Reprovada** | 7 cobertos, não 6 | B2 |
| 03 Cadastro | Ressalva | 7 iguais, 3 sem horário, 5 não comparáveis, 2 fechados | R2 |
| 04 Dia 26/12 | Ressalva | 8 postos na lista, 2 só para vacina | R3 |
| 05 Trechos | **Reprovada** | 26 semanas; 3 nunca próprios, não 4 | B1 |
| 06 Estação | Ressalva | Maio, 7 a 10; fim do ano, 23 a 26 | R4 |
| 07 Edital | Aprovada | Aviso oficial baixado de novo: idêntico | |

## Bloqueantes

**B1. `praias.py` descartou dois boletins que estão no bruto.** Ele não reconhece "P. da", "P. de" nem "P. Barra". Caiu o de 1º/1/2026 (33 trechos, 25 próprios), com a rua Bom Jesus **própria**. Caiu também o do iBand, de 2/4 (16 próprios no texto, 15 na lista). Refaça os CSVs:
> "Em 26 semanas de 2026 com lista de trechos publicada em jornal, só dois trechos estiveram sempre próprios para banho: o Aterrinho, em Iracema, e a rua José Vilar, no Meireles. Três nunca estiveram: dois no Mucuripe e a foz do Rio Ceará."

**B2. "Fora dali, só parques" engana.** A Caixa Cultural, de banco público como o CCBNB, está no cadastro usado e ficou fora sem explicação; abre domingo das 10h às 19h (site oficial). Dois museus privados e gratuitos também abrem, longe dali: o da Fotografia, na Varjota (12h às 17h), e o da Fundação Edson Queiroz (12h às 18h, com reserva).
> "No domingo às 15h, 7 lugares públicos e cobertos da nossa lista têm abertura confirmada. Todos ficam a menos de 3 km uns dos outros, entre o Centro, a Praia de Iracema e o Meireles. Fora dali, a lista tem parques abertos; há também museus privados gratuitos, como o da Fotografia, na Varjota."

## Relevantes

**R1.** Inclua a Caixa e refaça o cruzamento com a população. No Dragão do Mar, museus e biblioteca não abrem na terça.
> "Numa terça às 15h, 28 de 44 lugares públicos e gratuitos da nossa lista abrem, pelo horário publicado. Às 20h, são 7, três deles parques. No domingo às 15h, 12. Se todos os de horário incerto também abrissem, seriam 34, 18 e 21."

**R2.** "Em só 7" mistura erro com falta de horário. Nos Cucas, o aviso trata do atendimento. Nomear os dois fechados é justo e tem fonte; falta o motivo.
> "Conferimos 17 lugares. Em 7, o cadastro batia com o site oficial; 3 não tinham horário; nos 5 Cucas, a comparação não é segura. Dois apareciam com horário, mas estavam fechados, segundo a imprensa: a Biblioteca Dolor Barreira, à espera de reforma, e o Museu do Ceará, com obra concluída e reabertura sem data."

**R3.** "Funcionou na hora" diz mais que um aviso.
> "Em 26 de dezembro, sábado em que Fortaleza atingiu o nível de emergência por calor na escala do Observatório, segundo a imprensa, a Biblioteca Estadual (9h às 17h) e a Pinacoteca (12h às 20h) anunciaram abertura no horário normal. Dos 134 postos, 8 estavam na lista de abertos, 2 só para vacinação."

**R4.** Um ano não prova estação: entre janeiro e fevereiro, a série foi 21, 7, 21 e 8. Troque a primeira frase por:
> "Em 2026, a praia mudou muito ao longo do ano."

**R5.** Os testes não leem o report nem vários números das frases.

## Menores

- **M1.** CCBNB: cadastro, 20h; reportagem no bruto, 19h.
- **M2.** Registre o modelo no manifesto.

## Conferências

- **Testes:** 32 verificações, 0 falha. Dos meus 9 erros plantados, **nenhum** foi pego.
- **Horários:** 12 iguais à página oficial ou de turismo (9 ao vivo, 3 na cópia salva); 7 já eram da amostra do construtor. Belchior, Vila das Artes e Museu Ferroviário: horário não confirmado no site oficial.
- **Praias:** 4 semanas sorteadas batem nos próprios. Nem sempre há 33 trechos: nelas, a foz se repete e falta a Bom Jesus.
- **Links:** 55 de 55 abrem. Licença e consulta, anotadas. Sem dado pessoal, estigma ou caminho local.

## Serve à história?

Sim. Cortaria a 03.

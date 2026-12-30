# Laudo de auditoria: Sprint 4, frente `chuva`

> **Data:** 29/12/2026. **Auditor:** Claude Opus 5.6, fora da construção. **Construtor:** não registrado.
> **Veredito geral: `REPROVADO`.** As contas fecham; as frases, não. Dispensa nova coleta.

Refiz com código próprio. Voltei à fonte em SINISA (mesmo SHA-256), Funceme e IBGE.

| Ficha | Veredito | Meu cálculo | Correção |
|:-|:-|:-|:-|
| 01 Desabar ou alagar | REPROVADO | 190/259; 1.455/1.972 = 73,8%; março 264 | B1 |
| 02 Limpeza | COM RESSALVA | 268 para 135 = −49,6% | R1 |
| 03 "Chegou na hora" | REPROVADO | 177/235 = 75,3%; janeiro 49/269 = 18% | B2 |
| 04 Ano seco | REPROVADO | 50 mm: 7/7; 100 mm: **5/7**; Pici 2/12 | B3 |
| 05 Bueiro | COM RESSALVA | 67,33%; favela 71,56%; quintos iguais | R2 |
| 06 Mapas | REPROVADO | Pirambu: 6 de 13 pontos "sem informação" | B4 |
| 07 Esgoto | COM RESSALVA | 99.885/853.893 = 11,7% | B5, R3 |

## Bloqueantes

**B1. Ficha 01: "disparou primeiro".** Desabamento e risco já superavam alagamento em janeiro (138 a 15) e fevereiro (197 a 190). Dado mensal não prova causa. Trocar por: **"Em 2025, 190 dos 259 chamados de alagamento vieram em fevereiro. Os de desabamento e risco de desabamento já eram 197 naquele mês, chegaram a 264 em março e somaram 73,8% do ano."**
No relatório, "repete-se nos 8 anos" é falso: **"O pico de alagamento veio antes do pico de risco de desabamento em 3 dos 8 anos, no mesmo mês em 4 e depois em 1."**

**B2. Ficha 03: "Proteção que chegou na hora".** Só 18% das conclusões foram em janeiro; 55% saíram já na estação chuvosa. "Ainda em dia" não acompanha os mesmos locais. Trocar por: **"Em 2025, 177 de 235 canais e lagoas tiveram ao menos uma limpeza concluída. Das 269 limpezas, 49 terminaram em janeiro e 149 entre fevereiro e maio, já na estação chuvosa."**

**B3. Ficha 04 esconde o resultado contrário.** O painel fixo de três postos teve 100 mm em 5 de 7 quadras secas (71%), acima dos 10 de 21 do report 009. A ficha mostra só o Pici, o menor: Castelão tem 5/14, Água Fria 4/7. Trocar por: **"Ano seco também tem chuva forte. Nas 7 estações chuvosas secas em que os mesmos três postos mediram, entre 1999 e 2025, todas tiveram dia de 50 mm ou mais, e 5 tiveram dia de 100 mm ou mais em algum posto."**

**B4. Ficha 06 corrige um erro com outro.** O Observatório mapeia chamados de alagamento da cidade toda (2017–2026, 1.292 localizados). "Naturais" é inferência: a fonte só diz `ALAGADO`, em Hidrografia. Trocar por: **"Há dados abertos sobre onde alaga, mas parciais: marcações de 2019 no Pirambu (13 pontos, 6 sem descrição) e no Lagamar (2 áreas), e o mapa de chamados do Observatório, desde 2017. Não achamos mapa das áreas alagáveis da cidade toda."**

**B5. Brancos viraram zero.** Só Macapá informou zero; 12 capitais deixaram vazio. O CSV publica até "0 economias ativas" em Recife e Porto Alegre. Deixar vazio e escrever: **"12 capitais não informaram e uma informou zero."**

## Relevantes

- **R1. Ficha 02:** "deixando" afirma causa. Trocar o final por: **"Nenhuma conclusão aparece de outubro a dezembro de 2026, mas 16 locais estavam em andamento. Em 29/12, 55 de 235 tinham prazo vencido."** Avisar que a alta de 202% pode ser melhora do registro: 2023 tem zero.
- **R2. Ficha 05:** a renda é a do responsável pelo domicílio, e a falta não cresce em escada. Trocar o final por: **"Nos setores de maior renda são 54%; nos outros quatro grupos, de 69% a 73%."**
- **R3. Ficha 07:** trocar "economias" por **"casas, comércios e outros imóveis ou unidades"**. "Trata Brasil" está sem link: citar ou cortar.
- **R4. Testes:** 6/6 erros da frente, em 4 s; **0/4 dos meus** (frases 04 e 07; CSVs de bueiro e limpeza). Conferir frases e células.

## Menores

Ficha 05: "sigilo" para os 109 moradores é suposição. Não verifiquei a regra da "face oposta".

## Resto

Os sete links abrem; licença e consulta anotadas. O script refaz arquivos idênticos. Sem dado pessoal nem caminho local.

**Cortaria a ficha 06** da página: é errata, não história.

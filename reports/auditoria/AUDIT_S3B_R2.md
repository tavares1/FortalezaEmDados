# Laudo de Auditoria de Dados: Sprint 3-B, rodada 2 (final)

> **Nota do coordenador (29/12/2026):** esta cópia não traz os valores calculados com a base GSOD da NOAA, que restringe o repasse de dados e derivados de fora dos EUA. Vereditos, achados e conclusões não mudaram. O laudo integral fica guardado fora do repositório público.


> **Papel:** Equipe de Auditoria de Dados, independente. **Data:** 29/12/2026. **Laudo anterior:** [`AUDIT_S3B.md`](AUDIT_S3B.md).
> **Objeto:** [`005-calor-e-el-nino.md`](../005-calor-e-el-nino.md), [`S3B.md`](../facts/propostas/S3B.md), `scripts/sprint3/b_clima/`, `data/sprint3/b_clima/`.
> **Veredito geral: `APROVADO_COM_RESSALVA`.** Nenhum bloqueante em aberto. Ficam 4 ajustes relevantes e 5 menores, todos de texto, teste ou decisão jurídica.

## 1. Resumo

**O que mudou.** Os seis bloqueantes foram tratados, e o construtor não contestou nenhum achado. Apaguei séries e análises numa cópia externa e rodei tudo de novo: os arquivos saíram idênticos aos entregues, byte a byte. Com código próprio cheguei aos mesmos números centrais.

**O que falta:**

| Nº | Gravidade | Ajuste |
| :---: | :---: | :--- |
| **C1** | relevante | Os testes ainda deixam passar erros graves: meus 3 erros novos não foram detectados |
| **C2** | relevante | O resumo diz que o El Niño "deve seguir forte até março". A NOAA dá 81% de chance, não certeza |
| **C3** | relevante | Sobre a chuva, o resumo cita só os dois anos que não foram secos e omite os cinco que foram |
| **C4** | relevante | O Legal Gate precisa decidir se os números do aeroporto e da Prefeitura podem aparecer no texto público |
| **C5 a C9** | menor | Porcentagens do UTCI, intervalo da tendência do aeroporto, um evento no limite da regra, crédito junto aos dados e status do fato 15 |

### Vereditos por item

| Item | Verificação | Veredito |
| :---: | :--- | :--- |
| 1 | B1: aeroporto e posições de 2026 | **APROVADO** |
| 2 | B2, R5, R6: parcela do El Niño por trimestre | **APROVADO** |
| 3 | B3, B4: 9 eventos e La Niña | **APROVADO** |
| 4 | B5: testes | **APROVADO_COM_RESSALVA** (C1) |
| 5 | B6: git e licenças | **APROVADO_COM_RESSALVA** (C4, C8) |
| 6 | R1 a R11 e M1 a M4 | **APROVADO** (15 de 15 tratados) |
| 7 | Coerência com 007 e 008 | **APROVADO_COM_RESSALVA** (C3) |
| 8 | Resumo para leigos | **APROVADO_COM_RESSALVA** (C2, C3) |
| 9 | Fatos propostos | 15 `AUDITADO`, 8 deles com ressalva; nenhum liberado |

## 2. Item 1: B1, aeroporto e posições de 2026

O report diz "2026 não é recorde nem 1º lugar na estação" e lista os anos ausentes. Não achei afirmação contrária no texto nem nos fatos.

**Posições no ERA5, 01/01 a 22/12, 87 anos, refeitas com código próprio:**

| Indicador | Report | Auditoria |
| :--- | ---: | ---: |
| Média | 27,16 °C (+0,31), 9º | 27,164 °C (+0,306), 9º |
| Máxima | +0,16 °C, 14º | +0,159 °C, 14º |
| Mínima | +0,43 °C, 4º | +0,426 °C, 4º |
| Noites >P90 | 126, 2º (2021: 133) | 126, 2º (2021: 133) |
| Noites >P95 | 94, 2º | 94, 2º |
| Maior sequência de noites | 16, 3º | 16, 3º |
| Posição ao fechar o ano | 7º a 9º | 7º a 9º |

**Tabela do aeroporto, até 28/12, limiar 1991–2020 do IEM:**

| Ano e fonte | Dias | Noites >P90 | Noites ≥P90 | Mínima média | Sequência |
| :--- | ---: | ---: | ---: | ---: | ---: |
| 1998, GSOD | *[retirado]* | *[retirado]* | *[retirado]* | *[retirado]* | *[retirado]* |
| 2006, IEM | 361 | 62 | 164 | 25,5 °C | 5 |
| 2026, IEM | 362 | 76 | 204 | 25,5 °C | 14 |

Tudo confere com o report. Também confirmei as 76 noites de 2006 quando o próprio ano sai da base, e os 99,0% de mínimas em graus inteiros desde 2010. A sequência de 1998 pode ter sido maior por causa de dias sem medição.

## 3. Item 2: B2, R5 e R6, parcela do El Niño

Regressão própria por trimestre, defasagem de 4 meses, sorteio de anos:

| Trimestre | Efeito por 1 °C de RONI: report | Auditoria | Parcela em 2026: report | Auditoria |
| :--- | :--- | :--- | ---: | ---: |
| Jan–mar | +0,17 [+0,07; +0,27] | +0,171 [+0,071; +0,269] | −0,15 | −0,15 |
| Abr–jun | +0,23 [+0,13; +0,32] | +0,245 [+0,154; +0,330] | −0,21 | −0,22 |
| Jul–set | +0,11 [0,00; +0,23] | +0,109 [−0,003; +0,236] | 0,00 | 0,00 |
| **Out–dez** | **+0,02 [−0,07; +0,10]** | **+0,017 [−0,076; +0,100]** | **+0,02** | **+0,02 [−0,10; +0,13]** |

- O resíduo de out–dez é de **+0,50 °C** com RONI e +0,43 °C com ONI, de um total de +0,79 °C. Confere.
- A diferença em abr–jun vem do número de anos usados (76 contra 75) e não muda a conclusão.
- O texto diz que "a maior parte do salto térmico do fim de 2026 segue sem explicação segura por este modelo". O número sustenta: 0,50 de 0,79 é 63%.
- R5 e R6 estão declarados como limites no método: escolha da defasagem, peso da tendência no R² e autocorrelação de 0,65.

## 4. Item 3: B3 e B4, eventos e La Niña

- **Lista correta.** Aplicando a regra (pico do ONI ≥ +1,5 °C, 1950–2025) ao arquivo da NOAA, saem os mesmos 9 eventos.
- **"5 de 9" confere.** Seguem o padrão 1957/58, 1982/83, 1997/98, 2009/10 e 2015/16. Não seguem 1965/66, 1972/73, 1991/92 e 2023/24. O primeiro semestre seguinte foi mais frio que a tendência em três: −0,19, −0,11 e −0,22 °C.
- **La Niña correta.** O RONI foi −0,91 (DJF), −0,76 (JFM), −0,44 (FMA) e −0,04 (MAM). "Terminou perto de março" está certo.
- **[Menor] C7. 1987/88 ficou de fora por 0,01 °C.** O pico do ONI foi 1,49. O calor veio 5 meses depois, mas durou só 3 meses. Contando esse evento, seriam 5 de 10 pelo critério completo ou 6 de 10 só pelo atraso. A mensagem não muda. **Redação sugerida, após a regra:** "O episódio de 1987/88 ficou de fora por muito pouco (pico de +1,49 °C). Incluí-lo não mudaria a conclusão."

## 5. Item 4: B5, testes

| Verificação | Resultado |
| :--- | :--- |
| Suíte após regenerar tudo | 15/15 |
| Suíte de mutação do construtor | 9/9 detectadas |
| Meus 5 erros da rodada 1 | **5/5 detectados** (eram 1/5) |
| Meus 3 erros novos | **0/3 detectados** |

**Erros novos, plantados em cópia externa. Conferi que os arquivos foram mesmo alterados:**

| Erro | O que mudei | Resultado |
| :---: | :--- | :--- |
| P1 | Em `eventos_el_nino_9_fortes_era5.csv`: atraso de 1957/58 de 5 para 9 meses; 1991/92 com +8 °C de anomalia | 15/15 verdes |
| P2 | Em `decomposicao_trimestral_era5.csv`, out–dez: resíduo de +0,50 para +0,05; parcela ONI de +0,10 para +0,55; intervalos trocados | 15/15 verdes |
| P3 | Noites >P90 de 2026 de 2º para 1º lugar no JSON; 2021 de 133 para 60 noites no CSV | 15/15 verdes |

**[Relevante] C1.** Os três erros atingem frases do resumo: "5 de 9", "não conseguimos explicar" e "só 2021 teve mais". Não é bloqueante, porque a regeneração idêntica e o meu recálculo mostram que os valores entregues estão certos. O risco é uma mudança futura passar sem aviso. **Correção pedida:**

1. Recalcular da série, para os 9 eventos, atraso, pico, meses ≥0,5 °C e média jan–jun, e comparar linha a linha. Hoje só 1997/98 é conferido assim.
2. Na decomposição, conferir ONI e RONI, os intervalos e a soma tendência + ENSO + intercepto + resíduo = anomalia.
3. Recalcular os 87 valores anuais de noites e dias >P90 e >P95, e derivar deles a posição.

**Redação sugerida (seção 4), até isso ser feito:** trocar "recalculando diretamente das séries anomalias, […] os 9 eventos, a decomposição trimestral e o UTCI" por "recalculando das séries as anomalias, as posições de média e máxima e as sequências; nos 9 eventos e na decomposição trimestral, a conferência ainda é parcial".

## 6. Item 5: B6, git e licenças

`git status --short -uall` lista 25 arquivos desta frente, cerca de 4 MB. `git check-ignore` confirma os demais como ignorados.

| Arquivos que iriam ao git | Origem e licença | Pode ir? |
| :--- | :--- | :--- |
| `series/era5_sbfz_diario` e `series/era5land_pici_diario` (`.csv` e `.parquet`) | ERA5 e ERA5-Land, Copernicus, CC BY 4.0, via Open-Meteo | Sim, com crédito e aviso de modificação. A API gratuita só permite uso não comercial |
| `analise/anomalias_mensais_2026_era5.csv`, `extremos_anuais_era5.csv`, `sazonalidade_era5.csv` | Derivados do ERA5, CC BY 4.0 | Sim, com crédito |
| `analise/enso_oni_roni_mensal.csv` | NOAA/CPC, domínio público | Sim |
| `analise/correlacao_defasagem_enso.csv`, `decomposicao_trimestral_era5.csv`, `eventos_el_nino_9_fortes_era5.csv`, `eventos_el_nino_mensal.csv`, `resultados_era5_enso.json` | Derivados de ERA5 e NOAA/CPC | Sim, com crédito |
| `manifesto_fontes.json` | Próprio: URLs, hashes e licenças | Sim |
| `data/sprint3/b_clima/.gitignore` e 7 scripts Python | Próprios, MIT | Sim |
| Report 005, fatos S3B e laudo da rodada 1 | Próprios, mas citam números de GSOD, IEM, INMET e Prefeitura | Depende do Legal Gate (C4) |

- **Fora do git, confirmado:** `raw/`, todas as séries de GSOD, IEM, INMET e GHCN, os arquivos `pmf_utci_*`, `resultados_principais.json`, `extremos_anuais_iem_sbfz.csv`, `anomalias_mensais_2026.csv`, `sazonalidade_utci_vs_clima.csv` e a pasta `auditoria/`.
- **Privacidade:** a busca não achou caminho local, nome de usuário nem e-mail nos 25 arquivos.
- **Dado bruto de terceiro:** nenhum de licença restrita. As séries diárias do ERA5 são dado de terceiro reorganizado, com licença que permite.
- **Licenças no manifesto:** o GSOD agora aparece como restrito e o GHCN como pendente. Corrigido.

**[Relevante] C4. O texto também leva dado restrito.** O aviso do GSOD diz que, para locais fora dos EUA, "the data or any derived product shall not be provided to other users". A linha de 1998 é um derivado, embora seja um resumo de poucos números. Os picos do UTCI vêm de fonte sem licença aberta. Citar poucos valores com fonte é diferente de redistribuir a base, mas essa decisão é jurídica e deve vir antes de enviar ao repositório público. O próprio report já se declara dependente do Legal Gate. **Redação de reserva, se o Legal Gate vetar o número:** "Em 1998, um dos anos que faltam nesta série, outra base da mesma estação indica mais noites quentes que em 2026. Por isso, não há recorde." Vetado o número, ele também sai do fato 05, dos testes e dos laudos.

**[Menor] C8. Falta crédito junto aos dados.** Quem baixar só a pasta não vê a atribuição. **Correção:** criar `data/sprint3/b_clima/LEIA-ME.md` com: "Contém informação modificada do Copernicus Climate Change Service (2026), licença CC BY 4.0, obtida via Open-Meteo (API gratuita, uso não comercial). Índices ONI e RONI: NOAA/CPC, domínio público. Médias, anomalias e regressões são cálculos deste projeto. A licença MIT do repositório vale para o código, não para estes dados."

## 7. Item 6: situação dos achados da rodada 1

| Achado | Situação | Evidência |
| :---: | :---: | :--- |
| B1 | tratado | Seção 2 deste laudo |
| B2 | tratado | Seção 3 |
| B3 | tratado | Seção 4 |
| B4 | tratado | Seção 4 |
| B5 | tratado em parte | 5 erros antigos detectados; 3 novos não (C1) |
| B6 | tratado | Seção 6; resta a decisão jurídica (C4) |
| R1 | tratado | "De 1º de janeiro a 22 de dezembro" e "provisoriamente"; simulação de 7º a 9º |
| R2 | tratado | "Mesmo termômetro"; sem "independente" nos scripts |
| R3 | tratado | Período 1940–1978, célula de modelo e divergência do aeroporto no texto |
| R4 | tratado | n efetivo de 204, 207 e 199 e valores p corrigidos iguais aos meus |
| R5 | tratado | Defasagem escolhida nos mesmos dados: declarado |
| R6 | tratado | R² só da tendência (0,38) e autocorrelação (0,65) declarados |
| R7 | tratado | Postos da Funceme como valor principal; ERA5 e GSOD só no método |
| R8 | tratado | 10 minutos contra média horária explicado (ver C5) |
| R9 | tratado | Peso de 2020 (77 de 109 horas) e abril fora do pico em 2026 |
| R10 | tratado | Sem "provando"; ρ de 0,416 e 0,318 incluídos |
| R11 | tratado | Resumo em cinco perguntas, sem sigla técnica |
| M1 | tratado | Dezembro com 103,6% no CSV de eventos |
| M2 | tratado | −0,24 e −0,20 por quadra inteira |
| M3 | tratado | 20 fixas no histórico e 1 móvel |
| M4 | tratado | Funceme contribui, não assina |

Nenhum foi contestado. Nenhum relevante ou menor da rodada 1 está pendente.

### Achados menores novos no corpo do report

**[Menor] C5. "76% e 69% dos dias ≥40 °C" não são dias da cidade.** São pares de estação e dia, com máximas de 10 minutos. Em março, 69% dos pares passaram de 40 °C, mas em 84% dos dias houve ao menos uma estação acima. O próprio report avisa que o valor de 10 minutos não se compara ao gatilho de 40 °C. **Redação sugerida (seção 3 e fato 15):** "76% e 69% das máximas diárias por estação chegaram a 40 °C ou mais. São leituras de 10 minutos e não equivalem a dias de alerta." Fazer o mesmo com 80%, 51% e 19%.

**[Menor] C6. O intervalo da tendência do aeroporto não desconta a autocorrelação.** O report dá [−0,047; +0,142]. Com esse desconto, obtive [−0,090; +0,185] na rodada 1. A conclusão não muda. **Redação sugerida (seção 1 e fato 06):** acrescentar "intervalo sem correção de autocorrelação; com ela, fica mais largo".

## 8. Item 7: coerência com os reports 007 e 008

**008 (concluído): coerente.** Batem os picos por estação em fevereiro e março, dezembro e janeiro com muitos dias fortes, os nomes trocados dos níveis, a divergência de 2 ou 3 dias no NC4 e a máxima de 42,7 °C em 29/12. O 008 conta dias de alerta por média horária e o 005 conta máximas de 10 minutos: por isso C5 importa.

**007 (em correção): divergências apontadas, sem peso no veredito da B:**

- **Número de eventos.** O 007 conta 7 El Niños fortes e o 005 conta 9. O 007 olha o índice no início do ano da chuva; o 005 olha o pico do episódio. Assim, 1965/66 e 2009/10 só entram no 005. **Redação sugerida para o 005, após a regra:** "O Report #007 conta 7 eventos porque usa o índice de dezembro a fevereiro, e não o pico do episódio."
- **Chuva.** −8%, +65%, 1.080 mm e −0,25 estão iguais nos dois. Se o 007 mudar esses números, o 005 precisa acompanhar.

**[Relevante] C3. O 005 escolhe os dois contraexemplos.** O 007 informa que, em 5 de 7 anos com El Niño forte, a chuva ficou entre as mais baixas. O resumo do 005 cita só 2016 e 2024, justamente os dois que não foram secos. A frase "o risco é maior" fica sem o dado que a sustenta. A redação está na seção 9.

## 9. Item 8: resumo para leigos

Uma pessoa sem formação técnica entende. As respostas são curtas, diretas e sem sigla técnica. As respostas 1, 2 e 5 não prometem mais do que o dado sustenta. As respostas 3 e 4 precisam de ajuste.

**[Relevante] C2. Resposta 3, última frase.** Pela NOAA, a chance de El Niño forte é de 81% em jan–mar e cai para 26% em fev–abr. Em abr–jun, a chance de já ter acabado é de 58%.

- Hoje: "O El Niño atual deve seguir forte até março e enfraquecer entre abril e junho."
- **Sugerido:** "Segundo a agência americana NOAA, há 81% de chance de o El Niño seguir forte na média de janeiro a março. Depois ele deve perder força e pode acabar entre abril e junho."

**C3. Resposta 4.**

- Hoje: "O risco de chuva abaixo da média é maior, mas não há garantia de seca. Pelos postos da Funceme […] em 2016 choveu quase o normal (−8%) e em 2024 choveu 65% acima da média."
- **Sugerido:** "O risco de pouca chuva é maior, mas não há garantia de seca. Desde 1951, sete anos começaram com El Niño forte, e em cinco deles choveu pouco. Em 2016 choveu quase o normal (−8%) e em 2024 choveu 65% acima da média. Os números são dos postos da Funceme, reunidos no Report #007 (em auditoria). A previsão oficial de 2027 sai em janeiro."
- No item 4 de "O que contraria a ideia inicial", incluir também "cinco de sete". Confirmar a contagem quando o 007 fechar.

## 10. Item 9: status final dos fatos

`AUDITADO` vale para número e redação. O uso público de todos continua `PENDENTE_REVISAO`. **Nenhum fato está `LIBERADO`.**

| Fato | Status final | Condição |
| :--- | :--- | :--- |
| `NOVO-S3B-01` | `AUDITADO`, com ressalva | Ausência no `2026.zip` conferida só pelo manifesto; licença do INMET no Legal Gate |
| `NOVO-S3B-02` | `AUDITADO` | Licenças de estação no Legal Gate |
| `NOVO-S3B-03` | `AUDITADO` | Licenças de estação no Legal Gate |
| `NOVO-S3B-04` | `AUDITADO` | Posição provisória até o ERA5 cobrir 31/12 |
| `NOVO-S3B-05` | `AUDITADO`, com ressalva | C4: linha de 1998 no Legal Gate |
| `NOVO-S3B-06` | `AUDITADO`, com ressalva | C6 |
| `NOVO-S3B-07` | `AUDITADO` | |
| `NOVO-S3B-08` | `AUDITADO` | |
| `NOVO-S3B-09` | `AUDITADO` | |
| `NOVO-S3B-10` | `AUDITADO` | Recomendado incluir a nota de 1987/88 (C7) |
| `NOVO-S3B-11` | `AUDITADO`, com ressalva | C3; depende do fechamento do 007 |
| `NOVO-S3B-12` | `AUDITADO`, com ressalva | C1: número certo, teste insuficiente |
| `NOVO-S3B-13` | `AUDITADO`, com ressalva | Legal Gate da Prefeitura |
| `NOVO-S3B-14` | `AUDITADO`, com ressalva | Legal Gate; confirmar o campo `maxima` com o Ipplan |
| `NOVO-S3B-15` | `AUDITADO`, com ressalva | C5 e C9 |

**[Menor] C9. Fato 15 sem a pendência jurídica.** Usa a mesma fonte dos fatos 13 e 14, mas não traz o aviso. **Redação sugerida no status:** "`PRONTO_PARA_AUDITORIA`, pendente no Legal Gate".

## 11. Método e limites desta auditoria

- Scripts e saídas ficaram em pasta temporária fora do repositório. Só este laudo foi criado. Não houve comando de escrita no git.
- Refeito nesta rodada: séries e análise, 15 testes, 9 mutações do construtor, 8 minhas, posições, percentis, tabela do aeroporto, eventos, efeito por trimestre e porcentagens do UTCI.
- Reaproveitado da rodada 1: conferência das tabelas da NOAA, dos PDFs da Prefeitura, do boletim nº 6, dos valores p corrigidos e do intervalo do aeroporto com autocorrelação. Não consultei a internet de novo.
- Não verificado: termos de uso do IEM e do INMET (páginas fora do ar na rodada 1) e a definição do campo `maxima`.

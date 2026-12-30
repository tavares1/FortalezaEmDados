# 007. Chuva e dengue em Fortaleza em 2027

> **RASCUNHO.** Feito por agente de IA (frente S3-D, Sprint 3), corrigido após duas auditorias. Falta revisão jurídica.
> Dados coletados em 29/12/2026. Isto não é orientação médica: em caso de sintomas, procure um posto de saúde.

## Respostas curtas

**1. Vai chover muito depois do calorão? O histórico aponta mais para pouca chuva, sem garantia.**
Desde 1951, nove estações chuvosas vieram depois de um El Niño forte, que é o aquecimento fora do normal do Oceano Pacífico. Em sete delas choveu pouco. Em 2016 a chuva ficou perto da média, e em 2024 choveu 65% acima. Esse sinal enfraquece quando mudamos a definição de "forte". A Funceme, órgão de meteorologia do estado, publica a previsão oficial em janeiro.

**2. A dengue vai estourar em 2027? Os dados não permitem dizer que sim nem que não.**
Fortaleza já teve muita e pouca dengue tanto em anos secos como em anos chuvosos. Testamos prever a dengue com temperatura, umidade e chuva. O resultado não foi melhor que usar a média de cada época do ano. Por isso não fizemos projeção para 2027.

**3. Há epidemia em Fortaleza agora? O indicador da Prefeitura não aponta, mas isso não é sinal de segurança.**
Nenhuma semana de 2026 passou do limite que a Secretaria Municipal da Saúde usa para indicar epidemia. Só que esse aviso demora a disparar: em 2022, ano com 17.702 casos confirmados, o gráfico da Secretaria mostra só três semanas acima do limite, já no pico. Os números das últimas semanas ainda vão mudar, porque o registro e a confirmação demoram. O InfoDengue, sistema de alerta da Fiocruz e da FGV, deu sinal laranja, o terceiro de quatro níveis, em três semanas entre o fim de maio e junho de 2026. Nas semanas 47 e 49, também apontou mais de 90% de chance de os casos estarem crescendo. E o Ceará **passou por epidemia em 2026**, segundo o Ministério da Saúde: entre as semanas 27 e 49 do ano, os casos prováveis (suspeitas não descartadas) subiram 498,6% sobre 2025, de 1.835 para 10.984. Esse número é do estado, não de Fortaleza.

**4. O que mais preocupa? O vírus tipo 3 e a água guardada em casa.**
O tipo 3 do vírus da dengue voltou a ser detectado em Fortaleza em 2026. Se faltar água, mais gente armazena, e reservatório destampado vira criadouro.

**5. Quando agir? Agora.**
Os casos costumam começar a subir na virada do ano e chegam ao pico por volta do fim de abril.

> **A hipótese da sprint não se confirmou.** "Depois do calorão, chuva e dengue vão estourar em 2027" não tem base nos dados. Também não dá para descartar.

## 1. Dengue, chikungunya e zika

**Notificado** é suspeita registrada. **Provável** é o notificado menos o descartado. **Confirmado** é por exame ou critério clínico. **Estimado** é a conta do InfoDengue para corrigir o atraso de digitação.

| Ano | Notificados (InfoDengue) | Prováveis (InfoDengue) | Confirmados (SMS) | Chikungunya confirmada (SMS) |
| :---: | ---: | ---: | ---: | ---: |
| 2017 | 39.451 | 23.431 | 14.194 | 61.828 |
| 2022 | 40.317 | 18.914 | 17.702 | 20.502 |
| 2025 | 6.049 | 676 | 410 | 63 |
| 2026 (parcial) | 7.098 | 2.306 | 1.608 | 63 |

- **2026 contra 2025, até a semana 42:** notificados 20% acima (6.530 contra 5.423) e confirmados 4,1 vezes maiores (1.557 contra 381). Ainda assim, 2026 é o 14º de 17 anos em notificações.
- **As fontes concordam:** correlação semanal de 0,986 em escala logarítmica. De 2011 em diante, os totais anuais diferem até 6%.
- **Os números mudam por meses.** Os confirmados de 2025 eram 301 no Plano da SMS, com dados de 08/01/2026. O painel hoje mostra 410.
- **Ceará:** 19.962 casos prováveis até a semana 49, contra 5.310 em 2025. Fortaleza tem perto de 28% da população do estado e teve perto de 12% desses casos (CALCULADO, com bases de datas próximas).

### O limite da Secretaria Municipal da Saúde (SMS) e o que ele não mostra

- Em 2026, 0 de 49 semanas passou do limite. O maior valor foi 4,2 casos por 100 mil na semana 30, para um limite de 22,4. No ano, o limite chega a 52,1.
- **O Plano da SMS se contradiz sobre 2022.** O texto (pág. 33 do PDF, impressa 34) diz que o limite não foi alcançado em nenhuma semana de 2022 a 2025. Mas a Figura 10 (pág. 34 do PDF, impressa 35) mostra 2022 acima dele nas semanas 22, 23 e 24, esta última por pouco. A curva do limite é a mesma nos quatro anos e igual à de 2026 (leitura da imagem, com diferença de até 0,6 por 100 mil).
- A semana 44 ficou **acima da média** (2,4 contra 2,2), e a 43 a igualou.
- A página do diagrama informa que usa "confirmados + prováveis". Até a semana 38, os valores batem com os confirmados. Nas mais recentes, a maior parte ainda não tem conclusão, e os números podem subir ou descer.
- No InfoDengue, as semanas 21 a 23 ficaram em nível laranja (3 de 4). Nas semanas 47 e 49, a chance de os casos estarem crescendo passou de 90%.

**As últimas semanas não são queda.** Na semana 49 havia 46 registros, mas o InfoDengue estima 132 (faixa de 80 a 242). As análises usam 2026 só até a semana 42.

### Sorotipos

Em 2026, a SMS identificou o sorotipo em 298 amostras: 271 DENV-2 (91%), 19 DENV-3 (6%), 7 DENV-1 e 1 DENV-4. Não é um sorteio da população.

O plano municipal trata o DENV-3 como principal preocupação. **Há um contraponto:** ele não registra "grandes epidemias" entre 2003 e 2007, quando esse tipo predominava. Isso não quer dizer poucos casos: em 2006 houve 661 por 100 mil habitantes.

### Vacina

- **Qdenga:** é a vacina para pessoas de 10 a 14 anos em Fortaleza, disponível desde maio de 2024. O plano da SMS, com dados de janeiro de 2026, a mantém na rede. Confirme a disponibilidade e o público-alvo no posto de saúde. **A pausa descrita abaixo não trata dela.**
- **Butantan-DV:** é outra vacina. Em 08/06/2026, o governo federal pausou seu uso por precaução. Foram 42 casos com sinais de alerta em 500 mil doses (0,008%), três deles graves, incluindo dois óbitos em investigação. **Não há relação de causa estabelecida.**
- O uso era restrito a profissionais da atenção primária e a moradores de 15 a 49 anos de Botucatu (SP), Maranguape (CE), Nova Lima (MG) e região de Araguaína (TO). Segundo o governo, a pausa não invalida a eficácia, e quem se vacinou segue protegido. Situação depois de junho: PENDENTE_VERIFICACAO.

## 2. Chuva depois de El Niño forte

**Regra principal:** "forte" é o episódio cujo maior valor do índice ONI chegou a 1,5 ou mais. É a mesma lista de nove eventos da frente de calor (S3-B). Ela mede o evento inteiro, não um trimestre fixo, e deixa os dois reports coerentes. **A regra mudou depois da primeira auditoria.** A versão anterior usava só dezembro a fevereiro e dava 5 de 7. A nova inclui 1966 e 2010, dois anos secos, e o resultado ficou mais forte: 7 de 9. Por isso, veja também as outras regras na tabela.

"Seca" é a estação chuvosa (fevereiro a maio) no terço mais baixo da referência.

| Ano | Maior ONI | Chuva fev-mai (mm) | Diferença da média | Classe |
| :---: | ---: | ---: | ---: | :---: |
| 1958* | 1,69 | 391 | -62% | seca |
| 1966* | 1,82 | 749 | -26% | seca |
| 1973* | 1,84 | 661 | -35% | seca |
| 1983 | 2,14 | 633 | -41% | seca |
| 1992 | 1,54 | 806 | -25% | seca |
| 1998 | 2,37 | 678 | -37% | seca |
| 2010 | 1,50 | 630 | -42% | seca |
| 2016 | 2,59 | 989 | -8% | normal |
| 2024 | 1,99 | 1.784 | **+65%** | chuvosa |

**Atenção: são duas fontes de chuva, com médias diferentes.** Os anos com * vêm de uma estação antiga (GHCN), com média de 1.018 mm em 25 estações chuvosas válidas de 1951 a 1976. Os demais vêm dos postos da Funceme, com média de **1.080 mm** de 1991 a 2020 e terços em 959 e 1.161 mm. Em 1983 só um posto tinha dados completos.

### O resultado depende da definição

Na série inteira, 30 de 75 anos foram secos (40%). A última coluna é a chance de ver tantos secos ou mais ao sortear anos dessa série.

| Regra | Secas | Chance por acaso |
| :--- | :---: | ---: |
| **Maior ONI de 1,5 ou mais (principal)** | **7 de 9** | **2%** |
| Maior ONI de 1,4 ou mais | 8 de 10 | 1% |
| Maior ONI de 1,6 ou mais | 5 de 7 | 9% |
| Maior ONI de 1,8 ou mais | 4 de 6 | 17% |
| Maior ONI de 2,0 ou mais | 2 de 3 | 35% |
| ONI de nov-jan de 1,5 ou mais | 6 de 8 | 4% |
| ONI de dez-fev de 1,5 ou mais (versão anterior) | 5 de 7 | 9% |
| ONI de dez-fev de 1,8 ou mais | 2 de 4 | 53% |
| Regra principal, só Funceme (desde 1974) | 4 de 6 | 16% |
| Regra principal, só um posto: Pici / Castelão / Água Fria | 3 de 5 / 3 de 5 / 1 de 3 | 18% / 27% / 75% |

Essas chances não descontam o fato de termos testado várias regras. Os 2% não são prova.

- **É um sinal, não uma lei.** Com regras mais rígidas ou uma estação só, ele pode ser acaso. O evento de 2010 entra no limite exato do corte. Pelo índice que a NOAA usa hoje (RONI, o principal do [report 005](005-calor-e-el-nino.md)), o evento de 2023/24 fica abaixo de 1,5 (pico de 1,42), e a conta seria de 7 de 8 secas.
- O El Niño atual já marcou 2,73 em setembro a novembro de 2026, acima dos nove. A lista não tem caso igual.
- Considerando todos os anos de 1974 a 2026, a ligação entre El Niño e chuva é fraca: correlação de -0,25 (faixa de -0,51 a 0,06).

**Pouca chuva total não impede chuva forte.** Das 21 estações secas desde 1974, 10 tiveram um dia com 100 mm ou mais em algum posto. Isso inclui o efeito da rede, que cresceu de um para até cinco postos: só no Pici, foram 2 de 12.

## 3. O clima ajuda a prever a dengue?

**Como testamos.** Usamos casos notificados por semana, de 2010 a 2025, e o clima de até 20 semanas antes. Tentamos prever cada ano sem usar nenhum caso dele no ajuste. A referência foi a média de cada semana do ano.

| Teste | Mudança no erro | Faixa de 95% |
| :--- | ---: | :---: |
| Clima + época do ano, contra só época do ano | 1,6% **pior** | 3,0% a 0,0% pior |
| O mesmo, só com anos anteriores | 2,3% pior | 4,8% pior a 0,7% melhor |
| Somar clima aos casos recentes (4 semanas à frente) | 0,3% pior | 1,9% pior a 1,0% melhor |

**Os casos recentes ajudam, mas menos do que parece.** Na vida real, eles ainda não foram todos digitados. Ganho para prever quatro semanas à frente:

| O que se usa | Ganho sobre a média da época |
| :--- | ---: |
| **Estimativa do InfoDengue, com o erro de dezembro de 2026** | **26% a 35%** |
| **Casos de 4 semanas atrás, de 72% a 85% digitados** | **23% a 26%** |
| Casos de 4 semanas atrás, se já estivessem completos | 27% (17% a 35%) |
| Casos de 2 semanas atrás, se já estivessem completos | 36% (26% a 43%) |
| Casos de 2 semanas atrás, com metade digitada (situação de dezembro de 2026) | 10% (6% pior a 24% melhor) |
| Casos de 1 semana atrás, com 35% digitados | 14% **pior** |
| Teto: dado completo, que não existe na hora | 47% |

- **O ganho realista fica entre 23% e 26% com casos de quatro semanas atrás, e entre 26% e 35% com a estimativa do InfoDengue.** Os 36% e os 47% supõem dados completos, o que não acontece na hora. O atraso foi simulado com um só retrato, o das últimas semanas de 2026, porque não achamos versões antigas da base. A faixa da estimativa do InfoDengue (26% a 35%) varia conforme a semana usada e supõe que a estimativa não erre sempre para o mesmo lado, o que pode não valer quando os casos mudam rápido.
- **O modelo com clima não superou a referência, mas isso não prova que o clima não importa.** O teste é linear e tem só 16 anos. Com efeitos artificiais, só enxergou com clareza um caso extremo: 123% mais casos a cada desvio-padrão de temperatura. Com 82%, ficou incerto.

**Lição prática:** acompanhe os casos **estimados**, não a contagem crua.

## 4. O que dizem o Ministério da Saúde e o InfoDengue

| Documento | Sobre o Ceará ou o Nordeste |
| :--- | :--- |
| Nota Informativa 10/2026 (jul.) | "Não está previsto efeito agravante" do El Niño no Nordeste |
| InfoDengue 04/2026 (set.) | Muda de sinal para o Nordeste. Estima 21.236 casos no Ceará (intervalo de 80%: 12.053 a 45.749), sem incluir o El Niño |
| InfoDengue 05/2026 (out.) | Alta do Ceará "concentrada no interior, não na capital" |
| Relatório IMDC (nov.) | Ceará: **19.376 casos de dengue previstos contra 19.936** na temporada anterior; chikungunya, **4.690 contra 654** |
| Nota Informativa 15/2026 (dez.) | Epidemia no Ceará em 2026 e temporada mais intensa em RN, CE e BA. Projeções recentes só até a semana 4 de 2027 |
| InfoDengue 06/2026 (15/12) | Possível antecipação em AL e RN e mais intensidade em BA e SE. Não destaca o Ceará |

1. **Texto e tabela do IMDC não batem.** O texto fala em dengue "mais intensa" no Ceará, mas a tabela prevê 3% a menos. O topo da faixa de 80% (Figura 12), porém, fica bem acima da temporada anterior. O aumento claro é o da chikungunya.
2. **O Ministério pede cautela.** O modelo principal não inclui o El Niño, que deve servir como "gatilho de contingência", "não como base quantitativa".
3. **Nenhum documento lido projeta Fortaleza.** Não dividimos os números do estado para a capital.

## 5. Cenários para 2027

São condições para planejar, **não previsões**. As faixas são o que já ocorreu de 2010 a 2025.

| Estação chuvosa | Notificações por ano já vistas | O que observar |
| :--- | :--- | :--- |
| **Seca** (até 959 mm) | 5,6 mil a 44,9 mil (6 anos) | Falta de água, armazenamento, calor |
| **Normal** (959 a 1.161 mm) | 15,0 mil a 45,9 mil (3 anos) | Criadouros dentro e fora de casa |
| **Chuvosa** (acima de 1.161 mm) | 6,0 mil a 40,3 mil (7 anos) | Pequenos recipientes, lixo, alagamentos |

**A chuva sozinha não separa ano bom de ano ruim.** A faixa histórica central vai de 7 mil a 44 mil notificações.

## 6. Calendário prático

| Marco (2010 a 2025) | Mediana | Metade dos anos | Data em 2027 |
| :--- | :---: | :---: | :--- |
| Começo da subida | semana 2 | 1 a 3 | cerca de 10/01 |
| 10% dos casos do ano | semana 10 | 7 a 11 | cerca de 07/03 |
| Pico | semana 17 | 14 a 21 | cerca de 25/04 |

"Começo" é quando os casos ficam 1,5 vez acima do ponto mais baixo por quatro semanas. Com cortes de 1,25 ou 2, a mediana vai para a semana 0 (a última de dezembro) ou 3. O pico usa a média de cinco semanas e só olha até a semana 40.

**Já:** o Ministério da Saúde recomenda eliminar recipientes com água, vedar caixas e reservatórios e desobstruir calhas, lajes e ralos. Para gestores, a Nota 15 recomenda estoque de larvicida, bloqueio desde as primeiras notificações e revisão dos planos.

**Toda semana (proposta nossa):** casos estimados e número de reprodução (Rt) do InfoDengue; parcela de DENV-3; exames positivos de chikungunya; chuva e falta de água.

### Se faltar água

- Tambores e tanques no nível do chão foram cerca de 27% a 35% dos criadouros com larvas, em leitura aproximada de gráfico da SMS (2019 a 2025 na legenda; 2020 a 2025 no texto).
- Um estudo nacional (Lowe e outros, 2021) achou risco de dengue 1,43 vez maior quatro meses após seca (1,22 a 1,67), e 1,60 em áreas muito urbanizadas. É associação e não foi medida só em Fortaleza.
- **Seca não significa folga.** Guarde água só em recipiente bem vedado.

## 7. Calor extremo, internações e mortes

**Lacuna:** o TabNet do DATASUS não respondeu, e não calculamos o efeito do calor em Fortaleza. Um estudo (Monteiro dos Santos e outros, 2024) estimou **1.735 mortes acima do esperado (1.271 a 2.226)** em ondas de calor na Região Metropolitana de Fortaleza, de 2000 a 2018. Não reproduzimos o cálculo.

## Método e limites

- **OBSERVADO:** casos, chuva por posto, ONI. **CALCULADO:** médias, terços, validação. Nada aqui permite dizer que o El Niño **causou** a chuva ou a dengue de um ano.
- São 16 anos de dengue e 9 El Niños fortes. Não dá para separar bem clima, sorotipo e imunidade. Chikungunya e pandemia também confundem.
- A chuva é a média dos postos com pelo menos 115 dias válidos na estação. Em 2010, o posto Messejana marcou menos da metade dos outros; sem ele, o ano segue seco.
- Temperatura e umidade são da reanálise ERA5, um modelo, não um termômetro na cidade.
- A chance por acaso da seção 2 supõe anos independentes.

**Testes:** todos os 25 erros plantados em cópias fora do repositório são detectados: 10 das auditorias (um deles em duas versões) e 15 nossos. A segunda auditoria havia plantado seis que a checagem dos arquivos brutos não viu. Isso foi corrigido, e os seis agora são pegos. Os números atingidos foram conferidos à parte e estavam certos. Outro teste confirma que nenhum caso do ano previsto entra no ajuste.

**Para refazer,** na raiz do projeto, `uv run` em `01_coletar.py`, `02_processar.py`, `03_analisar.py` e `04_testar.py`, nessa ordem, em [scripts/sprint3/d_dengue](../scripts/sprint3/d_dengue/). Os scripts criam `resultados.json` e as tabelas por ano em `data/sprint3/d_dengue/`. Esses arquivos **não vão para o git**, porque vêm de fontes sem licença localizada. Uma nova coleta pode trazer números revisados.

## Fontes

Endereços, datas, tamanhos e SHA-256 no [manifesto](../data/sprint3/d_dengue/manifesto_fontes.json).

| Fonte | Uso | Licença |
| :--- | :--- | :--- |
| InfoDengue (Fiocruz/FGV), [API](https://info.dengue.mat.br/services/api) e [relatórios](https://info.dengue.mat.br/produtos/) | Casos, estimativas, projeções. Citar Codeço e outros (2018), doi 10.1016/j.respe.2018.05.408 | Não localizada para os dados: **só análise interna** |
| [SIMDA](https://simda.sms.fortaleza.ce.gov.br/simda/), SMS Fortaleza | Notificados, confirmados, sorotipos, diagrama | Não localizada: **só análise interna** |
| [Plano de Contingência 2026](https://ms.dados.sms.fortaleza.ce.gov.br/PlanodeContingenciaArboviroses2026.pdf), SMS Fortaleza | Histórico, criadouros, vacina | Não localizada |
| Funceme, [postos](https://chuvas.funceme.br/), [quadra de 2024](http://www.funceme.br/?p=13039), [El Niño](http://www.funceme.br/?p=15023) | Chuva e contexto | Não localizada: **só análise interna** |
| Ministério da Saúde, [NI 10/2026](https://www.gov.br/saude/pt-br/centrais-de-conteudo/publicacoes/estudos-e-notas-informativas/2026/nota-informativa-no-10-2026-cgarb-dedt-svsa-ms.pdf), [NI 15/2026](https://www.gov.br/saude/pt-br/centrais-de-conteudo/publicacoes/estudos-e-notas-informativas/2026/nota-informativa-no-15-2026-cgarb-dedt-svsa-ms.pdf), [página de dengue](https://www.gov.br/saude/pt-br/assuntos/saude-de-a-a-z/d/dengue) | Situação, projeções, prevenção | CC BY-ND 3.0 no portal |
| [Relatório IMDC 2026](https://zenodo.org/records/24008622) | Projeções por estado | CC BY 4.0 |
| [Agência Gov, 08/06/2026](https://agenciagov.ebc.com.br/noticias/202606/ministerio-da-saude-descontinua-temporariamente-estrategia-atual-de-vacinacao-do-butantan-contra-dengue) | Butantan-DV | "A reprodução é gratuita desde que citada a fonte" |
| ERA5 (Copernicus/ECMWF), via [Open-Meteo](https://open-meteo.com/) | Temperatura, umidade, chuva | CC BY 4.0; API gratuita só para uso não comercial |
| NOAA, [ONI](https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt) e GHCN-Daily (BR028724960) | El Niño e chuva antiga | Domínio público (ONI); GHCN a confirmar |
| Lowe e outros (2021), [Lancet Planetary Health](https://doi.org/10.1016/S2542-5196(20)30292-8) | Seca e dengue; lido só o resumo | Citação |
| Monteiro dos Santos e outros (2024), [PLOS ONE](https://doi.org/10.1371/journal.pone.0295766) | Calor e mortes | CC BY 4.0 |

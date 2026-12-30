# Report #004: onde moram as pessoas mais sensíveis ao calor em Fortaleza

> **RASCUNHO.** Auditado por agentes de IA; falta a revisão jurídica. Não cite como fato confirmado.
> **Frente:** S3-A. **Dados:** Censo 2022 (IBGE), coletados em 29/12/2026. **Base técnica:** [GRADE_H3.md](../docs/data/GRADE_H3.md). **Revisão:** rodada 1, depois do laudo [AUDIT_S3A](auditoria/AUDIT_S3A.md)

## Em resumo

**1. Quantas pessoas são mais sensíveis ao calor pela idade?**
Em 2022, Fortaleza tinha 365.976 moradores com 60 anos ou mais, dos quais 54.683 com 80 ou mais. Tinha também 138.704 crianças de 0 a 4 anos. Juntos, idosos e crianças pequenas eram 1 em cada 5 moradores (20,8%).

**2. Há muitos idosos em áreas de renda menor?**
**Sim, e eles são prioridade de cuidado.** Cerca de 108,5 mil idosos (3 em cada 10) moram nas áreas de menor renda, onde vivem 40% dos moradores. Desses, 50,6 mil estão em áreas onde a maioria vive em quadra sem árvore. Mais da metade dos idosos da cidade (203 mil) mora em setores com renda média de até 2 salários mínimos de 2022.

A **parcela** de idosos, porém, é maior onde a renda é maior: 21,1%, contra 9,9% nas áreas de menor renda. Com as crianças pequenas é o contrário: 4,4% e 7,2%. Por isso um único mapa da vulnerabilidade não basta: um mapa só com a porcentagem de idosos deixaria de fora boa parte de quem mora nas áreas de renda menor.

**3. Quem tem menos árvore na rua?**
Os lugares de menor renda. Neles, 51% dos moradores vivem em quadra sem árvore; nos de maior renda, 26%.

**4. Onde a população se concentra?**
Metade dela vive em cerca de 69 km², 22% da área do município.

**5. A média do bairro serve para localizar as pessoas?**
Serve mal. Espalhar a população de cada bairro por igual coloca cerca de 600 mil pessoas (24,7%) em hexágonos diferentes dos indicados pelo nosso método. É uma diferença entre dois métodos: não existe contagem real por hexágono para dizer qual acerta mais.

Este report diz **quem mora onde**. Ele não mede calor nem mostra quem adoeceu.

## O que foi feito

Dividimos a cidade em hexágonos de cerca de 12,6 hectares (H3, resolução 9). São 2.661, contando os que só tocam a borda. As contagens nas três resoluções são iguais às do `FACT-004`.

O IBGE publica o Censo por setor. Para passar do setor ao hexágono, usamos os endereços residenciais do próprio IBGE: se 30% dos endereços do setor estão em um hexágono, ele recebe 30% dos moradores. Usamos só pontos no mapa, sem rua nem número.

| Tipo | O que é |
| :--- | :--- |
| **Observado** | Totais do Censo por setor e por município; endereços por hexágono |
| **Calculado** | População, idade, renda, água e árvore por hexágono |
| **Inferido** | Cada "X" isolado nas idades esconde 1 ou 2 pessoas; todos os domicílios de um setor têm perfil igual |

## A piloto

Começamos pela **SER 7**, o caso mais difícil: 85% da área e 37% da população dela estão em setores maiores que um hexágono, as maiores parcelas entre as 12 regionais.

No teste principal, juntamos os setores em bairros, repartimos a população de volta e comparamos com o número real de cada setor.

| Erro contra a população real dos setores | Por área | Por endereço |
| :--- | ---: | ---: |
| SER 7, a partir do bairro | 44,0% | **9,0%** |
| SER 7, a partir de hexágonos maiores (res 8) | 32,2% | **7,5%** |
| Cidade, a partir do bairro | 31,1% | **6,8%** |
| Cidade, a partir de hexágonos maiores (res 8) | 25,0% | **6,4%** |

A piloto passou nos seis critérios escritos no código, e a cidade também. **Não é possível verificar que os critérios vieram antes do resultado:** nenhum commit os registrou antes da piloto. Além disso, já tínhamos visto a correlação entre endereços e domicílios da cidade (0,97) quando fixamos o mínimo de 0,95. Trate os critérios como descrição do que foi conferido, não como teste pré-registrado.

**O que o teste não prova.** Endereços e população vêm da mesma operação do IBGE; não são fontes independentes. E o teste mede o erro entre setores, não dentro do hexágono, onde não há número real para comparar.

## Quanto os atalhos distorcem

Diferença em relação ao nosso método, não em relação a uma verdade conhecida:

| | Área do setor | Média do bairro |
| :--- | ---: | ---: |
| Pessoas em hexágonos diferentes | 176.425 (7,3%) | 599.879 (24,7%) |
| Diferença típica (mediana) por hexágono com 100 ou mais pessoas | 11% | 35% |
| Desses 1.979 hexágonos, quantos diferem mais de 50% | 189 | 667 |
| Pessoas postas onde não há endereço residencial | 18.001 | 145.152 |

Ratear pela área do setor difere pouco na média da cidade, mas chega a 16% na SER 7, onde os setores são maiores.

O **nome do bairro** também esconde diferenças internas. Dar a cada hexágono a média do seu bairro muda a parcela sem árvore em 12,8 pontos percentuais, em média; a de idosos, em 2,4 pontos; e a renda, em 26%.

**Total conservado.** A soma dos hexágonos é 2.428.708. No cálculo, o resíduo é zero; no arquivo, arredondado a 4 casas, é de menos de 0,01 pessoa. Nas idades, a soma também fecha com o IBGE, depois da calibração do sigilo.

## Renda, idade e árvores

Cinco faixas com populações parecidas, segundo a renda média do responsável pelo domicílio no hexágono:

| Faixa | Renda média do lugar (R$ de 2022) | Idosos 60+ | 60+ | 80+ | 0 a 4 | Sem árvore na quadra |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| 1, menor | 751 a 1.424 | 47,6 mil | 9,9% | 1,2% | 7,2% | 50,6% |
| 2 | 1.426 a 1.685 | 60,9 mil | 12,5% | 1,6% | 6,3% | 46,4% |
| 3 | 1.686 a 2.211 | 71,8 mil | 14,8% | 2,2% | 5,6% | 40,6% |
| 4 | 2.211 a 3.645 | 82,8 mil | 17,1% | 2,7% | 5,0% | 38,0% |
| 5, maior | 3.650 a 22.532 | 102,7 mil | 21,1% | 3,6% | 4,4% | 25,8% |

O padrão se repete nos setores originais, sem rateio nenhum (60+: 9,8% a 20,9%; sem árvore: 54,8% a 23,3%). Não é efeito do rateio. Com os setores ordenados pela renda mediana, em vez da média, os extremos seguem na mesma direção (60+: 11,3% a 20,7%), embora as faixas do meio não subam em ordem.

**Como ler.** As faixas 1 e 2 somam 108,5 mil idosos, dos quais 13,6 mil com 80 anos ou mais. Idade avançada, menos renda e rua sem árvore se somam nesses lugares: **eles são prioridade, mesmo com porcentagem menor de idosos.** Isso também não diminui o risco de quem é idoso em área de renda maior.

A tabela descreve lugares, não pessoas. Dizemos "idosos que moram em áreas de renda menor" porque o dado de renda é do setor: ele não diz quanto cada idoso ganha. Também não diz que a renda causa a falta de árvore.

**Sobre a renda.** É a média do responsável pelo domicílio, e a média engana: no município ela é de R$ 3.084, mas metade dos responsáveis com rendimento recebe até R$ 1.224 (mediana). O valor por hexágono é uma aproximação, explicada em [GRADE_H3.md](../docs/data/GRADE_H3.md#renda).

Outros pontos:

- **Sem árvore:** 601 hexágonos, com 743 mil moradores, têm metade ou mais das pessoas em quadra sem árvore. O número depende do corte: 984 mil com 45% e 552 mil com 55%. A pesquisa conta árvores na via; não mede sombra nem quintal.
- **Água encanada:** 98,8% dos domicílios particulares permanentes ocupados têm água encanada dentro de casa; cerca de 10,6 mil não têm. A conta exclui 26 setores com sigilo. Esse dado distingue pouco os lugares e não mede falta d'água.

## Limites

1. **É 2022, não 2026.** A estimativa oficial de 2026 é de 2.582.360 pessoas, e não sabemos onde o crescimento ocorreu.
2. **Incerteza.** Um ruído de 20 metros nos endereços muda 1,3% da população de hexágono. Usar só coordenadas originais muda 2,3%. Em metade dos hexágonos com 100 ou mais pessoas, a variação entre as versões testadas passa de 5,6% do valor; em 1 a cada 10, de 21%. Isso não é intervalo de confiança.
3. **Pontos fora do setor.** Os pontos e os domicílios do Censo divergem em 4,5%, comparados setor a setor.
4. **Sem endereço.** Nove setores habitados (2.263 pessoas) foram repartidos por área.
5. **Sigilo.** Faltavam 771 pessoas de 80+ nos setores, 1,4% do total. Foram estimadas em 531 setores, sem deixar 80+ passar de 70+. A primeira versão tinha essa incoerência em 10 hexágonos; corrigi-la mudou menos de 35 idosos em cada número de destaque deste report.
6. **Poucos domicílios.** Em 555 hexágonos com menos de 10 domicílios, percentuais e renda ficam vazios. Eles somam 1.561 moradores. Na versão para publicação, somem também as contagens (155 hexágonos, 3,0 mil moradores).
7. **Faltam fatores.** Não medimos doença crônica, quem mora só, trabalho ao ar livre, ar-condicionado nem qualidade da moradia. População de rua não aparece.
8. **Sem índice composto.** Os indicadores saem separados. A escolha de prioridades precisa do mapa de calor das outras frentes e de método auditado.

## Conferência

Revisado depois das duas rodadas de auditoria ([R1](auditoria/AUDIT_S3A.md), [R2](auditoria/AUDIT_S3A_R2.md)). A segunda não mudou nenhum resultado deste report.

- 67 testes passaram. Parte deles refaz todas as colunas estimadas por outro caminho, a partir dos setores, em todos os hexágonos.
- Plantamos 24 erros em cópias fora do repositório, entre eles os 8 que a auditoria mostrou que passavam. Os 24 foram detectados, e a cópia sem erro passou. Detalhe em [erros_plantados.json](../data/sprint3/a_grade/erros_plantados.json).
- Nas tentativas testadas, não foi possível refazer células ocultas da versão pública por divisão nem por subtração com bairro, SER e município.
- A média de renda dos setores dá R$ 3.085,40, contra R$ 3.084,07 publicados para o município.

## Fontes

- IBGE, Censo Demográfico 2022: Agregados por Setores Censitários; Rendimento do Responsável; Características Urbanísticas do Entorno; SIDRA 4714 e 9514. Acesso em 29/12/2026.
- IBGE, CNEFE 2022, Coordenadas dos Endereços. Acesso em 29/12/2026.
- IBGE, Malha Municipal 2022 e Malha de Setores Censitários 2022. Acesso em 29/12/2026.
- Prefeitura Municipal de Fortaleza, Fortaleza em Mapas (Ipplan Fortaleza): bairros, territórios e regionais. Acesso via API de Dados Abertos.
- H3, Uber (Apache 2.0). Cálculos: Fortaleza em Dados.

URL, tamanho e SHA-256 estão em [manifesto_coleta.json](../data/sprint3/a_grade/manifesto_coleta.json). Nenhum dado ODbL foi usado. O termo de uso do IBGE não pôde ser lido (HTTP 403): `PENDENTE_VERIFICACAO`.

# S3-F: quem mora onde a superfície esquenta mais

> **RASCUNHO**, aguardando Audit Gate e Legal Gate. Fatos: [S3F.md](S3F.md). Superfície às 9h45: não é ar, sensação térmica nem noite. Associação entre lugares, não causa. S3-C: aprovada com ressalva.

## Achados

**Não há prova de que a superfície ajude a escolher onde cuidar primeiro.** Não a use como filtro. Use renda do lugar, idade e árvore na quadra.

1. **Não confirma a hipótese:** não vimos diferença clara entre lugares de menor renda e sem árvore e o resto da cidade: {{grau(A['triagem_menos_resto'])}}. No quinto mais quente estão {{pct(A['pct_quente_na_triagem'])}} dos seus moradores, contra {{pct(A['pct_quente_no_resto'])}} no resto; a diferença inclui zero. O resto mistura lugares mais frescos e mais quentes. Pode ser efeito da medida: manhã, telhado e rua juntos, média do hexágono.
2. **Renda:** só o quinto de maior renda se destaca, mais fresco: {{grau(A['renda_5_menos_demais'])}} contra os demais. O meio é mais quente que a menor renda.
3. **Árvore na quadra (IBGE):** o quinto com mais árvore é mais fresco: {{grau(A['sem_arvore_1_menos_demais'])}}. Nos outros, não há subida contínua. A copa vista do satélite acompanha melhor a superfície: correlação {{num(A['correlacao_copa_vista_do_satelite'])}}, contra {{num(A['correlacao_sem_arvore'])}} da falta de árvore na quadra.
4. **Filtrar pela superfície excluiria muita gente:** o quinto mais quente deixaria fora perto de 80% de um grupo qualquer. Aqui, de {{mil(K['central']['lugar']['idosos_e_criancas'])}} idosos e crianças, sobrariam {{mil(K['central']['lugar_e_mais_quente']['idosos_e_criancas'])}}. Nada mostra que os excluídos corram menos risco.
5. **Ela traz informação diferente, mas sem uso provado.** Renda, árvore e idade explicam {{br(100*V['renda_arvore_e_idade|cidade']['blocos_nao_vistos'],0)}}% da superfície em blocos não vistos. Porém ela quase não acompanha a sensação térmica: 0,039 em 260 pares, de só 11 estações (report 005), misturando datas. E o grupo muda: com só 3 cenas, {{br(X['mesmos_moradores_no_quinto_mais_quente_pct']['tres_cenas_emissividade_oficial'],0)}}% dos moradores do quinto mais quente continuam nele; com emissividade única, {{br(X['mesmos_moradores_no_quinto_mais_quente_pct']['tres_cenas_emissividade_unica'],0)}}%. Não testamos resultado de saúde.

| Superfície contra a mediana da cidade | Moradores | 60+ | 0 a 4 |
|:--|--:|--:|--:|
| Mais de 2 °C abaixo | {{mil(F['mais de 2 abaixo']['moradores'])}} | {{mil(F['mais de 2 abaixo']['idosos_60'])}} | {{mil(F['mais de 2 abaixo']['criancas_0_4'])}} |
| 0,5 a 2 °C abaixo | {{mil(F['0,5 a 2 abaixo']['moradores'])}} | {{mil(F['0,5 a 2 abaixo']['idosos_60'])}} | {{mil(F['0,5 a 2 abaixo']['criancas_0_4'])}} |
| Até 0,5 °C | {{mil(F['ate 0,5 de diferenca']['moradores'])}} | {{mil(F['ate 0,5 de diferenca']['idosos_60'])}} | {{mil(F['ate 0,5 de diferenca']['criancas_0_4'])}} |
| 0,5 a 1 °C acima | {{mil(F['0,5 a 1 acima']['moradores'])}} | {{mil(F['0,5 a 1 acima']['idosos_60'])}} | {{mil(F['0,5 a 1 acima']['criancas_0_4'])}} |
| 1 a 1,5 °C acima | {{mil(F['1 a 1,5 acima']['moradores'])}} | {{mil(F['1 a 1,5 acima']['idosos_60'])}} | {{mil(F['1 a 1,5 acima']['criancas_0_4'])}} |
| 1,5 °C ou mais acima | {{mil(F['1,5 ou mais acima']['moradores'])}} | {{mil(F['1,5 ou mais acima']['idosos_60'])}} | {{mil(F['1,5 ou mais acima']['criancas_0_4'])}} |

| Corte: renda, sem árvore, superfície | 60+ e 0 a 4 | km² | Com superfície | km² |
|:--|--:|--:|--:|--:|
| Estrito: 20%, 60%, 10% | {{mil(K['estrito']['lugar']['idosos_e_criancas'])}} | {{br(K['estrito']['lugar']['area_km2'],1)}} | menos de 10 hexágonos | – |
| Central: 40%, 50%, 20% | {{mil(K['central']['lugar']['idosos_e_criancas'])}} | {{br(K['central']['lugar']['area_km2'],1)}} | {{mil(K['central']['lugar_e_mais_quente']['idosos_e_criancas'])}} | {{br(K['central']['lugar_e_mais_quente']['area_km2'],1)}} |
| Amplo: 50%, 40%, 30% | {{mil(K['amplo']['lugar']['idosos_e_criancas'])}} | {{br(K['amplo']['lugar']['area_km2'],1)}} | {{mil(K['amplo']['lugar_e_mais_quente']['idosos_e_criancas'])}} | {{br(K['amplo']['lugar_e_mais_quente']['area_km2'],1)}} |

O número depende muito do corte. A diferença média para o resto inclui zero nos três.

## Método e limites

- Junção por `h3_r9`: {{br(C['com_superficie']['pct_moradores'],1)}}% dos moradores. Ficam de fora {{mil(C['sem_superficie']['moradores'])}}, em {{C['sem_superficie']['hexagonos']}} hexágonos de borda, com centro fora do município.
- Renda: parcela dos moradores nos lugares de menor renda. Árvore: mínimo de moradores sem árvore na quadra. Superfície: parcela dos moradores na superfície mais quente.
- Intervalos de 95%, ponderados por moradores, com {{A['blocos']}} blocos de 5 km: são poucos, trate como aproximados. Nas contagens, sorteamos cenas.
- O valor é a média do hexágono, não da casa. População de 2022; superfície de 2013 a 2026.
- Somas arredondadas; nenhuma tem menos de 10 hexágonos habitados.
- Refazer: `uv run scripts/sprint3/f_cruzamento/refazer.py`.

## Redação proposta para o report 008

"Onde primeiro", salvo indicação.

| Medida | Redação | Fonte |
|:--|:--|:--|
| Abertura (S3-B) | No modelo ERA5, a média sobe desde 1979; o termômetro do aeroporto não confirma, só as mínimas. | 005 |
| 1 | Cidade toda; reforço onde há menor renda e muitos idosos. Falta mapa de acesso à internet. | 004 |
| 2 | Lugares de menor renda; entre eles, com mais pessoas de 60+ e 80+, em número. Falta cruzar com as equipes de saúde. | 004 |
| 3 | Trabalho pesado ao sol, das 9h às 14h, em toda a cidade, sobretudo em fevereiro e março. | 005, protocolo |
| 4 | Onde há mais moradores. Faltam mapas de circulação e de locais com água. | 004 |
| 5 | Onde falta água e há foco do mosquito. Faltam os dois mapas; os casos do 007 são da cidade toda. | 007 |
| 7 | Creches e escolas em lugares de menor renda e com mais crianças; ordem final pelo ar medido na sala. | 004 |
| 8 | Paradas com mais embarques, espera longa e sem sombra, conferidas no local. | Falta dado de embarques |
| 9, "Como medir" | Dias de alerta e eventos dentro e fora dele, com incerteza; a rede tem um só ano. | 005 |
| 10 | Onde já alagou e há mais moradores, mesmo com previsão de pouca chuva. Falta o mapa. | 004, 007 |
| 11 | Onde ovos e casos sobem juntos, com casos de 4 semanas atrás ou a estimativa do InfoDengue. Falta dado por área. | 007, 008 |
| 13 | Caminhos até escola, posto e parada, em lugares de menor renda e sem árvore na quadra. | 004, S3-F |
| 14 | Telha fina, um pavimento, sem ar, com idosos ou crianças; medir dentro antes de escolher. Só a idade tem mapa. | 004 |
| 17 | Menor renda, pouca árvore na quadra, muito pedestre e calçada viável. Faltam os dois últimos dados. | 004, S3-F |
| 18 | Onde se cruzam falta de água, alagamento e mais moradores. Faltam os dois primeiros mapas. | 004 |
| 19 | Definição técnica do Ministério; o histórico do 007 não separa áreas. | 007 |

A superfície saiu das medidas 4, 7, 8, 13, 14 e 17 por falta de prova de que ajude.

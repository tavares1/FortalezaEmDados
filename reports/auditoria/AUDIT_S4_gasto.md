# Auditoria S4, frente `gasto`

**Auditor:** Claude (Opus 5.6). **Construtor:** Claude. Mesmo modelo: independência parcial. Não participei da construção. Consultas: 29/12/2026.

## Veredito geral: `REPROVADO`

As contas fecham. O que cai é o caso de sucesso e a frase sobre as entregas.

| Ficha | Veredito | O que achei | Gravidade |
| :--- | :--- | :--- | :--- |
| 01 Obras | Com ressalva | 10 obras, 1 antes de fevereiro, 7 depois de maio, R$ 217,9 mi e R$ 213,5 mi: conferem. Falta contexto | Relevante |
| 02 Heráclito Graça | **Reprovada** | 277 e 231 dias conferem, mas a data é da entrega, não do reservatório pronto | **Bloqueante** |
| 03 Palmeiras | Com ressalva | 90% e 7 ruas conferem; fonte única | Menor |
| 04 Promessas | Com ressalva | 2, 4 e 2 conferem; "cumprida" esconde adiamento | Relevante |
| 05 Bueiros | Com ressalva | 48/52 e 5/52 conferem; a obra incluiu tela | Menor |
| 06 Ahmedabad | Com ressalva | 2.380 ÷ 2 = 1.190 confere; falta o teste que enfraquece o resultado | Relevante |

## Bloqueantes

**B1. Ficha 02.** As fontes citadas não sustentam a frase:

- O POVO diz que o "piscinão" foi construído em outubro de 2024, testado nas chuvas de 2025 e 2026 e totalmente entregue em abril de 2025.
- O Diário do Nordeste, em 30/04/2025, diz que o reservatório sob a praça seguia "em fase de acabamento e limpeza". Não esclarece se é o mesmo.
- A entrega caiu dentro da chuva de 2025. Contar até a seguinte faz atraso parecer folga.

Trocar por: **"O reservatório da Avenida Heráclito Graça foi entregue em abril de 2025, 231 dias depois do fim previsto e já perto do fim da chuva daquele ano, segundo a imprensa. Ficou pronto para a chuva de 2026, mas atende só chuva pequena e média, segundo a Prefeitura."** Retirar 277 de `valor`.

Acrescentar ao limite: **"Em maio de 2026, um buraco se abriu na via e a galeria passou por reparo. Não achamos medição de alagamento."** ([O POVO, 19/05/2026](https://mais.opovo.com.br/jornal/cidades/2026/05/19/buraco-se-abre-na-heraclito-graca-durante-chuvas-do-fim-de-semana-em-fortaleza.html))

**B2. Seção 2 do relatório.** "Não achamos confirmação de entrega" das outras 11 obras não se sustenta. Achei o [Ancuri](https://www.portalin.com.br/in-connection/sarto-entrega-obras-de-urbanizacao-no-bairro-ancuri/): 18 ruas com drenagem, R$ 2,1 milhões, entregues em 13/01/2024. Bairro e valor batem com o cadastro.

Trocar por: **"No Ancuri, 18 ruas com drenagem foram entregues em 13 de janeiro de 2024, 19 dias antes da chuva, segundo a imprensa. Das outras 10 obras, não achamos confirmação de entrega."**

## Relevantes

**R1. Ficha 01.** O resultado depende de olhar só obras *iniciadas* em 2026. Entre as 25 sem drenagem, só 2 terminam antes de fevereiro. Não é sinal de piora nem algo próprio da drenagem. Acrescentar: **"Isso é comum: quase todas têm prazo de um ano ou mais. Em 2023, 2 de 12 acabariam antes da chuva seguinte."** Avisar que o cadastro não traz obra com drenagem em 2025.

**R2. Ficha 06.** O artigo diz que, sem 2010, ano da onda de calor, nenhuma diferença foi estatisticamente significativa. Trocar a ressalva por: **"Sem o ano de 2010, o resultado deixa de ser estatisticamente significativo."** Trocar "Planos de calor podem salvar vidas" por **"Um plano de calor pode ter evitado mortes"**.

**R3. Ficha 04.** A previsão inicial da Heráclito Graça era de 10 meses. Trocar "2 foram cumpridas" por **"2 foram cumpridas no último prazo anunciado, uma delas depois de atraso"**.

**R4. Testes.** Quase não conferem o texto das fichas, que a página publica.

## Menores

- **Ficha 05:** acrescentar **"e uma tela na saída"**. O bairro é de renda alta.
- **`obras.csv`:** no cadastro, Paupina e Maraponga são lagoas; a drenagem é no Mondubim.
- **Canais:** a ação cita 69 canais sem conclusão, mas não os 138 "alcançados". Essa notícia não está no manifesto.

## Testes

161 de 161 passaram; 9 de 9 erros do construtor foram pegos. Plantei 6 erros em cópia: **0 de 6 pegos**. Cinco em `fichas.json` (fichas 01, 02, 03, 06 e um `extra`) e um em `promessas.csv`.

## Fontes, licença e gente

- Baixei de novo o cadastro de 2026: idêntico. Abrem: entrega da Heráclito Graça, Palmeiras, canais e DOI de Salvador. Os DOIs de Ahmedabad e Montreal deram 403; li o texto guardado. Demais não reabertos.
- Consulta e licença anotadas. A do TCE não foi localizada: o jurídico decide se `obras.csv` sai.
- Sem dado pessoal, estigma, acusação ou caminho local nos arquivos publicáveis. Nomes de políticos aparecem só em endereços.

## Serve à história?

Sim, com 01 e Ancuri. **Eu cortaria a ficha 04:** oito promessas escolhidas pela frente viram placar.

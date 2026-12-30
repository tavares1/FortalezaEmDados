# Laudo de Auditoria de Dados: Sprint 3-C, rodada 2 (final)

> **Papel:** Equipe de Auditoria de Dados. **Data:** 29/12/2026. **Laudo anterior:** [`AUDIT_S3C.md`](AUDIT_S3C.md).
> **Objeto:** [`006-onde-a-cidade-esquenta.md`](../006-onde-a-cidade-esquenta.md), [`S3C.md`](../facts/propostas/S3C.md), `scripts/sprint3/c_superficie/` e `data/sprint3/c_superficie/`.
> **Limite de independência:** quem audita aqui é um agente Claude, e quem construiu a S3-C também. Este auditor não participou da construção nem da rodada 1, feita pelo Gemini. Mesmo assim, dois agentes do mesmo modelo podem errar do mesmo jeito. A seção 7 lista o que vale repetir com um modelo diferente.
> **Veredito geral: `APROVADO_COM_RESSALVA`.** Nenhum bloqueante em aberto. Ficam 2 ajustes relevantes e 8 menores. Nenhum muda uma conclusão.

## 1. Resumo

Os cinco bloqueantes da rodada 1 foram tratados. Refiz as contas centrais a partir dos arquivos brutos, com código próprio, e cheguei aos mesmos valores. As duas contestações do construtor procedem.

**O que falta:**

| Nº | Gravidade | Ajuste |
| :---: | :---: | :--- |
| **D1** | relevante | O report e a tabela de fatos não dizem que `resultados.json` e as tabelas de cenas também ficaram fora do git. Dois links vão quebrar |
| **D2** | relevante | O report diz que os testes vão "do bruto ao report". Quatro erros que plantei no texto passaram sem aviso |
| **D3** | menor | "O calor deste El Niño" no resumo contradiz o report 005 |
| **D4** | menor | Landsat 9 menos Landsat 8 é +1,5 °C, não +1,6 °C (duplo arredondamento) |
| **D5** | menor | A segunda comparação de 2026 não diz que também desconta época e satélite |
| **D6** | menor | Os 22% da cidade construída e o intervalo da construção dependem de onde caem os blocos |
| **D7** | menor | O peso da emissividade é de 0,5 a 0,7 °C conforme a cena |
| **D8** | menor | Em preto e branco, as faixas quentes intermediárias se confundem com as frias. O selo do mapa está desatualizado |
| **D9** | menor | `FONTES_SPRINT3.md` não tem linha para WorldCover, Sentinel-2, Copernicus DEM nem malha do IBGE |
| **D10** | menor | Vale dizer que o ponto mais quente não aponta irregularidade nem responsável |

As redações exatas estão na seção 5.

## 2. Bloqueantes da rodada 1

| Achado | Situação | Evidência desta rodada |
| :---: | :---: | :--- |
| **B1** linguagem de causa | **resolvido** | Li o report, a tabela de fatos, os textos de `resultados.json` e o mapa, e busquei cerca de 25 termos de causa ou promessa. As ocorrências de "efeito" são negações. "Ajudam a explicar o frescor" está marcado como inferido e não testado |
| **B2** referência | **resolvido** | As três referências estão no cabeçalho da tabela. Os coeficientes batem até a terceira casa |
| **B3** 2026 | **resolvido** | O valor sem controle saiu do texto. Mudança de 2024 e satélite entram no modelo. Ver seção 3 |
| **B4** testes | **resolvido, com D2** | As contas agora são refeitas do bruto. O texto corrido segue descoberto |
| **B5** git público | **resolvido, com D1** | Nada de derivado iria para o git. Falta ajustar o texto |

### B2, R5 e R6: modelo com blocos de 5 km

| Conta | Report | Refeito |
| :--- | ---: | ---: |
| Árvore, +10 pontos | -0,68 (-0,78 a -0,55) | -0,68 (-0,77 a -0,55) |
| Construção, +10 pontos | +0,07 (+0,01 a +0,14) | +0,07 (+0,01 a +0,13) |
| Água, +10 pontos | -0,99 (-1,10 a -0,89) | -0,99 (-1,11 a -0,87) |
| Construção, referência árvores | +0,74 (+0,66 a +0,81) | +0,74 (+0,66 a +0,80) |
| Distância do mar, +1 km | +0,04 (-0,01 a +0,08) | +0,04 (-0,01 a +0,09) |
| Explicado, cidade inteira | 80% | 80% |
| Explicado, cidade construída, 5 km | 22% | 22% |
| Explicado, cidade construída, 3 km | 28% | 28% |

Os sorteios e a origem dos blocos são diferentes dos do construtor, por isso os limites variam na segunda casa. Repeti com 9 posições da grade de blocos:

- **Cidade construída, 5 km:** de 22% a 27%. O report traz o valor mais baixo. **Com 3 km:** de 26% a 29%.
- **Construção, +10 pontos:** em 2 das 9 posições, o intervalo inclui zero (**D6**).
- **Distância do mar:** o limite inferior fica entre -0,01 e 0,00. "Não se distingue de zero" está certo.

Também refiz a cobertura do solo por outro caminho, atribuindo cada pixel de 10 m do WorldCover ao seu hexágono. Em 202 hexágonos inteiros sorteados, a maior diferença foi de 2,6 pontos percentuais.

### B4: testes e erros plantados

Em cópia externa, `04`, `05` e `06` refizeram os arquivos **idênticos, byte a byte**, incluindo o mapa. O `07` passou 80 de 80, em 15 s. O `08` detectou 14 de 14, em 64 s.

Plantei 8 erros novos, 3 nos dados e 5 em textos e tabelas. O teste do SHA-256 citado não conta como detecção, porque acusa qualquer arquivo regravado (é a regra do próprio construtor).

| Erro plantado | Detectado? |
| :--- | :---: |
| Cobertura das cenas em 5 K congelada nas 65 cenas, com a análise refeita | **sim**, 4 testes |
| +1 °C na conta de emissividade única, só onde há árvores, com a análise refeita | **sim**, 2 testes |
| Intervalo do ponto mais quente estreitado em tabela, JSON, report e fatos | só pelo SHA-256 |
| Conclusão em `resultados.json` trocada por "2026 foi mais frio" | só pelo SHA-256 |
| Resumo: "cerca de 5 °C mais fria" vira "8 °C" | **não** |
| "28% e 22%" vira "68% e 62%" | **não** |
| `NOVO-S3C-12`: -4,1 °C vira -1,4 °C | **não** |
| Tabela de cenas: 2026 passa de 7 para 12 cenas válidas | **não** |

As contas estão protegidas, então B4 deixa de bloquear. A frase do report sobre os testes promete mais do que eles fazem (**D2**). Conferi esses trechos por conta própria: a tabela de cenas por mês está certa nas 14 linhas, e os números do resumo e dos 13 fatos também, salvo D4.

### B5: o que iria para o git público

Nesta pasta, iriam 9 arquivos: o `.gitignore`, `erros_plantados.json` e 7 manifestos, além dos scripts. `git check-ignore` confirma que ficam fora os brutos, `resultados.json`, `resumo_processamento.json`, as tabelas de cenas, as tabelas por hexágono, as observações e o mapa.

- **Manifestos:** têm endereço, data, tamanho, SHA-256 e licença. Não têm token, caminho local, nome de pessoa nem medida.
- **`erros_plantados.json`:** só nomes de erros e de testes.
- **Falta (D1):** a lista do report traz 6 arquivos e omite os que o coordenador acrescentou. A tabela de fatos tem links para `resultados.json` e `cenas.csv`, que não existirão no repositório público.
- `04_processar.py` precisa de `catalogo_cenas.csv`, que agora também está fora. Quem tiver só os brutos precisa dele ou do passo 1.

## 3. 2026 (B3 e M3)

| Comparação | Report | Refeito |
| :--- | ---: | ---: |
| Principal, 5 de 65 cenas | -0,5 (-2,8 a +1,8) | -0,51 (-2,78 a +1,76) |
| Julho a setembro de 2024 a 2026, 5 de 17 | -0,6 (-1,9 a +0,8) | -0,59 (-1,95 a +0,77) |
| Sem a cena de 05/07/2026 | +0,3 (-2,2 a +2,7) | +0,27 (-2,20 a +2,74) |
| Cenas com 35% ou mais | -0,4 (-2,1 a +1,3) | -0,39 (-2,07 a +1,29) |

**O controle com só 5 cenas se sustenta?** Sim, para dizer "não dá para saber". Não serve como estimativa.

- **O modelo não está mal montado.** O termo de 2026 quase não se confunde com os outros (inflação da variância de 1,3).
- **Falta força.** Só uma diferença de cerca de 3,2 °C seria detectada com segurança.
- **O sinal depende de uma cena.** Tirando uma por vez, o valor principal vai de -0,9 a +0,3 °C. Todos os intervalos incluem zero.
- **O resultado é comum.** Sorteando 5 cenas quaisquer de 2024 a 2026, 54% dos sorteios dão diferença igual ou maior.
- **Com o ano como grupo**, o intervalo aumenta para -3,5 a +2,5 °C. O report já avisa que a incerteza real é maior.
- **A segunda comparação é mais frágil do que parece.** Com erro robusto, vai de -2,5 a +1,3 °C. Sem descontar a época, de -3,3 a +1,4 °C (**D5**).

**M3 resolvido.** 2026 tem termo próprio no modelo, então as cenas dele não puxam o nível de referência. As cenas de 2014 e 2015 estão informadas.

**Duplo arredondamento (D4).** Landsat 9 menos Landsat 8 é +1,547 °C. O script grava 1,55 e o report arredonda de novo, para 1,6. O correto é +1,5 °C.

## 4. Demais achados e contestações

### Contestações do construtor

| Item | Posição do construtor | Veredito |
| :---: | :--- | :--- |
| **R7** | Emissividade pesa perto de 0,5 °C, não 1,0 a 1,4 °C | **Procede.** Refiz a temperatura das 3 cenas pela lei de Planck. A diferença entre lugares com e sem árvores vai de -4,62 para -4,11 °C. O encolhimento é de 0,51 °C (0,36 a 0,85). Por cena, é de 0,55, 0,57 e 0,65 °C. Sem manguezal, 0,63 °C. O laudo anterior supôs 0,02 de diferença de emissividade entre árvore e cidade. O medido é de 0,010 a 0,014 |
| **R1** | 318 de 2.469 hexágonos, não 320 | **Procede.** São 320 de 2.479 quando entram os 10 hexágonos com menos de 5 observações, e 318 de 2.469 sem eles. As duas contas estão certas. A do report segue a regra do próprio mapa |

A minha conta da temperatura, antes de trocar a emissividade, difere do produto oficial em 0,13 a 0,17 °C, de modo quase constante. Isso não afeta diferenças entre lugares.

### R1 e R2: sensibilidade com a cobertura reaplicada

Todas as linhas da tabela "O mapa é estável?" foram refeitas do bruto e batem.

| Regra | Cenas | Mudam de faixa | Maior diferença |
| :--- | ---: | ---: | ---: |
| 5 K | 47 | 318 | 3,53 °C |
| Sem limite | 88 | 297 | 1,47 °C |
| Sem água | 65 | 129 | 6,09 °C |
| Sem água e sem nuvem de confiança média | 65 | 139 | 6,41 °C |

Com 5 K, 10 hexágonos ficam com menos de 5 observações, 9 deles a até 1 km do mar. O report diz isso.

### R9: o ponto mais quente

- **Confirmado:** +7,72 °C (+7,31 a +7,93 no meu sorteio), 55 observações, entre +6,0 e +8,6 °C em cada um dos 14 anos.
- **Confirmado:** com emissividade única, cai de +8,24 para +2,35 °C. O resultado é quase igual com 0,96, 0,97 ou 0,99. Ele passa do 1º para o 46º lugar entre 2.479.
- **Confirmado:** é o único hexágono com emissividade abaixo de 0,94.
- **Confirmado no Sentinel-2:** há superfícies claras (10% da área com refletância no vermelho acima de 0,52, contra 0,23 a 0,27 no limite dos 5% mais claros do recorte), e 33% a 48% da área quase não tem vegetação.
- **O texto não cita empresa, dono, atividade nem causa.** Como o código do hexágono permite achar o lugar, sugiro uma frase de proteção (**D10**).

### Quadro dos demais

| Achado | Situação | Observação |
| :---: | :---: | :--- |
| **R3** | tratado | Filtros na tabela e em `NOVO-S3C-03` e `04`. Os 9 contrastes que refiz batem |
| **R4** | tratado | Limites do WorldCover e atenuação nas cenas antigas (-4,7 e -5,4 °C) confirmados. O número de 21,9% é citado a partir do laudo da rodada 1. Não reli o relatório da ESA |
| **R5** | tratado | O resumo diz que, na cidade construída, isso explica "só uma parte pequena" |
| **R6** | tratado | Blocos de 5 km são a conta principal |
| **R8** | tratado | 157 hexágonos com água, 64 mudam mais de 0,5 °C, até 6,1 °C. Confirmado |
| **R10** | tratado em parte | Aviso das faixas está na legenda. Os extremos se separam em cinza, pelo tom e pelo ponto preto. As faixas do meio não (**D8**) |
| **M1** | tratado | 1,36% dos pixels fora da grade, conferido |
| **M2** | tratado | 5 cenas e as temperaturas de 8,5 e 27,5 °C, conferidas |
| **M4** | tratado | Manifestos órfãos removidos |
| **M4-fis** | tratado | Frase sobre metal corrigida |
| **M5** | tratado em parte | O selo ainda diz "sem auditoria" (**D8**). O ponto das dunas continua em hexágono neutro, sem erro |

**Mapa em cinza.** A claridade da faixa "1 a 1,5 °C mais quente" (72) é quase a de "2 a 4 °C mais fria" (67), em escala de 0 a 100. A de "0,5 a 1 °C mais quente" (87) é quase a de "perto da mediana" (91). Em cor, a leitura é boa. As contagens por faixa somam 2.479 e batem.

### Coerência e clareza

- **Report 005:** os 260 pares e a correlação de 0,039 conferem. A pergunta 4 do resumo fala em "o calor deste El Niño", mas o 005 diz que a maior parte do salto de outubro a dezembro de 2026 não se explica pelo El Niño (**D3**).
- **Report 008:** usa a S3-C só como pista de "onde primeiro", junto com outros dados, e avisa que superfície não é temperatura do ar. Não usa a diferença entre lugares como promessa de plantio. Coerente.
- **Resumo:** uma pessoa sem formação técnica entende. São frases curtas, sem sigla, com aviso claro de que não é o ar. "Em quase toda a cidade construída" se sustenta: 85% dos hexágonos construídos estão no máximo 0,5 °C abaixo da mediana ou acima dela.

## 5. Redação sugerida

Apliquei os textos de D1 a D7 e de D10 em cópia externa. O `07` passou 80 de 80.

**D1, relevante. Report, "Arquivos e como refazer", primeiro parágrafo:**

> Tudo fica em `data/sprint3/c_superficie/`. **Fora do git público até o Legal Gate:** `resultados.json`, `resumo_processamento.json`, `catalogo_cenas.csv`, `cenas.csv`, `cenas_usadas.csv`, `cenas_por_mes_ano.csv`, `lst_h3_r9.parquet` e `.csv`, `camadas_h3_r9.parquet`, `observacoes_h3_cena.parquet`, `observacoes_outras_mascaras.parquet`, `mapa_lst_h3_r9.png` e os brutos. O motivo está em [Fontes](../006-onde-a-cidade-esquenta.md#fontes-e-atribuição). **No repositório público ficam** os scripts, os manifestos com o SHA-256 de cada bruto e `erros_plantados.json`. Os números principais estão nas tabelas deste report. Quem tem os brutos e `catalogo_cenas.csv` gera tudo de novo em cerca de um minuto, com os passos 4 a 6. Sem eles, comece do passo 1.

No report, o link de "Fontes" deve ser `#fontes-e-atribuição`.

**D1, em `S3C.md`.** Trocar "Evidência: [links]" pelo texto abaixo e apagar ", fora do git público" da linha de `lst_h3_r9.parquet`:

> Evidência: `resultados.json`, `cenas.csv` e `lst_h3_r9.parquet`, em `data/sprint3/c_superficie/`. Os três estão fora do git público até o Legal Gate e são gerados de novo pelos scripts 04 e 05.

**D2, relevante. Report, "Testes".** Trocar a frase que começa com "Eles refazem as contas" por:

> Eles refazem as contas do bruto até `resultados.json`, com código próprio, em todas as cenas e em todos os hexágonos, inclusive os de borda. Também conferem as tabelas de resultado deste report. **Não conferem** a tabela de cenas por mês, todos os números do texto corrido nem todos os itens da tabela de fatos. A auditoria refez esses à parte.

**D3. Resumo, pergunta 4:** trocar "O calor deste El Niño aparece no satélite?" por:

> O calor de 2026 aparece no satélite?

**D4. Report e `NOVO-S3C-11`:** trocar "+1,6 °C (+0,2 a +2,9)" por "+1,5 °C (+0,2 a +2,9)". Em `05_analisar.py`, na função `regressao`, gravar `C` e `ic95_C` com 3 casas. Depois, rodar `05`, `06`, `07` e `08` e atualizar em `S3C.md` o SHA-256 de `resultados.json`. Trocar só o texto faz o `07` falhar.

**D5. Report, "2026 e os outros anos":** trocar "A segunda usa só anos com os mesmos dados de atmosfera e os mesmos meses." por:

> A segunda usa só anos com os mesmos dados de atmosfera e os mesmos meses, e também desconta época e satélite. São só 17 cenas, e o intervalo fica mais largo com outras formas de cálculo.

**D6. Report, "O que acompanha as diferenças entre lugares".** Depois de "a conta mais exigente.", acrescentar a primeira frase. Antes do item "Mar e altitude", acrescentar o segundo texto:

> Com blocos de 5 km em outras posições, vai de 22% a 27%.

> - **Construção contra capim, arbusto e solo exposto:** o intervalo começa quase em zero e chega a incluí-lo quando os blocos mudam de posição. Trate como diferença muito pequena.

**D7. Report, emissividade.** Depois de "perto de um décimo.", acrescentar:

> Em cada cena, sozinha, encolhe de 0,5 a 0,7 °C.

**D8. Report, seção "O mapa"**, acrescentar o texto abaixo. No rodapé do mapa, trocar "RASCUNHO, sem auditoria." por "RASCUNHO, aguardando Legal Gate.":

> Use o mapa em cor. Em preto e branco, só a faixa mais quente se reconhece, pelo ponto preto. As outras faixas quentes se confundem com as frias.

**D9. `docs/legal/FONTES_SPRINT3.md`:** acrescentar linhas para ESA WorldCover 2021, Sentinel-2, Copernicus DEM GLO-30 e Malha Municipal do IBGE. O texto de licença já está nos manifestos e no report. As pendências continuam `PENDENTE_VERIFICACAO`.

**D10. Report, "O ponto mais quente do mapa".** No fim da conclusão, acrescentar:

> Ele também não aponta irregularidade nem responsável.

## 6. Status dos fatos

Status de auditoria. **Nenhum fato está `LIBERADO`:** todos dependem do Legal Gate.

| ID | Status | O que foi conferido e o que observar |
| :--- | :---: | :--- |
| `NOVO-S3C-01` | `AUDITADO` | 12:45:15 a 12:48:52 UTC nas 413 passagens |
| `NOVO-S3C-02` | `AUDITADO` | 88 de 413, 65 de julho a dezembro, nenhuma de outubro a dezembro de 2026 |
| `NOVO-S3C-03` | `AUDITADO` | -5,32 e -4,48 °C refeitos. Filtros e limite do manguezal declarados |
| `NOVO-S3C-04` | `AUDITADO` | -1,42 e -1,77 °C refeitos. Filtro de construção declarado |
| `NOVO-S3C-05` | `AUDITADO` | Associação, com referência declarada. A parte da construção é muito pequena e sensível aos blocos (D6) |
| `NOVO-S3C-06` | `AUDITADO` | Não se distingue de zero. Não vale para o ar |
| `NOVO-S3C-07` | `AUDITADO` | O fato é "não dá para dizer". O número não deve ser citado sozinho |
| `NOVO-S3C-08` | `AUDITADO` | -1,16 e -1,19 °C refeitos |
| `NOVO-S3C-09` | `AUDITADO` | Lido de novo no metadado do USGS |
| `NOVO-S3C-10` | `AUDITADO` | 2.479 hexágonos, 9 a 65 observações, -5,8 a +1,4 °C |
| `NOVO-S3C-11` | `PENDENTE_VERIFICACAO` | -1,6 °C confere. +1,6 °C deve ser +1,5 °C. Passa a `AUDITADO` com D4 |
| `NOVO-S3C-12` | `AUDITADO` | -4,6 e -4,1 °C refeitos. Só 3 cenas, ordem de grandeza |
| `NOVO-S3C-13` | `AUDITADO` | Valores conferem. Deve sair sempre com "valor em dúvida" |

## 7. O que vale repetir com um modelo diferente

1. **Emissividade (R7).** Refazer a temperatura das 3 cenas pela lei de Planck. É a contestação que derruba um número do laudo do Gemini.
2. **2026 (B3).** Decidir, sem ver este laudo, se 5 cenas permitem alguma conclusão e quais controles usar.
3. **Leitura de causa e promessa (B1).** Ler o report 006 e a tabela de fatos com olhos de leitor leigo. Modelos iguais tendem a aceitar as mesmas frases.
4. **Cidade construída (R5 e R6).** Refazer os 22% e 28% com outro método de validação espacial.
5. **Erros plantados no texto (D2).** Plantar erros novos em números do resumo e da tabela de fatos.

## 8. Como verifiquei

- Cópia externa dos scripts, dos dados e dos brutos já coletados. Nenhuma cena foi baixada de novo. Os arquivos auditados estavam idênticos antes e depois.
- Código próprio, sem importar o do construtor: temperatura, máscaras, medianas por hexágono e por cena nas 413 passagens, sensibilidades, modelos, contrastes, comparação de anos, NDVI, emissividade e intervalos.
- **Não verifiquei:** o relatório de validação da ESA, os termos do Planetary Computer, o anexo da ESA para o Copernicus DEM e a licença da malha do IBGE. NDVI do Sentinel-2, distância do mar e altitude por hexágono foram refeitos só pelo `07`, não por código meu.

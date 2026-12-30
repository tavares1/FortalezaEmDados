# Laudo de Auditoria de Dados: Sprint 3-C (calor de superfície)

> **Papel:** Equipe de Auditoria de Dados, independente. **Data:** 29/12/2026.
> **Objeto:** [`reports/006-onde-a-cidade-esquenta.md`](../006-onde-a-cidade-esquenta.md), [`reports/facts/propostas/S3C.md`](../facts/propostas/S3C.md), `scripts/sprint3/c_superficie/`, `data/sprint3/c_superficie/` (incluindo `mapa_lst_h3_r9.png`).
> **Veredito geral: `REPROVADO`.** São **5 achados bloqueantes**, **10 relevantes** e **5 menores**. A coleta das 413 cenas, a engenharia raster e a aritmética bruta estão corretas e reproduzem byte a byte; **nenhuma cena precisa ser baixada novamente**. Todas as correções envolvem texto, reanálises em `05_analisar.py`, ampliação de `07_testar.py` e bloqueio de arquivos no git público até o *Legal Gate*.

---

## 1. Resumo Executivo

**O que está bem feito.**
1. **Reprodutibilidade exata:** reexecutados `04_processar.py`, `05_analisar.py` e `07_testar.py` em cópia externa ao repositório (lendo `raw/` no lugar), todos os **10 arquivos gerados** saíram **idênticos byte a byte** (mesmo SHA-256), e 27/27 testes passaram.
2. **Aritmética a partir do bruto conferida:** código independente (sem importar `comum.py`), em **6 cenas sorteadas** (`seed=20261229`) e **250 hexágonos × 65 cenas** (`seed=20261229`), reproduziu o conjunto exato de hexágonos, `n_observacoes` sem divergência (`0`), `lst_mediana_C` (erro máx. `0,000063 °C`) e `dif_cidade_C` (erro máx. `0,000062 °C`).
3. **Integridade de arquivos:** 30/30 hashes SHA-256 sorteados (`seed=20261229`) entre os 1.208 registros de manifestos conferem, bem como os 6 hashes citados em `S3C.md`. Nenhum token SAS nem PII vazou nos CSVs/JSONs.
4. **Cautela sobre ar vs superfície e sobre 2026:** o report acerta ao frisar que LST às 9h45 não é temperatura do ar/sensação térmica e que 5 cenas não permitem concluir se 2026 foi mais quente ou mais frio.

**O que reprova (5 achados bloqueantes):**

| ID | Item | Achado bloqueante | Resumo da evidência |
| :---: | :---: | :--- | :--- |
| **B1** | 6 | Linguagem causal atribuída a regressão observacional transversal | Report e `NOVO-S3C-05` chamam coeficientes de OLS de "efeito" e usam verbos de intervenção ("Trocar 10%... aumenta 0,07 °C / reduz 0,68 °C", "a árvore reduz 0,53 °C") |
| **B2** | 6 | Referência omitida e afirmação enganosa sobre `"Mais construção" explica menos que "menos árvore"` | Linha 32 omite "e solo exposto" da referência (separando solo exposto, construção sobe para `+0,096 °C`); com árvore na referência, `+10% construído` vale **`+0,744 °C`** e `so_construido` explica `R²_blocos = 0,513` (variância compartilhada `R² = 0,457`, `r = -0,70`) |
| **B3** | 8 | Quebra de 01/01/2024 (GEOS-IT) e diferença L9−L8 são significativas nos dados e distorcem o `-1,1 °C` de 2026 | Regressão conjunta `residuo_C ~ post24 + is_L9` nas 65 cenas: **`post24 = -1,61 °C` (`p = 0,013`)** e **`is_L9 = +1,46 °C` (`p = 0,029`)**; report minimiza como "diferenças pequenas" e destaca `-1,1 °C` sem ajuste |
| **B4** | 11 | Suíte `07_testar.py` é cega a todos os cálculos analíticos e deixou passar **3 de 3** erros plantados pela auditoria | Adulterar `resultados.json` (2026 para `+2,5 °C`, R² para `0,15`, água para `+0,5 °C`), deslocar `lst_mediana_C` em `+3 °C`/zerar `frac_mangue` e `st_qa_mediana_K`, ou injetar viés de `+0,8 °C` em `dif_cidade_C` passou com **27/27 testes verdes** |
| **B5** | 12 | Arquivos derivados de fontes com licença não confirmada ou sem atribuição estão fora do `.gitignore`, prontos para o git público | `lst_h3_r9.parquet`/`.csv`, `camadas_h3_r9.parquet`, `observacoes_*.parquet` e `mapa_lst_h3_r9.png` derivam de Copernicus DEM GLO-30 (Anexo ESA não lido), Planetary Computer (`license: proprietary`, termos não lidos) e IBGE (`PENDENTE_VERIFICACAO`), além de WorldCover CC BY 4.0 sem metadado/link de licença |

### Quadro de Vereditos por Item

| Item | Verificação | Veredito | Achados |
| :---: | :--- | :---: | :--- |
| **1** | Reexecução externa (`04`, `05`, `07`) e comparação | **`APROVADO`** | M4 (manifestos órfãos, tratado no item 12) |
| **2** | Recálculo independente do bruto (6 cenas, 250 hexágonos) e bits `QA_PIXEL` no guia USGS | **`APROVADO_COM_RESSALVA`** | R1, M1 |
| **3** | Troca de corte `ST_QA` (5 K → 6 K) após dados parciais | **`APROVADO_COM_RESSALVA`** | R2 |
| **4** | Exclusão de 5 cenas por `lst_p05_C < 22 °C` | **`APROVADO_COM_RESSALVA`** | M2 |
| **5** | Grupos de árvores (-5,3; -4,5; -1,4 °C) e WorldCover 2021 | **`APROVADO_COM_RESSALVA`** | R3, R4 |
| **6** | Modelo (R² em blocos, Moran 0,41, colinearidade, frações, linguagem) | **`REPROVADO`** | **B1**, **B2**, R5, R6 |
| **7** | Emissividade e NDVI (dependência circular) | **`APROVADO_COM_RESSALVA`** | R7 |
| **8** | 2026 contra anos anteriores e troca atmosférica em 2024 | **`REPROVADO`** | **B3**, M3 |
| **9** | Orla, distância do mar, pixels mistos, telhado metálico e aeroporto | **`APROVADO_COM_RESSALVA`** | R8, R9, M4-fis |
| **10** | Mapa (`mapa_lst_h3_r9.png`) | **`APROVADO_COM_RESSALVA`** | R10, M5 |
| **11** | Erros plantados (3 reproduzidos + 3 novos) e SHA-256 (30 arquivos) | **`REPROVADO`** | **B4** |
| **12** | Direito de uso e arquivos impróprios para git público | **`REPROVADO`** | **B5**, M4 |

---

## 2. Achados Detalhados por Item

### Item 1. Reexecução de `04`, `05` e `07` fora do repositório — **`APROVADO`**

Copiei todos os scripts de `scripts/sprint3/c_superficie/`, `reports/006-onde-a-cidade-esquenta.md`, `catalogo_cenas.csv` e os manifestos para diretório temporário externo ao repositório (`audit_s3c/reexec`), apontando `data/sprint3/c_superficie/raw/` e `data/sprint3/a_grade/` em leitura no lugar (sem copiar os 1,1 GB brutos e sem baixar nenhuma cena).

- `04_processar.py`: código de saída `0`.
- `05_analisar.py`: código de saída `0`.
- `07_testar.py`: código de saída `0` (**27/27 testes passaram**).
- **Comparação byte a byte (SHA-256):** **10 de 10** arquivos regenerados (`cenas.csv`, `cenas_por_mes_ano.csv`, `cenas_usadas.csv`, `lst_h3_r9.csv`, `lst_h3_r9.parquet`, `camadas_h3_r9.parquet`, `observacoes_h3_cena.parquet`, `observacoes_outros_cortes.parquet`, `resultados.json`, `resumo_processamento.json`) saíram **exatamente idênticos** aos do repositório.

---

### Item 2. Recálculo independente a partir dos brutos e conferência no guia USGS — **`APROVADO_COM_RESSALVA`**

Com código próprio (`audit_02_raw_recalc.py`, sem importar `comum.py`), reconstruí a grade de 30 m em EPSG:32624 (`x0=538680`, `y1=-406590`, `847 × 977`, `346.832` pixels no município), o mapeamento para os 2.479 hexágonos H3 r9 de centro contido (`FACT-004`) e as temperaturas diretamente dos `.npz` brutos.

**Conferência no guia oficial USGS** ([`LSDS-1619` v6.0, maio/2024](https://d9-wret.s3.us-west-2.amazonaws.com/assets/palladium/production/s3fs-public/media/files/LSDS-1619_Landsat8-9-Collection2-Level2-Science-Product-Guide-v6.pdf), baixado para verificação, SHA-256 `98ca9baafa118629c009130d6dcd7730127d81bd612337873459286a5264602e`, Tabelas 6-1, 6-2 e 6-3, pp. 18–20) e no MTL baixado (`LC09_L2SP_217062_20261017_20261021_02_T1_MTL.json`):
- `ST_B10`: UINT16, `Fill = 0`, faixa válida `293–61440`, escala `0,00341802`, deslocamento `+149,0` K. **Confere.**
- `ST_QA`: INT16, `Fill = -9999`, faixa válida `0–32767`, escala `0,01` K. **Confere.**
- `SR_B4` / `SR_B5`: UINT16, `Fill = 0`, faixa válida `7273–43636` (refletância `0` a `1`), escala `0,0000275`, deslocamento `-0,2`. **Confere.**
- `QA_PIXEL`: bits `0` (Fill), `1` (Dilated Cloud), `2` (Cirrus alta conf.), `3` (Cloud alta conf.), `4` (Cloud Shadow alta conf.), `5` (Snow), `6` (Clear), `7` (Water), `8–9` (Cloud Confidence: `01` baixa, `10` média, `11` alta), `10–11` (Shadow Conf.), `14–15` (Cirrus Conf.).

**Recálculo em 6 cenas sorteadas (`seed=20261229`)**:

| Cena sorteada | Satélite | Hexágonos (recalc = obs) | Dif. máx. `lst_C` | Dif. máx. `dif_cidade_C` | Pixels `clean5` c/ água (bit 7) | Pixels `clean5` c/ nuvem média (bits 8–9=`10`) |
| :--- | :---: | :---: | ---: | ---: | ---: | ---: |
| `LC09_L2SP_217062_20220718_02_T1` | L9 | Sim | `0,000028 °C` | `0,000045 °C` | 6.915 | 1.020 |
| `LC09_L2SP_217062_20231126_02_T1` | L9 | Sim | `0,000028 °C` | `0,000039 °C` | 1.064 | 738 |
| `LC08_L2SP_217062_20170813_02_T1` | L8 | Sim | `0,000028 °C` | `0,000027 °C` | 6.162 | 676 |
| `LC08_L2SP_217062_20231001_02_T1` | L8 | Sim | `0,000028 °C` | `0,000030 °C` | 2.148 | 191 |
| `LC09_L2SP_217062_20220819_02_T1` | L9 | Sim | `0,000028 °C` | `0,000025 °C` | 5.970 | 145 |
| `LC08_L2SP_217062_20170829_02_T1` | L8 | Sim | `0,000028 °C` | `0,000024 °C` | 4.747 | 76 |

**Recálculo em 250 hexágonos sorteados (`seed=20261229`) nas 65 cenas usadas:**
- Divergência máxima em `n_observacoes`: **`0`**.
- Divergência máxima em `dif_cidade_C`: **`0,000062 °C`** (mediana `0,000024 °C`, atribuível a float32 vs float64).
- Divergência máxima em `lst_mediana_C`: **`0,000063 °C`**.

**Achados:**
- **[Relevante] R1 — Máscara de `QA_PIXEL` deixa passar nuvem de confiança média (`22080`/`22144`) e não aplica `BIT_AGUA` (bit 7).**
  - *Local:* `scripts/sprint3/c_superficie/comum.py` (linhas 197–200) e `04_processar.py` (linha 21, importa `BIT_AGUA` sem usar).
  - *Evidência:* nas 6 cenas sorteadas, de `76` a `1.020` pixels/cena passam `(qa & 0b11111) == 0` com `Cloud Confidence = Medium` (bits 8–9 = `10`, valor `22080` conforme Tabela 6-3 do `LSDS-1619` v6), e `1.064` a `6.915` pixels/cena são água (bit 7 = `1`, valor `21952`). Na amostra de 250 hexágonos, mascarar água (bit 7) remove 2 hexágonos e altera `dif_cidade_C` em até `3,36 °C` (P95 `0,055 °C`, mediana `-0,027 °C`).
  - *Correção pedida:* documentar explicitamente no report que pixels de água (lagoas/rios/orla dentro da malha) e pixels com nuvem de confiança média permanecem na máscara; remover o import morto de `BIT_AGUA` ou adicionar teste de sensibilidade excluindo bit 7 e nuvem de confiança média (`bits 8–9 >= 2`).
- **[Menor] M1 — Faixa válida oficial de refletância/ST e pixels fora da grade H3 na mediana da cidade.**
  - *Local:* `comum.py` (linhas 203–209) e `04_processar.py` (linhas 146–154).
  - *Evidência:* `lst_celsius` e `refletancia` filtram apenas `== 0`, sem checar `QA_RADSAT` nem a faixa válida `7273–43636` (Tabela 6-1 do `LSDS-1619`); além disso, `4.720` pixels (1,36% do município) pertencem a hexágonos de borda cujo centro cai fora do polígono IBGE, mas entram na mediana da cidade (`lst[m]`).
  - *Correção pedida:* registrar na nota metodológica que a mediana da cidade é sobre pixels válidos dentro do polígono municipal (incluindo a faixa de 1,36% nas bordas) e verificar saturação/faixa válida de `SR_B4`/`SR_B5` se o NDVI Landsat for usado em análises futuras.

---

### Item 3. Troca do corte de `ST_QA` de 5 K para 6 K após ver dados parciais — **`APROVADO_COM_RESSALVA`**

Reconstruí `frac_valida` por cena sob 5 K, 6 K e sem corte (99 K) diretamente dos brutos para as 190 cenas com `ST`, além do perfil de temperatura por faixa de `ST_QA` e da contagem de trocas de faixa no mapa.

| Cenário de corte `ST_QA` | Cenas válidas (jul–dez) | Cenas 2026 (jul–dez) | Hexágonos c/ `< 5` obs. (orla `<= 1 km` / interior) | Mediana obs. na orla (`<= 1 km`) | Hexágonos que mudam de faixa no mapa | Dif. máx. vs 6 K | Correlação vs 6 K |
| :--- | ---: | ---: | :---: | ---: | ---: | ---: | ---: |
| **6 K (adotado)** | 65 | 5 | 0 (0 / 0) | 52 | referência | — | 1,0000 |
| **5 K (bug do script: mesmas 65 cenas)** | 65* | 5* | 9 (9 / 0) | 33 | 256 (10,33%) | `1,65 °C` | 0,9980 |
| **5 K correto (`frac_valida_5K >= 50%`)** | **47** | **3** | **10 (9 / 1)** | **27** | **320 (12,91%)** | **`3,53 °C`** | 0,9958 |
| **Sem corte (99 K, mesmas 65 cenas)** | 65 | 5 | 0 (0 / 0) | — | 216 (8,71%) | `1,28 °C` | 0,9987 |
| **Sem corte correto (`frac_valida_99K >= 50%`)** | **88** | **6** | 0 (0 / 0) | — | **297 (11,98%)** | `1,47 °C` | 0,9975 |

**Perfil de temperatura por faixa de `ST_QA` (pixels nas 65 cenas, relativo à mediana 6 K da cena; e anomalia dentro do mesmo hexágono):**
- `2–3 K` (1,47 M pixels): `-0,40 °C` | dentro do hexágono (`<= 3 K`): `+0,08 °C`
- `3–4 K` (9,01 M pixels): `-0,45 °C` | dentro do hexágono: `+0,13 °C`
- `4–5 K` (4,03 M pixels): `-0,81 °C` | dentro do hexágono (`4,5–5 K`): `-0,15 °C`
- `5–6 K` (2,81 M pixels): **`-1,20 °C`** | dentro do hexágono (`5,5–6 K`): **`-0,32 °C`**
- `6–7 K` (1,53 M pixels): **`-2,41 °C`**
- `7–8 K` (5,3 mil pixels): `-3,54 °C`

**Avaliação direta das três perguntas:**
1. *Há viés de escolha?* Sim — trocar o limiar de 5 K para 6 K após ver resultados parciais é decisão *post-hoc* (grau de liberdade do pesquisador). Contudo, o padrão espacial global quase não muda (`r = 0,996`, mediana `|dif| = 0,082 °C`). O impacto prático é **local** (320 hexágonos trocam de faixa) e **temporal** (5 K correto derrubaria jul–dez de 65 para 47 cenas e 2026 de 5 para 3 cenas).
2. *A justificativa ("apagava sempre os mesmos lugares, como a orla") é verdadeira?* **Parcialmente.** Nenhum hexágono fica totalmente apagado (`0` obs.), mas **9 dos 10 hexágonos** que caem abaixo de `MIN_OBS = 5` sob 5 K correto ficam na orla (`<= 1 km` do mar: Mucuripe, Meireles, Praia de Iracema, Barra do Ceará e Praia do Futuro, caindo para 1 a 4 obs., com `st_qa_mediana_K` entre `5,3` e `5,6 K`), e a mediana de observações na orla cai de 52 para 27. Já a frase *"acima do qual [6 K] a superfície aparece artificialmente fria"* simplifica um gradiente contínuo (já há resfriamento de `-0,32 °C` intra-hexágono em `5,5–6 K`, embora o salto piore acentuadamente em `6–7 K`, para `-2,41 °C`).
3. *Quais lugares mudam de faixa no mapa?* Dos 320 hexágonos alterados em `5k_proper`, 48 estão a `<= 1 km` da orla e as maiores quedas (`-1,3` a `-3,5 °C`) concentram-se em bordas de lagoas, manguezais/várzeas (ex.: Sabiaguaba/Cocó `-3,8008, -38,4455` caindo de `-3,47` para `-6,99 °C`; extremo sul/lagoas `-3,8544, -38,5356` de `-2,13` para `-4,58 °C`; orla leste/Mucuripe `-3,7094, -38,4650` de `+0,35` para `-0,92 °C`).

**Achado:**
- **[Relevante] R2 — Sensibilidade de `ST_QA = 5 K` (e sem corte) em `05_analisar.py` congela as 65 cenas de 6 K e subestima o impacto.**
  - *Local:* `scripts/sprint3/c_superficie/05_analisar.py` (linhas 113–116) e `reports/006-onde-a-cidade-esquenta.md` (tabela "O mapa é estável?" e parágrafo seguinte).
  - *Evidência:* `outros["id"].isin(sel["id"])` ignora que 18 das 65 cenas reprovam `frac_valida >= 50%` sob 5 K (e 23 cenas extras entrariam sem corte). Com seleção coerente, a diferença máxima em 5 K dobra (`1,65 → 3,53 °C`), 320 hexágonos (12,9%) mudam de faixa e 10 caem abaixo de `MIN_OBS = 5`.
  - *Correção pedida:* recomputar a sensibilidade de 5 K e 99 K reaplicando `frac_valida >= 0,50` sob cada corte (47 e 88 cenas), informar no texto quantos hexágonos mudam de faixa e ajustar a justificativa da orla para refletir os números reais (9 hexágonos abaixo de 5 observações, não "orla apagada", e viés frio crescente já entre 5 e 6 K).

---

### Item 4. Exclusão de 5 cenas por "nuvem não detectada" (`lst_p05_C < 22 °C`) — **`APROVADO_COM_RESSALVA`**

Inspecionei todas as cenas com `frac_valida >= 0,50` ordenadas por `lst_p05_C` e examinei as bandas térmicas e do vermelho (`SR_B4`) diretamente nos arquivos brutos:

| Cena | Data | Mês | `frac_valida` | `lst_p05_C` | `lst_mediana` | Mínimo | `% < 22 °C` | Refletância Vermelho (`<22 °C` vs `>=28 °C`) | Excluída? |
| :--- | :---: | :---: | ---: | ---: | ---: | ---: | ---: | :---: | :---: |
| `LC08_..._20200126` | 26/01/2020 | 1 | 0,986 | **`-6,20 °C`** | 6,33 °C | -17,32 °C | 86,3% | **0,756** vs 0,082 | Sim |
| `LC08_..._20180410` | 10/04/2018 | 4 | 0,522 | **`-3,64 °C`** | 15,49 °C | -14,40 °C | 72,3% | **0,238** vs 0,126 | Sim |
| `LC08_..._20180221` | 21/02/2018 | 2 | 0,915 | **`-2,08 °C`** | 17,35 °C | -19,04 °C | 62,8% | **0,611** vs 0,108 | Sim |
| `LC09_..._20220702` | **02/07/2022** | **7** | 0,711 | **`+0,17 °C`** | 18,69 °C | -13,31 °C | 58,1% | **0,345** vs 0,125 | **Sim (jul–dez)** |
| `LC09_..._20250405` | 05/04/2025 | 4 | 0,611 | **`+8,46 °C`** | 26,57 °C | -4,09 °C | 34,1% | **0,397** vs 0,114 | Sim |
| *Próxima cena mantida:* `LC08_..._20260705` | 05/07/2026 | 7 | 0,704 | **`+27,48 °C`** | 31,67 °C | +25,03 °C | 0,0% | — vs 0,113 | Não |

- **Regra antes ou depois?** O corte de `22 °C` foi claramente definido *após* observar cenas com nuvem omitida pelo CFMask (não há pré-registro). **Contudo**, existe um fosso físico de **19 °C** (`+8,46 °C` vs `+27,48 °C`) entre as 5 cenas com topos de nuvens frios e brilhantes (refletância vermelha 2× a 9× maior que o chão, temperaturas abaixo de zero em Fortaleza) e todas as demais cenas válidas. Qualquer limiar entre `10 °C` e `27 °C` exclui exatamente as mesmas 5 cenas.
- **Efeito no resultado:** apenas 1 cena recusada cai em jul–dez (`02/07/2022`). Reintroduzi-la no composto espacial quase não altera o mapa (`r = 0,9999`, mediana `|dif| = 0,005 °C`, máx. `0,50 °C`, 36 trocas de faixa), mas derrubaria indevidamente o nível térmico de 2022. A exclusão é tecnicamente correta e necessária.

**Achado:**
- **[Menor] M2 — Transparência sobre origem pós-hoc do corte de 22 °C e resíduos pontuais nas cenas mantidas.**
  - *Local:* `reports/006-onde-a-cidade-esquenta.md` (seção "O que foi feito", item 3).
  - *Evidência:* o texto não informa que o limiar de `22 °C` foi calibrado após inspeção das cenas (nem menciona o fosso `+8,5 °C` vs `+27,5 °C` e a data `02/07/2022`), e algumas cenas mantidas (`2023-10-17` com mín. `13,3 °C`, 0,49% `< 22 °C`; `2021-09-25` com mín. `20,9 °C`, 0,07% `< 22 °C`) ainda contêm pequena fração de pixels muito frios (possíveis sombras/bordas de nuvem não capturadas).
  - *Correção pedida:* registrar explicitamente que o filtro foi criado após detectar topos de nuvem abaixo de `8,5 °C` (com fosso até `27,5 °C`) e citar a cena `02/07/2022`.

---

### Item 5. Grupos de árvores (-5,3; -4,5 e -1,4 °C) e WorldCover 2021 — **`APROVADO_COM_RESSALVA`**

Reproduzi os 3 valores do report (`-5,32`, `-4,48`, `-1,42 °C`) e testei 16 combinações de cortes:

| Definição dos grupos (A vs B) | `n_A` | `n_B` | Dif. mediana (`dif_cidade_C`) | Dif. média |
| :--- | ---: | ---: | ---: | ---: |
| **Original:** `arv >= 50%` vs `arv < 5% & const >= 80%` (`agua < 5%`) | 250 | 687 | **`-5,32 °C`** | -5,46 °C |
| Sem filtro oculto `agua < 5%` | 270 | 690 | `-5,44 °C` | -5,63 °C |
| Variando referência: `arv < 10% & const >= 70%` | 250 | 1.014 | `-5,22 °C` | -5,37 °C |
| Variando referência: `arv < 2% & const >= 90%` | 250 | 355 | `-5,41 °C` | -5,61 °C |
| Variando corte de copa: `arv >= 40%` | 367 | 687 | **`-4,22 °C`** | -4,56 °C |
| Variando corte de copa: `arv >= 60%` | 181 | 687 | **`-5,96 °C`** | -6,12 °C |
| Variando corte de copa: `arv >= 70%` (já em `resultados.json`) | 132 | 687 | **`-6,91 °C`** | -6,95 °C |
| **Original sem mangue:** `arv >= 50% & mangue < 5%` | 168 | 687 | **`-4,48 °C`** | -4,44 °C |
| Sem mangue estrito (`mangue == 0`) | 162 | 687 | `-4,41 °C` | -4,36 °C |
| Árvore não-mangue `>= 50%` (`arv - mangue >= 50%`) | 182 | 687 | `-4,64 °C` | -4,69 °C |
| **Original urbano 20–50%:** `arv 20–50% & const >= 40%` (`agua < 5%`) | 317 | 687 | **`-1,42 °C`** | -1,40 °C |
| **Sem filtro oculto `const >= 40%`:** `arv 20–50%` (`agua < 5%`) | 524 | 687 | **`-1,77 °C`** | -1,86 °C |
| Com `const >= 50%` (`arv 20–50%`) | 221 | 687 | `-1,29 °C` | -1,23 °C |
| Com `const >= 60%` (`arv 20–50%`) | 127 | 687 | `-1,18 °C` | -1,04 °C |

**Achados:**
- **[Relevante] R3 — Critérios de filtragem omitidos no texto do Report #006 e nas propostas `NOVO-S3C-03` e `04`.**
  - *Local:* `reports/006-onde-a-cidade-esquenta.md` (seções "Em resumo" e "Árvores: a comparação em detalhe"), `reports/facts/propostas/S3C.md` (`NOVO-S3C-03` e `04`), `scripts/sprint3/c_superficie/05_analisar.py` (linhas 197 e 214–219).
  - *Evidência:* (i) todos os contrastes impõem `frac_agua < 0,05` (não citado no report); (ii) o grupo `"Urbano com 20% a 50% de árvores"` exige `frac_construido >= 0,40` (omitido no texto; sem ele, o contraste muda de `-1,42 °C` para `-1,77 °C`, e com `>= 60%` cai a `-1,18 °C`); (iii) `"sem manguezal"` significa `frac_mangue < 0,05` e `frac_arvore` agrega classes `10` (árvore) + `95` (manguezal). Embora a direção do resultado não dependa dos cortes, a magnitude exata varia bastante com o piso de copa (`-4,2 °C` em 40% até `-6,9 °C` em 70%).
  - *Correção pedida:* explicitar todos os filtros (`frac_agua < 5%`, `frac_construido >= 40%`, `frac_mangue < 5%`, inclusão da classe 95 em `frac_arvore`) na tabela do report e nas linhas `NOVO-S3C-03` e `04`.
- **[Relevante] R4 — Adequação limitada do WorldCover 2021 para arborização urbana, separação de manguezais e janela 2013–2026.**
  - *Local:* `reports/006-onde-a-cidade-esquenta.md` (seções "Árvores" e "Limites"), `04_processar.py` (linha 91).
  - *Evidência:*
    1. **Manguezais subidentificados na fonte:** segundo o relatório oficial de validação da ESA (`WorldCover_PVR_V2.0.pdf`, Tabela A2.7 — América do Sul, SHA-256 `05700af5...`), a classe **Mangroves (95)** tem acurácia do produtor de apenas **`21,9 ± 18,6%`** (usuário `66,2 ± 33,2%`), enquanto *Tree cover* (10) tem `94,9%` / `85,2%` e *Built-up* (50) tem `74,6%` / `75,5%`. No recorte Cocó/Sabiaguaba, 22 de 90 hexágonos florestados têm `frac_mangue == 0`. Assim, o subgrupo `"sem manguezal"` (`-4,5 °C`) provavelmente ainda inclui trechos de mangue rotulados como classe 10.
    2. **Árvores urbanas de pequeno porte:** em 10 m, árvores isoladas em calçadas somem (no grupo `"sem verde"`, o NDVI Sentinel-2 mediano é `0,172`, chegando a `0,258`).
    3. **Defasagem 2021 vs 2013–2026:** embora a mediana de `ΔNDVI (2020–2026 menos 2013–2019)` seja próxima de zero (`+0,0004`), 80 hexágonos sofreram variação `|ΔNDVI| > 0,10` (37 perderam, 43 ganharam), correlacionada com a variação de `dif_cidade_C` (`r = -0,304`), e o contraste arbóreo é menor em 2013–2019 (`-4,70 °C`) do que em 2020–2026 (`-5,36 °C`), sinalizando atenuação nos anos mais distantes de 2021.
  - *Correção pedida:* acrescentar nos limites que a separação `"sem manguezal"` depende da classe 95 do WorldCover (alta taxa de omissão na América do Sul) e que usar 2021 para 2013–2026 atenua o contraste nos anos iniciais (`-4,7 °C` vs `-5,4 °C`).

---

### Item 6. Modelo explicativo — **`REPROVADO`**

Reproduzi a regressão OLS, calculei VIFs, partição de variância ($R^2$), validação cruzada em blocos de 3 km (20 sementes), correlograma de Moran dos resíduos até 15 anéis (~5,2 km) e *bootstrap* em blocos de 1,5; 3; 5 e 8 km.

| Subconjunto de preditores (n = 2.479) | `R²` amostra | `R²` blocos 3 km (média 20 sementes) | Coeficientes principais (°C por +10% ou unidade) |
| :--- | ---: | ---: | :--- |
| **Modelo principal (5 vars)** | 0,8139 | **0,8035** | `arv -0,679`, `const +0,072`, `agua -0,995`, `mar +0,040`, `alt +0,125` |
| **Só `arvore + agua`** | 0,7966 | **0,7901** | `arv -0,760`, `agua -1,105` |
| **Só `arvore`** | 0,5881 | 0,5809 | `arv -0,750` |
| **Só `construido`** | 0,5255 | **0,5130** | `const +0,493` |
| **Só `construido + agua`** | 0,5857 | — | — |
| **Com `solo_exposto` separado (6 vars)** | 0,8163 | 0,8055 | `arv -0,648`, `const +0,096`, `agua -0,967`, `solo +0,172` |
| **Referência = `arvore` (6 vars)** | 0,8163 | 0,8055 | **`const +0,744`**, `herb +0,648`, `solo +0,820`, `agua -0,319` |
| **Só cidade construída (`const >= 50%`, n=1.643)** | 0,3272 | **0,2777** (0,285 no script) | `arv -0,533`, `const +0,007`, `agua -0,513` |

- **Colinearidade (VIFs no modelo principal):** `arvore10 = 2,19`, `construido10 = 2,49`, `agua10 = 1,23`, `dist_mar_km = 1,20`, `altitude10 = 1,36`. Não há instabilidade numérica severa (`VIF < 2,5`), mas a correlação `r = -0,70` e a soma das frações igual a `1` fazem com que **`R² = 0,4565`** seja variância **compartilhada** entre árvore e construção (`R²` único de árvore = `0,220`; único de água = `0,137`; único de construção dado o resto = `0,0045`).
- **Correlograma de Moran dos resíduos:** anel 1 (~0,35 km) = `0,408`; anel 2 (~0,7 km) = `0,227`; anel 3 (~1,0 km) = `0,161`; anel 4 (~1,4 km) = `0,119`; anel 6 (~2,1 km) = `0,079`; anel 8 (~2,8 km) = `0,048`; anel 10 (~3,5 km) = `0,034`; anel 15 (~5,2 km) = **`-0,001`**.

**Achados:**
- **[Bloqueante] B1 — O report e `NOVO-S3C-05` chamam de "efeito" e de troca causal o que é associação transversal.**
  - *Local:* `reports/006-onde-a-cidade-esquenta.md` (linhas 32, 81, 90, 91, 96, 100), `reports/facts/propostas/S3C.md` (`NOVO-S3C-05`), `05_analisar.py` (`"efeitos_C"`).
  - *Evidência:* apesar de a tabela "O que foi feito" avisar que o modelo mostra associação, o texto diz: `"Trocar 10% da área de capim e arbusto por construção aumenta 0,07 °C (0,02 a 0,15). Trocar por árvore reduz 0,68 °C (0,56 a 0,76)"`, `"a árvore reduz 0,53 °C a cada 10%"`, `"o efeito da árvore e o da água se mantêm"`, coluna `"Efeito na superfície"`, e `NOVO-S3C-05` usa `"Efeito associado a +10% da área"`. Um modelo OLS transversal não identifica efeito de intervenção (plantar/construir).
  - *Correção pedida:* substituir "efeito", "trocar ... aumenta/reduz" por linguagem estritamente associativa (ex.: `"diferença média associada a +10 pontos percentuais de cobertura"`, `"hexágonos com +10% de árvores e menos capim/solo exposto tendem a ser 0,68 °C mais frios"`).
- **[Bloqueante] B2 — Omissão de "solo exposto" na referência do resumo e interpretação enganosa de `"Mais construção" explica menos que "menos árvore"`.**
  - *Local:* `reports/006-onde-a-cidade-esquenta.md` (linha 32: `"O que contraria a hipótese da sprint"`).
  - *Evidência:* a linha 32 afirma `"Trocar 10% da área de capim e arbusto por construção aumenta 0,07 °C (0,02 a 0,15)"`, omitindo `solo_exposto` (que compõe a referência do modelo principal junto com capim/arbusto). Quando `solo_exposto` é controlado (`com_solo_exposto`), o coeficiente de construção passa a **`+0,096 °C`** (`+0,10 °C`). Mais grave: o contraste pequeno (`+0,07 °C`) decorre de comparar construção contra *capim/arbusto/solo exposto*; quando a referência é *árvore*, `+10% construído` associa-se a **`+0,744 °C`**. Isoladamente, `frac_construido` explica `R²_blocos = 0,513` (contra `0,581` de `frac_arvore`), e `0,457` da variância é compartilhada entre ambas (`r = -0,70`).
  - *Correção pedida:* corrigir a categoria de referência na linha 32 (ou usar o modelo com `solo_exposto` separado) e reformular o tópico para explicar que, **além da falta de árvores** (que substitui construção e compartilha quase metade da variância), substituir capim/solo exposto por construção acrescenta pouco (`+0,07` a `+0,10 °C`).
- **[Relevante] R5 — A frase `"Vegetação e água explicam quase tudo o que conseguimos explicar"` omite a variância compartilhada e a queda de R² para 28% na cidade construída.**
  - *Local:* `reports/006-onde-a-cidade-esquenta.md` (seção "Em resumo", item 3).
  - *Evidência:* na cidade inteira, `arvore + agua` realmente atinge `R²_blocos = 0,790` contra `0,804` do modelo completo (98,3% do explicado). Porém, (a) grande parte disso (`0,457`) é compartilhada com menor fração construída, e (b) nos 1.643 hexágonos urbanos (`>= 50%` construídos, 66% do município), o modelo inteiro explica só **`28,5%`** (`R²_blocos`), deixando 71,5% sem explicação.
  - *Correção pedida:* qualificar a frase no resumo deixando claro que isso vale para os contrastes amplos do município inteiro (parques/lagoas vs área urbana), mas que dentro da cidade construída o modelo explica menos de 30% da variação.
- **[Relevante] R6 — Blocos de 3 km são menores que o alcance da autocorrelação residual (~5 km).**
  - *Local:* `05_analisar.py` (linhas 141–156) e `reports/006-onde-a-cidade-esquenta.md` (seção "Por quê: o modelo").
  - *Evidência:* o Moran residual ainda é `+0,048` em ~2,8 km e `+0,034` em ~3,5 km, zerando apenas em ~5,2 km (`-0,001`). Consequentemente, os ICs de 3 km subestimam a variância de preditores de variação espacial suave (`dist_mar_km` e `altitude10`), que em blocos de 5 km (e 8 km) cruzam zero (`dist_mar: [-0,011; +0,081]`, `alt: [-0,019; +0,340]`).
  - *Correção pedida:* adotar blocos de 5 km como inferência principal (ou erro espacial de Conley / modelo de erro espacial) e reportar o correlograma de Moran ou justificar a escala espacial escolhida.

---

### Item 7. Emissividade e NDVI (dependência circular) — **`APROVADO_COM_RESSALVA`**

A explicação na seção `"Vegetação e temperatura vindas do mesmo satélite"` está correta ao apontar que a dependência existe e que trocar o NDVI pelo do Sentinel-2 não elimina o ajuste de emissividade dentro da LST do Landsat. Contudo, é **incompleta**:

- **[Relevante] R7 — Explicação omite o ASTER GED, o mecanismo real de ajuste e a ordem de grandeza física do artefato.**
  - *Local:* `reports/006-onde-a-cidade-esquenta.md` (seção "Vegetação e temperatura vindas do mesmo satélite") e `reports/facts/propostas/S3C.md` (`NOVO-S3C-08`).
  - *Evidência:* segundo `LSDS-1619` v6.0 (seções 3.2 e 7.2.1, pp. 13–14 e 27), o Landsat C2 L2 **não** calcula a emissividade apenas a partir do NDVI da cena: parte da base global **ASTER GED (100 m)** e usa o NDVI/NDSI da cena Landsat para *ajustar temporalmente* a emissividade da parcela vegetada (e onde falta ASTER GED, o pixel ST sai vazio). Além disso, como `corr(ndvi_landsat, ndvi_s2) = 0,985`, o teste com Sentinel-2 descarta apenas ruído atmosférico/transiente comum à mesma cena, não a dependência estrutural embutida no `ST_B10`. Pela lei de Planck em `10,9 μm` (~313 K), `+0,01` de emissividade reduz a temperatura recuperada em ~`0,5–0,7 °C`; como o salto de emissividade entre urbano (`~0,96–0,97`) e vegetação (`~0,985–0,99`) é da ordem de `~0,02`, a parcela atribuível ao ajuste de emissividade é da ordem de `1,0–1,4 °C` (~15%–25% do contraste total de ~`6–7 °C`), relevante, mas longe de explicar sozinha toda a relação física (evapotranspiração e sombreamento).
  - *Correção pedida:* completar a explicação citando o ASTER GED (100 m) com ajuste temporal por NDVI, esclarecer que o teste com Sentinel-2 descarta ruído da mesma cena (não a emissividade estática) e indicar a ordem de grandeza física do efeito de emissividade (ou inspecionar a banda `ST_EMIS` em cenas-amostra).

---

### Item 8. 2026 contra anos anteriores e troca de dados atmosféricos em 2024 — **`REPROVADO`**

A comparação aplicou desconto de época (polinômio quadrático no dia do ano, `dia` e `dia²`, sobre o nível de cena `cp` obtido via *median polish*, `R² = 0,211`), e a conclusão qualitativa **`"não dá para dizer"`** está **correta**: com 5 cenas em jul–set/2026 (nenhuma válida em out–dez/2026; das 9 passagens de out–dez, 7 tiveram `frac_limpa < 40%` e 2 ficaram em `42,6%` e `37,3%`) e desvio residual de `2,22 °C` entre cenas, o poder estatístico de 80% só detectaria diferenças acima de ~`3,0–3,7 °C`.

**Porém, a auditoria descobriu um erro grave no tratamento da quebra de 2024 e da mistura Landsat 8 / Landsat 9:**

| Regime / Satélite (65 cenas usadas, jul–dez) | `n` | Média `residuo_C` | Mediana `residuo_C` | DP |
| :--- | ---: | ---: | ---: | ---: |
| Pré-2024 (GEOS-5 FP-IT) — Landsat 8 | 39 | `+0,081 °C` | `+0,480 °C` | 2,461 |
| Pré-2024 (GEOS-5 FP-IT) — Landsat 9 (2022–2023) | 7 | `+1,584 °C` | `+1,761 °C` | 0,946 |
| **Pós-2024 (GEOS-IT) — Landsat 8 (2024–2026)** | 9 | **`-1,486 °C`** | **`-1,602 °C`** | 1,754 |
| **Pós-2024 (GEOS-IT) — Landsat 9 (2024–2026)** | 10 | **`-0,089 °C`** | `+0,312 °C` | 1,446 |

**Regressão OLS nas 65 cenas (`residuo_C ~ post24 + is_L9`):**
- **`post24` (a partir de 01/01/2024, troca GEOS-5 FP-IT → GEOS-IT confirmada em `LSDS-1619` v6, p. 14 e p. 28):** **`-1,606 °C`** (`EP = 0,627`, `t = -2,56`, **`p = 0,0129`**). Mesmo sem os 3 extremos frios (`< -4 °C`: `2021-09-25`, `2023-10-17`, `2026-07-05`), a queda pós-2024 permanece **`-1,57 °C`** (`-1,15 °C` no teste *t* sem controlar satélite, `p = 0,0116`).
- **`is_L9` (Landsat 9 vs Landsat 8):** **`+1,455 °C`** (`EP = 0,649`, `t = +2,24`, **`p = 0,0286`**; em 2022–2026, `+1,567 °C`, `p = 0,0139`).
- **Efeito de 2026 controlando `post24` e `is_L9`:** **`-0,528 °C`** (`EP = 1,114`, `t = -0,47`, `p = 0,637`). Comparando apenas jul–set de 2026 contra jul–set de 2024–2025: **`-0,51 °C`** (`IC95: -3,50 a +2,48 °C`).

**Achados:**
- **[Bloqueante] B3 — Quebra de `-1,61 °C` em 2024 (GEOS-IT) e deslocamento de `+1,46 °C` (L9 − L8) não foram modelados e invalidam a comparação principal `2026 menos 2013-2025` (`-1,1 °C`).**
  - *Local:* `reports/006-onde-a-cidade-esquenta.md` (linhas 30 e 118–132), `reports/facts/propostas/S3C.md` (`NOVO-S3C-07`), `scripts/sprint3/c_superficie/05_analisar.py` (linhas 224–245).
  - *Evidência:* o texto classifica o efeito da troca de 01/01/2024 como *"Diferenças pequenas entre antes e depois podem vir daí"*, quando nos próprios dados a queda pós-2024 é de **`-1,61 °C` (`p = 0,013`)** (tanto em L8 quanto em L9!) e o viés L9−L8 é de **`+1,46 °C` (`p = 0,029`)**. Comparar 2026 (100% pós-2024, 60% L9) com 2013–2025 (77% pré-2024, 88% L8) produz um `-1,12 °C` fortemente confundido por mudança de reanálise atmosférica e mistura de sensores.
  - *Correção pedida:* reportar explicitamente a quebra pós-2024 (`-1,6 °C`) e o deslocamento L9 vs L8 (`+1,5 °C`), remover `-1,1 °C` (2013–2025 sem ajuste) como comparação principal no resumo e em `NOVO-S3C-07`, substituindo pela comparação dentro do regime pós-2024 (`2024–2025`, preferencialmente jul–set) e/ou controlada por regime e satélite.
- **[Menor] M3 — Vazamento leve no ajuste sazonal e janela assimétrica (jul–set vs jul–dez).**
  - *Local:* `05_analisar.py` (linhas 224–236).
  - *Evidência:* o polinômio sazonal (`dia`, `dia²`) é ajustado usando também as 5 cenas de 2026, e compara jul–set/2026 com jul–dez/2013–2025. Refazer sem vazamento (`2013–2025` no treino) dá `-1,14 °C` (`IC95: -4,41 a +2,12`); restringir a jul–set dá `-1,12 °C` (vs 2013–2025) e `-0,51 °C` (vs 2024–2025).
  - *Correção pedida:* ajustar a curva sazonal apenas no período de referência (ou incluir dummies de mês/jul–set) e explicitar que os anos 2014 e 2015 têm apenas 1 cena cada.

---

### Item 9. Orla, distância do mar, pixels mistos, telhado metálico e aeroporto — **`APROVADO_COM_RESSALVA`**

Verifiquei a composição dos 119 hexágonos a `< 0,5 km` do mar (228 a `< 1 km`) e dos 113 hexágonos recortados na borda municipal (`n_pixels < 130`), bem como os 20 hexágonos mais quentes e os 15 hexágonos muito construídos (`>= 80%`) mais frios:

- **Pixels mistos na orla:** a `< 0,5 km` do mar, `frac_agua` média é `4,5%` (vs `1,7%` no interior) e `frac_solo_exposto` (areia/praia/duna) é `14,8%` (vs `2,0%` no interior). Os 22 hexágonos costeiros com `frac_agua > 5%` têm mediana `-0,95 °C` (esfriados por pixels de água não mascarados), enquanto os 46 hexágonos costeiros secos com areia (`frac_solo > 10%`) têm mediana `+0,26 °C`.
- **Robustez do coeficiente de `dist_mar_km` (`+0,040 °C/km`):**
  - Excluindo `< 0,5 km` do mar (`n=2.360`): `+0,045 °C/km` (`IC95 3km: +0,009 a +0,081`).
  - Excluindo `< 1,0 km` do mar (`n=2.251`): `+0,053 °C/km` (`+0,013 a +0,087`).
  - Excluindo `frac_agua > 1%` (`n=2.249`): `+0,043 °C/km` (`+0,006 a +0,081`).
  - Excluindo bordas recortadas (`n_pixels < 130`, `n=2.366`): `+0,043 °C/km`.
  - Somente urbano seco (`const >= 50%`, `agua < 1%`, `dist >= 0,5 km`, `n=1.519`): `+0,038 °C/km` (`-0,006 a +0,082`).
  - Conclusão: há contaminação local por água/areia nos hexágonos costeiros (ver R8), mas ela **não** distorce a conclusão global de que distância do mar pesa pouco na LST matinal.
- **Aeroporto e ponto extremo:** em `< 1,2 km` do aeroporto (`n=36`), a mediana é `+1,18 °C`, 13 hexágonos superam `+1,5 °C` e o máximo é **`+3,66 °C`** (`8980104eed7ffff`). Porém, o hexágono mais quente de Fortaleza **não** é o aeroporto nem as dunas: é **`8980104eb37ffff`** (`-3,7284, -38,5666`, zona oeste/industrial, `61%` construído, `37%` herbáceo), com **`+7,72 °C`** (`lst_mediana_C = 46,68 °C`, `IC95: 7,29 a 7,93 °C`, 55 cenas, persistentemente entre `+6,0` e `+8,6 °C` em todos os 14 anos de 2013 a 2026!).
- **Hexágonos densamente construídos mais frios (`const >= 80%`, `agua < 5%`):** os 15 mais frios (`-1,41` a `-2,58 °C`, ex.: `-3,7259, -38,5070`) concentram-se em **Meireles/Aldeota** (`dist_mar` mediana `1,33 km`, área verticalizada com sombras extensas às 9h45 e coberturas claras/reflexivas).

**Achados:**
- **[Relevante] R8 — Contaminação local de hexágonos costeiros/estuarinos por água não mascarada.**
  - *Local:* `04_processar.py` (ausência de filtro `BIT_AGUA`) e `reports/006-onde-a-cidade-esquenta.md` (seção "Limites").
  - *Evidência:* hexágonos na linha de costa e foz de rios misturam pixels de mar/estuário com terra (deslocamento de até `3,36 °C` em nossa amostra de 250 hexágonos ao mascarar bit 7), o que cria bordas azul-escuras no mapa sem avisar que misturam lâmina d'água com solo.
  - *Correção pedida:* avisar nos limites (e na legenda do mapa ou texto da orla) que hexágonos da borda costeira e de lagoas incluem pixels de água na mediana, e que `dist_mar_km` foi verificada como robusta à exclusão dessa faixa.
- **[Relevante] R9 — Anomalia térmica extrema e persistente de `+7,72 °C` (`8980104eb37ffff`) omitida no report.**
  - *Local:* `reports/006-onde-a-cidade-esquenta.md` (seção "Em resumo", item 1) e `S3C.md` (`NOVO-S3C-10`).
  - *Evidência:* `8980104eb37ffff` (`-3,7284, -38,5666`) supera o 2º lugar (`+3,66 °C`, aeroporto) em mais de `4 °C` durante toda a série 2013–2026 (`55` cenas), possivelmente grande complexo industrial/galpões ou fonte térmica pontual, sem qualquer menção ou verificação no report.
  - *Correção pedida:* verificar o alvo físico em `(-3,7284, -38,5666)` (ex.: galpão industrial/metalúrgico/infraestrutura) e documentar o extremo no report e em `NOVO-S3C-10` para evitar interpretação errônea como "calor residencial".
- **[Menor] M4-fis — Imprecisão física sobre emissividade de telhado metálico.**
  - *Local:* `reports/006-onde-a-cidade-esquenta.md` (seção "Limites", item 4).
  - *Evidência:* o texto afirma *"Telhado metálico pode aparecer mais frio ou mais quente do que é, por causa da emissividade"*. Em metal nu/galvanizado, a emissividade real é muito baixa ($\varepsilon \approx 0,1–0,4$) frente à assumida no ASTER GED ($\sim 0,90–0,97$), o que **subestima** a LST recuperada (faz o telhado parecer *artificialmente mais frio*); quando um galpão metálico pintado/oxidado aparece muito quente no satélite, decorre principalmente de alta absorção solar + baixa inércia térmica (calor real de superfície) com emissividade próxima à assumida.
  - *Correção pedida:* ajustar a frase para explicar que metal polido/galvanizado tende a parecer *mais frio* do que está por baixa emissividade, enquanto telhados metálicos escuros/oxidados atingem temperaturas reais muito altas de superfície.

---

### Item 10. Mapa (`data/sprint3/c_superficie/mapa_lst_h3_r9.png`) — **`APROVADO_COM_RESSALVA`**

Inspecionei o PNG em alta resolução e conferi `06_mapa.py` contra `lst_h3_r9.parquet`:
- **Contagens por faixa:** conferem 100% (`98 + 292 + 527 + 657 + 432 + 240 + 114 + 119 = 2.479`), todos os valores dentro de `[-20, 20]`.
- **Escala e norte:** barra de `5 km` exata em EPSG:31984 (UTM 24S); seta `N` presente e correta.
- **Área do hexágono:** média real em Fortaleza = `0,12635 km²` (subtítulo diz `"cerca de 0,13 km²"`, correto).
- **Marcos geográficos:** os 4 pontos (`Parque do Cocó`: 100% árvore, `-8,43 °C`; `Aeroporto`: pista, `+2,75 °C`; `Lagoa da Messejana`: 88% água, `-8,81 °C`; `Dunas da Sabiaguaba`: 87% solo exposto, `-0,14 °C`) caem nos alvos corretos.
- **Risco de confusão com temperatura do ar e linguagem estigmatizante:** subtítulo destaca em maiúsculas `"NÃO é a temperatura do ar nem a sensação térmica"`; rodapé declara `"O resultado descreve condições do lugar, não as pessoas que vivem nele"`; não há nomes de bairros nem ranking estigmatizante.

**Achados:**
- **[Relevante] R10 — Assimetria forte das faixas apenas em nota minúscula e luminância igual dos extremos sob protanopia/P&B.**
  - *Local:* `scripts/sprint3/c_superficie/06_mapa.py` (linhas 25–28 e 55) e `mapa_lst_h3_r9.png`.
  - *Evidência:* (i) as faixas positivas têm largura de `0,5 °C` (`0,5–1`; `1–1,5`; `>1,5`), enquanto as negativas têm largura de `1,5` a `2,0 °C` (`0,5–2`; `2–4`; `4–6`; `>6`), amplificando visualmente o vermelho; o aviso `"As faixas não têm todas a mesma largura"` aparece escondido na última linha do rodapé (fonte 7,5 pt), não no título da legenda. (ii) Na simulação de daltonismo (matrizes Viénot/Machado em CIELAB), os pares frio vs quente mantêm boa separação cromática (`ΔE >= 32,0` em protanopia; `>= 40,5` em deuteranopia; `>= 51,6` em tritanopia; adjacentes `>= 14,3`), **porém** os dois extremos têm luminância $L^*$ quase idêntica sob protanopia (`25,1` vs `24,4`) e próxima em visão normal (`22,9` vs `31,4`), confundindo-se em impressão preto e branco.
  - *Correção pedida:* mover o aviso de faixas desiguais para o título da legenda (ou acrescentar nota clara junto à legenda), e considerar ajustar o vermelho mais escuro (ex.: levemente mais claro/alaranjado ou paleta *ColorBrewer RdBu* verificada em luminância) se houver uso em impressão monocromática.
- **[Menor] M5 — Selo de rascunho, ponto das Dunas em hexágono neutro e espigões sem hexágono.**
  - *Local:* `mapa_lst_h3_r9.png` e `06_mapa.py` (linhas 44 e 54).
  - *Evidência:* o rodapé traz `"RASCUNHO, sem auditoria"` (adequado enquanto em gate, mas não pode ser publicado assim); o ponto `"Dunas da Sabiaguaba"` marca um hexágono cinza (`-0,14 °C`), enquanto os trechos quentes de duna ficam imediatamente ao lado (`+1,5` a `+2,3 °C`); e o contorno IBGE desenha espigões costeiros vazios fora dos hexágonos de centro contido.
  - *Correção pedida:* após aprovação nos dois gates, remover o selo de rascunho e atualizar a atribuição final conforme o *Legal Gate*.

---

### Item 11. Erros plantados e integridade SHA-256 — **`REPROVADO`**

- **Conferência SHA-256 (amostra de 30 arquivos, `seed=20261229`):** **30/30 conferem (100%)** em amostra aleatória dos 1.208 registros de todos os manifestos da pasta. Adicionalmente, os **6/6** hashes SHA-256 citados em `reports/facts/propostas/S3C.md` conferem exatamente.
- **Reprodução de 3 dos 8 erros plantados em `08_plantar_erros.py` (em cópias externas):**
  1. `coluna_trocada` (`frac_arvore` ↔ `frac_construido`): **detectado** (25/27; falharam os 2 testes de correlação com `ndvi_s2`).
  2. `unidade_kelvin` (`+273,15` em `lst_mediana_C`): **detectado** (26/27; falhou `LST em graus Celsius plausiveis`).
  3. `hexagono_deslocado` (`shift(1)` nos valores): **detectado** (24/27; falharam distância do mar nos 3 pontos, mediana e contagem das observações).
- **3 novos erros plantados pela Auditoria (em cópias externas):**

| Erro plantado pela Auditoria | O que altera | Resultado em `07_testar.py` |
| :--- | :--- | :---: |
| **A1 (`resultados_adulterados`)** | Em `resultados.json`: altera `2026_menos_2013_2025` de `-1,12 [-4,12; 1,89]` para **`+2,50 [+1,20; +3,80]`**, `arvore50_sem_mangue` de `-4,48` para `-1,20`, `r2_blocos` de `0,804` para `0,150`, `agua10` de `-0,995` para `+0,500`, `dist_mar_km` de `+0,040` para `+0,800` | **NÃO DETECTADO (27/27 OK)** |
| **A2 (`lst_ic95_stqa_mangue`)** | Em `lst_h3_r9.parquet`/`.csv`: soma **`+3,0 °C`** a `lst_mediana_C`, alarga `dif_ic95_*` em **`±5,0 °C`**, zera `frac_mangue` e `st_qa_mediana_K` | **NÃO DETECTADO (27/27 OK)** |
| **A3 (`vies_dif_cidade_08C`)** | Soma **`+0,8 °C`** a `dif_cidade_C` tanto em `observacoes_h3_cena.parquet` quanto em `lst_h3_r9` (simulando erro na mediana da cidade em `04_processar.py`) | **NÃO DETECTADO (27/27 OK)** |

**Achado:**
- **[Bloqueante] B4 — A suíte `07_testar.py` não protege os resultados do modelo, dos contrastes, de 2026 nem a referência `dif_cidade_C` a partir do bruto.**
  - *Local:* `scripts/sprint3/c_superficie/07_testar.py` (linhas 95–128) e `reports/006-onde-a-cidade-esquenta.md` (linha 168: *"Testes: 27 de 27 passaram. Eles refazem contas a partir do bruto"*).
  - *Evidência:* os **3 erros novos** plantados pela auditoria corrompem conclusões centrais (invertem 2026 e o sinal da água, destroem R², deslocam LST absoluta em +3 °C, zeram mangue e ST_QA, e enviesam todo o mapa em +0,8 °C) e passam com **27/27 testes verdes**. Isso ocorre porque `07_testar.py`: (i) nunca recalcula `resultados.json` a partir de `lst_h3_r9.parquet` e `cenas_usadas.csv`; (ii) só verifica 11 números de `resultados.json` contra o report (omitindo 2026, sem mangue, água, mar, altitude, R², Moran e NDVI); (iii) no teste contra o bruto (3 cenas), confere apenas `lst_C` (não `dif_cidade_C` nem a mediana da cidade) e exclui todos os hexágonos de borda (`n_pixels < 130`); e (iv) não recalcula `lst_mediana_C`, `st_qa_mediana_K`, `dif_ic95_*` nem `camadas_h3_r9`.
  - *Correção pedida:* ampliar `07_testar.py` para (a) recomputar a partir de `lst_h3_r9.parquet` e `cenas_usadas.csv` os coeficientes OLS, `R²`, Moran residual, os 4 contrastes arbóreos e a comparação de 2026; (b) recalcular `lst_mediana_C` e `st_qa_mediana_K` a partir de `observacoes_h3_cena.parquet` e `dif_cidade_C` (incluindo mediana da cidade e hexágonos de borda) a partir dos brutos; (c) conferir todos os números citados no report (inclusive 2026, água, mar, altitude, R², Moran, sem mangue e NDVI); e (d) incluir os 3 erros da auditoria em `08_plantar_erros.py`.

---

### Item 12. Direito de uso e arquivos impróprios para o git público — **`REPROVADO`**

Verificação independente em fontes oficiais (requisições sequenciais com >= 1 s/host, User-Agent genérico; bloqueios/timeouts registrados sem contorno):

| Fonte | Status verificado na origem | Status via canal usado (Planetary Computer / FTP) | Situação de atribuição no Report #006 |
| :--- | :--- | :--- | :--- |
| **Landsat 8/9 C2 L2** | **Livre com crédito** (`usgs.gov/faqs/...`, HTTP 200: *"no restrictions on Landsat data downloaded from the USGS"*; pede *"courtesy of the U.S. Geological Survey"*) | STAC Planetary Computer informa **`"license": "proprietary"`**; página de termos do host exige JS e **não foi lida** | Cita USGS e avisa sobre `proprietary` no Planetary Computer. Pendente *Legal Gate* |
| **Sentinel-2 L2A** | **Livre, pleno e aberto** (*Sentinel Data Legal Notice* PDF, `sentinels.copernicus.eu`, HTTP 200, SHA-256 `fa2955ff...`): autoriza reprodução, distribuição, adaptação e combinação, com crédito `"Contains modified Copernicus Sentinel data [Year]"` | STAC Planetary Computer informa **`"license": "proprietary"`**; manifesto ainda diz *"termo Copernicus Sentinel nao lido. PENDENTE_VERIFICACAO"* | Crédito `"Contains modified Copernicus Sentinel data 2023-2026"` correto; atualizar manifesto e aguardar *Legal Gate* quanto ao host |
| **Copernicus DEM GLO-30** | Página do Copernicus Data Space (HTTP 200) indica acesso ao público geral e exige o aviso `"produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved"`; **porém** o PDF integral do *ESA Mission-Specific Annex* (`spacedata.copernicus.eu`) **deu timeout** e não foi lido | STAC Planetary Computer informa **`"license": "proprietary"`**; manifesto registra *"termo do Copernicus DEM nao lido. PENDENTE_VERIFICACAO"* | Aviso DLR/Airbus presente no report, mas texto integral da licença continua não lido (`PENDENTE_VERIFICACAO`) |
| **ESA WorldCover 2021** | **CC BY 4.0** confirmado no STAC e em `esa-worldcover.org/en/data-access` (HTTP 200) | STAC informa `CC-BY-4.0` | Cita crédito ESA WorldCover e `CC BY 4.0`, mas **omite o link para a licença e a indicação de alterações** exigidos pelo §3(a) da CC BY 4.0 |
| **Malha Municipal IBGE 2022** | `Leia_me.pdf` no FTP do IBGE (HTTP 200, SHA-256 `749f6392...`) alerta que limites são aproximados e não servem para delimitação oficial ou ambiental/econômica de estuários/costas; **sem licença SPDX explícita** | `PENDENTE_VERIFICACAO` (página geral IBGE deu HTTP 403 na Sprint 1-B) | Marcado `PENDENTE_VERIFICACAO` no report; aguarda *Legal Gate* |

**Achados:**
- **[Bloqueante] B5 — Arquivos em `data/sprint3/c_superficie/` que NÃO devem ir ao git público como estão.**
  - *Local:* `data/sprint3/c_superficie/` e `.gitignore`.
  - *Evidência:* `data/**/raw/` já está no `.gitignore` (1,1 GB brutos protegidos). Porém, **fora de `raw/`** e atualmente **não ignorados pelo `.gitignore`**, estão os seguintes arquivos que **não devem ir ao git público como estão**:
    1. **`lst_h3_r9.parquet` (231 KB), `lst_h3_r9.csv` (392 KB) e `camadas_h3_r9.parquet` (178 KB):** redistribuem colunas derivadas diretamente de **Copernicus DEM GLO-30 (`altitude_m`)** (Anexo ESA não lido / `proprietary` no STAC), **Sentinel-2 e Landsat via Microsoft Planetary Computer (`ndvi_s2`, `lst_*`, `dif_*`)** (termos do host não lidos / `proprietary`) e **Malha IBGE 2022** (`PENDENTE_VERIFICACAO`), além de **ESA WorldCover 2021** (`frac_*`) sem metadado/arquivo de atribuição CC BY 4.0 (link + indicação de alterações) acoplado. **Principal risco de redistribuição indevida:** `camadas_h3_r9.parquet`, `lst_h3_r9.parquet` e `lst_h3_r9.csv`.
    2. **`observacoes_h3_cena.parquet` (3,71 MB) e `observacoes_outros_cortes.parquet` (1,76 MB):** tabelas intermediárias binárias grandes (5,47 MB combinados), derivadas de Landsat via Planetary Computer (termos não lidos) e regeneráveis em ~30 s por `04_processar.py`.
    3. **`mapa_lst_h3_r9.png` (709 KB):** carrega marca `"RASCUNHO, sem auditoria"` e deriva de Landsat via Planetary Computer + IBGE sem liberação do *Legal Gate*.
  - *Correção pedida:* (a) impedir o envio desses derivados ao git público (via `.gitignore` ou quarentena local) até o *Legal Gate* ler os termos do Planetary Computer, o Anexo ESA do Copernicus DEM GLO-30 e o termo da Malha IBGE 2022 (ou baixar Landsat/Sentinel-2 diretamente de fontes oficiais USGS/Copernicus Data Space); (b) no Report #006, acrescentar link para a CC BY 4.0 (`https://creativecommons.org/licenses/by/4.0/`) e declaração explícita de modificações para o ESA WorldCover 2021; (c) atualizar `manifesto_s2_*.json` com a verificação do *Sentinel Data Legal Notice*.
- **[Menor] M4 — Manifestos órfãos de coletas descartadas na pasta.**
  - *Local:* `data/sprint3/c_superficie/manifesto_catalogo_20261229T191613Z.json` e `manifesto_s2_20261229T192013Z.json`.
  - *Evidência:* são registros de execuções anteriores substituídas 2–3 minutos depois (`191855Z` e `192313Z`); no caso de `s2`, os arquivos apontados têm SHA-256 diferente e não são lidos por `04_processar.py` nem verificados por `07_testar.py`.
  - *Correção pedida:* remover ou mover os dois manifestos substituídos antes de versionar a pasta.

---

## 3. Status Sugerido para os Fatos Propostos (`reports/facts/propostas/S3C.md`)

Nenhum fato deve receber `LIBERADO` no status jurídico até parecer humano no *Legal Gate*. Para o **Status Auditoria** no `FACTS_LOG.md`:

| ID | Fato resumido | Status Auditoria sugerido | Justificativa e ajuste necessário |
| :--- | :--- | :---: | :--- |
| `NOVO-S3C-01` | Hora da passagem Landsat 8/9: 9h45–9h49 local, órbita 217 | **`AUDITADO`** | Conferido nos 413 registros de `cenas.csv` (nas 65 usadas: 12h45:48 a 12h48:25 UTC = 9h45–9h48 local). |
| `NOVO-S3C-02` | Cenas válidas: 88/413 (21%); 65 jul–dez; 0 out–dez/2026 | **`AUDITADO`** | Conferido; manter na observação que depende do corte pós-hoc `ST_QA <= 6 K` (com 5 K são 47 cenas jul–dez) e da exclusão de 5 cenas por `p05 < 22 °C`. |
| `NOVO-S3C-03` | Arborizadas vs sem verde: -5,3 °C (-5,8 a -4,5); sem manguezal -4,5 °C (-4,8 a -4,0) | **`PENDENTE_VERIFICACAO`** | Aritmética confere, mas faltam registrar os filtros `frac_agua < 5%`, `frac_mangue < 5%` e a alta omissão de manguezais no WorldCover 2021 (21,9% acurácia do produtor na América do Sul). Promover a `AUDITADO` após corrigir a nota. |
| `NOVO-S3C-04` | Urbano com 20% a 50% de árvores: -1,4 °C (-1,6 a -1,2) | **`CONTESTADO`** | Omite o filtro `frac_construido >= 40%` (e `frac_agua < 5%`): sem ele o valor muda para `-1,77 °C`. Corrigir a definição do grupo para passar a `AUDITADO`. |
| `NOVO-S3C-05` | "Efeito associado a +10%": árvore -0,68; água -1,00; construção +0,07 | **`CONTESTADO`** | Usa linguagem causal ("efeito"), omite na linha a referência (`capim/arbusto + solo exposto`), omite a colinearidade (`r = -0,70`) e usa IC em blocos de 3 km quando o Moran residual só zera em ~5 km. |
| `NOVO-S3C-06` | Distância do mar pesa pouco na superfície de manhã: +0,04 °C/km (0,00 a +0,08) | **`AUDITADO`** | Conferido e robusto à exclusão da orla/água; a nota já alerta que em blocos de 5 km não se distingue de zero e não vale para o ar. |
| `NOVO-S3C-07` | 2026 não se distingue dos anos anteriores: -1,1 °C (-4,1 a +1,9), 5 vs 60 cenas | **`CONTESTADO`** | A conclusão ("amostra insuficiente / não se distingue") está correta, mas o valor `-1,1 °C` é confundido pela quebra pós-2024 (`-1,61 °C`, `p = 0,013`) e pela diferença L9−L8 (`+1,46 °C`, `p = 0,029`). Substituir por comparação pós-2024 ou controlada por regime/satélite. |
| `NOVO-S3C-08` | LST e NDVI com outro satélite: -1,16 °C (S2) vs -1,19 °C (Landsat) por +0,1 NDVI | **`AUDITADO`** | Conferido; complementar a observação mencionando ASTER GED + ajuste temporal por NDVI. |
| `NOVO-S3C-09` | Escala oficial de `ST_B10`: `K = valor × 0,00341802 + 149,0` | **`AUDITADO`** | Conferido no MTL baixado e na Tabela 6-1 do guia oficial USGS `LSDS-1619` v6.0. |
| `NOVO-S3C-10` | Diferença de superfície por hexágono: 2.479 hexágonos; P5–P95: -5,8 a +1,4 °C; 9–65 obs | **`AUDITADO`** | Conferido com ressalva: registrar extremo `+7,72 °C` (`8980104eb37ffff`), pixels mistos de água na orla/lagoas e bloqueio de publicação do parquet até o *Legal Gate*. |

---

## 4. Checklist de Retorno (para Rodada 2)

Para reverter o veredito de `REPROVADO` na Rodada 2 (sem precisar recoletar imagens):
1. **[B1 + B2 + R5 + R6]** Reescrever todas as frases causais do modelo em `006-onde-a-cidade-esquenta.md` e `NOVO-S3C-05`; corrigir a categoria de referência (incluindo solo exposto ou usando o modelo com `solo10`); reformular `"Mais construção" explica menos que "menos árvore"` e qualificar a frase-resumo sobre vegetação/água (citando o R² de 28% na cidade construída); adotar blocos de 5 km (ou modelo espacial) como inferência principal.
2. **[B3 + M3]** Modelar explicitamente a quebra pós-2024 (GEOS-IT, `-1,61 °C`) e o viés L9−L8 (`+1,46 °C`) em `05_analisar.py`, substituindo o `-1,1 °C` (2013–2025 sem ajuste) como comparação principal no report e em `NOVO-S3C-07`.
3. **[B4]** Expandir `07_testar.py` para recomputar `resultados.json` (modelo, contrastes, 2026, Moran, R²), validar `dif_cidade_C` (e mediana da cidade) a partir do bruto inclusive em hexágonos de borda, validar `lst_mediana_C`, `st_qa_mediana_K`, `dif_ic95_*` e `camadas_h3_r9`, e incluir os 3 erros da auditoria (`A1`, `A2`, `A3`) em `08_plantar_erros.py`.
4. **[B5 + M4]** Impedir que `lst_h3_r9.*`, `camadas_h3_r9.parquet`, `observacoes_*.parquet` e `mapa_lst_h3_r9.png` sejam commitados ao git público antes do *Legal Gate*; acrescentar link e indicação de alterações da CC BY 4.0 (WorldCover) e remover os 2 manifestos órfãos.
5. **[R1–R4, R7–R10]** Corrigir a sensibilidade de `ST_QA = 5 K` (reaplicando `frac_valida >= 50%`, 47 cenas), explicitar os filtros ocultos dos grupos arbóreos e a omissão de manguezais no WorldCover, completar a nota de emissividade (ASTER GED), investigar/citar o extremo `+7,72 °C` (`8980104eb37ffff`), avisar sobre pixels mistos de água na orla e destacar na legenda do mapa a assimetria das faixas.

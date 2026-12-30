# Laudo de Auditoria de Dados — Sprint 3-A (Rodada 2 / Reauditoria Final)

> **Nota do coordenador (29/12/2026):** esta cópia não traz códigos e valores que permitiriam ler hexágonos com poucos moradores. Vereditos, achados e conclusões não mudaram. O laudo integral fica guardado fora do repositório público.


> **Papel:** Equipe de Auditoria de Dados (independente)  
> **Data da reauditoria:** 2026-12-29  
> **Laudo anterior preservado:** [`AUDIT_S3A.md`](./AUDIT_S3A.md) (Rodada 1 — `APROVADO_COM_RESSALVA`, 6 achados relevantes e 3 menores)  
> **Objeto reauditado:** `scripts/sprint3/a_grade/` (incl. `publica.py`), `data/sprint3/a_grade/` (incl. `exposicao_h3_r9_publica.{parquet,csv}` e `.gitignore`), [`docs/data/GRADE_H3.md`](../../docs/data/GRADE_H3.md), [`reports/004-grade-e-exposicao.md`](../004-grade-e-exposicao.md) e [`reports/facts/propostas/S3A.md`](../facts/propostas/S3A.md).  
> **Veredito Geral (Rodada 2):** **`APROVADO_COM_RESSALVA`** *(todos os 9 achados A1–A9 da Rodada 1 foram corrigidos; **zero achados bloqueantes** no Audit Gate; 2 ressalvas relevantes não bloqueantes e 1 detalhe menor registrados para manutenção futura; liberado no Audit Gate para seguir ao **Legal Gate**).*

---

## 1. Resumo Executivo e Vereditos por Bloco

| Bloco da Reauditoria | Veredito | Síntese Evidencial |
| :--- | :---: | :--- |
| **1. A1 — Hierarquia de idades e conservação de totais** | **`APROVADO`** | Verificado de forma independente direto dos brutos em **4.408 setores** e **2.661 hexágonos** (tabela interna e visão pública): **0** casos de `80+ > 70+`, **0** de `70+ > 60+`, **0** de `60+ + 0–4 > pop`; totais municipais conservados (`<= 0,005` hab. de arredondamento); recálculo independente difere em no máx. `0,00005`. |
| **2. A2 — `exposicao_h3_r9_publica`, ataques de reconstrução, `h3_pai` e `.gitignore`** | **`APROVADO_COM_RESSALVA`** | Tabela interna confirmada **fora do git** (`git check-ignore`). **0** vazamentos por divisão; **0** células recuperáveis por subtração linear sob `(bairro, ser_publica, município)`. Contestação do construtor sobre `h3_pai` **procedente** (`61` pais com 1 primária, `69` com 1 final). Dois achados novos não bloqueantes: canal lateral em `validacao_cidade.json` (`corte_45pct - corte_55pct` dá a população de 1 célula complementar sem identificá-la — **R2-1**) e assimetria pontual em complementos `< 5` de células visíveis (**R2-2**). |
| **3. A3 — Reprodução de N1–N4 e 4 erros novos (2 na tabela pública)** | **`APROVADO_COM_RESSALVA`** | **4/4** mutações da Rodada 1 (`N1`–`N4`) agora **detectadas** pela suíte ampliada (`62 passed`). Porém **4/4** mutações adversariais novas (`R2-M1` a `R2-M4`) passaram `62 passed`, revelando que `testar.py` não valida paridade de valores de `pop_dasimetrica`/`renda_resp_media`/`pct_*`/`ser` na tabela pública nem detecta todas as `cobertura_*` como `NaN` (**R2-3**). |
| **4. A4–A9 — Texto, JSON, documentação e reprodução externa** | **`APROVADO`** | Todos os ajustes A4–A9 confirmados no código, JSONs, `GRADE_H3.md`, `Report #004` e `S3A.md`. O "Em resumo" explicita claramente renda **do lugar** (não da pessoa) e traz os absolutos de idosos em áreas de menor renda. Reprodução externa **14/14 arquivos 100% byte-a-byte idênticos**, **`62 passed in 6.98s`**. |
| **5. Status final dos fatos `NOVO-S3A-01` a `NOVO-S3A-11`** | **`APROVADO`** | Todos os **11 fatos** receberam os ajustes documentais/hashes pedidos na Rodada 1 e estão prontos para promoção ao `FACTS_LOG.md` com status de Auditoria **`AUDITADO`** (mantendo pendência do Legal Gate). |

---

## 2. Verificação Item a Item dos Achados A1–A9 da Rodada 1

| ID (R1) | Gravidade (R1) | Status (R2) | Evidência Verificada na Reauditoria |
| :---: | :---: | :---: | :--- |
| **A1** | `relevante` | **CORRIGIDO** | `calibrar()` separa os 26 setores inteiros ocultos (estrutura etária municipal) dos `"X"` isolados (`1,485` a `1,639`, todos em `[1, 2]`, com teto `V01041` para `V00656`). Recálculo independente confirma **0** violações hierárquicas nos 4.408 setores e nos 2.661 hexágonos internos e públicos, com totais SIDRA conservados. |
| **A2** | `relevante` | **CORRIGIDO** | Criado `publica.py` gerando `exposicao_h3_r9_publica.{parquet,csv}` (2.092 publicados, 155 suprimidos — 141 primários + 14 complementares — e 414 `sem_moradores`, contagens inteiras, subgrupos `< 5` e taxas suprimidos em conjunto, supressão complementar via projeção linear em `(bairro_id, ser, município)`). Tabela interna bloqueada via `data/sprint3/a_grade/.gitignore`. Ressalvas novas não bloqueantes em **R2-1** e **R2-2**. |
| **A3** | `relevante` | **CORRIGIDO** | Suíte ampliada de 21 para **62 testes**, recalculando todas as 26 colunas estimadas a partir dos brutos + paridade CSV/Parquet de `grade_h3_r8/9/10` + 5 testes da visão pública. **4/4** mutações da R1 (`N1`–`N4`) detectadas. Novas lacunas de endurecimento registradas em **R2-3**. |
| **A4** | `relevante` | **CORRIGIDO** | `"lugar errado"` eliminado do Report #004 e de `validacao_cidade.json` (chave renomeada para `pessoas_realocadas_vs_dasimetrico`). Report #004 explicita que o pré-registro dos critérios da piloto não é verificável. Timestamps coerentes (`estimar.py` `16:34:15` → `piloto_ser7.json` `16:34:28` → `validacao_cidade.json` `16:35:13`). |
| **A5** | `relevante` | **CORRIGIDO** | Item 2 do "Em resumo" abre respondendo *"Há muitos idosos em áreas de renda menor? Sim, e eles são prioridade de cuidado"*, trazendo `108,5 mil` (3 em cada 10), `50,6 mil` sem árvore e `203 mil` em setores `<= 2 SM`, sempre referindo-se à **renda do lugar** ("áreas de renda menor", "setores com renda média"). Tabela de quintis agora inclui coluna absoluta `Idosos 60+` e cabeçalho `"Renda média do lugar (R$ de 2022)"`. |
| **A6** | `relevante` | **CORRIGIDO** | `GRADE_H3.md` inclui seção `### Renda` documentando `V06004 × V06001` (responsáveis com e sem rendimento) e a mediana `V06006 = R$ 1.224,00`; `Report #004` e `validacao_cidade.json` reportam a mediana e a ordenação setorial por mediana (`11,3%` a `20,7%`). |
| **A7** | `menor` | **CORRIGIDO** | `manifesto_coleta.json` inclui bloco `"dependencias"` com `fortaleza_areas_urbanizadas_2022.geojson` e `sha256` `4817773d3bb5783feae784fb2e134bdc1358e424960c07beaa076d8e3832929f` (conferido contra o arquivo em disco e validado em `grade.py`). `S3A.md` separa explicitamente SHA-256 de `ZIP` remoto e `extrato` local nos 2 brutos > 50 MB. |
| **A8** | `menor` | **CORRIGIDO** | Universos de água (`DPPO`, `V00001`), domicílios ocupados (`V0007`), `V05234` (`SALTADO`, `2.302` hab. e `-47` vs `FACT-007`), arredondamento `< 0,01` pessoa no arquivo e SHA-256 compostos (`NOVO-S3A-03`, `07`, `10`, `11`) todos corrigidos. |
| **A9** | `menor` | **CORRIGIDO** | `GRADE_H3.md` documenta a inclusão de `NV_GEO_COORD = 3` (`11.641` domicílios, sensibilidade `0,2%`, também gravada em `piloto_ser7.json` e `validacao_cidade.json`) e registra que o documento metodológico do CNEFE não foi consultado. |

---

## 3. Detalhamento Técnico das Verificações da Rodada 2

### 3.1 Bloco 1 — A1: Verificação independente da calibração hierárquica (`audit_r2_core.py`)
Reimplementando a regra de duas etapas diretamente dos brutos (`setor_basico`, `setor_demografia`, `setor_alfabetizacao`, `sidra_idade.json`, `2304400.zip`, `CE_setores_CD2022.gpkg`):

| Faixa | Ocultos (SIDRA − pub.) | Imputado nos 26 setores inteiros | `"X"` isolados | Valor por `"X"` isolado | Soma recálculo | Soma `exposicao_h3_r9.parquet` | Dif. máx. nos 2.661 hex |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `0 a 4` (`V01031`) | 113 | 10,5083 | 69 | 1,4854 | 138.704,0000 | 138.704,0000 | 0,000050 |
| `60 a 69` (`V01040`) | 112 | 15,3274 | 59 | 1,6385 | 202.314,0000 | — | — |
| `70+` (`V01041`) | 180 | 12,3991 | 107 | 1,5664 | 163.662,0000 | 163.661,9991 | 0,000050 |
| `80+` (`V00656`) | 771 | 4,1428 | 505 | 1,5185 | 54.683,0000 | 54.683,0003 | 0,000050 |
| `60+` (`V01040+V01041`) | 292 | 27,7265 | — | — | 365.976,0000 | 365.976,0006 | 0,000050 |
| População (`V0001`) | 0 | 0 | 0 | — | 2.428.708,0000 | 2.428.707,9952 | 0,000050 |

- **Hierarquia nos 4.408 setores:** `80+ > 70+` = **`0`**; `70+ > 60+` = **`0`**; `60+ + 0–4 > V0001` = **`0`**.
- **Hierarquia nos 2.661 hexágonos internos:** `80+ > 70+` = **`0`** (estrito, tolerância `0`); `70+ > 60+` = **`0`**; `60+ + 0–4 > pop` = **`0`**.
- **Hierarquia nos 2.092 hexágonos publicados (`exposicao_h3_r9_publica`):** `80+ > 60+` = **`0`**; `(60+ - 80+) < 5` = **`0`**; `60+ + 0–4 > pop` = **`0`**.

### 3.2 Bloco 2 — A2: Auditoria de privacidade e tentativas de reconstrução em `exposicao_h3_r9_publica`

1. **Isolamento da tabela interna no git:**
   - `data/sprint3/a_grade/.gitignore` ignora `/exposicao_h3_r9.parquet` e `/exposicao_h3_r9.csv`.
   - Confirmado via `git check-ignore -v` (ambos retornam match em `data/sprint3/a_grade/.gitignore`) e `git status -u` (somente `exposicao_h3_r9_publica.{parquet,csv}` aparecem como candidatos ao git).

2. **Ataques por divisão na tabela pública:**
   - **0** linhas suprimidas (`155`) têm qualquer contagem, taxa, renda ou densidade visível.
   - **0** subgrupos suprimidos têm taxa correspondente visível (`pct_idosos_60`, `pct_idosos_80`, `pct_criancas_0_4`, `pct_moradores_sem_arvore`, `pct_agua_encanada_dentro`), e **0** linhas sem `pop_dasimetrica` têm `densidade_hab_km2` visível.
   - Menores contagens visíveis: `domicilios_ocupados = 10`, `enderecos_residenciais = 12`, `pop_dasimetrica = 29`, todos os 5 subgrupos `= 5`.
   - **Assimetria pontual em complementos de células visíveis (achado menor R2-2):** `1` hexágono e outros `5` permitiam deduzir grupos com menos de 5 [retirado por privacidade].

3. **Ataques por subtração linear (eliminação de Gauss exata sobre $\mathbb{Q}$) cruzando todas as tabelas candidatas ao git:**

| Coluna atacada | Células ocultas | Rec. `(bairro, ser_pub, mun)` | Rec. `(bairro, ser_area_g9, mun)` | Rec. `(bairro, territ_g9, ser_area, mun)` | Rec. `h3_pai` (res 8) | Rec. `h3_pai + bairro + ser_pub` |
| :--- | ---: | :---: | :---: | :---: | :---: | :---: |
| `pop_dasimetrica` | 155 | **0** | **0** | **0** | 69 | 81 |
| `domicilios_ocupados` | 155 | **0** | **0** | **0** | 69 | 81 |
| `enderecos_residenciais` | 155 | **0** | **0** | **0** | 69 | 81 |
| `idosos_60` | 182 | **0** | **0** | **0** | 77 | 87 |
| `idosos_80` | 489 | **0** | 1 | 3 | 97 | 120 |
| `criancas_0_4` | 252 | **0** | **0** | **0** | 88 | 107 |
| `moradores_sem_arvore` | 226 | **0** | **0** | **0** | 86 | 104 |
| `domicilios_sem_agua_encanada_dentro` | 1.664 | **0** | 1 | 7 | 36 | 43 |

   - As grades `grade_h3_r8/r9/r10` e `rel_h3_bairro.parquet` contêm apenas chaves, áreas e geometrias (zero variáveis demográficas/de exposição). Os `7` hexágonos onde `ser` (por área, em `grade_h3_r9`) difere de `ser` (do bairro predominante, na visão pública) só seriam exploráveis em `idosos_80` (1 célula) e `agua` (1 célula) se fossem publicadas somas exatas por `ser` da grade — o que `GRADE_H3.md` proíbe explicitamente.
   - Em ataque por limites LP (`0 <= x <= 4` para `< 5`), mesmo supondo conhecimento exato das somas inteiras por bairro (que não constam no git), só seriam determinados valores exatamente iguais a `0` (`2` em `idosos_60`, `6` em `idosos_80`, `13` em `moradores_sem_arvore`) onde a soma residual do bairro inteiro é `0`.

4. **Avaliação da contestação sobre o hexágono pai (`h3_pai`, res 8):**
   - **Procedente.** Verificamos exatamente **`61` hexágonos `h3_pai`** com 1 única célula primária abaixo do corte (como citado em `GRADE_H3.md`) e **`69`** com 1 única célula suprimida na versão final (`97` para `idosos_80`). Publicar somas por `h3_pai` ao lado da visão pública `r9` abriria diferenciação geográfica imediata em `69` a `120` células. A recusa do construtor à nossa sugestão da Rodada 1 é tecnicamente mais segura.

5. **Ataques de cruzamento contra JSONs e Reports que vão para o git (`validacao_cidade.json`, `piloto_ser7.json`, `Report #004`):**
   - `piloto_ser7.json` (`147.128` hab. dos 262 setores de `RA-VII`) difere da soma dos hexágonos com `ser == 7` (`147.254,73` hab., 47 suprimidos) e não permite subtração exata.
   - `faixas_de_renda_hexagonos` em `validacao_cidade.json` contém `0` suprimidos na faixa 2 e `2` a `6` nas faixas 1, 3, 4 e 5 (somados ao arredondamento de fronteira da renda), não isolando nenhuma célula única.
   - **Canal lateral encontrado (`R2-1`, relevante, não bloqueante):** em `validacao_cidade.json`, `sensibilidade_maioria_sem_arvore` publica somas exatas da tabela interna para os cortes de 45% e 55%, o que permitia isolar um hexágono suprimido [retirado por privacidade]. Porém, **não** é possível identificar qual dos 155 `h3_r9` suprimidos é ele apenas pelos arquivos do git, nem existe total por bairro no git para alcançar a célula irmã pequena. Ainda assim, recomenda-se arredondar ou derivar esses cortes da visão pública para fechar o canal lateral.

### 3.3 Bloco 3 — A3: Reprodução de N1–N4 e 4 mutações novas (`audit_r2_mutations.py`)

| Caso | Tipo | Mutação Aplicada em Cópia Externa | Detectado? | Resultado / Diagnóstico |
| :--- | :--- | :--- | :---: | :--- |
| **N1** | Repro R1 | Inversão espacial de `renda_resp_media` (média municipal preservada) | **Sim** | `1 failed`: `test_recalculo_independente[renda_resp_media]` |
| **N2** | Repro R1 | `pct_agua_rede_geral` invertido + `sem_agua` zerado + `pct_idosos_80` trocado | **Sim** | `5 failed`: coerência, pública e 3 recálculos independentes |
| **N3** | Repro R1 | `area_municipio_m2 = 0` só em `grade_h3_r9.csv` | **Sim** | `1 failed`: `test_grade_csv_igual_ao_parquet[9]` |
| **N4** | Repro R1 | `cobertura_renda`/`arvore = 0` e `pop_sens_max = 999999` | **Sim** | `3 failed`: recálculos independentes das 3 colunas |
| **`R2-M1`** | **Novo (pública)** | **Só em `exposicao_h3_r9_publica`:** inverte `renda_resp_media`, dobra `pop_dasimetrica` (2x) e inverte `pct_moradores_sem_arvore` (`100 - x`) | **NÃO** | **`62 passed`** — `testar.py` não confere valores da tabela pública contra a interna fora dos 5 subgrupos `SUB`! |
| **`R2-M2`** | **Novo (pública)** | **Só em `exposicao_h3_r9_publica`:** vaza `pct_agua_rede_geral = 1,0%` (`dentro < 5`) em célula publicada e troca `ser = 1` por `ser = 2` | **NÃO** | **`62 passed`** — só `fora >= 4` é testado em `pct_agua_rede_geral`, e `pub["ser"]` não é conferido contra `bairro_id`. |
| **`R2-M3`** | **Novo (interna)** | Apaga (`NaN`) todas as 5 colunas `cobertura_*` em `exposicao_h3_r9` | **NÃO** | **`62 passed`** — bug na linha 217 de `testar.py` (`or col.startswith("cobertura_")` permite `NaN` total e `np.allclose` em vetor vazio). |
| **`R2-M4`** | **Novo (JSON)** | Corrompe `renda`, `idosos_em_areas_de_renda_menor`, `distorcao_populacao` e `visao_publica.linhas_suprimidas` em `validacao_cidade.json` | **NÃO** | **`62 passed`** — `test_validacoes_gravadas` checa apenas flags `aprovado` e `resultado.populacao`. |

### 3.4 Bloco 4 — Reprodução externa R2 (`audit_r2_repro.py`)
Executado o pipeline completo (`preparar.py` → `grade.py` → `estimar.py --piloto` → `estimar.py` → `testar.py`) em cópia isolada fora do repositório (`audit_s3a_r2/repro_env/`), com `raw/insumos/` reconstruído do zero:
- Todos os **14 arquivos entregues** (`grade_h3_r8/9/10.{parquet,csv}`, `rel_h3_bairro.parquet`, `exposicao_h3_r9.{parquet,csv}`, `exposicao_h3_r9_publica.{parquet,csv}`, `grade_resumo.json`, `piloto_ser7.json`, `validacao_cidade.json`) reproduziram **100% byte-a-byte** (`same_bytes=True`).
- `testar.py`: **`62 passed in 6.98s`**.

---

## 4. Novos Achados e Ressalvas da Rodada 2 (Nenhum Bloqueante)

#### [R2-1] Canal lateral em `validacao_cidade.json` (`corte_45pct - corte_55pct`) isola população de 1 célula complementar
- **Gravidade:** `relevante` *(não bloqueante: não identifica o `h3_r9` da célula nem expõe célula `< 10` domicílios ou PII)*
- **Local:** `scripts/sprint3/a_grade/estimar.py` (linhas 338–341), `data/sprint3/a_grade/validacao_cidade.json` (`retrato.sensibilidade_maioria_sem_arvore`).
- **Evidência:** A diferença entre os cortes `45%` e `55%` em `validacao_cidade.json` menos a mesma diferença em `exposicao_h3_r9_publica` devolve exatamente `1` hexágono suprimido e a população dele [retirado por privacidade].
- **Correção pedida:** Na próxima manutenção (ou antes de abrir `validacao_cidade.json` externamente), arredondar somas populacionais dos cortes de sensibilidade e de `visao_publica.moradores_nas_linhas_suprimidas` à centena/milhar ou calculá-las sobre a visão pública.

#### [R2-2] Assimetria pontual na supressão de complementos `< 5` em células visíveis da visão pública
- **Gravidade:** `menor` *(não bloqueante)*
- **Local:** `scripts/sprint3/a_grade/publica.py` (linhas 70–81), `data/sprint3/a_grade/exposicao_h3_r9_publica.{parquet,csv}`.
- **Evidência:** Em `1` hexágono, a contagem de domicílios sem água encanada deixa visível por subtração um grupo menor que 5 [retirado por privacidade]; em `5` hexágonos publicados, `moradores_com_arvore < 5` fica dedutível de `pct_moradores_sem_arvore` (incluindo `2` com `100%` sem árvore).
- **Correção pedida:** Aplicar em `publica.py` a mesma checagem simétrica já usada em `pct_agua_rede_geral` (`(domicilios_ocupados - domicilios_sem_agua_encanada_dentro) < 5` para água encanada).

#### [R2-3] Lacunas de cobertura em `testar.py` na tabela pública, nas colunas `cobertura_*` e em `validacao_cidade.json`
- **Gravidade:** `relevante` *(não bloqueante: os dados atuais foram conferidos corretos por reprodução byte-a-byte)*
- **Local:** `scripts/sprint3/a_grade/testar.py` (linhas 135–138, 217–219, 250–275).
- **Evidência:** As 4 mutações novas **`R2-M1` a `R2-M4`** (Seção 3.3) passaram **`62 passed`**, incluindo inversão de renda, dobra de população e inversão de árvore na própria tabela candidata a publicação (`exposicao_h3_r9_publica`), vazamento de `dentro < 5` em `pct_agua_rede_geral`, troca de `ser`, e apagamento total (`NaN`) das 5 colunas `cobertura_*`.
- **Correção pedida:** Em `testar.py`: (1) validar paridade de **todas** as colunas numéricas e taxas visíveis de `exposicao_h3_r9_publica` contra `exposicao_h3_r9` (respeitando o arredondamento documentado) e conferir `pub["ser"]` contra `rel_h3_bairro.parquet`; (2) checar também `dentro >= 4` em `pct_agua_rede_geral`; (3) em `test_recalculo_independente`, exigir `a.notna() == (refeito["pop_dasimetrica"] > 0)` para `cobertura_*` (removendo o bypass de `NaN` total); (4) conferir as principais métricas agregadas de `validacao_cidade.json` contra `exposicao_h3_r9`.

---

## 5. Status Final Sugerido para os Fatos `NOVO-S3A` (`reports/facts/propostas/S3A.md`)

*(Prontos para incorporação em `reports/facts/FACTS_LOG.md` após o Legal Gate; nenhum fato sai como `LIBERADO` sem revisão jurídica humana.)*

| ID Proposto | Status Auditoria Final | Status Jurídico Sugerido | Observação Final da Auditoria |
| :--- | :---: | :---: | :--- |
| `NOVO-S3A-01` | **`AUDITADO`** | `PENDENTE_REVISAO` | Totais SIDRA 9514 confirmados ao vivo (`365.976` 60+; `54.683` 80+; `138.704` 0–4). |
| `NOVO-S3A-02` | **`AUDITADO`** | `PENDENTE_REVISAO` | Contagens `FACT-004` e `312,3528 km²` confirmadas; dependência da Sprint 1 (`4817773d...`) registrada no manifesto e verificada em `grade.py`. |
| `NOVO-S3A-03` | **`AUDITADO`** | `PENDENTE_REVISAO` | `1.034.146` nos dois brutos e `124.398` `NV=2` confirmados; ambos os SHA-256 (`coordenadas_enderecos` e `setor_basico`) agora citados. |
| `NOVO-S3A-04` | **`AUDITADO`** | `NAO_APLICAVEL` | Teste cego confirmado (`31,1%`/`6,8%` cidade; `44,0%`/`9,0%` SER 7), com nota de não-independência. |
| `NOVO-S3A-05` | **`AUDITADO`** | `NAO_APLICAVEL` | `176.425` (`7,3%`) e `599.879` (`24,7%`) confirmados; redação alinhada ("hexágonos diferentes", diferença entre métodos) em todos os artefatos. |
| `NOVO-S3A-06` | **`AUDITADO`** | `NAO_APLICAVEL` | `562` hexágonos, `69,5 km²` (`22%` da área) confirmados. |
| `NOVO-S3A-07` | **`AUDITADO`** | `NAO_APLICAVEL` | Confirmado pós-A1 (`108.509` / `29,6%` nas 2 menores faixas; `50.644` sem árvore; `203.109` / `55,5%` em `<= 2 SM`; proporções `9,9%→21,1%` e `7,2%→4,4%`), com renda explicitada como **do lugar**, nota de `V06001` e mediana `R$ 1.224`. |
| `NOVO-S3A-08` | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`50,6%` a `25,8%` nos hexágonos; `54,8%` a `23,3%` nos setores). |
| `NOVO-S3A-09` | **`AUDITADO`** | `NAO_APLICAVEL` | Confirmado (`601` hexágonos, `cerca de 743 mil` moradores, `cerca de 95 mil` idosos 60+; cortes 45%/55% exatos). |
| `NOVO-S3A-10` | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`531` setores = `505` isolados + `26` inteiros ocultos; `771` / `1,4%`); SHA-256 de ZIP remoto e de extrato local ambos registrados. |
| `NOVO-S3A-11` | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`849.455 / 860.090 = 98,8%` em DPPO de `4.280` setores publicados); SHA-256 de `Domicílio 2` (ZIP + extrato) e `Domicílio 1` registrados. |

---

## 6. Rastreabilidade e Pendências

- **Arquivo criado nesta rodada:** apenas [`reports/auditoria/AUDIT_S3A_R2.md`](./AUDIT_S3A_R2.md). [`AUDIT_S3A.md`](./AUDIT_S3A.md) e todos os demais arquivos do repositório permaneceram intactos.
- **Scripts e evidências externas (em `audit_s3a_r2/`):** `scripts/audit_r2_core.py` → `outputs/audit_r2_core.json`; `scripts/audit_r2_mutations.py` → `outputs/audit_r2_mutations.json`; `scripts/audit_r2_repro.py` → `outputs/audit_r2_repro.json`; `scripts/check_r2_details.py`.
- **Pendências:**
  1. **Audit Gate:** **nenhuma pendência bloqueante** (`APROVADO_COM_RESSALVA`; ressalvas não bloqueantes **R2-1**, **R2-2** e **R2-3** recomendadas para manutenção/endurecimento antes de eventual abertura pública de `validacao_cidade.json` ou novas alterações em `publica.py`).
  2. **Legal Gate (bloqueio de publicação externa):** parecer jurídico pendente sobre os termos de uso do IBGE (HTTP 403 em `www.ibge.gov.br` e `servicodados.ibge.gov.br`), revisão da visão pública `exposicao_h3_r9_publica` e revisão final do Report #004 antes de publicação externa ou exposição via MCP.

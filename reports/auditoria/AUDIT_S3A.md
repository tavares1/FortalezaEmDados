# Laudo de Auditoria de Dados — Sprint 3-A (Grade H3 e Exposição ao Calor)

> **Nota do coordenador (29/12/2026):** esta cópia não traz códigos e valores que permitiriam ler hexágonos com poucos moradores. Vereditos, achados e conclusões não mudaram. O laudo integral fica guardado fora do repositório público.


> **Papel:** Equipe de Auditoria de Dados (independente)  
> **Data da auditoria:** 2026-12-29  
> **Objeto auditado:** [`reports/004-grade-e-exposicao.md`](../004-grade-e-exposicao.md), [`reports/facts/propostas/S3A.md`](../facts/propostas/S3A.md), [`docs/data/GRADE_H3.md`](../../docs/data/GRADE_H3.md), `scripts/sprint3/a_grade/`, `data/sprint3/a_grade/`, confrontados com `FACT-004` em [`reports/facts/FACTS_LOG.md`](../facts/FACTS_LOG.md).  
> **Veredito Geral:** **`APROVADO_COM_RESSALVA`** *(nenhum achado bloqueante para uso interno entre frentes da Sprint 3; 6 achados relevantes e 3 menores; recomenda-se sanar especialmente A1, A2, A4 e A5 antes de publicação externa do Report #004 ou exposição pública/MCP de `exposicao_h3_r9`, e A3 para endurecimento da suíte de testes).*

---

## 1. Resumo Executivo e Vereditos por Item

| Item | Escopo da Verificação | Veredito | Síntese Evidencial |
| :---: | :--- | :---: | :--- |
| **1** | Reprodução externa e dependências fora do git | **`APROVADO_COM_RESSALVA`** | Todos os **12 arquivos** entregues (`.parquet`, `.csv`, `.json`) reproduziram **100% byte-a-byte** fora do repositório (`21 passed`). Registradas dependências fora do git (`data/sprint3/a_grade/raw/` e `data/sprint1/recalc/fortaleza_areas_urbanizadas_2022.geojson`). |
| **2** | Recálculo independente a partir dos brutos | **`APROVADO`** | Recálculo independente (sem importar código do worker nem `raw/insumos/`) nos **2.661 hexágonos** e em amostra sorteada de **200 hexágonos** (`semente=42`): diferença máxima de **`0,00005`** pessoas (arredondamento de 4 casas). Somas conferem exatamente com SIDRA 4714 e 9514. |
| **3** | Colunas do Censo (dicionário oficial IBGE e denominadores) | **`APROVADO_COM_RESSALVA`** | Todas as 27 variáveis conferem com os 4 dicionários oficiais do IBGE (sem troca de coluna nem confusão moradores/domicílios). Ressalva relevante em `V06004` ponderado por `V06001` (todos os responsáveis, com e sem rendimento) e omissão da mediana (`V06006`); detalhes menores em DPPO vs domicílios e `V05234` (`SALTADO`). |
| **4** | Tratamento do sigilo `"X"` e efeito em 80+ | **`APROVADO_COM_RESSALVA`** | A hipótese `{1, 2}` sustenta-se empiricamente para `"X"` **isolado**, mas **não** para os **26 setores inteiros ocultos** (`V01006 = X`). Misturá-los na calibração independente por faixa gera **`80+ > 70+` em 55 setores e 10 hexágonos** e `60+ + 0-4 > pop` em **8 setores**, além de variar `idosos_80` em `> 20%` em 45 hexágonos (vs `X=0`). |
| **5** | Teste cego, 24,7%/7,3%/31,1%/6,8% e critérios da piloto | **`APROVADO_COM_RESSALVA`** | Os 4 percentuais conferem exatamente. Porém **"pessoas no lugar errado"** é inadequado para divergência entre métodos (`24,7%`/`7,3%`), e o pré-registro dos critérios antes da piloto **não é verificável** (sem commit prévio, `estimar.py` editado após `piloto_ser7.json` e vazamento admitido de `r=0,97`). |
| **6** | Achado principal (idosos vs baixa renda) e números absolutos | **`APROVADO_COM_RESSALVA`** | Padrão confirmado direto nos setores sem rateio e altamente robusto a decis, quartis, tercis, faixas de SM 2022, quintis não ponderados e mediana (`V06006`). Contudo, há **108,5 mil idosos** nas 2 menores faixas e **203,1 mil (55,5%)** em setores `<= 2 SM` (**50,6 mil** em baixa renda + `>= 50%` sem árvore); omitir absolutos no "Em resumo" gera risco de leitura equivocada. |
| **7** | `NV_GEO_COORD` (documentação e sensibilidade) | **`APROVADO`** | Escolha `1 a 3` solidamente justificada pelo dicionário do CNEFE e confirmada pela sensibilidade (`NV=1` só derruba `r` de `0,969` para `0,844` e enviesa contra prédios; incluir `NV=4..6` muda apenas `0,07%` da população). |
| **8** | Privacidade em hexágonos com poucos domicílios | **`APROVADO_COM_RESSALVA`** | Confirmados **555** hexágonos com `< 10` domicílios (**417** vazios e **138** habitados; **26** com 1 único endereço). Embora não haja PII direto, expor numerador e denominador com 4 casas decimais nos 138 habitados permite **reconstruir exatamente os `pct_*` mascarados**. Proposta regra de supressão/agregação para camada pública/MCP. |
| **9** | Reprodução de 4 erros plantados + novos erros da auditoria | **`APROVADO_COM_RESSALVA`** | **4/4** erros do worker reproduzidos e detectados por `testar.py`. Porém **4/4** erros adversariais novos plantados pela Auditoria **passaram sem detecção (`21 passed`)**, incluindo inversão espacial completa de `renda_resp_media` (preservando a média municipal). |
| **10** | Afirmações do Report #004, estigmatização e manifesto | **`APROVADO_COM_RESSALVA`** | Nenhuma linguagem estigmatizante. **22/22 URLs** HTTP 200 ao vivo, **22/22 SHA-256 locais**, **22/22 tamanhos**, **19/19 `Last-Modified`** e **HTTP 403** dos termos IBGE confirmados. Pequenas extrapolações editoriais no report (A4, A8) e 2 ZIPs > 50 MB sem cópia local para re-hash direto do ZIP completo (A7). |

---

## 2. Detalhamento das Verificações (Itens 1 a 10)

### Item 1 — Reprodução externa e dependências fora do git
- **Procedimento:** Copiados para pasta isolada fora do repositório (`audit_s3a/repro_env/`) apenas `scripts/sprint3/a_grade/` (sem `__pycache__`), `data/sprint3/a_grade/raw/20261229T*` (excluindo `raw/insumos/` para forçar reconstrução), `manifesto_coleta.json`, `data/sprint2/canonico/` e `docs/data/GRADE_H3.md`.
- **Execução completa (com `fortaleza_areas_urbanizadas_2022.geojson`):** `preparar.py` (saída `0`), `grade.py` (saída `0`), `estimar.py --piloto` (saída `0`), `estimar.py` (saída `0`) e `testar.py` (saída `0`, **`21 passed in 3.19s`**).
- **Comparação com artefatos entregues:** Todos os **12 arquivos** (`grade_h3_r8/r9/r10.{parquet,csv}`, `rel_h3_bairro.parquet`, `exposicao_h3_r9.{parquet,csv}`, `grade_resumo.json`, `piloto_ser7.json`, `validacao_cidade.json`) foram **100% idênticos byte-a-byte** (`same_bytes=True`).
- **Dependências fora do git registradas:**
  1. `data/sprint3/a_grade/raw/` está no `.gitignore` (`data/**/raw/`). Pode ser reconstituído via `coletar.py`, mas os 2 ZIPs > 50 MB (`setor_domicilio2`, 84 MB; `setor_alfabetizacao`, 142 MB) são descartados após extração, permanecendo apenas os extratos CSV de Fortaleza.
  2. `data/sprint1/recalc/fortaleza_areas_urbanizadas_2022.geojson` está no `.gitignore` (`data/sprint1/recalc/fortaleza_*.geojson`) e **não** consta em `manifesto_coleta.json` da S3-A. Na execução sem esse arquivo, `grade.py` conclui com código `0` e produz grades idênticas, porém `grade_resumo.json` altera-se (`"area_urbanizada_conferida": false`, omitindo `urbanizada_centro` e `urbanizada_intersecao`), deixando sem conferência metade da alegação de `NOVO-S3A-02`.
  3. No momento da auditoria, os próprios diretórios `scripts/sprint3/a_grade/` e `data/sprint3/a_grade/` ainda não haviam sido commitados no git.

### Item 2 — Recálculo independente a partir dos brutos
- **Procedimento:** Script autônomo (`audit_items_2_to_8.py`) escrito sem importar nenhum arquivo da S3-A e sem ler `raw/insumos/`, lendo diretamente os ZIPs, extratos CSV, GeoPackage (`CE_setores_CD2022.gpkg`), malha municipal (`CE_Municipios_2022.zip`) e JSONs do SIDRA. O cruzamento espacial ponto-setor foi refeito via `shapely.STRtree` (`within`), o rateio de reserva via interseção independente em `EPSG:31984`, e a grade H3 res 9 reconstruída com `h3 4.5.1` (`2.479` centro contido / `2.661` interseção — igual ao `FACT-004`).
- **Comparação nos 2.661 hexágonos e em amostra sorteada de 200 hexágonos (`np.random.default_rng(42)`):**

| Variável | Total Oficial (SIDRA 4714 / 9514) | Soma Recálculo Independente | Soma `exposicao_h3_r9.parquet` | Dif. Máx. Abs. (2.661 hex) | Dif. Máx. Abs. (amostra 200, seed=42) | Hexágonos com dif. > 0,001 |
| :--- | ---: | ---: | ---: | ---: | ---: | :---: |
| `pop_dasimetrica` | 2.428.708 | 2.428.708,0000 | 2.428.707,9952 | 0,000050 | 0,000050 | 0 |
| `idosos_60` | 365.976 | 365.976,0000 | 365.976,0017 | 0,000050 | 0,000049 | 0 |
| `idosos_70` | 163.662 | 163.662,0000 | 163.661,9990 | 0,000050 | 0,000050 | 0 |
| `idosos_80` | 54.683 | 54.683,0000 | 54.683,0013 | 0,000050 | 0,000050 | 0 |
| `criancas_0_4` | 138.704 | 138.704,0000 | 138.704,0000 | 0,000050 | 0,000049 | 0 |
| `pop_rateio_area` | 2.428.708 | 2.428.708,0000 | 2.428.708,0000 | 0,000050 | — | 0 |
| `pop_rateio_bairro` | 2.428.708 | 2.428.708,0000 | 2.428.708,0000 | 0,000050 | — | 0 |

Todas as diferenças são puramente o arredondamento a 4 casas decimais aplicado antes de gravar o Parquet (`<= 5e-5`).

### Item 3 — Colunas do Censo (dicionário oficial IBGE e denominadores)
Todas as variáveis extraídas foram conferidas contra os 4 dicionários oficiais coletados do IBGE:

| Arquivo IBGE | Variável | Descrição Oficial (Dicionário IBGE) | Uso na S3-A / Denominador | Diagnóstico |
| :--- | :--- | :--- | :--- | :--- |
| Básico | `V0001` | Total de pessoas (`2.428.708`) | `pop_dasimetrica`, denominador de `pct_idosos_*` e `pct_criancas_0_4` | **Correto.** |
| Básico | `V0003` | Total de Domicílios Particulares (`DPPO+DPPV+DPPUO+DPIO = 1.034.146`) | Validação contra CNEFE `COD_ESPECIE=1` (`1.034.146`) | **Correto.** |
| Básico | `V0007` | Total de Domicílios Particulares Ocupados (`DPPO+DPIO = 860.747`) | `domicilios_ocupados`, corte `amostra_pequena < 10` | **Correto** (mas inclui DPIO; difere de `V00001` usado em água/renda). |
| Demografia | `V01031`, `V01040`, `V01041` | Pessoas: `0 a 4`, `60 a 69`, `70 anos ou mais` | `criancas_0_4`, `idosos_60` (`V01040+V01041`), `idosos_70` | **Correto.** |
| Alfabetização | `V00656` | Pessoas: `80 anos ou mais` (total, **não** apenas alfabetizadas; alfabetizadas 80+ é `V00760`) | `idosos_80` (soma publicada `53.912` vs SIDRA `54.683`) | **Correto** (mas calibração independente gera `80+ > 70+`; ver Item 4). |
| Domicílio 1 | `V00001` | Domicílios Particulares Permanentes Ocupados — **DPPO** (`860.090` pub.) | Denominador de `pct_agua_encanada_dentro` e `pct_agua_rede_geral`; minuendo de `domicilios_sem_agua_encanada_dentro` | **Correto matematicamente** (`V00199+V00200+V00201 == V00001` com dif. 0 nos setores sem `"X"`), mas textos chamam genericamente de `"domicílios"` sem explicitar DPPO (A8). |
| Domicílio 2 | `V00199` | DPPO, Água chega encanada até dentro da casa, apartamento ou habitação (`849.455`) | Numerador de `pct_agua_encanada_dentro`; `V00001 - V00199 = 10.635` | **Correto.** |
| Domicílio 2 | `V00111` | DPPO, Utiliza rede geral de distribuição (`780.410`) | Numerador de `pct_agua_rede_geral` (`90,8%`) | **Correto.** Confirmado por `V00463` ("possui ligação à rede geral, mas utiliza principalmente outra forma", `33.940`) e `V00464` ("não possui ligação", `43.038`) que `V00111` corresponde à **forma principal**. |
| Renda Responsável | `V06001` e `V06004` | `V06001`: Pessoas responsáveis em DPPO (`860.090`, idêntico a `V00001` com dif. 0); `V06004`: Rendimento nominal médio mensal dos responsáveis **com rendimentos** em DPPO | `renda_resp_media = sum(V06004 * V06001) / sum(V06001)` | **Ressalva relevante (A6):** `V06001` inclui responsáveis *sem* rendimento, enquanto `V06004` é a média apenas dos *com* rendimento. Como o IBGE não publica a contagem de responsáveis com rendimento por setor, trata-se de aproximação que sobrepondera setores com maior fração de responsáveis sem renda (desvio municipal: `+0,04%`, `R$ 3.085,40` vs `R$ 3.084,07`). Além disso, o arquivo traz `V06006` (mediana = `R$ 1.224,00` no município), não aproveitada nem comentada. |
| Entorno Moradores | `V05230`–`V05234` | Moradores em DPPO em setores de Entorno: `V05230` (sem árvores, `974.038`), `V05231`–`V05233` (1–2, 3–4, 5+ árvores; declarados = `2.419.298`), `V05234` (`SALTADO`, `2.302`); soma = `V05200` (`2.421.600`, dif. 0) | `moradores_sem_arvore` e `pct_moradores_sem_arvore` (`V05230 / sum(V05230..V05233)`) | **Correto matematicamente** (`40,26%`), mas `GRADE_H3.md` chama `V05234` de `"não declarados"` em vez de **`SALTADO`** e omite que a soma setorial publicada (`974.038`) fica 47 moradores abaixo de `FACT-007` (`974.085`) devido aos 25 setores com `"X"` (A8). |

### Item 4 — Tratamento do `"X"` (sigilo) e impacto em 80+
- **A inferência de `{1, 2}` pessoas se sustenta?**
  - **Para `"X"` isolado: sim, empiricamente plausível.** Em `V01031`, `V01040`, `V01041` e `V00656`, o valor `0` é publicado (`20`, `11`, `31` e `196` setores), os valores `1` e `2` ocorrem **0 vezes**, o menor inteiro positivo publicado é exatamente **`3`** (`40`, `35`, `54` e `235` setores), e o quociente `ocultos / setores_X_isolado` fica sempre dentro do intervalo `[1, 2]`: `1,638` (`V01031`), `1,898` (`V01040`), `1,682` (`V01041`) e `1,527` (`V00656`).
  - **Para os 26 setores inteiramente ocultos (`V01006 = X`): NÃO.** Esses 26 setores somam `184` pessoas (`V0001` de `1` a `17` pessoas) e têm todas as variáveis demográficas ocultadas por regra de sigilo setorial (poucos domicílios). Neles, a contagem real de `80+` ou `0–4` pode ser **`0`** (caso muito provável em setores de 1–5 pessoas) ou eventualmente `>= 3`.
  - **Achado colateral nos brutos do IBGE:** Os arquivos `Agregados_por_bairros_*` do IBGE somam apenas os setores publicados sem `"X"` (ex.: `bairro_alfabetizacao` soma exatamente `53.912`, igual aos setores não-X, e `V00655+V00656` diverge de `V01041` em até `41` pessoas por bairro), não servindo para recuperar os valores ocultos por bairro.
- **Efeitos concretos da calibração uniforme (`calibrar()`), especialmente em `80+` (Achado A1):**
  1. Como `V00656` imputa `771 / 531 = 1,452` e `V01041` imputa `180 / 133 = 1,353`, em **55 dos 58 setores** onde ambos `70+` e `80+` são `"X"`, o algoritmo produz **`V00656_cal (80+) > V01041_cal (70+)`** (implicando contagem negativa de `70–79` anos!). Isso propaga-se para **10 hexágonos** em `exposicao_h3_r9.parquet` (todos com `domicilios_ocupados < 10`, mas ainda assim fisicamente impossível).
  2. Em **8 setores** (dos 26 inteiramente ocultos), a soma calibrada `V01040 + V01041 + V01031` **ultrapassa a população total `V0001`** do setor (na tabela final por hexágono esse excesso é diluído por setores vizinhos: `0` hexágonos com `idosos_60 + criancas_0_4 > pop_dasimetrica + 0,001`).
  3. **Sensibilidade em `80+`:** Embora os 771 ocultos sejam apenas `1,41%` do total municipal (`54.683`), localmente o efeito é sensível: comparando a calibração uniforme contra `X = 0`, a diferença máxima num hexágono chega a **`8,96` pessoas** e **45 hexágonos** (dentre os com `idosos_80 >= 5`) mudam em **mais de 20%**. Comparando contra imputação proporcional à população `70+` (restrita a setores com `70+ > 0`), realocam-se `156,6` pessoas com diferença máxima de **`4,98` pessoas** num hexágono. Além disso, **270 hexágonos** habitados têm `cobertura_idosos_80 < 0,80` (`39` com `0,0`).

### Item 5 — Teste cego, 24,7%, 7,3%, 31,1%, 6,8% e critérios da piloto
- **Recálculo independente:**
  - Divergência entre métodos (distância de variação total `sum(|a-b|)/2 / P`): `pop_rateio_bairro` vs `pop_dasimetrica` = **`599.878,84` pessoas (`24,70%`)**; `pop_rateio_area` vs `pop_dasimetrica` = **`176.425,11` pessoas (`7,26%` ≈ `7,3%`)**.
  - Teste cego (reconstruindo setores a partir de bairros): cidade `erro_area = 31,13%` (`31,1%`), `erro_endereco = 6,79%` (`6,8%`, razão `0,2181`); cidade via H3 res 8 `25,00%` vs `6,44%`; SER 7 bairro→setor `44,02%` (`44,0%`) vs `8,99%` (`9,0%`). Confirmado também que a SER 7 tem `84,57%` da área e `37,05%` da população em setores maiores que um hexágono médio (`125.797 m²`), ambas as maiores parcelas entre as 12 SERs.
- **"Pessoas no lugar errado" descreve bem uma diferença entre métodos? NÃO (Achado A4):**
  - No teste cego (`31,1%` e `6,8%`), compara-se contra o `V0001` real de cada setor, onde "setor errado" é aceitável (com a ressalva de que CNEFE e Censo não são independentes).
  - Nos `24,7%` e `7,3%`, **não existe população observada por hexágono**: o número mede apenas **divergência entre dois métodos**. Chamar isso de `"no lugar errado, em relação ao nosso método"` no resumo do Report #004 (linha 19) e usar a chave `"pessoas_no_lugar_errado"` em `validacao_cidade.json` atribui status de verdade de terreno ao modelo dasimétrico. A formulação correta já aparece em `S3A.md` (`NOVO-S3A-05`: `"População deslocada em relação ao dasimétrico — Diferença entre métodos, não erro contra verdade conhecida"`).
- **Os critérios foram fixados antes da piloto? O que não é verificável?**
  - **Não é verificável.** Não existe commit git prévio nem registro externo datado dos limiares antes da execução. O próprio worker declara que já conhecia `r = 0,97` na cidade antes de escolher `r_min = 0,95`. Ademais, a verificação de timestamps em disco mostra que `estimar.py` foi modificado em `29/12/2026 16:00:53` (criado às `15:57:48`), **depois** da gravação de `piloto_ser7.json` (`15:58:02`), sem reexecução da piloto após a última edição (embora nossa reprodução externa confirme que o código final produz exatamente o mesmo `piloto_ser7.json`).
  - **Limites não verificáveis:** (i) erro real intra-setorial / por hexágono; (ii) caráter cego/prévio dos limiares `0,70`, `0,01` e `0,05`; (iii) erro contra fonte independente de endereços (CNEFE e Censo são a mesma operação IBGE 2022; o erro de `6,8%` no teste cego reflete essencialmente variação de moradores/domicílio entre setores do mesmo bairro e pontos que cruzam bordas de setor).

### Item 6 — Achado principal (idosos e baixa renda não coincidem)
- **Recálculo direto nos setores originais (sem rateio) e robustez a outras faixas de renda:**

| Especificação (direto nos setores originais, sem rateio) | Menor faixa (`60+` / `0–4` / `Sem árvore`) | Maior faixa (`60+` / `0–4` / `Sem árvore`) | Direção preservada? |
| :--- | :---: | :---: | :---: |
| **Quintis de população — `V06004` (calibrado)** | **9,84% / 7,36% / 54,84%** | **20,94% / 4,44% / 23,26%** | **Sim** (hexágonos: `9,86%→21,14%`, `7,23%→4,44%`, `50,59%→25,77%`) |
| **Quintis de população — `V06004` (sem imputação de `"X"`)** | 9,76% / 7,36% / 54,84% | 20,93% / 4,44% / 23,26% | **Sim** |
| **Decis de população (10 faixas — `V06004`)** | 9,17% / 7,72% / 56,10% | 22,72% / 4,36% / 18,32% | **Sim** (monotônico em todos os 10 decis) |
| **Quartis de população (4 faixas — `V06004`)** | 10,05% / 7,25% / 53,83% | 20,53% / 4,46% / 25,51% | **Sim** |
| **Tercis de população (3 faixas — `V06004`)** | 10,59% / 7,02% / 51,81% | 19,83% / 4,54% / 28,34% | **Sim** |
| **Faixas fixas de Salário Mínimo 2022 (`SM = R$ 1.212`)** | `<=1 SM`: 9,41% / 7,64% / 56,42% | `>5 SM`: 22,45% / 4,37% / 18,73% | **Sim** (monotônico nas 6 faixas) |
| **Quintis por contagem igual de setores (não ponderados)** | 9,64% / 7,49% / 55,06% | 20,70% / 4,46% / 24,42% | **Sim** |
| **Quintis usando MEDIANA do setor (`V06006`)** | 11,27% / 6,80% / 50,07% | 20,67% / 4,46% / 23,24% | **Sim** (com empilhamento em R$ 1.212 nos quintis 1–3) |

- **Números absolutos: há muitos idosos pobres? SIM!**
  - Nas **2 menores faixas de renda** (40% mais pobres): **`108.503` idosos 60+** nos hexágonos (**`29,7%`** de todos os idosos de Fortaleza; `106.625` nos setores) e **`13.607` idosos 80+**.
  - Nas **3 menores faixas** (60% mais pobres, até `R$ 2.211`): **`180.318` idosos 60+ (`49,3%`)**.
  - Nos setores com renda média do responsável **`<= 2 SM` (`<= R$ 2.424`)**: **`203.075` idosos 60+ (`55,5%` — mais da metade dos idosos da cidade!)** e **`27.562` idosos 80+ (`50,4%`)**.
  - **Sobreposição crítica (baixa renda + ausência de árvore):** **`50.639` idosos 60+** nos hexágonos (**`54.671`** nos setores) vivem simultaneamente nas 2 menores faixas de renda **E** em áreas com `>= 50%` dos moradores em quadra sem árvore.
- **O texto pode levar o leitor a concluir que idoso pobre não é prioridade? (Achado A5):**
  - Na seção `Renda, idade e árvores`, o Report #004 acerta ao registrar *"Há mais idosos onde a renda é maior, mas isso não os torna menos vulneráveis. Cerca de 108 mil idosos vivem nas duas faixas de menor renda."*
  - **Porém**, no item 2 do **"Em resumo"** (primeira tela do documento), o texto afirma apenas *"Em geral, não. Onde a renda é mais alta, 21,1%... Onde é mais baixa, 9,9%..."*, sem trazer nenhum número absoluto. Um gestor que leia apenas o resumo (ou apenas a tabela de quintis, que omite a coluna de contagem absoluta de idosos) pode subestimar fortemente a prioridade de idosos em áreas de baixa renda.

### Item 7 — `NV_GEO_COORD`: justificativa documental e sensibilidade
- **Dicionário oficial (`Dicionario_Coordenadas_Censo2022.xls`, `COD_ESPECIE = 1`, total = `1.034.146`):**
  - `1` (coordenada original do Censo 2022): **`894.691`** (`86,52%`; `190` caem fora de todo setor)
  - `2` (coordenada modificada — apartamentos em um mesmo número no logradouro): **`124.398`** (`12,03%`)
  - `3` (coordenada estimada — originalmente sem coordenada ou inválida): **`11.641`** (`1,13%`)
  - `4` (face de quadra): **`3.372`** (`0,33%`)
  - `5` (localidade): **`0`**
  - `6` (setor censitário): **`44`** (`0,004%`)
- **Sensibilidade recalculada (comparação contra base `NV 1..3`):**

| Filtro `NV_GEO_COORD` | Endereços no setor | Setores hab. sem end. (pop.) | `r` vs `V0003` | Div. setor a setor | Teste cego bairro→setor | Realocados vs `1..3` (hab. / %) | Máx. dif. hexágono | Realocados em Aldeota / Meireles / Cocó |
| :--- | ---: | :---: | ---: | ---: | ---: | ---: | ---: | :---: |
| **`1` apenas** | 894.501 | 14 (4.528) | 0,8444 | 9,05% | 9,95% | 56.148 (2,31%) | 1.305,7 | 1.877 / 1.815 / 1.212 |
| **`1 a 2`** | 1.018.899 | 9 (2.263) | 0,9659 | 4,72% | 6,92% | 4.800 (0,20%) | 227,7 | 302 / 554 / 258 |
| **`1 a 3` (base S3-A)** | **1.030.540** | **9 (2.263)** | **0,9692** | **4,52%** | **6,79%** | **0 (0,00%)** | **0,0** | **0 / 0 / 0** |
| **`1 a 4`** | 1.033.912 | 9 (2.263) | 0,9705 | 4,46% | 6,72% | 1.705 (0,07%) | 179,5 | 15 / 74 / 157 |
| **`1 a 6` (todos)** | 1.033.956 | 8 (2.186) | 0,9706 | 4,46% | 6,72% | 1.778 (0,07%) | 179,5 | 15 / 74 / 157 |

- **Diagnóstico:** A escolha `1 a 3` é tecnicamente muito bem justificada pela documentação do IBGE e pela sensibilidade. Usar só `1` elimina `124.398` apartamentos, degrada `r` de `0,969` para `0,844` e distorce bairros verticalizados; incluir `4` e `6` tem impacto desprezível (`0,07%`) e introduz coordenadas de menor granularidade (face de quadra/centroide de setor). Diagnóstico extra sobre os 9 setores habitados sem endereço (`2.263` hab.): 6 são setores minúsculos de condomínios/edifícios (`1.335` a `19.301 m²`) cujos pontos CNEFE (`112` a `283` por setor) ficaram 10–30 m fora da borda do polígono; 1 é um domicílio coletivo (`Messejana`, `CD_TIPO=7`, `15` hab.); 1 tem apenas 23 pontos `NV=6` (`Vila Velha`, `77` hab.); e 1 tem 2 habitantes (`Conjunto Palmeiras`).

### Item 8 — Privacidade e pequenas contagens
- **Contagens verificadas em `exposicao_h3_r9.parquet` (`2.661` hexágonos):**
  - **`555` hexágonos** têm `domicilios_ocupados < 10` (somando `1.560,71` moradores estimados):
    - **`417`** têm `domicilios_ocupados == 0` (população `0`).
    - **`138`** têm `0 < domicilios_ocupados < 10` (**`91`** têm `< 5` domicílios ocupados).
  - Na coluna observada `enderecos_residenciais`: **`99` hexágonos** têm entre `1` e `9` endereços particulares, sendo **`26` hexágonos com exatamente `1` único endereço residencial**.
- **Falha no mascaramento atual (Achado A2):**
  - Embora `exposicao_h3_r9` não contenha PII (sem logradouro, número, CPF ou coordenada individual) e herde o sigilo setorial do IBGE, a coluna `amostra_pequena` oculta (`NaN`) apenas `pct_*` e `renda_resp_media` nos `138` hexágonos habitados com `< 10` domicílios, **mantendo publicadas com 4 casas decimais todas as contagens absolutas** (`pop_dasimetrica`, `idosos_60`, `idosos_80`, `criancas_0_4`, `moradores_sem_arvore`, `domicilios_sem_agua_encanada_dentro`, além de `enderecos_residenciais` observado).
  - Consequência imediata: em **100% dos 138 hexágonos** "mascarados", basta dividir `idosos_60 / pop_dasimetrica * 100`, `idosos_80 / pop_dasimetrica * 100` ou `criancas_0_4 / pop_dasimetrica * 100` para **reconstruir exatamente os percentuais ocultados**!
  - Mesmo entre os hexágonos com `domicilios_ocupados >= 10`, há exposição de subgrupos muito pequenos (`260` hexágonos com `0 < idosos_80 < 3`; `46` com `0 < criancas_0_4 < 3`; `1.147` com `0 < domicilios_sem_agua_encanada_dentro < 3`).
- **Regra proposta para publicação e MCP:**
  1. **Separar tabela interna (conservação de totais) e visão pública/MCP.**
  2. **Na visão pública/MCP:** (a) para qualquer hexágono com `0 < domicilios_ocupados < 10` **ou** `0 < enderecos_residenciais < 10`, suprimir (`NULL` / `"< 10"`) **tanto taxas/renda quanto contagens absolutas** (incluindo `enderecos_residenciais` e `pop_dasimetrica`), redirecionando consultas sobre essas células para o hexágono pai `h3_r8` (que agrega até atingir `>= 10` domicílios); (b) aplicar supressão secundária se forem exibidos subtotais exatos por bairro/SER que permitam recuperar células suprimidas por subtração; (c) em células com `>= 10` domicílios, marcar contagens de subgrupos `< 5` (`idosos_80`, `criancas_0_4`, `domicilios_sem_agua_encanada_dentro`) como `"< 5"` e publicar contagens arredondadas a inteiros (ou múltiplos de 5) em vez de 4 casas decimais.

### Item 9 — Erros plantados (4 reproduzidos + 4 novos da auditoria)
Executado em cópias temporárias fora do repositório contra `scripts/sprint3/a_grade/testar.py` (`item9_mutations.py`):

| Caso | Origem | Mutação Aplicada | Detectado por `testar.py`? | Resultado / Testes que Falharam |
| :--- | :--- | :--- | :---: | :--- |
| **R1** | Reproduzido | Troca `idosos_60` ↔ `criancas_0_4` | **Sim** | `3 failed`: `test_coerencia_entre_colunas`, `test_conserva_total_publicado[idosos_60/criancas_0_4]` |
| **R2** | Reproduzido | `renda_resp_media * 100` (centavos) | **Sim** | `1 failed`: `test_indicadores_batem_com_o_municipio` |
| **R3** | Reproduzido | `"X"` como zero em `idosos_80` (`* 53912/54683`) | **Sim** | `1 failed`: `test_conserva_total_publicado[idosos_80]` |
| **R4** | Reproduzido | Sentido invertido em `pct_moradores_sem_arvore` (`100 - x`) | **Sim** | `1 failed`: `test_indicadores_batem_com_o_municipio` |
| **N1** | **Novo (Auditoria)** | **Inversão espacial completa de `renda_resp_media`** (hexágonos pobres recebem renda dos ricos e vice-versa, preservando média municipal ponderada) | **NÃO** | **`21 passed`** — reverte a tese central do Report #004 sem disparar nenhum teste! |
| **N2** | **Novo (Auditoria)** | Inverte `pct_agua_rede_geral` (`100 - x`), zera `domicilios_sem_agua_encanada_dentro` em toda a cidade e sobrescreve `pct_idosos_80` com `pct_criancas_0_4` | **NÃO** | **`21 passed`** — três colunas de vulnerabilidade completamente corrompidas sem detecção! |
| **N3** | **Novo (Auditoria)** | Zera `area_municipio_m2` apenas em `grade_h3_r9.csv` (mantendo `.parquet` intacto) | **NÃO** | **`21 passed`** — não há teste de paridade CSV/Parquet para `grade_h3_r*`. |
| **N4** | **Novo (Auditoria)** | Zera `cobertura_renda` e `cobertura_arvore` e fixa `pop_sens_max = 999999` em toda a tabela | **NÃO** | **`21 passed`** — colunas de cobertura e limites superiores de sensibilidade não têm asserção de plausibilidade/recálculo. |

### Item 10 — Afirmações do Report #004, linguagem estigmatizante e manifesto
- **Afirmações vs dados:** Todos os números principais conferem com os arquivos (incluindo `20,8%`, `69,5 km²`, `5,6%` e `21%` de amplitude relativa de sensibilidade, `12,8 p.p.`, `2,4 p.p.`, `26%`, `cerca de 95 mil` idosos em `>= 50%` sem árvore, `3.085,40` vs `3.084,07`). As extrapolações ou imprecisões encontradas estão catalogadas nos achados **A4**, **A5**, **A6** e **A8**.
- **Linguagem estigmatizante:** **Não identificada.** Os três documentos mantêm tom técnico, rejeitam explicitamente rankings de "piores lugares" (`GRADE_H3.md`, Limite 7), evitam índice composto opaco e alertam contra falácia ecológica (`Report #004`, linha 78).
- **Auditoria do manifesto (`manifesto_coleta.json` — `item10_manifesto_net.json`):**
  - **22/22 URLs** verificadas ao vivo (requisições sequenciais, `>= 1,15 s`/host, User-Agent genérico): todas retornaram **HTTP 200**.
  - **22/22 `SHA-256` locais** (20 brutos + 2 extratos) conferem **100%** com o manifesto.
  - **22/22 `bytes`** remotos (`Content-Length` / resposta GET) e **19/19 `Last-Modified`** do FTP/GeoFTP conferem **100%**; os **3 JSONs do SIDRA** tiveram `SHA-256` remoto idêntico ao arquivo local.
  - **11/11 `SHA-256`** citados em `reports/facts/propostas/S3A.md` existem exatamente em `manifesto_coleta.json`.
  - **Termos de uso do IBGE:** confirmado ao vivo **HTTP 403** em `www.ibge.gov.br/termo-de-uso.html`, `www.ibge.gov.br/acesso-informacao/termos-de-uso.html` e `servicodados.ibge.gov.br/`, validando o status `PENDENTE_VERIFICACAO` de licença.
  - **Limite registrado (A7):** para `setor_domicilio2` (83,97 MB) e `setor_alfabetizacao` (142,13 MB), `bruto_guardado: false`; assim, o `SHA-256` do ZIP completo não pôde ser re-hasheado localmente (confirmaram-se URL, HTTP 200, `Content-Length`, `Last-Modified` e o `extrato_sha256` local). As datas de coleta (`2026-12-29T18:53:11Z` a `18:56:28Z`) são coerentes com a data corrente do ambiente (`2026-12-29`).

---

## 3. Catálogo de Achados

### Achados Relevantes (6)

#### [A1] Incoerência hierárquica da calibração do sigilo `"X"` (`80+ > 70+` e mistura de 26 setores inteiros)
- **Gravidade:** `relevante`
- **Local:** `scripts/sprint3/a_grade/estimar.py` (`calibrar()`, linhas 53–71), `data/sprint3/a_grade/exposicao_h3_r9.parquet`, `docs/data/GRADE_H3.md` (linha 82).
- **Evidência:** A distribuição uniforme por faixa atribui `1,452` pessoas em `V00656` (80+) e `1,353` em `V01041` (70+) indistintamente aos `505` setores com `"X"` isolado e aos `26` setores inteiros ocultos (`V01006 = X`), gerando **`V00656_cal > V01041_cal` em 55 setores e 10 hexágonos** e `V01040+V01041+V01031 > V0001` em **8 setores**. Além disso, altera `idosos_80` em `> 20%` em 45 hexágonos (vs `X = 0`) e em até `4,98` pessoas vs imputação proporcional a `70+`.
- **Correção pedida:** Separar os 26 setores inteiros ocultos (rateio proporcional à população do setor `V0001` pela estrutura etária municipal/bairral) dos `"X"` isolados (limitados a `[1, 2]`), e calibrar hierarquicamente garantindo `0 <= V00656 <= V01041` e `V01040 + V01041 + V01031 <= V0001` em 100% dos setores e hexágonos.

#### [A2] Máscara de `amostra_pequena` contornável e exposição de contagens pequenas em 138 hexágonos habitados
- **Gravidade:** `relevante` *(condicionante obrigatório antes de publicação pública ou exposição via MCP)*
- **Local:** `scripts/sprint3/a_grade/estimar.py` (linhas 269–280), `data/sprint3/a_grade/exposicao_h3_r9.{parquet,csv}`, `docs/data/GRADE_H3.md` (linhas 43–57).
- **Evidência:** Dos `555` hexágonos com `domicilios_ocupados < 10`, `138` são habitados (`91` com `< 5` domicílios; `26` com apenas `1` endereço observado em `enderecos_residenciais`). Embora `pct_*` e `renda_resp_media` fiquem `NaN`, os numeradores (`idosos_60`, `idosos_80`, `criancas_0_4`, `moradores_sem_arvore`) e o denominador (`pop_dasimetrica`) permanecem expostos com 4 casas decimais, permitindo reconstruir `pct_idosos_60`, `pct_idosos_80` e `pct_criancas_0_4` com exatidão em 100% desses 138 hexágonos.
- **Correção pedida:** Adotar a regra de duas camadas descrita no Item 8: manter a tabela interna para fechamento de somas e criar visão pública/MCP suprimindo também contagens absolutas (ou agregando ao pai `h3_r8`) quando `0 < domicilios_ocupados < 10` ou `0 < enderecos_residenciais < 10`, além de marcar subgrupos `< 5` e arredondar contagens publicadas a inteiros.

#### [A3] Lacunas de cobertura em `testar.py` (4 mutações adversariais novas não detectadas)
- **Gravidade:** `relevante`
- **Local:** `scripts/sprint3/a_grade/testar.py`.
- **Evidência:** As mutações **N1–N4** (Item 9) passaram `21 passed` sem qualquer alerta — destacando-se **N1** (inversão espacial total de `renda_resp_media` preservando a média municipal) e **N2** (inversão de `pct_agua_rede_geral`, zeramento de `domicilios_sem_agua_encanada_dentro` e troca de `pct_idosos_80` por `pct_criancas_0_4`).
- **Correção pedida:** Ampliar `test_recalculo_independente` para conferir também `renda_resp_media`, `idosos_60`, `idosos_80`, `criancas_0_4`, `pct_agua_rede_geral`, `domicilios_sem_agua_encanada_dentro` e `cobertura_*`; validar `pct_idosos_80 == idosos_80 / pop_dasimetrica * 100` e plausibilidade de `pop_sens_max`; e adicionar teste de paridade `.csv` vs `.parquet` para `grade_h3_r8`, `grade_h3_r9` e `grade_h3_r10`.

#### [A4] Expressão `"pessoas no lugar errado"` para divergência entre métodos e alegação não verificável de pré-registro da piloto
- **Gravidade:** `relevante`
- **Local:** `reports/004-grade-e-exposicao.md` (linhas 19 e 44), `data/sprint3/a_grade/validacao_cidade.json` (`distorcao_populacao.*.pessoas_no_lugar_errado`), `scripts/sprint3/a_grade/estimar.py` (linha 197).
- **Evidência:** (i) `24,7%` e `7,3%` medem diferença entre modelos sem verdade de terreno por hexágono; (ii) a afirmação *"escritos no código antes da primeira execução"* não é verificável sem commit prévio, houve vazamento admitido (`r = 0,97`) e `estimar.py` foi editado (`16:00:53`) após a gravação de `piloto_ser7.json` (`15:58:02`).
- **Correção pedida:** Substituir `"no lugar errado"` por `"alocadas em hexágonos diferentes (divergência entre métodos)"` no resumo do Report #004 e renomear a chave JSON para `pessoas_realocadas_vs_dasimetrico`; reformular a frase da piloto para registrar que os critérios estão codificados no script, mas **não contam com pré-registro independente versionado antes da inspeção exploratória** (e reexecutar `--piloto` após qualquer alteração em `estimar.py`).

#### [A5] Omissão dos grandes volumes absolutos de idosos de baixa renda no "Em resumo" do Report #004
- **Gravidade:** `relevante`
- **Local:** `reports/004-grade-e-exposicao.md` (linhas 10–11 e tabela das linhas 66–74).
- **Evidência:** Em termos absolutos, há **`108.503` idosos 60+** (`29,7%` do total) nas 2 menores faixas de renda, **`203.075` (`55,5%`)** nos setores com renda média `<= 2 SM`, e **`50.639`** simultaneamente nas 2 menores faixas e em hexágonos com `>= 50%` sem árvore. O item 2 do "Em resumo" e a tabela principal exibem apenas percentuais, podendo levar leitor apressado a despriorizar idosos de baixa renda.
- **Correção pedida:** Incluir já no item 2 do "Em resumo" os volumes absolutos (ao menos os ~108,5 mil idosos nas 2 menores faixas e os ~51 mil em áreas de menor renda e sem árvore) e adicionar coluna `Idosos 60+` (absoluto) na tabela de faixas de renda.

#### [A6] Ponderação de `V06004` por `V06001` e ausência de referência à mediana (`V06006`)
- **Gravidade:** `relevante`
- **Local:** `scripts/sprint3/a_grade/estimar.py` (linha 260), `docs/data/GRADE_H3.md` (linha 53), `reports/004-grade-e-exposicao.md` (linhas 64–78).
- **Evidência:** No dicionário oficial do IBGE, `V06004` restringe-se aos responsáveis **com rendimentos**, enquanto `V06001` (`860.090`, igual a `V00001`) conta **todos** os responsáveis em DPPO (com e sem rendimento). Além disso, o mesmo bruto do IBGE contém `V06006` (mediana municipal `R$ 1.224,00` vs média `R$ 3.084,07`), que explicita a forte assimetria da distribuição de renda em Fortaleza.
- **Correção pedida:** Documentar explicitamente em `GRADE_H3.md` que `V06001` inclui responsáveis sem rendimento (aproximação imposta pela ausência do número de responsáveis com rendimento por setor no IBGE) e citar a mediana municipal (`V06006 = R$ 1.224,00`) como contexto no Report #004.

### Achados Menores (3)

#### [A7] Dependência fora do git para `NOVO-S3A-02` e ausência local dos 2 ZIPs > 50 MB
- **Gravidade:** `menor`
- **Local:** `scripts/sprint3/a_grade/grade.py` (linha 28), `data/sprint3/a_grade/manifesto_coleta.json` (`setor_domicilio2`, `setor_alfabetizacao`).
- **Evidência:** Sem `data/sprint1/recalc/fortaleza_areas_urbanizadas_2022.geojson` (ignorado no git), `grade_resumo.json` perde a validação da área urbanizada; para os 2 ZIPs > 50 MB (`bruto_guardado: false`), o SHA-256 do ZIP original não é verificável localmente sem redownload (confirmados apenas metadados HTTP `HEAD` e `extrato_sha256`).
- **Correção pedida:** Registrar no manifesto da S3-A o caminho/hash esperado do recorte urbanizado da Sprint 1 (ou apontar o comando exato de geração) e explicitar em `S3A.md` quais SHA-256 referem-se ao ZIP remoto não arquivado vs extrato local.

#### [A8] Imprecisões terminológicas menores em universos de água, entorno e citações de SHA-256 em `S3A.md`
- **Gravidade:** `menor`
- **Local:** `docs/data/GRADE_H3.md` (linhas 48, 54–55), `reports/004-grade-e-exposicao.md` (linhas 61, 84, 96), `reports/facts/propostas/S3A.md` (`NOVO-S3A-03`, `07`, `11`).
- **Evidência:** (i) Água (`V00199`/`V00111`) refere-se a **DPPO publicados** (`V00001 = 860.090`), não a todos os domicílios (`V0007 = 860.747`, que inclui DPIO); (ii) `V05234` é `SALTADO` no dicionário do IBGE, não `"não declarados"`, e a soma setorial publicada (`974.038`) difere em 47 moradores de `FACT-007` (`974.085`) por sigilo setorial; (iii) `NOVO-S3A-03`, `07` e `11` citam apenas 1 SHA-256 quando o número cruza 2 ou mais brutos (ex.: `NOVO-S3A-11` usa `V00001` de `setor_domicilio1` e `V00199` de `setor_domicilio2`); (iv) no Parquet arredondado a 4 casas, a soma de `pop_dasimetrica` é `2.428.707,9952` (`-0,0048`), não exatamente `0,0000`.
- **Correção pedida:** Ajustar redação de universos/termos em `GRADE_H3.md`, `Report #004` e `S3A.md` e completar a lista de SHA-256 nos fatos compostos.

#### [A9] Justificativa sucinta de `NV_GEO_COORD = 3` e documento metodológico do CNEFE não arquivado
- **Gravidade:** `menor`
- **Local:** `docs/data/GRADE_H3.md` (linha 68), `data/sprint3/a_grade/manifesto_coleta.json`.
- **Evidência:** A tabela de escolhas em `GRADE_H3.md` justifica `NV = 2` (apartamentos), mas não explica `NV = 3` (`11.641` endereços com coordenada estimada); e o dicionário `.xls` remete os critérios de `NV = 2` e `3` ao documento metodológico do CNEFE, não listado no manifesto.
- **Correção pedida:** Acrescentar uma frase justificando a inclusão do nível `3` (e o teste de sensibilidade `1–2` vs `1–3` = `0,20%`) em `GRADE_H3.md`.

---

## 4. Status Sugerido para os Fatos `NOVO` (`reports/facts/propostas/S3A.md`)

*(Legenda do `FACTS_LOG.md`: Auditoria = `AUDITADO` | `PENDENTE_VERIFICACAO` | `CONTESTADO` | `OBSOLETO`; Jurídico = `PENDENTE_REVISAO` | `NAO_APLICAVEL` — nenhum fato sai como `LIBERADO` sem o Legal Gate, e os termos de uso do IBGE seguem `PENDENTE_VERIFICACAO` por HTTP 403).*

| ID Proposto | Status Auditoria Sugerido | Status Jurídico Sugerido | Ressalva / Ajuste Recomendado para Promoção ao `FACTS_LOG.md` |
| :--- | :---: | :---: | :--- |
| `NOVO-S3A-01` | **`AUDITADO`** | `PENDENTE_REVISAO` | Conferido ao vivo contra SIDRA 9514 (`365.976` 60+; `54.683` 80+; `138.704` 0–4). |
| `NOVO-S3A-02` | **`AUDITADO`** | `PENDENTE_REVISAO` | Conferido 100% com `FACT-004` e `312,3528 km²`; anotar que a conferência da área urbanizada depende de `fortaleza_areas_urbanizadas_2022.geojson` (Sprint 1, fora do git). |
| `NOVO-S3A-03` | **`AUDITADO`** | `PENDENTE_REVISAO` | Conferido (`1.034.146` nos dois; `124.398` `NV=2`); incluir também o SHA-256 de `setor_basico` (`ec046242...`) além de `coordenadas_enderecos`. |
| `NOVO-S3A-04` | **`AUDITADO`** | `NAO_APLICAVEL` | Conferido (`31,13%`/`6,79%` cidade; `44,02%`/`8,99%` SER 7); manter nota de não-independência CNEFE/Censo. |
| `NOVO-S3A-05` | **`AUDITADO`** | `NAO_APLICAVEL` | Conferido (`176.425` / `7,26%` e `599.879` / `24,70%`); redação de `S3A.md` está correta (alinhar `Report #004` e `validacao_cidade.json` a ela — A4). |
| `NOVO-S3A-06` | **`AUDITADO`** | `NAO_APLICAVEL` | Conferido (`562` hexágonos, `69,49 km²`, `22,25%` da área; faixa `69,4` a `73,0 km²`). |
| `NOVO-S3A-07` | **`AUDITADO`** | `NAO_APLICAVEL` | Conferido em hexágonos e setores sem rateio, robusto a 6 especificações alternativas; acrescentar nota com absolutos (`108,5 mil` nas 2 menores faixas; `203,1 mil` / `55,5%` em `<= 2 SM`) e aproximação `V06001` (A5, A6). |
| `NOVO-S3A-08` | **`AUDITADO`** | `PENDENTE_REVISAO` | Conferido (`50,59%` a `25,77%` em hexágonos; `54,84%` a `23,26%` em setores). |
| `NOVO-S3A-09` | **`AUDITADO`** | `NAO_APLICAVEL` | Conferido (`601` hexágonos, `cerca de 743 mil` moradores, `cerca de 95 mil` idosos 60+; sensibilidade 45%/55% exata). |
| `NOVO-S3A-10` | **`AUDITADO`** | `PENDENTE_REVISAO` | Conferido (`531` setores com `"X"` = `505` isolados + `26` inteiros ocultos; `771` pessoas = `1,41%`). Registrar `extrato_sha256` (`5a6b3389...`) junto ao SHA-256 do ZIP remoto não arquivado. |
| `NOVO-S3A-11` | **`AUDITADO`** | `PENDENTE_REVISAO` | Conferido (`849.455 / 860.090 = 98,76%`). Explicitar universo **DPPO em 4.280 setores publicados**, incluir SHA-256 de `setor_domicilio1` (`29db91e0...`) e `extrato_sha256` (`39123a7a...`). |

---

## 5. Rastreabilidade da Auditoria

- **Arquivo criado no repositório:** apenas [`reports/auditoria/AUDIT_S3A.md`](./AUDIT_S3A.md). Nenhum arquivo do trabalho auditado ou de outras frentes foi modificado; nenhum comando git destrutivo ou de escrita foi executado.
- **Scripts e saídas da auditoria (fora do repositório, em `audit_s3a/`):**
  - `scripts/inspect_dicts.py` → `outputs/dicionarios_inspecao.json`
  - `scripts/item1_repro.py` → `outputs/item1_repro.json` (reprodução completa em `repro_env/`)
  - `scripts/audit_items_2_to_8.py` → `outputs/audit_items_2_to_8.json`
  - `scripts/audit_extra_checks.py` e `scripts/check_nine.py` → `outputs/audit_extra_checks.json`
  - `scripts/item9_mutations.py` → `outputs/item9_mutations.json`
  - `scripts/item10_manifesto_net.py` → `outputs/item10_manifesto_net.json`

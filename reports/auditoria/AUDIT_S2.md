# Laudo de Auditoria de Dados — Sprint 2 (Espinha Dorsal Territorial)

> **Papel:** Equipe de Auditoria de Dados (independente)  
> **Data da auditoria:** 2026-12-29  
> **Objeto auditado:** [`reports/003-raio-x-mudancas-territoriais.md`](../003-raio-x-mudancas-territoriais.md), [`reports/facts/propostas/S2.md`](../facts/propostas/S2.md), [`docs/data/MDM_TERRITORIAL.md`](../../docs/data/MDM_TERRITORIAL.md), `scripts/sprint2/`, `data/sprint2/` (comparados com [`reports/facts/FACTS_LOG.md`](../facts/FACTS_LOG.md) e [`ref/Fortaleza em Dados via MCP.txt`](../../ref/Fortaleza%20em%20Dados%20via%20MCP.txt)).  
> **Veredito Geral:** **`REPROVADO`** *(3 achados bloqueantes objetivos e de correção direta; após correção, reexecutar Audit Gate antes de encaminhar ao Legal Gate e iniciar a Sprint 3).*

---

## 1. Resumo Executivo e Vereditos por Item

A construção territorial da Sprint 2 apresenta base técnica e pesquisa normativa de alto nível: a reconstrução externa reproduz **100% byte-a-byte** todos os 15 arquivos canônicos e `validacao.json`, todas as contagens (`121` bairros, `39` territórios, `12` SERs atuais, `7` regionais antigas, `4.408` setores), chaves, áreas e vínculos `121/121` foram confirmados independentemente nas fontes oficiais, não há dado pessoal (PII) e as 5 citações literais de atos normativos e do bloqueio do DOM conferem palavra por palavra.

Contudo, a auditoria independente identificou **3 defeitos bloqueantes** que impedem aprovação imediata sob o critério de *zero anacronismo*, integridade de linhagem e confiabilidade da suíte de testes:

1. **Anacronismo no SCD Type 2 (Item 6):** `ser_numero` (criado apenas em `2020-02-12` pelo Decreto 14.590/2020) é atribuído retroativamente a `2019-12-27` sob `LC-278-2019` em `dim_regional@v1` e nas 121 linhas de `rel_bairro_territorio_regional`; e o encerramento das 7 regionais em `2019-12-27` faz a consulta temporal padrão do MDM para 2020 retornar apenas as 12 SERs (ainda não implantadas), contrariando a condição suspensiva do Art. 15 da LC 278/2019, o Decreto 14.899/2020 e a orientação do próprio MDM.
2. **Quebra do hash de conteúdo `sha256_feicoes` (Item 7):** `build_territorio.py::sha_conteudo()` inclui o campo `feature["id"]` (FID efêmero gerado pelo GeoServer a cada chamada), falhando em **5 de 5** arquivos do Fortaleza em Mapas ao vivo e invalidando a detecção de mudança real declarada no manifesto e no MDM.
3. **Defeito metodológico em `xfail #1` e teste não-independente em `xfail #4` (Item 4):** `test_soma_dos_bairros_igual_area_oficial` compara área **UTM** (`312,213 km²`) contra área **geodésica** (`312,353 km²`), invertendo o sinal da divergência real (`+0,088 km²` → `-0,140 km²`) e violando a regra do próprio MDM; `test_ckan_confere_com_o_ato` apenas lê `validacao.json` em vez do KMZ bruto, violando a docstring da suíte; e os `xfail` `#2`, `#3` e `#4` não protegem contra regressões adicionais nas demais feições.

| Item | Escopo da Verificação | Veredito | Principais Achados |
| :---: | :--- | :---: | :--- |
| **1** | Reconstrução e testes em cópia externa + comparação com tabelas entregues | **`APROVADO`** | 100% idêntico byte-a-byte (10 CSVs, 5 GeoParquets, `validacao.json`); 29 passed, 4 xfailed. Achado menor A10.1 sobre sobrescrita de `coletado_em`. |
| **2** | Contagens, chaves, áreas (EPSG:31984 e geodésica), validade e topologia independentes | **`APROVADO_COM_RESSALVA`** | Contagens, chaves e topologia das camadas vigentes 100% confirmadas. Ressalva relevante A7: `7_REGIONAIS` excluída dos testes topológicos e omitida na tabela de validação do MDM. |
| **3** | Conferência dos 121 vínculos bairro → território → SER + independência das fontes | **`APROVADO_COM_RESSALVA`** | 121/121 conferem com scans originais da LC 278/2019 e Dec. 14.590/2020 e com `fm_bairros.geojson`. Ressalvas: erro de origem em `bairro_alias.csv` (A6) e não-independência das fontes não declarada (A9). |
| **4** | Análise dos 4 `xfail` (divergência real vs defeito de código/teste) | **`REPROVADO`** | As 4 divergências nas fontes são reais, mas `xfail #1` tem erro metodológico UTM vs geodésico (A3 — bloqueante) e `xfail #4` lê `validacao.json` em vez do bruto, além de risco de mascarar regressões (A4 — bloqueante/relevante). |
| **5** | Atos normativos no texto oficial e literalidade das citações | **`APROVADO_COM_RESSALVA`** | Todos os 8 atos verificados nas fontes primárias; 5 citações normativas/WAF são literais; Novo Itaperi documentado com evidência adicional do croqui de 2023. Ressalvas menores A10.3 e A10.4. |
| **6** | SCD Type 2 (atos de sustentação, nulos, sobreposições e anacronismo) | **`REPROVADO`** | Sem sobreposições/lacunas por chave natural e nulos explicados, mas há anacronismo de `ser_numero` em `2019-12-27` (A1 — bloqueante), contradição na consulta temporal de 2020 (A1/A5) e sobrecarga semântica de `normative_act_id` (A5). |
| **7** | Report #003, lastro numérico em `data/`, manifesto (SHA-256, datas, URLs) e PII | **`REPROVADO`** | Zero PII; URLs e hashes locais íntegros; mas `sha256_feicoes` está quebrado em 5/5 GeoJSONs (A2 — bloqueante), Report #003 atribui erroneamente `Conjunto Palmeiras` ao Centro (A8) e dois números derivados do CKAN não constam em `validacao.json` (A8). |

---

## 2. Registro Estruturado de Achados

### Achados Bloqueantes

#### [A1] Anacronismo no SCD Type 2 (`ser_numero` retroativo a `2019-12-27` e vigência de 2020 em `dim_regional`)
- **Gravidade:** `bloqueante`
- **Local:**
  - `data/sprint2/canonico/dim_regional.csv` (linhas `RA-I@v1` a `RA-XII@v1` e `SR-CENTRO@v1` a `SR-VI@v1`)
  - `data/sprint2/canonico/rel_bairro_territorio_regional.csv` (todas as 121 linhas)
  - `scripts/sprint2/build_territorio.py` (linhas 253, 270–285)
  - `docs/data/MDM_TERRITORIAL.md` (linhas 60–75)
- **Evidência:**
  1. No texto oficial da **LC 278/2019** (scan original SAPL, págs. 12–13 e 18–19), o Art. 92-E e o Anexo III criam exclusivamente 12 Regiões Administrativas identificadas por numerais romanos (`I` a `XII`), delegando a denominação a decreto futuro (`Art. 92-E, § 6º`). A numeração `SER 1` a `SER 12` (`ser_numero`) só foi instituída em **`2020-02-12`** pelo **Decreto 14.590/2020** (DOM 16.689, págs. 1–2). Apesar disso, `dim_regional.csv` preenche `ser_numero` (1–12) nas 12 linhas `@v1` (`valid_from = 2019-12-27`, `valid_to = 2020-02-12`, `normative_act_id = LC-278-2019`), e `rel_bairro_territorio_regional.csv` carrega `ser_numero` em todas as 121 linhas com `valid_from = 2019-12-27` e `normative_act_id = LC-278-2019`.
  2. O **Art. 18 da LC 278/2019** ressalva expressamente a condição suspensiva do **Art. 15, parágrafo único** (*"os órgãos e unidades administrativas extintos na forma desta Lei Complementar continuarão funcionando mediante sua atual organização normativa e de fato"*), e o **Decreto 14.899/2020** (Art. 1º, II) confirma que em todo o ano de 2020 *"as sete Secretarias Regionais atuarão com todas suas atribuições anteriores"*, extinguindo sua direção superior apenas em `2021-01-01` (Art. 2º-B). Contudo, `dim_regional.csv` encerra `7_REGIONAIS` em `valid_to = 2019-12-27` e abre `12_REGIOES` na mesma data. Ao executar a consulta SQL recomendada em `MDM_TERRITORIAL.md` para `'2020-06-01'`, o resultado retorna **12 `Secretaria Executiva Regional 1..12`** (órgãos ainda não implantados) e **0 regionais antigas** — exatamente o oposto do que orienta o próprio MDM (*"Um registro administrativo de 2020 deve ser tratado como das 7 regionais"*). Ademais, `orgao_implantado_em = 2021-01-01` consta inclusive nas linhas `@v1` encerradas em `2020-02-12`.
- **Correção pedida:**
  1. Deixar `ser_numero` nulo nas versões `@v1` de `dim_regional` (`2019-12-27` a `2020-02-12`) e remover `ser_numero` de `rel_bairro_territorio_regional` (ou versionar essa relação em `2020-02-12` sob `DEC-14590-2020`, mantendo o vínculo territorial puro em `LC-278-2019`).
  2. Modelar explicitamente a dualidade **vigência territorial legal vs vigência operacional do órgão** em `dim_regional` (ex.: colunas dedicadas de vigência operacional ou duas consultas de referência no MDM que não retornem resultados incorretos para 2020), alinhando a convenção definitiva ao parecer do Legal Gate sobre o Art. 15 da LC 278/2019.

#### [A2] Defeito em `sha_conteudo()` quebra a verificação `sha256_feicoes` em 5 de 5 arquivos do Fortaleza em Mapas
- **Gravidade:** `bloqueante`
- **Local:**
  - `scripts/sprint2/build_territorio.py` (linhas 163–167)
  - `data/sprint2/manifesto_fontes.json` (campo `sha256_feicoes` dos 5 arquivos `fm_*.geojson`)
  - `docs/data/MDM_TERRITORIAL.md` (linha 117)
- **Evidência:** Em verificação sequencial ao vivo nos 5 endpoints do Fortaleza em Mapas (`id=21, 110, 17, 15, 12`), **100% das geometrias e propriedades** permanecem idênticas aos arquivos de `data/sprint2/raw/` (`stripped_hash_match = true` nos 5 arquivos). Entretanto, **100% dos valores de `feature["id"]`** mudam a cada requisição porque o GeoServer atribui FIDs efêmeros (ex.: `vw_Fortaleza_LimiteMunicipal.fid--3fb8e9b3_1a2c2d8ee5f_-210d` → `vw_Fortaleza_LimiteMunicipal.fid--3fb8e9b3_1a2c2e886cf_5464`). Como `sha_conteudo()` serializa cada objeto `f` completo (incluindo `f["id"]`), `sha256_feicoes` diverge em 5 de 5 arquivos a cada coleta, gerando falsos alertas `AVISO: o conteudo de fm_*.geojson mudou na fonte` no `--refresh` e invalidando a garantia de linhagem descrita no MDM.
- **Correção pedida:** Alterar `sha_conteudo()` para descartar `f["id"]` (hashear apenas `{"geometry": f["geometry"], "properties": f["properties"]}` ordenados de forma determinística), atualizar `sha256_feicoes` em `manifesto_fontes.json` e adicionar teste automatizado garantindo estabilidade do hash quando `timeStamp` e `feature["id"]` variam.

#### [A3] `xfail #1` (`test_soma_dos_bairros_igual_area_oficial`) mistura distorção UTM com divergência real de limites e `xfail #4` (`test_ckan_confere_com_o_ato`) não lê o arquivo bruto
- **Gravidade:** `bloqueante`
- **Local:**
  - `scripts/sprint2/test_territorio.py` (linhas 150–171)
  - `docs/data/MDM_TERRITORIAL.md` (linhas 86, 102)
- **Evidência:**
  1. **`xfail #1`:** `test_soma_dos_bairros_igual_area_oficial` compara `dim_bairro.to_crs(31984).area.sum() / 1e6` (`312,213 km²`, planar UTM) contra `AREA_IBGE_KM2` (`312,353 km²`, geodésica GRS80). A diferença testada (`-0,140 km²`) tem **sinal invertido** em relação à divergência real entre os limites oficiais IPECE (`312,441 km²` geodésico) e IBGE (`312,353 km²` geodésico), que é de **`+0,088 km²`**, porque a distorção do fator de escala UTM (`-0,228 km²`, `-0,073%`) domina a comparação. Mesmo a malha de setores do próprio IBGE (`312,124 km²` em UTM) falharia nesse teste. Isso contradiz a própria regra do `MDM_TERRITORIAL.md` (*"Compare áreas sempre no mesmo método"*).
  2. **`xfail #4`:** A docstring de `test_territorio.py` promete que *"Os testes leem os produtos gravados e recalculam as conferencias; nao importam o build"*, mas `test_ckan_confere_com_o_ato` não lê `raw/ckan_bairros_2025.kmz` — apenas lê `validacao/validacao.json` gravado pelo próprio `build_territorio.py`.
  3. **Mascaramento de regressões (`xfail #2`, `#3` e `#4`):** Como os três testes asseveram apenas ausência total de divergência (`all()`, `fora.empty`, `== []`) sob `xfail(strict=True)`, qualquer regressão futura que corrompa dezenas de bairros adicionais continuaria resultando em `XFAIL` verde.
- **Correção pedida:**
  1. Corrigir `test_soma_dos_bairros_igual_area_oficial` para comparar áreas no mesmo método (geodésica GRS80 dos bairros `312,441 km²` vs `312,353 km²`, ou UTM dos bairros `312,213 km²` vs UTM do limite IBGE `312,124 km²`).
  2. Reescrever `test_ckan_confere_com_o_ato` para ler diretamente `raw/ckan_bairros_2025.kmz` (`layer="NOMES"`).
  3. Acrescentar asserções positivas (fora de `xfail`) travando o conjunto exato conhecido de divergências (ex.: os outros 119 nomes IBGE, os outros 120 bairros no CKAN e os outros 114 bairros < 5% nas regionais antigas) para que novas falhas quebrem a suíte.

---

### Achados Relevantes

#### [A4] Sobrecarga semântica de `normative_act_id` em `dim_regional` e `rel_bairro_regional_antiga`
- **Gravidade:** `relevante`
- **Local:** `data/sprint2/canonico/dim_regional.csv`, `data/sprint2/canonico/rel_bairro_regional_antiga.csv`, `scripts/sprint2/build_territorio.py` (linhas 272–277, 307–309), `scripts/sprint2/test_territorio.py` (linhas 75–83).
- **Evidência:** Nas linhas de `12_REGIOES`, `dim_bairro`, `dim_territorio` e `rel_bairro_territorio_regional`, `normative_act_id` identifica o **ato de abertura** (`valid_from`). Já em `7_REGIONAIS` (`dim_regional`) e `rel_bairro_regional_antiga`, a mesma coluna guarda o **ato de encerramento** (`LC-278-2019`, ligado a `valid_to = 2019-12-27`), porque `valid_from` é nulo. O teste `test_toda_vigencia_tem_ato_que_a_sustenta` só valida `valid_from == map(atos.vigencia)` quando `valid_from != ""` e não valida o vínculo explícito de `valid_to` ao ato encerrador.
- **Correção pedida:** Separar `opening_act_id` e `closing_act_id` (ou manter `normative_act_id` estritamente para abertura — nulo quando desconhecido — e adicionar `closing_act_id`), validando ambos em `test_territorio.py`.

#### [A5] Atribuição incorreta de origem em `bairro_alias.csv` para "Rachel de Queiroz"
- **Gravidade:** `relevante`
- **Local:** `data/sprint2/canonico/bairro_alias.csv` (linha 86), `scripts/sprint2/build_territorio.py` (linha 258).
- **Evidência:** A linha 86 registra `2304400077,rachel de queiroz,Rachel de Queiroz,camada oficial / Decreto 14.498/2019`. No texto oficial do **Decreto 14.498/2019** (Art. 2º, inciso XXXIX, decodificado do PDF do Acervo Digital), consta **`Dendê`**. O nome `Rachel de Queiroz` surgiu apenas em `2023-03-14` pelo **Decreto Legislativo 1.089/2023**. O erro decorre de `build_territorio.py` rotular todas as linhas de `dim_bairro` (inclusive `versao == 2`) como `"camada oficial / Decreto 14.498/2019"`.
- **Correção pedida:** Gerar o campo `origem` de `bairro_alias.csv` a partir do `normative_act_id` de cada versão de `dim_bairro` (`DEC-14498-2019` para `v1` e `DLEG-1089-2023` + camada oficial para `v2`).

#### [A6] Omissão de `7_REGIONAIS` nos testes topológicos e relato incompleto da topologia no MDM
- **Gravidade:** `relevante`
- **Local:** `scripts/sprint2/test_territorio.py` (linhas 129–136), `docs/data/MDM_TERRITORIAL.md` (linha 96).
- **Evidência:** `test_particao_sem_sobreposicao_nem_buraco` filtra `g[g.is_current]`, deixando `esquema == '7_REGIONAIS'` sem verificação topológica na suíte. O `MDM_TERRITORIAL.md` afirma *"Sobreposições e buracos: Nenhum em bairros, territórios, regiões e setores"*, sem informar que `regional_antiga` (em `validacao.json` e confirmado independentemente sobre `fm_ser_antigas.geojson`) possui **1 buraco microscópico** (`0,000137 m²`), **sobreposição microscópica** `SER III x SER V` (`0,001433 m²`) e **17.747,70 m²** de divergência contra o limite IPECE (`7.634,85 m²` fora e `10.112,85 m²` não cobertos).
- **Correção pedida:** Adicionar verificação topológica explícita de `7_REGIONAIS` em `test_territorio.py` (com tolerância documentada de contorno) e registrar a ressalva na tabela de validação do `MDM_TERRITORIAL.md`.

#### [A7] Erro factual no Report #003 atribuindo Conjunto Palmeiras ao polígono do Centro e falta de registro em `validacao.json` de dois números citados
- **Gravidade:** `relevante`
- **Local:** `reports/003-raio-x-mudancas-territoriais.md` (linhas 56–68, 79), `reports/facts/propostas/S2.md` (linha 20), `docs/data/MDM_TERRITORIAL.md` (linha 110).
- **Evidência:**
  1. No Report #003 (linha 56), o texto introduz a tabela dos 7 bairros afirmando: *"O polígono da regional do Centro avançava sobre bairros vizinhos que o mapa oficial atribui a outras regionais:"*, mas a tabela inclui **`Conjunto Palmeiras` (`SER VI`, `23% na SER V`)**, que não tem relação com a regional do Centro (fica no extremo sul da cidade). Adicionalmente, o próprio bairro **Centro** tem **4,85%** (`237.007 m²`) dentro da `SER II`, ficando apenas 0,15 p.p. abaixo do corte de 5% adotado.
  2. A área **`316,08 km²`** do arquivo das 7 regionais no CKAN (Report #003 linha 79 e MDM linha 110) e a afirmação *"O arquivo do CKAN dá os mesmos 7 bairros"* (`S2.md` linha 20) foram **confirmadas** pela auditoria sobre `raw/ckan_regionais_ate_2019-12-27.kml` (`316,081411 km²` em UTM; mesmos 7 bairros com >= 5%), mas **não estão materializadas em `data/sprint2/validacao/validacao.json`** nem em tabelas canônicas.
  3. Na seção "De onde veio cada região nova", o texto mistura contagens baseadas no **atributo** `Regional Antiga` com a frase seguinte sobre a SER VI (`119,7 km²`, 37%/25%/24%/14%), que usa **interseção geométrica de polígonos em UTM** (`correspondencia_regional_7_12.csv`), sem indicar a mudança de método/unidade (UTM vs geodésico).
- **Correção pedida:** Corrigir a frase introdutória da tabela no Report #003 (diferenciando o avanço da SERCEFOR sobre 6 bairros centrais e o corte SER V/SER VI em Conjunto Palmeiras), mencionar o caso limítrofe do Centro (4,85%), explicitar a base de cálculo (polígonos em UTM) na frase da SER VI e gravar em `validacao.json` a área total do CKAN (`316,08 km²`) e o resultado dos 7 bairros no CKAN.

---

### Achados Menores

#### [A8] Ausência de explicitação da não-independência das fontes no cruzamento 121/121
- **Gravidade:** `menor`
- **Local:** `docs/data/MDM_TERRITORIAL.md` (linha 97), `reports/facts/propostas/S2.md` (linha 12).
- **Evidência:** A concordância `121/121` entre o texto da LC 278/2019, `fm_bairros.geojson` (IPLANFOR) e o Censo 2022 (IBGE) é exata, mas **não são fontes independentes**: o IPLANFOR produziu a base do Decreto 14.498/2019 e implementou a LC 278/2019 no Fortaleza em Mapas (com `fm_territorios` e `fm_ser_atuais` sendo dissoluções geométricas exatas — `0,0 m²` de diferença — de `fm_bairros`), e o IBGE recebeu a base/legislação municipal para estruturar o Censo (finalidade declarada no Art. 1º, parágrafo único do Decreto 14.498/2019).
- **Correção pedida:** Explicitar no `MDM_TERRITORIAL.md` que o 121/121 valida fidelidade de transcrição e implementação dentro da mesma cadeia institucional, não triangulação independente.

#### [A9] Desvio não documentado na camada `POLIGONAIS` do CKAN `bairros_2025.kmz` e contradição interna em Sabiaguaba
- **Gravidade:** `menor`
- **Local:** `scripts/sprint2/build_territorio.py` (linha 329), `docs/data/MDM_TERRITORIAL.md` (linha 105).
- **Evidência:** O build lê apenas a camada `NOMES` do KMZ do CKAN, na qual Sabiaguaba é inclusive **internamente contraditória** (`novas_regionais = VII` e `territorios = 26`, sendo o Território 26 parte da RA-VIII/SER 6). Além disso, a camada `POLIGONAIS` (121 polígonos, não verificada pelo build) soma **`313,434 km²`** em UTM (+1,22 km² acima de `fm_bairros`, com `1,554 km²` fora e `0,333 km²` faltantes contra o limite IPECE), reforçando a decisão de usar Fortaleza em Mapas como fonte primária.
- **Correção pedida:** Registrar essa contradição interna de Sabiaguaba e a divergência geométrica da camada `POLIGONAIS` do CKAN em `MDM_TERRITORIAL.md` / `validacao.json`.

#### [A10] Detalhes menores de reprodutibilidade, grafias, URL principal e citação de referência
- **Gravidade:** `menor`
- **Local:**
  - **A10.1:** `scripts/sprint2/build_territorio.py` (linhas 197–210) — rodar o build sem `--refresh` em ambiente sem cache local de `ibge_setores_ce_2022.gpkg` rebaixa o arquivo (mesmo SHA-256) e sobrescreve `manifesto_fontes.json` com novo `coletado_em`, sujando o diretório de trabalho. *Correção:* só atualizar `coletado_em` no manifesto com `--refresh` ou quando o hash mudar.
  - **A10.2:** `data/sprint2/canonico/bairro_alias.csv` (linhas 4, 38, 60) — `agg(nome=("nome", "first"))` seleciona primeiro a grafia da LC 278/2019 (`Alvaro Weyne`, `Vicente Pinzon`, `Guajerú`) em vez da grafia oficial vigente (`Álvaro Weyne`, `Vicente Pinzón`, `Guajeru`). *Correção:* priorizar `dim_bairro` vigente antes de `LC-278-2019`.
  - **A10.3:** `reports/facts/propostas/S2.md` (linha 15) — a citação entre aspas do texto de referência (`"no final de 2020 (LC 278/2019 e Decreto 14.899/2020)"`) omite os dois `"nº"` do original em `ref/Fortaleza em Dados via MCP.txt` (`no final de 2020 (LC nº 278/2019 e Decreto nº 14.899/2020)`). *Correção:* restaurar os dois `"nº"` ou retirar as aspas.
  - **A10.4:** `data/sprint2/canonico/ato_normativo.csv` (linha 3, `LC-278-2019`) — a coluna `url` aponta para a impressão compilada hospedada na SEUMA (que já incorpora a LC 295/2020 e exibe cabeçalho *"Vigência a partir de 21 de Dezembro de 2020"*), enquanto a digitalização original da CMFor/SAPL (`lc_278-2019.pdf`, SHA-256 `96219dfb5d17...`) ficou na coluna `observacao`. *Correção:* usar a URL original do SAPL como `url` principal e citar a versão compilada na observação.

---

## 3. Detalhamento Técnico das 7 Verificações

### Item 1 — Reconstrução Externa e Comparação com Entregas (`APROVADO`)
- Copiados `scripts/sprint2/` e `data/sprint2/` para pasta temporária externa ao repositório (`audit_s2/repro`), removidas integralmente as pastas `canonico/` e `validacao/`, e executados `uv run build_territorio.py` (com `S2_CACHE_DIR` limpo, forçando download ao vivo de `CE_setores_CD2022.gpkg` no IBGE) e `uv run test_territorio.py`.
- **Resultado:** `build_territorio.py` concluiu com saída `0`; `test_territorio.py` concluiu com saída `0` (`29 passed, 4 xfailed in 1.29s`).
- **Comparação:** todos os **10 arquivos `.csv`**, todos os **5 arquivos `.parquet`** (inclusive bytes, colunas, atributos e geometrias com tolerância `0.0`) e **`validacao.json`** reproduziram **100% byte-a-byte** os arquivos entregues no repositório. `ibge_setores_ce_2022.gpkg` baixado ao vivo do IBGE apresentou exatamente `35.737.600 bytes` e SHA-256 `879ed9b7640906793c16ab1c02a24f5f24843f00b6330af9a7f882872d169aba`.

### Item 2 — Contagens, Chaves, Áreas e Topologia Independentes (`APROVADO_COM_RESSALVA`)
Calculados com código próprio diretamente sobre `data/sprint2/raw/` e `CE_setores_CD2022.gpkg`:

| Camada Bruta | Registros | Chaves Únicas | Inválidas (raw) | Área UTM EPSG:31984 (km²) | Área Geodésica GRS80 (km²) | Sobreposição (m²) | Buracos | Fora / Não coberto (m²) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `fm_bairros` | 121 | 121 | 0 | 312,212788 | 312,441202 | 0,000000 | 0 | 0,0 / 0,0 *(vs IPECE)* |
| `fm_territorios` | 39 | 39 | 0 | 312,212788 | 312,441202 | 0,000000 | 0 | 0,0 / 0,0 *(vs IPECE)* |
| `fm_ser_atuais` | 12 | 12 | 0 | 312,212788 | 312,441202 | 0,000000 | 0 | 0,0 / 0,0 *(vs IPECE)* |
| `fm_ser_antigas` | 7 | 7 | **1** *(SER VI)* | 312,210310 | 312,438718 | 0,001433 *(III×V)* | **1** *(0,000137 m²)* | 7.634,85 / 10.112,85 *(vs IPECE)* |
| `fm_limite` (IPECE) | 1 | — | 0 | 312,212788 | 312,441202 | — | 0 | — |
| `ibge_municipios` | 1 | 1 | 0 | 312,124439 | 312,352790 | — | 0 | — |
| `ibge_setores` | 4.408 | 4.408 | 0 | 312,124429 | 312,352780 | 0,000000 | 0 | 112,86 / 122,87 *(vs IBGE)* |

- **Unicidade de chaves:** confirmada com **0 nulos e 0 duplicatas** em todas as 10 tabelas canônicas (`dim_bairro`, `dim_territorio`, `dim_regional`, `dim_setor_censitario`, `dim_municipio_limite`, `rel_bairro_territorio_regional`, `rel_bairro_regional_antiga`, `correspondencia_regional_7_12`, `bairro_alias`, `ato_normativo`), além de unicidade de `bairro_id`, `codigo_municipal` e `nome_normalizado` nos 121 bairros correntes.
- **Geometria inválida na fonte:** `SER VI` em `fm_ser_antigas.geojson` possui componente degenerado (`Too few points in geometry component[-38.51901116 -3.86469875]`). `make_valid` gera `GeometryCollection` e o filtro para polígonos mantém área idêntica (`119.745.677,7584 m²` antes e depois).
- **Soma contra área municipal:** `AR_BR_RG_UF_RGINT_RGI_MUN_2025.xls` informa `312,353 km²` (geodésico), batendo com a soma de `AREA_KM2` dos 4.408 setores (`312,352783 km²`) e com a área geodésica do limite IBGE (`312,352790 km²`). O limite IPECE usado pela Prefeitura mede `312,441202 km²` geodésico (`312,441` no atributo `area_km2`), diferença real de `+0,088 km²` (`+0,028%`). Confirmado também que `fm_ser_atuais` troca os rótulos de `area_km2` e `area_ha` na fonte original, justificando o descarte dessas colunas.
- **Contenção setor × bairro municipal e nulo de `SITUACAO`:** independentemente confirmados `192` setores `< 99%`, `33` `< 95%`, `1` `< 50%` (`230440005170051`: `45,17%` em Parangaba e `54,83%` em Maraponga), e `230440005210261` com `SITUACAO` nulo na fonte.

### Item 3 — 121 Vínculos Bairro → Território → SER e Independência das Fontes (`APROVADO_COM_RESSALVA`)
- Transcrição independente realizada diretamente sobre as imagens digitalizadas do **Anexo III da LC 278/2019** (`lc_278-2019.pdf`, págs. 18–19) e da tabela do **Art. 1º do Decreto 14.590/2020** (DOM 16.689, págs. 1–2): **121 de 121 vínculos** conferem integralmente com `rel_bairro_territorio_regional.csv`, com `fm_bairros.geojson` (Fortaleza em Mapas 21) e, no nível de Região Administrativa (`RA-I` a `RA-XII`), com `dim_setor_censitario` (IBGE 2022).
- Confirmado também o erro tipográfico no DOM do Decreto 14.590/2020 (pág. 2): a linha da `Secretaria Executiva Regional 9` (Territórios 31–33) imprime `XI` em vez de `IX`.
- **Independência das fontes:** **não são independentes**. O IPLANFOR concebeu a base do Decreto 14.498/2019 e produziu as camadas do Fortaleza em Mapas (onde `fm_territorios` e `fm_ser_atuais` têm `0,0 m²` de diferença simétrica em relação à dissolução de `fm_bairros`), e o IBGE consumiu a delimitação municipal para o Censo 2022 (objetivo expresso do Art. 1º, parágrafo único do Decreto 14.498/2019). Ver achados **A5** e **A8**.

### Item 4 — Análise Individual dos 4 `xfail` (`REPROVADO`)

| Teste `xfail` | Divergência na fonte é real? | Esconde defeito no código/teste? | Diagnóstico |
| :--- | :---: | :---: | :--- |
| 1. `test_soma_dos_bairros_igual_area_oficial` | **Sim** (+0,088 km² geodésico IPECE vs IBGE) | **Sim (erro metodológico no teste)** | Compara UTM (`312,213 km²`) vs geodésica (`312,353 km²`), produzindo `-0,140 km²` (sinal invertido) por erro de projeção (`-0,228 km²`). Ver **A3**. |
| 2. `test_nomes_vigentes_iguais_aos_do_ibge` | **Sim** (`Rachel de Queiroz`/`Dendê`; `Tauape`/`São João do Tauape`) | **Parcial (risco de regressão)** | Divergência real bem identificada, mas `assert (...).all()` sob `xfail` não detectaria um 3º erro introduzido no código. |
| 3. `test_regionais_antigas_seguem_limites_de_bairro` | **Sim** (7 bairros >= 5% em ambas as fontes PMF e CKAN) | **Parcial (risco de regressão)** | Divergência real; corte em 5% oculta `Centro` (4,85% em `SR-II`), e `assert fora.empty` sob `xfail` não trava o conjunto esperado. |
| 4. `test_ckan_confere_com_o_ato` | **Sim** (Sabiaguaba: `territorios=26` e `novas_regionais=VII` no KMZ) | **Sim (não lê o bruto + risco de regressão)** | Lê `validacao.json` gerado pelo build em vez de ler `raw/ckan_bairros_2025.kmz`, violando a docstring da suíte. Ver **A3** e **A9**. |

### Item 5 — Verificação dos Atos Normativos no Texto Oficial e Literalidade (`APROVADO_COM_RESSALVA`)
Todos os PDFs oficiais listados em `ato_normativo.csv` (mais o scan original de `lc_278-2019.pdf`) foram coletados sequencialmente e verificados:

- **SHA-256 dos atos:** 7 de 7 PDFs integrais bateram **100%** com os hashes registrados em `ato_normativo.csv` (`LC-278-2019` SEUMA e SAPL original, `DEC-14590-2020`, `LC-295-2020`, `DEC-14899-2020`, `DLEG-903-2019`, `DLEG-1089-2023`, `LC-422-2025`).
- **LC 278/2019:** assinada em `23/12/2019`; publicação em `27/12/2019` (`DOM Nº 16.658`, págs. 11–14) confirmada via API oficial do SAPL (`norma/12861`, sem acesso direto ao DOM por bloqueio anti-bot). Confirmados: Art. 92-E (*"12 (doze) regiões administrativas"*), Art. 15 caput (12 meses originalmente; 18 meses após LC 295/2020), Art. 15 parágrafo único (continuidade normativa e de fato dos órgãos extintos até decreto regulamentador) e Art. 18 (vigor na publicação, *"ressalvada a condição suspensiva de eficácia prevista no respectivo art. 15, parágrafo único"*).
- **Decreto 14.590/2020:** confirmado no scan do DOM Nº 16.689 de `12/02/2020` (assinatura `06/02/2020`); Art. 1º denomina `Secretaria Executiva Regional 1` a `12` e repete os 39 territórios e 121 bairros (com gralha `XI` na linha da SER 9); Art. 3º fixa vigor na publicação.
- **Decreto 14.899/2020:** confirmado no scan do DOM de `31/12/2020`, págs. 73–74 (23 págs. ao todo); altera o Dec. 14.600/2020, implanta as 12 SERs (Art. 2º-C), extingue a direção/gerência superior das 7 antigas em `01/01/2021` (Art. 2º-B), prevê novo decreto para extinção efetiva (Art. 1º, III), **não define limites territoriais** e entra em vigor em `01/01/2021` (Art. 5º).
- **Decreto 14.498/2019:** decodificados os objetos de texto das 6 páginas iniciais diretamente da cópia oficial no Acervo Digital (215 MB): confirmados Art. 1º (base cartográfica para subsidiar o Censo), Art. 2º (*"os 121 (cento e vinte hum) bairros"*, todos os 121 incisos I–CXXI conferem com `referencia/bairros_decreto_14498_2019.csv`), Art. 3º (Anexos 1–4: 121 bairros, coordenadas, 39 subdistritos, 12 distritos), Art. 4º (*"entra em vigor na data de sua publicação"*) e assinatura em `18 de Setembro de 2019`. Confirmado ao vivo que `https://diariooficial.fortaleza.ce.gov.br/` retorna HTTP 200 com bloqueio anti-bot (*"Sua solicitação foi negada"*); logo, manter `publicacao` e `valid_from` nulos até verificação primária no DOM é correto (fontes secundárias acadêmicas citam publicação em 18/09/2019, sem valor de prova primária).
- **Decreto Legislativo 903/2019 (Novo Itaperi):** confirmado no scan original do SAPL (`dec_903-mesclado.pdf`, 2 págs.; assinatura `14/11/2019`; metadados SAPL `DOM Nº 16.633`, p. 47, de `20/11/2019`).
  - **Cria bairro?** Textualmente, **sim**: Art. 1º denomina *Novo Itaperi* a área do *Loteamento Expedicionários II* (*Dendê do Itaperi*), *"constituindo-se em um novo bairro de Fortaleza"*, com limites viários (Rua D, Rua Holanda, Av. Bernardo Manuel e Rua dos Eucaliptos) e croqui anexo (SEUMA, proc. 10426/2019).
  - **Está em vigor?** Na consulta à API de relacionamentos do SAPL (`normarelacionada` para `12843`), **não há revogação expressa registrada**. Porém, há forte controvérsia jurídica/fática: (i) a LC 278/2019 (23/12/2019) listou apenas 121 bairros sem Novo Itaperi; (ii) **evidência adicional desta auditoria:** o mapa oficial da SEUMA (datado de 29/11/2021) anexado à pág. 2 do **DL 1.089/2023** (que renomeou Dendê para Rachel de Queiroz) mantém integralmente o *Loteamento Expedicionários II* (Rua O, Av. Bernardo Manuel, Rua Holanda) dentro do bairro Rachel de Queiroz; (iii) nem IPLANFOR nem IBGE 2022 reconhecem Novo Itaperi; (iv) subsiste questão de competência legislativa (Decreto Legislativo vs Lei Municipal). Decisão de manter 121 bairros e escalar ao Legal Gate é correta.
- **LC 422/2025:** confirmada no DOM Nº 18.032 de `20/03/2025` (Art. 7º renomeia para `Secretarias Regionais (SER)` sob a SEGOV; Art. 22 extingue SEGER; Art. 23 prevê implantação gradativa em até 120 dias; Art. 45 vigor na publicação).
- **Literalidade das citações entre aspas:**
  - `"os 121 (cento e vinte hum) bairros"` (Dec. 14.498/2019, Art. 2º) — **LITERAL**.
  - `"12 (doze) regiões administrativas"` (LC 278/2019, Art. 92-E) — **LITERAL**.
  - `"entra em vigor no dia 1º de janeiro de 2021"` (Dec. 14.899/2020, Art. 5º) — **LITERAL**.
  - `"constituindo-se em um novo bairro de Fortaleza"` (DL 903/2019, Art. 1º) — **LITERAL**.
  - `"na data de sua publicação"` (Dec. 14.498/2019, Art. 4º) — **LITERAL**.
  - `"Sua solicitação foi negada"` (WAF DOM Fortaleza) — **LITERAL**.
  - `"no final de 2020 (LC 278/2019 e Decreto 14.899/2020)"` (`S2.md` citando `ref/Fortaleza em Dados via MCP.txt`) — **NÃO LITERAL** (omitiu dois `"nº"`, achado **A10.3**).

### Item 6 — Auditoria de SCD Type 2 (`REPROVADO`)
- **Sobreposição e lacunas por chave natural:** **zero sobreposições** e **zero lacunas** verificadas independentemente em `dim_bairro`, `dim_territorio` e `dim_regional`.
- **Nulos explicados:** todos os nulos (`valid_from` de `dim_bairro@v1`, `valid_from` de `7_REGIONAIS` e `rel_bairro_regional_antiga`, e `valid_from`/`valid_to`/`normative_act_id` de `dim_setor_censitario`) estão explicados no `MDM_TERRITORIAL.md`.
- **Sustentação por ato normativo e anacronismos:** todas as datas preenchidas coincidem com a vigência de algum ato em `ato_normativo.csv`, **porém** ocorrem os defeitos descritos em **A1** (bloqueante: `ser_numero` em `2019-12-27` sob `LC-278-2019` e consulta temporal de 2020 retornando as 12 SERs não implantadas) e **A4** (relevante: sobrecarga de `normative_act_id` para abertura e encerramento).

### Item 7 — Report #003, Lastro em `data/`, Manifesto e PII (`REPROVADO`)
- **Afirmações do Report #003 sobre séries históricas e 7 → 12:** conferidas todas as contagens da tabela "De onde veio cada região nova", o número `62 de 121` bairros que mantêm o número da regional, a não-preservação integral de nenhuma das 6 regionais numeradas (`SER I` a `VI`), `SER I` (15 bairros; `24,52 km²` → `24,5 km²`) vs `SER 1` (10 bairros; `20,76 km²` → `20,8 km²`), `SER V` (`4 de 20` na SER 5), `SER VI` (`119,75 km²` → `119,7 km²`; 37%, 25%, 24%, 14%) e os percentuais dos 7 bairros (`55%`, `51%`, `23%`, `23%`, `11%`, `7%`, `7%`). **Ressalvas/erros encontrados:** frase introdutória atribuindo erroneamente `Conjunto Palmeiras` ao polígono do Centro e falta de registro em `validacao.json` de `316,08 km²` e do cruzamento dos 7 bairros no CKAN (ver **A7**).
- **Manifesto (`manifesto_fontes.json`):**
  - URLs: 10 de 10 responderam HTTP `200` ao vivo.
  - SHA-256 de arquivos locais (`data/sprint2/raw/`): 9 de 9 conferem 100%, e os 5 arquivos estáticos (2 CKAN + 3 IBGE, incluindo o GPKG de 35,7 MB fora do repositório) bateram **100%** no SHA-256 ao vivo.
  - Datas (`coletado_em`): consistentes (`2026-12-29T17:31:46Z` a `17:32:01Z`); a diferença de `+2m38s` no `timeStamp` interno dos GeoJSONs foi confirmada ao vivo como desvio de relógio do próprio GeoServer municipal.
  - **Defeito bloqueante:** `sha256_feicoes` falha em 5 de 5 arquivos do Fortaleza em Mapas por incluir `feature["id"]` efêmero (ver **A2**).
- **Dados pessoais (PII):** varredura por expressões regulares (CPF, e-mail, telefone) e inspeção integral dos esquemas de todas as 10 tabelas canônicas e arquivos em `data/sprint2/` resultaram em **0 ocorrências de PII** (apenas códigos IBGE/municipais, topônimos oficiais, polígonos e nomes institucionais de atos normativos).

---

## 4. Status Sugeridos para o `FACTS_LOG.md`

### `FACT-002` (Fato Inicial)
Como `FACT-002` agrega 6 grandezas e uma delas (`248,86 km²` de área urbanizada) não foi escopo desta sprint, recomenda-se **manter `FACT-002` como `PENDENTE_VERIFICACAO`** (ou desmembrar a área urbanizada em novo fato `PENDENTE_VERIFICACAO` para promover os 5 itens territoriais auditados abaixo):

| Subitem de `FACT-002` | Status Auditoria Sugerido | Status Jurídico Sugerido | Justificativa |
| :--- | :---: | :---: | :--- |
| Área total `312,353 km²` | **`AUDITADO`** | `NAO_APLICAVEL` | Confirmado em IBGE Áreas Territoriais 2025 (`7307482460cb`) e área geodésica dos setores (`312,35278 km²`). Nota: limite IPECE = `312,441 km²`. |
| Área urbanizada `248,86 km²` | **`PENDENTE_VERIFICACAO`** | `NAO_APLICAVEL` | Fora do escopo da Sprint 2; sem verificação primária. |
| `121` bairros | **`AUDITADO`** | **`PENDENTE_REVISAO`** | Confirmado em Dec. 14.498/2019, LC 278/2019, Fortaleza em Mapas 21 e IBGE 2022. Jurídico pendente por DL 903/2019 (Novo Itaperi) e data DOM do Dec. 14.498/2019. |
| `39` Territórios Administrativos | **`AUDITADO`** | **`PENDENTE_REVISAO`** | Confirmado em LC 278/2019 (Anexo III original), Dec. 14.590/2020 e Fortaleza em Mapas 110. |
| `12` SERs | **`AUDITADO`** | **`PENDENTE_REVISAO`** | Confirmado em LC 278/2019 (Art. 92-E), Dec. 14.590/2020, LC 422/2025 (Art. 7º — denominação atual *Secretarias Regionais*) e Fortaleza em Mapas 17. |
| `4.408` setores censitários | **`AUDITADO`** | `NAO_APLICAVEL` | Confirmado em `CE_setores_CD2022.gpkg` (`879ed9b76409`, filtro `CD_MUN = 2304400`). |

### Fatos `NOVO` Propostos em `reports/facts/propostas/S2.md`

| # | Fato Proposto (resumo) | Status Auditoria Sugerido | Status Jurídico Sugerido | Observação da Auditoria |
| :-: | :--- | :---: | :---: | :--- |
| **1** | 7 → 12 SERs: divisão territorial na LC 278/2019 (pub. 27/12/2019); implantação dos órgãos em 01/01/2021 (Dec. 14.899/2020), contestando a atribuição "no final de 2020" do plano mestre | **`CONTESTADO`** *(premissa da ref.)* / **`AUDITADO`** *(correção)* | **`PENDENTE_REVISAO`** | Texto oficial confirma ambos os marcos; corrigir os dois `"nº"` na citação da ref. (`A10.3`). Legal Gate deve opinar sobre o alcance da condição suspensiva do Art. 15 da LC 278/2019. |
| **2** | Decreto 14.590/2020 denomina SER 1 a 12 (DOM 16.689, 12/02/2020; gralha "XI" na linha da SER 9) | **`AUDITADO`** | **`PENDENTE_REVISAO`** | Confirmado no scan do DOM (`0f7d98b28a1c`). Legal Gate confirmar recepção/alteração pela LC 422/2025. |
| **3** | Decreto Legislativo 903/2019 cria bairro Novo Itaperi (pub. 20/11/2019) | **`PENDENTE_VERIFICACAO`** | **`PENDENTE_REVISAO`** | Texto oficial confirmado (`39ad3f9e2092`), sem revogação no SAPL, porém ausente da LC 278/2019, IPLANFOR e IBGE, e contrariado pelo croqui da SEUMA no DL 1.089/2023. Aguarda Legal Gate. |
| **4** | Bairro Dendê renomeado para Rachel de Queiroz em 14/03/2023 (DL 1.089/2023); IBGE 2022 mantém Dendê | **`AUDITADO`** | `LIBERADO` *(sugestão ao Legal Gate)* | Confirmado no scan oficial (`7050153e4cba`), metadados SAPL e GPKG IBGE 2022. |
| **5** | 62 de 121 bairros mantêm o número da regional; nenhuma das SER I a VI passou inteira para uma região nova | **`AUDITADO`** | `NAO_APLICAVEL` | Reproduzido independentemente sobre `fm_bairros.geojson` e LC 278/2019. |
| **6** | Polígonos das 7 regionais cortam bairros; 7 bairros têm >= 5% da área fora da regional do atributo (PMF e CKAN) | **`AUDITADO`** | `NAO_APLICAVEL` | Confirmado em ambas as fontes; registrar resultado do CKAN em `validacao.json` e notar Centro com 4,85% na SER II (`A7`). |
| **7** | CKAN `bairros_2025.kmz` põe Sabiaguaba no Território 26 (lei diz 25) | **`CONTESTADO`** *(dado do CKAN)* / **`AUDITADO`** *(achado)* | `NAO_APLICAVEL` | Confirmado na camada `NOMES` do KMZ (`c49f0f61a67a`), que também é internamente contraditório (`novas_regionais = VII`, `territorios = 26`). |

---

## 5. Rastreabilidade da Auditoria

- **Scripts e evidências gerados fora do repositório:** pasta temporária `audit_s2/` (contendo a cópia reproduzida `repro/`, cache IBGE `repro_cache/`, scripts independentes `verify_data_geo.py`, `fetch_and_verify_acts.py`, `inspect_acts_extra.py`, `decode_14498_and_manifest.py`, `check_extra.py`, `audit_deep.py`, e saídas estruturadas `audit_data_geo.json`, `acts_summary.json`, `sapl_relations.json`, `manifest_verify.json`, `audit_deep.json`, além dos PDFs e páginas renderizadas dos atos oficiais).
- **Nenhum arquivo auditado foi alterado.**

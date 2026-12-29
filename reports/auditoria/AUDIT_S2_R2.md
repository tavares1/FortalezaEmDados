# Laudo de Auditoria de Dados — Sprint 2 (Rodada 2 / Reauditoria)

> **Papel:** Equipe de Auditoria de Dados (independente)  
> **Data da reauditoria:** 2026-12-29  
> **Laudo anterior preservado:** [`AUDIT_S2.md`](./AUDIT_S2.md) (Rodada 1 — `REPROVADO`)  
> **Objeto reauditado:** `scripts/sprint2/`, `data/sprint2/`, [`docs/data/MDM_TERRITORIAL.md`](../../docs/data/MDM_TERRITORIAL.md), [`reports/003-raio-x-mudancas-territoriais.md`](../003-raio-x-mudancas-territoriais.md) e [`reports/facts/propostas/S2.md`](../facts/propostas/S2.md).  
> **Veredito Geral (Rodada 2):** **`APROVADO_COM_RESSALVA`** *(todos os 3 achados bloqueantes e os 7 achados relevantes/menores da Rodada 1 foram corrigidos; nenhum bloqueio técnico restante para seguir ao Legal Gate; 2 ressalvas relevantes de endurecimento de testes/usabilidade e 1 detalhe documental menor).*

---

## 1. Resumo Executivo e Vereditos por Bloco

| Bloco da Reauditoria | Veredito | Síntese Evidencial |
| :--- | :---: | :--- |
| **1. Conferência dos achados A1–A10 da Rodada 1** | **`APROVADO`** | **10 de 10** achados (3 bloqueantes, 4 relevantes, 3 menores com 4 subitens) foram efetivamente corrigidos no código, tabelas, MDM, Report #003 e `S2.md`. |
| **2. Reconstrução externa, 56+4 testes e mutações** | **`APROVADO_COM_RESSALVA`** | Reconstrução externa 100% byte-a-byte idêntica (inclusive `manifesto_fontes.json` com cache vazio); **`56 passed, 4 xfailed`** confirmados; **5 de 5 mutações clássicas** detectadas; porém **5 mutações adversariais novas** revelaram lacunas de cobertura (ressalva **R2-1**). |
| **3. Consultas DuckDB do MDM (legal e operacional) em 5 datas** | **`APROVADO_COM_RESSALVA`** | Resultados juridicamente fiéis nas 5 datas (`2019-06-01`, `2020-01-15`, `2020-06-01`, `2021-06-01`, `2026-12-29`). Em 2021 e 2026 a leitura operacional retorna 19 linhas; risco de contagem indevida se o bloco SQL for copiado isoladamente (ressalva **R2-2**). |
| **4. Ponderações do construtor no texto oficial (4a e 4b)** | **`APROVADO_COM_RESSALVA`** | **4a:** o construtor tem razão no texto oficial (Dec. 14.899/2020 vigorou em 2021-01-01). **4b:** Dec. 14.900/2020 de fato reestruturou as 7 antigas em 2021-01-01; 19 linhas é epistemologicamente defensável, mas a sinalização dentro do próprio SQL precisa de reforço (**R2-2**) e o rótulo `"Art. 1º"` no Dec. 14.900 tem imprecisão menor (**R2-3**). |
| **5. Regressões, colunas removidas, números e manifesto** | **`APROVADO`** | **Zero** referências órfãs a `orgao_implantado_em`, `normative_act_id` ou `ser_numero` removido; CSV e Parquet 100% sincronizados em esquema/linhas; números 100% coerentes entre Report #003, MDM, `S2.md` e `validacao.json`; **5 de 5 `sha256_feicoes` validados ao vivo** contra Fortaleza em Mapas. |

---

## 2. Verificação Item a Item dos Achados A1–A10 da Rodada 1

| ID (R1) | Gravidade (R1) | Status (R2) | Evidência Verificada na Reauditoria |
| :---: | :---: | :---: | :--- |
| **A1** | `bloqueante` | **CORRIGIDO** | `ser_numero` agora é nulo em `dim_regional@v1` (`2019-12-27` a `2020-02-12`) e removido de `rel_bairro_territorio_regional.csv`; `dim_regional` separa colunas legais (`valid_*`, `vigencia_legal_status`) de operacionais (`operacao_*`), `v1` leva `SEM_OPERACAO`, e as duas consultas DuckDB do MDM são executadas em `test_territorio.py`. |
| **A2** | `bloqueante` | **CORRIGIDO** | `sha_conteudo()` hasheia apenas `{"geometry", "properties"}`. Em teste ao vivo nos 5 endpoints do Fortaleza em Mapas (`id=21, 110, 17, 15, 12`), **5 de 5** `sha256_feicoes` bateram exatamente com `manifesto_fontes.json`. |
| **A3** | `bloqueante` | **CORRIGIDO** | `xfail #1` agora compara geodésica GRS80 (`312,441 km²` vs `312,353 km²`), com teste pareado travando `+0,088412 km²` (geodésico) e `+0,088349 km²` (UTM). `xfail #4` lê diretamente `raw/ckan_bairros_2025.kmz` (`layer="NOMES"`). Todos os 4 `xfail` têm testes positivos travando o conjunto exato. |
| **A4** | `relevante` | **CORRIGIDO** | `normative_act_id` substituído por `opening_act_id` e `closing_act_id` nas 6 tabelas versionadas (e `operacao_opening_act_id`/`operacao_closing_act_id` em `dim_regional`), validados por `test_toda_vigencia_tem_ato_que_a_sustenta`. |
| **A5** | `relevante` | **CORRIGIDO** | `bairro_alias.csv` agora atribui `Rachel de Queiroz` a `DLEG-1089-2023; Fortaleza em Mapas 21` e `Dendê` a `DEC-14498-2019; IBGE 2022; LC-278-2019`. |
| **A6** | `relevante` | **CORRIGIDO** | Adicionado `test_topologia_das_7_regionais_antigas`; `validacao.json` reporta `0.001433 m²` de sobreposição e `0.000137 m²` de buraco (6 casas decimais); `MDM_TERRITORIAL.md` documenta explicitamente os valores. |
| **A7** | `relevante` | **CORRIGIDO** | Report #003 separa os 6 bairros centrais do 7º caso (`Conjunto Palmeiras`, corte SER V/SER VI), cita `Centro` (`4,85%` / `237.007 m²`), explicita projeção UTM na frase da SER VI e `validacao.json` materializa `ckan.regionais_antigas` (`316.081411 km²` e os 7 bairros). |
| **A8** | `menor` | **CORRIGIDO** | Não-independência das fontes (cadeia institucional IPLANFOR/IBGE) explicitada em `MDM_TERRITORIAL.md` e em `S2.md`. |
| **A9** | `menor` | **CORRIGIDO** | Contradição interna de Sabiaguaba (`VII` vs Território `26`) e área da camada `POLIGONAIS` (`313,434 km²`, `+1,554 km²` fora / `0,333 km²` não cobertos) registrados em `validacao.json`, `MDM_TERRITORIAL.md`, Report #003 e `S2.md`. |
| **A10.1–A10.4** | `menor` | **CORRIGIDO** | Reprodução com cache vazio preservou `manifesto_fontes.json` 100% byte-a-byte (sem alterar `coletado_em`) e sem criar `__pycache__`; `bairro_alias.csv` exibe `Álvaro Weyne`, `Vicente Pinzón` e `Guajeru`; `S2.md` restaurou os dois `"nº"` na citação da referência; `ato_normativo.csv` usa o scan original do SAPL (`lc_278-2019.pdf`) como URL/SHA-256 principal da LC 278/2019. |

---

## 3. Reconstrução Externa e Teste de Mutações (Clássicas + Novas Adversariais)

### 3.1 Reconstrução externa (em `audit_s2_r2/repro`)
- Copiados `scripts/sprint2/`, `data/sprint2/` e `docs/data/MDM_TERRITORIAL.md`, apagados integralmente `canonico/` e `validacao/`, e executado `build_territorio.py` com `S2_CACHE_DIR` vazio (forçando download de `CE_setores_CD2022.gpkg` do IBGE).
- **Build:** saída `0`. Todos os **10 CSVs**, **5 GeoParquets**, **`validacao.json`** e **`manifesto_fontes.json`** reproduziram **100% byte-a-byte** os entregues no repositório. Nenhum `__pycache__` foi criado.
- **Testes:** `test_territorio.py` concluiu com saída `0` e **`56 passed, 4 xfailed in 2.14s`**, confirmando integralmente a alegação do construtor.

### 3.2 Mutações plantadas (5 clássicas + 1 controle + 5 adversariais novas)

| Código | Tipo | Mutação Aplicada em Cópia Externa | Detectada? | Teste que Falhou / Diagnóstico |
| :--- | :--- | :--- | :---: | :--- |
| **M1** | Clássica | Preencher `ser_numero=12` em `RA-I@v1` (`dim_regional.csv`) | **Sim** | `test_ser_numero_so_existe_a_partir_do_decreto_14590` |
| **M2** | Clássica | Atribuir `Rachel de Queiroz` a `DEC-14498-2019` (`bairro_alias.csv`) | **Sim** | `test_alias_cita_a_origem_certa` |
| **M3** | Clássica | Inserir 3ª divergência de nome IBGE (`Aldeota` → `Aldeota Velha`) | **Sim** | `test_nomes_divergentes_do_ibge_sao_so_os_conhecidos` |
| **M4** | Clássica | Adulterar `sha256_feicoes` de `fm_bairros.geojson` no manifesto | **Sim** | `test_hash_de_conteudo_estavel[fm_bairros]` |
| **M5** | Clássica | Trocar `closing_act_id` de `SR-I@v1` para `LC-422-2025` | **Sim** | `test_toda_vigencia_tem_ato_que_a_sustenta` |
| **C1** | Controle | Zerar `relacao_ato_x_ckan_kmz_divergentes` em `validacao.json` | *(XFAIL mantido)* | Comprova que `test_ckan_confere_com_o_ato` lê o KMZ bruto, não `validacao.json`. |
| **N1** | **Nova adversarial** | Corromper `nome_oficial` de Aldeota **apenas em `dim_bairro.parquet`** (CSV intacto) | **NÃO** | Passou `56 passed, 4 xfailed`: testes de atributos leem `.csv`, não validam paridade com `.parquet`. |
| **N2** | **Nova adversarial** | Corromper todas as 37 linhas de `correspondencia_regional_7_12.csv` (`area_km2=999.9999`, `prop_da_antiga=0.01`) | **NÃO** | Passou `56 passed, 4 xfailed`: tabela não possui nenhum teste na suíte. |
| **N3** | **Nova adversarial** | Reinjetar `ser_numero=12` em `RA-I@v1` **apenas em `dim_regional.parquet`** (CSV limpo) | **NÃO** | Passou `56 passed, 4 xfailed`: teste do anacronismo lê `.csv`, enquanto DuckDB/MDM consulta `.parquet`. |
| **N4** | **Nova adversarial** | Remover o alias histórico `"santa maria"` (LC 278/2019) de `bairro_alias.csv` | **NÃO** | Passou `56 passed, 4 xfailed`: testes de alias só conferem as 122 linhas presentes em `dim_bairro`. |
| **N5** | **Nova adversarial** | Alterar `proporcao_area_bairro` de Aldeota (`atributo_oficial=True`) de `0.999896` para `0.123456` em `rel_bairro_regional_antiga.csv` | **NÃO** | Passou `56 passed, 4 xfailed`: suíte só valida linhas `atributo_oficial=False` com `>= 0.05`. |

---

## 4. Execução das Duas Consultas DuckDB do MDM (5 Datas)

Executadas literalmente a partir dos blocos SQL de `docs/data/MDM_TERRITORIAL.md`:

| Data | Leitura `legal` (linhas, nomes, `ser_numero`, status) | Leitura `operacional` (linhas, `certeza`) | Avaliação |
| :--- | :--- | :--- | :--- |
| **`2019-06-01`** | **7** (`SR-CENTRO`, `SR-I..VI`; `ser_numero` = 0 preenchidos; `PENDENTE_LEGAL_GATE`) | **7** (`SR-CENTRO`, `SR-I..VI`; 7 `DOCUMENTADA`) | Correto e claro. |
| **`2020-01-15`** | **12** (`Região Administrativa I..XII`; `ser_numero` = **0** preenchidos; `PENDENTE_LEGAL_GATE`) | **7** (`SR-CENTRO`, `SR-I..VI`; 7 `DOCUMENTADA`) | Correto e claro: elimina o anacronismo de `ser_numero` antes de 12/02/2020 e devolve as 7 regionais operantes. |
| **`2020-06-01`** | **12** (`Secretaria Executiva Regional 1..12`; `ser_numero` = 12 preenchidos; `PENDENTE_LEGAL_GATE`) | **7** (`SR-CENTRO`, `SR-I..VI`; 7 `DOCUMENTADA`) | Correto e resolve o conflito da Rodada 1 para registros administrativos de 2020. |
| **`2021-06-01`** | **12** (`Secretaria Executiva Regional 1..12`; `ser_numero` = 12; `PENDENTE_LEGAL_GATE`) | **19** (12 `DOCUMENTADA` + 7 `FIM_NAO_LOCALIZADO`) | Juridicamente fiel à evidência localizada; exige atenção no consumo para não somar 19 (ver **R2-2**). |
| **`2026-12-29`** *(hoje)* | **12** (`Secretaria Regional 1..12`; `ser_numero` = 12; `ATO_CONFIRMADO`) | **19** (12 `DOCUMENTADA` + 7 `FIM_NAO_LOCALIZADO`) | `legal` está limpa e confirmada; na `operacional`, misturar `Secretaria Regional 1..12` com `Secretaria Regional I..VI` sem a coluna `esquema` aumenta o risco de erro humano/agente (ver **R2-2**). |

---

## 5. Avaliação no Texto Oficial das Duas Ponderações do Construtor

### 5.1 Ponderação (a): Vigência do Art. 1º, II do Decreto 14.899/2020
- **Alegação do construtor:** o art. 1º, II do Decreto 14.899/2020 só vigorou a partir de `2021-01-01` e, por isso, não prova o funcionamento das 7 regionais em 2020.
- **Verificação no texto oficial (`DEC-14899-2020.pdf`, DOM 31/12/2020, págs. 73–74):** o Art. 5º dispõe literalmente *"Este decreto entra em vigor no dia 1º de janeiro de 2021, revogadas as disposições em contrário."* Portanto, a redação que o Art. 1º deu ao Art. 1º, II do Decreto 14.600/2020 de fato só passou a vigorar em `2021-01-01`.
- **Conclusão:** **o construtor tem razão.** A fundamentação normativa direta do funcionamento das 7 regionais durante 2020 é o **Art. 15, parágrafo único da LC 278/2019** (corroborado indiretamente pelo fato de o Decreto 14.899/2020 extinguir a direção superior das 7 apenas em `01/01/2021`, de o Decreto 14.900/2020 revogar o Decreto 14.704 de `10/06/2020`, e de o próprio expediente do DOM 16.689 de `12/02/2020` listar os 7 Secretários Regionais em exercício). A correção de fundamento no `MDM_TERRITORIAL.md` está mais rigorosa que a formulação do nosso laudo R1.

### 5.2 Ponderação (b): Decreto 14.900/2020 e as 19 linhas da consulta operacional pós-2021
- **Verificação no texto oficial (`DEC-14899-2020.pdf`, DOM 31/12/2020, págs. 76–79+):**
  - Confirmado integralmente no mesmo PDF oficial (`ea135c274fb8...`): o **Decreto nº 14.900, de 31 de dezembro de 2020**, entrou em vigor em **`1º de janeiro de 2021`** (Art. 5º), revogando o Decreto nº 14.704/2020, e **estabeleceu nova estrutura organizacional e distribuição de cargos comissionados** para as 7 Secretarias Regionais antigas (`SER I` a `VI` e `SERCE`, sem Secretário/Secretário Executivo, com 46 a 53 cargos por regional nos Anexos I–III).
  - **É correto não encerrar `operacao_ate` em `2021-01-01`?** **Sim.** Cravar `operacao_ate = 2021-01-01` seria factualmente falso à luz do Decreto 14.900/2020, e cravar outra data sem localizar o decreto de extinção efetiva violaria a regra de não inventar datas.
  - **Está sinalizado de modo que ninguém conte 19 regionais ativas por engano?** **Parcialmente.** O parágrafo em negrito imediatamente abaixo do bloco SQL no `MDM_TERRITORIAL.md` é claro (*"A partir de 01/01/2021 a leitura operacional devolve 19 linhas... Para usar só as 12, filtre `certeza = 'DOCUMENTADA'`"*), e a coluna `certeza` distingue `DOCUMENTADA` de `FIM_NAO_LOCALIZADO`. **Porém**, o próprio bloco SQL omite a coluna `esquema` no `SELECT` e não contém comentário interno alertando sobre as 19 linhas — risco concreto para quem copia apenas o SQL ou o executa via agente MCP em 2025–2026 (quando `Secretaria Regional 1..12` e `Secretaria Regional I..VI` têm nomes quase homônimos e a LC 422/2025 já consolida exclusivamente as 12 no Art. 9º da LC 176/2014). Ver ressalva **R2-2**.

---

## 6. Novos Achados e Ressalvas da Rodada 2 (Nenhum Bloqueante)

#### [R2-1] Lacunas de cobertura na suíte de testes evidenciadas por 5 mutações adversariais
- **Gravidade:** `relevante`
- **Local:** `scripts/sprint2/test_territorio.py`
- **Evidência:** As 5 mutações adversariais **N1–N5** (Seção 3.2) não foram detectadas pela suíte de 56+4 testes: (i) nenhum teste verifica paridade de valores entre `.csv` e `.parquet` (N1, N3); (ii) `correspondencia_regional_7_12.csv` não possui testes (N2); (iii) os aliases extras da LC 278/2019 e do IBGE em `bairro_alias.csv` não são verificados (N4); (iv) proporções `atributo_oficial=True` em `rel_bairro_regional_antiga.csv` não são verificadas contra as geometrias (N5).
- **Correção pedida:** Adicionar na próxima rodada de manutenção: (1) teste de igualdade estrita entre cada `.csv` e seu `.parquet` (excluindo `geometry`); (2) teste recalculando soma/amostra de `correspondencia_regional_7_12.csv` e consistência de `prop_da_antiga`/`prop_da_nova <= 1`; (3) teste garantindo presença dos 134 aliases esperados (incluindo os de `LC-278-2019` e `IBGE 2022`) e consistência das proporções `atributo_oficial=True` em `rel_bairro_regional_antiga.csv`.

#### [R2-2] Risco de contagem de 19 regionais ativas ao copiar isoladamente a query `leitura: operacional`
- **Gravidade:** `relevante`
- **Local:** `docs/data/MDM_TERRITORIAL.md` (linhas 86–101)
- **Evidência:** Para `2021-06-01` e `2026-12-29`, o bloco SQL `leitura: operacional` devolve 19 linhas sem exibir `esquema` e sem comentário interno avisando sobre a convivência de `FIM_NAO_LOCALIZADO`, o que pode levar analistas ou ferramentas MCP a somar 19 regionais / `624,4 km²`. Ademais, o MDM não registra que a LC 422/2025 (Art. 18, alterando o Art. 9º da LC 176/2014) lista exclusivamente as 12 Secretarias Regionais, sinalizando que em 2025 as 7 antigas já não integravam a estrutura administrativa (ainda que o decreto extintivo original de 2021 siga não localizado).
- **Correção pedida:** Incluir `esquema` no `SELECT` e comentário explícito dentro do próprio bloco SQL (`-- a partir de 2021-01-01 retorna 19 linhas; adicione AND operacao_incerta_desde IS NULL ou filtre certeza = 'DOCUMENTADA' para usar so as 12`), além de anotar a referência da LC 422/2025 (Art. 18) e do prazo de 18 meses da LC 295/2020 (jun/2021) como balizas contextuais.

#### [R2-3] Imprecisão formal menor na referência aos dispositivos e páginas do Decreto 14.900/2020
- **Gravidade:** `menor`
- **Local:** `data/sprint2/canonico/ato_normativo.csv` (linha 7), `scripts/sprint2/build_territorio.py` (linhas 114–118), `reports/facts/propostas/S2.md` (linha 15).
- **Evidência:** No DOM de 31/12/2020 (pág. 76), o Decreto 14.900/2020 não traz a numeração `"Art. 1º"` (salta de `"DECRETA: Ficam estabelecidas..."` direto para `"Art. 2º"` na pág. 78), e seus Anexos I–III prosseguem além da pág. 78 (pág. 79 em diante no PDF de 23 págs.).
- **Correção pedida:** Referir-se ao dispositivo inicial como `caput (sem numeração "Art. 1º")` e registrar `texto nas págs. 76–78; anexos a partir da pág. 78/79`.

---

## 7. Texto Exato Sugerido para o `FACTS_LOG.md`

### Atualização de `FACT-002`
Como a área urbanizada (`248,86 km²`) ficou fora do escopo da Sprint 2, recomenda-se **desmembrar `FACT-002`** (ou manter `FACT-002` como `PENDENTE_VERIFICACAO` anotando 5/6 subitens auditados). Abaixo a redação exata pronta para o ledger (opção recomendada: atualizar `FACT-002` mantendo `PENDENTE_VERIFICACAO` pela parcela urbanizada, ou separar `248,86 km²` em `FACT-002B` para promover `FACT-002` a `AUDITADO`):

| ID | Domínio | Fato / Indicador | Fonte Primária (Auditada) | Status Auditoria | Status Jurídico | Nota / Ação |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- |
| `FACT-002` | Território | Área total **312,353 km²** (IBGE 2025; limite IPECE = 312,441 km², +0,088 km² no mesmo método geodésico); **121 bairros**, **39 Territórios Administrativos**, **12 SERs** (desde 20/03/2025 *Secretarias Regionais*, LC 422/2025) e **4.408 setores censitários** (Censo 2022). *(Área urbanizada de 248,86 km² segue fora do escopo desta sprint.)* | IBGE Áreas 2025 (`7307482460cb`) e Setores 2022 (`879ed9b76409`); Fortaleza em Mapas 21/110/17 (`27e3cf823e1a`, `f7eddef0e888`, `af864e895878`); LC 278/2019 (`96219dfb5d17`); Dec. 14.498/2019 | `PENDENTE_VERIFICACAO` *(5/6 componentes `AUDITADO`; promover `FACT-002` a `AUDITADO` se `248,86 km²` for separado)* | `PENDENTE_REVISAO` | Aguarda Legal Gate sobre Novo Itaperi (DL 903/2019), art. 15 da LC 278/2019, data DOM do Dec. 14.498/2019 e licenças. |

### Fatos `NOVO` propostos em `reports/facts/propostas/S2.md` (prontos para inclusão como `FACT-015` a `FACT-022`)

| ID Sugerido | Domínio | Fato / Indicador | Fonte Primária (Auditada) | Status Auditoria | Status Jurídico | Nota / Ação |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- |
| `FACT-015` | Território / Normativo | **Contestação da data "no final de 2020" do plano mestre:** a divisão em 12 regiões e 39 territórios foi instituída pela **LC 278/2019** (publicada em 27/12/2019), enquanto a implantação dos 12 órgãos ocorreu em **01/01/2021** pelo **Decreto 14.899/2020** (que não define limites territoriais). Em 2020, a leitura legal dá 12 regiões e a operacional dá as 7 antigas. | LC 278/2019 (`96219dfb5d17`, SAPL/DOM 16.658); Dec. 14.899/2020 (`ea135c274fb8`, Art. 2º-C e Art. 5º) | `CONTESTADO` *(premissa da ref. contestada; marcos 27/12/2019 e 01/01/2021 `AUDITADO`)* | `PENDENTE_REVISAO` | Legal Gate deve opinar sobre o alcance da condição suspensiva do Art. 15, parágrafo único da LC 278/2019. |
| `FACT-016` | Território / Normativo | As **7 Secretarias Regionais antigas não foram extintas em 01/01/2021**: perderam direção/gerência superior (Dec. 14.899/2020, art. 2º-B), mas receberam nova estrutura e cargos em comissão na mesma data pelo **Decreto 14.900/2020** (arts. caput e 5º). O decreto posterior de extinção efetiva (previsto no art. 1º, III do Dec. 14.899) não foi localizado. | Decretos 14.899 e 14.900/2020, DOM 31/12/2020 págs. 73–78+ (`ea135c274fb8`) | `AUDITADO` | `PENDENTE_REVISAO` | Localizar decreto de extinção efetiva das 7 regionais (2021) em busca futura no DOM/Acervo; notar que a LC 422/2025 já lista apenas as 12 SERs. |
| `FACT-017` | Território / Normativo | O **Decreto 14.590/2020** (publicado em 12/02/2020, DOM 16.689) atribuiu às 12 regiões administrativas as denominações **Secretaria Executiva Regional 1 a 12**, com erro tipográfico no DOM ("XI" no lugar de "IX" na linha da SER 9). | Decreto 14.590/2020 (`0f7d98b28a1c`, DOM 16.689, págs. 1–2) | `AUDITADO` | `PENDENTE_REVISAO` | Desde 20/03/2025 o nome oficial passou a *Secretaria Regional* (LC 422/2025, art. 7º). |
| `FACT-018` | Território / Normativo | O **Decreto Legislativo 903/2019** (publicado em 20/11/2019, DOM 16.633) denomina e delimita o bairro **Novo Itaperi** (Loteamento Expedicionários II / Dendê do Itaperi), sem revogação registrada no SAPL, porém ausente na LC 278/2019, no mapa municipal e no IBGE 2022 — e sua área segue dentro do croqui da SEUMA de Rachel de Queiroz no DL 1.089/2023. | DL 903/2019 (`39ad3f9e2092`, SAPL); DL 1.089/2023 p. 2 (`7050153e4cba`) | `PENDENTE_VERIFICACAO` | `PENDENTE_REVISAO` | Mantidos 121 bairros em `dim_bairro`; aguarda parecer do Legal Gate sobre vigência e competência legislativa. |
| `FACT-019` | Território / Normativo | O bairro **Dendê** (`2304400077`) passou a denominar-se **Rachel de Queiroz** em **14/03/2023** pelo Decreto Legislativo 1.089/2023, mantendo o mesmo código e geometria; o Censo IBGE 2022 conserva o nome anterior. | DL 1.089/2023 (`7050153e4cba`, SAPL/DOM 17.540); IBGE Setores 2022 (`879ed9b76409`) | `AUDITADO` | `PENDENTE_REVISAO` | Data de publicação confirmada nos metadados oficiais do SAPL. |
| `FACT-020` | Território / Séries | Na transição 7 → 12, apenas **62 de 121 bairros** mantiveram o mesmo número de regional e **nenhuma das 6 regionais numeradas (SER I a VI)** passou inteira para uma única região nova, inviabilizando séries históricas contínuas por número de regional. | Fortaleza em Mapas 21 (`27e3cf823e1a`) + LC 278/2019 (`96219dfb5d17`) | `AUDITADO` | `NAO_APLICAVEL` | Base analítica do Report #003. |
| `FACT-021` | Território / Espacial | Os polígonos oficiais das **7 regionais antigas cortam bairros atuais**: **7 bairros** têm ≥ 5% da área fora da regional indicada no atributo (6 cortados pela regional do Centro e Conjunto Palmeiras cortado entre SER V e SER VI), nos arquivos do Fortaleza em Mapas e do CKAN; o bairro **Centro** fica logo abaixo do corte (**4,85%** na SER II). | Fortaleza em Mapas 15 (`7e1de47089cc`) e 21 (`27e3cf823e1a`); CKAN `regionais-ate-27-12-2019.kml` (`7863f38e3b0b`) | `AUDITADO` | `NAO_APLICAVEL` | Percentuais referem-se à área (EPSG:31984), não à população. |
| `FACT-022` | Dados Abertos / Qualidade | O arquivo **CKAN `bairros_2025.kmz`** (camada `NOMES`) atribui erroneamente **Sabiaguaba ao Território 26** (a LC 278/2019, Dec. 14.590/2020 e Fortaleza em Mapas indicam **Território 25**), apresentando contradição interna (`novas_regionais = VII` com `territorios = 26`, que pertence à RA-VIII); além disso, a camada `POLIGONAIS` soma 313,434 km² em UTM (+1,22 km² sobre o limite IPECE). | CKAN `bairros_2025.kmz` (`c49f0f61a67a`) vs LC 278/2019 (`96219dfb5d17`) e Fortaleza em Mapas 21 (`27e3cf823e1a`) | `CONTESTADO` *(dado do CKAN contestado; achado `AUDITADO`)* | `NAO_APLICAVEL` | Usar Fortaleza em Mapas 21 como fonte cartográfica canônica; manter CKAN apenas como conferência cruzada. |

---

## 8. Rastreabilidade e Limites

- **Arquivos no repositório tocados nesta rodada:** apenas `reports/auditoria/AUDIT_S2_R2.md`. O laudo original `reports/auditoria/AUDIT_S2.md` e todos os artefatos auditados foram preservados intactos.
- **Scripts e evidências fora do repositório:** `audit_s2_r2/scripts/verify_r2.py`, `audit_s2_r2/scripts/run_classic_muts.py`, `audit_s2_r2/outputs/audit_r2_results.json`, `audit_s2_r2/outputs/classic_mutations.json` e imagens renderizadas do DOM de 31/12/2020 (`DEC-14899_p7.png`, `DEC-14899_p23.png`, mais `DEC-14899-2020_p4..p6.png` da Rodada 1).
- **O que ainda bloqueia a publicação/promoção final da Sprint 2:** **nada no Audit Gate** (aprovado com ressalvas não bloqueantes R2-1 a R2-3). Permanece pendente apenas o **Legal Gate** (alcance da condição suspensiva do Art. 15 da LC 278/2019, vigência do DL 903/2019 / Novo Itaperi, data de publicação do Dec. 14.498/2019 e matriz de licenças/atribuição das fontes).

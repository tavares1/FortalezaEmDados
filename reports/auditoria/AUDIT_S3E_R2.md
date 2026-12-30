# Laudo de Reauditoria de Dados — Sprint 3-E (Rodada 2 — Final)

> **Papel:** Equipe de Auditoria de Dados (independente)  
> **Data da reauditoria:** 2026-12-29  
> **Objeto reauditado:** [`reports/008-o-que-fazer-no-calor.md`](../008-o-que-fazer-no-calor.md), [`docs/legal/FONTES_SPRINT3.md`](../../docs/legal/FONTES_SPRINT3.md), [`reports/facts/propostas/S3E.md`](../facts/propostas/S3E.md), `scripts/sprint3/e_acao/` e `data/sprint3/e_acao/`.  
> **Referência da Rodada 1:** [`reports/auditoria/AUDIT_S3E.md`](AUDIT_S3E.md) (`REPROVADO` — 4 bloqueantes `B1–B4`, 9 relevantes `R1–R9`, 7 menores `M1–M7`).  
> **Veredito Geral (Rodada 2):** **`APROVADO_COM_RESSALVA`** *(0 achados bloqueantes; todos os 4 bloqueantes `B1–B4` e os 9 relevantes `R1–R9` da Rodada 1 foram encerrados; 1 ressalva relevante não bloqueante sobre o PLAC e 4 notas menores de harmonização/governança para acompanhamento antes de publicação e no Legal Gate).*

---

## 1. Resumo Executivo e Vereditos por Item (Rodada 2)

A reauditoria independente confirmou, por leitura direta dos documentos primários e execução de código próprio em ambiente isolado, que o construtor corrigiu de forma substantiva **todos os 4 achados bloqueantes (`B1–B4`)**, **todos os 9 achados relevantes (`R1–R9`)** e os achados menores `M1–M4` e `M6`, tratando `M5` e `M7` parcialmente de modo transparente. A suíte `scripts/sprint3/e_acao/testar.py` foi expandida de 828 para **1.617 verificações (0 falhas)**, passando a cobrir texto sem código `[E-nn]` (`afirmacoes.csv`), consistência de graus (`graus.csv`), números livres, Resposta Curta 5 e marcação de imprensa em linhas com código.

Nenhum achado novo compromete resultado, segurança do leitor ou direito de uso (critério de bloqueio da Rodada 2). A entrega está apta a seguir para **integração dos 34 fatos `AUDITADO` ao `FACTS_LOG.md`** e **revisão jurídica humana (Legal Gate)**, observadas as ressalvas abaixo.

| Item R2 | Escopo da Verificação | Veredito | Síntese da Verificação Independente |
| :---: | :--- | :---: | :--- |
| **1** | **B1:** Resposta 5 e nova seção de dengue (NI 10, NI 15, IMDC, equilíbrio de tom e data outubro vs novembro do IMDC) | **`APROVADO_COM_RESSALVA`** | **B1 encerrado.** Separação clara das três previsões com datas/horizontes e tom equilibrado. Divergência de data do IMDC esclarecida nos PDFs: a NI 15/2026 cita versão SEI de **outubro/2026**; o PDF público do IMDC (Zenodo, lido pelo Report #007) traz capa de **6 de novembro de 2026** com os mesmos `866 mil` (`569 mil–1,6 milhão`) casos. Ressalva editorial menor (`N-M1`). |
| **2** | **B2 a B4:** lastro de fontes, graus das 19 medidas vs `graus.csv` e licença do ERA5 | **`APROVADO`** | **B2, B3 e B4 encerrados.** Afirmação sem lastro removida e substituída por trecho literal de `dn_emerg`. Todas as 19 medidas conferem com a definição endurecida e `graus.csv` (16 `fraca`, 2 `moderada`, 1 `forte`). `ERA5` desdobrado em CDS (`confirmado` via `lic_era5_stac.json` com `CC-BY-4.0`/SPDX) e Open-Meteo (`condicionado`); erro do CKAN corrigido. Nota menor taxonômica em `graus.csv` (`N-M2`). |
| **3** | **R5 (PLAC):** `20 m²/hab` até 2030 no PDF, definição/fonte, meta de política vs piso legal e demais promessas | **`APROVADO_COM_RESSALVA`** | **R5 encerrado quanto à coleta.** Todas as promessas conferem no PDF (`for_plac_seuma.pdf`, pp. 50–55 impressas). O texto não chama de obrigação/piso legal, mas **não explicita** que é meta de planejamento estratégico (sem força legal) nem que o PLAC parte de `17,33 m²/hab (2017)` **sem fonte nem metodologia de cálculo** — ponto sensível frente a `FACT-006` e `FACT-042` (`N-R1`, não bloqueante). |
| **4** | **R9 e demais relevantes (`R1–R9`, `M1–M7`)** no original | **`APROVADO`** | Todos os `R1–R9`, `M1–M4` e `M6` confirmados nas fontes originais; bloco do ventilador (`R9`) alinhado literalmente à página `who_calor_dicas` (OMS) com salvaguardas para idosos, bebês, doentes crônicos e salas de contêiner/telha fina. `M5` e `M7` mantidos em aberto de modo coerente. |
| **5** | **Testes:** reprodução de 3 erros plantados + 3 erros novos plantados pela auditoria | **`APROVADO_COM_RESSALVA`** | **3/3 erros reproduzidos** de `plantar_erros.py` (`#11`, `#14`, `#17`) detectados (`exit 1`). **3 (+1) erros novos** plantados pela auditoria revelaram pontos cegos estruturais de `testar.py` (inversão de direção em conjunto de números, imprensa sem `[E-nn]`, status de licença incoerente e inversão semântica não numérica — `N-M3`). |
| **6** | **Afirmações novas da correção:** lastro integral | **`APROVADO_COM_RESSALVA`** | Todas as afirmações novas (`NOVO-S3E-38` a `42`, blocos revisados e `T-01`..`T-108`) conferem nas fontes ou na referência cruzada ao rascunho `007`, exceto a adjetivação *"parte de um 2025 baixo no estado"* (`T-53`), que é inferência não textual na NI 15/2026 (`N-M4`). |
| **7** | **Status final dos 42 fatos `NOVO-S3E`** | **`APROVADO`** | **34 `AUDITADO`** (fontes oficiais e científicas primárias) e **8 `PENDENTE_VERIFICACAO`** (fontes exclusivamente jornalísticas: `19–25` e `35`). Nenhum fato `CONTESTADO` nem `LIBERADO`. |

---

## 2. Matriz de Fechamento dos Achados da Rodada 1 (`B1–B4`, `R1–R9`, `M1–M7`)

| ID R1 | Gravidade R1 | Estado na R2 | Verificação Independente no Original |
| :---: | :---: | :---: | :--- |
| **B1** | `bloqueante` | **Encerrado** | Resposta 5 (linhas 20–22), nova tabela *"Dengue: três previsões que não devem ser misturadas"* (linhas 94–106), Medida 11 (linha 233) e `NOVO-S3E-38` a `40` conferem com `ms_ni10.pdf` e `ms_ni15.pdf`. |
| **B2** | `bloqueante` | **Encerrado** | Linha *Estado e Funceme* (`PROMETIDO`, linha 86) substituída por *"Atualizar os planos de contingência dos órgãos estaduais (imprensa)"*, literal em `dn_emerg.txt` (`T-36`). |
| **B3** | `bloqueante` | **Encerrado** | Definição endurecida (linhas 123–127); Medidas **2, 9, 11, 12, 13, 15, 16 e 18** rebaixadas para `fraca`; Medida 3 apoiada na NR-9 (norma obrigatória); Medida 14 restrita à temperatura interna; Medida 19 renomeada e mantida `forte` (`graus.csv` alinhado 19/19). |
| **B4** | `bloqueante` | **Encerrado** | `FONTES_SPRINT3.md` separa **ERA5 (CDS)** (`confirmado`, com `lic_era5_stac.json` coletado contendo `"license":"CC-BY-4.0"` + link SPDX) e **ERA5 (Open-Meteo)** (`condicionado`). Tabela CKAN separa `equipe-saude-da-familia-fortaleza` (`cc-by-sa`) e `equipe_saude_familia` (`vazio`), sem falsa divergência com `CONFERENCIA.md`. |
| **R1** | `relevante` | **Encerrado** | Linhas 55–57 (*"Três peças oficiais, regras diferentes"*) explicam a divergência do NC5 e a autocontradição de `for_utci_rel.pdf` (p. 3 texto vs p. 3 tabela vs p. 12 tabela). |
| **R2** | `relevante` | **Encerrado** | Simulação explicitamente ligada a **11 estações** (`NOVO-S3E-41`; linhas 29, 59–64) e sazonalidade desdobrada em *"Dois jeitos de achar o pior mês"* (linha 66; Resposta 3). |
| **R3** | `relevante` | **Encerrado** | Linha 113 inclui o dever legal geral do empregador sob a *Occupational Safety and Health Ordinance* (`Cap. 509`), conferido em `hk_labour.pdf` (p. 5). |
| **R4** | `relevante` | **Encerrado** | Linha 86 e `NOVO-S3E-25` informam que *"Fortaleza não aparece na lista publicada pela imprensa. Falta conferir no decreto original"*, conferido em `dn_emerg.txt` (`Farias Brito` → `Guaramiranga`). |
| **R5** | `relevante` | **Encerrado (com ressalva `N-R1`)** | `for_plac_seuma.pdf` (16.454.316 bytes, SHA-256 `f019ab386270...`) coletado no manifesto, linha da tabela atualizada e licença registrada em `FONTES_SPRINT3.md`. Ver `N-R1` para clareza normativa e metodológica de `20 m²/hab`. |
| **R6** | `relevante` | **Encerrado** | Todas as 6 passagens omitidas na R1 (Bebedouros, Fiscalização da Etufor, 92% escolas, 29/248 ônibus, 28,8 mil árvores, 80%/>75% ônibus nos Limites) estão marcadas com `(imprensa)`. |
| **R7** | `relevante` | **Encerrado** | SCSP nomeada na Medida 10 e Pergunta 4 (`orc_metodologia.txt`); Medida 8 separa ar (Etufor) de sombra nas paradas (`Seinf, SCSP e Urbfor (provável)`); Medida 19 traz `Ministério da Saúde e Fiocruz, com Estado e SMS (provável)`; Defesa Civil incluída nas Medidas 9 e 15. |
| **R8** | `relevante` | **Encerrado** | `FONTES_SPRINT3.md` atualiza `NOAA: ONI` para `v6` (`lic_noaa_oni6`), registra migração oficial para **RONI** e dever do `17 U.S.C. § 403`, e registra o conflito `"Todos os direitos reservados"` vs `CC BY-ND 3.0` em `gov.br/saude` (Seções 2 e 4). |
| **R9** | `relevante` | **Encerrado** | Bloco **Ventilador: ajuda, mas não basta** (linhas 352–359) e referência na Medida 7 reproduzem fielmente `who_calor_dicas.txt` (`< 40 °C`, `> 35 °C`, `< 32 °C`/`24 °C`, `2–3 h`, pele úmida) com salvaguardas para vulneráveis e salas de contêiner/telha fina. |
| **M1–M4, M6** | `menor` | **Encerrados** | Atalho da coordenação, 18 h válidas e vigilância ambiental no NC4 (`M1`); trecho completo em `NOVO-S3E-37` (`M2`); Montreal *diff-in-diff* interno e Rio NC5 *"por 4 h"* (`M3`); `81% ou mais` em `NOVO-S3E-15` (`M4`); licenças de `rio_niteroi_livro` (`CC BY-NC 4.0`) e `hk_labour` registradas no manifesto e em `FONTES_SPRINT3.md` (`M6`). |
| **M5** | `menor` | **Aberto (opcional)** | Contexto SRH/Cagece sobre descarte de tarifa de contingência não adicionado por falta de fonte oficial coletada; o texto apenas registra *"não encontrado"*, sem erro factual. |
| **M7** | `menor` | **Parcial (encaminhado ao Legal Gate)** | Pergunta 7 adicionada à Seção 4 de `FONTES_SPRINT3.md` sobre retenção de PII de imprensa (inclusive menor de idade) em `raw/`. Mantém-se a restrição operacional de nunca promover `raw/` a camadas derivadas/vetoriais. |

---

## 3. Achados e Ressalvas Remanescentes da Rodada 2 (Todos Não Bloqueantes)

> **Critério da Rodada 2:** nenhum dos achados abaixo compromete resultado, segurança do leitor ou direito de uso; portanto, **nenhum é bloqueante**.

### Achado Relevante (Não Bloqueante)

#### [N-R1] PLAC 2020 (`20 m²/hab` até 2030): explicitar caráter de meta de política (não obrigação/piso legal) e ausência de definição/fonte para a base `17,33 m²/hab`
- **Gravidade:** `relevante` *(não bloqueante)*
- **Local:** [`reports/008-o-que-fazer-no-calor.md`](../008-o-que-fazer-no-calor.md) — tabela "Prometido, em execução ou executado com prova", linha **Plano de ação climática (PLAC)** (linha 85); [`reports/facts/propostas/S3E.md`](../facts/propostas/S3E.md) (`NOVO-S3E-42`).
- **Evidência:**
  1. Em `for_plac_seuma.pdf` (PDF p. 26 / p. impressa 50–51, Eixo Resiliência, **META R.1 / Objetivo X**), o texto prevê literalmente *"ampliando a área verde da cidade de **17,33 m2/hab em 2017 para 20 m2/hab até 2030 e 26,48 m2 até 2040**"*.
  2. O próprio PLAC define-se como ***"documento de planejamento estratégico de curto, médio e longo prazo"*** (PDF p. 8 / p. impressa 14), elaborado por SEUMA e ICLEI — **não é lei nem cria obrigação jurídica vinculante ou "piso legal"** (tanto que a Meta R.4 / p. 54 propõe levar o Plano de Adaptação à aprovação da Câmara Municipal).
  3. Embora o PLAC descreva informalmente áreas verdes na p. 49 (*"vegetação urbana, parques, praças, largos e jardins"*), **não apresenta definição metodológica formal de cálculo nem cita a fonte dos `17,33 m²/hab` de 2017** em nenhuma das 36 páginas do PDF (e a própria Ação X.B ainda propõe *"classificação e mapeamento das áreas verdes existentes"*). No [`FACTS_LOG.md`](../facts/FACTS_LOG.md), `FACT-006` (LC 270/2019: `12 m²/hab` e `8,62 m²/hab` para 6,7% de áreas protegidas) e `FACT-042` (SEUMA 2019: `18,37 m²/hab` com outra definição) já registram que números de m²/hab não são comparáveis sem definição única e não devem ser tratados como piso legal.
  4. O Report #008 e `S3E.md` não chamam a meta de obrigação ou piso legal (estão sob `PROMETIDO` / `Promessa`), mas deixam a natureza estratégica e a falta de definição/fonte implícitas.
- **Correção pedida (antes da publicação / integração ao `FACTS_LOG.md`):** Explicitar na célula da tabela e na nota de `NOVO-S3E-42` que se trata de **meta de planejamento estratégico (não obrigação nem piso legal)** e que o PLAC parte de `17,33 m²/hab (2017)` **sem informar metodologia de cálculo ou fonte**, não sendo diretamente comparável aos índices de `FACT-006` e `FACT-042`.

### Achados Menores

- **[N-M1] Harmonização editorial da data do Relatório IMDC entre Report #008 (`outubro/2026`) e Report #007 (`novembro/2026`)** ([`reports/008-o-que-fazer-no-calor.md`](../008-o-que-fazer-no-calor.md), linha 101; [`reports/facts/propostas/S3E.md`](../facts/propostas/S3E.md), `NOVO-S3E-13`): a NI 15/2026 cita o anexo SEI `0059832226` como **`"outubro/2026"` / `"out. 2026"`** (`ms_ni15.pdf`, pp. 4 e 7), enquanto o PDF público do IMDC no Zenodo lido pelo Report #007 (`data/sprint3/d_dengue/raw/20261229T190116Z/imdc_relatorio_2026.pdf`, p. 1) traz capa de **`6 de Novembro de 2026`** e contém na p. 2 a **mesma previsão exata** (`866 mil` casos no Brasil, IC 80% `569 mil–1,6 milhão`). O Report #008 reproduziu fielmente sua fonte (NI 15), mas convém registrar na nota de `NOVO-S3E-13` (ou na tabela de dengue) que a versão pública do relatório IMDC usada no Report #007 é datada de 06/11/2026, evitando aparente contradição entre os dois relatórios.
- **[N-M2] Taxonomia interna em `graus.csv` para Medidas 9, 12 e 18** ([`data/sprint3/e_acao/graus.csv`](../../data/sprint3/e_acao/graus.csv), linhas 10, 13 e 19): as três linhas classificam `tipo_de_prova = estudo_comparado` com `prova_testou = o problema` (o que resulta corretamente no grau **`fraca`**). Contudo, Morais 2026 (Medida 9) e Lowe 2021 (Medidas 12 e 18) são estudos observacionais de série temporal/espaço-temporal, não estudos comparados de intervenção. Não altera o relatório nem nenhum grau; ajustar a categoria interna em revisão futura.
- **[N-M3] Limites estruturais de `testar.py` evidenciados pelos 3 (+1) erros novos da auditoria** ([`scripts/sprint3/e_acao/testar.py`](../../scripts/sprint3/e_acao/testar.py), linhas 207, 246–250 e 261): o teste não captura (i) troca de ordem entre dois números no mesmo trecho quando ambos constam de `afirmacoes.csv` (`modo=numeros` usa `set`), (ii) remoção de `(imprensa)` em linhas jornalísticas sem código `[E-nn]`, (iii) promoção indevida de licença `condicionado` para `confirmado` em `FONTES_SPRINT3.md` e (iv) inversão qualitativa sem números (ex.: segurança do ventilador). Não exige retrabalho imediato, mas documenta por que a auditoria humana/independente permanece indispensável.
- **[N-M4] Adjetivação *"parte de um 2025 baixo no estado"* sem série estadual na NI 15/2026** ([`reports/008-o-que-fazer-no-calor.md`](../008-o-que-fazer-no-calor.md), linha 105; [`data/sprint3/e_acao/afirmacoes.csv`](../../data/sprint3/e_acao/afirmacoes.csv), `T-53`): a NI 15/2026 fornece os números de 2025 no Ceará (`5.310` casos SE 1–49; `1.835` SE 27–49, incidência `19,8/100 mil`) e cita redução prévia no Brasil, mas não traz série plurianual estadual para classificar 2025 como "baixo no estado". Recomenda-se marcar `(INFERIDO)` ou restringir a frase aos números observados (`5.310` e `1.835`). *(Complementarmente, em `T-96`, o trecho no CSV traz `"Protocolo de Calor"` sem `"Novembro de 2026"`, embora a data `9 de novembro de 2026` esteja plenamente confirmada em `for_protocolo.txt` e `orc_linha.txt`.)*

---

## 4. Detalhamento das Verificações da Rodada 2

### Item 1 — B1: Dengue, Separação das Três Previsões e Data do IMDC (`APROVADO_COM_RESSALVA`)
- **Resposta Curta 5 (linhas 20–22):** abre com *"É hora de agir"*, informa a epidemia de dengue no Ceará em 2026, a previsão de temporada epidêmica mais intensa e a alta de `498,6% [E-38]` (`1.835` para `10.984` entre SE 27 e 49), explicitando logo em seguida os limites (dado estadual, não de Fortaleza; não quantifica 2027; não prova causalidade do El Niño). Tom equilibrado, sem falsa segurança nem alarmismo.
- **Tabela "Dengue: três previsões que não devem ser misturadas" (linhas 94–106):** separa com datas, escopos e horizontes exatos:
  1. **NI 10/2026** (`05/07/2026`, dados até `23/06/2026`): El Niño muito forte vs neutro → *"não está previsto efeito agravante"* (`E-12`) no Nordeste; temporada pode superar 2025 no Ceará; não é a mais recente.
  2. **NI 15/2026** (`14/12/2026`): epidemia no Ceará em 2026; usa nota técnica de novembro/2026 (`06/2026`, versão 20/11/2026) prevendo *"temporada epidêmica mais intensa"* (`E-39`) no estado; horizonte **limitado à semana 4 de 2027** (`E-40`), sem extrapolação à temporada inteira e sem projeção para Fortaleza.
  3. **Modelo IMDC**: `866 mil` casos no Brasil (`569 mil` a `1,6 milhão`), temporada `2026/2027`, sem El Niño.
- **Referência ao rascunho 007 (linha 106):** verificada contra [`reports/007-chuva-e-dengue-2027.md`](../007-chuva-e-dengue-2027.md) (linhas 16, 65 e 146): de fato, 0 de 49 semanas ultrapassaram o limite epidêmico da SMS em Fortaleza em 2026 e nenhum documento projeta casos para a capital; corretamente sinalizado como *"ainda em auditoria"* e *"não é garantia para 2027"*.
- **Conferência da divergência de data do IMDC (outubro vs novembro):**
  - `data/sprint3/e_acao/raw/.../ms_ni15.pdf` (pp. 4 e 7): cita literalmente *"outubro/2026, conforme Relatório IMDC (0059832226)"* e *"Infodengue; Fiocruz; FGV, out. 2026"*.
  - `data/sprint3/d_dengue/raw/20261229T190116Z/imdc_relatorio_2026.pdf` (publicação pública Zenodo `24008622`): capa datada de **`6 de Novembro de 2026`** (p. 1), trazendo na p. 2 exatamente **`866 mil casos prováveis no Brasil`** (`569 mil e 1,6 milhão`, IC 80%) e na p. 12 **`19.376`** casos previstos para o Ceará contra `19.936` na temporada anterior.
  - Portanto, trata-se da **mesma modelagem** referenciada em versão SEI de outubro/2026 pela NI 15 e publicada em 06/11/2026 no Zenodo (ver `N-M1`).

### Item 2 — B2 a B4: Fontes, Graus das 19 Medidas e Licença do ERA5 (`APROVADO`)
- **B2:** conferido em `dn_emerg.txt` — linha *Estado e Funceme* (`PROMETIDO`) totalmente lastreada (`T-36`).
- **B3 (comparação das 19 medidas com `graus.csv` e a definição):**
  - `fraca` (16 medidas): **1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 16, 17, 18** — todas consistentes com `prova_testou ∈ {nada, o problema, parte da medida}` ou `tipo_de_prova` sem comparação da própria medida.
  - `moderada` (2 medidas): **3** (`norma_obrigatoria` NR-9 + `a medida`) e **14** (`estudo_comparado` Das 2025 + `a medida`, restrita explicitamente à temperatura interna).
  - `forte` (1 medida): **19** (`ensaio_com_sorteio` Utarini 2021 + `a medida`, com título corrigido para *"Método Wolbachia, se a avaliação técnica aprovar"* e ressalva de validade externa).
  - Todas as 19 medidas coincidem 100% entre `reports/008-o-que-fazer-no-calor.md` e `data/sprint3/e_acao/graus.csv` (ver nota menor `N-M2`).
- **B4 (`ERA5` e CKAN em `FONTES_SPRINT3.md`):**
  - `lic_era5_stac.json` (coletado em `20261229T193701Z`, 8.258 bytes, SHA-256 `db396f918b61...`) contém `"license":"CC-BY-4.0"`, justificando **`confirmado`** exclusivamente para **ERA5, baixado do Copernicus (CDS)**, com link para a licença integral SPDX (`CC-BY-4.0`). **ERA5, via Open-Meteo** está corretamente separado como **`condicionado`** (uso não comercial na API gratuita).
  - Na Seção 3 (CKAN), `equipe-saude-da-familia-fortaleza` (`cc-by-sa`, `condicionado`) e `equipe_saude_familia` (`vazio`, `não encontrado`) estão corretamente distinguidos, sem a falsa divergência da R1.

### Item 3 — R5: PLAC 2020 (`APROVADO_COM_RESSALVA`)
Varredura completa das **36 páginas do PDF** (`for_plac_seuma.pdf`, 70 páginas impressas, dezembro/2020, Prefeitura de Fortaleza + ICLEI):
- **Meta de `20 m²/hab` até 2030:** localizada literalmente no **Eixo 6.4 Resiliência, META R.1 / Objetivo X** (PDF p. 26 / p. impressa 50–51): *"ampliando a área verde da cidade de **17,33 m2/hab em 2017 para 20 m2/hab até 2030 e 26,48 m2 até 2040**"* (e repetida no Anexo IV, Tabela 5, PDF p. 35 / p. impressa 69).
- **Definição e fonte:** na justificativa do Eixo 6.4 (PDF p. 25 / p. impressa 49), consta apenas descrição qualitativa (*"vegetação urbana, parques, praças, largos e jardins"*) e menção ao Fortaleza 2040 (`21%` coberta por áreas verdes, ZPAs ou UCs). **Não há fórmula, critério de inclusão (ex.: UCs/APPs/vegetação privada) nem fonte citada para o valor de base `17,33 m²/hab` (2017)** em todo o documento.
- **Natureza jurídica:** na Seção 2.1 (PDF p. 8 / p. impressa 14), o PLAC declara-se *"documento de planejamento estratégico de curto, médio e longo prazo"*. Trata-se de **meta de política pública**, não de obrigação legal nem "piso legal". Ver ressalva **`N-R1`**.
- **Demais promessas citadas no Report #008:** todas conferem no PDF:
  - *"alerta de risco climático até 2024"* → **META R.3** (PDF p. 27 / p. impressa 53).
  - *"mapa de calor público"* → **META R.1 Detalhamento** (PDF p. 26 / p. impressa 51).
  - *"Plano de Adaptação aprovado até 2022 e planos por setor até 2024"* → **META R.4 / Ações XII.A e XII.B** (PDF p. 28 / pp. impressas 54–55, detalhando aprovação *"na Câmara Municipal"*).
  - **Direitos autorais:** PDF p. 2 / p. impressa 3 confirma *"Todos os direitos reservados"* (ICLEI e Prefeitura de Fortaleza; reprodução apenas mediante solicitação), corretamente registrado em `FONTES_SPRINT3.md` como **`condicionado`**.

### Item 4 — R9 e Demais Relevantes no Original (`APROVADO`)
- **R9 (Ventilador):** todas as faixas e orientações do bloco **Ventilador: ajuda, mas não basta** (linhas 352–359) foram conferidas literalmente em `raw/20261229T193701Z/who_calor_dicas.txt` (`< 40 °C`, `> 35 °C`, `< 32 °C` dia / `< 24 °C` noite, `2–3 horas`, pele úmida, bebês / >60 anos / doentes crônicos), acrescidas do alerta operacional sobre não depender apenas do ventilador para vulneráveis e medir a temperatura do ar **dentro** de salas de contêiner/telha fina, separando temperatura do ar de UTCI.
- **`R1–R8`, `M1–M4`, `M6`:** todos verificados nas respectivas fontes primárias (`for_utci_rel.pdf`, `for_protocolo.pdf`, `hk_labour.pdf`, `dn_emerg.txt`, `orc_metodologia.txt`, `lic_noaa_oni6.txt`, `rio_niteroi_livro.pdf`), conforme detalhado na Seção 2.

### Item 5 — Testes: 3 Erros Reproduzidos + 3 (+1) Erros Novos (`APROVADO_COM_RESSALVA`)
Testes executados pela auditoria em cópia isolada fora do repositório (`scratch/r2_test_sandbox`, removida ao fim da execução), rodando `uv run testar.py`:

| Caso | Tipo | Mutação Plantada na Cópia Temporária | Saída de `testar.py` | Resultado |
| :--- | :---: | :--- | :---: | :--- |
| **Baseline** | Controle | Cópia fiel dos artefatos da Rodada 2 | `exit 0` (`1617 verificações, 0 falhas`) | Íntegro |
| **Repro #11** | `plantar_erros.py` | Troca limiar OMS `35 °C` → `38 °C` em `008` e `afirmacoes.csv` | `exit 1` (`T-83: número da frase não está no trecho: {'38'}`) | **Detectado** |
| **Repro #14** | `plantar_erros.py` | Infla Medida 9 (`o problema` → `a medida` em `graus.csv`; `fraca` → `moderada` em `008`) | `exit 1` (`medida 9: texto não mostra a prova 'estudo_comparado'`) | **Detectado** |
| **Repro #17** | `plantar_erros.py` | Remove `passou por epidemia de dengue em 2026` da Resposta 5 | `exit 1` (3 falhas: `T-03`, número sem lastro e trava Resposta 5) | **Detectado** |
| **Novo 1A** | Auditoria (novo) | Inverte direção `de 1.835 para 10.984` → `de 10.984 para 1.835` **só em `008`** | `exit 1` (2 falhas: `T-02` + números sem lastro) | **Detectado** |
| **Novo 1B** | Auditoria (novo) | Mesma inversão `10.984 para 1.835` em **`008` e `afirmacoes.csv`** | **`exit 0`** (`1617 verificações, 0 falhas`) | **Escapou** (`modo=numeros` compara `set`, não ordem) |
| **Novo 2** | Auditoria (novo) | Remove `(imprensa)` de *Bebedouros públicos* (linha jornalística sem `[E-nn]`) | **`exit 0`** (`1617 verificações, 0 falhas`) | **Escapou** (regra só verifica linhas com `[E-nn]`) |
| **Novo 3** | Auditoria (novo) | Promove `ERA5, via Open-Meteo` de `condicionado` para `confirmado` em `FONTES_SPRINT3.md` | **`exit 0`** (`1617 verificações, 0 falhas`) | **Escapou** (não valida coerência semântica do status) |
| **Novo 4** *(bônus)* | Auditoria (novo) | Inverte segurança no bloco Ventilador (`não deve` → `pode ser a única proteção`) | **`exit 0`** (`1617 verificações, 0 falhas`) | **Escapou** (texto qualitativo sem número fora do CSV) |

### Item 6 — Conferência de Todas as Afirmações Novas Introduzidas na Rodada 2 (`APROVADO_COM_RESSALVA`)
- Confirmados integralmente nas fontes primárias: `NOVO-S3E-38` (`498,6%`, `1.835`→`10.984`, `19.962` vs `5.310`), `NOVO-S3E-39` (*"temporada epidêmica mais intensa"*), `NOVO-S3E-40` (`semana 4 de 2027`), `NOVO-S3E-41` (`11 estações`), `NOVO-S3E-42` (`20 m²/hab até 2030`), lançamento do protocolo em novembro/2026 (`9 de novembro de 2026` em `for_protocolo.txt` e `orc_linha.txt`), mediana mensal por estação (`18` mar, `15` fev, `14` dez) vs dias municipais NC2+ (`25` jan, `24` mar, `24` dez, `21` mai, `20` fev), autocontradição de `for_utci_rel.pdf`, NC5 do painel (`1 dia anterior ≥ 40 °C/4 h`), Hong Kong `Cap. 509`, SCSP em `orc_metodologia.txt`, atualização de planos estaduais e ausência de Fortaleza na lista de `dn_emerg.txt`, referência ao rascunho `007`, orientações de `who_calor_dicas.txt` e novas entradas de licença em `FONTES_SPRINT3.md`.
- Única imprecisão menor: `T-53` (*"parte de um 2025 baixo no estado"*), registrada em **`N-M4`**.

---

## 5. Status Final dos 42 Fatos `NOVO-S3E-01` a `NOVO-S3E-42`

> **Convenção (`FACTS_LOG.md`):** Auditoria = `AUDITADO` | `PENDENTE_VERIFICACAO` | `CONTESTADO`; Jurídico = `NAO_APLICAVEL` | `PENDENTE_REVISAO` *(nenhum fato recebe `LIBERADO` por agente de IA)*. Fatos baseados apenas em imprensa permanecem **`PENDENTE_VERIFICACAO`** (Regra 5 de `SQUAD_ARCHITECTURE.md`). **Resumo:** **34 `AUDITADO`** e **8 `PENDENTE_VERIFICACAO`**.

| ID | Fato (resumo) | Valor | Status Auditoria Final | Status Jurídico Sugerido | Observação Final da Auditoria |
| :--- | :--- | :--- | :---: | :---: | :--- |
| `NOVO-S3E-01` | Dias NC2+ na simulação piloto (set/2025–ago/2026, 362 válidos) | 181 dias | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`for_protocolo` p. 32; `for_utci_rel` p. 3); nota de 11 estações incorporada. |
| `NOVO-S3E-02` | Dias NC3+ na mesma simulação | 78 dias | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (21,5% de 362; 11 estações). |
| `NOVO-S3E-03` | Dias NC2+ com gatilho 38,5 °C / 4 h | 132 dias | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (36,5% de 362; 11 estações). |
| `NOVO-S3E-04` | Horas UTCI ≥ 38 °C em mar–abr (INMET, 5 anos comparáveis) | 73 das 109 horas | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`for_protocolo` pp. 14–16; 77 de 109 em 2020). |
| `NOVO-S3E-05` | Critério NC4 no PDF do protocolo | 2 dias válidos anteriores | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (Tabela 5.2.1, p. 27); autocontradição em `for_utci_rel` documentada. |
| `NOVO-S3E-06` | Critério NC4 no painel público | três dias válidos anteriores | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado em `for_painel.html` (29/12/2026). |
| `NOVO-S3E-07` | Maior UTCI do dia 29/12/2026 até ~15h47 | 42,7 °C | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`for_painel.html`, Aerolândia 10h53, dado preliminar). |
| `NOVO-S3E-08` | Estações no painel de calor | 21 estações | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`for_painel.html`; linha do tempo cita 20). |
| `NOVO-S3E-09` | Limpezas de canais/lagoas concluídas (01/01–29/12/2026) | 135 limpezas | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`orc_canais.html`; registro administrativo). |
| `NOVO-S3E-10` | Limpezas concluídas no mesmo período de 2025 | 268 limpezas | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`orc_canais.html`; -49,6%). |
| `NOVO-S3E-11` | Canais e lagoas com prazo vencido (de 235) | 55 recursos | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`orc_canais.html`; não é vistoria de risco). |
| `NOVO-S3E-12` | Efeito de El Niño muito forte na dengue no Nordeste (NI 10/2026) | não está previsto efeito agravante | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`ms_ni10.pdf`, 05/07/2026, dados até 23/06/2026); vinculado à NI 15/2026. |
| `NOVO-S3E-13` | Previsão de dengue Brasil 2026/2027 (IMDC citado na NI 15/2026) | 866 mil casos | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`ms_ni15.pdf` p. 5 e `imdc_relatorio_2026.pdf` p. 2; IC 569 mil–1,6 mi; versão SEI out/2026 vs Zenodo 06/11/2026, `N-M1`). |
| `NOVO-S3E-14` | Aumento de casos prováveis de dengue no Nordeste (SE 27–49) | 51% | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`ms_ni15.pdf` pp. 3 e 7); complementado por `NOVO-S3E-38` (Ceará). |
| `NOVO-S3E-15` | Chance de El Niño forte ou muito forte jan–mar/2027 (NOAA) | 81% ou mais | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`noaa_enso`, 10/12/2026); ajuste `M4` aplicado. |
| `NOVO-S3E-16` | Chance de El Niño muito forte dez/2026–fev/2027 (INPE) | 79% | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`inpe_painel.pdf`, Painel nº 6, nov/2026). |
| `NOVO-S3E-17` | Meta de ovitrampas em Fortaleza a partir de 2026 | 800 unidades | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`for_contarbo26.pdf`; meta de plano). |
| `NOVO-S3E-18` | Pontos Estratégicos contra *Aedes* em Fortaleza | 1.788 pontos estratégicos | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`for_contarbo26.pdf`, seção 10.1.7). |
| `NOVO-S3E-19` | Ônibus com problema de ar (em 248 vistoriados, 14–16/12/2026) | 29 ônibus | **`PENDENTE_VERIFICACAO`** | `PENDENTE_REVISAO` | Imprensa apenas (`dn_onibus`); sem relatório primário da Etufor. |
| `NOVO-S3E-20` | Frota de ônibus climatizada em mar/2026 | 80% | **`PENDENTE_VERIFICACAO`** | `PENDENTE_REVISAO` | Imprensa apenas (`op_onibus`); difere de >75% em nov/2026 (`gc_onibus`). |
| `NOVO-S3E-21` | Escolas municipais com ao menos 1 sala climatizada | 92% | **`PENDENTE_VERIFICACAO`** | `PENDENTE_REVISAO` | Imprensa apenas (`gc_aulas`); sem inventário primário da SME. |
| `NOVO-S3E-22` | Plantio anunciado no Refloresta Fortaleza (fev–mai/2027) | 28,8 mil | **`PENDENTE_VERIFICACAO`** | `PENDENTE_REVISAO` | Imprensa apenas (`dn_arvores`); promessa sem ato oficial. |
| `NOVO-S3E-23` | Valor anunciado para plantio e manutenção | R$ 4 milhões | **`PENDENTE_VERIFICACAO`** | `PENDENTE_REVISAO` | Imprensa apenas (`dn_arvores`); sem fonte orçamentária oficial. |
| `NOVO-S3E-24` | Prazo dos planos setoriais do Decreto 16.752 | 20 dias | **`PENDENTE_VERIFICACAO`** | `PENDENTE_REVISAO` | Imprensa apenas (`dn_pai`); texto original no DOM não lido (bloqueio anti-bot). |
| `NOVO-S3E-25` | Municípios em emergência no decreto estadual (13/11/2026) | 65 cidades | **`PENDENTE_VERIFICACAO`** | `PENDENTE_REVISAO` | Imprensa apenas (`dn_emerg`); observação corrigida (`Fortaleza não aparece na lista`). |
| `NOVO-S3E-26` | RR dengue em áreas muito urbanizadas, 4 meses após seca (Brasil) | 1,60 | **`AUDITADO`** | `NAO_APLICAVEL` | Confirmado (`PMID 33838736`, Lowe 2021; IC 95% 1,33–1,92; CC BY 4.0). |
| `NOVO-S3E-27` | Mortes evitadas/ano em Ahmedabad após HAP | 1.190 | **`AUDITADO`** | `NAO_APLICAVEL` | Confirmado (`PMC6236972`, Hess 2018; IC 95% 162–2.218; CC BY). |
| `NOVO-S3E-28` | Lesão renal em cortadores de cana (Nicarágua, H1→H4) | 21% | **`AUDITADO`** | `NAO_APLICAVEL` | Confirmado (`PMID 40803826`, Hansson 2025; caiu a 1%, *p*<0,01; sem controle). |
| `NOVO-S3E-29` | Queda média de temperatura interna com tinta refletiva | 1,69 °C | **`AUDITADO`** | `NAO_APLICAVEL` | Confirmado (`PMID 40687959`, Das 2025; IC 95% -3,35 a -0,02 °C; CC BY). |
| `NOVO-S3E-30` | Queda de pupas (PPI) com cortinas e tampas LLIN (Colômbia) | 71% | **`AUDITADO`** | `NAO_APLICAVEL` | Confirmado (`PMID 25604762`, 2015; vs 25% controle, *p*=0,01; desfecho entomológico). |
| `NOVO-S3E-31` | Estudos em que só alerta não mudou comportamento | oito estudos | **`AUDITADO`** | `NAO_APLICAVEL` | Confirmado (`PMID 23564031`, Toloo 2013; revisão de 15 artigos). |
| `NOVO-S3E-32` | Pausa mínima/hora em trabalho pesado a WBGT 33 °C (Singapura) | 15 minutos | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`sg_mom`, efetivo 1º/12/2026). |
| `NOVO-S3E-33` | Gatilho do NC5 no Rio de Janeiro (Índice de Calor) | 44 °C | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`rio_niteroi_livro.pdf`, p. 8; CC BY-NC 4.0). |
| `NOVO-S3E-34` | Redução de dengue confirmada com Wolbachia (Yogyakarta) | 77,1% | **`AUDITADO`** | `NAO_APLICAVEL` | Confirmado (`PMID 34107180`, Utarini 2021; IC 95% 65,3–84,9%). |
| `NOVO-S3E-35` | Custo anunciado por ônibus climatizado novo | R$ 850 mil | **`PENDENTE_VERIFICACAO`** | `PENDENTE_REVISAO` | Imprensa apenas (`op_onibus`); sem fonte contratual/oficial. |
| `NOVO-S3E-36` | Resfriamento médio modelado com 30% árvores (Europa) | 0,4 °C | **`AUDITADO`** | `NAO_APLICAVEL` | Confirmado (`PMID 36736334`, Iungman 2023; 93 cidades europeias). |
| `NOVO-S3E-37` | Dias sob resposta NC2+ com regra de manutenção (em 362) | 240 dias | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`for_protocolo` p. 32; 66,3%, 11 estações); trecho em `evidencias.csv` ampliado (`M2`). |
| `NOVO-S3E-38` | Aumento de casos prováveis de dengue no Ceará (SE 27–49, 2026 vs 2025) | 498,6% | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`ms_ni15.pdf`, Anexo I, p. 7: `10.984` vs `1.835`; ano SE 1–49: `19.962` vs `5.310`; dado estadual). |
| `NOVO-S3E-39` | Previsão qualitativa para dengue no Ceará (NI 15/2026 / NT 06/2026) | temporada epidêmica mais intensa | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`ms_ni15.pdf`, item 4.2, p. 4); estadual, sem número novo de casos. |
| `NOVO-S3E-40` | Horizonte das projeções atualizadas da NI 15/2026 | semana 4 de 2027 | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`ms_ni15.pdf`, item 4.6, p. 5); não extrapolável para toda a temporada. |
| `NOVO-S3E-41` | Estações usadas na simulação dos níveis de calor | 11 estações | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`for_utci_rel.pdf`, pp. 3 e 7; 96.360 horas; rede atual de 20–21). |
| `NOVO-S3E-42` | Meta de área verde do PLAC (2020) | 20 m² por habitante até 2030 | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`for_plac_seuma.pdf`, pp. 50–51 e 69 impressas). **Ressalva (`N-R1`):** meta de política estratégica (não obrigação/piso legal); ponto de partida `17,33 m²/hab (2017)` sem fonte ou metodologia de cálculo no PDF; todos os direitos reservados (ICLEI/Prefeitura). |

---

## 6. Rastreabilidade e Integridade

- **Verificação da suíte:** `uv run scripts/sprint3/e_acao/testar.py` executado em modo leitura → **`1617 verificações, 0 falhas`** (`exit 0`).
- **Scripts e saídas independentes gravados fora do repositório** (`scratch/` da sessão de auditoria): `r2_inspect.py`, `r2_deep_verify.py`, `r2_plac_extract.txt`, `r2_imdc_and_manifest.txt` e `r2_deep_verify_out.txt` (sandbox de testes de mutação removido após execução).
- **Integridade do repositório:** somente [`reports/auditoria/AUDIT_S3E_R2.md`](AUDIT_S3E_R2.md) foi criado nesta rodada; nenhum arquivo auditado ou de outro worker foi modificado e nenhum comando `git` de escrita foi executado.

# Laudo de Auditoria de Dados — Sprint 3-E (O que fazer nos próximos casos)

> **Papel:** Equipe de Auditoria de Dados (independente)  
> **Data da auditoria:** 2026-12-29  
> **Objeto auditado:** [`reports/008-o-que-fazer-no-calor.md`](../008-o-que-fazer-no-calor.md), [`docs/legal/FONTES_SPRINT3.md`](../../docs/legal/FONTES_SPRINT3.md), [`reports/facts/propostas/S3E.md`](../facts/propostas/S3E.md), `scripts/sprint3/e_acao/` e `data/sprint3/e_acao/`.  
> **Veredito Geral:** **`REPROVADO`** *(4 achados bloqueantes objetivos e de correção direta; reexecutar o Audit Gate após as correções antes de encaminhar ao Legal Gate e promover fatos ao `FACTS_LOG.md`).*

---

## 1. Resumo Executivo e Vereditos por Item

A entrega da frente S3-E apresenta boa arquitetura de rastreabilidade (`manifesto_coleta.json` com SHA-256 íntegro, `evidencias.csv`, suíte `testar.py` com **828 verificações e 0 falhas**), tom técnico não acusatório, ausência de dados pessoais (PII) e de partidarismo nos entregáveis, e **confirmou com precisão** os achados mais sensíveis do documento — em especial as divergências reais entre o PDF do Protocolo de Calor e Saúde e o painel público municipal, bem como os registros de limpeza de canais e lagoas.

Contudo, a auditoria independente identificou **4 defeitos bloqueantes** que impedem a aprovação nesta rodada:

1. **[B1 — Item 7] Distorção e omissão crítica sobre dengue no Ceará frente às NI 10 e NI 15/2026:** a Resposta Curta 5 mistura dois modelos distintos no singular (*"o modelo que ele cita"*) e adota tom minimizador (*"não para anunciar epidemia"*) omitindo que a **própria NI 15/2026** (item 3.6, item 4.2 e Anexo I, p. 7) registra que o **Ceará passou por epidemia de dengue em 2026**, teve salto de **+498,6%** entre as SE 27 e 49 (10.984 vs 1.835 casos — a maior alta percentual do país) e prevê literalmente **"temporada epidêmica mais intensa"** no Ceará.
2. **[B2 — Item 4] Afirmação factual sem lastro nos arquivos coletados:** na tabela "Prometido, em execução ou executado com prova" (linha *Estado e Funceme*, coluna `PROMETIDO`), a afirmação **`"Prognóstico da chuva em janeiro e plano estadual de Defesa Civil em 2027 (imprensa)"`** tem **zero ocorrências** em toda a base `data/sprint3/e_acao/raw/`.
3. **[B3 — Item 5] Inflação sistemática do grau de evidência em 7 de 19 medidas:** as Medidas **2, 9, 12, 13, 15, 16 e 18** recebem o rótulo inicial **`moderada`** em desacordo com a definição metodológica do próprio report (avaliando a causa do problema, o pacote inteiro de outra cidade, um efeito físico genérico ou a exequibilidade de avaliar — inclusive quando a própria frase admite `fraca` para a intervenção); além de justificativa insuficiente na Medida 3 (coorte sem grupo de comparação) e inconsistência entre Medidas 5 e 11 sobre o peso de orientação do Ministério.
4. **[B4 — Item 9] Classificação indevida de `ERA5 (Copernicus)` como `confirmado` e erro factual na tabela CKAN em `FONTES_SPRINT3.md`:** `ERA5` recebeu `confirmado` com base em trecho sem versão nem link do texto da licença (`"Licence CC-BY licence"`, violando a regra da Seção 3 do próprio documento) e apesar de acumular condição não comercial quando acessado pela Open-Meteo; adicionalmente, a tabela CKAN afirma falsamente que `equipe-saude-da-familia-fortaleza` *"Diverge da conferência, que anotou 'sem licença'"* (quando `CONFERENCIA.md` listou corretamente dois datasets distintos).

| Item | Escopo da Verificação | Veredito | Principais Achados |
| :---: | :--- | :---: | :--- |
| **1** | Protocolo de Calor e Saúde: PDF vs painel (5 níveis, limiares, horas, dias e divergências) | **`APROVADO_COM_RESSALVA`** | Divergências apontadas (NC4 com 2 vs 3 dias; nomes trocados; NC5) são **100% reais**. Auditoria descobriu contradição adicional dentro do próprio relatório metodológico UTCI (`for_utci_rel.pdf`, p. 3 vs p. 12) (R1, M1). |
| **2** | Simulação (181/362, 78, 132, 240): Prefeitura vs worker, período e cobertura | **`APROVADO_COM_RESSALVA`** | Todos os 4 números e o período (set/2025–ago/2026) são 100% da Prefeitura. **Ressalva (R2):** report omite que a simulação usou **11 estações** (não 21) e simplifica os meses mais pesados (dez/jan lideram ativações municipais NC2+). `E-37` tem trecho sem contexto (M2). |
| **3** | Limpeza de canais e lagoas (135 vs 268, zero out–dez, 55/235, período e tom) | **`APROVADO`** | Todos os números, somas mensais e o mesmo período (01/01–29/12 nos dois anos; `-49,6%`) confirmados. Tom não acusatório, com ressalva explícita de registro administrativo. |
| **4** | Texto sem código `E-nn` (cidades, Montreal, NRs, ventilador, OMS, Austin, Colômbia, Yogyakarta e demais afirmações) | **`REPROVADO`** | Fontes internacionais, NRs, OMS e estudos conferem no essencial, mas há **afirmação sem lastro algum** no manifesto (B2), simplificação jurídica em Hong Kong (R3), omissão da lista dos 65 municípios já presente em `dn_emerg` (R4) e nuances menores (M3, M4). |
| **5** | Grau de evidência das 19 medidas vs definição do próprio report | **`REPROVADO`** | **7 medidas (2, 9, 12, 13, 15, 16, 18)** têm grau `moderada` alto demais ou deslocado da intervenção; justificativa incompleta na Medida 3 e inconsistência entre Medidas 5 e 11 (B3). |
| **6** | Rebusca de 6 itens marcados como "Não encontrado" | **`APROVADO_COM_RESSALVA`** | 5 de 6 confirmados não encontrados/bloqueados (DOM bloqueia bot; Querido Diário/ACFor falham por SSL; Arboviroses 2027 retorna HTTP 404). **Porém o PLAC (36 p., 16,45 MB) foi localizado em HTTP 200 no próprio servidor da SEUMA** já usado pelo worker (R5); contexto de descarte de tarifa de contingência na Cagece/SRH omitido (M5). |
| **7** | Marcação de imprensa em todo o texto + coerência da Resposta Curta 5 e "motivo para se preparar" com NI 10 e 15/2026 | **`REPROVADO`** | **Omissão grave dos +498,6% e epidemia do Ceará na NI 15/2026** e mistura de modelos no singular na Resposta 5 (B1). Faltou marcação `(imprensa)` em **6 passagens** no corpo do report (R6). |
| **8** | Responsáveis: competência atribuída a cada órgão certa ou marcada como provável | **`APROVADO_COM_RESSALVA`** | Maioria coerente, mas omite a **SCSP** já nomeada em `orc_metodologia.txt` (Medida 10/Pergunta 4), atribui sombra nas paradas só a Etufor/empresas sem `(provável)` (Medida 8), omite `(provável)`/Fiocruz na Medida 19 e omite Defesa Civil nas Medidas 9 e 15 (R7). |
| **9** | `FONTES_SPRINT3.md`: licenças, trechos nos links e status `confirmado` vs `condicionado` | **`REPROVADO`** | `ERA5` marcado `confirmado` sem versão/texto da licença e ignorando restrição Open-Meteo (B4); falsa alegação de divergência com `CONFERENCIA.md` no CKAN (B4); link movido/obsoleto em `NOAA: ONI` e conflito interno de copyright em `gov.br/saude` (R8); licenças existentes não registradas no manifesto para `rio_niteroi_livro` e `hk_labour` (M6). |
| **10** | Orientação médica individual, PII, partidarismo, acusação e risco de dano operacional | **`APROVADO_COM_RESSALVA`** | Zero orientação médica individual, zero PII nos entregáveis, zero partidarismo e zero acusação. **Ressalvas de segurança (R9):** nuance fisiológica do ventilador abaixo de 40 °C (idosos/desidratação/contêineres) e risco de complacência em dengue (ligado a B1); isolamento da camada `raw/` (M7). |

---

## 2. Registro Estruturado de Achados

### Achados Bloqueantes

#### [B1] Distorção na Resposta Curta 5 e omissão grave dos dados do Ceará na NI 15/2026
- **Gravidade:** `bloqueante`
- **Local:** [`reports/008-o-que-fazer-no-calor.md`](../008-o-que-fazer-no-calor.md) — Resposta Curta 5 (linhas 20–21), "O que contraria a ideia inicial" (linha 25) e Medida 11 (linhas 225–227); [`reports/facts/propostas/S3E.md`](../facts/propostas/S3E.md) (`NOVO-S3E-12` e `NOVO-S3E-14`).
- **Evidência:**
  1. A Resposta Curta 5 afirma: *"O Ministério da Saúde prevê uma temporada mais intensa no Ceará, mas **o modelo que ele cita** não prevê piora por causa do El Niño no Nordeste. É motivo para se preparar, não para anunciar epidemia."* A frase mistura dois documentos e três modelagens distintas: (a) **NI 10/2026** (05/07/2026, item 4.3, p. 3), baseada no Relatório 01/26 do Infodengue (jun/2026), que comparou super El Niño vs cenário neutro e disse *"Para as Regiões Nordeste e Centro-Oeste não está previsto efeito agravante"*; (b) **NI 15/2026** (14/12/2026, item 4.2, p. 4), baseada na **Nota Técnica 06/2026** (nov/2026, horizonte **apenas até a SE 4 de 2027**, item 4.6), que prevê *"uma **temporada epidêmica mais intensa** nos estados do Rio Grande do Norte, **Ceará** e Bahia"*; e (c) o modelo **IMDC 2026** (out/2026, 866 mil casos no Brasil, item 4.5), que **não incorpora** o El Niño.
  2. O report cita apenas a alta de **51% no Nordeste** (SE 27–49, `E-14`), omitindo que a **mesma NI 15/2026** informa expressamente no item 3.6 (p. 2) que **"Ceará e Pernambuco também passaram por epidemia de dengue ao longo de 2026"** e traz no **Anexo I, Tabela 1 (p. 7)** que o **Ceará** passou de 5.310 para **19.962 casos prováveis** (SE 1–49) e saltou **+498,6%** no segundo semestre (SE 27–49: **10.984 vs 1.835 casos**, a maior variação percentual de todas as UFs do Brasil; chikungunya no CE também subiu **+69,5%**).
  3. Embora a conclusão *"motivo para se preparar"* esteja alinhada ao item 6.2 da NI 15/2026 (*"a perspectiva de El Niño deve ser considerada um sinal para antecipar as medidas de preparação, e não uma estimativa precisa do número de casos"*), omitir a epidemia de 2026 e os +498,6% no Ceará distorce a leitura do risco e pode induzir complacência.
- **Correção pedida:** Reescrever a Resposta Curta 5, o primeiro bullet de "O que contraria" e a Medida 11 para: (i) distinguir explicitamente as modelagens e datas da NI 10/2026 (jun/2026) e da NI 15/2026 (out–nov/2026, com horizonte até SE 4/2027); (ii) incluir os dados oficiais do Ceará na NI 15/2026 (+498,6% nas SE 27–49; epidemia em 2026; previsão de *"temporada epidêmica mais intensa"* no estado); e (iii) manter a cautela correta de que o dado é estadual (não específico de Fortaleza) e de que o El Niño não fornece previsão quantitativa local, mas exige preparação imediata.

#### [B2] Afirmação factual sem nenhum lastro nos arquivos coletados (`Estado e Funceme`)
- **Gravidade:** `bloqueante`
- **Local:** [`reports/008-o-que-fazer-no-calor.md`](../008-o-que-fazer-no-calor.md) — tabela "Prometido, em execução ou executado com prova", linha **Estado e Funceme**, coluna `PROMETIDO` (linha 85).
- **Evidência:** A célula afirma: **`"Prognóstico da chuva em janeiro e plano estadual de Defesa Civil em 2027 (imprensa)"`**. Varredura completa em todos os arquivos baixados no `manifesto_coleta.json` (`data/sprint3/e_acao/raw/`) retornou **0 ocorrências** de "prognóstico da chuva em janeiro" e **0 ocorrências** de "plano estadual de Defesa Civil em 2027". O arquivo `dn_emerg.txt` (Diário do Nordeste, 13/11/2026) menciona apenas *"a Funceme deverá manter o acompanhamento permanente... atualizando o prognóstico"* e *"Atualização dos planos de contingência e dos protocolos de atuação dos órgãos estaduais competentes"*, sem citar janeiro nem plano estadual de Defesa Civil em 2027.
- **Correção pedida:** Remover a afirmação sem lastro ou coletar a fonte primária/jornalística correspondente com registro no `manifesto_coleta.json`, adequando o texto exatamente ao que consta na fonte guardada.

#### [B3] Inflação sistemática do grau de evidência em 7 de 19 medidas (além de inconsistências nas Medidas 3, 5 e 11)
- **Gravidade:** `bloqueante`
- **Local:** [`reports/008-o-que-fazer-no-calor.md`](../008-o-que-fazer-no-calor.md) — seção "O que fazer, por prazo", definição (linha 115) e Medidas **2, 3, 5, 9, 11, 12, 13, 15, 16 e 18** (linhas 121–336).
- **Evidência:** O próprio report define: **forte** = *"ensaio com sorteio ou vários estudos bons no mesmo sentido, para o resultado citado"*; **moderada** = *"estudo com comparação ou regra técnica bem apoiada"*; **fraca** = *"estudo pequeno, modelo, prática de outra cidade ou lógica sem teste"*. Em desconformidade com essa régua:
  - **Medida 2 (Contato com quem corre mais risco):** marcada `moderada` citando Montreal (plano completo em clima frio), mas a própria frase admite *"não achei teste do contato isolado"*. Deve ser **`fraca`** para a medida isolada.
  - **Medida 9 (Rever o gatilho antes de março):** marcada `moderada` citando Morais 2026 (estudo observacional de mortalidade no Rio), que não testa recalibração de gatilhos; a própria frase admite *"O gatilho certo para Fortaleza é desconhecido"*. Deve ser **`fraca`** (ou `moderada` estritamente como regra técnica OMS/WMO de calibração, não baseada em Morais 2026).
  - **Medida 12 (Plano de água para seca/mosquito):** começa com `moderada` citando associação ecológica seca–dengue (Lowe 2021), enquanto admite `fraca para o efeito do pacote`. O grau principal da medida (validado pelo `testar.py`) deve refletir a **intervenção**, não o diagnóstico do problema: **`fraca`**.
  - **Medida 13 (Plantar com plano de rega):** começa com `moderada` citando que sombra reduz >10 °C (OMS), o que mede efeito físico de sombra já existente, não a efetividade de plantio com rega em seca. Deve ser **`fraca`**.
  - **Medida 15 (Avaliar o primeiro ano do protocolo):** marcada `moderada` (*"Montreal mostra que o método é possível"*), confundindo exequibilidade estatística (em série de 8 anos!) com evidência de impacto da avaliação de 1 ano (que o próprio report diz poder ser inconclusiva). Regra de boa gestão sem teste de impacto deve ser **`fraca`** (como na Medida 6).
  - **Medida 16 (Regra de calor nos contratos):** começa com `moderada` (herdando água/sombra/pausa) quando admite `fraca para cláusula de contrato`. A intervenção da Medida 16 é a cláusula contratual: deve iniciar com **`fraca`**.
  - **Medida 18 (Água regular e drenagem):** começa com `moderada` (associação observacional falta d'água–dengue) quando admite `fraca para o efeito das obras aqui`. Deve iniciar com **`fraca`**.
  - **Medida 3 (Água, sombra e pausa):** marcada `moderada` justificando apenas com Hansson 2025 (Nicarágua), que é coorte antes-e-depois **sem grupo de comparação** (além de sem sorteio); para manter `moderada`, deve apoiar-se explicitamente em **regra técnica ocupacional bem apoiada** (NR-9/NHO-06/OMS/fisiologia térmica), não apenas em Hansson 2025.
  - **Inconsistência Medidas 5 vs 11:** a Medida 5 recebeu `fraca` mesmo sendo orientação do Ministério da Saúde, enquanto a Medida 11 recebeu `moderada` apenas por ser *"orientação do Ministério"*.
- **Correção pedida:** Rebaixar para **`fraca`** o grau principal das Medidas **2, 9, 12, 13, 15, 16 e 18** (preservando no texto a distinção entre evidência do problema/componente e evidência da medida); explicitar a base de regra técnica ocupacional na Medida 3; e padronizar o critério para "orientação do Ministério" entre as Medidas 5 e 11.

#### [B4] `FONTES_SPRINT3.md`: `ERA5` classificado como `confirmado` sem base suficiente e falsa divergência no CKAN
- **Gravidade:** `bloqueante`
- **Local:** [`docs/legal/FONTES_SPRINT3.md`](../../docs/legal/FONTES_SPRINT3.md) — Seção 1 (item 1, linha 14), Seção 2 (linha **ERA5 (Copernicus)**, linha 32) e Seção 3 (linha **Equipes Saúde da Família**, linha 55).
- **Evidência:**
  1. **ERA5 (`confirmado` indevido):** o arquivo HTML coletado pelo worker (`lic_era5.html`) contém apenas a expressão `"Licence CC-BY licence"`, **sem versão (4.0) e sem link do texto integral da licença**. Na Seção 3 do mesmo documento, o worker fixou a regra de que *"Nenhum cadastro informa a versão da licença ou o link do texto. Por isso o melhor status aqui é 'condicionado'"* — regra violada no caso do ERA5. Adicionalmente, a própria coluna "Atribuição e condição" alerta: *"Pela Open-Meteo, valem também as regras dela"* (uso **não comercial** na API gratuita). A auditoria verificou ao vivo o endpoint STAC oficial do CDS (`https://cds.climate.copernicus.eu/api/catalogue/v1/collections/reanalysis-era5-single-levels`), que de fato informa `"license": "CC-BY-4.0"` e link SPDX `https://spdx.org/licenses/CC-BY-4.0` — porém isso não foi coletado pelo worker e só vale para download direto do CDS, não via Open-Meteo gratuita.
  2. **Falsa divergência com `CONFERENCIA.md`:** a linha **Equipes Saúde da Família** (`equipe-saude-da-familia-fortaleza`, licença `cc-by-sa`) afirma **`"**Diverge da conferência**, que anotou 'sem licença'"`**. Conferência direta em [`data/sprint3/triagem/CONFERENCIA.md`](../../data/sprint3/triagem/CONFERENCIA.md) (linhas 24–25) e em `ckan_defciv.json` prova que **não há divergência**: `CONFERENCIA.md` listou separadamente dois datasets distintos — `equipe_saude_familia` (*sem licença*) e `equipe-saude-da-familia-fortaleza` (*`cc-by-sa`*).
- **Correção pedida:** (i) Rebaixar **ERA5** para **`condicionado`** ou desmembrá-lo em duas linhas (como feito com Landsat): *ERA5 via CDS* (`confirmado` somente após coletar e registrar no manifesto o metadado STAC/SPDX com `CC-BY-4.0`) e *ERA5 via Open-Meteo* (`condicionado` à regra não comercial); (ii) remover a alegação incorreta de divergência na linha `equipe-saude-da-familia-fortaleza` e, se desejado, incluir a linha distinta `equipe_saude_familia` como `não encontrado` (vazio).

---

### Achados Relevantes

#### [R1] Contradição interna não documentada no próprio Relatório Metodológico UTCI (`for_utci_rel.pdf`)
- **Gravidade:** `relevante`
- **Local:** [`reports/008-o-que-fazer-no-calor.md`](../008-o-que-fazer-no-calor.md) — "Como funciona o alerta de calor" (linhas 54–56).
- **Evidência:** O report aponta apenas "Dois documentos, duas regras" (PDF do protocolo vs painel). A inspeção visual e textual de `for_utci_rel.pdf` (*Relatório metodológico, análise de sensibilidade e diagnóstico revisado (UTCI)*, nov/2026 — já coletado pelo worker em `raw/20261229T185800Z/`) revela que **o próprio relatório técnico se contradiz na mesma página 3**: o texto corrido descreve NC4 com **2 dias anteriores ≥ 38 °C** e NC5 com a mesma persistência, mas a tabela imediatamente abaixo na **mesma p. 3** usa os nomes e critérios do painel (NC4 com **3 dias anteriores ≥ 38 °C**; NC5 com **1 dia anterior ≥ 40 °C**), enquanto a tabela da **p. 12** mantém os nomes do painel mas retorna aos critérios de **2 dias anteriores ≥ 38 °C** para NC4 e NC5! Além disso, o report diz *"O critério do NC5 também difere"* sem explicar qual é a diferença.
- **Correção pedida:** Registrar essa terceira peça oficial (`for_utci_rel.pdf`) e sua autocontradição (p. 3 texto vs p. 3 tabela vs p. 12 tabela), além de explicitar a diferença do NC5 (2 dias anteriores ≥ 38 °C no PDF vs 1 dia anterior ≥ 40 °C no painel).

#### [R2] Omissão do número de estações na simulação (11 vs 21) e simplificação da sazonalidade na Resposta 3
- **Gravidade:** `relevante`
- **Local:** [`reports/008-o-que-fazer-no-calor.md`](../008-o-que-fazer-no-calor.md) — Resposta Curta 3 (linhas 14–15) e "O gatilho é sensível" (linhas 58–62); [`reports/facts/propostas/S3E.md`](../facts/propostas/S3E.md) (`NOVO-S3E-01` a `03` e `37`).
- **Evidência:**
  1. Logo após informar que a rede tem **21 estações** (ou 20 na linha do tempo), o report apresenta a simulação de set/2025–ago/2026 sem informar que ela foi rodada com apenas **11 estações** (`for_protocolo.pdf` p. 16; `for_utci_rel.pdf` p. 3 e 7, com 96.360 horas, 94,8% válidas, Messejana com 78,7%). Como o disparo municipal exige `≥ 2 estações`, ampliar a rede de 11 para 21 estações tende a **elevar ainda mais** a frequência de dias em alerta.
  2. Na Resposta Curta 3 (*"os meses mais pesados foram fevereiro e março, não dezembro"*), isso vale para a *mediana dos P95* (mar 39,6 °C; fev 39,4 °C) e *mediana de dias ≥4h ≥38 °C por estação* (`for_protocolo.pdf` p. 17: mar 18; fev 15; dez 14). Porém, em **dias municipais com ativação NC2+** (`for_utci_rel.pdf` p. 9), **janeiro (25 dias)**, **março (24)** e **dezembro (24)** superaram maio (21) e fevereiro (20).
- **Correção pedida:** Explicitar que a simulação usou **11 estações** (e o impacto esperado da expansão para 20–21 estações) e precisar na Resposta 3 a diferença entre intensidade mediana por estação (fev–mar) e frequência de dias municipais NC2+ (dez, jan e mar empatados no topo).

#### [R3] Simplificação jurídica sobre o status do guia de Hong Kong
- **Gravidade:** `relevante`
- **Local:** [`reports/008-o-que-fazer-no-calor.md`](../008-o-que-fazer-no-calor.md) — tabela "O que outras cidades fazem", linha **Hong Kong** (linha 103).
- **Evidência:** O texto afirma *"Limite: é orientação, não lei"*. Em `hk_labour.pdf` (Seção 1.2, p. 5), embora as *Guidance Notes* em si sejam diretrizes técnicas não estatutárias, o documento explicita que, sob as *general duty clauses* da **Occupational Safety and Health Ordinance (Cap. 509)**, os empregadores têm **obrigação legal** de realizar avaliação de risco de estresse térmico e adotar medidas adequadas de prevenção.
- **Correção pedida:** Ajustar para *"o guia de pausas é orientação técnica (não lei específica), embora o empregador tenha dever legal geral de prevenir estresse térmico sob a lei ocupacional (Cap. 509)"*.

#### [R4] Alegação de não verificação da lista das 65 cidades apesar de a lista constar no arquivo coletado
- **Gravidade:** `relevante`
- **Local:** [`reports/008-o-que-fazer-no-calor.md`](../008-o-que-fazer-no-calor.md) — tabela, linha **Estado e Funceme** (linha 85); [`reports/facts/propostas/S3E.md`](../facts/propostas/S3E.md) (`NOVO-S3E-25`).
- **Evidência:** Ambos afirmam *"Não verifiquei se Fortaleza está na lista"*. Contudo, o próprio arquivo `dn_emerg.txt` (linhas 49–113) coletado pelo worker reproduz a lista alfabética completa dos 65 municípios, na qual **Fortaleza não aparece** (consta Caucaia, mas não Fortaleza).
- **Correção pedida:** Atualizar para *"Segundo a lista publicada pela imprensa, Fortaleza não consta entre os 65 municípios; confirmação pendente no decreto original do DOE"*.

#### [R5] PLAC marcado como "não obtido (erro no site)", mas acessível em HTTP 200 no servidor oficial da SEUMA
- **Gravidade:** `relevante`
- **Local:** [`reports/008-o-que-fazer-no-calor.md`](../008-o-que-fazer-no-calor.md) — tabela, linha **Plano de ação climática (PLAC)** (linha 84) e seção "Limites" (linha 386).
- **Evidência:** O worker tentou apenas duas URLs no domínio do ICLEI (`americadosul.iclei.org`, HTTP 409) e concluiu *"Documento original não obtido (erro no site)"*. Em busca independente desta auditoria, o PDF oficial integral do **Plano Local de Ação Climática da Cidade de Fortaleza (2020)** — 36 páginas, 16.454.316 bytes — respondeu **HTTP 200** em `https://urbanismoemeioambiente.fortaleza.ce.gov.br/images/urbanismo-e-meio-ambiente/infocidade/mudancas-climaticas/plano_local_de_acao_climatica_de_fortaleza_2020.pdf` (mesmo host de onde o worker já havia baixado `for_adapt.pdf` e `for_arboriz26.pdf`).
- **Correção pedida:** Coletar o PDF oficial do PLAC no servidor da SEUMA, registrar no `manifesto_coleta.json` e atualizar a linha do PLAC na tabela e a seção Limites.

#### [R6] Omissão da marcação "(imprensa)" em 6 passagens cuja única fonte é jornalística
- **Gravidade:** `relevante`
- **Local:** [`reports/008-o-que-fazer-no-calor.md`](../008-o-que-fazer-no-calor.md):
  1. Linha 83 (tabela, *Bebedouros públicos*): *"Indicação aprovada na Câmara em 15/12/2026"* (`op_bebed`, Opinião CE).
  2. Linha 82 (tabela, *Ônibus*, coluna `EM EXECUÇÃO`): *"Fiscalização da Etufor"* (`dn_onibus`, Diário do Nordeste).
  3. Linha 183 (Medida 7, *Por quê*): *"a secretaria informou que 92% [E-21] das escolas têm ao menos uma sala com ar"* (`gc_aulas`, GCMais).
  4. Linha 194 (Medida 8, *Por quê*): *"a Etufor achou problema em 29 ônibus [E-19] de 248, ou 11,7% dos vistoriados"* (`dn_onibus`, Diário do Nordeste).
  5. Linha 250 (Medida 13, *Por quê*): *"foram anunciadas 28,8 mil [E-22] mudas e árvores"* (`dn_arvores`, Diário do Nordeste — enquanto o *Custo* na linha 255 marca `(imprensa)`).
  6. Linha 388 (seção *Limites*): *"80% [E-20] em março; mais de 75% em funcionamento em novembro"* (`op_onibus` O Povo e `gc_onibus` GCMais).
- **Evidência:** O item 2 do Método (linha 372) promete *"Jornal aparece marcado como 'imprensa'"*. Nos 6 pontos acima, o leitor não é avisado no local de que o dado vem de matéria jornalística sem documento oficial primário.
- **Correção pedida:** Adicionar `(imprensa)` de forma uniforme em todas as 6 ocorrências (e na coluna `PROMETIDO` da linha *Ônibus*, padronizar `(imprensa)` em vez de apenas "conforme a matéria").

#### [R7] Imprecisões na atribuição de responsáveis (SCSP omitida, paradas de ônibus, Wolbachia e Defesa Civil)
- **Gravidade:** `relevante`
- **Local:** [`reports/008-o-que-fazer-no-calor.md`](../008-o-que-fazer-no-calor.md) — Medidas 8, 9, 10, 15 e 19; Pergunta 4.
- **Evidência:**
  1. **Medida 10 (linha 217) e Pergunta 4 (linha 357):** atribuem limpeza de canais e lagoas a *"órgão de limpeza e obras (provável)"*, ignorando que `orc_metodologia.txt` (já coletado pelo worker, linhas 27 e 132) nomeia expressamente a **SCSP (Secretaria Municipal da Conservação e Serviços Públicos)** como produtora/responsável pelos registros de limpeza de canais e lagoas.
  2. **Medida 8 (linha 196):** atribui ar-condicionado e **sombra provisória nas paradas** exclusivamente a *"Etufor e empresas de ônibus"*, sem marcar `(provável)`/`(imprensa)` e sem incluir órgãos municipais responsáveis por infraestrutura/mobiliário urbano/arborização (como SEINF/SCSP/Urbfor/Seuma, marcados como prováveis).
  3. **Medida 19 (linha 334):** atribui Wolbachia a *"Ministério da Saúde, com SMS"* sem `(provável)` e sem Fiocruz/Estado, apesar de não haver norma ou documento sobre Wolbachia lido no manifesto.
  4. **Medidas 9 e 15 (linhas 207 e 282):** omitem a **Defesa Civil (COPDC/DCFOR)**, que integra a coordenação tripartite do Protocolo de Calor e Saúde e o Acordo de Cooperação Técnica com a Funceme (`for_protocolo.pdf`, pp. 23–24).
- **Correção pedida:** Nomear a **SCSP** na Medida 10 e na Pergunta 4 (mantendo `(provável)` apenas para obras de drenagem/bocas de lobo); qualificar a Medida 8 com `(provável)` para sombra nas paradas e incluir órgãos de infraestrutura/arborização; marcar `(provável)` na Medida 19 (incluindo Fiocruz/SESA); e incluir a Defesa Civil nas Medidas 9 e 15.

#### [R8] Link desatualizado em `NOAA: ONI` e conflito interno de copyright em `gov.br/saude` (`FONTES_SPRINT3.md`)
- **Gravidade:** `relevante`
- **Local:** [`docs/legal/FONTES_SPRINT3.md`](../../docs/legal/FONTES_SPRINT3.md) — Seção 2, linhas **Ministério da Saúde** (linha 26) e **NOAA: ONI** (linha 29).
- **Evidência:**
  1. O link `https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/ensostuff/ONI_v5.php` exibe aviso oficial: *"This page has moved. The Oceanic Niño Index (ONI) table based on ERSST version 6 is available at: https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/oni/v6/ ... Note: Per NWS Public Information Statement 26-05, the Relative Oceanic Niño index (RONI) is used for official monitoring and prediction"*. Além disso, o aviso do NWS cita o dever do `17 U.S.C. § 403` para obras compostas predominantemente de material NWS.
  2. Em `lic_govbr_saude.txt` (e `ms_calor.txt`), acima do rodapé `Creative Commons Atribuição-SemDerivações 3.0 Não Adaptada`, consta expressamente `"©2025 - Ministério da Saúde | Todos os direitos reservados."` — conflito interno relevante para o parecer do Legal Gate.
- **Correção pedida:** Atualizar o link do ONI para `.../enso/oni/v6/` (registrando a migração oficial para o RONI) e registrar a contradição `"Todos os direitos reservados"` vs `CC BY-ND 3.0` na Seção 4 de `FONTES_SPRINT3.md` para análise jurídica.

#### [R9] Risco de segurança operacional na orientação simplificada sobre ventilador elétrico (< 40 °C)
- **Gravidade:** `relevante`
- **Local:** [`reports/008-o-que-fazer-no-calor.md`](../008-o-que-fazer-no-calor.md) — bloco **Ventilador** (linha 349) e Medida 7 (linha 182).
- **Evidência:** A frase *"a OMS recomenda usar ventilador elétrico só com temperatura do ar abaixo de 40 °C"* reproduz fielmente `who_heat.html`, mas omitir ressalvas clínicas importantes cria risco se seguida ao pé da letra: (i) estudos recentes coletados pelo próprio worker (`PMID 40802188`, *JAMA Netw Open* 2025; `PMID 42324512`, 2026) investigam limitações e estresse cardiovascular do uso de ventilador sob **desidratação** ou em **idosos** mesmo a 36 °C, abaixo de 40 °C; (ii) em ambientes internos mal ventilados ou salas de contêiner/telha metálica (citadas em `gc_aulas.txt`), a temperatura do ar interna pode superar 40 °C (tornando o ventilador contraindicado).
- **Correção pedida:** Acrescentar aviso curto de que, mesmo abaixo de 40 °C, o ventilador exige hidratação e preferencialmente umedecimento da pele/ventilação cruzada, não substitui resfriamento em pessoas idosas ou desidratadas, e requer atenção à temperatura real dentro de salas de contêiner/telha fina.

---

### Achados Menores

- **[M1] Omissões na tabela de níveis e na nota sobre o conteúdo do protocolo** ([`reports/008-o-que-fazer-no-calor.md`](../008-o-que-fazer-no-calor.md), linhas 41–48 e 90–92): a tabela omite a cláusula *"ou ativação pela coordenação"* (presente em NC2–NC5 no PDF) e o detalhe *"dias válidos consecutivos"* (≥18 h em 24 h). Na seção "O que não encontrei dentro do protocolo", convém ressalvar que, embora não haja matriz setorial da Cagece, a Vigilância Ambiental (CEVAM/Vigiagua) prevê ações por nível para monitorar não conformidades e intermitências de água e acionar o responsável pelo abastecimento (`for_protocolo.pdf`, pp. 38–40).
- **[M2] Trecho sem contexto em `evidencias.csv` para `NOVO-S3E-37`** ([`data/sprint3/e_acao/evidencias.csv`](../../data/sprint3/e_acao/evidencias.csv), linha 38): a coluna `trecho` contém apenas `"240 dias"`, o que enfraquece a verificação automatizada contra falso positivo. *Correção:* substituir pelo trecho completo da p. 32 (`"o estado NC2 ou superior permaneceu ativo em 240 dias, correspondentes a 66,3% dos dias válidos"`).
- **[M3] Precisão terminológica sobre Montreal e NC5 do Rio** ([`reports/008-o-que-fazer-no-calor.md`](../008-o-que-fazer-no-calor.md), linhas 101 e 108): em Montreal (`PMID 27203433`), esclarecer que o desenho é *difference-in-differences* comparando dias quentes vs não quentes antes e depois de 2004 na mesma cidade (não cidade-controle separada); no NC5 do Rio (`rio_niteroi_livro.pdf`, p. 8), acrescentar *"por 4 h/dia"* para os 2 dias acima de 36 °C.
- **[M4] Precisão em `NOVO-S3E-15` (NOAA `> 81%`)** ([`reports/facts/propostas/S3E.md`](../facts/propostas/S3E.md), linha 23): a fonte diz *"greater than an 81% chance"*; o Report #008 escreve corretamente *"81% [E-15] ou mais"*, mas `S3E.md` traz apenas `81%`. *Correção:* registrar `> 81%` ou `81% ou mais` em `S3E.md`.
- **[M5] Contexto omitido sobre Cagece/SRH no Item 6** ([`reports/008-o-que-fazer-no-calor.md`](../008-o-que-fazer-no-calor.md), linha 86): embora não exista plano/tarifa de contingência 2026/2027 publicado, Governo do Estado e SRH declararam em 2026 descartar racionamento e tarifa de contingência para Fortaleza (reservatórios em 42–53% e obras do Eixão/CAC). Recomenda-se registrar a nuance se vier a ser coletada fonte oficial da SRH/Cagece.
- **[M6] Licenças existentes nos PDFs não registradas no `manifesto_coleta.json`** ([`data/sprint3/e_acao/manifesto_coleta.json`](../../data/sprint3/e_acao/manifesto_coleta.json)): `rio_niteroi_livro.pdf` (p. 3) declara expressamente **Creative Commons Atribuição-NãoComercial 4.0 Internacional (CC BY-NC 4.0)**, e `hk_labour.pdf` (p. 2) declara permissão de reprodução livre não comercial com atribuição; ambos constam como `licenca nao encontrada` no manifesto.
- **[M7] Governança de PII na camada `raw/`** (`data/sprint3/e_acao/raw/`): embora os entregáveis finais tenham **zero PII**, arquivos HTML/TXT brutos de imprensa contêm nomes e e-mails de jornalistas e entrevistados (incluindo uma estudante de 12 anos em `gc_aulas.txt`). Manter `raw/` estritamente fora de qualquer camada Silver ou base vetorial (`SQUAD_ARCHITECTURE.md`, Regra 1).

---

## 3. Detalhamento Técnico das 10 Verificações

### Item 1 — Protocolo de Calor e Saúde: PDF vs Painel (`APROVADO_COM_RESSALVA`)
Conferidos visualmente (páginas renderizadas) e textualmente `for_protocolo.pdf` (Tabela 5.2.1, pp. 26–27 [PDF 34–35]), `for_painel.html` (29/12/2026) e `for_utci_rel.pdf` (pp. 3 e 12):

| Nível | PDF do Protocolo (Tabela 5.2.1, pp. 26–27) | Painel Público (`for_painel.html`) | Relatório UTCI (`for_utci_rel.pdf`, p. 3 tabela) | Relatório UTCI (`for_utci_rel.pdf`, p. 12 tabela) |
| :---: | :--- | :--- | :--- | :--- |
| **NC1** | **Monitoramento:** Nenhuma condição de NC2–NC5 | **Monitoramento:** Sem gatilho ativo / Nenhum critério NC2–NC5 | **Monitoramento:** Nenhum critério NC2–NC5 | **Monitoramento:** Nenhuma condição NC2–NC5 |
| **NC2** | **Preparação:** UTCI ≥38 °C por ≥4 h/dia em 1–2 dias válidos consecutivos *(ou coordenação)* | **Atenção:** UTCI ≥38 °C por ≥4 h/dia em 1–2 dias válidos consecutivos | **Atenção:** igual ao painel | **Atenção:** igual ao PDF *(+ coordenação)* |
| **NC3** | **Atenção:** UTCI ≥38 °C por ≥4 h/dia em ≥3 dias válidos consecutivos *(ou coordenação)* | **Alerta:** UTCI ≥38 °C por ≥4 h/dia em ≥3 dias válidos consecutivos | **Alerta:** igual ao painel | **Alerta:** igual ao PDF *(+ coordenação)* |
| **NC4** | **Mobilização:** UTCI ≥40 °C por ≥4 h + **2 dias válidos anteriores** ≥38 °C/4 h *(ou coordenação)* | **Emergência:** UTCI ≥40 °C por ≥4 h + **três dias válidos anteriores** ≥38 °C/4 h | **Emergência:** **3 dias anteriores** ≥38 °C/4 h *(mas o texto acima na p. 3 diz **2 dias**!)* | **EmergÊncia:** **2 dias anteriores** ≥38 °C/4 h *(+ coordenação)* |
| **NC5** | **Resposta Ampliada:** UTCI >46 °C por ≥2 h + **2 dias válidos anteriores ≥38 °C/4 h** *(ou coordenação)* | **Resposta ampliada:** UTCI >46 °C por ≥2 h + **1 dia válido anterior ≥40 °C/4 h** *(ou validação/COE)* | **Resposta Ampliada:** **1 dia anterior ≥40 °C/4 h** *(mas o texto acima na p. 3 diz 2 dias ≥38 °C!)* | **Resposta Ampliada:** **2 dias anteriores ≥38 °C/4 h** *(+ coordenação)* |

- **Conclusão:** as divergências apontadas no Report #008 são **inteiramente reais** (não erro de leitura) e ainda mais profundas do que relatado, devido à autocontradição de `for_utci_rel.pdf` (ver **R1** e **M1**). Confirmados também: confirmação municipal por `≥ 2 estações` elegíveis (≥18 h válidas em 24 h), governança do COE El Niño/DCFOR + Ipplan + SMS, `21 estações` no painel vs `20` na linha do tempo e no ranking semanal, e máxima preliminar de `42,7 °C` (Aerolândia, 10h53, nível Emergência) em 29/12/2026 até a coleta das 15h47.

### Item 2 — Simulação: 181/362, 78, 132 e 240 (`APROVADO_COM_RESSALVA`)
- **Origem dos números:** `181` de `362` dias válidos (`50,0%`), `78` dias NC3+ (`21,5%`), `132` dias NC2+ com corte de 38,5 °C (`36,5%`) e `240` dias sob estado de resposta NC2+ com regra de encerramento após 2 dias completos em NC1 (`66,3%`) são **100% resultados oficiais da Prefeitura**, publicados em `for_protocolo.pdf` (Seção 5.5, p. 32) e `for_utci_rel.pdf` (pp. 3, 5, 10 e 12). Nenhuma dessas quatro cifras é conta do worker.
- **Período e cobertura:** período confirmado (`1º/09/2025 a 31/08/2026`; 362 de 365 dias válidos). Contudo, a cobertura usada na simulação foi de **11 estações** (96.360 registros horários; 91.349 válidos = 94,8%; variando de 78,7% em Messejana a 99,2% em Centro/Montese/Guararapes) — dado crítico omitido pelo Report #008 (ver **R2** e **M2**).

### Item 3 — Limpeza de Canais e Lagoas (`APROVADO`)
- Conferido diretamente em `orc_canais.txt` (`https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/recursos-hidricos`, 29/12/2026):
  - **2026 (01/01 a 29/12):** `20 + 12 + 22 + 18 + 13 + 18 + 7 + 10 + 15 + 0 + 0 + 0 = 135` conclusões.
  - **2025 (01/01 a 29/12 — mesmo período):** `49 + 63 + 41 + 36 + 9 + 11 + 7 + 10 + 7 + 6 + 15 + 14 = 268` conclusões.
  - **Variação:** `(135 / 268 - 1) × 100 = -49,627%` → `-49,6%` (confere).
  - **Outubro–dezembro:** `0` em 2026 vs `6 + 15 + 14 = 35` em 2025 (confere).
  - **Cadastro ativo (235):** `117 em dia + 16 em andamento + 1 planejada + 55 prazo vencido + 45 sem conclusão registrada + 1 sem periodicidade + 0 fora da operação = 235` (confere).
- **Tom:** o texto evita acusar, cita expressamente a advertência do Observatório de que ausência de registro não comprova ausência de serviço e que o status não equivale a vistoria de risco, e formula a Pergunta 4 de maneira neutra (*"A limpeza de canais parou em outubro ou só o registro parou?"*).

### Item 4 — Conferência do Texto sem Código `E-nn` (`REPROVADO`)
| Tema sem código `E-nn` | Fonte conferida | Resultado | Observação |
| :--- | :--- | :---: | :--- |
| **Rio de Janeiro** (gatilhos, COR, centros de hidratação NC4, estudo 50% e duração) | `rio_niteroi_livro.pdf`, `rio_tcle` (MetSul), `PMID 42222361` | **Confirmado (com detalhe menor)** | NC5 >44 °C/2 h + 2 dias >36 °C (faltou "por 4 h/dia", M3); COR divulga (p. 6); hidratação na APS no NC4 (p. 21); 50% vem da matéria MetSul; duração adicional em Morais 2026. |
| **Ahmedabad** (41,1/43,1/45 °C, Nodal Officer, IC 162–2.218) | `ahm_hap.pdf`, `ahm_hess.html` (PMC6236972) | **Confirmado** | Todos os limiares, papel do *AMC Nodal Officer* e IC 95% (162–2.218) conferem. |
| **Hong Kong** (HKHI 30/32/34, Labour Dept., tabela de pausa, status legal) | `hk_labour.pdf` | **Parcial (R3)** | Limiares 30/32/34 e descansos conferem; dizer apenas *"é orientação, não lei"* omite o dever legal geral da Cap. 509 (p. 5). |
| **Singapura** (WBGT 31/32/33 °C, obrigatoriedade, 15 min) | `sg_mom.html`, `sg_pr2026.html`, `sg_enh.pdf` | **Confirmado** | Faixas <31, 31–<32, 32–<33 (10 min/h) e ≥33 °C (15 min/h), obrigatórias sob o WSH Act (efetivo 1º/12/2026). |
| **Montreal** (menos mortes, idosos e menor escolaridade) | `PMID 27203433` (Benmarhnia 2016) | **Confirmado (com detalhe menor)** | Desenho *difference-in-differences* interno em Montreal (2000–2007), não cidade-controle separada (M3). |
| **NR-9, NR-15 e NR-21** (aplicabilidade e IBUTG) | `mte_nr09.pdf`, `mte_nr15.pdf`, `mte_nr21.pdf` | **Confirmado** | NR-15 Anexo 3 item 1.1.1 exclui céu aberto sem fonte artificial; NR-9 Anexo III (IBUTG/NHO-06, água, horários, pausas, aclimatização) e NR-21 (abrigos e proteção solar/calor) aplicam-se. |
| **Ventilador < 40 °C** | `who_heat.html` | **Confirmado na OMS (ver R9)** | Textual em `who_heat.html` (31/07/2026): *"below 40°C / 104°F"*. Ressalva fisiológica em R9. |
| **OMS e sombra (>10 °C; mortes no mesmo dia)** | `who_heat.html` | **Confirmado** | Textuais: *"Shade can reduce how hot you feel by more than 10 °C"* e *"same day and following days"*. |
| **Austin** (abrigo e árvore em parada de ônibus) | `ev_bus.json` (`PMID 33435530`, Lanza 2021) | **Confirmado** | Abrigo *p*>0,05; árvore 1,6% vs 1,7% queda (*p*<0,001); não mediu saúde. |
| **Colômbia** (cortinas + tampas LLIN, 71% vs 25%, sem medir dengue) | `ev_covers.json` (`PMID 25604762`) | **Confirmado** | PPI caiu 71% vs 25% (*p*=0,01) com cortinas + tampas LLIN; desfecho entomológico, não dengue. |
| **Yogyakarta** (Wolbachia, 77,1%, ensaio com sorteio) | `ev_utarini.json` (`PMID 34107180`, Utarini 2021) | **Confirmado** | Eficácia protetora 77,1% (IC 95% 65,3–84,9%) em ensaio randomizado por conglomerados. |
| **Demais afirmações sem código** (Nicarágua custo `PMID 41245219`, 5 mudas/CPF `for_arboriz26`, R$ 14 mi `gc_aulas`, 248 ônibus `dn_onibus`, >75% `gc_onibus`) | Arquivos correspondentes no manifesto | **Confirmados** | Conferem integralmente (mas ver R6 para marcação de imprensa). |
| **Estado e Funceme ("Prognóstico em janeiro e plano estadual de Defesa Civil em 2027")** | Todos os arquivos em `raw/` | **REPROVADO (B2)** | **Zero ocorrências** em toda a base coletada. |
| **Lista de 65 cidades do Ceará ("Não verifiquei se Fortaleza está")** | `dn_emerg.txt` (linhas 49–113) | **Ressalva (R4)** | A lista alfabética completa consta no arquivo coletado e **não inclui Fortaleza**. |

### Item 5 — Grau de Evidência das 19 Medidas (`REPROVADO`)
| Medida | Grau no Report | Grau Adequado à Definição | Avaliação |
| :--- | :---: | :---: | :--- |
| 1. Uma só mensagem de alerta | `fraca` | `fraca` | Coerente (`E-31`). |
| 2. Contato com quem corre mais risco | `moderada` | **`fraca`** | **Alto demais (B3):** Montreal avalia plano completo; contato isolado sem teste. |
| 3. Água, sombra e pausa ao ar livre | `moderada` | `moderada` *(se base = regra técnica)* / `fraca` *(se base = só Hansson)* | **Justificativa falha (B3):** Hansson 2025 não tem grupo de comparação; apoiar em regra técnica ocupacional (NR-9/NHO-06/OMS). |
| 4. Lista de lugares frescos e com água | `fraca` | `fraca` | Coerente. |
| 5. Água guardada, mas tampada | `fraca` | `fraca` | Coerente (mas contrasta com Medida 11). |
| 6. Publicar planos de cada secretaria | `fraca` | `fraca` | Coerente. |
| 7. Preparar escolas para volta às aulas | `fraca` | `fraca` | Coerente. |
| 8. Ar nos ônibus e sombra nas paradas | `fraca` | `fraca` | Coerente. |
| 9. Rever o gatilho antes de março | `moderada` | **`fraca`** | **Alto demais (B3):** Morais 2026 é associação mortalidade–duração, não testa recalibração de alerta. |
| 10. Limpar canais, lagoas e bocas de lobo | `fraca` | `fraca` | Coerente. |
| 11. Preparar rede para dengue | `moderada` | `moderada` *(regra técnica clínica)* ou `fraca` | **Inconsistente com Medida 5 (B3):** justificar "só por orientação do MS" não padroniza o critério. |
| 12. Plano de água na seca contra mosquito | `moderada` | **`fraca`** | **Alto demais (B3):** confunde evidência da causa (seca–dengue) com evidência do pacote (que o texto chama de `fraca`). |
| 13. Plantar com plano de rega | `moderada` | **`fraca`** | **Alto demais (B3):** sombra >10 °C (OMS) não testa programa de plantio com rega em seca. |
| 14. Telhado claro em locais vulneráveis | `moderada` | `moderada` *(temp. interna)* / `fraca` *(saúde)* | Coerente (`PMID 40687959`, metanálise comparada). |
| 15. Avaliar 1º ano do protocolo | `moderada` | **`fraca`** | **Alto demais (B3):** exequibilidade de avaliar (Montreal, 8 anos) não é evidência de impacto em 1 ano. |
| 16. Regra de calor nos contratos | `moderada` | **`fraca`** | **Alto demais (B3):** o texto admite `fraca para cláusula de contrato`, que é o objeto da medida. |
| 17. Rede de sombra nos caminhos | `fraca` | `fraca` | Coerente. |
| 18. Água regular e drenagem | `moderada` | **`fraca`** | **Alto demais (B3):** confunde associação ecológica com efeito das obras (que o texto chama de `fraca`). |
| 19. Estudar método Wolbachia | `forte` | `forte` *(para a intervenção)* | Coerente (`PMID 34107180`, ensaio randomizado medindo dengue confirmada, com ressalva de validade externa). |

### Item 6 — Rebusca de 6 Itens "Não Encontrado" (`APROVADO_COM_RESSALVA`)
Verificação independente ao vivo (somente leitura, ≥1,2 s por host, User-Agent genérico, sem contornar bloqueios ou erros SSL):

| Item rebuscado | Resultado da Auditoria | Evidência Empírica (29/12/2026) |
| :--- | :---: | :--- |
| **1. Decreto 16.752/2026** | **Confirmado não obtido (bloqueio real)** | `https://diariooficial.fortaleza.ce.gov.br/` retorna página anti-bot (*"Sua solicitação foi negada / Seu suporte ID Bot é..."*, 709 bytes). API do Querido Diário (`api.queridodiario.ok.org.br`) falhou com `SSLError` (não contornado). Apenas resumos jornalísticos/institucionais na web. |
| **2. Planos setoriais (Dec. 16.752)** | **Confirmado não encontrado** | Zero resultados em buscas web, no Observatório (`/publicacoes`) e no CKAN Fortaleza. |
| **3. PLAC (Plano Local de Ação Climática)** | **ENCONTRADO (R5)** | **HTTP 200** no servidor da SEUMA: `https://urbanismoemeioambiente.fortaleza.ce.gov.br/images/urbanismo-e-meio-ambiente/infocidade/mudancas-climaticas/plano_local_de_acao_climatica_de_fortaleza_2020.pdf` (PDF oficial, 36 páginas, 16,45 MB). O worker só testou ICLEI (HTTP 409). |
| **4. Plano/tarifa de contingência Cagece (2026/2027)** | **Confirmado não encontrado (com contexto M5)** | `cagece.com.br` e `arce.ce.gov.br` (HTTP 200) e buscas web não trazem plano ou tarifa de contingência 2026/2027; notícias e SRH indicam que o Estado **descartou racionamento e tarifa de contingência** para Fortaleza em 2026/2027. |
| **5. Mapa de intermitência de água** | **Confirmado não encontrado** | Não há mapa aberto georreferenciado na Cagece (apenas avisos pontuais/app/Gesse), ARCE ou CKAN (`0` resultados); `acfor.fortaleza.ce.gov.br` falhou com `SSLError` (não contornado). |
| **6. Plano de Arboviroses 2027 (Fortaleza/SMS)** | **Confirmado não encontrado** | `https://ms.dados.sms.fortaleza.ce.gov.br/PlanodeContingenciaArboviroses2027.pdf` retornou **HTTP 404** (enquanto `2026.pdf` retorna HTTP 200, 111 p.); buscas na Prefeitura não retornam edição 2027 publicada até 29/12/2026. |

### Item 7 — Marcação de Imprensa e Coerência com NI 10 e NI 15/2026 (`REPROVADO`)
- **Marcação de imprensa:** 6 omissões identificadas no texto (ver **R6**).
- **Coerência com NI 10/2026 (05/07/2026) e NI 15/2026 (14/12/2026):** ver **B1** (mistura de modelos no singular na Resposta Curta 5 e omissão grave da epidemia de 2026 e do aumento de **+498,6%** de dengue no Ceará na NI 15/2026, Anexo I, p. 7).

### Item 8 — Responsáveis e Competências (`APROVADO_COM_RESSALVA`)
- A governança central do Protocolo (COE El Niño/DCFOR, Ipplan, SMS, SME, Seuma, Urbfor, Regionais) e a distinção contratante municipal vs auditoria trabalhista federal conferem com as fontes coletadas.
- Ajustes necessários registrados em **R7**: incluir **SCSP** na Medida 10/Pergunta 4 (documentada em `orc_metodologia.txt`), qualificar a Medida 8 (sombra nas paradas), marcar `(provável)` e Fiocruz/SESA na Medida 19, e incluir a Defesa Civil nas Medidas 9 e 15.

### Item 9 — `FONTES_SPRINT3.md`: Licenças e Trechos ao Vivo (`REPROVADO`)
Todos os links das Seções 2 e 3 foram testados ao vivo (ou conferidos em `ckan_defciv.json`):
- **Confirmados corretamente como `confirmado`:** **Landsat (USGS)** (`lic_usgs_fr` e `lic_usgs` confirmam domínio público / sem restrição com pedido de crédito `"courtesy of the U.S. Geological Survey"`).
- **`confirmado` que deveria ser `condicionado` (ou corrigido):**
  - **ERA5 (Copernicus):** deve ser **`condicionado`** (ou desdobrado em CDS direto com metadado SPDX `CC-BY-4.0` coletado vs Open-Meteo não comercial) — ver **B4**.
  - **NOAA: ONI e boletim do El Niño:** o domínio público no `weather.gov/disclaimer` é real, mas o link `ONI_v5.php` está **desatualizado/movido** para `.../enso/oni/v6/` e o índice oficial mudou para **RONI** (ver **R8**).
- **Trechos literais:** todos os trechos entre aspas (“...”) presentes em `FONTES_SPRINT3.md` foram confirmados literalmente ao vivo nas respectivas páginas (`InfoDengue`, `gov.br/saude`, `NWS`, `GSOD`, `Open-Meteo`, `ERA5`, `USGS`, `Planetary Computer`, `Observatório`).
- **Indisponibilidades reproduzidas ao vivo:** `DATASUS`/`OpenDataSUS` (`ConnectTimeout`) e `Funceme` (`SSLError`) confirmados sem contornar bloqueios.
- **Erro factual na Seção 3 (CKAN):** falsa alegação de divergência em `equipe-saude-da-familia-fortaleza` (ver **B4**). Além disso, ver **R8** (`gov.br/saude`) e **M6** (`rio_niteroi_livro` CC BY-NC 4.0 e `hk_labour`).

### Item 10 — Ética, PII, Partidarismo, Acusação e Risco de Dano (`APROVADO_COM_RESSALVA`)
- **Orientação médica individual:** ausente; aviso explícito *"Não é orientação médica individual."* presente nos Limites.
- **PII:** zero ocorrências em `008-o-que-fazer-no-calor.md`, `FONTES_SPRINT3.md`, `S3E.md` e `evidencias.csv` (com salvaguardas explícitas de uso exclusivo de dados agregados). Nota de governança sobre `raw/` em **M7**.
- **Partidarismo / acusação:** ausentes; sem menção a políticos ou partidos; enquadramento estritamente técnico.
- **Risco de dano se seguido ao pé da letra:** a maioria das medidas já explicita efeitos colaterais relevantes (perda de renda por produção, visitas no sol, sobrecarga de equipe, criadouro em bacia mal desenhada, culpa sobre famílias sem água). Persistem dois riscos a mitigar: simplificação da regra do ventilador (< 40 °C sem ressalva de desidratação/idosos/contêineres, **R9**) e risco de subestimação da dengue na Resposta 5 (ligado a **B1**).

---

## 4. Status Sugeridos para Todos os Fatos `NOVO-S3E-01` a `NOVO-S3E-37`

> **Convenção (`FACTS_LOG.md`):** Auditoria = `AUDITADO` | `PENDENTE_VERIFICACAO` | `CONTESTADO`; Jurídico = `NAO_APLICAVEL` | `PENDENTE_REVISAO` *(nenhum fato recebe `LIBERADO` por agente de IA)*. Fatos lastreados exclusivamente em **imprensa** permanecem **`PENDENTE_VERIFICACAO`** (Regra 5 de `SQUAD_ARCHITECTURE.md`).

| ID | Fato (resumo) | Valor | Status Auditoria Sugerido | Status Jurídico Sugerido | Observação da Auditoria |
| :--- | :--- | :--- | :---: | :---: | :--- |
| `NOVO-S3E-01` | Dias NC2+ na simulação piloto (set/2025–ago/2026, 362 válidos) | 181 dias | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`for_protocolo` p. 32; `for_utci_rel` p. 3). **Incluir:** rede de **11 estações** (R2). |
| `NOVO-S3E-02` | Dias NC3+ na mesma simulação | 78 dias | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (21,5% de 362). Incluir nota de 11 estações (R2). |
| `NOVO-S3E-03` | Dias NC2+ com gatilho 38,5 °C / 4 h | 132 dias | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (36,5% de 362). Incluir nota de 11 estações (R2). |
| `NOVO-S3E-04` | Horas UTCI ≥38 °C em mar–abr (INMET, 5 anos comparáveis) | 73 das 109 horas | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`for_protocolo` pp. 14–16; 77 de 109 em 2020). |
| `NOVO-S3E-05` | Critério NC4 no PDF do protocolo | 2 dias válidos anteriores | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado visualmente (Tabela 5.2.1, p. 27). Notar autocontradição em `for_utci_rel` (R1). |
| `NOVO-S3E-06` | Critério NC4 no painel público | três dias válidos anteriores | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado em `for_painel.html` (29/12/2026). |
| `NOVO-S3E-07` | Maior UTCI do dia 29/12/2026 até ~15h47 | 42,7 °C | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`for_painel.html`, Aerolândia 10h53, dado preliminar). |
| `NOVO-S3E-08` | Estações no painel de calor | 21 estações | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`for_painel.html`; linha do tempo e ranking semanal listam 20). |
| `NOVO-S3E-09` | Limpezas de canais/lagoas concluídas (01/01–29/12/2026) | 135 limpezas | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`orc_canais.html`; soma mensal confere). |
| `NOVO-S3E-10` | Limpezas concluídas no mesmo período de 2025 | 268 limpezas | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`orc_canais.html`; soma mensal confere; -49,6%). |
| `NOVO-S3E-11` | Canais e lagoas com prazo vencido (de 235) | 55 recursos | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`orc_canais.html`; soma das categorias = 235). |
| `NOVO-S3E-12` | Efeito de super El Niño na dengue no Nordeste (NI 10/2026) | não está previsto efeito agravante | **`AUDITADO`** | `PENDENTE_REVISAO` | Literal na NI 10/2026 (05/07/2026, item 4.3). **Exige** data e vinculação à NI 15/2026 (B1). |
| `NOVO-S3E-13` | Previsão de dengue Brasil 2026/2027 (NI 15/2026 / IMDC) | 866 mil casos | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`ms_ni15.pdf` p. 5; IC 569 mil–1,6 milhão; modelo sem El Niño). |
| `NOVO-S3E-14` | Aumento de casos prováveis de dengue no Nordeste (SE 27–49) | 51% | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`ms_ni15.pdf` p. 3 e 7). **Complementar** com Ceará **+498,6%** (B1). |
| `NOVO-S3E-15` | Chance de El Niño forte/muito forte jan–mar/2027 (NOAA) | 81% *(> 81%)* | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`noaa_enso`, 10/12/2026). Ajustar valor para `> 81%` ou `81% ou mais` (M4). |
| `NOVO-S3E-16` | Chance de El Niño muito forte dez/2026–fev/2027 (INPE) | 79% | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`inpe_painel.pdf`, Painel nº 6, nov/2026). |
| `NOVO-S3E-17` | Meta de ovitrampas em Fortaleza a partir de 2026 | 800 unidades | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`for_contarbo26.pdf`; meta do plano). |
| `NOVO-S3E-18` | Pontos Estratégicos contra *Aedes* em Fortaleza | 1.788 pontos estratégicos | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`for_contarbo26.pdf`, seção 10.1.7). |
| `NOVO-S3E-19` | Ônibus com problema de ar (de 248 vistoriados, 14–16/12/2026) | 29 ônibus | **`PENDENTE_VERIFICACAO`** | `PENDENTE_REVISAO` | **Imprensa apenas** (`dn_onibus`); sem relatório primário da Etufor. |
| `NOVO-S3E-20` | Frota de ônibus climatizada em mar/2026 | 80% | **`PENDENTE_VERIFICACAO`** | `PENDENTE_REVISAO` | **Imprensa apenas** (`op_onibus`); diverge de >75% em nov/2026 (`gc_onibus`). |
| `NOVO-S3E-21` | Escolas municipais com ao menos 1 sala climatizada | 92% | **`PENDENTE_VERIFICACAO`** | `PENDENTE_REVISAO` | **Imprensa apenas** (`gc_aulas`); sem inventário primário da SME. |
| `NOVO-S3E-22` | Plantio anunciado no Refloresta Fortaleza (fev–mai/2027) | 28,8 mil | **`PENDENTE_VERIFICACAO`** | `PENDENTE_REVISAO` | **Imprensa apenas** (`dn_arvores`); promessa sem documento oficial. |
| `NOVO-S3E-23` | Valor anunciado para plantio e manutenção | R$ 4 milhões | **`PENDENTE_VERIFICACAO`** | `PENDENTE_REVISAO` | **Imprensa apenas** (`dn_arvores`); sem fonte orçamentária oficial. |
| `NOVO-S3E-24` | Prazo dos planos setoriais do Decreto 16.752 | 20 dias | **`PENDENTE_VERIFICACAO`** | `PENDENTE_REVISAO` | **Imprensa apenas** (`dn_pai`); Decreto 16.752 no DOM não lido (bloqueio anti-bot). |
| `NOVO-S3E-25` | Municípios em emergência no decreto estadual (13/11/2026) | 65 cidades | **`PENDENTE_VERIFICACAO`** | `PENDENTE_REVISAO` | **Imprensa apenas** (`dn_emerg`); corrigir observação: a matéria lista os 65 e **Fortaleza não consta** (R4). |
| `NOVO-S3E-26` | RR dengue em áreas muito urbanizadas, 4 meses após seca (Brasil) | 1,60 | **`AUDITADO`** | `NAO_APLICAVEL` | Confirmado (`PMID 33838736`, Lowe 2021; IC 95% 1,33–1,92; CC BY 4.0). |
| `NOVO-S3E-27` | Mortes evitadas/ano em Ahmedabad após HAP | 1.190 | **`AUDITADO`** | `NAO_APLICAVEL` | Confirmado (`PMC6236972`, Hess 2018; IC 95% 162–2.218; CC BY). |
| `NOVO-S3E-28` | Lesão renal em cortadores de cana (Nicarágua, H1→H4) | 21% | **`AUDITADO`** | `NAO_APLICAVEL` | Confirmado (`PMID 40803826`, Hansson 2025; caiu para 1%, *p*<0,01; sem grupo controle). |
| `NOVO-S3E-29` | Queda média de temperatura interna com tinta refletiva | 1,69 °C | **`AUDITADO`** | `NAO_APLICAVEL` | Confirmado (`PMID 40687959`, Das 2025; IC 95% -3,35 a -0,02 °C; CC BY). |
| `NOVO-S3E-30` | Queda de pupas (PPI) com cortinas e tampas LLIN (Colômbia) | 71% | **`AUDITADO`** | `NAO_APLICAVEL` | Confirmado (`PMID 25604762`, 2015; vs 25% controle, *p*=0,01; desfecho entomológico). |
| `NOVO-S3E-31` | Estudos em que só alerta não mudou comportamento | oito estudos | **`AUDITADO`** | `NAO_APLICAVEL` | Confirmado (`PMID 23564031`, Toloo 2013; revisão de 15 artigos). |
| `NOVO-S3E-32` | Pausa mínima/hora em trabalho pesado a WBGT 33 °C (Singapura) | 15 minutos | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`sg_mom`, efetivo 1º/12/2026). |
| `NOVO-S3E-33` | Gatilho do NC5 no Rio de Janeiro (Índice de Calor) | 44 °C | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`rio_niteroi_livro.pdf`, p. 8, Quadro 1; CC BY-NC 4.0; cópia espelho). |
| `NOVO-S3E-34` | Redução de dengue confirmada com Wolbachia (Yogyakarta) | 77,1% | **`AUDITADO`** | `NAO_APLICAVEL` | Confirmado (`PMID 34107180`, Utarini 2021; IC 95% 65,3–84,9%). |
| `NOVO-S3E-35` | Custo anunciado por ônibus climatizado novo | R$ 850 mil | **`PENDENTE_VERIFICACAO`** | `PENDENTE_REVISAO` | **Imprensa apenas** (`op_onibus`); sem fonte contratual/oficial. |
| `NOVO-S3E-36` | Resfriamento médio modelado com 30% árvores (Europa) | 0,4 °C | **`AUDITADO`** | `NAO_APLICAVEL` | Confirmado (`PMID 36736334`, Iungman 2023; 93 cidades europeias, DP 0,2). |
| `NOVO-S3E-37` | Dias sob resposta NC2+ com regra de manutenção (em 362) | 240 dias | **`AUDITADO`** | `PENDENTE_REVISAO` | Confirmado (`for_protocolo` p. 32; 66,3%, 11 estações). Ampliar `trecho` em `evidencias.csv` (M2). |

---

## 5. Rastreabilidade da Auditoria

- **Suíte original executada em modo leitura:** `uv run scripts/sprint3/e_acao/testar.py` → `828 verificações, 0 falhas`.
- **Scripts e saídas independentes gravados fora do repositório** (pasta temporária `scratch/` da sessão de auditoria): `inspect_pdfs.py`, `clean_pdfs.py`, `dump_item4.py`, `dump_press.py`, `check_details.py`, `dump_item9_local.py`, `live_audit_6_9.py`, além dos arquivos de saída `dump_for_protocolo.txt`, `clean_for_protocolo.txt`, `clean_for_utci_rel.txt`, `dump_ms_ni10.txt`, `dump_ms_ni15.txt`, `audit_item4.txt`, `audit_press_and_local.txt`, `audit_item9_local.txt` e `live_audit_6_9.json`.
- **Integridade do repositório:** nenhum arquivo auditado foi alterado e nenhum comando `git` de escrita foi executado.

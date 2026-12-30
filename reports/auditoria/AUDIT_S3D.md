# Laudo de Auditoria de Dados — Sprint 3, Frente S3-D (Chuva e Dengue em 2027)

> **Papel:** Equipe de Auditoria de Dados (independente)  
> **Data da auditoria:** 2026-12-29  
> **Objeto auditado:** [`reports/007-chuva-e-dengue-2027.md`](../007-chuva-e-dengue-2027.md), [`reports/facts/propostas/S3D.md`](../facts/propostas/S3D.md), `scripts/sprint3/d_dengue/` (`01_coletar.py` a `04_testar.py`) e `data/sprint3/d_dengue/` (`manifesto_fontes.json`, `resultados.json`, CSVs finais, `raw/` e `raw/derivado/`).  
> **Veredito Geral:** **`REPROVADO`** *(4 achados bloqueantes objetivos e de correção direta em código, suíte de testes e texto; nenhum dado pessoal de saúde encontrado e reprodutibilidade técnica 100% confirmada. Corrigir os bloqueantes e reexecutar o Audit Gate antes do Legal Gate).*

---

## 1. Resumo Executivo e Vereditos por Item

O pipeline da frente S3-D demonstra excelente disciplina de reprodutibilidade, higiene de privacidade e leitura documental: a reexecução completa em cópia externa fora do repositório reproduziu **100% byte-a-byte** os 5 artefatos versionados e os 11 CSVs derivados; todos os **172** arquivos brutos das 3 coletas conferem em SHA-256 e tamanho; não há **nenhum** dado individual de saúde (PII); todas as citações literais e números de NI 10/2026, NI 15/2026, IMDC 2026 e InfoDengue 02–06/2026 foram confirmados nos PDFs originais (texto e imagem), incluindo a contradição real no IMDC; e o enigma `notif_accum_year = 936` vs `7.098` foi resolvido ao vivo na API do InfoDengue, confirmando que `7.098` está correto.

Contudo, a auditoria independente identificou **4 achados bloqueantes** que impedem aprovação imediata sob os critérios de rigor estatístico, fidelidade operacional em tempo real, comunicação de risco sanitário e cobertura da suíte de testes:

1. **[B1 — Item 4] Ganho de "47% melhor a 4 semanas" não respeita a informação disponível na data (atraso de digitação) e há dois vazamentos de dados no código de validação:** o ganho de 46,8% usa casos **consolidados** de 4 semanas antes (`w.y.shift(4)`), indisponíveis em tempo real — sob atraso real de 2–4 semanas cai para **26,9%–35,7%** (ou colapsa para `-14,9%` se usar brutos sem *nowcasting*). Adicionalmente, `preditores()` calcula a climatologia sobre toda a série `2008–2026` (vazando futuro para `so_passado`: `-1,49%` → `-2,33%`) e o `deixa_um_ano_fora` vaza `60`–`180` linhas de fronteira do ano de teste para o treino do ano seguinte.
2. **[B2 — Item 3] Estatística de `4,5%` para "5 de 7 anos secos" viola a taxa-base empírica da própria série e o texto declara média "1951 a 1980" inexistente no GHCN:** a taxa empírica de anos classificados como secos na série combinada é **`40,0%` (`30/75`)**, não `1/3` (`33,3%`), o que eleva a probabilidade ao acaso de **`4,5%` para `8,6%` (hipergeométrico) ou `9,6%` (binomial)** — acima do corte usual de 5%. Além disso, o arquivo GHCN `BR028724960` termina em **1976** (25 anos válidos entre 1951 e 1976, sem 1961 e com zero dados em 1977–1980).
3. **[B3 — Item 6] Resposta de destaque *"Há epidemia em Fortaleza agora? Pelo critério da Prefeitura, não."* cria risco concreto de falsa segurança:** nas "Respostas curtas" (topo do report), a frase vem desacompanhada da ressalva de que o limite do diagrama da SMS é tão elevado (pico de **`52,1` confirmados/100 mil/semana**) que **nem o ano epidêmico de 2022 (`17.702` confirmados, `40.317` notificados)** superou o limite segundo o próprio Plano de Contingência da SMS (págs. 33–34), além de basear-se em casos **confirmados** com semanas de atraso (SE 50–52 em branco; SE 44 acima da média histórica).
4. **[B4 — Item 10] Pontos cegos críticos na suíte de testes (`02_processar.py` / `04_testar.py`):** 3 de 4 erros sutis plantados pela auditoria passaram batido em `checar()`, incluindo **zerar todas as incidências de 2026 no diagrama da SMS** e **inflar em `+50%` todos os casos de 2026 no InfoDengue** (`conciliar()` só verifica `ano <= 2025`), deixando o ano central do relatório sem trava cruzada.

| Item | Escopo da Verificação | Veredito | Principais Achados |
| :---: | :--- | :---: | :--- |
| **1** | Cópia externa + reexecução de `02`, `03` e `04` + comparação com entregas | **`APROVADO`** | 100% idêntico byte-a-byte (5 arquivos finais + 11 CSVs derivados); 10/10 erros plantados pegos. Ressalva menor `[M1]` (`glob` de `04_testar.py`). |
| **2** | Recálculo independente (brutos + API InfoDengue), `6.530` vs `5.423`, `r=0,986` e enigma `936` vs `7.098` | **`APROVADO_COM_RESSALVA`** | Totais, `6.530/5.423`, `r=0,986` (`log1p`) e `7.098` confirmados. Provado ao vivo na API que `notif_accum_year=936` era soma de SE 40–50. Ressalva menor `[M2]` (`5,7%` em 2014 vs "até 5%"). |
| **3** | Chuva (`1.080 mm`, tercis, "5 de 7"), sensibilidade (estação única, ONI `1,8`/`2,0`, janelas) e `4,5%` | **`REPROVADO`** | Bloqueante `[B2]` (`p=4,5%` inválido sob taxa empírica de `40,0%` → `8,6%–9,6%`; GHCN termina em 1976, não 1980) e relevante `[R2]` (fragilidade em estação única, cortes e omissão de 1966/2010). |
| **4** | Vazamento no modelo, realismo dos `47%` a 4 semanas (atraso) e justiça de "clima não melhora" | **`REPROVADO`** | Bloqueante `[B1]` (`47%` usa casos consolidados indisponíveis na data + 2 vazamentos reais no código) e relevante `[R3]` (formulação categórica de `NOVO-S3D-15` frente ao baixo poder). |
| **5** | Conferência em PDF (texto + imagem) de NI 10, NI 15, IMDC e InfoDengue 02–06 + contradição IMDC | **`APROVADO_COM_RESSALVA`** | 100% dos números e citações entre aspas conferem nos PDFs originais; contradição texto × tabela do IMDC é real (mesma temporada SE 41–SE 40 e mesma definição). Ressalva relevante `[R4]`. |
| **6** | Diagrama SMS ("0 de 49 semanas"), falsa segurança e visibilidade da ressalva | **`REPROVADO`** | Cálculo `0 de 49` confere, mas bloqueante `[B3]`: resposta de destaque no topo induz a falsa segurança sem aviso visível do limite altíssimo (comprovado em 2022) e do atraso de confirmação. |
| **7** | Vacina Butantan-DV, DENV-3 e `1.735` mortes nas fontes + risco de desestímulo / causalidade | **`APROVADO_COM_RESSALVA`** | Números conferem nas fontes primárias e sem causalidade indevida em DENV-3 e `1.735` mortes; relevante `[R1]`: omissão do denominador `500 mil doses (0,008%)` e da situação ativa da Qdenga pode desestimular vacinação. |
| **8** | Calendário (semanas `2`, `10`, `17`) e datas de 2027 | **`APROVADO`** | Medianas, quartis e datas de 2027 (`10/01`, `07/03`, `25/04`) conferem exatamente; pico bruto mantém mediana SE 17. Ressalva menor `[M3]` ("semana 0" e média móvel de 5 semanas). |
| **9** | Privacidade/PII em `data/` (incl. `raw/`), SHA-256, datas, URLs e licenças | **`APROVADO_COM_RESSALVA`** | Zero PII em toda a pasta `data/`; `172/172` SHA-256 e `19/19` hashes de `S3D.md` íntegros; `32/32` URLs retornaram HTTP 200. Relevante `[R5]`: licença da Agência Gov consta no HTML e não foi registrada; falta fonte da imprensa de dez/2026. |
| **10** | Reprodução de 4/10 erros plantados, 2 erros próprios e afirmações sem lastro | **`REPROVADO`** | 4/4 erros do autor reproduzidos e pegos; bloqueante `[B4]`: 3 de 4 erros sutis da auditoria passaram batido em `checar()`, além de afirmações não sustentadas pelos dados listadas em `[B1]`–`[B3]`. |

---

## 2. Registro Estruturado de Achados

### Achados Bloqueantes

#### [B1] Ganho de "47% a 4 semanas" ignora o atraso de digitação (indisponível na data) e há vazamento de dados na validação
- **Gravidade:** `bloqueante` (Item 4)
- **Local:**
  - `reports/007-chuva-e-dengue-2027.md` (Seção 3, tabela e conclusão prática, linhas 130–149)
  - `scripts/sprint3/d_dengue/03_analisar.py` (`preditores()` linha 209; `prever()` linhas 227–231; `validacao()` linhas 255–270)
- **Evidência:**
  1. **Atraso de digitação ignorado:** Em `prever()`, o horizonte `h = 4` usa `yl = w.y.shift(4)` extraído da série **consolidada retrospectivamente** (`2010–2025`). Porém, como o próprio report demonstra na Seção 1 (`atraso` de 2026), na semana de referência apenas **5% a 35%** dos casos estão digitados (`SE 50: 6/120`, `SE 49: 46/132`, `SE 48: 53/109`, `SE 47: 86/119`), levando o próprio autor a descartar as últimas 8 semanas de 2026. Em simulação independente com atraso realista:
     - Esperar 2 a 4 semanas pela consolidação desloca o horizonte efetivo para 6–8 semanas e derruba o ganho LOO de **`46,78%`** para **`35,71%` (atraso 2 sem.)**, **`31,21%` (3 sem.)** ou **`26,94%` (4 sem.)**.
     - Usar *nowcasting* em tempo real (`casos_est` com erro log-normal de DP `0,25` a `0,45`, compatível com as faixas das SE 48–50) reduz o ganho médio para **`41,5%` a `30,7%`**.
     - Usar a contagem bruta digitada em tempo real (35%–50% de completude) faz o ganho desabar para **`-14,88%` (pior que a média sazonal) a `+14,18%`**.
  2. **Vazamento 1 (climatologia dos preditores):** `preditores()` subtrai `w.groupby("sclim")[vs].transform("mean")` calculado sobre **toda a série `2008–2026`** antes do corte treino/teste, vazando informação do ano de teste e do futuro em `so_passado`. Removendo esse vazamento, o ganho de `so_passado | temporada | sazonal+clima vs sazonal` cai de **`-1,493%` para `-2,332%`**, e `so_passado | 4sem | persistencia+clima vs persistencia` cai de **`-0,339%` para `-1,580%`**.
  3. **Vazamento 2 (fronteira de `LOO` para `h > 0`):** Em `deixa_um_ano_fora`, quando o teste é o ano `t`, o treino inclui o ano `t+1`, cujas primeiras `h` semanas leem `w.y.shift(h)` diretamente do final do **ano de teste `t`** (`60` linhas vazadas para `h=4`, `120` para `h=8`, `180` para `h=12`). Em `so_passado` esse vazamento é nulo e no `LOO` seu efeito numérico isolado é pequeno (`46,81%` → `46,78%`), mas constitui defeito formal de validação.
- **Correção pedida:**
  1. Calcular a média climática sazonal (`sclim`) **estritamente dentro do conjunto de treino** em cada dobra de `validacao()` e excluir do treino do `LOO` as linhas cuja defasagem `shift(h)` pertença ao ano de teste `t`.
  2. Explicitar no texto e na tabela da Seção 3 que `47%` é um **teto idealizado sobre dados já consolidados** (sem atraso de digitação) e reportar o ganho efetivo sob atraso operacional real de 2–4 semanas (`~27%–36%`) ou sob *nowcasting*.

#### [B2] Probabilidade de `4,5%` para "5 de 7 anos secos" usa taxa-base incorreta (`1/3` vs `40,0%` empírico) e atribui ao GHCN referência "1951 a 1980" inexistente
- **Gravidade:** `bloqueante` (Item 3)
- **Local:**
  - `reports/007-chuva-e-dengue-2027.md` (Seção 2, linhas 118–120)
  - `scripts/sprint3/d_dengue/03_analisar.py` (linhas 118–125 e 140)
  - `data/sprint3/d_dengue/resultados.json` (`p_acaso_desde_1951 = 0.045`, `ghcn_1951_1980_media_mm`)
  - `reports/facts/propostas/S3D.md` (`NOVO-S3D-12`)
- **Evidência:**
  1. **Taxa-base falsa no cálculo de `4,5%`:** `p_acaso_desde_1951` aplica distribuição binomial com `p = 1/3 (33,3%)`, assumindo que um terço dos anos da série são "secos". Contudo, na série construída pelo próprio script, os tercis de `1991–2020` classificam **`21 de 53` anos (`39,6%`)** da Funceme (`1974–2026`) como secos (porque `1974–1990`, com apenas 1–3 postos, foi mais seco que `1991–2020`), e no GHCN (`1951–1973`) **`9 de 22` anos válidos (`40,9%`)** ficam `<= t1` (`771,8 mm`). No conjunto combinado de **75 anos válidos (`1951–2026`)**, **`30` anos (`40,0%`)** são secos. Recalculando com a taxa empírica real (`p = 0,40`), a probabilidade de `>= 5` secos em 7 sobe para **`9,63%` (binomial)** ou **`8,56%` (teste hipergeométrico exato sem reposição)** — mais que o dobro de `4,5%` e **acima de 5%**.
  2. **Erro factual na janela GHCN ("1951 a 1980"):** A estação GHCN `BR028724960` possui dados válidos apenas até **1976** (e falha em 1961: apenas 28 dias válidos na quadra). Logo, `ghcn_1951_1980_media_mm` (`1.018,3 mm`) e o tercil `771,8 mm` foram calculados sobre **25 anos (`1951–1976`, sem 1961)**, com zero dados de `1977–1980`, contradizendo a frase *"média local de 1951 a 1980"*.
- **Correção pedida:** Substituir o cálculo binomial com `p = 1/3` pelo teste com taxa-base empírica / hipergeométrico (ou calcular o tercil sobre a série inteira coerente e declarar `p = 8,6%–9,6%`), remover a impressão de significância a 5% (`4,5%`), corrigir a referência GHCN de `"1951 a 1980"` para `"1951 a 1976 (25 anos válidos, sem 1961)"` e atualizar `NOVO-S3D-12`.

#### [B3] Resposta de destaque *"Há epidemia em Fortaleza agora? Pelo critério da Prefeitura, não."* cria risco de falsa segurança
- **Gravidade:** `bloqueante` (Item 6)
- **Local:**
  - `reports/007-chuva-e-dengue-2027.md` ("Respostas curtas", item 3, linhas 14–16; Seção 1, linha 77)
  - `reports/facts/propostas/S3D.md` (`NOVO-S3D-04`)
- **Evidência:**
  1. O número **`0 de 49 semanas`** acima do limite confere integralmente em `simda_dengue_diagrama.html` (`pico = 4,2/100 mil` na SE 30 vs `limite = 22,4`; SE 50–52 sem dado).
  2. Porém, o próprio **Plano de Contingência 2026 da SMS (págs. 33–34, Figura 10)** evidencia que o limite epidêmico do diagrama municipal (atingindo **`52,1` confirmados/100 mil/semana** na SE 18, ou ~1.345 confirmados em uma única semana) é tão elevado que a SMS declara que **nem em 2022 — ano com `17.702` casos confirmados e `40.317` notificados em Fortaleza — a incidência ultrapassou o limite** (na Figura 10 apenas tangencia a curva azul em 1 semana).
  3. Além disso, o diagrama mede casos **confirmados** (sujeitos a meses de atraso laboratorial/clínico; SE 50–52 estão vazias e 2025 subiu de 301 para 410 após janeiro), teve a **SE 44 acima da média** (`2,4` vs `2,2`, omitido no texto) e contrasta com o InfoDengue (3 semanas em nível laranja e `p_rt1 > 0,90` nas SE 47 e 49).
  4. Na seção "Respostas curtas" #3 — único trecho lido por muitos leitores — não há **nenhum aviso** sobre o limite muito alto nem sobre o atraso de confirmação; a ressalva só aparece isolada na Seção 1, ainda rotulada como `(INFERIDO)` apesar de haver evidência documental direta no Plano da SMS.
- **Correção pedida:** Reescrever "Respostas curtas" #3 para incluir, no próprio parágrafo, a ressalva explícita de que o limite da SMS é muito alto (não disparou nem em 2022 com 17,7 mil confirmados) e depende de casos confirmados com atraso, citando o sinal laranja do InfoDengue; na Seção 1, ancorar a ressalva na pág. 33–34 do Plano da SMS (deixando de ser apenas `INFERIDO`) e mencionar a SE 44 acima da média.

#### [B4] Pontos cegos na suíte de testes deixam passar corrupção total do diagrama SMS 2026 e inflação de `+50%` em 2026 no InfoDengue
- **Gravidade:** `bloqueante` (Item 10)
- **Local:**
  - `scripts/sprint3/d_dengue/02_processar.py` (`sms_extras()` linhas 86–98; `conciliar()` linhas 101–109)
  - `scripts/sprint3/d_dengue/04_testar.py` (`checar()` linhas 24–45)
- **Evidência:** Ao plantar 4 erros sutis independentes (mantendo o manifesto coerente, exatamente como faz `04_testar.py --plantar`), **3 passaram completamente batido** em `checar()`:
  1. **Zerar todas as incidências de 2026 em `simda_dengue_diagrama.html`:** **`PASSOU BATIDO`**. `sms_extras()` só testa `len == 52` e `limite > media`, sem jamais cruzar `incidencia` com `simda_dengue_semana_2026` nem verificar valores não nulos/plausíveis.
  2. **Inflar em `+50%` todos os `casos` (e estimativas) de 2026 em `infodengue_dengue.csv`:** **`PASSOU BATIDO`**. `conciliar()` filtra `j = j[j.ano <= 2025]`, deixando 2026 — o ano mais relevante do relatório — sem nenhuma conciliação com o SIMDA.
  3. **Inverter o sinal do ONI DJF 2024 (`+1,84` → `-1,84`) em `noaa_oni.txt`:** **`PASSOU BATIDO`** em `checar()` (só ancora `1998`, `2016` e `2011`; só seria barrado pelo `assert` hardcoded em `03_analisar.py`).
- **Correção pedida:** Adicionar em `02_processar.py` / `04_testar.py`: (a) conciliação InfoDengue × SIMDA também para **2026** (ao menos até `SE 42`, onde ambos são consolidados); (b) conferência cruzada de `diagrama_2026.csv` (soma/pico de incidências contra `confirmados` de `simda_dengue_semana_2026` dividido pela população); (c) âncora de `2024 > 1,5` no ONI; e incluir esses casos na suíte `--plantar`.

---

### Achados Relevantes

#### [R1] Bloco sobre a vacina Butantan-DV omite denominador (`500 mil doses / 0,008%`) e proteção mantida, podendo desestimular vacinação
- **Gravidade:** `relevante` (Item 7)
- **Local:** `reports/007-chuva-e-dengue-2027.md` (Seção 1, subseção "Vacina", linhas 101–104); `reports/facts/propostas/S3D.md` (`NOVO-S3D-17`)
- **Evidência:** O texto informa *"uso paralisado desde 08/06/2026 para investigar 42 casos com sinais de alerta, entre eles dois óbitos. O governo informou não haver relação de causa estabelecida"*, omitindo três fatos centrais presentes no próprio arquivo bruto `agenciagov_butantan.html`: (1) trata-se de eventos raros correspondentes a **`0,008%` de `500 mil doses aplicadas`**; (2) a suspensão preventiva **não invalida a eficácia nem a proteção de quem já se vacinou**; (3) a estratégia piloto restringia-se a profissionais da APS e a 3 municípios (`Botucatu/SP`, `Maranguape/CE`, `Nova Lima/MG`) + Araguaína/TO — não ao público geral de Fortaleza — e **não afetou a Qdenga (Takeda)**, que continua ofertada no SUS para crianças e adolescentes de 10 a 14 anos em Fortaleza. Adicionalmente, a frase *"A imprensa ainda dava a vacina como suspensa no fim de dezembro"* não possui fonte registrada no manifesto.
- **Correção pedida:** Incluir o denominador (`500 mil doses`, `0,008%`), esclarecer que a suspensão foi preventiva, restrita ao piloto da Butantan-DV e **não afeta a oferta nem a segurança da Qdenga** para 10–14 anos em Fortaleza, e ou citar/arquivar a fonte da informação de dezembro ou restringir o texto ao que está documentado nas fontes oficiais.

#### [R2] Fragilidade do "5 de 7" frente a estação única, cortes de ONI (`1,8`; `2,0`) e omissão de 1966 e 2010
- **Gravidade:** `relevante` (Item 3)
- **Local:** `reports/007-chuva-e-dengue-2027.md` (Respostas curtas #1, Seção 2); `data/sprint3/d_dengue/quadra_chuvosa_por_ano.csv` (linha de `2010`)
- **Evidência:** O placar "5 de 7" não resiste a nenhuma estação individual no período recente (`Pici`: `2/4`, `p=40,7%`; `Castelão`: `2/4`; `Messejana`: `2/3`; `Água Fria`: `0/2`; apenas `Funceme #47` dá `3/3`, mas encerrou em 2008 antes de 2016 e 2024) nem aos cortes `ONI DJF >= 1,8` (`2/4`, `p=40,7%`) ou `>= 2,0` (`2/3`, `p=25,9%`). Por outro lado, o corte exclusivo em `DJF >= 1,5` omite dois El Niños fortes clássicos da NOAA com pico em `OND`/`NDJ`: **1965–66** (`OND = 1,82`, `NDJ = 1,60`, `DJF = 1,38`; seco no GHCN: `748,6 mm`) e **2009–10** (`NDJ = 1,50`, `DJF = 1,47`; seco na Funceme: `629,6 mm`). Em `quadra_chuvosa_por_ano.csv`, `oni_djf` de `2010` aparece arredondado como **`1.5`**, criando contradição aparente com a exclusão de `2010` da tabela de `ONI >= 1,5`.
- **Correção pedida:** Documentar a sensibilidade a estação única (Pici), a cortes `1,8`/`2,0` e à definição NOAA por pico sazonal (explicando por que `1966` e `2010` ficaram fora de `DJF >= 1,5`), e gravar `oni_djf` com 2 casas decimais no CSV para evitar que `1,47` apareça como `1,5`.

#### [R3] Enunciado categórico em `NOVO-S3D-15` ("Clima não melhora a previsão") excede o poder estatístico do teste
- **Gravidade:** `relevante` (Item 4)
- **Local:** `reports/facts/propostas/S3D.md` (`NOVO-S3D-15`); `reports/007-chuva-e-dengue-2027.md` (Seção 3)
- **Evidência:** A curva de poder independente confirma que o método (regressão linear Ridge sobre anomalias de 16 anos) não detecta um efeito real de **`+35%` por desvio-padrão** (`ef=0,30`: associação não significativa, ganho LOO `-0,49%`) e apresenta IC 95% cruzando zero até efeitos muito grandes de **`+49%` a `+82%` por DP** (`ef=0,40` a `0,60`: ganho `+0,86%` a `+2,99%`, IC `[-2,4%, +3,7%]` e `[-3,6%, +7,9%]`). Só efeitos extremos (`+122,6%` por DP, `ef=0,80`) atingem ganho positivo claro (`+10,8%`, IC `[1,7%, 18,8%]`). O report faz ressalva qualitativa na Seção 3, mas sem quantificar o efeito mínimo detectável e resumindo o fato em `NOVO-S3D-15` como afirmação geral *"Clima não melhora a previsão de dengue em Fortaleza"*.
- **Correção pedida:** Reformular `NOVO-S3D-15` para *"Modelo linear Ridge com clima (16 anos) não superou a média sazonal na previsão semanal de dengue em Fortaleza"* e citar explicitamente no texto da Seção 3 que o teste só detectaria efeitos climáticos extremos (acima de ~`+80%` a `+120%` por desvio-padrão).

#### [R4] Omissões contextuais nos resumos dos relatórios InfoDengue 04/2026, 06/2026 e IMDC
- **Gravidade:** `relevante` (Item 5)
- **Local:** `reports/007-chuva-e-dengue-2027.md` (Seção 4, tabela e pontos de atenção, linhas 151–169)
- **Evidência:** (1) Na Tabela 2 do InfoDengue 04/2026 (pág. 25), a faixa `12.053 a 45.749` do Ceará é um **intervalo de 80%** (omitido no report). (2) No InfoDengue 06/2026 (págs. 23–24, Figura 21), o texto da Região Nordeste atribui a antecipação especificamente a **AL e RN** e o risco de maior intensidade a **BA e SE** — não ao Ceará (onde a mediana do modelo com El Niño acompanha o ensemble até jan/2027). (3) Na Figura 12 do IMDC (pág. 13), embora a mediana acumulada do CE (`19.376`) seja `-2,8%` abaixo de 2025–26 (`19.936`), o limite superior do intervalo de 80% sobe bem acima de 2025–26, contextualizando parcialmente a contradição com o texto.
- **Correção pedida:** Informar que o intervalo do InfoDengue 04/2026 é de 80%, precisar que o relatório 06/2026 destaca AL/RN e BA/SE no Nordeste (e não o CE especificamente) e mencionar a banda superior de 80% da Figura 12 ao comentar a contradição do IMDC.

#### [R5] Licença da Agência Gov registrada erroneamente como "Não localizada" apesar de constar no HTML
- **Gravidade:** `relevante` (Item 9)
- **Local:** `scripts/sprint3/d_dengue/01_coletar.py` (linha 35), `data/sprint3/d_dengue/manifesto_fontes.json`, `reports/007-chuva-e-dengue-2027.md` (Seção "Fontes", linha 237)
- **Evidência:** O arquivo coletado `raw/20261229T190522Z/agenciagov_butantan.html` (linha 277) contém aviso expresso: **`"A reprodução é gratuita desde que citada a fonte"`**. Tanto o script quanto o manifesto e a tabela de fontes do report informam `"Não localizada"`.
- **Correção pedida:** Atualizar `LIC["agenciagov.ebc.com.br"]`, `manifesto_fontes.json` e a tabela de Fontes do Report #007 com os termos reais da Agência Gov.

---

### Achados Menores

- **[M1] (Itens 1 e 9) — Leitura de coleta potencialmente obsoleta em `04_testar.py`:** `04_testar.py` linha 52 usa `next((BASE / "raw").glob("2026*/funceme_postos.zip"))`, abrindo a pasta mais antiga (`20261229T185709Z`) em vez de `coleta_atual` (`20261229T190522Z`) do manifesto. *Correção:* ler `coleta_atual` de `manifesto_fontes.json`.
- **[M2] (Item 2) — Precisão textual na comparação InfoDengue × SIMDA:** O report afirma *"Os totais diferem até 5% de 2011 em diante"* e *"correlação semanal de 0,986"*. Na realidade, a diferença chega a **`+5,71%` em 2014** (`11.290` vs `10.680`; `+5,46%` sem SE 53), `+5,33%` em 2018 e `+5,25%` em 2013; a correlação `0,986` (`0,9857`) é **Pearson em `log1p`** (linear é `0,9988`; Spearman é `0,9836`). Além disso, `simda_consolidado.html` traz `6.956` notificados em 2026 contra `6.949` na soma semanal (`+7`), mantendo `1.608` confirmados idênticos. *Correção:* ajustar para `"até 6%"` e explicitar `"correlação em escala logarítmica"`.
- **[M3] (Item 8) — Clareza metodológica no calendário:** O texto menciona `"semanas 0 ou 3"` sem explicar que "semana 0" significa a última semana de dezembro do ano anterior (por ser semana relativa a 1º de janeiro), e não informa na tabela que o pico usa média móvel centrada de 5 semanas com corte `sem <= 40`. *Correção:* adicionar nota explicativa curta na Seção 6.
- **[M4] (Item 7) — Nuance histórica de DENV-3 (2003–2007) e discrepância menor de período na SMS:** O Plano da SMS (pág. 12) confirma *"não foram registradas grandes epidemias"* em 2003–2007, mas a pág. 29 registra seis anos com TI > 300/100 mil entre 1999 e 2006 (pico de 661/100 mil em 2006), ou seja, ausência de megaepidemias (> 1.200/100 mil), não ausência de surtos. Na pág. 50 do Plano, o texto cita `"2020 a 2025"` enquanto a legenda da Figura 16 cita `"2019 a 2025"` (inconsistência da própria SMS). *Correção:* registrar a nuance de 2003–2007 se o texto for revisado.
- **[M5] (Item 3) — Efeito de mudança de rede em `10 de 21` quadras secas com `>= 100 mm`:** Em `NOVO-S3D-14` há ressalva de que a rede mudou de tamanho, mas no corpo do Report #007 (Seção 2, linha 124) a ressalva não aparece: no posto **Pici** isoladamente (`1990–2026`), apenas **`2 de 12`** quadras secas (`2012` e `2018`) tiveram dia `>= 100 mm`, contra `10 de 21` buscando o máximo entre até 5 postos. *Correção:* acrescentar breve nota na linha 124 sobre o efeito da ampliação de 1 para 5 postos.

---

## 3. Detalhamento Técnico por Item (Itens 1 a 10)

### Item 1 — Reexecução isolada de `02`, `03` e `04` fora do repositório (`APROVADO`)
- **Procedimento:** Scripts (`01` a `04`), `manifesto_fontes.json` e `raw/` (removendo `raw/derivado/`) foram copiados para `<pasta temporária>\audit_s3d\repro_copy\`. Executados `02_processar.py`, `03_analisar.py`, `04_testar.py` e `04_testar.py --plantar` via `uv run` com dependências inline.
- **Resultado:** Todos terminaram com código `0`. Os SHA-256 dos **5 arquivos versionados** (`arboviroses_por_ano.csv`, `associacao_por_defasagem.csv`, `calendario_por_ano.csv`, `quadra_chuvosa_por_ano.csv`, `resultados.json`) e dos **11 CSVs derivados** em `raw/derivado/` são **100% idênticos byte-a-byte** aos entregues no repositório. Os 10 erros plantados em `04_testar.py --plantar` foram todos pegos (`10/10`). Ver achado menor `[M1]`.

### Item 2 — Dengue, SIMDA e resolução do enigma `notif_accum_year = 936` vs `7.098` (`APROVADO_COM_RESSALVA`)
- **Recálculo independente dos brutos:**
  - Todos os totais anuais de `arboviroses_por_ano.csv` e da tabela do Report #007 (notificados e prováveis InfoDengue; notificados e confirmados SMS; chikungunya e zika) foram recalculados do zero a partir dos CSVs e HTMLs brutos com **100% de concordância**.
  - **SE 1 a 42 (2026 vs 2025):** Notificados InfoDengue = **`6.530` vs `5.423`** (razão `1,2041`, `+20,4%`; posição **`14º de 17 anos`**); Confirmados SMS = **`1.557` vs `381`** (razão `4,0866`, `4,1×`); Total 2026 vs 2025 confirmados = `1.608` vs `410` (`3,92×`).
  - **Correlação semanal InfoDengue × SIMDA (`2010–2025`, `n = 832`):** Pearson em `log1p` = **`0,985746` (`0,986`)**; Pearson linear = `0,998814`; Spearman = `0,983562`. Em `2010–2026` (`n = 881`), `log1p` Pearson = `0,986062`. Ver `[M2]`.
- **Explicação definitiva de `notif_accum_year = 936` (sondagem anterior) vs `7.098` (report):**
  Em 4 consultas sequenciais ao vivo à API `https://info.dengue.mat.br/api/alertcity` (intervalo de 1,2 s, `geocode=2304400&disease=dengue&format=csv`) em 29/12/2026, verificou-se empiricamente o comportamento exato da coluna `notif_accum_year`:

| Consulta à API InfoDengue | Linhas retornadas | Última SE | Soma de `casos` no recorte | Valor de `notif_accum_year` (repetido em todas as linhas) |
| :--- | :---: | :---: | ---: | ---: |
| `ey_start=2010&ey_end=2026&ew_start=1&ew_end=53` | 885 | `202650` | **395.187** (2026 = `7.098`) | **`395.187`** |
| `ey_start=2026&ey_end=2026&ew_start=1&ew_end=53` | 50 | `202650` | **7.098** | **`7.098`** |
| `ey_start=2026&ey_end=2026&ew_start=40&ew_end=53` | 11 | `202650` | **936** | **`936`** |
| `ey_start=2026&ey_end=2026&ew_start=45&ew_end=53` | 6 | `202650` | **359** | **`359`** |

  - **Conclusão:** Apesar do nome, `notif_accum_year` na API `/api/alertcity` **não** retorna o acumulado do ano-calendário de cada linha — retorna a **soma total da coluna `casos` sobre a janela exata solicitada nos parâmetros `ey_start`/`ew_start`..`ey_end`/`ew_end`**. A sondagem anterior consultou o recorte da temporada epidemiológica 2026/27 a partir da **SE 40** (`SE 40` a `SE 50` de 2026: `121+118+129+105+104+77+91+86+53+46+6 = 936`), obtendo `936`. O campo correto para o ano-calendário de 2026 é a soma de `casos` da SE 1 à SE 50: **`7.098` notificados**. O report está correto nesse ponto.

### Item 3 — Chuva, tercis, "5 de 7" pós-El Niño forte e teste de `4,5%` (`REPROVADO`)
- **Recálculo independente:** `1.080,388 mm` (normal multi-posto 1991–2020, `>= 115` dias), tercis `959,467 mm` e `1.161,033 mm`, e todos os valores da tabela pós-El Niño (`1983: 632,8 mm / -41,4%`, `1992: 806,1 / -25,4%`, `1998: 678,4 / -37,2%`, `2016: 989,2 / -8,4%`, `2024: 1.784,5 / +65,2%`) conferem. Em `1983`, apenas o posto `47 (FUNCEME)` possui dados (`120` dias; os outros 4 postos têm `0` dias).
- **Lista de El Niños fortes no ONI (`noaa_oni.txt`):** Para a definição adotada (`SEAS == "DJF"`, `ANOM >= 1,5`), os 7 anos desde 1951 conferem exatamente: `1958 (1,69)`, `1973 (1,55)`, `1983 (2,14)`, `1992 (1,54)`, `1998 (2,22)`, `2016 (2,50)` e `2024 (1,84)`. Porém, sob a definição climática padrão da NOAA (pico do episódio `>= 1,5` entre `JAS` e `MAM`), há **9 episódios** desde 1951 — a janela `DJF` exclui **`1966`** (`OND = 1,82`, `NDJ = 1,60`, `DJF = 1,38`; seco no GHCN com `748,6 mm`) e **`2010`** (`NDJ = 1,50`, `DJF = 1,47`; seco na Funceme com `629,6 mm`, e exibido arredondado como `1.5` em `quadra_chuvosa_por_ano.csv`).
- **Tabela de sensibilidade independente (estação única, cortes ONI, janelas e premissa de taxa-base):**

| Série / Regra | Normal usada (`n`) | Corte ONI | Secos / Total | Anos incluídos | `p` binomial (`1/3`) | Taxa seca empírica | `p` binomial (empírico) |
| :--- | :--- | :---: | :---: | :--- | :---: | :---: | :---: |
| **Combinada report (GHCN + Funceme)** | `1951–76` (25) + `1991–20` (30) | `DJF >= 1,5` | **5 / 7** | 58, 73, 83, 92, 98, 16, 24 | **4,53%** | **40,0% (30/75)** | **9,63%** *(hipergeom. 8,56%)* |
| Combinada (GHCN + Funceme) | idem | `DJF >= 1,8` | **2 / 4** | 83, 98, 16, 24 | 40,74% | 40,0% | 52,48% |
| Combinada (GHCN + Funceme) | idem | `DJF >= 2,0` | **2 / 3** | 83, 98, 16 | 25,93% | 40,0% | 35,20% |
| Combinada (GHCN + Funceme) | idem | `NDJ >= 1,5` | **6 / 8** | 58, 66, 73, 83, 98, 10, 16, 24 | 1,97% | 40,0% | 4,98% |
| Combinada (GHCN + Funceme) | idem | `OND >= 1,5` | **4 / 6** | 66, 73, 83, 98, 16, 24 | 10,01% | 40,0% | 17,92% |
| Combinada (GHCN + Funceme) | idem | `Pico >= 1,5` | **7 / 9** | 58, 66, 73, 83, 92, 98, 10, 16, 24 | 0,83% | 40,0% | 2,50% |
| Só Funceme multi-posto (`1974–2026`) | `1991–2020` (30) | `DJF >= 1,5` | **3 / 5** | 83, 92, 98, 16, 24 | 20,99% | 39,6% (21/53) | 31,09% |
| Estação única **Pici** (`1990–2026`) | `1991–2020` (30) | `DJF >= 1,5` | **2 / 4** | 92, 98, 16, 24 | 40,74% | 32,4% (12/37) | 39,14% |
| Estação única **Pici** (`1990–2026`) | `1991–2020` (30) | `DJF >= 1,8` | **1 / 3** | 98, 16, 24 | 70,37% | 32,4% | 69,15% |
| Estação única **Castelão** (`1988–2025`) | `1991–2020` (29) | `DJF >= 1,5` | **2 / 4** | 92, 98, 16, 24 | 40,74% | 37,8% | 48,71% |
| Estação única **Funceme #47** (`1974–2008`) | `1991–2008` (18) | `DJF >= 1,5` | **3 / 3** | 83, 92, 98 *(sem 16 e 24)* | 3,70% | 40,0% | 6,40% |
| Estação única **Água Fria** (`1999–2026`) | `1999–2020` (22) | `DJF >= 1,5` | **0 / 2** | 16, 24 | 100,0% | 35,7% | 100,0% |

- **Conclusão do Item 3:** Ver `[B2]` e `[R2]`. O "5 de 7" não resiste a estação única recente nem aos cortes `1,8`/`2,0`, o valor de `4,5%` viola a taxa-base empírica real da série (`40,0%`), e a referência `"1951 a 1980"` do GHCN é factualmente incorreta (`1951–1976`).

### Item 4 — Modelo: vazamento, realismo dos `47%` a 4 semanas e poder estatístico (`REPROVADO`)
- **Auditoria de vazamento (código próprio sem vazamento vs original):**

| Esquema / Comparação | Original (`03_analisar.py`) | Estrito (sem vazamento) | Linhas de fronteira vazadas no original |
| :--- | :---: | :---: | :---: |
| `LOO | temporada (h=0) | saz+clima vs saz` | `-1,605%` | `-1,592%` | 0 *(mas vazava climatologia)* |
| `so_passado | temporada (h=0) | saz+clima vs saz` | `-1,493%` | **`-2,332%`** | 0 *(vazava climatologia futura)* |
| `LOO | 4 sem | persistência vs saz` | `+46,806%` | `+46,784%` | **60** |
| `LOO | 8 sem | persistência vs saz` | `+27,089%` | `+26,937%` | **120** |
| `LOO | 12 sem | persistência vs saz` | `+14,695%` | `+14,693%` | **180** |
| `so_passado | 4 sem | pers+clima vs pers` | `-0,339%` | **`-1,580%`** | 0 *(vazava climatologia futura)* |

  - Confirmado que `prever()` **não** vaza o nível do ano de teste nem a sazonalidade de `y` (calculada apenas em `tr`), diferentemente da correlação parcial em `associacao()` (onde dummies anuais são removidos descritivamente). Porém, há os 2 vazamentos reais acima em `preditores()` e na fronteira de `LOO`.
- **Realismo dos `47%` a 4 semanas sob atraso de digitação:**
  - Com base na própria curva de atraso de 2026 (`SE 50`: `5%` digitado, log-DP `0,45`; `SE 49`: `35%`, log-DP `0,28`; `SE 48`: `49%`, log-DP `0,22`; `SE 47`: `72%`, log-DP `0,14`):
    - **Esperando consolidação** (`+1` a `+4` semanas de defasagem efetiva): ganho LOO cai de `46,78%` → **`40,40%` (+1 sem.)**, **`35,71%` (+2 sem.)**, **`31,21%` (+3 sem.)**, **`26,94%` (+4 sem.)**.
    - **Usando *nowcasting* em tempo real** (`DP = 0,25` a `0,45`, média de 50 simulações): ganho cai para **`41,51%` (DP 0,25)**, **`36,83%` (DP 0,35)** e **`30,68%` (DP 0,45)**.
    - **Usando contagem bruta sem correção** (`35%`, `50%`, `72%` de completude): ganho despenca para **`-14,88%`**, **`+14,18%`** e **`+37,95%`**.
- **Curva de poder (controle positivo):** `ef = 0,15` (`+16%/dp`) → `sig=False`, ganho `-1,65%`; `ef = 0,30` (`+35%/dp`) → `sig=False`, ganho `-0,49%`; `ef = 0,40` (`+49%/dp`) → `sig=True`, ganho `+0,86%` IC `[-2,42, +3,67]`; `ef = 0,60` (`+82%/dp`) → `sig=True`, ganho `+2,99%` IC `[-3,58, +7,92]`; `ef = 0,80` (`+123%/dp`) → `sig=True`, ganho `+10,75%` IC `[+1,72, +18,75]`. Ver `[B1]` e `[R3]`.

### Item 5 — Documentos oficiais (PDF original em texto e imagem) e contradição IMDC (`APROVADO_COM_RESSALVA`)
Todos os documentos foram inspecionados nos PDFs brutos de `raw/20261229T190522Z/` (texto extraído **e** renderização visual das páginas de tabela e citações):

| Documento (data no PDF) | Trechos / Números verificados no PDF (texto + imagem) | Conferência |
| :--- | :--- | :---: |
| **NI 10/2026** (05/07/2026, ass. 08/07) | PB, CE, BA (item 4.2, p. 3); `"não está previsto efeito agravante"` (item 4.3, p. 3); seca → reserva de água e criadouros (item 2.2, p. 1). | **100% exato** |
| **NI 15/2026** (14/12/2026, ass. 16/12) | RN, CE, BA (item 4.2, p. 4); epidemia no CE em 2026 (item 3.6, p. 2); `"gatilho de contingência"` / `"não como base quantitativa"` (item 4.5, p. 5); Rel. 06 versão `20/11/2026` (item 7.10, p. 7); **Tabela 1 (imagem p. 7)**: CE `19.962` (`215,4`/100k) vs `5.310` (`57,3`), SE 27–49 `10.984` vs `1.835` (`+498,6%`). | **100% exato** |
| **InfoDengue 02/2026** (30/06/2026) | p. 4: Centro-Oeste e Nordeste: `"protetor ou neutro"`. | **100% exato** |
| **InfoDengue 03/2026** (25/08/2026) | p. 8: Centro-Oeste e Nordeste: `"efeito neutro ou pouco expressivo"`. | **100% exato** |
| **InfoDengue 04/2026** (15/09/2026) | p. 8: inclui Nordeste em cenários mais intensos; **Tabela 2 (imagem p. 25)**: CE = **`21.236` (`12.053` a `45.749`)** sem El Niño. *(Omitiu que IC é de 80%)*. | **Exato** *(ver `[R4]`)* |
| **InfoDengue 05/2026** (07/10/2026) | p. 5: `"Fortaleza, na mesma UF, está abaixo da referência (0,75), a anomalia cearense é concentrada no interior, não na capital."` | **100% exato** |
| **InfoDengue 06/2026** (15/12/2026) | p. 1 (data `15/12/2026`), p. 17 e p. 25 (possível antecipação no Nordeste); p. 23–24 (Fig. 21): destaca **BA/SE** e **AL/RN**, não o CE especificamente. | **Parcial** *(ver `[R4]`)* |
| **Relatório IMDC 2026** (06/11/2026) | **Tabela 1 (imagem p. 12, Dengue)**: CE **`19.376`** (`209,05`/100k) previstos vs **`19.936`** (`215,09`/100k) observados (`-2,8%`). **Seção 5.1.2 (p. 13)**: diz *"temporada epidêmica mais intensa em RN, CE e BA"*. **Tabela 2 (imagem p. 19, Chikungunya)**: CE **`4.690`** (`50,60`/100k) vs **`654`** (`7,06`/100k) (`7,17×`). | **100% exato** *(contradição real)* |

- **Diagnóstico da contradição do IMDC:** Ambas as colunas da Tabela 1 (pág. 12) e da Tabela 2 (pág. 19) comparam exatamente o **mesmo período (`SE 41 a SE 40`: 2026–2027 previsto vs 2025–2026 observado)** e a **mesma definição (total de casos prováveis e incidência acumulada/100 mil)**. Portanto, a contradição entre o texto (pág. 13: *"mais intensa em RN, CE e BA"*) e a Tabela 1 (CE: `19.376` vs `19.936`, `-2,8%`) **é real** para o acumulado mediano da temporada (enquanto RN `+44%` e BA `+24%` sobem de fato, e na chikungunya CE salta `7,17×`). A Figura 12 (pág. 13) mostra que a banda superior de 80% do CE sobe bem acima de 2025–26, mas o texto não qualifica isso.

### Item 6 — "0 de 49 semanas" acima do limite e falsa segurança (`REPROVADO`)
- Conferido em `simda_dengue_diagrama.html` (`Tabela 1`): `49` semanas com incidência preenchida (`SE 1`–`49`; `SE 50`–`52` vazias), **`0` acima do limite** (`pico = 4,2`/100 mil na SE 30 para `limite = 22,4`; `media = 10,7`). Contudo, a **SE 44** ultrapassou a média (`2,4` vs `2,2`) e a **SE 43** igualou (`2,3` vs `2,3`), o limite chega a **`52,1`/100 mil/semana** na SE 18, e o **Plano de Contingência 2026 da SMS (págs. 33–34, Figura 10)** mostra que nem o ano epidêmico de **2022 (`17.702` confirmados)** foi considerado acima do limite pela SMS. Ver achado bloqueante `[B3]`.

### Item 7 — Vacina Butantan-DV, DENV-3 e `1.735` mortes (`APROVADO_COM_RESSALVA`)
- **Butantan-DV:** Conferido em `agenciagov_butantan.html` (08/06/2026): 42 casos com sinais de alerta, 3 graves, 2 óbitos em investigação, `0,008%` de `500 mil` doses, sem causalidade estabelecida. Busca externa confirma que a Anvisa instaurou GT/painel de especialistas e não houve retomada oficial até o fim de 2026, mantendo a **Qdenga** inalterada. O texto não afirma causalidade, mas pode desestimular a vacinação por omitir o denominador `500 mil doses (0,008%)` e o status normal da Qdenga — ver `[R1]`.
- **DENV-3:** Conferido em `simda_dengue_sorotipo_2026.html` (`298` amostras: `271` DENV-2 [`90,9%`], `19` DENV-3 [`6,4%`], `7` DENV-1, `1` DENV-4), `simda_dengue_circulacao.html` (2026: reintrodução DENV-3) e `sms_plano_contingencia_2026.pdf` (pág. 12: 2003–2007 sem grandes epidemias; pág. 72: Qdenga 10–14 anos desde maio/2024; pág. 50 Fig. 16: depósitos A2 entre ~27% e ~35%). Sem causalidade indevida; ver `[M4]`.
- **`1.735` mortes (Monteiro dos Santos et al., 2024):** Conferido no XML original (`santos_2024_plosone.xml`): `Fortaleza: 1,735 (1,271–2,226)` mortes excedentes durante ondas de calor (`2000–2018`, Região Metropolitana de Fortaleza). Texto corretamente qualifica RMF ≠ capital, não afirma causalidade individual indevida e informa não reprodução.
- **Lowe et al. (2021):** Conferido em `lowe_2021_resumo.json`: `RR 1,43 [1,22–1,67]` a 4 meses após seca extrema; `1,60 [1,33–1,92]` em áreas muito urbanizadas; devidamente qualificado como associação nacional.

### Item 8 — Calendário (semanas `2`, `10`, `17`) e datas de 2027 (`APROVADO`)
- **Recálculo independente das estatísticas (`2010–2025`):**
  - Começo da subida (`inicio_se_rel`): mediana **`2,0`**, Q1 `0,8` (1), Q3 `3,0`. Sensibilidade `1,25×` / `2×`: medianas `0,2` e `3,3`.
  - 10% dos casos (`dez_por_cento_se`): mediana **`10,0`**, Q1 `6,8` (7), Q3 `11,2` (11).
  - Pico (`pico_se`, média móvel 5 sem., `sem <= 40`): mediana **`17,0`**, Q1 `13,8` (14), Q3 `21,2` (21). Sensibilidade com pico **bruto** semanal: mediana idêntica (**`17,0`**, Q1 `14,0`, Q3 `20,75`).
  - Intervalo início → pico: mediana **`15,0`** semanas (Q1 `11,5`, Q3 `19,2`).
- **Datas exatas das semanas epidemiológicas de 2027** *(SE 1 de 2027 começa domingo 03/01/2027, pois 01/01/2027 é sexta-feira e a primeira quarta-feira é 06/01/2027)*:
  - **SE 2:** `10/01/2027` a `16/01/2027` → report: `cerca de 10/01` (**exato**).
  - **SE 10:** `07/03/2027` a `13/03/2027` → report: `cerca de 07/03` (**exato**).
  - **SE 17:** `25/04/2027` a `01/05/2027` → report: `cerca de 25/04` (**exato**).
- Ver achado menor `[M3]`.

### Item 9 — Privacidade/PII, SHA-256, datas, URLs e licenças (`APROVADO_COM_RESSALVA`)
- **Varredura de PII / dados individuais de saúde:** Inspecionados todos os **154** arquivos não-binários em `data/sprint3/d_dengue/` (incluindo todas as 3 pastas em `raw/`: `20261229T185709Z`, `20261229T190116Z`, `20261229T190522Z`, e `raw/derivado/`) além da estrutura de `simda_dengue_obitos.html` (`42` linhas agregadas `Ano / Óbito`), `simda_dengue_sorotipo_2026.html` (agregado por bairro) e `simda_consolidado.html` (agregado por CORES). **Zero dado individual de saúde ou PII encontrado.** O único acerto de regex numérica de 15 dígitos (`233372142093243` em `santos_2024_plosone.xml`) foi verificado manualmente como número de artigo bibliográfico (*Gerontol. Geriatr. Med.*, vol. 6, 2020).
- **Integridade de SHA-256 e manifesto:** **`172/172`** registros de todas as 3 coletas em `manifesto_fontes.json` conferem exatamente em SHA-256 e tamanho; **0** arquivos fora do manifesto em `raw/`; **`19/19`** SHA-256 em `reports/facts/propostas/S3D.md` conferem com a coleta atual `20261229T190522Z`.
- **Conferência de URLs e datas:** Em verificação sequencial ao vivo (`>= 1,2 s`/host, `User-Agent` genérico) de **32 URLs** representativas de todos os 14 hosts do manifesto, **`32/32` retornaram HTTP 200**. Datas de coleta (`29/12/2026`) e datas internas dos documentos conferem.
- **Ressalvas:** Licença da Agência Gov consta no HTML e não foi registrada (`[R5]`); afirmação sobre imprensa em dezembro não tem URL no manifesto (`[R1]`).

### Item 10 — Reprodução de 4/10 erros plantados, 2+ erros próprios e afirmações sem lastro (`REPROVADO`)
- **4 de 10 erros plantados reproduzidos independentemente** (todos pegos por `02_processar.py` / `04_testar.py`):
  1. `arquivo: chikungunya no lugar da dengue` → **PEGO** (`dengue: prováveis acima de notificados`).
  2. `coluna: casos trocados por prováveis` → **PEGO** (`dengue: prováveis acima de notificados`).
  3. `unidade: chuva do Pici em polegadas` → **PEGO** (`quadra média do Pici fora do plausível: 43 mm`).
  4. `período: casos deslocados 26 semanas` → **PEGO** (`InfoDengue e SIMDA não concordam, r=-0.262`).
- **4 novos erros sutis plantados pela auditoria (contra `checar()` em cópia temporária com manifesto atualizado):**
  1. **Zerar todas as incidências de 2026 em `simda_dengue_diagrama.html`** → **`PASSOU BATIDO`** (`[B4]`).
  2. **Inflar em `+50%` os casos de 2026 em `infodengue_dengue.csv`** → **`PASSOU BATIDO`** (`[B4]`).
  3. **Inverter o sinal do ONI DJF 2024 (`+1,84` → `-1,84`) em `noaa_oni.txt`** → **`PASSOU BATIDO`** em `checar()` (`[B4]`).
  4. **Deslocar casos InfoDengue em 2 semanas** → **PEGO** (`r = 0,932 < 0,95`, bom ponto positivo da conciliação).
- **Afirmações no Report #007 não sustentadas integralmente pelos dados:**
  1. `"Casos recentes, para 4 semanas à frente: 47% melhor"` — só vale sobre dados consolidados retrospectivamente (`[B1]`).
  2. `"5 ou mais anos secos em 7 apareceriam por acaso em cerca de 4,5% das vezes"` — taxa-base empírica é `40,0%`, levando a `8,6%–9,6%` (`[B2]`).
  3. `"média local de 1951 a 1980"` (GHCN) — arquivo termina em `1976` (`[B2]`).
  4. `"Há epidemia em Fortaleza agora? Pelo critério da Prefeitura, não."` (sem ressalva visível no topo) — risco de falsa segurança diante do limite de 2022 e do atraso de confirmação (`[B3]`).
  5. `"A imprensa ainda dava a vacina como suspensa no fim de dezembro"` — sem fonte registrada (`[R1]`).
  6. `"Os totais diferem até 5% de 2011 em diante"` — diferença chega a `5,71%` em 2014 (`[M2]`).
  7. `"Clima não melhora a previsão de dengue em Fortaleza"` (`NOVO-S3D-15`) — generalização excessiva frente ao poder baixo do teste linear (`[R3]`).

---

## 4. Status Sugerido para os Fatos Propostos (`reports/facts/propostas/S3D.md`)

| ID | Fato resumido | Status Auditoria sugerido | Status Jurídico sugerido | Justificativa / Condição para promoção |
| :--- | :--- | :---: | :---: | :--- |
| `NOVO-S3D-01` | 1.608 confirmados em 2026 até SE 49 (SIMDA) | `AUDITADO` | `PENDENTE_REVISAO` | Conferido em `simda_consolidado.html` e `simda_dengue_semana_2026.html`. Painel sem licença confirmada (uso interno). |
| `NOVO-S3D-02` | 410 confirmados em 2025 no painel vs 301 no Plano (08/01/2026) | `AUDITADO` | `PENDENTE_REVISAO` | Conferido no SIMDA e no Plano SMS (págs. 28, 30 e 34). |
| `NOVO-S3D-03` | Notificados SE 1–42: 6.530 vs 5.423 (+20%), 14º de 17 | `AUDITADO` | `PENDENTE_REVISAO` | Recalculado de `infodengue_dengue.csv` (`+20,4%`, 14º/17). |
| `NOVO-S3D-04` | 0 de 49 semanas acima do limite epidêmico SMS | `AUDITADO` | `PENDENTE_REVISAO` | Número confere, mas **obrigatório** acompanhar nota de que o limite não foi atingido nem em 2022 (`17.702` confirmados, Plano SMS págs. 33–34) e usa confirmados com atraso (`[B3]`). |
| `NOVO-S3D-05` | Sorotipos 2026: 298 amostras (271 DENV-2, 19 DENV-3, 7 DENV-1, 1 DENV-4) | `AUDITADO` | `PENDENTE_REVISAO` | Conferido em `simda_dengue_sorotipo_2026.html` e `simda_dengue_circulacao.html`. |
| `NOVO-S3D-06` | Ceará SE 1–49 (NI 15/2026 Tabela 1): 19.962 vs 5.310; SE 27–49: 10.984 vs 1.835 (+498,6%) | `AUDITADO` | `PENDENTE_REVISAO` | Conferido visualmente na imagem da pág. 7 de `ms_ni_15_2026.pdf`. |
| `NOVO-S3D-07` | Excesso no interior do CE; Fortaleza razão 0,75 (InfoDengue 05/2026) | `AUDITADO` | `PENDENTE_REVISAO` | Conferido literalmente na pág. 5 de `infodengue_relatorio_2026-05.pdf`. |
| `NOVO-S3D-08` | NI 10/2026 item 4.3: `"não está previsto efeito agravante"` | `AUDITADO` | `PENDENTE_REVISAO` | Conferido literalmente na pág. 3 de `ms_ni_10_2026.pdf`. |
| `NOVO-S3D-09` | IMDC Tabela 1 Dengue CE: 19.376 vs 19.936 (-3% / -2,8%) | `AUDITADO` | `PENDENTE_REVISAO` | Conferido na imagem da pág. 12 (`imdc_relatorio_2026.pdf`); contradição com pág. 13 é real (mesmo período SE 41–SE 40). |
| `NOVO-S3D-10` | IMDC Tabela 2 Chikungunya CE: 4.690 vs 654 | `AUDITADO` | `PENDENTE_REVISAO` | Conferido na imagem da pág. 19 (`imdc_relatorio_2026.pdf`, `7,17×`). |
| `NOVO-S3D-11` | Chuva média fev–mai 1991–2020: 1.080 mm; tercis 959 e 1.161 mm | `AUDITADO` | `PENDENTE_REVISAO` | Conferido (`1.080,4`, `959,5`, `1.161,0 mm`); declarar rede variável de 3–5 postos. |
| `NOVO-S3D-12` | Quadra após El Niño forte (`ONI >= 1,5`): 1983–2024 + GHCN 1958/1973 | `CONTESTADO` | `PENDENTE_REVISAO` | Valores numéricos batem, mas a nota/report atribui ao GHCN referência `"1951–1980"` inexistente (`1951–1976`), omite 1966/2010 do critério pico ONI e associa a `p = 4,5%` inválido (`[B2]`, `[R2]`). Promover após correção. |
| `NOVO-S3D-13` | Litoral de Fortaleza em 2024: 1.253,2 mm (+51,2%) | `AUDITADO` | `PENDENTE_REVISAO` | Conferido em `funceme_quadra_2024.html` (07/06/2024). |
| `NOVO-S3D-14` | Quadras secas com dia >= 100 mm: 10 de 21 desde 1974 | `AUDITADO` | `PENDENTE_REVISAO` | Conferido; manter ressalva de mudança da rede (`2/12` no Pici isolado, `[M5]`). |
| `NOVO-S3D-15` | "Clima não melhora a previsão de dengue em Fortaleza" (-1,6%) | `CONTESTADO` | `NAO_APLICAVEL` | Há vazamento da climatologia em `preditores()` (`[B1]`) e o enunciado é categórico demais para o poder baixo do modelo linear Ridge com 16 anos (`[R3]`). Reexecutar sem vazamento e reformular o título. |
| `NOVO-S3D-16` | Começo semana 2 (1–3) e pico semana 17 (14–21) | `AUDITADO` | `NAO_APLICAVEL` | Conferido; explicitar semana relativa a 01/01 e média móvel de 5 semanas (`[M3]`). |
| `NOVO-S3D-17` | Butantan-DV paralisado em 08/06/2026; 42 casos, 2 óbitos em investigação | `PENDENTE_VERIFICACAO` | `PENDENTE_REVISAO` | Evento de 08/06/2026 conferido, mas situação de 29/12/2026 permanece sem ato oficial arquivado; **incluir denominador `500 mil doses (0,008%)` e que Qdenga segue ativa** (`[R1]`); corrigir licença Agência Gov (`[R5]`). |
| `NOVO-S3D-18` | Lowe et al. (2021): RR 1,43 (1,22–1,67) e 1,60 após seca | `AUDITADO` | `NAO_APLICAVEL` | Conferido em `lowe_2021_resumo.json`. |
| `NOVO-S3D-19` | Monteiro dos Santos et al. (2024): 1.735 (1.271–2.226) mortes RMF | `AUDITADO` | `NAO_APLICAVEL` | Conferido em `santos_2024_plosone.xml` (CC BY 4.0). |

---

## 5. Rastreabilidade dos Artefatos de Auditoria

Nenhum arquivo auditado do repositório foi alterado. Todos os scripts independentes, a cópia isolada de reexecução e as saídas de verificação foram gravados fora do repositório em:
- `<pasta temporária>\audit_s3d\repro_copy\` *(cópia limpa para Item 1)*
- `<pasta temporária>\audit_s3d\audit_part1.py` e `audit_part1.txt` *(indexação de PDFs, Itens 2, 3, 8, 9)*
- `<pasta temporária>\audit_s3d\audit_part2.py` e `audit_part2.txt` *(Item 4 — vazamento, atraso de digitação, curva de poder; Itens 6–7; Item 10 — erros plantados)*
- `<pasta temporária>\audit_s3d\audit_part3.py` e `audit_part3.txt` *(teste ao vivo da API InfoDengue para `notif_accum_year` e verificação HTTP de 32 URLs)*
- `<pasta temporária>\audit_s3d\audit_part4.py` e `audit_part4.txt` *(datas de PDFs, citações literais, sensibilidade de pico bruto, `simda_dengue_obitos.html`)*

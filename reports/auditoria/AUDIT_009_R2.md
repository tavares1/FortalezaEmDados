# Laudo de Auditoria de Dados: report 009 (rodada 2) e segunda leitura independente das frentes C, D e F

> **Papel:** Equipe de Auditoria de Dados (independente). **Data:** 29/12/2026.
> **Independência de modelo:** os textos e as rodadas anteriores de auditoria do 009, da S3-C (rodada 2), da S3-D (rodada 2) e da S3-F foram conduzidos por agentes Claude. Esta rodada foi executada integralmente por um modelo diferente (Gemini), com códigos próprios escritos em pasta temporária fora do repositório e leitura direta das imagens dos PDFs originais.
> **Objeto:** [`009-calor-chuva-e-dengue-o-que-sabemos.md`](../009-calor-chuva-e-dengue-o-que-sabemos.md), as alterações correspondentes em [`008-o-que-fazer-no-calor.md`](../008-o-que-fazer-no-calor.md) e os pontos separados de verificação independente das frentes S3-C ([`006`](../006-onde-a-cidade-esquenta.md), [`S3C.md`](../facts/propostas/S3C.md)), S3-D ([`007`](../007-chuva-e-dengue-2027.md), [`S3D.md`](../facts/propostas/S3D.md)) e S3-F ([`S3F.md`](../facts/propostas/S3F.md), [`S3F_NOTAS.md`](../facts/propostas/S3F_NOTAS.md)).
> **Veredito geral: `APROVADO_COM_RESSALVA`.** **Zero achados bloqueantes.** Todos os bloqueantes (B1 e B2), relevantes (R1 a R11) e menores (M1 a M8) da rodada 1 do 009 foram tratados. Encontramos **3 achados relevantes novos** (nenhum compromete resultado, saúde pública, privacidade ou direito de uso) e **11 achados menores**. Os fatos `NOVO-S3D-04`, `NOVO-S3D-20` e `NOVO-S3C-11` passam a `AUDITADO`. **Nenhum fato está `LIBERADO`** (todos aguardam o Legal Gate).

---

## 1. Resumo dos vereditos

| Parte / Item | Veredito | Síntese |
| :--- | :---: | :--- |
| **Parte 1.** Report 009 (rodada 2, R1→R2, leituras e conferência com 004–008) | `APROVADO_COM_RESSALVA` | B1, B2, R1–R11 e M1–M8 tratados; números batem com 004–008; 1 relevante novo (`R2-01`) e 6 menores (`M2-01` a `M2-06`) |
| **Parte 2.1.** Figura 10 do Plano da SMS (PDF pág. 34 / impressa 35) | `APROVADO_COM_RESSALVA` | Leitura na imagem a 400 DPI confirma: 2022 passa nas SE 22, 23 e 24; curva do limite é idêntica em 2022–2025 e 2026; 007 e 009 corretos (`M2-07`) |
| **Parte 2.2.** Ganho com atraso na dengue (`NOVO-S3D-20`) | `APROVADO_COM_RESSALVA` | 23%–26%, 10% e 26%–35% reproduzidos do zero; falta explicitar suposição de erro não-viesado do nowcast (`R2-03`) |
| **Parte 2.3.** Regra do El Niño (maior ONI ≥ 1,5) | `APROVADO_COM_RESSALVA` | Defensável e **mais conservadora** que o RONI oficial atual da NOAA (que daria 7 de 8, ou 6 de 7 até 1,8); nota menor de coerência com o 005 (`M2-08`) |
| **Parte 2.4.** Tabelas em imagem (NI 15/2026 pág. 7; IMDC págs. 12, 13 e 19) | `APROVADO` | Todos os números de dengue e chikungunya (CE e NE) conferem integralmente com as imagens |
| **Parte 2.5.** S3-C (emissividade 3 cenas; 5 cenas de 2026; 22% e 28% com outro método espacial) | `APROVADO_COM_RESSALVA` | Inversão de Planck confirma encolhimento de ~0,5 °C (0,55–0,65 °C por cena) e queda do extremo de +8,23 para +2,35 °C; 5 cenas de 2026 não permitem concluir; validação espacial alternativa confirma baixo R² na cidade construída (`R2-02`, `M2-09`) |
| **Parte 2.6.** S3-F (seção 7 do `AUDIT_S3F.md`: inferência sem blocos, separação do resto, sigilo LP, `0,039`, 16 redações) | `APROVADO_COM_RESSALVA` | Diferença `-0,03 °C` robusta sob Conley HAC, H3 e variograma; separação do resto confirmada no sinal (frágil contra Q5 após correção por multiplicidade); LP não recupera nenhuma célula suprimida (`LB = 0`), mas `pct_*` reduz folga mínima em `resultados.json` (`M2-10`); `0,039` mistura sazonalidade oposta (`R2-02`); 16 redações conferem (1.213/1.213 testes) (`M2-11`) |
| **Parte 2.7.** Leitura do 006, 007 e trecho de vacina (alarme, falsa segurança, causa) | `APROVADO_COM_RESSALVA` | Sem alarme, falsa segurança ou causa indevida; vacina bem tratada; ajustes menores no resumo do 007 e na redação de vacina (`R2-02`, `M2-05` a `M2-09`) |
| **Veredito geral** | **`APROVADO_COM_RESSALVA`** | **0 bloqueantes**, 3 relevantes, 11 menores |

### Quadro de achados novos

| Nº | Gravidade | Local | Achado resumido |
| :---: | :---: | :--- | :--- |
| **R2-01** | relevante | 009 (Resposta 3 do resumo) | "Lugares de menor renda" na frase dos 82 mil não informa a faixa (40%), gerando conflito com o uso de 20% ("quinto") na seção seguinte |
| **R2-02** | relevante | 006 (Limite 2) e 005 (Seção 3) | Citam `ρ = 0,039` (260 pares, 11 estações) sem avisar que mistura datas e lugares — e UTCI e LST têm ciclos sazonais quase opostos em Fortaleza |
| **R2-03** | relevante | 007 (Seção 3) e `NOVO-S3D-20` | Faixa de 26% a 35% para estimativa do InfoDengue supõe erro não-viesado (média zero) e varia conforme a defasagem escolhida (0 a 4 semanas), sem explicitar isso |
| **M2-01** | menor | 009 ("O que os dados contrariaram" / "Onde agir primeiro") | Falta frase curta explicando ao morador por que priorizar menor renda se a renda média tem chão mais quente às 9h45 |
| **M2-02** | menor | 009 (tabela de medidas, linha do telhado; aviso geral) | "Sem ar" pode ser lido como "sem ventilação", e o 009 não traz a ressalva prática do 008 sobre ventilador acima de 35–40 °C |
| **M2-03** | menor | 009 (calendário, Dengue e Perguntas) | Permanecem termos/siglas sem explicação para o leitor leigo: `Funceme`, `Ipplan`, `Cagece`, `auge no Pacífico`, `limite epidêmico`, `semana 49` |
| **M2-04** | menor | 009 (Resposta 4 e "O que ainda não sabemos") | "81% de chance de seguir forte" omite "ou mais" / "ou muito forte"; "só cinco imagens" não diz que nuvens impediram imagens de out–dez |
| **M2-05** | menor | 009 ("Dengue: o que vigiar", Vacina) e 007 (Vacina) | No 009, falta dizer que a Butantan-DV tinha uso restrito fora do público geral de Fortaleza; no 007, falta "confirme no posto" |
| **M2-06** | menor | 007 (Resposta curta 3) | Resumo cita sinal laranja de maio/junho mas omite o sinal recente (SE 47 e 49 com >90% de chance de alta e estimativa de 132 casos na SE 49) |
| **M2-07** | menor | 007 (Seção 1) e `NOVO-S3D-04` | "Pág. 33" e "pág. 34" são páginas do PDF (as páginas impressas no rodapé do Plano são 34 e 35) |
| **M2-08** | menor | 007 (Seção 2) | Não menciona que pelo RONI oficial atual da NOAA (usado no 005), 2023/24 ficou abaixo de 1,5 (`1,42`) e o sinal seria de 7 de 8 (e 6 de 7 até 1,8) |
| **M2-09** | menor | 006 ("O que acompanha as diferenças") | Chamar blocos quadrados de 5 km de "a conta mais exigente" subestima a queda do R² sob exclusão circular de 5 km (`8,9%`) |
| **M2-10** | menor | `data/sprint3/f_cruzamento/resultados.json` (nota para Legal Gate) | Nenhum dado suprimido é recuperado (`LB = 0`), mas os campos `pct_*` com 1 casa decimal reduzem a folga mínima em LP de `113` para `53,8` moradores |
| **M2-11** | menor | 008 ("Limites") e `S3F_NOTAS.md` (Medida 3) | `008` ("Limites") omite `[006]` (citado só na abertura das medidas para justificar exclusão); `S3F_NOTAS.md` Medida 3 cita "005, 008" sem citar o protocolo |

---

## 2. Parte 1: Report 009 (rodada 2)

### 2.1 Conferência dos achados da rodada 1 (`AUDIT_009.md`)

| Achado R1 | Gravidade R1 | Situação na R2 | Evidência verificada |
| :---: | :---: | :---: | :--- |
| **B1** | bloqueante | **Tratado** | Resposta 3 e "Onde agir primeiro" agora dizem *"lugares de menor renda onde metade ou mais dos moradores não tem árvore na quadra"*. Nosso recálculo independente nos 325 hexágonos da triagem confirma: `64,07%` dos moradores (ponderado por população) estão sem árvore na quadra (`35,93%` têm árvore), `81.941` idosos e crianças (`50.287` de 60+ e `31.654` de 0–4) em `40,24 km²` |
| **B2** | bloqueante | **Tratado** | Resposta 3 agora inclui todos os grupos do protocolo oficial (idosos, crianças pequenas, gestantes, mulheres que amamentam, doentes crônicos, trabalhadores ao sol, pessoas em situação de rua) mais quem mora só, avisando que não há contagem para os outros grupos |
| **R1** | relevante | **Tratado** | Resposta 1 explica que é *"uma conta feita por computador com dados do mundo todo"* e troca "muito mais quentes" por *"cerca de 1 °C acima da média"*. Recálculo independente no ERA5 em 4 janelas (`±0`, `±5`, `±7` e `±15` dias): `118` a `133` noites (sempre 2º, atrás de 2021), com excesso médio de `+1,01` a `+1,05 °C` e mediano de `+0,96` a `+1,02 °C` sobre a média diária de 1991–2020 |
| **R2** | relevante | **Tratado** | Resposta 2 acrescentou: *"O termômetro do aeroporto só confirma esse aquecimento nas temperaturas mínimas."* |
| **R3** | relevante | **Tratado** | Abertura trocada para *"Não dá para dizer que a culpa é do El Niño, o aquecimento fora do normal das águas do Oceano Pacífico."* |
| **R4** | relevante | **Tratado** | Tabela "O que os dados contrariaram" traz a ressalva completa: *"Não há base para dizer isso. Das 9 estações chuvosas depois de El Niño forte, 7 foram secas. Mas o sinal enfraquece quando muda a definição de 'forte', e em 2024 choveu 65% acima da média"* |
| **R5** | relevante | **Tratado em parte** | Resolvido no corpo ("quinto" = 20% em "O que os dados mostram"; "40%" em "Onde agir primeiro"), mas a Resposta 3 do resumo ainda cita os 82 mil sem declarar que usa 40% (`R2-01`) |
| **R6** | relevante | **Tratado** | Seção renomeada para "O que os dados mostram na cidade"; aviso inicial de que não se mediu peso de cada fator nem adoecimento; 45,3 °C movido para o calendário; árvore na quadra separada de calor do chão |
| **R7** | relevante | **Tratado** | Aviso no topo inclui SAMU 192 para confusão mental, desmaio ou convulsão; seção Dengue inclui ponto de Vacina separando Qdenga e Butantan-DV + "Confirme no posto" (ver ajuste menor `M2-05`) |
| **R8** | relevante | **Tratado** | Linha do telhado na tabela agora diz *"Testar telhado claro..."*, *"medir dentro antes e depois"* e *"Moderada para esfriar por dentro; sem prova para a saúde"* |
| **R9** | relevante | **Tratado** | Parágrafo **"Ainda faltam mapas."** incluído logo após a tabela de medidas |
| **R10** | relevante | **Tratado** | Em "Limites" do 008, a frase falsa saiu e foi substituída por *"As linhas 'Onde primeiro' usam os rascunhos 004, 005 e 007 e o cruzamento entre moradores e calor do chão."* (ver nota menor `M2-11`) |
| **R11** | relevante | **Tratado** | Nova seção `## Fontes` ao fim do 009, com créditos CC BY 4.0 adaptados (ERA5 e WorldCover/Sentinel), demais instituições e aviso de licenças pendentes |
| **M1–M8** | menor | **Todos tratados** | M1 (Censo 2022), M2 (até semana 49 + fusão de pontos da dengue), M3 (5 imagens na comparação, última 23/09), M4 ("segundo a imprensa"), M5 ("secretarias que contratam serviços"), M6 ("protocolo da Prefeitura" na medida 3 do 008), M7 (autoria do 009 e limite da S3-F em "Como foi feito"), M8 (chikungunya 4.690 contra 654 no Ceará) |

### 2.2 Conferência de todos os números do 009 contra 004 a 008 e S3-F

Todos os valores quantitativos do 009 foram confrontados com os reports 004–008 e `S3F.md`/`S3F_NOTAS.md`. Todos conferem:

- **Clima (vs 005):** `9º` desde 1940 até 22/12 (`27,16 °C`), `126` noites (`~1 °C` acima da média; só `2021` teve mais), `81%` de chance de El Niño forte jan–mar (no 005: `81% ou mais` de forte ou muito forte — ver `M2-04`), neutralidade entre `abril e junho` (`58%`), `45,3 °C` em fev–mar (15/03/2026, leituras de 10 min), `5 de 9` El Niños fortes desde 1950 com pico `3 a 5 meses` depois.
- **População e exposição (vs 004):** `1 em cada 5` (`20,8%`, Censo 2022: `365.976` de 60+ e `138.704` de 0–4 em `2.428.708`), `51%` (`50,6%`) vs `26%` (`25,8%`) sem árvore na quadra nos quintos extremos, `108,5 mil` idosos (`47,6 + 60,9 = 108,5 mil`, `29,65%` = `3 em cada 10`) nos 40% de menor renda.
- **Superfície (vs 006):** cerca de `5 °C` mais frios com metade ou mais de árvores (`-5,3 °C` em 250 hexágonos), `5` imagens na comparação de 2026, última de `23 de setembro`.
- **Cruzamento (vs S3-F):** `82 mil` (`81,9 mil`), `40 km²` (`40,2 km²`), `29 mil` (`28,9 mil`) a `144 mil` (`143,9 mil`), `86%` sairiam (sobrariam `11,7 mil`), perto de `80%` (`79%`) em qualquer grupo.
- **Chuva e dengue (vs 007):** `7 de 9` secas, `2024` com `+65%`, `21` estações secas desde 1974 com `10` tendo dia `≥ 100 mm`, nenhuma semana acima do limite até a `semana 49` (`0 de 49`), `17.702` confirmados em 2022, `3` semanas acima no gráfico, `4.690` contra `654` chikungunya no Ceará, Qdenga `10 a 14 anos`, Butantan-DV pausada em junho.
- **Ação e governança (vs 008 e laudos):** `19` medidas, nível 4 `dois ou três dias`, `20 dias` (imprensa), limpeza de canais zerada a partir de `outubro`, `5` frentes principais com `2` rodadas (`4` reprovadas na R1), cruzamento com `1` rodada.
- **Links, caminhos e privacidade:** varredura automatizada em `009`, `008`, `007`, `006`, `S3C`, `S3D`, `S3F` e `S3F_NOTAS` confirmou **zero links locais quebrados**, **zero caminhos locais**, **zero nomes de usuário**, **zero células suprimidas**, **zero dados da base restrita GSOD** e **zero fatos marcados como `LIBERADO`**.

### 2.3 Leituras independentes do 009 (morador, jornalista e cientista)

1. **Como morador (sem ler 004–008):**
   - **Dúvida de lógica territorial (`M2-01`):** o quadro "O que os dados contrariaram" diz que a renda média tem chão mais quente que a menor renda, e logo depois "Onde agir primeiro" prioriza lugares de menor renda. Sem uma frase curta explicando que menor renda significa menos recurso para se proteger do calor (casa, climatização, sombra na rua), o morador pode achar que o texto se contradiz.
   - **"Sem ar" e ventilador (`M2-02`):** na linha do telhado claro, "Telha fina, sem ar" pode parecer "sem ventilação" em vez de "sem ar-condicionado". Além disso, o 009 não avisa que o ventilador perde proteção acima de 35 °C e esquenta o corpo acima de 40 °C de temperatura do ar (aviso de utilidade direta já presente no 008).
   - **Siglas e jargões residuais (`M2-03`):** `Funceme`, `Ipplan`, `Cagece`, `auge no Pacífico`, `limite epidêmico` e `semana 49` (início de dezembro) ficaram sem explicação simples.
   - **Vacina (`M2-05`):** ao citar a pausa da Butantan-DV sem dizer que ela não era aplicada ao público geral em Fortaleza, um morador pode ficar em dúvida se a vacina pausada era a dos postos da capital.

2. **Como jornalista (buscando manchete e citações avulsas):**
   - **Mistura de 20% e 40% (`R2-01`, relevante):** a Resposta 3 do resumo diz *"82 mil deles vivem em lugares de menor renda..."* sem dizer qual faixa de renda. Na seção seguinte, "menor renda" significa **20%** (o quinto mais pobre, 51% sem árvore), e só depois passa a significar **40%** (os 108,5 mil idosos e os 82 mil). Quem junta o resumo com o dado dos 51% publica mistura de bases diferentes.
   - **Precisão de manchete (`M2-04`):** "81% de chance de o El Niño seguir forte" simplifica o boletim da NOAA ("81% ou mais" de "forte ou muito forte"); e dizer "só cinco imagens entraram na comparação" sem citar nuvens de outubro a dezembro pode soar como falha de coleta em vez de limite físico do satélite óptico/térmico.

3. **Como cientista:**
   - A síntese do 009 evita linguagem causal e separa corretamente temperatura do ar, sensação térmica (UTCI) e temperatura de superfície (LST).
   - O ponto metodológico mais importante que atravessa o conjunto (`005`, `006`, `S3-F` e, indiretamente, a fundamentação do `009`) é o uso da correlação `ρ = 0,039` sem ressalva de confusão espaço-tempo (`R2-02`, detalhado no item 3.6). No texto do próprio 009, a redação ("Não há prova de que ele ajude a achar quem sente mais calor") está cientificamente correta.

---

## 3. Parte 2: Verificações independentes (itens 1 a 7)

### 3.1 Item 1: Figura 10 do Plano da SMS (PDF pág. 34 / pág. impressa 35)

**Veredito: `APROVADO_COM_RESSALVA` (`M2-07`).**

Lemos a imagem da página 34 do PDF (`sms_plano_contingencia_2026.pdf`, numerada como página **35** no rodapé impresso; o texto da seção 8.1.1.3 está na página 33 do PDF, impressa **34**) em alta resolução e em recorte ampliado a 400 DPI, além de digitalizarmos pixel a pixel as curvas azul (*limite superior*) e vermelha (*Incidência*) nos quatro painéis (2022 a 2025) e compará-las à tabela do diagrama de 2026 (`diagrama_2026.csv`) e aos confirmados do SIMDA de 2022.

1. **Em 2022, a incidência passa do limite? Em quais semanas?**
   - **Sim**, nas **semanas epidemiológicas 22, 23 e 24** (esta última por pouco). Na semana 25, os pontos vermelho e azul praticamente coincidem, com o vermelho ligeiramente abaixo/sobreposto. Em 2023, 2024 e 2025, a curva vermelha fica bem abaixo do limite em todas as semanas.

| Semana (2022) | Limite Fig. 10 (digitalizado) | Incidência Fig. 10 (digitalizada) | Diferença na Fig. 10 | Limite SIMDA 2026 | Confirmados SIMDA 2022 | Incidência c/ pop. 2,70M (pré-Censo) | Incidência c/ pop. 2,58M (2026) |
| :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 20 | 48,45 | 46,33 | −2,12 | 48,70 | 1.266 | 46,83 | 49,02 |
| 21 | 46,20 | 35,48 | −10,71 | 46,40 | 962 | 35,58 | 37,25 |
| **22** | **44,49** | **47,56** | **+3,07** | **44,70** | **1.294** | **47,87** | **50,11** |
| **23** | **40,19** | **43,13** | **+2,93** | **40,40** | **1.172** | **43,35** | **45,38** |
| **24** | **36,92** | **37,67** | **+0,75** | **37,40** | **1.024** | **37,88** | **39,65** |
| 25 | ~34,9* | 34,32 | ~−0,6 | 34,90 | 939 | 34,73 | 36,36 |

*\*Na SE 25 o marcador vermelho sobrepõe o marcador azul na imagem.*

   - **Explicação técnica que resolve a divergência com o achado N2 da R2 da S3-D:** a curva vermelha da Figura 10 coincide com os confirmados do SIMDA divididos pela estimativa populacional pré-Censo usada em 2022 (~2,70 milhões), e não pela população de 2026 (`2,58` milhões) usada na conta do achado N2 de `AUDIT_S3D_R2.md` (que por isso produzia 5 semanas acima, incluindo SE 20 e SE 25).

2. **A curva do limite é a mesma de 2022 a 2025 (e igual à de 2026)?**
   - **Sim.** Comparando as 52 semanas digitalizadas de cada painel com o limite oficial de 2026 (`diagrama_2026.csv`), as diferenças máximas são de `0,39` (2022), `0,31` (2023), `0,41` (2024) e `0,11` por 100 mil (2025) — puro erro de quantização de pixel (~0,14 por pixel a 400 DPI). O limite superior plotado é **o mesmo nos cinco anos**.

3. **O texto do 007 e do 009 está certo?**
   - **Sim.** Ambos retratam fielmente o gráfico (três semanas acima em 2022: 22, 23 e 24, esta por pouco) e a contradição com o texto da seção 8.1.1.3 do mesmo Plano.
   - **Achado menor (`M2-07`):** o 007 e `NOVO-S3D-04` citam "pág. 33" e "pág. 34" sem dizer "do PDF" (no rodapé impresso são págs. 34 e 35; além disso, o título da própria Figura 10 traz erro editorial da SMS: "2021 a 2025", embora contenha só 2022–2025).

---

### 3.2 Item 2: Ganho com atraso na dengue (`NOVO-S3D-20`)

**Veredito: `APROVADO_COM_RESSALVA` (`R2-03`).**

Reimplementamos do zero, a partir de `infodengue_dengue.csv` (2010–2025), a média sazonal suavizada, a regressão de persistência em validação *leave-one-year-out* sem vazamento e as simulações de digitação parcial usando o retrato real das semanas 46 a 50 de 2026 (`85,0%`, `72,3%`, `48,6%`, `34,8%` e `5,0%` digitados; `dp_log` de `0,077` a `0,451`):

| Cenário (previsão 4 semanas à frente) | Texto 007 / `NOVO-S3D-20` | Recálculo independente (IC 95%) | Confere? |
| :--- | :---: | :---: | :---: |
| Teto consolidado (`h=4`, 100%) | 47% | **+46,8%** (+37,7% a +54,3%) | Sim |
| 2 semanas atrás, completos (`h=6`, 100%) | 36% (26% a 43%) | **+35,7%** (+26,0% a +43,8%) | Sim |
| 4 semanas atrás, completos (`h=8`, 100%) | 27% (17% a 35%) | **+26,9%** (+17,1% a +35,2%) | Sim |
| **4 semanas atrás, 72% a 85% digitados (`h=8`)** | **23% a 26%** | **+22,6%** (+11,5% a +33,2%) a **+25,8%** (+15,9% a +35,0%) | **Sim** |
| **2 semanas atrás, metade digitada (`48,6%`, `h=6`)** | **10% (6% pior a 24% melhor)** | **+9,6%** (−5,7% a +23,4%) | **Sim** |
| 1 semana atrás, 35% digitados (`h=5`) | 14% pior | **−13,8%** (−34,3% a +3,0%) | Sim |
| **Estimativa InfoDengue (erro lognormal de dez/2026)** | **26% a 35%** | **+26,0%** (`k=4`, ref SE 51) a **+34,8%** (`k=1`, ref SE 50) | **Sim, com `R2-03`** |

- **Achado relevante (`R2-03`):** a faixa de `26% a 35%` para a estimativa do InfoDengue depende de duas hipóteses não declaradas na tabela do 007 nem em `NOVO-S3D-20`: (1) assume erro lognormal **sem viés sistemático** (média zero) e independente no tempo, quando em viradas rápidas de epidemia o *nowcast* pode subestimar ou superestimar sistematicamente a curva; e (2) percorre diferentes defasagens (`0` a `4` semanas atrás), sendo o topo (`35%`) obtido usando a estimativa de 1 semana atrás (`h=5`), e não a de 4 semanas atrás (`26%`–`27%`). A lição prática (acompanhar casos estimados em vez de contagem crua) permanece sólida, e o ajuste é apenas de transparência textual.

---

### 3.3 Item 3: Regra do El Niño (maior ONI ≥ 1,5)

**Veredito: `APROVADO_COM_RESSALVA` (`M2-08`).**

Avaliamos todas as estações chuvosas de 1951 a 2026 (`n = 75`, `30` secas, taxa-base `40%`), varrendo limiares de `1,0` a `2,0` em quatro definições: **maior ONI do episódio**, **ONI de DJF**, **maior RONI do episódio** e **RONI de DJF** (o RONI é o índice oficial atual da NOAA, descontado o aquecimento médio dos trópicos, adotado como principal no Report 005):

| Índice e limiar | Secas / Eventos | % secas | Chance por acaso (hipergeométrica) | Observação |
| :--- | :---: | :---: | :---: | :--- |
| Pico ONI ≥ 1,40 | 8 de 10 | 80,0% | 0,78% | Inclui 1988 (pico 1,49, seco: −11,7%) |
| **Pico ONI ≥ 1,50 (regra do 007)** | **7 de 9** | **77,8%** | **1,83%** | **Inclui 2010 (1,50) e 2024 (+65%, ONI 1,99)** |
| Pico ONI ≥ 1,60 | 5 de 7 | 71,4% | 8,56% | Saem 1992 (1,54) e 2010 (1,50) |
| Pico ONI ≥ 1,80 | 4 de 6 | 66,7% | 16,95% | Amostra pequena + 2024 |
| DJF ONI ≥ 1,50 (regra antiga) | 5 de 7 | 71,4% | 8,56% | Perde 1966 e 2010 (picos em OND/NDJ) |
| **Pico RONI ≥ 1,50 (índice oficial atual NOAA)** | **7 de 8** | **87,5%** | **0,58%** | **2024 sai (pico RONI = 1,42 < 1,50)** |
| **Pico RONI ≥ 1,60 / 1,70 / 1,80** | **6 de 7** | **85,7%** | **1,45%** | **Sinal estável até 1,80 no RONI!** |
| DJF RONI ≥ 1,50 | 6 de 7 | 85,7% | 1,45% | Mesma estabilidade |

**Conclusão independente:** o corte de **`1,5` no maior ONI é defensável e NÃO foi fabricado para inflar o 7 de 9** — na verdade, ele é **mais conservador** do que o índice oficial atual da NOAA (`RONI ≥ 1,5`, que dá `7 de 8` e mantém `6 de 7` até `1,80`) e do que `ONI ≥ 1,4` (`8 de 10`). Manter o ONI `≥ 1,5` tem ainda a vantagem de coerência com o 005 (mesmos 9 eventos) e de manter **2024 (+65%)** visível na tabela principal, reforçando que não há garantia de seca. O único ajuste sugerido (`M2-08`, menor) é acrescentar uma nota no 007 indicando o resultado pelo RONI (7 de 8, já que 2023/24 teve RONI máximo de `1,42`), evitando confusão entre o índice principal do 005 e o do 007.

---

### 3.4 Item 4: Tabelas em imagem (NI 15/2026 pág. 7; IMDC págs. 12, 13 e 19)

**Veredito: `APROVADO`.**

Todas as páginas foram lidas diretamente como imagens em alta resolução:

| Documento e local | Valores lidos na imagem | Reports / Fatos | Confere? |
| :--- | :--- | :--- | :---: |
| **NI 15/2026, pág. 7, Tabela 1 (Dengue)** | **CE SE 1–49:** `19.962` (2026; inc. `215,4`) vs `5.310` (2025; inc. `57,3`). **CE SE 27–49:** `10.984` (inc. `118,5`) vs `1.835` (inc. `19,8`), variação **`498,6%`**. **Nordeste SE 27–49:** `54.836` vs `36.327`, variação **`51,0%`** | 007, 008, `NOVO-S3D-06` | **Sim, 100%** |
| **IMDC 2026, pág. 12, Table 1 (Dengue)** | **CE:** `19.376` previstos (inc. `209,05`) contra `19.936` observados em 2025–26 (inc. `215,09`), diferença `-2,8%` (`-3%`) | 007, `NOVO-S3D-09` | **Sim, 100%** |
| **IMDC 2026, pág. 13, Seção 5.1.2 e Fig. 12** | Texto: *"temporada epidêmica mais intensa em RN, CE e BA"*. Fig. 12 (CE): mediana do ensemble (~10–11/100k no pico) próxima à temporada anterior, mas topo da faixa de 80% sobe até ~26/100k, bem acima de 2025–26 | 007, `NOVO-S3D-09` | **Sim, 100%** |
| **IMDC 2026, pág. 19, Table 2 (Chikungunya)** | **CE:** `4.690` previstos (inc. `50,60`) contra `654` observados em 2025–26 (inc. `7,06`), razão `717,14%` (pág. 18, Fig. 19); na Fig. 18 (pág. 17), todo o intervalo de 80% fica acima do observado anterior | 007, 009, `NOVO-S3D-10` | **Sim, 100%** |

---

### 3.5 Item 5: S3-C (emissividade das 3 cenas; 5 cenas de 2026; 22% e 28% com outro método espacial)

**Veredito: `APROVADO_COM_RESSALVA` (`R2-02`, `M2-09`).**

1. **Emissividade das 3 cenas (inversão independente pela lei de Planck a partir das bandas brutas `ST_TRAD`, `ST_URAD`, `ST_DRAD`, `ST_ATRAN` e `ST_EMIS`, com constantes `K1`/`K2` conferidas no MTL):**
   - Nossa inversão reproduz a banda oficial `ST_B10` com erro centrado p99 `≤ 0,020 °C` (offset constante de `+0,126 °C` no Landsat 8 e `+0,172 °C` no Landsat 9).
   - Emissividade mediana medida: `0,9756`–`0,9762` em `árvores ≥ 50%` contra `0,9655`–`0,9663` em `sem verde` (`Δε ≈ 0,010`, metade da suposição teórica de `0,02` da R1).
   - **Contraste `árvores ≥ 50%` vs `sem verde`:**
     - `26/08/2016`: `-3,88` → `-3,33 °C` (encolhe **`0,55 °C`**; sem manguezal: `0,56 °C`)
     - `09/09/2021`: `-4,80` → `-4,23 °C` (encolhe **`0,57 °C`**; sem manguezal: `0,53 °C`)
     - `28/09/2025`: `-5,32` → `-4,67 °C` (encolhe **`0,65 °C`**; sem manguezal: `0,60 °C`)
     - **Composto 3 cenas:** **`-4,62 °C`** → **`-4,11 °C`** com `ε = 0,97` (encolhe **`0,51 °C`**, ou `11%`; entre `ε = 0,96` e `0,99`, o encolhimento fica entre `0,49` e `0,55 °C`).
   - **Ponto mais quente (`NOVO-S3C-13`, emissividade `0,905`–`0,912`):** cai de **`+8,23 °C` (1º lugar)** para **`+2,35 °C` (46º lugar)** com `ε = 0,97` (`+2,32` a `+2,36 °C` de `0,96` a `0,99`).
   - **Conclusão:** a contestação do construtor sobre R7 e os números de `006`, `NOVO-S3C-12` e `NOVO-S3C-13` estão **plenamente confirmados**.

2. **5 cenas de 2026 — permitem concluir algo?**
   - **Não.** Com `n = 65` cenas (5 de 2026, todas de julho a setembro; zero válidas de outubro a dezembro por nuvens), o desvio residual entre cenas é `2,16 °C` e o efeito mínimo detectável a 80% de poder é **`3,23 °C`** (`1,90 °C` no recorte 2024–2026 jul–set, `n = 17`, mas com `IC HC3 = [-2,47; +1,30]`). A estimativa principal (`-0,51 °C`, `IC OLS [-2,78; +1,76]`, `IC HC3 [-2,54; +1,51]`) inverte de sinal ao retirar uma única cena (`05/07/2026`: `+0,27 °C`, `[-2,20; +2,74]`).
   - Os controles de época (`dia`, `dia²`), mudança atmosférica desde 2024 (`-1,555 °C`) e satélite Landsat 9 (`+1,547 °C`) são indispensáveis. Confirmamos também que o ajuste `D4` (`+1,5 °C` em vez de `+1,6 °C`) já foi aplicado no 006 e em `NOVO-S3C-11`.

3. **22% e 28% na cidade construída (`n = 1.643`) com outros métodos de validação espacial (sem grade quadrada):**

| Método de validação (cidade construída, `frac_construido ≥ 50%`) | R² fora da amostra | RMSE (°C) |
| :--- | :---: | :---: |
| Na amostra / CV aleatória 10-fold (com vazamento espacial) | 32,7% / 32,1% | — |
| H3 pai res 7 (62 hexágonos, leave-one-parent-out) | **29,4%** | 0,745 |
| K-Means espacial (`k = 20` / `k = 15` / `k = 10`, média de 10 sementes) | **25,3% / 24,6% / 22,7%** | — |
| *Report 006: blocos quadrados 3 km / 5 km* | *28% / 22%* | — |
| Buffered LOO (exclusão circular exata: 1 km / 2 km / 3 km / **5 km**) | 30,2% / 26,0% / **21,4%** / **8,9%** | 0,740 a **0,846** |
| H3 pai res 6 (15 hexágonos, leave-one-parent-out) | **18,5%** | 0,800 |
| K-Means espacial (`k = 5`) / 4 Quadrantes / Norte–Sul / Leste–Oeste | **3,9% / 7,1% / 8,3% / −2,5%** | 0,849 a 0,897 |

   - **Conclusão:** a conclusão central de que o modelo explica pouco dentro da cidade construída está **ainda mais forte** sob validação espacial alternativa. Porém, chamar blocos quadrados de 5 km de *"a conta mais exigente"* (`M2-09`, menor) superestima o piso: em blocos contíguos, pixels de borda ainda treinam em vizinhos imediatos do bloco adjacente; com exclusão circular exata de 5 km, o R² cai para `8,9%`.

---

### 3.6 Item 6: S3-F (seção 7 do `AUDIT_S3F.md`)

**Veredito: `APROVADO_COM_RESSALVA` (`R2-02`, `M2-10`, `M2-11`).**

1. **Diferença triagem central vs resto (`-0,0314 °C`) com métodos espaciais sem blocos:**

| Método de inferência espacial (sem blocos quadrados) | Diferença (°C) | Erro-padrão | IC 95% | Inclui zero? |
| :--- | :---: | :---: | :---: | :---: |
| White HC0 (ignora autocorrelação espacial) | −0,031 | 0,057 | [−0,142; +0,079] | Sim |
| Conley HAC (Bartlett: 1 km / 2 km / 3 km) | −0,031 | 0,069 / 0,086 / 0,102 | até [−0,232; +0,169] | Sim |
| **Conley HAC (Bartlett: 5 km / 8 km / 10 km)** | **−0,031** | **0,129 / 0,155 / 0,164** | **[−0,284; +0,221] a [−0,354; +0,291]** | **Sim** |
| H3 clusters: res-7 (`G = 67`) / res-6 (`G = 16`) | −0,031 | 0,092 / 0,157 | [−0,214; +0,151] / [−0,366; +0,303] | Sim |
| WLS com matriz de covariância do variograma exponencial (`range = 2,77 km`) | −0,031 | 0,213 | [−0,449; +0,386] | Sim |
| GLS espacial factível (não-ponderado, comparação local) | −0,239 | 0,081 | [−0,398; −0,080] | Não (sinal oposto!) |

   - **Conclusão:** a não-confirmação da hipótese de superfície mais quente na triagem é totalmente robusta a todos os métodos espaciais alternativos (e sob GLS local chega a apontar ligeiro sinal oposto).

2. **Separação de "o resto" em maior renda (Q5) e demais (sem Q5):**
   - **Triagem − Maior Renda (Q5) = `+0,515 °C`:** sob Conley 5 km (`IC [+0,039; +0,991]`, `p_bruto = 0,034`), perde significância ao corrigir por seleção pós-dados (`p_Bonf(×3) = 0,102`, `p_Bonf(×10) = 0,341`), sob H3 res-6 (`IC [-0,129; +1,158]`, `p = 0,109`) e sob variograma-covariância (`IC [-0,414; +1,443]`, `p = 0,277`).
   - **Triagem − Demais (sem Q5) = `-0,211 °C`:** mais estável em Conley 5 km (`IC [-0,350; -0,072]`, `p_Bonf(×3) = 0,009`), H3 res-7 (`[-0,339; -0,083]`) e H3 res-6 (`[-0,341; -0,081]`), perdendo significância apenas sob covariância isotrópica do variograma (`[-0,560; +0,138]`, `p = 0,237`).
   - **Conclusão:** a frase já adotada em `S3F_NOTAS.md` (*"O resto mistura lugares mais frescos e mais quentes"*, sem superinterpretar p-valores) está bem calibrada.

3. **Tentativa de recuperar células suprimidas por Programação Linear (LP com `HiGHS`):**
   - Formulamos simultaneamente o total municipal exato, a tabela pública da S3-A e **todas** as 25 agregações publicadas em `data/sprint3/f_cruzamento/resultados.json` (incluindo limites de arredondamento `±0,5 unidade` e limites implícitos dos campos `pct_*`), assumindo o pior caso em que o atacante sabe quais hexágonos têm população zero.
   - **Resultado:** **nenhuma célula foi recuperada ou limitada inferiormente** (`LB = 0,00` em todas as 152 células ocultas de moradores, 179 de 60+ e 249 de 0–4 anos). Também confirmamos que `F10` foi corrigido: `renda_50` foi removido de `CORTES`, e a menor diferença entre conjuntos encaixados passou para `15` hexágonos habitados (≥10).
   - **Achado menor para o Legal Gate (`M2-10`):** sem `pct_*`, a largura mínima dos intervalos obtidos por LP é `113,0` moradores, `8,0` idosos 60+ e `16,0` crianças 0–4; **com `pct_*` (1 casa decimal) de `resultados.json`**, a largura mínima de moradores cai para **`53,8` moradores** (`p10 = 691`, mediana `1.175`). Não há revelação, mas caso `resultados.json` venha a ser publicado futuramente, recomenda-se omitir `pct_*` ou arredondá-lo para inteiro.

4. **Leitura do `0,039` (Relatório Técnico UTCI, pág. 8):**
   - **Achado relevante (`R2-02`):** lemos a seção 4.3 (pág. 8) do *Relatório de Definição dos Níveis de Calor e Saúde de Fortaleza* e cruzamos a sazonalidade mensal da rede UTCI (`pmf_utci_diario_2026.csv`) com a mediana mensal da LST da cidade (`cenas.csv`).
   - Em Fortaleza, **UTCI e LST têm ciclos sazonais quase opostos/ortogonais** (`ρ mensal de Spearman = -0,077`): na quadra chuvosa (fev–mar), umidade alta e vento mais fraco elevam o UTCI (mediana das máximas `41,9`–`42,3 °C`), enquanto a superfície mais úmida mantém a LST moderada (`37,4`–`38,9 °C`); na estação seca (ago–out), a LST sobe (`38,9`–`41,2 °C`), enquanto o UTCI recua (`37,5`–`38,3 °C`).
   - Logo, a correlação de Spearman `ρ = 0,039` calculada sobre 260 pares `(estação, data)` de apenas 11 estações **mistura variação temporal e variação espacial**. Um contraste sazonal negativo pode anular uma eventual correlação espacial positiva entre bairros no mesmo dia (paradoxo de Simpson). Portanto, `0,039` **não prova ausência de correlação espacial no mesmo dia** — apenas que não há evidência de que a LST acompanhe o UTCI nessa análise agregada. `S3F_NOTAS.md` já acrescentou *"misturando datas"*, mas **005 e 006 ainda não trazem essa ressalva**.

5. **Conferência linha por linha das 16 redações e testes:**
   - Rodamos `scripts/sprint3/f_cruzamento/testar.py`: **`1.213` de `1.213` conferências passaram** (`F4` e `F5` corrigidos).
   - Conferimos todas as 16 redações no `008` contra as fontes citadas (004, 005, 007, 008, S3-F e protocolo): todas coerentes, sem atribuir a uma fonte dado que ela não contém. Restam apenas duas pequenas assimetrias documentais (`M2-11`, menor).

---

### 3.7 Item 7: Leitura do 006, do 007 e do trecho de vacina

**Veredito: `APROVADO_COM_RESSALVA` (`R2-02`, `M2-05`, `M2-06`, `M2-07`, `M2-08`, `M2-09`).**

- **Report 006:** nenhuma frase sugere causalidade indevida, alarma ou estigmatiza territórios. As negações de causalidade (diferença entre lugares ≠ efeito de plantar; superfície ≠ ar; ponto mais quente sem apontar irregularidade) estão bem colocadas. Ajustes recomendados: `R2-02` (ressalva de datas misturadas no `0,039`) e `M2-09` ("conta mais exigente").
- **Report 007:** tom equilibrado, sem alarmismo e sem falsa segurança. A Resposta 3 deixa explícito que 0 semanas acima do limite não significa segurança, mas pode ganhar precisão incluindo o sinal recente de Fortaleza (`M2-06`).
- **Trecho de vacina (007 e 009):** **muito bem cuidado.** Separa claramente **Qdenga** (10 a 14 anos na rede, não afetada pela pausa) da **Butantan-DV** (pausa preventiva em 08/06/2026 com denominador explícito `42/500.000 = 0,008%`, sem causa estabelecida, afirmando que vacinados seguem protegidos). Não há frase que desestimule vacinação ou crie pânico. Pequeno polimento de clareza recomendado em `M2-05`.

---

## 4. Status final sugerido para os fatos NOVO

`AUDITADO` indica número, fonte e redação conferidos pela auditoria técnica. **Nenhum fato está `LIBERADO`**: todos dependem do Legal Gate antes de qualquer publicação.

| Fato | Status anterior | Status final sugerido | Motivo / condição |
| :--- | :---: | :---: | :--- |
| **`NOVO-S3D-04`** | `CONTESTADO` (R2 S3-D) | **`AUDITADO`** | Nova redação confirmada na imagem da Fig. 10 (SE 22–24 em 2022; mesma curva de limite 2022–2026). Manter obrigação da ressalva do limite; ajuste opcional `M2-07` ("do PDF") |
| **`NOVO-S3D-20`** | `CONTESTADO` (R2 S3-D) | **`AUDITADO`** | Nova redação reproduzida do zero (23%–26%, 10%, 26%–35%). Acrescentar `R2-03` na observação (suposição de erro não-viesado do nowcast) |
| **`NOVO-S3C-11`** | `PENDENTE_VERIFICACAO` (R2 S3-C) | **`AUDITADO`** | Ajuste D4 (`+1,5 °C` no lugar de `+1,6 °C`) já aplicado em `006` e `S3C.md` e confirmado no recálculo (`+1,547 °C`) |
| `NOVO-S3D-06`, `09`, `10` | `AUDITADO` | **`AUDITADO`** | Confirmados diretamente nas imagens da NI 15/2026 (pág. 7) e IMDC (págs. 12, 13 e 19) |
| `NOVO-S3D-12` | `AUDITADO` | **`AUDITADO`** | Ajuste N6 ("até 75%") já aplicado; regra ONI pico ≥ 1,5 validada como defensável e conservadora |
| `NOVO-S3D-17` | `AUDITADO` (ato 08/06) | **`AUDITADO`** (pós-junho segue `PENDENTE_VERIFICACAO`) | Redação validada sem alarme nem causalidade |
| `NOVO-S3C-03`, `05`, `07`, `12`, `13` | `AUDITADO` | **`AUDITADO`** | Emissividade, 5 cenas de 2026 e validação espacial confirmados independentemente |
| `NOVO-S3F-01` a `09` | `PENDENTE_VERIFICACAO` (R1 S3-F) | **`AUDITADO`** (aguarda Legal Gate) | Ajustes F1–F9 e B1 aplicados, 1.213/1.213 testes passam, inferência sem blocos e ataque LP confirmados. Em `NOVO-S3F-07`, aplicar `R2-01` no resumo do 009 |
| Demais fatos citados no 009 (`S3A`, `S3B`, `S3E`) | mantém laudos anteriores | **Mantém** | Números conferidos contra 004, 005 e 008; nenhum liberado |

---

## 5. Redação exata de cada ajuste pedido

### Relevantes

- **`R2-01` — Report 009, Resposta 3 do resumo** (trocar a penúltima frase):
  > Cerca de 82 mil deles vivem nas áreas onde estão os 40% dos moradores com menor renda média e onde metade ou mais dos moradores não tem árvore na quadra.

- **`R2-02` — Report 006, Limites, item 2** (trocar a segunda frase):
  > Um estudo da Prefeitura, citado no [report 005](005-calor-e-el-nino.md), comparou 260 pares em só 11 estações e viu correlação quase nula entre superfície e sensação térmica (0,039), mas a conta mistura datas de épocas diferentes do ano com diferenças entre lugares, e por isso não prova ausência de relação no mesmo dia.

- **`R2-02` — Report 005, Seção 3, último item** (trocar a primeira frase):
  > Nos **260 pares** analisados pela Prefeitura (Relatório Técnico p. 8, 11 estações no horário de passagem do Landsat, misturando datas e lugares), a temperatura da superfície quase não acompanhou o UTCI (Spearman ρ = 0,039; com temperatura radiante ρ = 0,416 e com temperatura do ar ρ = 0,318). Essa conta agregada não separa diferenças entre épocas do ano de diferenças entre locais no mesmo dia.

- **`R2-03` — Report 007, Seção 3, primeiro ponto abaixo da tabela de atraso** (acrescentar ao final):
  > A faixa da estimativa do InfoDengue (26% a 35%) varia conforme a semana usada (de 0 a 4 semanas atrás) e supõe erro sem viés sistemático na estimativa, o que pode não valer em viradas rápidas de surto.

- **`R2-03` — `reports/facts/propostas/S3D.md`, `NOVO-S3D-20`, observação** (acrescentar ao final):
  > A faixa do InfoDengue (26% a 35%) varia conforme a defasagem usada e supõe erro sem viés sistemático na estimativa.

### Menores

- **`M2-01` — Report 009, "Onde agir primeiro"** (acrescentar após a primeira frase):
  > A renda entra porque famílias com menos recursos têm menos meios para se proteger do calor, mesmo quando o chão de manhã não aparece mais quente.

- **`M2-02` — Report 009, tabela de medidas (linha do telhado)** e **aviso sob a tabela**:
  - Na coluna "Onde primeiro" da linha do telhado, trocar `Telha fina, sem ar; medir dentro antes e depois` por: `Telha fina, sem ar-condicionado; medir dentro antes e depois`.
  - Logo após o aviso "Prova fraca não quer dizer medida ruim.", acrescentar: `O ventilador ajuda abaixo de 35 °C de temperatura do ar, mas acima de 40 °C esquenta o corpo ([008](008-o-que-fazer-no-calor.md)).`

- **`M2-03` — Report 009, siglas e termos**:
  - Em "O calendário de 2027", linha Janeiro: trocar `Funceme` por `Funceme (órgão de meteorologia do estado)`.
  - Abaixo do calendário: trocar `auge no Pacífico` por `ponto mais forte do El Niño`.
  - Em "Dengue: o que vigiar": trocar `até a semana 49` por `até a semana 49 (início de dezembro)`.
  - Em "Perguntas que vale fazer": Pergunta 1, trocar `limite epidêmico` por `limite que indica epidemia`; Pergunta 2, trocar `Ipplan` por `Ipplan (instituto de planejamento da cidade)`; Pergunta 5, trocar `Cagece` por `Cagece (companhia de água)`.

- **`M2-04` — Report 009, Resposta 4 e "O que ainda não sabemos"**:
  - Resposta 4: trocar `dá 81% de chance de o El Niño seguir forte` por `dá 81% ou mais de chance de o El Niño seguir forte ou muito forte`.
  - "O que ainda não sabemos", último ponto: trocar `só cinco imagens de satélite entraram na comparação, a última de 23 de setembro.` por `só cinco imagens de satélite entraram na comparação, a última de 23 de setembro, porque as nuvens impediram imagens válidas de outubro a dezembro.`

- **`M2-05` — Report 009 ("Dengue: o que vigiar", Vacina) e Report 007 (Seção 1, Vacina)**:
  - No 009: `**Vacina:** a Qdenga é a vacina da rede para pessoas de 10 a 14 anos, segundo o plano municipal de janeiro de 2026. A pausa anunciada em junho foi de outra vacina, a Butantan-DV, de uso restrito fora do público geral de Fortaleza. Confirme no posto. ([007](007-chuva-e-dengue-2027.md))`
  - No 007, ao final do item Qdenga, acrescentar: `Confirme a disponibilidade e o público-alvo no posto de saúde.`

- **`M2-06` — Report 007, Resposta curta 3** (acrescentar logo após a frase sobre o sinal laranja):
  > Nas semanas mais recentes (47 e 49), o sistema também apontou mais de 90% de chance de volta do crescimento dos casos em Fortaleza.

- **`M2-07` — Report 007, Seção 1 ("O limite da SMS") e `NOVO-S3D-04`**:
  - Trocar `pág. 33` e `pág. 34` por `pág. 33 do PDF (impressa 34)` e `pág. 34 do PDF (impressa 35)`.

- **`M2-08` — Report 007, Seção 2 ("O resultado depende da definição")** (acrescentar ao final do primeiro ponto):
  > Pelo índice oficial atual da NOAA (RONI, usado no [report 005](005-calor-e-el-nino.md)), o evento de 2023/24 ficou abaixo de 1,5 (pico de 1,42), e a conta seria de 7 de 8 secas (e 6 de 7 até o corte de 1,8).

- **`M2-09` — Report 006, "O que acompanha as diferenças entre lugares"** (trocar no primeiro ponto abaixo da tabela de R²):
  > cerca de 28% com blocos de 3 km e 22% com blocos de 5 km, a conta mais exigente entre as grades de blocos testadas aqui (com exclusão circular de 5 km, cai ainda mais).

- **`M2-10` — Nota para o Legal Gate (`data/sprint3/f_cruzamento/resultados.json`)**:
  > Caso `resultados.json` venha a ser tornado público no futuro, remover os campos `pct_*` com 1 casa decimal (ou arredondá-los para inteiro) para não estreitar a folga de proteção de células suprimidas sob ataque de programação linear.

- **`M2-11` — Report 008 ("Limites") e `S3F_NOTAS.md` (Medida 3)**:
  - No 008 ("Limites", penúltimo item): manter como está ou acrescentar `(e o [006](006-onde-a-cidade-esquenta.md) é citado na abertura para explicar por que a superfície ficou fora)`.
  - Em `S3F_NOTAS.md`, tabela de redações, Medida 3, coluna Fonte: trocar `005, 008` por `005, protocolo da Prefeitura`.

---

## 6. O que não foi verificado nesta rodada

- Não acessamos a internet para conferir mudanças posteriores a 29/12/2026 nem termos de licença bloqueados (IBGE, Planetary Computer, SIMDA, Funceme, InfoDengue, Observatório municipal); todos os arquivos foram verificados nas cópias arquivadas em `raw/` de 29/12/2026.
- Não refizemos o processamento bruto de todas as 413 passagens Landsat nem a reconstrução dasimétrica da S3-A desde os setores censitários (já auditados em duas rodadas anteriores).
- Não lemos o texto integral do Decreto Municipal 16.752 nem do decreto estadual de emergência, que o projeto não coletou.

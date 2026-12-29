# Laudo de Revisão Independente — Sprint 1-B (Jurídico e LAI)

> **Aviso obrigatório:** Esta revisão independente foi realizada por agente de IA (segundo revisor independente, sem participação na produção dos artefatos auditados). **Este laudo não constitui parecer jurídico, não substitui advogado(a) humano(a) inscrito(a) na OAB e não aprova o Legal Gate.** Nenhuma minuta deve ser protocolada e nenhuma decisão jurídica de produção deve ser tomada sem validação jurídica humana.
>
> **Data da auditoria:** 2026-12-29  
> **Método:** Reabertura e conferência independente das fontes primárias oficiais (PDFs, APIs públicas, legislação no Planalto, SAPL/CMFor, AL-CE e portais de licenciamento), com requisições sequenciais somente leitura (intervalo > 1 s por host, User-Agent genérico, sem contorno de bloqueios ou CAPTCHAs e sem protocolo de pedidos). Downloads e scripts mantidos exclusivamente em pasta temporária fora do repositório.

---

## 1. Sumário Executivo e Vereditos

**Veredito geral:** **`APROVADO_COM_RESSALVA`**

Não foram encontrados achados **bloqueantes** (nenhuma norma ou citação fabricada, nenhuma licença presumida sem documento, nenhum dado pessoal preenchido nas minutas LAI, nenhuma inversão de esfera federativa e nenhum pedido de microdados policiais à SUPESP). Todas as 22 evidências binárias/estáticas rebaixadas coincidiram integralmente em SHA-256 com os arquivos coletados pelo agente anterior (apenas páginas HTML dinâmicas variaram por timestamp/renderização), e **100% das citações entre aspas curvas (“ ”) foram confirmadas como literais**.

Foram identificados **6 achados relevantes** e **11 achados menores** que exigem correção antes da submissão ao advogado(a) humano(a) e antes de eventual protocolo das minutas LAI (em especial a omissão da definição legal de "área verde" na própria LC 270/2019 e na LC 450/2025, a exposição assimétrica dos dois lados da controvérsia de vigência da LC 461/2026, a omissão do Decreto Estadual nº 36.552/2025 no rito estadual da LAI e a contradição interna de preenchimento do nome do requerente no corpo das três minutas).

### Veredito por documento

| Documento auditado | Veredito | Bloqueantes | Relevantes | Menores |
| :--- | :---: | :---: | :---: | :---: |
| [PARECER_SPRINT1.md](../../docs/legal/PARECER_SPRINT1.md) | `APROVADO_COM_RESSALVA` | 0 | 3 | 5 |
| [MATRIZ_LICENCAS_ATRIBUICAO.md](../../docs/legal/MATRIZ_LICENCAS_ATRIBUICAO.md) | `APROVADO_COM_RESSALVA` | 0 | 0 | 4 |
| [01-inventario-arboreo-seuma.md](../../docs/legal/lai/01-inventario-arboreo-seuma.md) | `APROVADO_COM_RESSALVA` | 0 | 1 | 2 |
| [02-vetores-lc450-ipplan.md](../../docs/legal/lai/02-vetores-lc450-ipplan.md) | `APROVADO_COM_RESSALVA` | 0 | 1 | 1 |
| [03-agregados-supesp.md](../../docs/legal/lai/03-agregados-supesp.md) | `APROVADO_COM_RESSALVA` | 0 | 2 | 2 |
| [S1B.md](../facts/propostas/S1B.md) | `APROVADO_COM_RESSALVA` | 0 | 1 | 5 |

*(Nota: a contradição do campo `[NOME DO REQUERENTE]` repete-se nas três minutas LAI e é contabilizada individualmente por documento na tabela acima, consolidada como achado R-05 na seção 3.)*

---

## 2. Resultado das 7 Verificações Obrigatórias

### 2.1 LC 270/2019, art. 433 e parágrafo único (`FACT-006`)

- **Fonte conferida:** PDF oficial digitalizado no SAPL (`https://sapl.fortaleza.ce.leg.br/media/sapl/public/normajuridica/2019/12775/lc_270.2019.pdf`, 301 páginas, SHA-256 `0a3379205800ab632cd9e049101c4fc6fe3abbb75aa90e3e28612e4bf7318dd0`), lido diretamente nas imagens das págs. 1, 138, 275, 281 e 285.
- **Redação literal (pág. 138 de 275):**
  - *Caput* e *parágrafo único* transcritos em `PARECER_SPRINT1.md` estão **100% literais** (incluindo `12m²` sem espaço).
- **Natureza jurídica, escopo e prazo:**
  - O dispositivo situa-se no *Capítulo II (Da Arborização), Seção I (Regras Gerais)*, logo após o **art. 430**, que define *arborização urbana* como o conjunto de exemplares arbóreos localizados nos *logradouros públicos*.
  - O índice de **12 m²/hab** consta apenas no **parágrafo único** como **índice mínimo / meta programática com prazo** a ser alcançada com contribuição de políticas públicas de promoção da arborização urbana (*"implementará políticas públicas [...] contribuindo para atingir o índice mínimo de 12m² (doze metros quadrados) de área verde por habitante, no prazo de até 5 (cinco) anos, a partir da entrada em vigor desta Lei"*). Não constitui "piso legal" autônomo que permita publicar "déficit legal" sem definição metodológica.
  - **Prazo:** publicação no DOM nº 16.558 em **02/08/2019** (carimbo na pág. 1 e metadado do SAPL); **art. 999** (pág. 275) prevê vigência **90 dias após a publicação**. Aplicando a LC federal nº 95/1998, art. 8º, § 1º (dia 1 = 02/08/2019; dia 90 = 30/10/2019; dia subsequente = **31/10/2019**), o prazo de 5 anos expirou em **31/10/2024**. Cálculo do parecer confirmado.
  - **Alterações:** a API do SAPL (`normarelacionada/?norma_relacionada=12775`) confirmou exatamente as quatro normas vinculadas (LCs 286/2020, 329/2022, 330/2022 e 402/2024).
- **Achado novo da auditoria (Relevante — R-01):** o parecer afirma que o artigo não define "área verde" e deixa em aberto se haveria definição em outro ponto da lei. A leitura direta dos anexos revelou que **a própria LC 270/2019 define "Área verde" no Anexo VI, inciso XII (pág. 281)**: *“Área verde: Área do parcelamento, incorporada ao Patrimônio Público Municipal, na qual não se pode edificar, destinadas exclusivamente a praças, parques e jardins para usufruto da população.”* Contudo, a **Observação 1 do Anexo VI (pág. 285)** limita essas definições à aplicação do *Livro III (Do Ambiente Construído)* — enquanto o art. 433 trata de arborização em logradouros públicos. Ainda assim, a definição também reaparece quase idêntica no **Anexo I da LC 450/2025 (pág. 232)**. Já a apresentação da SEUMA de 2019 (págs. 15–16, SHA-256 `693bb944...`) soma parques urbanos, ARIEs, APAs, horto, pólos de lazer, jardins, praças e orla, obtendo **18,37 m²/hab** em 2019.

### 2.2 LC 450/2025, LC 461/2026, prazos, controvérsia de vigência e LC 474/2026 (`FACT-008`)

- **LC 450/2025 (`lc_450_plc_0049-25.pdf`, 302 págs., SHA-256 `c794fd87...`):**
  - **Número de artigos:** **620 artigos** (`Art. 1º` a `Art. 620`, todos presentes e legíveis no texto extraído; `Art. 170. VETADO.`). **Inexatidão em `S1B.md` (M-09):** `S1B.md` afirma que o cabeçalho do `Art. 613` não apareceu na extração de texto, mas ele aparece íntegro na pág. 224 (*"Art. 613. Fica vedada a aprovação de projetos de forma tácita..."*).
  - **Data de publicação:** **27/11/2025**, DOM nº 18.202, Suplemento (págs. 1–195, confirmado no SAPL `/api/norma/normajuridica/14309/`).
  - **Cláusula de vigência original (pág. 225):** `Art. 620. Esta Lei Complementar entra em vigor após 180 (cento e oitenta) dias da data de sua publicação.` + `Parágrafo único. Os mapas constantes do Anexo 3 desta Lei Complementar serão publicados em definitivo no prazo de até 90 (noventa) dias após a publicação desta Lei Complementar.`
- **LC 461/2026 (`461-2026_plc_0010-26.pdf`, 2 págs., SHA-256 `127cf703...`):**
  - **Existência e teor:** confirmada. Assinada digitalmente em **29/05/2026**. Altera o art. 620 para: *“Art. 620. Esta Lei Complementar entra em vigor após 18 (dezoito) meses da data de sua publicação.” (NR)*, com vigência imediata na publicação (art. 2º).
  - **Publicação:** o cadastro da norma no SAPL deixa `data_publicacao: null` e `diariooficial.fortaleza.ce.gov.br` bloqueia acesso automatizado com página WAF (`Sua solicitação foi negada`). Porém, a **tramitação oficial do PLC nº 10/2026 no SAPL** (`/api/materia/tramitacao/?materia=118752`) registra: `2026-05-21 | Autógrafo de lei enviado para sanção ou veto` e **`2026-05-29 | Lei Complementar publicada`** (arquivada em `2026-06-08` como *"PROPOSIÇÃO DEVIDAMENTE SANCIONADA E PUBLICADA"*).
  - **Parágrafo único do art. 620:** a LC 461/2026 traz linha pontilhada *antes* do `Art. 620`, mas não *depois* dele — gerando legítima dúvida técnica (LC 95/1998, art. 12, III, "d") sobre a subsistência do parágrafo único, ponto bem observado no parecer.
- **Recontagem independente de prazos:**
  - **180 dias (LC 95/1998, art. 8º, § 1º):** 27/11/2025 (dia 1) → nov (4d) + dez (31d) + jan (31d) + fev/2026 (28d) + mar (31d) + abr (30d) + mai (25d) = 180º dia em **25/05/2026** → vigência no dia subsequente: **26/05/2026** (confirmado). Mesmo excluindo o dia da publicação, o 180º dia seria 26/05/2026 e a vigência **27/05/2026** — ambos anteriores a 29/05/2026.
  - **90 dias (art. 620, parágrafo único):** 27/11/2025 (dia 1) → 90º dia em **24/02/2026** → termo subsequente **25/02/2026** (confirmado).
  - **18 meses (data de 27/05/2027):** a **Lei federal nº 810/1949, art. 2º** (não citada no parecer) fixa a contagem de mês de data a data (27/11/2025 → 27/05/2027). Combinada com a LC 95/1998, art. 8º, § 1º, produz-se a margem **27/05/2027** (se incluído o dia inicial no cômputo do mês) ou **28/05/2027** (dia subsequente à consumação em 27/05/2027). O parecer acerta ao indicar "por volta de 27/05/2027", mas omite a Lei 810/1949 e a margem 27–28/05/2027 (M-01).
- **Exposição dos dois lados da controvérsia (Relevante — R-02):** o parecer fundamenta bem a tese de risco (LC 95/1998 + revogação da LC 62/2009 + vedação de repristinação tácita na LINDB, art. 2º, § 3º), mas **não desenvolve os argumentos jurídicos do outro lado** (eficácia do adiamento e continuidade da LC 62/2009), limitando-se a rotulá-lo como *"Leitura administrativa corrente"*. Faltaram: (a) aprovação do PLC 10/2026 pela Câmara em **21/05/2026** (antes do fim dos 180 dias) e interpretação teleológica da intenção inequívoca de prorrogar a *vacatio* até a edição dos decretos/mapas (arts. 601 e 603); (b) distinção dogmática entre revogação da lei revogadora (LINDB art. 2º, § 3º) e alteração superveniente de cláusula de vigência/suspensão de eficácia; (c) presunção de validade das leis e segurança jurídica (LINDB, arts. 20 e 23). Registre-se que a própria nota do MPCE de 18/12/2026 denomina a LC 450/2025 *"atual Plano Diretor de Fortaleza"*, reforçando o caráter controvertido do tema.
- **LC 474/2026:** **não confirmada.** No SAPL, a consulta `?numero=474&ano=2026` retorna 0 registros, e a última LC cadastrada em 29/12/2026 é a **LC nº 473, de 30/11/2026** (há defasagem de ~2–3 semanas no cadastro de normas do SAPL, cuja norma mais recente é de 09/12/2026). Nas buscas abertas na web, o número 474 em 2026 aparece apenas para o PLO 474/2026 e o art. 474 da LC 450/2025. Contudo, a tramitação oficial do **PLC nº 35/2026** no SAPL (`/api/materia/tramitacao/?materia=131599`) confirma que o **autógrafo foi enviado para sanção ou veto em 21/12/2026** (mesma data atribuída à suposta LC 474), após aprovação em 17/12/2026 e ajuizamento da ACP nº `3004747-08.2026.8.06.0512` pelo MPCE em 17/12/2026 (confirmado em `mpce_noticia.html`). Permanece `PENDENTE_VERIFICACAO` por bloqueio do DOM.

### 2.3 Os 38%, 18% e as ZEIS (45 para 87)

- **Fonte conferida:** notícia oficial do Ipplan de 10/10/2025 (`ipplan_noticia_95.html`).
- **Verificação:**
  - Refere-se expressamente à **minuta de lei** disponibilizada em 09/10/2025 (antes da Conferência da Cidade e antes da Câmara Municipal), **não** à lei final sancionada.
  - **38% (38,43% no título):** refere-se à **Macrozona do Ambiente Natural**, que engloba **ZPA** e **Zona de Uso Sustentável** (*"um acréscimo de 38% da Macrozona do Ambiente Natural"*).
  - **18%:** refere-se à **Zona de Preservação Ambiental (ZPA)** (*"houve um acréscimo de 18% de ZPA em relação ao Plano anterior"*), e **não** a **APAs** (Áreas de Proteção Ambiental). A contestação do parecer está integralmente correta.
  - **ZEIS 1 (45 para 87):** consta na mesma notícia sobre a **minuta** (*"aumento no número de Zeis de assentamentos do tipo favela (tipo 1) — além do aumento de poligonais dessas zonas —, saindo de 45 para 87"*). No PDF oficial da **LC 450/2025**, o articulado (arts. 546–564 e 605) não traz contagem numérica, e o **Anexo 3.5** (págs. 288–295) é composto apenas por imagens rasterizadas, impedindo contagem auditável sem os vetores originais. A criação da **ZEIS 4 (Reparação)** está confirmada no **art. 562** da LC 450/2025.

### 2.4 Notas Técnicas da ANPD (54/2025, 1/2026 e 20/2026) e "dado público não é dado livre" (`FACT-012`)

- **Fontes conferidas:** os 4 PDFs oficiais baixados de `gov.br/anpd` (todos os 4 SHA-256 coincidem byte-a-byte com o parecer):
  1. **NT nº 54/2025/FIS/CGF/ANPD** (46 págs.): propõe o *Mapa de Temas Prioritários 2026–2027*. Menciona *raspagem de dados* apenas 1 vez (retrospectiva do Tema 4 do MTP 2024–2025) e cita medidas preventivas sobre uso de dados públicos de crianças/adolescentes no treino de IA. **0 ocorrências** de *"dado público não é dado livre"*.
  2. **NT nº 1/2026/FIS/CGF/ANPD** (10 págs.): caso concreto **X Corp. / Grok** (deepfakes sexuais). **0 ocorrências** de *raspagem/scraping*, **0 ocorrências** de *RIPD/art. 38* e **0 ocorrências** da frase. **Nuance não registrada no parecer (M-03):** o item 5.11 (págs. 4–5) invoca expressamente os arts. 6º, I, e 7º, § 4º, da LGPD para afastar compatibilidade entre o compartilhamento público inicial e a geração de conteúdo sintético pelo Grok.
  3. **NT nº 1/2026/CPPE/CGF/SFI/ANPD** (31 págs., outra unidade): balanço do MTP 2024–2025. Na pág. 24 (Tabela 10), confirma que a consolidação de orientações sobre raspagem estava **"Em atraso. Previsto para o primeiro semestre de 2026."** **0 ocorrências** da frase ou de *RIPD/art. 38*.
  4. **NT nº 20/2026/COPR/CGPAR/SRE/ANPD** (20 págs.): proposta de *Agenda Regulatória 2027–2028*. Menciona contribuições sobre *web scraping* (item 5.2.2.5) e manutenção do tema *RIPD* na agenda (item 5.5.3.6). **Nuance útil (M-03):** os itens 5.2.4.8–5.2.4.9, provável origem do equívoco do texto-base, relatam apenas a raspagem automatizada feita pela *própria ANPD* sobre 31 sites de notícias para mapear temas de debate. **0 ocorrências** da frase.
- **Frase *"dado público não é dado livre"*:** não aparece em nenhuma das 4 notas técnicas nem retornou ocorrência literal em busca no domínio `gov.br/anpd`; trata-se de síntese doutrinária/secundária do **art. 7º, §§ 3º, 4º, 6º e 7º, da LGPD** (Lei nº 13.709/2018).
- **Art. 38 da LGPD:** verificado literalmente no Planalto (*"A autoridade nacional poderá determinar ao controlador que elabore relatório de impacto..."*). O parecer acerta ao contestar a obrigatoriedade automática do RIPD e recomendá-lo como boa prática voluntária.

### 2.5 Matriz de Licenças e Atribuição (amostragem de 10 fontes)

Foram conferidas **10 fontes** (acima do mínimo de 6):

1. **Fortaleza em Mapas / Ipplan:** termo próprio e citação padrão em `mapas.fortaleza.ce.gov.br/dados-abertos/api` confirmados **literalmente**. Ambiguidade de *"soluções civis, pesquisas e afins"* bem avaliada.
2. **CKAN Fortaleza:** `package_search?rows=1000` retornou exatamente `count=640`, `len(results)=640` (SHA-256 idêntico). Todas as 14 faixas de `license_id` (incluindo **279 vazios**), todas as contagens por órgão (SEFIN, Ipplan, SEUMA, URBFOR) e as organizações de teste (`pentest-org-2026`, `audit-org-1788124347`) foram **100% reproduzidas**. Citações do Decreto nº 15.358/2022 (arts. 2º, III; 3º, IV; 8º, VI; 14) confirmadas literalmente.
3. **IDE-SEFIN:** página `/licencas` (SHA-256 idêntico) confirma **CC BY 4.0**, uso comercial expresso, exceções por camada, modelo de citação e cláusula LGPD (item 1.4).
4. **OSM / ODbL 1.0 / OSMF Collective Database Guideline / CC BY 4.0:** citações literais da ODbL § 4.4(d) e da OSMF Guideline confirmadas 100%. Análise de *Derivative Database*, *Collective Database*, *Produced Work*, *share-alike* e separação em 5 esquemas é juridicamente consistente e prudente. Pequena imprecisão de subitem: `CC BY 4.0, § 2(a)(5)` deve ser precisada para **`§ 2(a)(5)(B)`** (M-06).
5. **MapBiomas:** rodapé da página inicial confirma literalmente *"Os dados do MapBiomas são de uso público, aberto e gratuito mediante referência."* e `CC BY 4.0`; `/termos-de-uso` respondeu HTTP 404. A auditoria localizou também o **FAQ ativo** (`https://brasil.mapbiomas.org/faq/?tema=dados`, item 14), que confirma o formato oficial de citação e o rodapé CC BY 4.0, enquanto variações CC BY-SA aparecem apenas em produtos específicos (ex.: solo) (M-07).
6. **Overture Maps:** `docs.overturemaps.org/attribution/` (SHA-256 idêntico) confirma ODbL em Base, Buildings, Divisions e Transportation; CDLA Permissive 2.0 em Places (com Foursquare em Apache 2.0 e AllThePlaces em CC0 1.0); e Addresses por origem — com o dado útil de que **Brasil/IBGE (via AddressForAll) consta expressamente sob CC0** (M-07).
7. **Google Open Buildings:** dupla licença à escolha (CC BY 4.0 ou ODbL 1.0) e citação literal confirmadas.
8. **Meta/WRI Canopy Height Maps:** CC BY 4.0 (AWS Registry, citação Maxar © 2016) e Apache 2.0 (GitHub `LICENSE`) confirmados.
9. **Querido Diário:** código MIT confirmado; ausência de licença explícita de dados na documentação da API confirmada; Lei nº 9.610/1998, art. 8º, IV, confirmada.
10. **IBGE e SUPESP:** HTTP 403 confirmado em `servicodados.ibge.gov.br/api/docs/` e `ce.gov.br/supesp/`; Decreto nº 8.777/2016, art. 4º, e termo restritivo da BC250/2019 confirmados literalmente.

- **Licença presumida sem documento?** **Não.** Todas as lacunas e bloqueios foram registrados explicitamente sem presunção indevida.
- **Falha menor na atribuição pronta (M-05):** na seção 5 da matriz, as 4 fontes em CC BY 4.0 não trazem o **link/URI da licença CC BY 4.0** (`https://creativecommons.org/licenses/by/4.0/`), exigido pelo § 3(a)(1)(C) e mencionado pela própria nota da seção.

### 2.6 Minutas LAI (`01`, `02`, `03`)

- **Órgão e canal:** corretos nas 3 minutas (SEUMA e Ipplan na esfera municipal via e-SIC Fortaleza; SUPESP/SSPDS na esfera estadual via SIC/site estadual/155, com alerta expresso contra uso do e-SIC municipal). A vinculação da URBFOR à SEUMA e do Ipplan à SEGOV foi confirmada literalmente na **LC 460/2026, art. 1º**. Os dados factuais citados nas minutas foram conferidos (`podas_recolhimento_supressao` no CKAN só tem arquivos de 2023; camada 534 do Fortaleza em Mapas é `Atendimentos Plano de Arborização`, ref. `2021`; nomes dos Anexos 3.1 a 3.5 da LC 450/2025 batem com a pág. 287).
- **Lei certa por esfera:** correta (municipal nas minutas 01 e 02; estadual + federal geral na minuta 03). **Porém**, na esfera estadual (Minuta 03 e Parecer seção 6), **faltou verificar o Decreto Estadual nº 36.552, de 16/04/2025** (DOE 23/04/2025), que atualmente regulamenta o Sistema Estadual de Acesso à Informação e os SICs do Poder Executivo do Ceará (R-03), além de ajustes de precisão nos arts. 13, § 1º, 17 e 19 da Lei Estadual nº 15.175/2012 (R-04).
- **Prazos e recursos:** esfera municipal **100% conferida** no Decreto Municipal nº 13.305/2014 (arts. 13, § 1º; 14; 19; 20; 21; 22; 48; 70) e na Decisão CMAI nº 59/2026. Na esfera estadual, o prazo de 10 dias para o CEAI tem fundamento subsidiário expresso no **art. 19 da Lei Estadual 15.175/2012 c/c art. 59 da Lei Federal nº 9.784/1999** (não mera "cautela").
- **Clareza, atendibilidade e PII:** pedidos bem recortados (exportação nativa, sem trabalho adicional de consolidação). **Nenhum dado pessoal real está preenchido.** Contudo, há **contradição interna nas 3 minutas (R-05):** o cabeçalho proíbe pôr o nome no texto do pedido, mas o modelo do pedido insere `[NOME DO REQUERENTE]` duas vezes no corpo. Na Minuta 03, o item 3 pede boletins da Lei 16.562/2018 desde 2009, antes da criação da SUPESP em 2018 (M-08).
- **SUPESP exclusivamente agregados:** **plenamente atendido** — pedido restrito a agregados anonimizados, cláusula expressa de exclusão de microdados/inteligência, aceitação de supressão de células pequenas e quarentena em caso de entrega indevida de PII (LGPD, arts. 4º, III, "a" e § 2º, e 12).

### 2.7 Norma/artigo/URL, citações literais e revisão humana

- **Norma, artigo e URL:** cobertura quase integral; lacunas pontuais listadas nos achados (Lei 810/1949, art. 2º; Decreto Estadual 36.552/2025; Lei 9.784/1999, art. 59; LGPD art. 7º, § 6º e art. 4º, § 4º; CC BY 4.0 § 2(a)(5)(B)).
- **Citações literais:** **todas as citações entre aspas curvas conferidas são literais.**
- **Lista de revisão humana:** boa base (8 itens no parecer, 6 na matriz), mas faltam 4 itens relevantes para completude (M-04).

---

## 3. Registro Detalhado de Achados

### Achados Bloqueantes
Nenhum achado bloqueante identificado.

### Achados Relevantes

| ID | Gravidade | Local | Evidência verificada | Correção pedida |
| :---: | :---: | :--- | :--- | :--- |
| **R-01** | Relevante | `PARECER_SPRINT1.md` (Seção 1) e `S1B.md` (`FACT-006`) | O parecer afirma que o art. 433 não define "área verde" e não descarta definição na lei. A leitura direta do PDF oficial da LC 270/2019 localizou definição expressa no **Anexo VI, inciso XII (pág. 281)** (*“Área do parcelamento, incorporada ao Patrimônio Público Municipal, na qual não se pode edificar, destinadas exclusivamente a praças, parques e jardins para usufruto da população”*), restrita ao *Livro III* pela **Observação 1 (pág. 285)**; definição quase idêntica consta no **Anexo I da LC 450/2025 (pág. 232)**. Também faltou citar o **art. 430** da LC 270/2019 (*arborização urbana* = logradouros públicos). | Atualizar a Seção 1 do parecer e a linha `FACT-006` em `S1B.md` para incorporar o Anexo VI, XII + Observação 1 da LC 270/2019, o art. 430 da LC 270/2019 e o Anexo I da LC 450/2025, removendo a nota de "não descartada" e remetendo à revisão humana a extensão da definição do Livro III ao art. 433. |
| **R-02** | Relevante | `PARECER_SPRINT1.md` (Seção 2.2) | A controvérsia sobre a prorrogação após o fim dos 180 dias (26/05/2026 vs 29/05/2026) apresenta fundamentação jurídica apenas para o lado do risco (LC 95/1998 + LINDB art. 2º, § 3º), reduzindo o outro lado a *"Leitura administrativa corrente"* sem tese jurídica. Além disso, o SAPL (`/api/materia/tramitacao/?materia=118752`) registra que o PLC 10/2026 foi aprovado e enviado à sanção em **21/05/2026** (antes do fim dos 180 dias) e publicado em **29/05/2026**. | Equilibrar a Seção 2.2 expondo os fundamentos jurídicos de ambos os lados: (i) tese de prorrogação eficaz (aprovação legislativa anterior ao termo, interpretação teleológica da LC 461/2026, distinção entre repristinação e alteração superveniente de cláusula de vigência, LINDB arts. 20 e 23); e (ii) tese de vigência consumada e vedação de repristinação tácita (LC 95/1998 art. 8º, § 1º + LINDB art. 2º, § 3º), registrando o dado oficial de tramitação do PLC 10/2026. |
| **R-03** | Relevante | `PARECER_SPRINT1.md` (Seção 6) e `03-agregados-supesp.md` | O rito estadual apoia-se apenas na Lei Estadual nº 15.175/2012, omitindo o **Decreto Estadual nº 36.552, de 16/04/2025** (DOE 23/04/2025), que regulamenta atualmente o Sistema Estadual de Acesso à Informação e os SICs do Poder Executivo do Ceará. | Incluir a verificação integral do texto oficial do Decreto Estadual nº 36.552/2025 (e eventuais alterações da Lei 15.175/2012) como condicionante obrigatória antes do protocolo da Minuta 03, atualizando a Seção 6 do parecer e a lista de revisão humana. |
| **R-04** | Relevante | `PARECER_SPRINT1.md` (Seção 6) e `03-agregados-supesp.md` (tabela de prazos/recursos) | Na Lei Estadual nº 15.175/2012: (a) o **art. 13, § 1º**, tem redação específica voltada à remessa pelo Comitê Setorial ao órgão detentor em 20 dias — devendo ser conjugado com o **art. 11, § 1º, da Lei Federal nº 12.527/2011**; (b) o parecer enquadra "sem resposta" apenas como *"Recurso ao CGAI (art. 17)"*, omitindo que o art. 17, *caput*, trata de indeferimento e que o **descumprimento de prazos** figura expressamente no **art. 17, § 3º, II** (CEAI); (c) o **art. 19** manda aplicar subsidiariamente a **Lei Federal nº 9.784/1999**, cujo **art. 59** fixa o prazo de **10 dias** para recurso administrativo (não mera "cautela"). | Corrigir a tabela da Seção 6 do parecer e a seção "Prazos e recursos" da Minuta 03 para citar conjuntamente Lei 12.527/2011 art. 11, § 1º, distinguir corretamente art. 17 *caput* e art. 17, § 3º, II, e fundamentar o prazo de 10 dias no art. 19 da Lei 15.175/2012 c/c art. 59 da Lei 9.784/1999. |
| **R-05** | Relevante | `01-inventario-arboreo-seuma.md`, `02-vetores-lc450-ipplan.md` e `03-agregados-supesp.md` | As três minutas instruem em negrito que dados pessoais (inclusive nome) vão apenas nos campos do cadastro e **não** no texto do pedido, mas o modelo do corpo do pedido insere `[NOME DO REQUERENTE]` na primeira linha e na assinatura — induzindo exposição desnecessária do nome em eventuais registros públicos de transparência passiva. | Remover `[NOME DO REQUERENTE]` do corpo e da assinatura das três minutas, adotando redação impessoal (ex.: *"O(a) requerente, já identificado(a) no cadastro deste sistema, ..."*), mantendo a identificação estritamente no formulário cadastral do e-SIC/SIC. |

### Achados Menores

| ID | Gravidade | Local | Evidência verificada | Correção pedida |
| :---: | :---: | :--- | :--- | :--- |
| **M-01** | Menor | `PARECER_SPRINT1.md` (Seção 2.2) e `S1B.md` (`NOVO-S1B-01`) | A data "por volta de 27/05/2027" (18 meses após 27/11/2025) não cita a **Lei Federal nº 810/1949, art. 2º**, nem explicita a margem **27/05/2027 ou 28/05/2027** conforme a combinação com a LC 95/1998, art. 8º, § 1º. | Citar a Lei nº 810/1949, art. 2º (com URL oficial do Planalto), e registrar expressamente a margem 27–28/05/2027. |
| **M-02** | Menor | `PARECER_SPRINT1.md` (Seção 2.5), `02-vetores-lc450-ipplan.md` e `S1B.md` (`NOVO-S1B-03`) | O SAPL confirma que o autógrafo do **PLC 35/2026** foi enviado para sanção ou veto em **21/12/2026** e que o cadastro de LCs no SAPL está parado na LC 473 (30/11/2026). Também tramitou o **PLC 34/2026** (LPUOS). Esses dados oficiais não foram citados. | Registrar o envio do autógrafo do PLC 35/2026 em 21/12/2026 e a defasagem do SAPL no parecer, em `S1B.md` e nos cuidados da Minuta 02 (incluindo referência opcional ao PLC 34/2026 no item 6). |
| **M-03** | Menor | `PARECER_SPRINT1.md` (Seções 3 e 4) | (a) A NT 1/2026/FIS (item 5.11) efetivamente invoca os arts. 6º, I, e 7º, § 4º, da LGPD sobre dados tornados manifestamente públicos em IA (ainda que sem tratar de raspagem); (b) a NT 20/2026 (itens 5.2.4.8–5.2.4.9) descreve raspagem realizada pela própria ANPD; (c) na Seção 4, faltou citar o **art. 7º, § 6º**, e o **art. 4º, § 2º (informe à ANPD) e § 4º** da LGPD. | Acrescentar essas nuances nas Seções 3 e 4 do parecer para maior precisão técnica. |
| **M-04** | Menor | `PARECER_SPRINT1.md` (tabela de revisão humana) e `MATRIZ_LICENCAS_ATRIBUICAO.md` (Seção 6) | Faltam na lista de revisão humana: (i) subsistência do parágrafo único do art. 620 da LC 450/2025 após a LC 461/2026 (LC 95/1998, art. 12, III, "d"); (ii) alcance da definição de "área verde" do Anexo VI, XII, da LC 270/2019; (iii) conformidade com o Decreto Estadual nº 36.552/2025; (iv) limites jurídicos de raspagem direta frente ao bloqueio WAF do DOM Fortaleza. | Complementar as listas de revisão humana do parecer e da matriz com esses 4 pontos. |
| **M-05** | Menor | `MATRIZ_LICENCAS_ATRIBUICAO.md` (Seção 5) | Os modelos prontos de atribuição das 4 fontes em CC BY 4.0 (IDE-SEFIN, Google Open Buildings, Meta/WRI CHM e MapBiomas) omitem o **link/URI da licença** (`https://creativecommons.org/licenses/by/4.0/`), exigido pelo § 3(a)(1)(C) e lembrado pela própria nota de rodapé da seção. | Inserir o link `https://creativecommons.org/licenses/by/4.0/` nos 4 textos de atribuição pronta em CC BY 4.0. |
| **M-06** | Menor | `MATRIZ_LICENCAS_ATRIBUICAO.md` (Seção 4.2) | Cita `CC BY 4.0, § 2(a)(5)`; a cláusula específica *"No downstream restrictions"* é o **`§ 2(a)(5)(B)`**. | Precisar a referência para `CC BY 4.0, § 2(a)(5)(B)`. |
| **M-07** | Menor | `MATRIZ_LICENCAS_ATRIBUICAO.md` (Seções 2 e 5) | (a) No MapBiomas, o FAQ ativo (`brasil.mapbiomas.org/faq/?tema=dados`, item 14) fornece o formato oficial de citação e confirma o rodapé CC BY 4.0; (b) no Overture `Addresses`, os dados do Brasil (IBGE via AddressForAll) estão expressamente licenciados em **CC0**; (c) na IDE-SEFIN, a matriz resume `"mapas de fundo"` e `"imagens aéreas ou de satélite"` como `"mapas de base"` e `"imagens aéreas"`. | Atualizar essas três entradas com os detalhes primários conferidos. |
| **M-08** | Menor | `03-agregados-supesp.md` (item 3) | Pede os boletins mensais previstos na Lei Estadual nº 16.562/2018 *"no mesmo período"* (desde janeiro de 2009), mas a SUPESP e essa obrigação só foram criadas pela lei de **2018**. | Ajustar o recorte temporal do item 3 para *"a partir da criação da SUPESP (Lei Estadual nº 16.562/2018) até o último mês consolidado"*. |
| **M-09** | Menor | `S1B.md` (Seção 1, linha `FACT-008 (artigos)`) | Afirma que *"O cabeçalho do art. 613 não apareceu na extração de texto"*, mas o `Art. 613.` está íntegro na extração de texto da pág. 224 do PDF oficial. | Corrigir a observação em `S1B.md` registrando os 620 artigos completos (`Art. 1º` a `Art. 620`, com `Art. 170` vetado). |
| **M-10** | Menor | `01-inventario-arboreo-seuma.md` (itens 3 e 5) | Pede séries históricas de 13–14 anos (desde 2013/2014) sem ressalva de disponibilidade digital inicial no próprio texto dos itens (risco de objeção por desproporcionalidade sob o Decreto 13.305/2014, art. 11, II). | Acrescentar *"ou desde o ano mais antigo disponível em formato digital"* nos itens 3 e 5. |
| **M-11** | Menor | `S1B.md` (Seções 1 e 3) e `PARECER_SPRINT1.md` (Seção 7) | (a) `acessoainformacao.fortaleza.ce.gov.br` apresenta desafio CAPTCHA/bot block no acesso automatizado e não constou na tabela de bloqueios; (b) `diariooficial.fortaleza.ce.gov.br` retorna HTTP 200 com página WAF anti-bot (não 403); (c) na linha `FACT-003` de `S1B.md`, os 546 mapas foram citados com hash, mas sem a URL da API (`https://mapas.fortaleza.ce.gov.br/api/v1/maps`); (d) na notícia do Ipplan (10/10/2025), o título fala em `38,43% em áreas verdes` enquanto o corpo fala em `38% da Macrozona do Ambiente Natural`. | Registrar o bloqueio CAPTCHA do e-SIC Fortaleza, explicitar a URL da API de mapas em `FACT-003` e anotar a divergência título/corpo na notícia do Ipplan. |

---

## 4. Status Sugerido para Cada FACT (`FACTS_LOG.md` e `S1B.md`)

> **Regra de governança:** em consonância com [FACTS_LOG.md](../facts/FACTS_LOG.md) e [SQUAD_ARCHITECTURE.md](../../docs/governance/SQUAD_ARCHITECTURE.md), nenhum fato recebe `Status Jurídico = LIBERADO` por esta auditoria de IA; todos os itens com conteúdo jurídico permanecem em `PENDENTE_REVISAO` ou `COM_CONDICIONANTE` até aprovação de advogado(a) humano(a).

### 4.1 Fatos existentes no `FACTS_LOG.md`

| ID | Recorte auditado | Status Auditoria sugerido | Status Jurídico sugerido | Justificativa da auditoria |
| :--- | :--- | :---: | :---: | :--- |
| `FACT-003` | Licenças (CKAN 640 / Mapas 546 / Dec. 15.358) | `CONTESTADO` *(quanto à ideia de licença aberta única)* / `PENDENTE_VERIFICACAO` *(quanto às 214 camadas da IDE-SEFIN)* | `COM_CONDICIONANTE` | Confirmados 640 datasets CKAN (279 sem licença) e 546 mapas; Decreto 15.358/2022 não fixa licença única (art. 8º, VI). Uso condicionado a triagem dataset a dataset. |
| `FACT-006` | Parte legal (LC 270/2019, art. 433) | `CONTESTADO` *(mantido)* | `PENDENTE_REVISAO` | O índice de 12 m²/hab está no parágrafo único como meta programática com prazo encerrado em 31/10/2024, não "piso legal" autônomo. Há definição de "área verde" no Anexo VI, XII (restrita ao Livro III pela Obs. 1), exigindo reconciliação jurídica e recálculo numérico com população auditada. |
| `FACT-008` | LC 450/2025 (PDPS) | `CONTESTADO` *(artigos, vigência e "APAs +18%")* / `PENDENTE_VERIFICACAO` *(38% e 45→87 na lei final)* | `PENDENTE_REVISAO` | Confirmados 27/11/2025, **620 artigos** (não 619) e ZEIS 4 (art. 562). Contestado: "APAs +18%" (é ZPA na minuta) e plano vigente sem ressalva (LC 461/2026 adiou para 18 meses, ~27–28/05/2027, com controvérsia jurídica de vigência). |
| `FACT-012` | NTs ANPD 54/2025, 1/2026 e 20/2026 + RIPD | `CONTESTADO` | `COM_CONDICIONANTE` | As NTs existem, mas não contêm a frase *"dado público não é dado livre"* nem instituem regra geral de raspagem ou RIPD automático (art. 38 diz *"poderá determinar"*). A cautela jurídica permanece válida sob a LGPD (art. 7º, §§ 3º, 4º, 6º e 7º). |
| `FACT-014` | Recorte e-SIC (média de 7 dias) | `PENDENTE_VERIFICACAO` | `PENDENTE_REVISAO` | Nenhuma fonte primária lida confirmou a média de 7 dias; o prazo legal confirmado é de 20 + 10 dias (Decreto 13.305/2014, arts. 13, § 1º, e 14). |

### 4.2 Fatos novos propostos em `S1B.md`

| ID | Síntese | Status Auditoria sugerido | Status Jurídico sugerido | Observação da auditoria |
| :--- | :--- | :---: | :---: | :--- |
| `NOVO-S1B-01` | LC 461/2026 adiou vigência da LC 450/2025 para 18 meses (~27–28/05/2027) | `AUDITADO` *(quanto ao texto da norma e registro no SAPL)* | `PENDENTE_REVISAO` | Acrescentar registro de publicação em 29/05/2026 na tramitação do PLC 10/2026 e Lei 810/1949 (margem 27–28/05/2027). |
| `NOVO-S1B-02` | Contagem dos 180 dias originais termina em 25/05/2026 (vigência em 26/05/2026) | `AUDITADO` *(quanto ao cálculo aritmético pela LC 95/1998)* / `PENDENTE_VERIFICACAO` *(quanto ao efeito jurídico)* | `PENDENTE_REVISAO` | Separar explicitamente o cálculo aritmético (verificado) da tese jurídica sobre repristinação/vigência (que exige advogado humano e exposição dos dois lados). |
| `NOVO-S1B-03` | Suposta LC 474/2026 alterando o Anexo 3 da LC 450/2025 | `PENDENTE_VERIFICACAO` | `PENDENTE_REVISAO` | Ausente no SAPL; DOM bloqueado. Registrar o fato confirmado de que o autógrafo do PLC 35/2026 foi enviado para sanção/veto em 21/12/2026. |
| `NOVO-S1B-04` | ACP do MPCE contra o PLC 35/2026 (proc. `3004747-08.2026.8.06.0512`) | `AUDITADO` *(quanto ao ajuizamento)* | `PENDENTE_REVISAO` | Confirmado em nota oficial do MPCE de 18/12/2026; decisão liminar/mérito pendente. |
| `NOVO-S1B-05` | IDE-SEFIN sob CC BY 4.0 com uso comercial e exceções por camada | `AUDITADO` | `COM_CONDICIONANTE` | Confirmado integralmente na página `/licencas`. Condicionado à conferência de metadados por camada e não reidentificação. |
| `NOVO-S1B-06` | Overture Maps: ODbL em 4 temas; Places em CDLA Permissive 2.0 (+ Apache 2.0/CC0) | `AUDITADO` | `COM_CONDICIONANTE` | Confirmado em `docs.overturemaps.org/attribution/`. Acrescentar que `Addresses` (Brasil/IBGE) está sob CC0. |
| `NOVO-S1B-07` | Dever legal da SUPESP de publicar boletins mensais segmentados (Lei 16.562/2018, art. 3º, § 3º) | `AUDITADO` | `PENDENTE_REVISAO` | Texto literal confirmado no PDF da AL-CE; conferir vigência/eventuais alterações estaduais. |
| `NOVO-S1B-08` | Vinculação do Ipplan à SEGOV e da URBFOR à SEUMA (LC 460/2026, art. 1º) | `AUDITADO` | `NAO_APLICAVEL` | Confirmado literalmente no PDF oficial da LC 460/2026 no SAPL. |
| `NOVO-S1B-09` | Organizações de teste no CKAN de produção (`pentest-org-2026`, `audit-org-1788124347`) | `AUDITADO` | `NAO_APLICAVEL` | Confirmado na resposta ao vivo do CKAN (1 dataset cada). Exige allowlist de organizações na ingestão. |
| `NOVO-S1B-10` | SEUMA apresentou 18,37 m²/hab de área verde em 2019 (outra base de cálculo) | `AUDITADO` *(quanto ao registro na apresentação)* / `CONTESTADO` *(frente aos 8,62 m²/hab de `FACT-006`)* | `PENDENTE_REVISAO` | Confirmado nas págs. 15–16 da apresentação oficial da SEUMA (inclui parques, ARIEs, APAs, praças, jardins e orla). |

---

## 5. Bloqueios e Limitações Desta Auditoria

| Fonte / Portal | Resultado observado (2026-12-29) | Impacto |
| :--- | :--- | :--- |
| `diariooficial.fortaleza.ce.gov.br` | HTTP 200 com página WAF/anti-bot (*"Sua solicitação foi negada"*) | Impediu conferência direta no DOM da publicação da LC 461/2026, eventual LC 474/2026 e decretos regulamentares da LC 450/2025 |
| `acessoainformacao.fortaleza.ce.gov.br` | HTTP 200 com desafio CAPTCHA anti-bot | Impediu conferência automatizada da lista de órgãos no formulário do e-SIC Fortaleza |
| `www.ce.gov.br/supesp/` | HTTP 403 | Impediu leitura de termos de uso e catálogo oficial de indicadores da SUPESP |
| `cearatransparente.ce.gov.br` | HTTP 403 | Impediu conferência automatizada do formulário estadual de acesso à informação |
| `servicodados.ibge.gov.br/api/docs/` | HTTP 403 | Impediu leitura do termo geral de uso das APIs do IBGE |
| `brasil.mapbiomas.org/termos-de-uso` | HTTP 404 | Substituído com sucesso pela leitura do rodapé da home e do FAQ (`/faq/?tema=dados`) |

*(Nenhum bloqueio ou CAPTCHA foi contornado; todos os itens bloqueados permanecem registrados como não verificados em fonte primária direta.)*

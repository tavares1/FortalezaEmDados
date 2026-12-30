# Matriz de licenças e atribuição

> **Parecer preliminar produzido por IA (agente do Sprint 1-B). Não é parecer de advogado(a) e não aprova o Legal Gate.** Os itens que exigem revisão humana estão na seção 6. Status de todas as linhas: **proposto**.
>
> Coleta: 2026-12-29. Texto entre aspas curvas (“ ”) é cópia literal da fonte lida. Os hashes estão na seção 7.

## 1. Conclusões em cinco linhas

1. **Não existe uma licença única para "dados abertos de Fortaleza".** No CKAN ela varia por dataset, e 279 dos 640 não têm licença preenchida.
2. **IDE-SEFIN usa CC BY 4.0**, com uso comercial expresso e exceções por camada. É a fonte municipal com a situação jurídica mais clara.
3. **Fortaleza em Mapas não adota licença padronizada.** Tem um termo próprio, permissivo, mas ambíguo quanto a uso comercial.
4. **ODbL vem de duas portas:** OSM e também Overture (Base, Buildings, Divisions, Transportation). As duas ficam em camada separada (seção 4).
5. **IBGE (termo geral) e SUPESP (qualquer termo) não foram verificados:** os sites responderam HTTP 403. A licença fica em aberto, não presumida.

## 2. Matriz por fonte: licença e condições

| Fonte | Licença ou termo encontrado (URL) | Uso comercial | Share-alike | Risco | Parecer proposto |
|---|---|---|---|---|---|
| **Fortaleza em Mapas / Ipplan** | Sem licença padronizada. Termo próprio na [página da API](https://mapas.fortaleza.ce.gov.br/dados-abertos/api): “A utilização, cópia, extração e reprodução dos dados são livres para o desenvolvimento de soluções civis, pesquisas e afins, sendo obrigatória a citação da fonte original” | Não expresso; “soluções civis, pesquisas e afins” é ambíguo | Não | Médio | **Com condicionante:** usar com citação; pedir confirmação de licença e uso comercial (minuta 02) |
| **CKAN Fortaleza** | Sem licença geral encontrada. Campo `license_id` por dataset ([API](https://dados.fortaleza.ce.gov.br/api/3/action/package_search?rows=1000&fl=name,title,license_id,license_title,organization)); distribuição na seção 3 | Depende do dataset; vedado nos NC | Sim em ODbL, CC BY-SA e GFDL | Alto se tratado em bloco | **Com condicionante:** liberar dataset a dataset |
| **IDE-SEFIN** | [CC BY 4.0](https://ide.sefin.fortaleza.ce.gov.br/licencas), “Salvo indicação em contrário nos metadados de cada camada”. Exceções: “mapas de fundo, imagens aéreas ou de satélite e camadas de outras instituições”, brasão, marcas e logotipos, código-fonte do portal | Sim: “inclusive para fins comerciais” | Não | Baixo; médio onde houver dado pessoal | **Favorável com condicionante:** conferir metadados da camada; não reidentificar |
| **IBGE** | Página geral: **HTTP 403, não lida**. Base normativa: [Decreto 8.777/2016](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2016/decreto/d8777.htm), art. 4º (red. Decreto 9.903/2019). Contraexemplo por produto: [termo da BC250/2019](https://geoftp.ibge.gov.br/cartas_e_mapas/bases_cartograficas_continuas/bc250/versao2019/informacoes_tecnicas/BC250_termo_uso_2019.pdf) | Em regra sim (inferência do art. 4º). Na BC250/2019: “É vedada a locação ou comercialização parcial ou integral do produto” | Não localizado | Médio | **Com condicionante:** checar o termo de cada produto; CNEFE sem endereço residencial em saída pública |
| **OpenStreetMap** | [ODbL 1.0](https://www.openstreetmap.org/copyright) ([texto](https://opendatacommons.org/licenses/odbl/1-0/)) | Sim | **Sim** (§4.4) | Alto se misturado | **Com condicionante:** camada isolada |
| **Overture Maps** | [Por tema](https://docs.overturemaps.org/attribution/): Base, Buildings, Divisions e Transportation em **ODbL**; Places em CDLA Permissive 2.0, com parcelas Apache 2.0 e CC0; Addresses varia por origem; **Brasil: IBGE via AddressForAll, em CC0** | Sim | **Sim** nos temas ODbL | Alto se tratado como permissivo | **Com condicionante:** temas ODbL na mesma camada isolada do OSM |
| **Google Open Buildings** | [CC BY 4.0 **ou** ODbL 1.0, à escolha](https://sites.research.google/gr/open-buildings/): “you can pick which of the two licenses you prefer” | Sim | Não, se escolhida CC BY | Baixo | **Favorável:** registrar por escrito a escolha da CC BY 4.0 |
| **Meta/WRI Canopy Height Maps** | Dados [CC BY 4.0](https://registry.opendata.aws/dataforgood-fb-forests/); código [Apache 2.0](https://raw.githubusercontent.com/facebookresearch/HighResCanopyHeight/main/LICENSE) | Sim | Não | Baixo | **Favorável:** citar também a imagem Maxar |
| **MapBiomas** | [Rodapé do site](https://brasil.mapbiomas.org/): “Os dados do MapBiomas são de uso público, aberto e gratuito mediante referência.” e CC BY 4.0. O [FAQ, item 14](https://brasil.mapbiomas.org/faq/?tema=dados), traz o formato de citação. A página de termos respondeu 404; variações CC BY-SA podem existir em produtos específicos | Sim, se CC BY | Não, se CC BY | Baixo a médio | **Com condicionante:** guardar evidência da licença da coleção usada |
| **Querido Diário** | Código em [MIT](https://raw.githubusercontent.com/okfn-brasil/querido-diario/main/LICENSE.md). **Nenhuma licença de dados localizada** na documentação lida. Atos oficiais não são objeto de direito autoral: [Lei 9.610/1998](https://www.planalto.gov.br/ccivil_03/leis/l9610.htm), art. 8º, IV | Sem vedação localizada | Não localizado | **Alto (LGPD):** diários trazem nomes e CPFs | **Com condicionante:** quarentena e remoção de dado pessoal antes de indexar |
| **SUPESP** | **Não verificado:** [ce.gov.br/supesp](https://www.ce.gov.br/supesp/) respondeu HTTP 403 | Desconhecido | Desconhecido | Médio a alto | **Pendente:** só agregados anonimizados; pedir termo de reuso (minuta 03) |

### 2.1 Fontes novas da Sprint 4

Leitura em 30/12/2026, por IA, no [laudo da Sprint 4](../../reports/auditoria/LEGAL_S4.md). Todas as linhas seguem **propostas**. "Não confirmada" não é autorização. Arquivo por arquivo: [FONTES](../../data/sprint4/FONTES.md).

| Fonte | Licença ou termo encontrado | Situação | Parecer proposto |
|---|---|---|---|
| **TCE-CE (SIM, obras)** | A [página da API](https://api-dados-abertos.tce.ce.gov.br/sim/) não mostrou termo na leitura automática | Não confirmada | **Com condicionante:** recorte mínimo, com crédito |
| **SIMDA (SMS Fortaleza)** | [Página inicial](https://simda.sms.fortaleza.ce.gov.br/simda/index) sem termo | Não confirmada | **Com condicionante:** só totais, sem contagem de 1 a 9 |
| **DATASUS (SINAN e SIM)** | Site não respondeu | Não confirmada | **Com condicionante:** só totais, sem contagem de 1 a 9 |
| **Observatório de Riscos Climáticos** | Os [termos](https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/termos-de-uso) não trazem permissão de reuso | Não confirmada | **Com condicionante:** só agregados; não copiar a base |
| **SINISA (Ministério das Cidades)** | [Rodapé](https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/sinisa) em CC BY-ND 3.0 | Declarada no rodapé; alcance sobre as planilhas em dúvida | **Não publicar recorte.** Citar poucos números |
| **INEP e MDS** | Rodapé em CC BY-ND; [Decreto 8.777/2016](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2016/decreto/d8777.htm), art. 4º, em sentido aberto | Em dúvida | **Com condicionante:** crédito; decidir com advogado |
| **Funceme** | Termo não localizado | Não confirmada | **Com condicionante:** crédito |
| **OBPopRua/UFMG e CNMP** | Termo não localizado | Não confirmada | **Com condicionante:** crédito |
| **Semace, por jornais** | Termo não localizado; usamos só fatos | Não confirmada | **Com condicionante:** crédito à Semace e aos jornais |
| **Mapa Cultural do Ceará** | Termo não localizado | Não confirmada | **Não publicar a lista.** Horário conferido, com link |
| **Imprensa** | Trechos curtos; Lei 9.610/1998, art. 46, III, pede autor e origem | Citação | **Com condicionante:** nome do jornal e link |
| **OpenStreetMap, 9 coordenadas** | [ODbL 1.0](https://www.openstreetmap.org/copyright). A [diretriz](https://osmfoundation.org/wiki/Licence/Community_Guidelines/Substantial_-_Guideline) trata menos de 100 itens, em extração única, como não substancial | Lida | **Com condicionante:** crédito e link. Mais seguro: trocar a fonte |
| **Iowa Environmental Mesonet** | [Domínio público](https://mesonet.agron.iastate.edu/disclaimer.php) | Lida | **Favorável:** crédito |
| **Open-Meteo (ERA5)** | [CC BY 4.0](https://open-meteo.com/en/licence) | Lida | **Favorável:** crédito, link e aviso de alteração |

## 3. CKAN Fortaleza: distribuição real das licenças

Contagem sobre os 640 datasets retornados em 2026-12-29.

| `license_id` | Datasets | Tratamento proposto |
|---|---:|---|
| (vazio) | 279 | `restrito_licenca` até confirmação |
| cc-by | 81 | Liberável com atribuição |
| other-open | 74 | Ler o termo do dataset |
| cc-nc | 74 | Fora de qualquer produto comercial |
| cc-by-sa | 69 | Isolar; share-alike próprio |
| odc-odbl | 30 | Isolar com regras ODbL |
| gfdl | 10 | Isolar; inadequada para dados |
| uk-ogl | 9 | Conferir; licença do governo britânico, provável erro de cadastro |
| other-pd | 4 | Liberável após conferência |
| odc-pddl | 3 | Liberável |
| other-nc | 2 | Fora de produto comercial |
| notspecified | 2 | Igual a vazio |
| cc-zero | 2 | Liberável |
| other-closed | 1 | Não usar |
| **Total** | **640** | |

- **Por órgão:** Sefin tem 38 em CC BY e 1 NC; Ipplan tem 79 sem licença, 2 CC BY e 1 NC; Seuma tem 26 "other-open" e 2 sem licença; Urbfor tem 2 sem licença e 2 CC BY-SA.
- **Tensão normativa:** o [Decreto 15.358/2022](https://transparencia-cdn.sefin.fortaleza.ce.gov.br/LEGISLACAO/BIBLIOTECA%20NORMATIVA/TRANSPAR%C3%8ANCIA%20E%20INTEGRIDADE/DECRETOS/07%20-%20Decreto%20Municipal%20n%C2%B0%2015.358,%20de%2008%20de%20julho%20de%202022%20-%20Pol%C3%ADtica%20de%20Dados%20Abertos.pdf), art. 2º, III, define dado aberto como o que está sob licença “que permita sua livre utilização, consumo ou cruzamento, limitando-se a creditar a autoria ou a fonte”. Licenças NC, fechadas ou com share-alike não se encaixam bem nessa definição. É argumento para pedir correção, **não** autorização para ignorar a licença declarada.
- **Integridade:** há organizações com nome de teste no catálogo de produção (`pentest-org-2026`, `audit-org-1788124347`). A ingestão deve usar lista de organizações permitidas.

## 4. ODbL: efeito sobre o banco derivado e separação de camadas

### 4.1 O que o texto diz

| Situação | Regra ([ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)) | Consequência |
|---|---|---|
| Alterar o OSM ou extrair parte substancial para banco novo | §1 e §4.4(b): é Derivative Database | Se usado publicamente, só sob ODbL ou compatível (§4.4(a)) |
| OSM ao lado de bases independentes | §4.5(a): Collective Database | SEFIN e Ipplan mantêm a própria licença |
| Mapa, imagem ou texto gerado | §4.5(b) e §4.3: Produced Work | Exige aviso de origem; não abre as demais bases |
| Mapa gerado a partir de banco **derivado** | §4.4(c) e §4.6 | É preciso oferecer o banco derivado ou o arquivo de alterações |
| Acrescentar conteúdo incompatível ao derivado | §4.4(d): “You must not add Contents to Derivative Databases under Section 4.4 a that are incompatible with the rights granted under this License.” | Não inserir dado NC, fechado ou sem licença |
| Uso só interno | §4.5(c) | Sem share-alike enquanto não houver uso público |

A OSMF considera as bases independentes “so long as the data used for a particular data type is either all OSM or all non-OSM within the same regional cut” ([Collective Database Guideline](https://osmfoundation.org/wiki/Licence/Community_Guidelines/Collective_Database_Guideline_Guideline)). Completar uma lista própria com OSM e remover duplicatas fica fora dessa proteção, segundo o exemplo da própria página.

### 4.2 Efeito sobre SEFIN e Ipplan

- **Lado a lado, sem fusão:** coleção. Não há contágio.
- **Fundidos** (deduplicar, completar ou corrigir geometria com OSM): o resultado tende a ser derivado e teria de sair em ODbL. A CC BY da SEFIN veda impor termos adicionais que restrinjam o destinatário ([CC BY 4.0, §2(a)(5)(B)](https://creativecommons.org/licenses/by/4.0/legalcode.en)), e o termo do Ipplan não autoriza relicenciamento. **Recomendação: não fundir.**

### 4.3 Separação recomendada

| Esquema | Conteúdo | Publicação |
|---|---|---|
| `core_oficial` | SEFIN, Ipplan, IBGE e CKAN com licença permissiva conferida | Licença de cada fonte |
| `odbl_osm` | OSM e temas ODbL do Overture; datasets `odc-odbl` em tabelas próprias | ODbL 1.0, com dump ou arquivo de alterações |
| `permissivo_global` | Open Buildings (opção CC BY), CHM, MapBiomas, Overture Places | Atribuição por fonte |
| `restrito_licenca` | CKAN sem licença, NC, fechado, CC BY-SA, GFDL | Não sai em produto até liberação |
| `pii_quarentena` | Texto bruto de diários e similares | Nunca pública |

**Regras verificáveis:**

1. Toda tabela tem `source_id`, `license_id`, `share_alike` e `attribution_text`; colunas derivadas herdam a licença mais restritiva.
2. Um tipo de feição vem de **uma só** fonte por recorte. Se vias vêm da SEFIN, não se completam com OSM.
3. A ligação entre esquemas usa chave neutra (índice H3 ou código de bairro), calculada em separado para cada fonte.
4. Agregado H3 derivado do OSM fica em `odbl_osm`. A junção com indicador oficial ocorre na consulta, sem tabela consolidada.
5. O CI falha se uma tabela fora de `odbl_osm` tiver linhagem ODbL.
6. Exportação em massa por API ou MCP de conteúdo ODbL é tratada como distribuição do banco: leva aviso e licença.
7. Todo mapa com OSM ou tema ODbL do Overture exibe a atribuição na tela.

**Ponto em aberto:** se uma resposta que junta, linha a linha, colunas OSM e oficiais por H3 é coleção ou derivado. A diretriz da OSMF favorece coleção quando cada propriedade é toda OSM ou toda não OSM, mas a conclusão é inferência (seção 6).

## 5. Atribuição pronta e combinação

| Fonte | Texto de atribuição | Pode combinar com |
|---|---|---|
| Fortaleza em Mapas | “Fonte: Prefeitura Municipal de Fortaleza - Fortaleza em Mapas (Ipplan Fortaleza). Acesso via API de Dados Abertos.” | Permissivas; ODbL só lado a lado |
| CKAN | `Fonte: [ÓRGÃO], Portal de Dados Abertos de Fortaleza, dataset [NOME], licença [LICENÇA]. Disponível em: [URL]. Acesso em: [DATA].` (texto proposto) | Conforme a licença do dataset |
| IDE-SEFIN | `FORTALEZA. Secretaria das Finanças. IDE SEFIN: Infraestrutura de Dados Espaciais. Fortaleza, [2020]. Disponível em: https://ide.sefin.fortaleza.ce.gov.br. Acesso em: [DATA]. Licença CC BY 4.0: https://creativecommons.org/licenses/by/4.0/ [Indicar alterações.]` | Permissivas; ODbL só lado a lado |
| IBGE | `Fonte: IBGE, [PRODUTO], [ANO]. Acesso em: [DATA].` (texto proposto; termo não lido) | Permissivas, salvo termo do produto |
| OSM | `© OpenStreetMap contributors. Dados sob Open Database License (ODbL) 1.0: https://www.openstreetmap.org/copyright` | Lado a lado; fusão gera derivado |
| Overture (temas ODbL) | `© OpenStreetMap contributors. Available under the Open Database License. Overture Maps Foundation.` Acrescentar as demais origens listadas na página | Igual a OSM |
| Overture Places | `Overture Maps Foundation, tema Places (CDLA Permissive 2.0). [Origens listadas na página de atribuição.]` | Permissivas |
| Google Open Buildings | `Google Open Buildings, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). W. Sirko et al., Continental-scale building detection from high resolution satellite imagery, arXiv:2107.12283, 2021.` | Permissivas; ODbL só lado a lado |
| Meta/WRI CHM | `High Resolution Canopy Height Maps by WRI and Meta, acesso em [DATA] via https://registry.opendata.aws/dataforgood-fb-forests. Meta and World Resources Institute (WRI), 2024. Source imagery for CHM © 2016 Maxar. CC BY 4.0: https://creativecommons.org/licenses/by/4.0/` | Permissivas; ODbL só lado a lado |
| MapBiomas | `Projeto MapBiomas – Coleção [versão] da Série Anual de Mapas de Cobertura e Uso da Terra do Brasil, acessado em [data] através do link: [LINK]. CC BY 4.0: https://creativecommons.org/licenses/by/4.0/ Souza et al. (2020), doi:10.3390/rs12172735.` | Permissivas; ODbL só lado a lado |
| Querido Diário | `Diário Oficial do Município de Fortaleza, [DATA], via Querido Diário (Open Knowledge Brasil).` (texto proposto) | Só após remoção de dado pessoal |
| SUPESP | `Fonte: SUPESP/SSPDS-CE, [INDICADOR], [PERÍODO]. Acesso em: [DATA].` (texto proposto; termo não lido) | Só agregados |

Em CC BY 4.0, a atribuição inclui crédito, link para a licença e indicação de alterações (§3(a)).

## 6. Exige revisão de advogado(a) humano(a)

1. Alcance de “soluções civis, pesquisas e afins” para uso comercial do Fortaleza em Mapas.
2. Uso de dataset sem licença, à luz do Decreto 15.358/2022 (arts. 2º, III; 3º, IV; 14) e da Lei 9.610/1998 (arts. 7º, XIII e §2º; 8º; 87).
3. Qualificação da junção por H3 (coleção ou derivado) e das saídas MCP em massa.
4. Eficácia da ODbL no Brasil. A inferência deste documento é que não há aqui direito *sui generis* de base de dados como o europeu, mas a ODbL também opera como contrato.
5. Aplicação do Decreto 8.777/2016 ao IBGE e termos por produto.
6. Licença do produto MapBiomas efetivamente usado, se não for a coleção de cobertura e uso.
7. Limites da coleta direta no Diário Oficial, que bloqueia robôs ([parecer dos gates](PARECER_GATES_SPRINTS_1_2.md), questão C).

Questões legais fora do tema de licenças (parágrafo único do art. 620, "área verde" e Decreto Estadual 36.552/2025) estão na lista do [parecer](PARECER_SPRINT1.md).

## 7. Evidência (SHA-256 do arquivo baixado em 2026-12-29)

| Fonte | SHA-256 |
|---|---|
| Fortaleza em Mapas, página da API | `baa3a9551ceecdeec0556e8208dbdba8e1b25d0971a5537545c20a047a66bd08` |
| CKAN, package_search (640) | `e1dfc4f352c006dcc8b6e8c9a943dacabdc2fb1dd69243a31986b365d4ee34fa` |
| IDE-SEFIN, licenças | `ba8584128759ea5fccc8e1770b2a8149762038f839f7a7a821e9614741407ea9` |
| Decreto 15.358/2022 | `be63ea2c8eddd9065375740e19f82fa4e75356ab2e3938d35ca770ed7dbe6999` |
| Decreto 8.777/2016 | `980765d4a8ce3d0f338871d726f7c2aec63277b1b83f105d86ddcbe53b977ff3` |
| IBGE, termo BC250/2019 | `0417b463c8ad39d0f8654f852834a71e97c72ad0532733843a91eaa4eb922475` |
| ODbL 1.0 | `b8d8aebb21bf405f93f6e21bbf0d8f0a749844f9812ec58692f189add6402b47` |
| OSM, copyright | `ab13c9597cd580a748e1a0c565ffad3d2692a08a24600c758dbc6ef212bada95` |
| OSMF, Collective Database Guideline | `5d30929be20f7dbf3e7ca6a63b5473f5e82502741ca419cc4b801fd9e41b5658` |
| Overture, attribution | `8ad3f8931e3e14c48cb06b59b9763029a9555c07b9a7c382e9c6c9bb333e4722` |
| Google Open Buildings | `89ce6dddfe1e2ee377becaf8d1cfaa446809a0556a477fc7799a15bae120d175` |
| Meta/WRI CHM (AWS) | `67b5321a4d875482d1c06e483f401dcc446fc23d7b73e6fb194117d3c8537f5d` |
| MapBiomas, página inicial | `d11c73643e60a05fcd9864a6b0ba72b1623032e8bef9ddbe813b6d5a4aedc86c` |
| MapBiomas, FAQ | `cbb284697f6b0298a34e8799f2a9fbbbf182077bb96e4420ad199be190e0f2bd` |
| Querido Diário, LICENSE.md | `74c15c619117f990cb3716874e4d9d2becba0cf7ab4e1d96d3d9fc79e13022ad` |
| CC BY 4.0, legal code | `d86513515c844d8ce02f00930137a703da585ca5062f6386701dd9fc2a4bdf7e` |
| Lei 9.610/1998 | `34faa7c529bee8bd9fcb49baf886128708fcefa7321efcc5d47777d6959594ab` |

Páginas HTML mudam com frequência; o hash prova o que foi lido na data, não o conteúdo futuro.

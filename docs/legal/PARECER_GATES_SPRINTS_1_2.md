# Parecer preliminar para o Legal Gate: Sprints 1 e 2

> **Análise produzida por IA. Não substitui advogado(a) inscrito(a) na OAB e não aprova o Legal Gate.** As posições abaixo são propostas. Só uma pessoa habilitada pode transformá-las em decisão.
>
> Coleta: 2026-12-29. Texto entre aspas curvas (“ ”) é cópia literal da fonte. "Inferência" marca o que concluí sem texto expresso.

## Posições propostas

| | Questão | Posição preliminar |
|---|---|---|
| A | Registros individuais de ITBI e de oferta de terrenos | **VETADO** |
| A | Dados imobiliários agregados | **LIBERADO_COM_CONDICIONANTE** |
| B | Redistribuir ou usar em produto dataset do CKAN sem licença | **VETADO** até confirmação |
| B | Catalogar, ligar e analisar internamente esses datasets | **LIBERADO_COM_CONDICIONANTE** |
| C | Coletor automático no portal do Diário Oficial | **VETADO** enquanto houver bloqueio |
| C | Vias alternativas ao portal | **LIBERADO_COM_CONDICIONANTE** |
| D | Tratar 2020 com duas leituras de regional | **LIBERADO_COM_CONDICIONANTE** |
| E | Manter 121 bairros, com nota sobre o Novo Itaperi | **LIBERADO_COM_CONDICIONANTE** |
| F | Publicar os textos dos reports 002, 002b e 003 | **LIBERADO_COM_CONDICIONANTE** |
| F | Redistribuir arquivos brutos de terceiros | **VETADO** até confirmar os termos |

## Decisões que cabem a advogado(a) humano(a)

1. **Imóvel individualizado é dado pessoal** neste contexto? Qual o mínimo por grupo? (A)
2. **Dado público sem licença** pode ser reutilizado com base no Decreto 15.358/2022? (B)
3. **Coleta do Diário Oficial:** qual a base legal e que via usar? (C)
4. **Art. 15 da LC 278/2019:** a ressalva atinge o território ou só os órgãos? O Decreto 14.600/2020 a encerrou? (D)
5. **Novo Itaperi:** decreto legislativo pode criar e delimitar bairro? A LC 278/2019 o afastou? (E)
6. **Uso comercial e redistribuição** das camadas do Ipplan, do CKAN `other-open` e do IBGE. (F)

---

## A. ITBI e Observatório do Mercado Imobiliário (OMI)

**Objeto:** [report 002](../../reports/002-mapa-disponibilidade-fontes.md), [AUDIT_S1A, R3](../../reports/auditoria/AUDIT_S1A.md) e [AUDIT_S1A_R2](../../reports/auditoria/AUDIT_S1A_R2.md). Li só esquemas e páginas de metadados. Nenhum registro foi baixado.

**O que há em cada camada**

| Camada | Unidade | Campos sensíveis para identificação |
|---|---|---|
| `TRIBUTARIO:itbi_dados` | Transação individual | endereço, quadra, lote, andar, data, ponto, base de cálculo, `tipo_beneficio`, `valor_imposto_beneficio` |
| `OMI:ouv_preco_mercado_terreno` | Oferta de terreno individual | endereço, quadra, lote, coordenadas, data, preço |
| `OMI:mercado_condominios_apartamento` | Condomínio, com medianas e `qtd_dados` | nome e endereço do condomínio, ponto |
| `OMI:pgv_faces_quadra_valores` | Face de quadra | Nenhum ligado a pessoa |
| `TRIBUTARIO:itbi_arrecadado_bairros_2016` a `_2022` | **Bairro e ano, já agregado pela SEFIN** | Nenhum aparente |

**Normas**

- [LGPD](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm), art. 5º, I: dado pessoal é “informação relacionada a pessoa natural identificada ou identificável”. O art. 5º, X, inclui a coleta no conceito de tratamento.
- LGPD, arts. 6º, I e III, 7º, §§3º, 6º e 7º, e 12: finalidade, necessidade, dado de acesso público e anonimização.
- [Licença da IDE-SEFIN](https://ide.sefin.fortaleza.ce.gov.br/licencas), item 1.4: “A licença CC BY 4.0 não autoriza o tratamento de dados pessoais.”
- [CTN](https://www.planalto.gov.br/ccivil_03/leis/l5172compilado.htm), art. 198: veda à Fazenda divulgar a situação econômica do contribuinte. O §3º, IV, abre exceção para benefício tributário “cujo beneficiário seja pessoa jurídica”.

| A favor de baixar registros | Contra |
|---|---|
| A SEFIN publica sem autenticação, sob CC BY 4.0, e afirma que os dados “não contêm dados pessoais” | A mesma página responsabiliza quem cruzar bases e identificar pessoas |
| Não há nome nem CPF no esquema | Lote, andar, data e ponto individualizam o imóvel; o registro de imóveis ou um anúncio pode levar à pessoa |
| O acesso público e o interesse em transparência pesam a favor (LGPD, art. 7º, §3º) | O mesmo parágrafo exige considerar finalidade e boa-fé; a análise urbana não precisa do registro individual (art. 6º, III) |
| O art. 198 do CTN se dirige à Fazenda, não a quem reutiliza | Benefício tributário de pessoa física não está na exceção do §3º, IV. A publicação pode ser revista pela SEFIN |

**Posição**

- **VETADO:** baixar registros de `itbi_dados` e `ouv_preco_mercado_terreno`, mesmo "só para agregar". A coleta já é tratamento. Retirar `endereco` não resolve.
- **LIBERADO_COM_CONDICIONANTE**, nesta ordem de preferência:
  1. `itbi_arrecadado_bairros_*`, com crédito. É **arrecadação em regime de caixa**, não preço nem número de vendas.
  2. `pgv_faces_quadra_valores`, com o aviso de que é valor fiscal.
  3. `mercado_condominios_*`, só depois de conferir o esquema de cada camada. Sem publicar nome, endereço ou ponto; agregar por bairro.
  4. Tabela agregada nova pedida à SEFIN, para que a agregação ocorra na origem.

**Mínimo por grupo.** A LGPD **não fixa número**; o art. 12, §3º, permite à ANPD dispor sobre padrões. A proposta técnica abaixo é convenção de cautela, não regra legal:

- pelo menos **10 imóveis distintos** por célula publicada; abaixo disso, suprimir ou juntar;
- bairro como menor território e ano como menor período; mês só se cada célula cumprir o mínimo;
- nada de máximo, mínimo ou registro extremo; preferir mediana;
- suprimir também a célula que permita recalcular a oculta por subtração;
- não cruzar bairro com tipologia rara, benefício ou data exata.

O mínimo não pode ser verificado em `itbi_arrecadado_bairros_*` pelo que li: não confirmei se há contagem. Bairro com poucas vendas deve levar nota ou ficar fora.

**Decisão humana:** se o imóvel individualizado é dado pessoal aqui; qual o mínimo; se convém avisar a SEFIN sobre os campos de benefício. Nenhum contato foi feito.

## B. Datasets do CKAN sem licença preenchida

**Fatos:** 279 de 640 datasets ([API do CKAN](https://dados.fortaleza.ce.gov.br/api/3/action/package_search?rows=1000&fl=name,title,license_id,license_title,organization)). Maiores grupos: Ipplan 79, SDHDS 61, Ipem 31, AMC 20 e SMS 15. Dois dos 279 são de organizações de teste.

**Normas**

- [Decreto 15.358/2022](https://transparencia-cdn.sefin.fortaleza.ce.gov.br/LEGISLACAO/BIBLIOTECA%20NORMATIVA/TRANSPAR%C3%8ANCIA%20E%20INTEGRIDADE/DECRETOS/07%20-%20Decreto%20Municipal%20n%C2%B0%2015.358,%20de%2008%20de%20julho%20de%202022%20-%20Pol%C3%ADtica%20de%20Dados%20Abertos.pdf), arts. 2º, III, 3º, IV, 8º, VI, e 14.
- [Lei 9.610/1998](https://www.planalto.gov.br/ccivil_03/leis/l9610.htm), arts. 7º, XIII e §2º, 8º e 87: a proteção recai sobre a seleção e a forma da base, não sobre os dados em si.
- [LAI](https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm), art. 8º, §3º: publicação em formato aberto.

| Pode reutilizar | Não pode presumir |
|---|---|
| O decreto adota “permissão irrestrita de reuso das bases de dados publicadas em formato aberto” | O decreto também exige licença aberta, e o órgão que definiria o modelo é o Comitê Executivo. Nenhum ato foi localizado |
| Fatos e números não são protegidos por direito autoral | A estrutura original da base pode ser; o art. 87 reserva reprodução e distribuição |
| Campo vazio pode ser só falha de cadastro | O mesmo catálogo tem licenças NC e fechadas; o vazio pode esconder restrição |

**Posição**

- **VETADO** até confirmação: redistribuir o arquivo, incluir em produto comercial ou relicenciar.
- **LIBERADO_COM_CONDICIONANTE:** listar metadados, apontar o link oficial, analisar internamente e citar números pontuais com fonte e data. Condições: exclusão das organizações de teste, triagem de dado pessoal antes de abrir o arquivo (atenção a SDHDS e SMS) e guarda no esquema `restrito_licenca`.
- **Caminho de liberação:** pedido por LAI ao órgão, perguntando a licença de uma **lista fechada** de datasets prioritários. Não há minuta para isso ainda.

**Decisão humana:** se os arts. 2º, III, e 3º, IV, bastam como autorização geral. A mesma dúvida vale para os 74 datasets `other-open`, que não indicam o termo aplicável.

## C. Coletor do Diário Oficial do Município

**Fatos**

- `diariooficial.fortaleza.ce.gov.br` respondeu HTTP 200 com página de bloqueio: “Sua solicitação foi negada”.
- Um comentário de 07/01/2025, citado em [AUDIT_S1A](../../reports/auditoria/AUDIT_S1A.md), relata CAPTCHA. **A situação atual não foi verificada.**
- O Querido Diário retornou zero edições de Fortaleza na consulta que funcionou.

**Normas**

- Lei 9.610/1998, art. 8º, IV: atos oficiais não são objeto de direito autoral.
- LAI, art. 8º, §3º, III: sites oficiais devem possibilitar acesso automatizado por sistemas externos.
- LGPD, arts. 6º, 7º, §§3º, 6º e 7º: diário traz nomes, e dado de acesso público continua protegido.
- [NT 20/2026 da ANPD](https://www.gov.br/anpd/pt-br/acesso-a-informacao/participacao-social/outras-acoes/ts-04-2026-nota-tecnica-no-20-2026.pdf/@@display-file/file), item 5.2.4.9: a própria ANPD raspou notícias “em observância às políticas de acesso e utilização”. É exemplo de prática, não regra.

| A favor da coleta | Contra |
|---|---|
| O diário existe para dar publicidade, e a LAI aponta para acesso por máquina | O direito de acesso se cobra do órgão; não autoriza passar por cima da barreira |
| O texto não tem direito autoral | O obstáculo aqui é o bloqueio e a LGPD, não o direito autoral |
| Há interesse público claro | Coleta integral para busca ou IA é finalidade nova e exige justificativa própria |

**Posição**

- **VETADO:** qualquer coletor automático no portal enquanto houver bloqueio ou CAPTCHA. Também ficam vetados resolver CAPTCHA, trocar IP ou identificação, e usar terceiro para burlar a barreira.
- **LIBERADO_COM_CONDICIONANTE:**
  1. consulta manual, por pessoa, de ato específico;
  2. normas pelo SAPL e pelo Acervo Digital, que responderam às consultas, com cadência educada;
  3. pedido de acesso em lote ou de API ao órgão responsável, por LAI, com fundamento no art. 8º, §3º, III.
- **Condições para tratar o texto, por qualquer via:** quarentena, remoção de CPF, endereço e telefone, nenhuma busca por nome de cidadão, finalidade e base legal registradas, e relatório de impacto voluntário.

**Decisão humana:** base legal do tratamento (LGPD, art. 7º, IX, ou outra); texto do pedido; se um portal sem bloqueio no futuro muda a posição.

## D. Regionais em 2020 e o art. 15 da LC 278/2019

**Objeto:** [report 003](../../reports/003-raio-x-mudancas-territoriais.md) e [AUDIT_S2_R2](../../reports/auditoria/AUDIT_S2_R2.md).

**Textos lidos na imagem do PDF oficial**, [LC 278/2019](https://sapl.fortaleza.ce.leg.br/media/sapl/public/normajuridica/2019/12861/lc_278-2019.pdf), p. 14:

> “Parágrafo único. Até que seja expedido o Decreto do Chefe do Poder Executivo regulamentando a estrutura da Secretaria Municipal da Gestão Regional, os órgãos e unidades administrativas extintos na forma desta Lei Complementar continuarão funcionando mediante sua atual organização normativa e de fato.”
>
> “Art. 18. Esta Lei Complementar entra em vigor na data de sua publicação, ressalvada a condição suspensiva de eficácia prevista no respectivo art. 15, parágrafo único.”

O art. 92-E, incluído pela mesma lei, organiza o Município em 12 regiões administrativas. A [LC 295/2020](https://sapl.fortaleza.ce.leg.br/media/sapl/public/normajuridica/2020/13023/lc_295.pdf) ampliou o prazo de implantação de 12 para 18 meses.

**Ponto novo: a condição tem um gatilho específico**, o decreto que regulamenta a estrutura da SEGER. O [MDM](../data/MDM_TERRITORIAL.md) e o AUDIT_S2_R2 (seção 5.1) usam o parágrafo único como base do funcionamento das 7 regionais em 2020, sem data final. O MDM já avisa que não localizou o Decreto 14.600 original. Há indício de que a ressalva possa ter acabado antes:

- O [Decreto 14.899/2020](https://acervo.fortaleza.ce.gov.br/download-file/documentById?id=7ac98219-4da9-4fd3-80a5-512828607a80) altera o **Decreto 14.600, de 27/02/2020**, sobre a transição para o novo modelo, e dá nova redação ao seu art. 4º, que trata da “estrutura organizacional provisória” da SEGER.
- A [página 8 do DOM de 27/02/2020](https://servidor.sepog.fortaleza.ce.gov.br/images/pdf/decreto_ponto.pdf) traz o final de um decreto com competências de setores da SEGER, logo antes do Decreto 14.601. **Inferência:** é o Decreto 14.600. O início do ato, com o número, não está nesse arquivo.

| Questão | Leitura 1 | Leitura 2 |
|---|---|---|
| O que ficou suspenso? | **Só os órgãos.** O parágrafo fala em “órgãos e unidades administrativas extintos”, não em território. O Decreto 14.590, de 02/2020, já nomeou as 12 regiões | **Todo o modelo.** O *caput* fala em “alterações na gestão regional”, e o art. 18 ressalva a vigência da própria lei |
| Quando a ressalva terminou? | **Por volta de 27/02/2020**, com o Decreto 14.600 | **Depois**, porque a estrutura era provisória e a definitiva dependia de novo decreto |

**Posição: LIBERADO_COM_CONDICIONANTE.** Proponho a leitura 1 quanto ao território, por ser a mais próxima do texto. Usar assim:

| Leitura | Período | Desenho |
|---|---|---|
| Legal, território | Desde 27/12/2019 | 12 regiões |
| Operacional, órgãos | 2020 | 7 regionais; o fundamento após 27/02/2020 deve ser revisto |
| Operacional, órgãos | Desde 01/01/2021 | 12 secretarias; as 7 antigas seguiram em transição, sem data de fim localizada |

Condições:

1. Mostrar as duas leituras sempre que um dado de 2020 for agregado por regional, e registrar qual desenho a fonte usou.
2. Não escrever que o art. 15, parágrafo único, sustenta sozinho o ano inteiro de 2020. O fato operacional tem outros apoios: o Decreto 14.900/2020, que reestruturou as 7 antigas em 01/01/2021, e os indícios do AUDIT_S2_R2. O fundamento é que está incompleto.
3. Encaminhar o achado à frente da Sprint 2. Os arquivos dela não foram alterados.

**Decisão humana:** as duas perguntas da tabela, com o texto integral original do Decreto 14.600/2020 em mãos.

## E. Decreto Legislativo 903/2019 e o bairro Novo Itaperi

**Texto**, [DL 903/2019](https://sapl.fortaleza.ce.leg.br/media/sapl/public/normajuridica/2019/12843/dec_903-mesclado.pdf), art. 1º: “Fica oficialmente denominado de bairro Novo Itaperi área onde está inserido o Loteamento Expedicionários II, conhecido como Dendê do Itaperi, constituindo-se em um novo bairro de Fortaleza, na forma constante do croqui anexo.” O parágrafo único fixa os limites.

**Competência e forma em novembro de 2019**

- [Lei Orgânica](https://sapl.fortaleza.ce.leg.br/ta/44/text), art. 32, XVIII: cabe privativamente à Câmara “denominar bairros, praças, vias e logradouros públicos, bem como sua modificação”.
- [LC 270/2019](https://sapl.fortaleza.ce.leg.br/media/sapl/public/normajuridica/2019/12775/lc_270.2019.pdf), art. 521, redação original: a denominação oficial dos bairros “será dada através de decreto legislativo”. A [LC 109/2012, art. 2º](https://sapl.fortaleza.ce.leg.br/ta/2275/text), dizia o mesmo e só foi revogada em 2022.
- Lei Orgânica, art. 83, XXXVI: cabe ao Prefeito “estabelecer a divisão administrativa do Município, de acordo com a lei”.

| Criou bairro oficial | Não criou, ou perdeu efeito |
|---|---|
| O texto diz que se constitui “um novo bairro” e fixa limites | As normas autorizam **denominar**; não falam em criar ou delimitar |
| Órgão e tipo de ato eram os exigidos para denominar | Delimitar pode ser divisão administrativa, que depende de lei e do Prefeito |
| O SAPL não registra revogação; lei nova só revoga nos casos da [LINDB, art. 2º, §1º](https://www.planalto.gov.br/ccivil_03/decreto-lei/del4657compilado.htm) | A LC 278/2019, posterior, distribuiu os bairros nos territórios sem o Novo Itaperi. Pode haver incompatibilidade |
| Omissão em mapa não revoga norma | O mapa municipal, o IBGE 2022 e o croqui oficial de 2023 mantêm a área em outro bairro |

**Vigência:** o art. 2º prevê vigor na publicação, em 20/11/2019 segundo o SAPL. A consulta de normas relacionadas voltou vazia. **Formalmente, o ato parece vigente.** Seu efeito como bairro para fins administrativos é controvertido.

**Posição: LIBERADO_COM_CONDICIONANTE** para manter 121 bairros como base cartográfica e estatística.

- **Redação segura:** "A base oficial usada pela Prefeitura e pelo IBGE tem 121 bairros. O Decreto Legislativo 903/2019 também denomina e delimita o bairro Novo Itaperi, que não consta dessa base. Seu efeito está em análise jurídica."
- **Não escrever** que o Novo Itaperi "não existe", "foi revogado" ou "é o 122º bairro".
- Manter o ato em `ato_normativo`, sem criar polígono.

**Decisão humana:** alcance de "denominar" e efeito da LC 278/2019. Vale perguntar à Câmara e ao Ipplan por LAI.

## F. Publicação dos reports 002, 002b e 003 e das tabelas

**Normas e termos:** Lei 9.610/1998, arts. 7º, XIII e §2º, e 87; [CC BY 4.0, §3(a)](https://creativecommons.org/licenses/by/4.0/legalcode.en); termos por fonte na [matriz](MATRIZ_LICENCAS_ATRIBUICAO.md).

| Pode publicar já | Deve esperar |
|---|---|
| Texto e números com fonte são análise própria; dados em si não são protegidos | Arquivo bruto reproduz a base de terceiro, e parte dos termos não foi lida |
| O Ipplan permite uso em “soluções civis, pesquisas e afins”, com citação | O termo é ambíguo para uso comercial e não autoriza relicenciar |
| O [Decreto 8.777/2016](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2016/decreto/d8777.htm), art. 4º, favorece a livre utilização de dados federais | O termo geral do IBGE respondeu 403, e há produto com restrição (BC250/2019) |

**Posição por item**

| Item | Posição | Condição própria |
|---|---|---|
| Report 002 | LIBERADO_COM_CONDICIONANTE | Tratar o risco do ITBI sem detalhar como reidentificar; não chamar bloqueio de falha do órgão |
| Report 002b | LIBERADO_COM_CONDICIONANTE | Não chamar os 12 m²/hab de "piso legal" nem falar em "déficit legal" ([parecer](PARECER_SPRINT1.md), seção 1); datar os preços da Google |
| Report 003 | LIBERADO_COM_CONDICIONANTE | Citar o Decreto 14.600/2020 ao tratar da ressalva (questão D). Trocar "cria o bairro Novo Itaperi" pela redação da questão E |
| Tabelas derivadas em `data/sprint2/canonico/` | LIBERADO_COM_CONDICIONANTE | Uso cívico, com atribuição; **sem** declarar licença aberta própria até resposta do Ipplan |
| Tabelas de `data/sprint1/recalc/` | LIBERADO_COM_CONDICIONANTE | Citar tabela e período do IBGE; indicar recorte ou cálculo |
| Brutos do Ipplan, CKAN, Ipece e IBGE em `data/` | VETADO redistribuir até confirmar termos | Publicar link, data e SHA-256 no lugar |
| Trechos copiados das páginas de preço da Google | VETADO redistribuir até confirmar termos | Manter só os números, com link e data |

**Condições gerais**

1. Remover o rótulo de rascunho só após decisão humana nos dois portões.
2. Avisar que a licença MIT cobre o código, não os dados. O README já faz isso.
3. Repetir a triagem de dado pessoal no pacote final. Os laudos não encontraram dado de cidadão, mas eu não refiz essa checagem.
4. Escrever que as conclusões são do projeto e não têm endosso dos órgãos.

**Atribuição pronta**

> Report 002: `Fontes: Prefeitura Municipal de Fortaleza - Fortaleza em Mapas (Ipplan Fortaleza), acesso via API de Dados Abertos; Portal de Dados Abertos de Fortaleza; SEFIN, IDE-SEFIN (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/); IBGE; Querido Diário (Open Knowledge Brasil); INPE; INMET; SUPESP. Consultas em 29/12/2026. Análise própria, sem endosso dos órgãos.`
>
> Report 002b: `Fontes: IBGE, Censo Demográfico 2022, Estimativas de População, Malha Municipal 2022 e Áreas Urbanizadas 2022; páginas de preços da Google. Consultas em 29/12/2026. Cálculos próprios.`
>
> Report 003 e tabelas territoriais: `Fontes: Prefeitura Municipal de Fortaleza - Fortaleza em Mapas (Ipplan Fortaleza), acesso via API de Dados Abertos; Portal de Dados Abertos de Fortaleza (SEUMA), conjuntos bairros e reginais-antigas; Ipece; IBGE, Malha Municipal e Setores Censitários 2022 e Áreas Territoriais 2025; Câmara Municipal de Fortaleza (SAPL). Consultas em 29/12/2026. Dados adaptados: seleção, padronização de nomes e cálculo de áreas.`

O site do SAPL declara “Conteúdo e dados sob licença Creative Commons 4.0” com atribuição e compartilhamento pela mesma licença. O texto das normas é livre (Lei 9.610/1998, art. 8º, IV); a ressalva alcança cópia da base ou de conteúdo próprio do site.

**Decisão humana:** redistribuição e uso comercial das camadas do Ipplan; sentido de `other-open` nos conjuntos `bairros` e `reginais-antigas`; termos do IBGE e do Ipece.

---

## Limites desta análise

- **Não lidos:** texto integral original do Decreto 14.600/2020; termos gerais do IBGE, do Ipece e das páginas da Google; situação atual do CAPTCHA no Diário Oficial.
- **Lidos por imagem ou OCR:** LC 278/2019, LC 295/2020, DL 903/2019, LC 270/2019 e Decreto 14.899/2020.
- **Lei Orgânica:** texto consolidado do SAPL. O inciso XVIII não traz nota de alteração, mas não comparei com o texto de 2019.
- **Não pesquisado:** jurisprudência em nenhuma das seis questões.

## Evidência (SHA-256, 2026-12-29)

| Documento | SHA-256 |
|---|---|
| LC 278/2019 | `96219dfb5d174967582c784b5f4567ac6475047962488bc5563f0d00948a2dd2` |
| LC 295/2020 | `c22d21e48c6fc9dc728379ba6c141c23f2935cb1ee0e816190ec8607bafa1aab` |
| Decretos 14.899 e 14.900/2020 | `ea135c274fb8f38b5d355603b2a5c6694785224e1c3ecb3ec95b7b29bb4d7bea` |
| DOM de 27/02/2020, trecho | `ce3d291810cb3555353664278141791679bf5815f5979d875dc0ca42bd9acf91` |
| DL 903/2019 | `39ad3f9e2092bd165fe048cbb498c6ed8c5cad4bc1751993e650454ff9913656` |
| Normas relacionadas ao DL 903 (vazio) | `833dca2a8fb4e3d6bd2ff8766d5445b11b423545c14901c885b710007442d175` |
| Lei Orgânica, SAPL | `16d5cab68e3b5f95f3df189d857085f7d9aaf77c5660754b8a971b8914563f71` |
| LC 109/2012, SAPL | `40ee6491497e2d84deb317286d67628339ad141089daba9d8020bf728fb09305` |
| LC 270/2019 | `0a3379205800ab632cd9e049101c4fc6fe3abbb75aa90e3e28612e4bf7318dd0` |
| CTN | `f0f5e5a1453736aa4906e7c165255e9fb993fe58a21c19f358f27d6d448bf09d` |
| LGPD | `defb325f3ae0dfb81077653621fc5446e00e0a1b4f02d8aed575d3b75e1da1f9` |
| IDE-SEFIN, licenças | `ba8584128759ea5fccc8e1770b2a8149762038f839f7a7a821e9614741407ea9` |
| IDE-SEFIN, página do ITBI | `f916b53b22169dae51b1efae5fa8d30b0d54d62462209cdaa57c8053d68b73ae` |
| IDE-SEFIN, ITBI por bairro 2022 | `5479bda0107f299db0fe09432c19760bec7005e065bdb530adeef9ac3f4f3634` |
| CKAN, 640 datasets | `e1dfc4f352c006dcc8b6e8c9a943dacabdc2fb1dd69243a31986b365d4ee34fa` |
| CKAN, `bairros` | `60d5dfa3d6541aeb32e75c3e7010dcd79f407d7c2b04cd9d3e55b2920ef18f79` |
| CKAN, `reginais-antigas` | `bc8b8a71f14f77e709f31d43282914128f2986f36698939f1afaf98d78cb87c1` |
| NT 20/2026 da ANPD | `b38ee8e0152e1df0c0edc7f695b49f8a6f9ccc47cf209f0e01aa2f9f2916d8e2` |

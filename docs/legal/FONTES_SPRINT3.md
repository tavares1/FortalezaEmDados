# Fontes da Sprint 3: licença e atribuição

> **RASCUNHO. Isto não é parecer jurídico; nada recebe LIBERADO.** Feito por agente de IA, para revisão humana. Coleta: 29/12/2026.

**Como ler o status**

- **confirmado**: li o termo e ele permite reusar, com a condição escrita na tabela.
- **condicionado**: há permissão, mas falta cumprir ou esclarecer algo antes de publicar.
- **não encontrado**: não achei licença nas páginas que consegui ler. Não quer dizer que ela não exista. Até lá, uso só interno.

O nome entre colchetes é o identificador da página em [manifesto_coleta.json](../../data/sprint3/e_acao/manifesto_coleta.json), com endereço, data e SHA-256. A matriz geral do projeto é [MATRIZ_LICENCAS_ATRIBUICAO.md](MATRIZ_LICENCAS_ATRIBUICAO.md).

## 1. O que muda na prática

1. **Clima global está bem resolvido quando se baixa da origem:** ONI (NOAA), ERA5 do Copernicus e Landsat do USGS têm termo claro.
2. **As três fontes brasileiras mais usadas não estão:** InfoDengue, Funceme e INMET. Não encontrei licença de dados para nenhuma.
3. **Open-Meteo tem duas regras.** O dado é CC BY 4.0. A API gratuita é só para uso não comercial.
4. **O Observatório municipal mostra os dados, mas não achei permissão de reuso.** Citar números com a fonte é uma coisa; copiar a base é outra.
5. **O caminho do dado importa.** O ERA5 tem licença aberta no Copernicus, mas pela API gratuita da Open-Meteo só serve a uso não comercial. O Landsat tem termo claro no USGS e campo de licença `proprietary` no Planetary Computer.

## 2. Fontes principais

| Fonte | Status | Trecho lido | Link | Atribuição e condição |
|---|---|---|---|---|
| **InfoDengue** | não encontrado (há só pedido de citação) | “Como citar o Infodengue” [lic_infodengue_doc] | [informações](https://info.dengue.mat.br/informacoes/), [API](https://info.dengue.mat.br/services/api) | Citar Codeço et al., 2018, doi 10.1016/j.respe.2018.05.408. Perguntar a licença aos responsáveis |
| **DATASUS e OpenDataSUS** | não encontrado | Os sites não responderam (tempo esgotado) | [TabNet](https://datasus.saude.gov.br/informacoes-de-saude-tabnet/), [OpenDataSUS](https://opendatasus.saude.gov.br/dataset) | Só agregados. Tentar de novo. Não presumir que a licença do site abaixo vale para os dados |
| **Ministério da Saúde (textos do site)** | condicionado | “Todo o conteúdo deste site está publicado sob a licença Creative Commons Atribuição-SemDerivações 3.0 Não Adaptada” [lic_govbr_saude] | [gov.br/saude](https://www.gov.br/saude/pt-br) | Citar com crédito. "SemDerivações" não permite publicar versão modificada. **O próprio site se contradiz:** também traz “Todos os direitos reservados” [lic_govbr_saude] |
| **Funceme** | não encontrado | O site falhou por erro de certificado; não contornei | [funceme.br](https://www.funceme.br/) | Perguntar a licença e a forma de citar |
| **INMET** | não encontrado | A página de termo de uso deu erro 404; as outras duas não falam em licença | [dados históricos](https://portal.inmet.gov.br/dadoshistoricos) | Creditar o INMET; confirmar o termo antes de redistribuir |
| **NOAA: ONI e boletim do El Niño** | confirmado | “are in the public domain, unless specifically noted otherwise” [lic_nws_disc] | [aviso do NWS](https://www.weather.gov/disclaimer), [ONI, versão 6](https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/oni/v6/) | Creditar NOAA/CPC. Não sugerir apoio da NOAA nem dizer que o dado é nosso. Obra feita quase toda com material do NWS deve identificar esse material (17 U.S.C. § 403). A página antiga (ONI_v5) avisa que mudou de endereço e que o índice oficial agora é o RONI: “the Relative Oceanic Niño index (RONI) is used for official monitoring” [lic_noaa_oni] |
| **NOAA: GSOD** | condicionado | “Cite as: NOAA National Centers of Environmental Information. 1999. Global Surface Summary of the Day - GSOD. 1.0.” [lic_noaa_gsod] | [NCEI](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncdc:C00516) | Usar essa citação. A página traz citação e isenção de responsabilidade, não uma licença. Confirmar se há restrição para estações fora dos EUA |
| **Open-Meteo** | condicionado | “API data are offered under Attribution 4.0 International (CC BY 4.0)” [lic_openmeteo]; “You may only use the free API services for non-commercial purposes.” [lic_openmeteo_t] | [licença](https://open-meteo.com/en/licence), [termos](https://open-meteo.com/en/terms) | Crédito com link e aviso de alteração. Uso comercial exige plano pago. Limite diário: menos de 10 mil chamadas |
| **ERA5, baixado do Copernicus (CDS)** | confirmado | “"license":"CC-BY-4.0"” [lic_era5_stac] | [metadado oficial](https://cds.climate.copernicus.eu/api/catalogue/v1/collections/reanalysis-era5-single-levels), [página](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels), [texto da licença](https://spdx.org/licenses/CC-BY-4.0) | Creditar Copernicus Climate Change Service (C3S), doi 10.24381/cds.adbb2d47, e avisar se o dado foi modificado |
| **ERA5, via Open-Meteo** | condicionado | “You may only use the free API services for non-commercial purposes.” [lic_openmeteo_t] | [termos](https://open-meteo.com/en/terms) | Vale o crédito do Copernicus e também a regra da Open-Meteo: API gratuita só para uso não comercial |
| **Landsat, baixado do USGS** | confirmado | “There are no restrictions on Landsat data downloaded from the USGS; it can be used or redistributed as desired.” [lic_usgs_fr] | [USGS](https://www.usgs.gov/faqs/are-there-any-restrictions-use-or-redistribution-landsat-data) | Escrever “courtesy of the U.S. Geological Survey” [lic_usgs] |
| **Landsat, via Planetary Computer** | condicionado | “"license":"proprietary"” [lic_pc_l2] | [coleção](https://planetarycomputer.microsoft.com/api/stac/v1/collections/landsat-c2-l2), [termos](https://planetarycomputer.microsoft.com/terms) | O campo não traz explicação. A página de termos exige JavaScript e não foi lida. Mais seguro: citar o USGS e confirmar os termos do serviço |
| **Observatório de Riscos Climáticos (painel de calor, limpeza de canais)** | não encontrado | “a elucidação de direitos autorais e licenças” [orc_termos] é anunciada na abertura, mas não achei a concessão no texto | [termos](https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/termos-de-uso) | Citar números com fonte, data e hora. Não copiar a base até o Ipplan responder |
| **Protocolo de Calor e Saúde e relatório do UTCI** | não encontrado | Não achei licença nas publicações | [protocolo](https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/assets/docs/publications/V01_Publica%C3%A7%C3%A3o_Protocolo.pdf) | Citação curta com autoria da Prefeitura. Verificar se é ato oficial (Lei 9.610/1998, art. 8º, IV) |
| **PLAC 2020 (Prefeitura e ICLEI)** | condicionado | “Solicitações para reprodução, sem modificações e para fins não comerciais, devem ser enviadas” [for_plac_seuma] | [PDF](https://urbanismoemeioambiente.fortaleza.ce.gov.br/images/urbanismo-e-meio-ambiente/infocidade/mudancas-climaticas/plano_local_de_acao_climatica_de_fortaleza_2020.pdf) | Todos os direitos reservados. Só citação curta com fonte; reprodução depende de pedido |
| **Livro do protocolo de calor (SMS-Rio)** | condicionado | “Atribuição Não Comercial 4.0 Internacional” [rio_niteroi_livro] | [cópia](https://uploads.cidadedeniteroi.com/2024/10/Livro_PlanoContingenciaEnfrentamentoCalorExtremo_PDFDigital_20241024.pdf) | CC BY-NC 4.0: citar e não usar em produto comercial |
| **Guia de calor no trabalho (Hong Kong)** | condicionado | “may be freely reproduced except for advertising, endorsement or commercial purposes” [hk_labour] | [guia](https://www.labour.gov.hk/common/public/oh/Heat_Stress_GN_en.pdf) | Citar “Guidance Notes on Prevention of Heat Stroke at Work” [hk_labour], do Labour Department |
| **ESA WorldCover 2021** (S3-C) | confirmado | Campo `license` do catálogo STAC: `CC-BY-4.0` (manifesto_worldcover da S3-C) | [página do dado](https://esa-worldcover.org/en/data-access), [texto da licença](https://creativecommons.org/licenses/by/4.0/) | “© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium”. Pôr link da licença e dizer o que foi alterado |
| **Sentinel-2 L2A, via Planetary Computer** (S3-C) | condicionado | *Sentinel Data Legal Notice* lido: permite uso, adaptação e distribuição com crédito. O campo `license` do Planetary Computer é `proprietary` (manifesto_s2 da S3-C) | [coleção](https://planetarycomputer.microsoft.com/api/stac/v1/collections/sentinel-2-l2a), [termos do serviço](https://planetarycomputer.microsoft.com/terms) | “Contains modified Copernicus Sentinel data 2023-2026”. Termos do Planetary Computer não lidos: `PENDENTE_VERIFICACAO` |
| **Copernicus DEM GLO-30, via Planetary Computer** (S3-C) | condicionado | Licença GLO-30 lida em cópia da Sentinel Hub; anexo da ESA não lido. O campo `license` do Planetary Computer é `proprietary` (manifesto_dem da S3-C) | [coleção](https://planetarycomputer.microsoft.com/api/stac/v1/collections/cop-dem-glo-30), [termos do serviço](https://planetarycomputer.microsoft.com/terms) | “produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved”. `PENDENTE_VERIFICACAO` |
| **Malha Municipal 2022 (IBGE)** (S3-A e S3-C) | não encontrado | Não achei licença explícita. O `Leia_me.pdf` do IBGE avisa que os limites são aproximados (AUDIT_S3C, item 12) | [malhas do IBGE](https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_municipais/municipio_2022/) | Citar “IBGE, Malha Municipal 2022”. `PENDENTE_VERIFICACAO` |

## 3. Candidatos do portal de dados de Fortaleza (CKAN)

São os conjuntos indicados em [CONFERENCIA.md](../../data/sprint3/triagem/CONFERENCIA.md). A licença vem do cadastro do portal [ckan_defciv]. **Nenhum cadastro informa a versão da licença ou o link do texto.** Por isso o melhor status aqui é "condicionado".

| Conjunto | Status | Licença no cadastro | Link | Cuidado |
|---|---|---|---|---|
| **Ocorrências da Defesa Civil (COPDC)** | condicionado | cc-by | [ver](https://dados.fortaleza.ce.gov.br/dataset/ocorrencias-copdc) | Checar dado pessoal antes de abrir; usar só agregado |
| **Rede de Drenagem** | condicionado | gfdl | [ver](https://dados.fortaleza.ce.gov.br/dataset/rede-drenagem-fortaleza) | GFDL é feita para manuais; obriga a manter a mesma licença. Deixar em camada separada |
| **Rede de Abastecimento de Água** | condicionado | gfdl | [ver](https://dados.fortaleza.ce.gov.br/dataset/rede-abast-agua-fortaleza) | Igual ao anterior |
| **Valas e Drenos** | condicionado | cc-by | [ver](https://dados.fortaleza.ce.gov.br/dataset/meio-ambiente-valas-e-drenos) | Há dois cadastros com nome quase igual; escolher um |
| **Canais** | condicionado | cc-by | [ver](https://dados.fortaleza.ce.gov.br/dataset/meio-ambiente-canais) | Também há dois cadastros |
| **Parques e Praças Urbanizados** | condicionado | cc-by-sa | [ver](https://dados.fortaleza.ce.gov.br/dataset/parques_pracas_urbanizadas_fortaleza) | Obriga a manter a mesma licença |
| **CNES** | condicionado | cc-by-sa | [ver](https://dados.fortaleza.ce.gov.br/dataset/cnes_fortaleza) | Remover dado de profissional, se houver |
| **Equipes Saúde da Família** | condicionado | cc-by-sa | [ver](https://dados.fortaleza.ce.gov.br/dataset/equipe-saude-da-familia-fortaleza) | Não confundir com o conjunto da linha seguinte |
| **`equipe_saude_familia`** | não encontrado | vazio | [ver](https://dados.fortaleza.ce.gov.br/dataset/equipe_saude_familia) | Outro cadastro, com nome parecido. Uso só interno |
| **Informações cadastrais das UAPS** | não encontrado | vazio | [ver](https://dados.fortaleza.ce.gov.br/dataset/informacoes-cadastrais-uaps) | Uso só interno |
| **Praças de Fortaleza** | não encontrado | vazio | [ver](https://dados.fortaleza.ce.gov.br/dataset/pracas-e-areas-verdes-pracas-de-fortaleza) | Uso só interno |
| **Limpeza de Lagoas** | não encontrado | vazio | [ver](https://dados.fortaleza.ce.gov.br/dataset/limpeza-publica-limpeza-de-lagoas) | Uso só interno |

Li os cadastros, não abri os arquivos destes conjuntos.

## 4. Dúvidas para revisão jurídica humana

1. Um cadastro que diz só "cc-by", sem versão, basta para redistribuir?
2. Como tratar GFDL e CC BY-SA junto com CC BY e com dado sem licença no mesmo mapa?
3. O protocolo de calor é ato oficial, fora da proteção de direito autoral, ou obra técnica protegida?
4. Publicar números do painel municipal com fonte é citação permitida? E uma série histórica inteira?
5. O projeto pode ser visto como comercial? Se sim, a API gratuita da Open-Meteo não serve.
6. A licença "SemDerivações" do Ministério da Saúde impede adaptar as orientações em linguagem simples? E o que vale: essa licença ou o aviso de "Todos os direitos reservados" na mesma página? Enquanto não houver resposta, citar e apontar para o original.
7. Os arquivos brutos de imprensa têm nomes de pessoas, inclusive de uma criança. Eles ficam em `raw/`, fora do git. Por quanto tempo guardar?

Nenhum pedido foi enviado a órgão algum.

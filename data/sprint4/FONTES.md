# Fontes e créditos da Sprint 4

> **RASCUNHO.** A checagem das licenças foi feita por IA, em 30/12/2026, e não é parecer de advogado. Ver o [laudo](../../reports/auditoria/LEGAL_S4.md) e a [matriz de licenças](../../docs/legal/MATRIZ_LICENCAS_ATRIBUICAO.md).

## Créditos

> Fonte: Prefeitura Municipal de Fortaleza - Fortaleza em Mapas (Ipplan Fortaleza). Acesso via API de Dados Abertos.
>
> Nove coordenadas: © OpenStreetMap contributors, sob a Open Database License (ODbL) 1.0: https://www.openstreetmap.org/copyright e https://opendatacommons.org/licenses/odbl/1-0/
>
> Clima: contém informações modificadas do Copernicus Climate Change Service (ERA5), via Open-Meteo.com, CC BY 4.0: https://creativecommons.org/licenses/by/4.0/. Vento no aeroporto: Iowa Environmental Mesonet.
>
> Praias: boletins da Semace, publicados por Blog do Eliomar, O Estado CE e iBand CE. Usamos só os fatos.
>
> Cálculos próprios com dados de IBGE, INEP, MDS, OBPopRua/UFMG, CNMP, Ministério da Saúde (SINAN e SIM), SMS Fortaleza (SIMDA), TCE-CE (SIM), Funceme, Defesa Civil e Observatório de Riscos Climáticos de Fortaleza. Esses órgãos não revisaram nem apoiam este trabalho.
>
> A licença MIT vale só para o código. Os dados seguem as regras de cada fonte. Onde está "não confirmada", consulte o órgão antes de republicar.

## Arquivo por arquivo

"Não confirmada" quer dizer que não achamos, ou não conseguimos ler, a permissão de reuso.

| Arquivo | Fonte | Licença | Link |
| :--- | :--- | :--- | :--- |
| `agua/refugios*.csv` | Fortaleza em Mapas, sites oficiais e Mapa Cultural do Ceará | Fortaleza em Mapas: uso livre para "soluções civis, pesquisas e afins", com citação; uso comercial incerto. Demais: não confirmada | [API](https://mapas.fortaleza.ce.gov.br/dados-abertos/api), [Mapa Cultural](https://mapacultural.secult.ce.gov.br/) |
| `agua/refugios.csv`, 9 coordenadas (`coord_fonte`) | OpenStreetMap | ODbL 1.0 | [Licença](https://www.openstreetmap.org/copyright) |
| `agua/praias_*` | Semace, por Blog do Eliomar, O Estado CE e iBand CE | Não confirmada; só fatos | Coluna `url` |
| `agua/conferencia_cadastro.csv`, `agua/pontos_agua_cronologia.csv` | Sites oficiais, PNCP, O POVO, Diário do Nordeste e Portal IN | Não confirmada; só fatos | Coluna `url` |
| `calor/deslocamento_*`, `calor/domicilios_*` | IBGE, Censo 2022 | Página do IBGE não abriu; o Decreto 8.777/2016 declara os dados federais de livre utilização. Falta advogado | [Decreto 8.777](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2016/decreto/d8777.htm) |
| `calor/escolas_climatizacao_2024_2025.csv` | INEP, Censo Escolar | Rodapé do portal: CC BY-ND; alcance sobre os dados em dúvida | [INEP](https://www.gov.br/inep/pt-br) |
| `calor/teste_vento_sbfz_era5.csv` | Iowa Environmental Mesonet; ERA5 via Open-Meteo | Domínio público; CC BY 4.0 | [IEM](https://mesonet.agron.iastate.edu/disclaimer.php), [Open-Meteo](https://open-meteo.com/en/licence) |
| `chuva/ocorrencias_chuva_mensal.csv`, `picos_*`, `limpeza_*`, `situacao_*` | Defesa Civil e Observatório de Riscos Climáticos | Observatório: não confirmada. CSV da Defesa Civil: CC BY no catálogo | [Termos](https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/termos-de-uso), [catálogo](https://dados.fortaleza.ce.gov.br/dataset/ocorrencias-copdc) |
| `chuva/mapas_alagamento_abertos.csv` | Fortaleza em Mapas e Observatório | Como nas linhas acima | [API](https://mapas.fortaleza.ce.gov.br/dados-abertos/api) |
| `chuva/chuva_*.csv` | Funceme | Não confirmada | [Postos](https://cdn.funceme.br/calendario/postos/postos.zip) |
| `chuva/bueiro_renda_favela.csv` | IBGE, Censo 2022 | Como no IBGE acima | [Decreto 8.777](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2016/decreto/d8777.htm) |
| `chuva/resumo_analise.json`, parte do esgoto | Ministério das Cidades, SINISA 2023, com dados da Cagece | Rodapé: CC BY-ND 3.0. Só citamos números; a tabela não é publicada | [SINISA](https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/sinisa) |
| `dados/*` | Fortaleza em Mapas e IBGE | Como acima | [API](https://mapas.fortaleza.ce.gov.br/dados-abertos/api) |
| `gasto/obras.csv` | TCE-CE, cadastro de obras (SIM) | Não confirmada | [API](https://api-dados-abertos.tce.ce.gov.br/sim/) |
| `gasto/promessas.csv`, `gasto/acoes.csv` | Prefeitura, Banco Mundial, O POVO, Diário do Nordeste, GCMais e O Intrigante | Trechos curtos, com veículo e link | Colunas `veiculo_*` e `fonte_*` |
| `gasto/estudos.csv` | Três artigos científicos | Dois em CC BY 4.0; o de Montreal, domínio público, segundo o artigo | Coluna `fonte` |
| `saude/calendario*.csv`, `saude/diarreia_*`, `saude/leptospirose_quem_notifica.csv` | SMS Fortaleza, SIMDA; leptospirose: SINAN | Não confirmada | [SIMDA](https://simda.sms.fortaleza.ce.gov.br/simda/index) |
| `saude/leptospirose_*` (demais), `saude/calor_mortes_capitais.csv` | Ministério da Saúde, SINAN e SIM | Não confirmada | `ftp://ftp.datasus.gov.br/dissemin/publicos/` |
| `social/protocolo_niveis_acoes.csv` | Prefeitura, protocolo de calor | Não confirmada; pode ser ato oficial | [Manifesto](social/manifesto.json) |
| `social/painel_*`, `social/utci_*` | Observatório de Riscos Climáticos | Não confirmada | [Termos](https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/termos-de-uso) |
| `social/rede_*`, `social/rma_*` | MDS | Rodapé do portal: CC BY-ND; alcance sobre os dados em dúvida | [Manifesto](social/manifesto.json) |
| `social/cadunico_*`, `social/contagens_psr.csv` | OBPopRua/UFMG, CNMP e outras contagens | Não confirmada | [Manifesto](social/manifesto.json) |
| `*/fichas.json`, `*/manifesto.json`, `*/resumo*.json`, `*/resultados.json` | Textos e contas próprios | Seguem a fonte de cada número | – |

## O que não publicamos

- **Tabela de esgoto por capital:** a licença do portal não permite distribuir versão modificada.
- **Mortes por leptospirose, ano a ano:** quase todos os anos têm menos de 10.
- **Cadastros culturais que ficaram fora da lista:** licença não confirmada e possíveis espaços privados.
- **Contagens de saúde de 1 a 9:** aparecem como `<10`. "Oculto" marca o número que deixaria refazer a conta.

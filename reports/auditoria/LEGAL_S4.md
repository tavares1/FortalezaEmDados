# Checagem jurídica da Sprint 4

> Feita por IA (Claude Opus 5.6), que não participou da construção. **Não é parecer de advogado; nenhum fato vira `LIBERADO`.** Licenças lidas na origem em 30/12/2026.

## Veredito: `SO_COM_AJUSTES`

Pode sair como rascunho depois de tirar três arquivos, ocultar contagens de saúde menores que 10, pôr os créditos e trocar o rótulo do Ancuri.

## 1. Licenças

| Arquivos em `data/sprint4/` | O que li | Decisão |
| :--- | :--- | :--- |
| `gasto/obras.csv` | TCE-CE: **não confirmada**; a [página da API](https://api-dados-abertos.tce.ce.gov.br/sim/) não mostrou termo na leitura automática | Ajuste: crédito |
| `saude/*` | **Não confirmadas:** [SIMDA](https://simda.sms.fortaleza.ce.gov.br/simda/index) sem termo na página inicial; DATASUS não respondeu | Ajuste: seção 2 |
| `chuva/`: limpeza, picos, ocorrências, situação, mapas; `social/`: painel e UTCI | **Não confirmada:** os [termos do Observatório](https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/termos-de-uso) não trazem permissão de reuso | Ajuste: só agregados; não copiar a base |
| `chuva/esgoto_factiveis_capitais.csv` | [SINISA](https://www.gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/sinisa): o rodapé declara CC BY-ND 3.0, que [proíbe distribuir versão modificada](https://creativecommons.org/licenses/by-nd/3.0/deed.pt-br); o CSV recorta a base e acrescenta contas | **Não publica.** Citar os números no texto |
| `dados/*`, `agua/refugios*.csv` | [Fortaleza em Mapas](https://mapas.fortaleza.ce.gov.br/dados-abertos/api): uso livre para "soluções civis, pesquisas e afins", com citação obrigatória. Uso comercial incerto | Ajuste: citação exigida |
| `agua/refugios.csv`, 9 coordenadas | [OpenStreetMap](https://www.openstreetmap.org/copyright): ODbL. A [diretriz](https://osmfoundation.org/wiki/Licence/Community_Guidelines/Substantial_-_Guideline) trata menos de 100 itens, em extração única, como não substancial | Ajuste: crédito e link. Mais seguro: trocar a fonte das 9 |
| `agua/praias_*.csv` | Semace e jornais: **não confirmada**. São fatos; a [Lei 9.610](https://www.planalto.gov.br/ccivil_03/leis/l9610.htm), art. 7º, § 2º, não protege os dados em si | Ajuste: crédito aos jornais e à Semace |
| `agua/lugares_fora.csv` | Mapa Cultural: **não confirmada**. São 141 cadastros, alguns talvez privados, sem uso na história | **Não publica** |
| `agua/`: conferência e pontos de água; `gasto/`: promessas, ações e estudos | Fatos, com trechos curtos de notícia. O art. 46, III, exige autor e origem | Ajuste: nome do jornal, além do link |
| `social/protocolo_niveis_acoes.csv` | **Não confirmada**. Pode ser ato oficial (art. 8º, IV) | Publica, com crédito e página |
| `calor/*` do IBGE e do INEP; `social/*` do MDS; `chuva/bueiro_renda_favela.csv` | Página do IBGE: erro 403. Rodapés do INEP e do MDS: CC BY-ND. O [Decreto 8.777](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2016/decreto/d8777.htm), art. 4º, declara os dados federais de livre utilização | Ajuste: crédito |
| `social/`: contagens e CadÚnico via UFMG/CNMP; `chuva/chuva_*.csv` da Funceme | **Não confirmadas** | Ajuste: crédito |
| `calor/teste_vento_sbfz_era5.csv` | [IEM](https://mesonet.agron.iastate.edu/disclaimer.php): domínio público. [Open-Meteo](https://open-meteo.com/en/licence): CC BY 4.0 | Ajuste: crédito |
| Manifestos, fichas e resumos | Metadados e textos próprios | Publica, com os cortes |
| `site/marca/letras/` | [OFL 1.1](https://raw.githubusercontent.com/google/fonts/main/ofl/archivo/OFL.txt); a licença acompanha as letras | Publica |

**Decreto 15.200/2021:** não achei o texto. "Soluções civis" vem da página da API. Não cite o decreto.

## 2. Privacidade

- Não achei telefone particular, CPF, endereço de abrigo nem lugar de permanência.
- **Mortes por leptospirose:** `leptospirose_por_ano.csv` traz menos de 10 em 9 dos 10 anos.
- **Por subtração:** o total de mortes menos as mortes entre internados revela uma contagem menor que 10. Está em `leptospirose_capitais.csv`, `leptospirose_tempos.csv` e `resultados.json`. Retire as mortes entre internados e a letalidade delas, também de `saude.md` e das fichas.
- **Outras células:** oculte valores de 1 a 9 em `diarreia_gravidade.csv` e `diarreia_quem_notifica.csv`, sem deixar que o total os revele. Em `calendario_por_ano.csv`, 2015 e 2017 permitem deduzir contagens menores que 10.
- **Exploração:** `docs/sprints/sprint-4/exploracao/SAUDE.md` traz contagens menores que 10.
- São totais da cidade: o risco é baixo, e o corte é cautela.
- **Histórico do git:** a branch ainda não foi enviada. Os arquivos cortados continuam nos commits antigos: publique a partir de um commit limpo.

## 3. Reputação

Não achei acusação direta sem prova. Ajustes:

- **Ancuri:** notícia única e nenhuma medição. Troque "Onde a proteção funcionou" por **"Uma obra que chegou antes da chuva, segundo a imprensa"**, no report, na página e na ficha.
- **Buraco na Heráclito Graça** (`gasto.md`): acrescente "segundo O POVO".
- **Praia:** troque "A Semace associa a piora às chuvas" por "Notícias associam a piora às chuvas".
- **Protocolo:** mantenha junto "é o que está escrito, não o que foi feito".

## 4. Saúde e telefones

**Publica.** A página diz que não é orientação médica nos conselhos e no rodapé. Repita no capítulo 5. O 192 e os conselhos de calor conferem com o Ministério; o 190, com a [Prefeitura](https://seguranca.fortaleza.ce.gov.br/defesacivil/12-acione-a-defesa-civil.html). Falta profissional de saúde.

## 5. Arquivos a tirar

1. `data/sprint4/chuva/esgoto_factiveis_capitais.csv`
2. `data/sprint4/saude/leptospirose_por_ano.csv`
3. `data/sprint4/agua/lugares_fora.csv`

Ajuste os scripts, testes e fichas que os usam.

## 6. Créditos exatos

Na página, no fim do report 010, em `site/dados/LEIA-ME.txt` e em um novo `data/sprint4/FONTES.md`:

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

## 7. Para o advogado humano

1. Dado público sem licença pode ser redistribuído já agregado?
2. O CC BY-ND do rodapé alcança as planilhas do SINISA, do INEP e do MDS, ou prevalece o Decreto 8.777?
3. "Soluções civis" inclui uso comercial por terceiros?
4. Montar a série de praias a partir de jornais traz risco?
5. O protocolo de calor é ato oficial?
6. Que mínimo adotar para mortes em totais da cidade?

> **Nota da coordenação, 30/12/2026:** contagens de saúde de 1 a 9 foram ocultadas neste laudo depois da checagem jurídica. Nada mais mudou.

# Frente `calor` (Capítulo 1): quem não tem como fugir do calor?

> **RASCUNHO, corrigido depois da auditoria.** Falta nova conferência; não citar como dado final. **Consulta:** 29/12/2026. **Dados:** [`fichas.json`](../../data/sprint4/calor/fichas.json) e [`manifesto.json`](../../data/sprint4/calor/manifesto.json).

## As 5 fichas

A numeração pula a 02, que saiu depois da auditoria.

<!-- fichas:inicio (gerado por analisar.py) -->
| ID | Frase | Ressalva | Tipo e força | Base |
| :--- | :--- | :--- | :--- | :--- |
| **S4-CALOR-01** | No Censo Escolar de 2025, 68,3% das escolas municipais de Fortaleza tinham ao menos uma sala climatizada, mas só 25,5% das salas eram climatizadas. Segundo a imprensa, a prefeitura relatou avanço depois disso. | Retrato de 2025. Conta ar ou climatizador; ventilador não conta. | CALCULADO, forte | [CSV](../../data/sprint4/calor/escolas_climatizacao_2024_2025.csv) |
| **S4-CALOR-03** | Em Fortaleza, 36,0% de quem vai de ônibus ao trabalho leva mais de 1 hora só na ida. É a 5ª maior taxa entre as 27 capitais e 5,3 vezes a de quem vai de carro (6,7%). | Soma o tempo em cada meio e a pé; estimativa da amostra do Censo. | CALCULADO, forte | [CSV](../../data/sprint4/calor/deslocamento_onibus_capitais_2022.csv) |
| **S4-CALOR-04** | Em Fortaleza, 20,2% dos trabalhadores que vivem em domicílio com renda por pessoa de 1/4 a 1/2 salário mínimo levam mais de 1 hora só na ida ao trabalho. É 3,4 vezes a taxa de quem vive em domicílio com mais de 5 salários por pessoa (6,0%). Vão de ônibus 34,6% de quem tem ensino médio e 16,5% de quem tem superior. | É a faixa com maior taxa; até 1/4 de salário são 17,1%. Soma todos os meios. | CALCULADO, forte | [CSV](../../data/sprint4/calor/deslocamento_tempo_renda_2022.csv) |
| **S4-CALOR-05** | Em 2022, 19,8% dos moradores de Fortaleza viviam em casas com mais de 2 pessoas por dormitório, perto do Nordeste (20,0%) e acima do Brasil (18,0%); 5,4% viviam em casas com mais de 3. | É a média de moradores por dormitório da casa; não mede o calor no quarto. | CALCULADO, forte | [CSV](../../data/sprint4/calor/domicilios_calor_capitais_2022.csv) |
| **S4-CALOR-06** | Em 2022, 14,3% das pessoas de 60 anos ou mais de Fortaleza moravam sozinhas, menos que no Brasil (17,7%), mas são 52.396 pessoas. O protocolo municipal de calor põe idosos entre os prioritários, mas não cita os que moram sozinhos. | Morar sozinho não prova isolamento nem falta de apoio. | OBSERVADO, forte | [CSV](../../data/sprint4/calor/domicilios_calor_capitais_2022.csv) |
<!-- fichas:fim -->

## Números de apoio

- **Salas (01).** Em 2025, 218 das 319 escolas municipais tinham ao menos uma sala climatizada; 41 (12,9%) tinham todas. Eram climatizadas 1.444 das 5.663 salas em uso. Em 2024, eram 23,2% das salas. Segundo a imprensa, a prefeitura [prometeu climatizar por completo mais 71 escolas](https://diariodonordeste.verdesmares.com.br/ceara/com-71-escolas-com-ar-condicionado-ate-1-de-agosto-fortaleza-chegara-a-30-da-rede-climatizada-1.3672975) até agosto de 2025 e [relatou 35,5% das escolas climatizadas](https://diariodonordeste.verdesmares.com.br/ceara/rede-de-ensino-de-fortaleza-avanca-com-infraestrutura-e-cardapio-reformulado-1.3772549) em 2026. A base é outra: não compare.
- **Ônibus (03).** São 84.550 de 235.080 usuários. A taxa é de 30,6% no Brasil, 37,1% em Salvador e 31,6% no Recife. Passam de 30 minutos 77,2%.
- **Renda (04).** São 25.771 de 127.607 trabalhadores na faixa de 1/4 a 1/2 salário e 3.369 de 56.132 acima de 5 salários.
- **Dormitórios (05).** São 478.948 moradores em casas com mais de 2 pessoas por dormitório e 130.779 com mais de 3. Nesse segundo grupo, Fortaleza (5,4%) passa do Brasil (4,8%), do Nordeste (4,7%), do Recife (4,3%) e de Salvador (3,8%), e tem a 10ª maior taxa entre as 27 capitais.
- **Idosos (06).** Mulheres são 65,7%. A taxa é menor que a do Nordeste (16,4%), do Recife (17,2%) e de Salvador (20,9%): 20ª entre as 27 capitais. O [protocolo](https://observatorio.fortaleza.ce.gov.br/riscos-climaticos/assets/docs/publications/V01_Publica%C3%A7%C3%A3o_Protocolo.pdf) manda priorizar usuários de maior risco em visitas e ações domiciliares já previstas (páginas 54 e 55 do PDF).

## Vento: não sustenta, fora das fichas

A exploração indicou queda de 12% no vento de novembro e dezembro de 2026. O aeroporto não confirma: de 1º/11 a 22/12, a média foi de 20,94 km/h, só 1,8% abaixo da média de 2016 a 2025 (21,33 km/h) e acima de 2022 (18,41 km/h). No modelo ERA5, o recuo foi de 1,7% (de 20,69 para 20,34 km/h). Não verificamos a causa da diferença. Base: [CSV](../../data/sprint4/calor/teste_vento_sbfz_era5.csv).

## Como foi feito e verificado

- [`coletar.py`](../../scripts/sprint4/calor/coletar.py) baixou as tabelas do IBGE e o Censo Escolar. A correção não repetiu a coleta; os brutos conferem com o SHA-256 do manifesto.
- [`analisar.py`](../../scripts/sprint4/calor/analisar.py) gera os CSVs, as fichas e a tabela acima, com um só arredondamento.
- [`testar.py`](../../scripts/sprint4/calor/testar.py) refaz todas as células dos CSVs a partir dos brutos e confere todos os números das fichas e deste texto. Plantamos 16 erros em cópia externa, entre eles os 4 do auditor: todos foram pegos.

## O que os dados não permitem dizer

- Se o ar-condicionado da escola funciona, nem quantas salas têm aparelho hoje.
- Se quem passa mais de 1 hora no ônibus é pobre, nem se havia ar-condicionado.
- Qual a temperatura dentro de casa, nem se o idoso que mora só está isolado.

## O que contraria a frase central

- Fortaleza tem, em proporção, menos idosos sós que o Brasil e que 19 capitais.
- Em casas com mais de 2 pessoas por dormitório, a cidade fica um pouco abaixo do Nordeste.
- A rede estadual tinha 49,8% das salas climatizadas em 2025, quase o dobro da municipal.

**Não achamos um caso de proteção que funcionou na hora.** Em 2025, 491 das 492 escolas públicas ativas declararam fornecer água potável, mas o dado não mostra se havia água nos dias de calor.

## O que mudou depois da auditoria

- **Saiu** a ficha 02 (água): o dado não prova proteção em dia quente.
- **Números:** fichas e report agora batem: 12,9%, 5,3 vezes, 478.948 moradores e 3,8% em Salvador.
- **Frases:** a 01 fala só de 2025; a 03 dá a posição entre as capitais; a 04 compara ônibus com ônibus; a 05 mostra o Nordeste.
- **Protocolo:** a 06 diz o que o documento prevê, sem acusar.
- **Testes:** agora conferem as frases, este texto e todas as células dos CSVs.

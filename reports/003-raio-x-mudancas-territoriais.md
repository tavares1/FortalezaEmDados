# Report #003: Raio-X das mudanças territoriais de Fortaleza

> **RASCUNHO, aguardando Audit Gate e Legal Gate.** Não publicar nem citar como fato confirmado.
> **Dados coletados em:** 2026-12-29. **Base técnica:** [MDM_TERRITORIAL.md](../docs/data/MDM_TERRITORIAL.md)

## Em resumo

- Fortaleza passou de 7 regionais para 12 regiões administrativas, divididas em 39 territórios e 121 bairros.
- **Nenhuma das seis regionais numeradas passou inteira para uma única região nova.** Uma série por regional não atravessa a mudança sem ser refeita a partir dos bairros.
- **O nome engana:** só 62 dos 121 bairros ficaram com o mesmo número de regional.
- A mudança não tem uma data só. A lei é de dezembro de 2019; os novos órgãos começaram em janeiro de 2021.
- O plano mestre atribui a mudança ao Decreto 14.899/2020. Esse decreto implanta os órgãos, mas não define os limites.

## O que cada ato fez

| Ato | O que determina | Vigência |
| :--- | :--- | :--- |
| Decreto 14.498/2019 | Lista os 121 bairros e fixa a base cartográfica, com 39 subdistritos e 12 distritos nos anexos | Na publicação. Assinado em 18/09/2019; data de publicação **pendente** |
| LC 278/2019 | Organiza o município em 12 regiões administrativas e 39 territórios (Anexo III) e extingue as 7 regionais | 27/12/2019, com ressalva: os órgãos antigos seguem funcionando até decreto. O alcance da ressalva está **pendente no Legal Gate** |
| Decreto 14.590/2020 | Dá às regiões os nomes de Secretaria Executiva Regional 1 a 12 | 12/02/2020 |
| LC 295/2020 | Amplia de 12 para 18 meses o prazo de implantação | 21/12/2020 |
| Decreto 14.899/2020 | Implanta as 12 secretarias e extingue a direção superior das 7 antigas | 01/01/2021 |
| Decreto 14.900/2020 | Dá nova estrutura às 7 antigas, sem a direção superior | 01/01/2021 |
| LC 422/2025 | Muda o nome para Secretaria Regional; território não muda | 20/03/2025 |

As 7 regionais, portanto, não acabaram em 01/01/2021. O Decreto 14.899/2020 previa outro decreto para extingui-las de vez, que não localizamos. Links e hashes estão em [`ato_normativo.csv`](../data/sprint2/canonico/ato_normativo.csv).

## De onde veio cada região nova

Contagem de bairros, pela regional antiga informada no mapa oficial da Prefeitura:

| Região nova | Bairros | Origem |
| :--- | ---: | :--- |
| SER 1 | 10 | SER I |
| SER 2 | 11 | SER II |
| SER 3 | 13 | SER III (9), SER I (4) |
| SER 4 | 13 | SER IV |
| SER 5 | 5 | SER V (4), SER III (1) |
| SER 6 | 15 | SER VI |
| SER 7 | 11 | SER II (8), SER VI (3) |
| SER 8 | 9 | SER VI (4), SER IV (3), SER V (2) |
| SER 9 | 7 | SER VI |
| SER 10 | 11 | SER V |
| SER 11 | 13 | SER III (7), SER IV (3), SER V (3) |
| SER 12 | 3 | Centro (1), SER I (1), SER II (1) |

Seis regiões novas vêm de uma só regional antiga (SER 1, 2, 4, 6, 9 e 10). As outras seis misturam duas ou três.

No sentido inverso, a antiga SER VI foi a mais fragmentada em área. Seus 119,7 km² foram para a SER 6 (37%), SER 9 (25%), SER 7 (24%) e SER 8 (14%). Esses números vêm dos polígonos, em projeção UTM (EPSG:31984). A tabela acima conta bairros pelo atributo do mapa. Os dois métodos não são intercambiáveis.

## O que isso faz com séries históricas

**1. Comparar pelo número da regional dá resultado errado.** A SER I tinha 15 bairros e 24,5 km²; a SER 1 tem 10 bairros e 20,8 km². Na SER V, só 4 dos 20 bairros continuam na SER 5.

**2. Há duas numerações em uso.** A lei usa romanos, e eles não seguem o número da SER: a região I é a SER 12 e a região II é a SER 1. O IBGE publicou o Censo 2022 com os romanos, na coluna de subdistrito. Cruzar "Região administrativa I" com "SER I" ou "SER 1" associa lugares diferentes.

**3. O ano de 2020 é ambíguo.** A divisão nova já estava na lei, mas quem operava eram as 7 regionais. Em 01/06/2020, a leitura legal dá 12 regiões e a operacional dá 7. É preciso saber qual desenho cada fonte usou. A partir de 2021 pode ter havido convivência, porque o fim das antigas não foi localizado. O fundamento jurídico das 7 regionais depois de 27/02/2020 ainda está em revisão, porque o texto original do Decreto 14.600/2020 não foi localizado.

**4. Somar bairros não refaz exatamente as regionais antigas.** São sete bairros com 5% ou mais da área fora da regional informada no mapa oficial. Em seis, na área central, o polígono da regional do Centro avançava sobre eles. O sétimo, Conjunto Palmeiras, é outro caso: um corte entre a SER V e a SER VI.

| Bairro | Regional no mapa oficial | Parte da área em outra regional |
| :--- | :--- | :--- |
| Praia de Iracema | SER II | 55% no Centro |
| Moura Brasil | SER I | 51% no Centro |
| Conjunto Palmeiras | SER VI | 23% na SER V |
| José Bonifácio | SER IV | 23% no Centro |
| Farias Brito | SER I | 11% no Centro |
| Benfica | SER IV | 7% no Centro |
| Joaquim Távora | SER II | 7% no Centro |

O bairro Centro fica logo abaixo do corte: 4,85% da área (237.007 m²) estava na SER II.

São proporções de área, não de população. Servem de alerta, não de fator de conversão.

### Recomendação

Guardar os dados no bairro ou em unidade menor e agregar para as 12 regiões depois. Se a fonte só tiver o total por regional antiga, não converter: publicar as duas séries separadas, com a quebra indicada. Para os sete bairros acima, usar dados por ponto ou setor.

## Contradições encontradas

- **E o Novo Itaperi?** A base oficial usada pela Prefeitura e pelo IBGE tem 121 bairros. O Decreto Legislativo 903/2019 também denomina e delimita o bairro Novo Itaperi, que não consta dessa base. Seu efeito está em análise jurídica.
- **Dendê ou Rachel de Queiroz?** O nome mudou em 14/03/2023 (Decreto Legislativo 1.089/2023). O IBGE 2022 usa o antigo. O código é o mesmo.
- **Área do município.** O IBGE publica 312,353 km². O limite do Ipece, usado pela Prefeitura nos bairros, dá 312,441 km² pelo mesmo método de cálculo. A diferença é de 0,088 km² (0,03%).
- **Dados abertos da Prefeitura discordam entre si.** O arquivo de bairros do CKAN põe Sabiaguaba no Território 26; a lei diz 25. O registro se contradiz: indica a região VII, mas o Território 26 é da VIII. O arquivo das 7 regionais do CKAN soma 316,08 km², contra 312,21 km² no Fortaleza em Mapas. Isso sugere um limite municipal mais antigo, mas é inferência nossa.

## O que não sabemos

- A data em que o Decreto 14.498/2019 foi publicado. O site do Diário Oficial recusou o acesso automatizado e não insistimos.
- Quando e como as 7 regionais foram criadas e quando foram extintas de vez.
- Se a ressalva do art. 15 da LC 278/2019 adia só os órgãos ou também a divisão territorial. A questão está com o Legal Gate.
- Quanto os limites dos bairros mudaram em 2019. Sem a malha anterior, não dá para medir a quebra nas séries por bairro.
- Quanta população mudou de regional. Este rascunho mede bairros e área.

---
Fontes: Prefeitura Municipal de Fortaleza, Fortaleza em Mapas (Ipplan Fortaleza), Dados Abertos Fortaleza e Acervo Digital; Câmara Municipal de Fortaleza (SAPL); Ipece; IBGE (Censo 2022, Malha Municipal 2022, Áreas Territoriais 2025). URLs e SHA-256 no [manifesto](../data/sprint2/manifesto_fontes.json).

Consultas em 29/12/2026. Dados adaptados: seleção, padronização de nomes e cálculo de áreas. Análise própria, sem endosso dos órgãos.

# MDM Territorial de Fortaleza

> **Status:** PROVISÓRIO. Aguarda Audit Gate e Legal Gate das Sprints 1 e 2.
> **Coleta:** 2026-12-29. **Papel:** Engenharia de Dados e Geoprocessamento (constrói, não aprova).

## Como reconstruir

```sh
uv run scripts/sprint2/build_territorio.py            # usa os brutos já coletados; baixa o que faltar
uv run scripts/sprint2/build_territorio.py --refresh  # recoleta tudo nas fontes oficiais
uv run scripts/sprint2/test_territorio.py
```

O primeiro comando confere o SHA-256 dos brutos com o manifesto e para se algum diferir. A malha de setores do IBGE (35,7 MB) passa do limite de 5 MB: fica em cache fora do repositório (`S2_CACHE_DIR` ou pasta temporária) e só entra no manifesto.

## Modelo

Tudo em `data/sprint2/canonico/`. Cada tabela tem um CSV; as que têm geometria também têm um GeoParquet.

| Tabela | Linhas | Chave | Conteúdo |
| :--- | ---: | :--- | :--- |
| `dim_bairro` | 122 | `bairro_sk` | 121 bairros; o antigo Dendê tem duas versões |
| `dim_territorio` | 39 | `territorio_sk` | Territórios 01 a 39 |
| `dim_regional` | 43 | `regional_sk` | 7 regionais antigas (1 versão) e 12 regiões atuais (3 versões de nome) |
| `dim_setor_censitario` | 4.408 | `setor_id` | Malha do Censo 2022 |
| `dim_municipio_limite` | 2 | `limite_id` | Limite do IBGE e limite do Ipece, lado a lado |
| `rel_bairro_territorio_regional` | 121 | `bairro_id` | Hierarquia vigente, transcrita do texto da lei |
| `rel_bairro_regional_antiga` | várias por bairro | `bairro_id` + `regional_id` | Regional antiga segundo o atributo oficial e segundo o polígono |
| `correspondencia_regional_7_12` | 37 | `regional_antiga` + `regional_nova` | Área comum entre os dois desenhos (acima de 1.000 m²) |
| `bairro_alias` | variável | `bairro_id` + `nome_normalizado` | Grafias da lei, do mapa e do IBGE |
| `ato_normativo` | 9 | `normative_act_id` | O que cada ato determina, datas, URL, SHA-256 |

### Chaves

- **Bairro:** `bairro_id` é o código de 10 dígitos do IBGE (ex.: `2304400077`). Mapa municipal e IBGE usam o mesmo código para os 121. O nome não serve de chave.
- **Território:** `TA-01` a `TA-39`, número do Anexo III da LC 278/2019.
- **Região atual:** `RA-I` a `RA-XII`, numeração romana da lei. O número da SER fica em `dim_regional.ser_numero` e só existe a partir de 12/02/2020 (Decreto 14.590/2020). Na versão de 27/12/2019 ele é nulo, e a tabela de relação não o repete.
- **Regional antiga:** `SR-I` a `SR-VI` e `SR-CENTRO`.
- **Setor:** código de 15 dígitos do IBGE.
- `*_sk` identifica a versão: `bairro_id@v2`.

**Armadilha:** o numeral romano da região não é o número da SER. RA-I é a SER 12; RA-II é a SER 1. Só coincidem em VII, IX, X e XI. E a antiga SER I não é a SER 1 atual.

| Região | SER | Territórios | | Região | SER | Territórios |
| :--- | ---: | :--- | :--- | :--- | ---: | :--- |
| RA-I | 12 | 01 | | RA-VII | 7 | 22 a 25 |
| RA-II | 1 | 02 a 06 | | RA-VIII | 6 | 26 a 30 |
| RA-III | 2 | 07 a 10 | | RA-IX | 9 | 31 a 33 |
| RA-IV | 3 | 11 a 14 | | RA-X | 10 | 34 e 35 |
| RA-V | 4 | 15 a 18 | | RA-XI | 11 | 36 a 38 |
| RA-VI | 8 | 19 a 21 | | RA-XII | 5 | 39 |

## Versionamento (SCD Type 2)

- Intervalo semiaberto: a versão vale de `valid_from` (incluso) até `valid_to` (excluso). `valid_to` nulo é a versão corrente.
- Uma data só é preenchida quando o texto do ato e a data de publicação foram encontrados em fonte oficial.
- `opening_act_id` é o ato que abre a versão e `closing_act_id` é o que encerra. Cada um fica nulo quando não há ato ou ele não é conhecido.

| Data nula | Motivo |
| :--- | :--- |
| `valid_from` dos bairros (Decreto 14.498/2019) | Assinado em 18/09/2019 e vigente "na data de sua publicação". A cópia oficial não traz o cabeçalho do Diário, e o site do Diário Oficial recusou o acesso automatizado |
| `valid_from` das 7 regionais antigas | Ato de criação não pesquisado nesta sprint |
| `valid_from` e `valid_to` dos setores | São recorte estatístico do Censo 2022, sem ato normativo. Usar a coluna `edicao` |

Para bairros, trate `valid_from` nulo como "desde sempre" só por conveniência: os limites antes do decreto não estão modelados.

### Duas leituras: a lei e o órgão

A LC 278/2019 criou as 12 regiões em 27/12/2019, mas os órgãos só foram implantados em 01/01/2021. Em 2020 a lei e o funcionamento dão respostas diferentes, e `dim_regional` guarda as duas:

| Colunas | Respondem | Em 01/06/2020 |
| :--- | :--- | :--- |
| `valid_from`, `valid_to`, `vigencia_legal_status` | Qual divisão constava da lei? | 12 regiões |
| `operacao_de`, `operacao_ate`, `operacao_situacao`, `operacao_incerta_desde` | Qual órgão funcionava? | 7 regionais antigas |

**Leitura legal:**

```sql
-- leitura: legal
SELECT regional_id, ser_numero, nome_oficial, vigencia_legal_status
FROM 'data/sprint2/canonico/dim_regional.parquet'
WHERE coalesce(valid_from, '0000') <= '2020-06-01'
  AND coalesce(valid_to, '9999') > '2020-06-01';
```

**Leitura operacional.** É a indicada para registros administrativos de 2020, salvo indicação da fonte:

```sql
-- leitura: operacional
SELECT regional_id, ser_numero, nome_oficial,
       CASE WHEN operacao_incerta_desde <= '2020-06-01' THEN 'FIM_NAO_LOCALIZADO' ELSE 'DOCUMENTADA' END AS certeza
FROM 'data/sprint2/canonico/dim_regional.parquet'
WHERE operacao_situacao <> 'SEM_OPERACAO'
  AND coalesce(operacao_de, '0000') <= '2020-06-01'
  AND coalesce(operacao_ate, '9999') > '2020-06-01';
```

Para outra data, troque as ocorrências de `2020-06-01`. A suíte executa estas duas consultas a partir deste arquivo.

**A partir de 01/01/2021 a leitura operacional devolve 19 linhas:** as 12 SERs (`DOCUMENTADA`) e as 7 antigas (`FIM_NAO_LOCALIZADO`). Isso é intencional. O Decreto 14.899/2020 extinguiu só a direção e a gerência superior das 7 (art. 2º-B) e manteve suas demais atribuições na transição (art. 1º, II). O Decreto 14.900/2020, do mesmo dia, deu a elas nova estrutura. O decreto de extinção efetiva não foi localizado. Para usar só as 12, filtre `certeza = 'DOCUMENTADA'`.

Base para 2020: o art. 15, parágrafo único, da LC 278/2019 mantém os órgãos antigos funcionando "mediante sua atual organização normativa e de fato", e as 12 SERs só foram implantadas em 01/01/2021. A redação do art. 1º, II, citada acima entrou em vigor em 01/01/2021. O texto original do Decreto 14.600/2020, que regia a transição durante 2020, não foi localizado. Ele pode ter encerrado a ressalva do art. 15 em 27/02/2020; por isso, o fundamento das 7 regionais depois dessa data está em revisão jurídica (ver [parecer](../legal/PARECER_GATES_SPRINTS_1_2.md), questão D).

`operacao_de` nulo nas 7 antigas significa início não pesquisado. Na versão 1 das 12 regiões, `SEM_OPERACAO` indica que nenhum órgão funcionou com aquele nome.

Para ligar um bairro à regional que operava em 2020, use `rel_bairro_regional_antiga` com `atributo_oficial` verdadeiro. As datas das tabelas de relação são só as legais.

**PENDENTE_LEGAL_GATE.** O art. 18 da LC 278/2019 ressalva a "condição suspensiva de eficácia" do art. 15, parágrafo único. Não decidimos se ela atinge a divisão territorial ou só os órgãos. As datas legais que dependem disso seguem a publicação da lei por convenção e levam esse status em `vigencia_legal_status`. Se o parecer for pela suspensão, elas mudam.

## Regras de geometria

- Armazenamento em EPSG:4674; áreas (`area_m2`) calculadas em EPSG:31984.
- A API do Fortaleza em Mapas declara EPSG:4326 e o atributo `epsg_codif` informa origem em SIRGAS 2000. A conversão é nula na prática: as coordenadas não mudam.
- Geometria inválida passa por `make_valid`, com área antes e depois registradas. Houve um caso: SER VI antiga, sem mudança de área.
- As 7 regionais antigas não formam uma partição perfeita. Há um buraco de 0,000137 m² e uma sobreposição de 0,001433 m² entre SER III e SER V, ambos desprezíveis (tolerância do teste: 0,01 m²). Contra o limite Ipece, a divergência é de 17.747,70 m²: 7.634,85 m² fora dele e 10.112,85 m² descobertos.
- Em EPSG:31984 a área sai cerca de 0,07% menor que a oficial, por causa do fator de escala da projeção. O valor oficial do IBGE bate com o cálculo geodésico. Compare áreas sempre no mesmo método.

## Validação (resultado real)

| Conferência | Resultado |
| :--- | :--- |
| Contagens | 121 bairros, 39 territórios, 12 regiões, 7 antigas, 4.408 setores |
| Chaves | Todas únicas |
| Sobreposições e buracos | Nenhum em bairros, territórios, regiões atuais e setores, cada um contra o limite de sua própria fonte. As 7 antigas têm as falhas descritas acima |
| Relação do texto da lei contra o mapa municipal e o IBGE | 121 de 121 iguais nos dois |
| Territórios e regiões contra a união dos bairros | Diferença zero |
| Testes | 56 passaram, 4 falhas esperadas (`xfail`) |

**O que o 121 de 121 não prova.** O mapa municipal, a lei e os subdistritos do IBGE vêm da mesma cadeia institucional (Prefeitura/Iplanfor, com o IBGE adotando a divisão municipal). A igualdade mostra transcrição fiel, não confirmação por fontes independentes.

As quatro falhas esperadas são divergências das fontes, mantidas visíveis. Para cada uma, outro teste trava o conjunto exato de casos, e um caso novo quebra a suíte:

1. **Área.** Limites municipais diferentes: IBGE 312,353 km² e Ipece (usado pela malha de bairros) 312,441 km², ambos geodésicos. Em EPSG:31984, 312,124 e 312,213 km². A diferença real é de 0,088 km² nos dois métodos.
2. **Nomes.** O IBGE 2022 usa "Dendê" e "São João do Tauape"; o município usa "Rachel de Queiroz" e "Tauape".
3. **Regionais antigas.** Os polígonos cortam bairros atuais; 7 bairros têm 5% ou mais da área fora da regional informada no atributo. O bairro Centro fica logo abaixo do corte: 4,85% (237.007 m²) na SER II.
4. **CKAN.** O KMZ `bairros_2025` põe Sabiaguaba no Território 26. A LC 278/2019, o Decreto 14.590/2020 e o Fortaleza em Mapas dizem 25. O próprio registro do CKAN se contradiz: traz a região VII, mas o Território 26 é da VIII.

Também observado:

- Os dois arquivos oficiais das 7 regionais (CKAN e Fortaleza em Mapas) diferem: o do CKAN soma 316,08 km² e a maior diferença, na SER VI, é de 8,59 km². Usamos o do Fortaleza em Mapas, que acompanha o limite atual. Os 7 bairros cortados são os mesmos nos dois arquivos.
- A camada `POLIGONAIS` do KMZ `bairros_2025` soma 313,434 km² em EPSG:31984, 1,22 km² a mais que a malha usada aqui. Ela tem 1,554 km² fora do limite Ipece e deixa 0,333 km² dele sem cobertura.
- 192 setores têm menos de 99% da área dentro do bairro municipal correspondente, 33 têm menos de 95% e 1 tem menos de 50% (`230440005170051`: o IBGE o atribui a Parangaba, mas 55% da área cai em Maraponga na malha municipal). O vínculo setor-bairro é o do IBGE.
- O setor `230440005210261` vem sem `SITUACAO` na fonte. Foi mantido nulo.
- No mapa 17, as colunas `area_km2` e `area_ha` da fonte estão com valores incompatíveis com o nome. Não as usamos.

Detalhe completo em `data/sprint2/validacao/validacao.json`.

## Linhagem

Brutos em `data/sprint2/raw/`; URL, tamanho, SHA-256 e data em `data/sprint2/manifesto_fontes.json`. A API do Fortaleza em Mapas muda a hora e o `id` das feições a cada resposta, então o SHA-256 do arquivo também muda. `sha256_feicoes` cobre só geometria e atributos e serve para detectar mudança real. `coletado_em` só muda com `--refresh` ou quando o conteúdo baixado é outro.

| Fonte | Usada em |
| :--- | :--- |
| Fortaleza em Mapas 21, 110, 17, 15, 12 | bairros, territórios, SERs, regionais antigas, limite |
| Dados Abertos Fortaleza (`bairros`, `reginais-antigas`) | conferência cruzada |
| IBGE: setores 2022, malha municipal 2022, áreas 2025 | setores, limite, área oficial |
| LC 278/2019, Anexo III, e Decreto 14.590/2020 | relação bairro, território e SER (transcrição manual no script) |
| Decreto 14.498/2019, art. 2 | `referencia/bairros_decreto_14498_2019.csv`, usado só para conferir nomes |

Atribuição: Prefeitura Municipal de Fortaleza, Fortaleza em Mapas (Ipplan Fortaleza) e Dados Abertos Fortaleza; Ipece; IBGE. Licenças a confirmar no Legal Gate.

## Pendências

1. Data de publicação do Decreto 14.498/2019 no Diário Oficial.
2. Situação do bairro **Novo Itaperi** (Decreto Legislativo 903/2019). Está em `ato_normativo`, fora de `dim_bairro`.
3. Decreto que extinguiu de vez as 7 regionais e o ato que as criou.
4. Parecer do Legal Gate sobre o art. 15 da LC 278/2019.
5. Limites de bairro anteriores a 2019.

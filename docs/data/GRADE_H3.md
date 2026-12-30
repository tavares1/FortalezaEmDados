# Grade H3 de Fortaleza e exposição por hexágono

> **Status:** RASCUNHO. Aguarda Audit Gate e Legal Gate. **Coleta:** 29/12/2026. **Frente:** S3-A (constrói, não aprova). **Revisão:** rodada 1, depois do laudo [AUDIT_S3A](../../reports/auditoria/AUDIT_S3A.md).

> **Há duas tabelas de exposição. Só uma pode ser publicada.**
>
> - `exposicao_h3_r9`: **USO INTERNO. NÃO PUBLICAR**, nem por site, API, MCP ou commit. Serve para cálculo e para fechar totais. Mostra células com um só endereço.
> - `exposicao_h3_r9_publica`: a única candidata a publicação, depois dos gates.

**Chave de junção das frentes da Sprint 3: `h3_r9`**, texto com 15 caracteres (exemplo: `89801040963ffff`). Nunca converta para número.

## Arquivos

Tudo em `data/sprint3/a_grade/`.

| Arquivo | Linhas | Conteúdo |
| :--- | ---: | :--- |
| `exposicao_h3_r9.parquet` e `.csv` | 2.661 | **Interna, fora do git.** População e vulnerabilidade por hexágono, sem geometria. É a que as outras frentes unem |
| `exposicao_h3_r9_publica.parquet` e `.csv` | 2.661 | **Visão pública:** inteiros e células pequenas suprimidas |
| `grade_h3_r8`, `grade_h3_r9`, `grade_h3_r10` | 419, 2.661, 17.868 | Grade. O `.parquet` tem geometria (EPSG:4674); o `.csv` não |
| `rel_h3_bairro.parquet` | várias por hexágono | Todas as frações de bairro, território e SER em cada hexágono, nas 3 resoluções |
| `grade_resumo.json`, `piloto_ser7.json`, `validacao_cidade.json`, `erros_plantados.json` | | Contagens, piloto, validações e testes de erro |
| `manifesto_coleta.json` | | URL, data UTC, tamanho, SHA-256 e situação da licença de cada bruto |

A grade traz **todos os hexágonos que tocam o município**. Para usar só os de centro contido, filtre `centro_contido`. Totais de população só fecham com todos.

## Como refazer

```sh
uv run scripts/sprint3/a_grade/coletar.py          # baixa do IBGE; --refresh faz nova coleta sem apagar a anterior
uv run scripts/sprint3/a_grade/preparar.py         # confere SHA-256 e recorta Fortaleza
uv run scripts/sprint3/a_grade/grade.py            # para se as contagens diferirem do FACT-004
uv run scripts/sprint3/a_grade/estimar.py --piloto # SER 7
uv run scripts/sprint3/a_grade/estimar.py          # cidade; só roda com a piloto aprovada
uv run scripts/sprint3/a_grade/testar.py           # precisa da tabela interna: rode estimar.py antes
uv run scripts/sprint3/a_grade/plantar_erros.py    # erros em cópias fora do repositório
```

As contagens da área urbanizada dependem de um recorte local da Sprint 1 (`fortaleza_areas_urbanizadas_2022.geojson`, fora do git; gerado por `uv run scripts/sprint1/recalc_facts.py`). O SHA-256 esperado está em `dependencias`, no manifesto, e o `grade.py` o confere. Sem ele, a grade sai igual, mas essas contagens não são conferidas.

## Dicionário de `exposicao_h3_r9` (interna)

Origem: **G** geometria calculada; **O** contagem observada; **E** estimativa por rateio dasimétrico; **C** comparação, não usar como resultado.

| Coluna | Unidade | Origem | Significado |
| :--- | :--- | :---: | :--- |
| `h3_r9` | texto | G | Identificador do hexágono, resolução 9. Chave |
| `centro_contido` | sim/não | G | O centro do hexágono está dentro do município (malha IBGE 2022) |
| `area_m2` | m² | G | Área geodésica do hexágono inteiro (GRS80) |
| `area_municipio_m2` | m² | G | Área geodésica da parte dentro do município |
| `frac_municipio` | 0 a 1 | G | `area_municipio_m2` / `area_m2` |
| `bairro_id`, `bairro_nome` | texto | G | Bairro com maior área no hexágono (base da Sprint 2) |
| `bairro_id_frac` | 0 a 1 | G | Fração desse bairro na área do hexágono coberta por bairros |
| `bairro_id_n` | contagem | G | Quantos bairros tocam o hexágono (mais de 1 m²) |
| `territorio_id`, `territorio_id_frac`, `territorio_id_n` | | G | O mesmo para o território administrativo |
| `ser`, `ser_frac`, `ser_n` | número | G | O mesmo para a Secretaria Regional (1 a 12). Calculada por soma de áreas; pode diferir da SER do bairro predominante |
| `h3_pai` | texto | G | Hexágono da resolução 8 que o contém na hierarquia H3 |
| `enderecos_residenciais` | contagem | O | Endereços de domicílio particular do CNEFE 2022 com `NV_GEO_COORD` 1 a 3. Inclui vagos e de uso ocasional |
| `pop_dasimetrica` | pessoas | E | **População residente estimada, 1º/08/2022.** Coluna a usar |
| `pop_rateio_area` | pessoas | C | População do setor repartida pela área |
| `pop_rateio_bairro` | pessoas | C | População do bairro repartida pela área |
| `pop_sens_min`, `pop_sens_max` | pessoas | E | Menor e maior valor entre 5 versões do rateio: base, só `NV_GEO_COORD` = 1 e três com ruído de 20 m. **Não é intervalo de confiança** |
| `populacao_sem_endereco` | pessoas | E | Parte da população que veio do plano B (área), por falta de endereço no setor |
| `idosos_60`, `idosos_70`, `idosos_80` | pessoas | E | Moradores com 60, 70 e 80 anos ou mais |
| `criancas_0_4` | pessoas | E | Moradores de 0 a 4 anos |
| `domicilios_ocupados` | domicílios | E | Domicílios particulares ocupados, permanentes e improvisados (`V0007`; 860.747 no município) |
| `moradores_sem_arvore` | pessoas | E | Moradores de domicílios particulares permanentes ocupados em face de quadra sem árvore (`V05230`). Fora: categoria `SALTADO` do IBGE (`V05234`, 2.302 moradores), setores com sigilo e setores sem pesquisa. Soma 974.038, ou 47 a menos que o total municipal do `FACT-007`, por causa do sigilo |
| `domicilios_sem_agua_encanada_dentro` | domicílios | E | Domicílios particulares **permanentes** ocupados com água só até o terreno ou não encanada (`V00001` menos `V00199`) |
| `densidade_hab_km2` | hab./km² | E | `pop_dasimetrica` sobre `area_municipio_m2` |
| `amostra_pequena` | sim/não | E | Menos de 10 domicílios ocupados estimados. Nesses, percentuais e renda ficam vazios, mas podem ser refeitos pelas contagens: **não é proteção de privacidade** |
| `pct_idosos_60`, `pct_idosos_80`, `pct_criancas_0_4` | % | E | Parcela da população do hexágono |
| `renda_resp_media` | R$ de 2022 | E | Média das médias setoriais do rendimento nominal mensal do responsável. É do lugar, não da pessoa. Ver "Renda", abaixo |
| `pct_agua_encanada_dentro` | % | E | `V00199` sobre `V00001`, domicílios particulares permanentes ocupados |
| `pct_agua_rede_geral` | % | E | `V00111` sobre `V00001`: a rede geral é a forma principal de abastecimento |
| `pct_moradores_sem_arvore` | % | E | `V05230` sobre a soma de `V05230` a `V05233`, sem `SALTADO` |
| `cobertura_idosos_60`, `cobertura_idosos_80`, `cobertura_criancas_0_4`, `cobertura_renda`, `cobertura_arvore` | 0 a 1 | E | Parte da população do hexágono que mora em setores com o dado publicado, sem sigilo |

**Zero e vazio são diferentes.** População 0 quer dizer que não há endereço residencial ali. Percentual vazio quer dizer amostra pequena ou dado não publicado.

## Visão pública (`exposicao_h3_r9_publica`)

Mesma chave `h3_r9`. Mantém as colunas de lugar, os totais, cinco subgrupos com suas taxas, renda e densidade. Saem as colunas de comparação, sensibilidade e cobertura, `idosos_70` e `ser_frac`.

| Coluna nova | Significado |
| :--- | :--- |
| `publicacao` | `publicado` (2.092 hexágonos), `suprimido` (155) ou `sem_moradores` (414) |
| `idosos_60_marca`, `idosos_80_marca`, `criancas_0_4_marca`, `moradores_sem_arvore_marca`, `domicilios_sem_agua_encanada_dentro_marca` | Por que a contagem está vazia: `< 5` (pode ser zero), `resto < 5`, `suprimido` ou `suprimido por complemento` |

| Regra | Efeito |
| :--- | :--- |
| Hexágono com morador ou endereço, e menos de 10 domicílios estimados ou de 1 a 9 endereços | Some a linha toda: endereços, população, contagens, taxas, renda e densidade. São 141 |
| Subgrupo menor que 5 | Somem a contagem e a taxa que permitiria refazê-la |
| O outro lado menor que 5: domicílios **com** água dentro, moradores **com** árvore na quadra, domicílios dentro ou fora da rede geral | Some a taxa e, em água e árvore, também a contagem (`resto < 5`). São 5 hexágonos em árvore e 1 em água |
| Diferença entre 60+ e 80+ menor que 5 | Some a de 80+ |
| Supressão complementar | Se a soma do bairro, da SER ou do município revelasse a célula, outra do grupo some também. São 14 linhas a mais e 28 células de subgrupo |
| Contagens em inteiros; taxas com 1 casa; renda e densidade sem casas | Sem precisão falsa |

- **`ser` muda de regra aqui:** é a SER do bairro predominante; na tabela interna, é a de maior área. Com a regra interna, cruzar a soma do bairro com a da SER isolava células.
- **Não publique somas por hexágono pai (`h3_pai`, res 8).** Em 61 deles há uma só célula abaixo do corte, que sairia por subtração. Por isso não adotamos a sugestão do laudo de remeter a consulta ao pai.
- **Somas nos JSON.** Em `validacao_cidade.json`, somas de hexágonos saem arredondadas: pessoas em milhar; idosos e crianças em centena. Exatas, permitiam isolar uma célula oculta por subtração com esta tabela.
- **Não cite em texto público** o código de um hexágono suprimido junto com seus valores.
- Não publicamos somas por bairro ou SER desta tabela. Se forem publicadas, a proteção acima vale para as chaves `bairro_id` e `ser` **da visão pública**.
- **Limites da proteção.** Ela impede ler uma célula isolada, não a soma de duas ou mais células ocultas. E quem refizer todo o método a partir dos arquivos abertos do IBGE chega aos mesmos valores. A regra evita que nós entreguemos células pequenas prontas; não cria sigilo novo.

Nas tabelas `grade_h3_r*`, a chave muda para `h3_r8` ou `h3_r10`. Em `rel_h3_bairro`, a chave é `res` + `h3` + `bairro_id`, e `area_utm_m2` está em EPSG:31984.

## Método em uma frase

A população de cada setor vai para os hexágonos na proporção dos endereços residenciais que caem dentro do setor. As contagens de idosos, crianças, domicílios e entorno usam o mesmo peso.

### Escolhas

| Escolha | Motivo |
| :--- | :--- |
| `NV_GEO_COORD` 1 a 3, e não só 1 | O nível 2 reúne 124.398 domicílios, em geral apartamentos. Usar só o nível 1 tiraria peso dos prédios (muda 2,3% da população de hexágono). O nível 3 reúne 11.641 domicílios com coordenada estimada pelo IBGE; tirá-los mudaria só 0,2%, e mantê-los evita perder domicílios reais. O documento metodológico do CNEFE, com os critérios dos níveis 2 e 3, não foi consultado |
| Arquivo `Coordenadas_enderecos`, e não o CNEFE completo | Traz só espécie, ponto e nível. Não baixamos rua, número nem complemento |
| Sem pegadas de edificações | O endereço passou na piloto. Nenhum dado ODbL foi usado |
| Todos os residentes com o mesmo peso | Moradores de domicílio coletivo são cerca de 0,1% (2.419 publicados) e seguem os endereços particulares do setor |

### Sigilo do IBGE ("X")

- "X" nunca vira zero. O menor valor publicado nas variáveis de idade é 3; por isso **inferimos** que cada "X" isolado esconde 1 ou 2 pessoas. O IBGE não confirma isso no material lido, e a inferência **não vale** para os setores inteiramente ocultos.
- **26 setores inteiramente ocultos** (184 moradores, de 1 a 17 cada): cada um recebe sua população vezes a estrutura etária do município.
- **"X" isolados:** o que ainda falta para o total municipal (SIDRA 9514) é dividido por igual entre eles, sempre entre 1 e 2 pessoas. O teto de 80+ é o valor de 70+ do próprio setor.
- Com isso, 80+ ≤ 70+ ≤ 60+ e 60+ mais 0 a 4 ≤ população em todos os setores e hexágonos. O script para se isso falhar.

| Faixa | Faltavam | Nos 26 setores | "X" isolados | Valor em cada "X" isolado |
| :--- | ---: | ---: | ---: | ---: |
| 0 a 4 | 113 | 10,5 | 69 | 1,49 |
| 60 a 69 | 112 | 15,3 | 59 | 1,64 |
| 70+ | 180 | 12,4 | 107 | 1,57 |
| 80+ | 771 | 4,1 | 505 | 1,52 |

- **Sensibilidade:** em relação à primeira versão, que dividia tudo por igual, mudam de hexágono 33 pessoas de 80+ e 40 de 60+; a maior mudança em um hexágono é de 2,5. Tratar "X" como zero tiraria até 9,4 pessoas de 80+ de um hexágono.
- Não tentamos descobrir o valor real cruzando tabelas do IBGE.
- Renda, água e árvore não são imputadas: os setores ocultos saem do numerador e do denominador, e `cobertura_*` mostra o efeito em renda e árvore.
- 102 setores têm população zero e não aparecem nas tabelas temáticas.

### Renda

- `renda_resp_media` = soma de (`V06004` × `V06001`) / soma de `V06001`.
- **É uma aproximação.** `V06004` é a média só dos responsáveis **com** rendimento. `V06001` conta **todos** os responsáveis, com e sem rendimento, porque o IBGE não publica por setor quantos têm rendimento. Setores com mais responsáveis sem renda pesam mais do que deveriam.
- No município, a aproximação dá R$ 3.085,40; o publicado é R$ 3.084,07 (diferença de 0,04%). Isso não mede o desvio em cada hexágono.
- A **mediana** municipal (`V06006`) é de R$ 1.224,00, bem abaixo da média: poucos rendimentos altos puxam a média para cima. Medianas de setores não podem ser somadas nem ponderadas em hexágonos, por isso ela não vira coluna. Com setores ordenados pela mediana, 60+ vai de 11,3% na menor faixa a 20,7% na maior.

## Limites de uso

1. São estimativas para agosto de 2022, não contagens nem a situação de 2026.
2. Dentro de um setor, supõe-se que todos os domicílios têm o mesmo perfil. Idade e renda por hexágono herdam essa suposição.
3. Comparados setor a setor, os pontos e os domicílios do Censo divergem em 4,5% do total. É uma diferença líquida: trocas que se compensam dentro do setor não aparecem. Causas prováveis (inferência): ponto na borda do setor e endereços de nível 4 e 6, que ficaram fora.
4. Não compare hexágonos com poucas pessoas. Veja `amostra_pequena`, `pop_sens_min` e `pop_sens_max`.
5. Não há índice composto, de propósito. Os indicadores não devem ser somados sem método auditado.
6. Não use para listar "piores" lugares. Eles descrevem condições e ajudam a definir prioridade de cuidado.

## Atribuição

Fonte: IBGE, Censo Demográfico 2022 (Agregados por Setores Censitários, Rendimento do Responsável, Características Urbanísticas do Entorno), CNEFE 2022 (Coordenadas dos Endereços), Malha Municipal 2022 e Malha de Setores Censitários 2022. Acesso em 29/12/2026. Bairros: Prefeitura Municipal de Fortaleza, Fortaleza em Mapas (Ipplan Fortaleza). Grade: H3 (Uber, Apache 2.0). Cálculos: Fortaleza em Dados.

A página de termos do IBGE respondeu HTTP 403 e não foi lida. Licença em `PENDENTE_VERIFICACAO`.

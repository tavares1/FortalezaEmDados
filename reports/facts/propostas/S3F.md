# Propostas ao registro de fatos: Sprint 3-F

> **PROPOSTA**, aguardando Audit Gate e Legal Gate. Não altera `FACTS_LOG.md`. Método e achados: [S3F_NOTAS.md](S3F_NOTAS.md). Gerado por `uv run scripts/sprint3/f_cruzamento/refazer.py`.

Cálculo de 29/12/2026. Entre parênteses, o intervalo de 95%. **Superfície às 9h45 não é temperatura do ar, sensação térmica nem calor noturno.** Tudo aqui é associação entre lugares. A renda é do lugar, não da pessoa. Moradores em milhar; idosos e crianças em centena.

Todos os valores vêm de `resultados.json` (SHA-256 `1434c8544594a4d921835e38f5e29e7bed4250b6dfa15e1050682dc0e54ab08e`), fora do git até o Legal Gate. Entradas:

- S3-A, `exposicao_h3_r9.parquet`, interna: `0d0218f0cbf9555aab579136f749787d6e9f7e440988f1c00bb132d78bdefd1d`
- S3-C, `lst_h3_r9.parquet`, aprovada com ressalva na segunda auditoria: `c2a565cdec1e51cd393e00ad5b5a66ea1854cf4d114720d2ca133883041f124a`
- S3-C, `observacoes_h3_cena.parquet`: `fd22bb652580e23d6644a3f29cb1c510324970c6140c0832dd5f8365555ec0fc`

Fontes primárias de todas as linhas: IBGE, Censo 2022 e CNEFE 2022; USGS, Landsat 8/9 C2 L2, julho a dezembro, 2013 a 2026 (courtesy of the U.S. Geological Survey). Termos do IBGE e do Planetary Computer não lidos: `PENDENTE_VERIFICACAO`.

| ID | Fato | Valor | Status proposto | Observação |
| :--- | :--- | :--- | :---: | :--- |
| `NOVO-S3F-01` | CALCULADO. Cobertura do cruzamento entre população e superfície | 2.415 mil moradores (99,4%), em 2.479 hexágonos | `PENDENTE_VERIFICACAO` | Ficam de fora 13 mil moradores, 1,7 mil de 60+ e 0,9 mil de 0 a 4 anos, em 182 hexágonos com centro fora do município |
| `NOVO-S3F-02` | CALCULADO. Moradores onde a superfície fica 1 °C ou mais acima da mediana da cidade | 520 mil, sendo 84,9 mil de 60+ e 27,6 mil de 0 a 4 anos | `PENDENTE_VERIFICACAO` | Soma de duas faixas. Sorteando cenas, moradores: 374 mil a 520 mil na faixa de 1 a 1,5 °C e 68 mil a 111 mil na de 1,5 °C ou mais |
| `NOVO-S3F-03` | CALCULADO. Diferença de superfície na metade central dos moradores | Metade dos moradores está entre −0,13 e +0,95 °C da mediana da cidade | `PENDENTE_VERIFICACAO` | O intervalo típico de um hexágono tem 0,38 °C de largura |
| `NOVO-S3F-04` | CALCULADO. Superfície no quinto de moradores em lugares de maior renda, contra os demais | −0,68 °C (−0,95 a −0,26) | `PENDENTE_VERIFICACAO` | Comparação escolhida depois de ver os dados. Só 5 variantes mudam os dados; as demais mudam os blocos. O sinal se mantém nas 11 variantes. Menor contra maior renda: +0,44 °C (−0,03 a +0,80), inclui zero na conta principal; em 5 das 11 variantes, não |
| `NOVO-S3F-05` | CALCULADO. Superfície no quinto de moradores em lugares com mais árvore na quadra, contra os demais | −0,61 °C (−0,91 a −0,27) | `PENDENTE_VERIFICACAO` | Comparação escolhida depois de ver os dados. Com a renda no modelo, cada 10 pontos a mais sem árvore: +0,01 °C (−0,03 a +0,05), inclui zero |
| `NOVO-S3F-06` | CALCULADO. Superfície nos lugares de menor renda e sem árvore, contra o resto da cidade | −0,03 °C (−0,26 a +0,25) | `PENDENTE_VERIFICACAO` | Não vimos diferença clara; o intervalo inclui zero. Não confirma a hipótese da sprint. Pode ser efeito da medida (9h45, média do hexágono). Renda entre os 40% menores e metade ou mais sem árvore na quadra. Não quer dizer que ali se sinta menos calor |
| `NOVO-S3F-07` | CALCULADO. Pessoas de 60+ e de 0 a 4 anos em lugares de menor renda e sem árvore na quadra | 82 mil em 40,2 km² (50,3 mil de 60+ e 31,7 mil de 0 a 4) | `PENDENTE_VERIFICACAO` | Depende do corte: 28,9 mil no estrito e 143,9 mil no amplo. A condição é do lugar |
| `NOVO-S3F-08` | CALCULADO. As mesmas pessoas, só no quinto de superfície mais quente | 11,7 mil em 4,8 km² | `PENDENTE_VERIFICACAO` | Sorteando cenas: 10 mil a 14,2 mil. O filtro exclui 86% das pessoas do item 07; um quinto da cidade excluiria perto de 80% de qualquer grupo espalhado; entre os cortes, 72% a 94%. Não usar como lista de prioridade |
| `NOVO-S3F-09` | CALCULADO. Parte da superfície explicada por renda e árvore na quadra, em blocos não vistos | 2%; com idade, 16% | `PENDENTE_VERIFICACAO` | A superfície não repete a triagem, mas falta prova de que ajude a achar quem sente mais calor |

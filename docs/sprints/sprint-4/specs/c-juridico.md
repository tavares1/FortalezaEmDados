# Correções da checagem jurídica nos dados

- **Papel:** `.claude/agents/especialista-dados-mapas.md` e `docs/equipe/README.md`.
- **Leia:** `reports/auditoria/LEGAL_S4.md` inteiro e as frentes `saude`, `chuva`, `agua` e `gasto` em `scripts/sprint4/`, `data/sprint4/` e `reports/sprint4/`.
- **Pode editar:** essas quatro frentes, `docs/sprints/sprint-4/exploracao/SAUDE.md`, o novo `data/sprint4/FONTES.md` e `docs/legal/MATRIZ_LICENCAS_ATRIBUICAO.md`.
- **Não edite:** `reports/010-*`, `site/` (outros dois agentes estão lá), laudos, nem `raw/`. Não faça commit.

## Faça

1. **Tire os três arquivos** da seção 5 e faça os scripts deixarem de gerá-los na pasta pública. Se um teste precisar deles, grave em `raw/`, que fica fora do git.
2. **Saúde, contagens de 1 a 9:** oculte de forma direta e por subtração, em todos os CSVs, `resultados.json`, fichas, `saude.md`, `SAUDE.md` da exploração e nos textos dos scripts. Inclui mortes entre internados, a letalidade delas, `diarreia_gravidade.csv`, `diarreia_quem_notifica.csv`, `calendario_por_ano.csv` e `calor_mortes_capitais.csv`. Escreva `<10` e explique no report. Cheque também percentual com denominador publicado, que permite refazer a contagem. Zero pode ficar.
3. **Mortes por calor nas 14 capitais:** o total passa a "menos de 10 em 748.316 mortes" em ficha e texto. O zero de Fortaleza em 50.861 fica.
4. **Teste novo de privacidade** em `scripts/sprint4/saude/testar.py`: falha se aparecer contagem de 1 a 9, inclusive por diferença entre total e partes e entre tabelas. Plante 3 vazamentos em cópia e mostre que pega.
5. **Esgoto:** a base sai; a ficha e o texto podem citar os números com fonte.
6. **Reputação:** rótulo do Ancuri na ficha e `gasto.md`, "segundo O POVO" no caso da Heráclito Graça, "Notícias associam a piora às chuvas" em `agua.md`. Onde há trecho de notícia, ponha o nome do jornal.
7. **`data/sprint4/FONTES.md`:** os créditos da seção 6, com uma tabela curta de arquivo, fonte, situação da licença e link. Atualize a matriz de licenças com as fontes novas, sem chamar de confirmada a que não é.
8. Não cite o Decreto 15.200/2021 em lugar nenhum.

Rode os testes das quatro frentes, em partes de até 1 minuto. Se algum número de ficha usado no report 010 mudar, liste.

## worker_done

O que saiu, o que foi ocultado (sem repetir os valores), resultado real dos testes e dos plantados, fichas alteradas (ID e campo) e o que ficou sem solução.

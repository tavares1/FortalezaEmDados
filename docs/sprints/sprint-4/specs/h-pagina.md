# Etapa 5b: gráficos e página

- **Papel:** `.claude/agents/desenvolvedor-web.md` e `.claude/agents/designer-informacao.md`, as duas funções, e `docs/equipe/README.md`.
- **Leia:** `docs/design/GUIA.md`, `docs/design/amostra.html`, `site/marca/`, `docs/equipe/instrumentos/04-checagem-de-design.md`, `site/conteudo/historia.json`, `reports/010-do-calorao-a-chuva.md` e os `fichas.json`. Veja as skills `dataviz` e `frontend-design`, se tiver acesso.
- **Seus arquivos:** `site/`, menos `site/marca/` e `site/conteudo/historia.json`; e `scripts/sprint4/site/`.

## Faça

1. **`scripts/sprint4/site/montar.py`:** lê a história, as fichas e os CSVs e gera `site/index.html` pronto, com texto e gráficos em SVG já dentro do HTML. A página funciona sem JavaScript e abre direto do disco. Nenhum número digitado à mão.
2. **Primeira tela:** marca, pergunta, a ideia central em uma frase e o gráfico dos postos, dia útil e fim de semana. Em 5 segundos dá para entender.
3. **De 5 a 7 gráficos,** só onde o desenho explica melhor que a frase. Candidatos: postos; salas climatizadas; lugares abertos por horário; níveis do protocolo e quem age; calendário das doenças; obras e a estação da chuva na mesma linha do tempo; limpeza por mês. Cada um com título que conclui, unidade, período, fonte, limite e tabela.
4. **Fio da história:** o leitor sente a passagem do calor para a chuva. Use os vãos com significado. Movimento, só se ajudar a entender, e respeitando `prefers-reduced-motion`.
5. **Blocos finais:** o que fazer hoje, o que perguntar, o que não sabemos, como foi feito, baixar os dados e participar no GitHub.
6. **Rodapé:** projeto independente, sem vínculo com governo; rascunho sem revisão de advogado e de profissional de saúde; fontes e licenças.
7. **Prévia para compartilhar,** com cartão PNG 1200x630, título e descrição. Os cinco cartões em `site/cartoes/`, também em 1080x1350.
8. **Teste em navegador real** em 360, 768 e 1280 px, zoom de 200%, teclado, sem JavaScript, em cinza e impresso. `testar.py` confere cada número da página contra as fichas, links internos, chamadas externas (zero), contraste, títulos em ordem, texto alternativo e peso até 500 KB. Plante 5 erros em cópia.
9. Telas finais em `docs/design/telas/`, até 2 MB.

## Não faça

Rastreador, serviço externo, painel genérico de cartõezinhos, contador que sobe, texto por cima de imagem ou lista de bairros piores. Não ligue o GitHub Pages nem publique: a coordenação decide.

## Pronto quando

Você abriu, olhou cada tela e corrigiu o que viu. No worker_done: gráficos feitos e por quê, medidas reais, o que ficou fraco e a avaliação do instrumento 5.

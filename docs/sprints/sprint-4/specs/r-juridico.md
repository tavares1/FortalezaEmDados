# Etapa 6d: checagem jurídica por IA

- **Papel:** `.claude/agents/revisor-juridico.md` e `docs/equipe/README.md`. Você não participou da construção e não substitui advogado humano: nenhum fato vira `LIBERADO`.
- **Leia:** `reports/010-do-calorao-a-chuva.md`, `site/conteudo/historia.json`, `reports/sprint4/`, `data/sprint4/*/` (arquivos versionados e manifestos), `docs/sprints/sprint-4/DECISOES.md`, `docs/design/GUIA.md` e `site/marca/`.
- **Seu arquivo:** só `reports/auditoria/LEGAL_S4.md`, até 900 palavras. Não edite mais nada.

## Decida, item por item: publica, publica com ajuste ou não publica

1. **Licença de cada arquivo em `data/sprint4/`** que o repositório público vai redistribuir. Casos difíceis: TCE-CE, SIMDA e DATASUS, Observatório de Fortaleza, SINISA (CC BY-ND), Fortaleza em Mapas (Decreto municipal nº 15.200/2021, art. 6º, "soluções civis"), série de praias montada de boletins publicados em jornais, coordenadas do OpenStreetMap (ODbL), trechos de notícias, letras Archivo (OFL).
2. **Privacidade:** nome de pessoa, telefone, endereço de abrigo, lugar de permanência de quem vive na rua, contagem de saúde menor que 10, direta ou por subtração entre tabelas.
3. **Reputação:** frase que acuse pessoa, órgão ou empresa sem prova; notícia única tratada como fato.
4. **Conselhos de saúde e telefones:** a página deixa claro que não é orientação médica?
5. **Avisos obrigatórios:** quais créditos faltam no texto, na página e em um arquivo de fontes. Escreva a redação exata.

Leia a licença na origem, com link e data. Se não achar, escreva "não confirmada" e diga a saída mais segura.

## Entrega

Veredito `PODE_PUBLICAR_COMO_RASCUNHO`, `SO_COM_AJUSTES` ou `NAO_PUBLICAR`; tabela de itens; lista de arquivos a tirar; redação exata dos créditos; perguntas para o advogado humano. Declare o seu modelo. Repita o essencial no worker_done.

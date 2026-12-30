# Etapa 5a: a história

- **Papel:** `.claude/agents/editor-historia.md` e `docs/equipe/README.md`.
- **Leia:** `docs/sprints/sprint-4/DECISOES.md`, todos os `data/sprint4/*/fichas.json` e `reports/sprint4/*.md`, os laudos `AUDIT_S4_*` e `docs/equipe/instrumentos/03-nota-qualidade-coesao.md`. Do report 009, só o necessário para calor, noites quentes e El Niño.
- **Seus arquivos:** `reports/010-do-calorao-a-chuva.md` e `site/conteudo/historia.json`.

## A ideia central

A hipótese da coordenação é: **a proteção muitas vezes existe, mas não está aberta, perto ou pronta na hora em que a pessoa precisa.** Teste-a contra todas as fichas antes de escrever. Ajuste ou estreite, se precisar. O exemplo mais forte é o posto de saúde: perto em dia útil, longe no fim de semana.

## Faça

1. **Report 010:** de 1.400 a 1.900 palavras, em seis capítulos curtos. Comece por uma situação que o leitor reconhece, sem inventar personagem, e pelo achado central. Cada capítulo tem uma ideia, a prova, o que limita a prova na mesma frase ou na seguinte, e uma passagem para o próximo.
2. Inclua, no lugar certo e curto: **onde a proteção funcionou**, **o que muda a nossa ideia**, **o que você pode fazer hoje** (só orientação oficial), **o que perguntar e a quem** (até 6) e **o que não sabemos**.
3. **Escolha.** Use de 10 a 16 fichas. O resto fica nos anexos. Liste no fim, em uma linha, as que ficaram de fora e por quê.
4. Cada número leva o ID da ficha no texto do report, em forma de link para o anexo. Nenhum número fora das fichas, salvo do 009 com link.
5. **`historia.json`** para a página: `titulo`, `subtitulo`, `ideia_central`, `capitulos` (número, vão, título, abertura, parágrafos, ids das fichas, sugestão de gráfico, ressalva), `faca_hoje`, `pergunte`, `nao_sabemos`, `funcionou` e `como_foi_feito`. Texto da página: até 1.000 palavras, mais enxuto que o report. Números escritos como `{{ID.campo}}` quando vierem da ficha, para a página buscar no arquivo.
6. Cinco títulos de cartão para redes, com ficha, número e frase de até 90 letras.

## Cuidados

- Nada de dizer que El Niño, prefeitura ou renda causou algo sem prova. Pergunta a órgão é justa e sem acusação.
- "Segundo a imprensa" quando for. Ano do dado sempre que não for 2026.
- Fale com o leitor. Frases curtas. Sem jargão, sem sigla solta, sem susto, sem travessão.
- Não é orientação médica. O aviso do SAMU, 192, fica visível.
- Marque RASCUNHO: falta advogado e profissional de saúde.

## Pronto quando

Você se deu nota no instrumento 3 e passaria com 30 ou mais. No worker_done: a ideia central final, a frase de cada capítulo, o que cortou, onde a história é mais fraca e a avaliação do instrumento 5.

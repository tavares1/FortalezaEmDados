# Postos no fim de semana: usar todos os avisos de 2026

- **Papel:** `.claude/agents/especialista-dados-mapas.md` e `docs/equipe/README.md`.
- **Leia:** `scripts/sprint4/dados/`, `data/sprint4/dados/`, `reports/sprint4/dados.md`, `reports/auditoria/AUDIT_S4_dados.md` e `docs/sprints/sprint-4/HISTORIA_ANEXO.md`.
- **Pode editar:** a frente `dados` (scripts, dados e report). Não edite `reports/010-*`, `site/`, outras frentes nem laudos. Não faça commit.

## O problema

S4-DADOS-04 sustenta a abertura da história: de 10% a 15% dos moradores tinham posto anunciado como aberto a até 1 km, em três fins de semana. O editor encontrou avisos de outros: 1 e 2/8, 3 e 4/10, 28 e 29/11 de 2026. Escolher três quando há mais parece escolha a dedo, mesmo sem intenção.

## Faça

1. Procure **todos** os avisos de 2026, na Prefeitura e na imprensa, com regra escrita antes de calcular: o que entra, o que sai, por quê. Respeite o robots e o intervalo do site, com identificação genérica, sem contornar bloqueio.
2. Tabela de todos os fins de semana achados: data, quantos postos, se há nomes, se é só vacinação ou mutirão, link e se entrou na conta. Aviso sem nomes entra na contagem de postos, não na distância.
3. Refaça a distância para cada fim de semana com nomes. Mostre a faixa e o do meio. Não chame de média do ano: fim de semana sem aviso não é fim de semana sem posto.
4. **Se o número piorar ou melhorar, escreva o que der.** Se algum fim de semana derrubar a frase, diga primeiro.
5. Atualize a ficha S4-DADOS-04 (frase, valores, período, força, limite, links), o CSV, o report e os testes. Plante 3 erros em cópia.
6. O texto não pode deduzir quantas pessoas ficaram sem atendimento.

## worker_done

A tabela dos fins de semana, a faixa antiga e a nova, a frase nova da ficha, a redação exata que o report 010 deve usar, campos alterados e testes reais. Declare o seu modelo.

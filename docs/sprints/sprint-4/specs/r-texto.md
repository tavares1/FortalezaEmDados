# Etapa 6c: auditoria do texto da história

- **Papel:** `.claude/agents/auditor-dados.md` e `docs/equipe/README.md`. Você não participou da construção.
- **Leia:** `reports/010-do-calorao-a-chuva.md`, `site/conteudo/historia.json`, `data/sprint4/*/fichas.json`, `reports/sprint4/`, `docs/sprints/sprint-4/DECISOES.md` e, para S4-DADOS-05 e 06, `data/sprint4/dados/` e `scripts/sprint4/dados/`.
- **Seu arquivo:** só `reports/auditoria/AUDIT_S4_historia.md`, até 800 palavras. Não corrija nada. Rascunhos fora do repositório. O designer está mexendo em `site/`: não escreva lá.

## Faça

1. **Frase por frase com número, data, nome de órgão ou afirmação sobre a cidade:** bate com a ficha citada? Diz mais do que ela permite? Atenção a causa, período, denominador e "não achamos" virando "não existe".
2. **S4-DADOS-05 e S4-DADOS-06 nunca foram auditadas.** Refaça as contas por caminho próprio: 35 lugares cobertos, terça 15h, domingo 15h (2% a 6%), 20% se todos abrissem, 96% com praça a 1 km. Confira na fonte o horário de pelo menos 8 lugares, incluindo os incertos.
3. **Os links externos** do texto dizem o que o texto diz? Dê atenção especial aos conselhos de saúde e aos telefones 190 e 192: erro aqui pode ferir alguém, então é bloqueante.
4. **`historia.json` e report 010 dizem a mesma coisa?** Todo marcador `{{ID.campo}}` existe e, preenchido, dá o mesmo número do report?
5. **O que mudou por omissão?** Procure nas fichas deixadas de fora algo que enfraqueça a ideia central e que o leitor deveria saber.
6. **Não podem ter voltado:** "nenhuma obra termina antes da chuva", "leptospirose mata mais aqui", "nove dias seguidos no nível 4", "vento mais fraco", "alagamento vem primeiro", "95% notificados por hospital estadual", hepatite A por idade.

Respeite as regras de acesso da equipe: identificação genérica, sem contornar bloqueio, sem enviar formulário.

## Entrega

`APROVADO`, `APROVADO_COM_RESSALVA` ou `REPROVADO`. Tabela com frase, achado, gravidade e redação exata proposta. Declare o seu modelo e o que construiu a história (Claude). Repita no worker_done.

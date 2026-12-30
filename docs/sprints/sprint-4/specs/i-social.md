# Etapa 3, investigar: regras comuns

- **Leia antes:** sua ficha em `.claude/agents/`, `docs/equipe/README.md`, `docs/sprints/sprint-4/DECISOES.md`, `docs/equipe/instrumentos/02-ficha-de-evidencia.md` e a exploração do seu tema em `docs/sprints/sprint-4/exploracao/`. As de outros temas são boas pistas.
- **Seus arquivos**, com a sigla da sua frente: `scripts/sprint4/<sigla>/`, `data/sprint4/<sigla>/` e `reports/sprint4/<sigla>.md`. Nada mais.
- **Entregue até 7 fichas.** Uma delas mostra um caso em que a proteção funcionou na hora. Outra pode ser uma surpresa sua, se servir à história.
- **`data/sprint4/<sigla>/fichas.json`:** lista de objetos com `id`, `capitulo` (1 a 6), `frase`, `valor`, `unidade`, `periodo`, `lugar`, `tipo`, `forca`, `limite`, `fonte_nome`, `fonte_url`, `consulta`, `licenca`, `ressalva_curta` (até 90 letras) e `dados` (caminho do CSV do gráfico, se houver). A página lerá esse arquivo: o número tem de vir do cálculo, não ser digitado à mão.
- **`reports/sprint4/<sigla>.md`:** RASCUNHO, até 900 palavras. As fichas, como foi feito, o que não permitem dizer, e o que contraria a frase central.
- **CSV:** só agregados que podem ser publicados. O bruto vai em `raw/`, com `manifesto.json` fora dele.
- **Testes:** `testar.py` refaz os números por outro caminho, em até um minuto. Plante ao menos 4 erros em cópia fora do repositório e diga quantos foram pegos.
- **Confira na fonte primária** tudo o que a exploração tirou da imprensa. Se não der, a frase diz "segundo a imprensa".
- Se bater no limite de uso ou travar, deixe o parcial salvo e avise.
- **Ao terminar**, no worker_done: as fichas em uma linha cada, testes reais, o que mudou em relação à exploração, dúvidas jurídicas e a avaliação do instrumento 5 em três linhas.

---

# Frente `social`, capítulo 3: quando a ajuda é acionada, e para quem?

Agente: `especialista-protecao-social`.

1. **O protocolo de calor, nível por nível.** Leia o PDF municipal inteiro. Quem age em cada nível, e para quem? Cite a página. Confira com cuidado a exploração: a assistência social, a água e as tendas entram mesmo só no nível 5? A versão é a vigente?
2. **Quantos dias de 2026 cada nível ocorreu?** Use os dados que a frente B da Sprint 3 já reuniu em `data/sprint3/b_clima/` e o report 005. Aplique as duas leituras possíveis da regra do nível 4. Se o nível 5 nunca ocorreu, é achado; se ocorreu, também.
3. **Centros POP.** Dias, horas, banho, acesso para pessoa com deficiência e atendimentos. Confira a pergunta exata do Censo SUAS. Existe outro serviço à noite e no fim de semana, como pousada social, abordagem de rua ou Higiene Cidadã? Sem isso, não diga que não há atendimento.
4. **Quantas pessoas vivem na rua?** Mostre por que as contas oficiais diferem, com fonte primária. Se não achar, deixe só o que for primário.
5. **Trabalho ao sol.** Quantos, em que setores, e quantos sem carteira ou por conta própria. Diga que o setor não é igual a trabalhar ao sol.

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

# Frente `gasto`, capítulo 6: o que fica pronto antes da chuva?

Agente: `especialista-politicas-gasto`.

1. **Linha do tempo das obras com drenagem.** Refaça a lista, com regra clara de inclusão, valor, bairro citado, início e fim previsto. Procure o contrário: obras de drenagem já concluídas em 2024, 2025 e 2026, inclusive fora da Seinf e do cadastro. Trecho entregue conta. Se houver, a frase muda.
2. **Promessas.** Tabela de até 8, cada uma com texto original, prazo e situação hoje: cumprida, em andamento, vencida ou sem informação. "Vencida" exige documento do prazo. Tente achar o texto oficial do Decreto 16.752 por busca comum, sem automatizar o Diário Oficial.
3. **Dinheiro.** Só o que for comparável entre anos. Se a mudança de nome das ações impedir, diga em uma frase e não faça gráfico.
4. **O que já deu certo.** Até 3 medidas testadas em outros lugares, com tamanho do efeito e tipo de estudo. Ao menos uma simples e barata. Confira no estudo, não só no resumo.
5. **O que dá para fazer até fevereiro?** Até 5 ações, cada uma ligada a uma lacuna medida por esta sprint, com quem poderia fazer.

Nada de nome de pessoa, empresa ou acusação.

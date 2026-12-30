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

# Frente `saude`, capítulo 5: que doença vem com a água, e quando?

Agente: `especialista-saude-doencas`.

1. **Calendário.** Uma tabela única, mês a mês, para leptospirose, diarreia, dengue, chikungunya e escorpião, medida do mesmo jeito: parte dos casos do ano em cada mês, com vários anos e a variação entre eles. É o gráfico principal do capítulo. Retire anos incompletos.
2. **Leptospirose.** Refaça a letalidade por outro caminho e com intervalo. Compare com outras capitais, e não só com o Brasil, e só entre internados. Teste se poucos anos mandam no resultado. Confira os códigos de exposição no dicionário. A frase final não pode culpar o atendimento.
3. **Quanto tempo até procurar ajuda ou ser notificado?** Mediana e faixa, com o que cada data significa.
4. **O calor que o registro não vê.** Refaça a contagem dos códigos T67 e X30 e compare com outra capital ou com o Brasil no mesmo período. Zero aqui é diferente do resto?
5. **Hepatite A e respiratórias:** só se houver algo sólido. Senão, diga em uma linha.
6. **Prevenção:** até 6 recados, todos de fonte oficial, com endereço. Sem conselho próprio.

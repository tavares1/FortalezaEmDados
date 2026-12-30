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

# Frente `chuva`, capítulo 4: o que a chuva provoca primeiro?

Agente: `especialista-chuva-saneamento`. O especialista em dados está baixando os arquivos do portal da Prefeitura em `data/sprint4/dados/raw/`: use de lá e não acesse o portal.

1. **Desabar ou alagar?** Ocorrências da Defesa Civil por mês e tipo, junto com a chuva do mês. Em que ordem sobem? Quantos anos dá para comparar? Chamado não é ocorrência confirmada: confira a definição.
2. **Limpeza de canais.** Resolva o conflito 1 de `DECISOES.md`: compare critério, período e unidade do portal e do painel do observatório. Só depois diga se a limpeza chega antes da chuva, em 2025 e 2026.
3. **Chuva forte em ano seco.** Dias com 50 mm ou mais por posto e por ano, com número de postos constante. Confirme ou corrija a frase do report 009 sobre 100 mm.
4. **Rua sem bueiro.** Moradores em rua sem bueiro, no total e por renda ou favela, pelo Censo. Explique o que a pergunta do IBGE mede.
5. **O erro do report 009.** Escreva a correção exata, em até 60 palavras: que mapas de alagamento existem, de que ano e de que área. Resolva o conflito 2.
6. **Esgoto que passa na porta e não está ligado.** Confira no SINISA 2023 o que são as 99.885 economias factíveis: definição, denominador, quem responde e comparação com 2022 ou com outras capitais. Se sustentar, é um dos melhores exemplos da frase central. Diga por que uma casa pode não estar ligada, com fonte, sem culpar o morador.

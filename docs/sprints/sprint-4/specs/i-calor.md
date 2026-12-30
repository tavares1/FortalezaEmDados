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

# Frente `calor`, capítulo 1: quem não tem como fugir do calor?

Agente: `especialista-clima-calor`.

1. **Salas de aula.** Refaça 2024 e inclua o Censo Escolar 2025. O arquivo de 2025 passa de 50 MB: pode baixar para fora do repositório, extrair só Fortaleza e apagar a sua cópia. Mostre escolas com ao menos uma sala, salas climatizadas e escolas com todas. Confira no dicionário o que "climatizada" quer dizer e se inclui ventilador.
2. **Caminho até o trabalho.** Tempo no ônibus por renda, com o denominador certo.
3. **Em casa.** Idosos que moram sozinhos e quartos com mais de 2 ou 3 pessoas. Compare com o Brasil ou com outras capitais, para o número ter sentido.
4. **Mar e vento, teste curto.** O vento medido no aeroporto confirma o vento do modelo? O resultado pode ser "não sustenta": então não vira ficha.
5. Ache a melhor frase do tipo "parece protegido, mas não está", se houver.

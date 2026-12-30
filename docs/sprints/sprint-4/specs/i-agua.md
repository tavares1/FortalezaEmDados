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

# Frente `agua`, capítulo 2: o que está aberto quando faz calor?

Agente: `especialista-agua-lazer`.

1. **Quadro de horários.** Monte `refugios.csv` com lugares públicos, gratuitos e cobertos ou com água: bibliotecas, centros culturais, Cucas, museus, piscinas públicas, terminais, parques cercados e postos. Campos: nome, tipo, lat, lon, horário por dia, climatizado (sim, não, não informado), fonte, data. Só lugar público; nunca abrigo.
2. **A pergunta do capítulo.** Quantos abrem terça às 15h, terça às 20h, sábado às 15h e domingo às 15h? Separe "fechado" de "horário não informado" e dê a faixa possível. Confira no site oficial uma amostra de pelo menos 15 lugares, para medir o erro do cadastro. Não telefone nem escreva a ninguém.
3. **Praia própria para banho.** A Semace bloqueia o acesso automático: não contorne. Procure boletins publicados por jornais ou em outro site oficial e monte a série que der, com datas. Se só houver pontos soltos, diga isso. Quais trechos aparecem mais como próprios?
4. **Pontos de água na rua.** Cronologia dos "xiringadores" e dos novos pontos prometidos: anunciado, licitado, instalado, retirado, com o documento de cada passo. O que existe hoje?
5. **Bebedouros.** Só use o que tiver base oficial. OpenStreetMap não prova falta.

`refugios.csv` alimenta o cruzamento com a população: entregue-o primeiro e avise nele a data.

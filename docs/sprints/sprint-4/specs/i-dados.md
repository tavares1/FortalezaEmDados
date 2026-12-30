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

# Frente `dados`: arquivos para todos e os cruzamentos

Agente: `especialista-dados-mapas`. Você continua sendo o único a acessar `dados.fortaleza.ce.gov.br` e o ObservAÍ.

1. **Primeiro, para a frente de chuva:** em `data/sprint4/dados/raw/`, ocorrências da Defesa Civil de todos os anos que existirem, limpezas de canais de todos os anos, rede de drenagem, canais e lagoas. Remova ou não baixe colunas com dado pessoal. Registre tudo em `data/sprint4/dados/manifesto.json` assim que baixar.
2. **Pontos de água.** Distância dos dez "xiringadores" do mapa antigo aos moradores, por quinto de renda. Teste 500 m, 800 m e 1 km e o efeito de a escolha ter seguido ciclovias.
3. **Postos de saúde perto:** o caso em que a proteção está perto. Confira horário de funcionamento, se houver fonte oficial.
4. **Refúgios por horário × população.** Quando `data/sprint4/agua/refugios.csv` existir, calcule que parte dos moradores tem um lugar aberto a até 1 km em cada um dos quatro horários, no total e por quinto de renda. Separe horário informado e não informado. É o cruzamento principal da sprint. Se o arquivo ainda não existir quando você acabar o resto, entregue e avise: eu chamo você de novo.
5. **Mapa base leve** para a página, com contorno da cidade e bairros simplificados, até 60 KB, conforme a licença permitir.

Distância em linha reta não é caminho a pé: diga isso. Nada de célula com poucos moradores.

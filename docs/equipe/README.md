# Como a equipe trabalha

Catorze agentes especialistas, com fichas em [`.claude/agents`](../../.claude/agents). As fichas servem para qualquer modelo: Claude e Gemini leem os mesmos arquivos. Quem coordena escolhe as perguntas, resolve conflitos e responde pelo resultado. O dono do projeto decide a direção. Advogado(a) e profissional de saúde humanos continuam necessários.

| Grupo | Agentes |
| :--- | :--- |
| Investigam | clima e calor; água e lazer; proteção social; saúde e doenças; chuva e saneamento; políticas e gasto; dados e mapas |
| Contam e mostram | editor de história; direção de design; design de informação; desenvolvimento web |
| Podem reprovar | leitor crítico; auditor de dados; revisor jurídico |

## O caminho de uma sprint

1. **Explorar.** Cada especialista vai além do pedido e traz perguntas, com o [roteiro de perguntas](instrumentos/01-roteiro-de-perguntas.md).
2. **Escolher.** A coordenação define uma frase central e poucas perguntas. O resto vai para a fila, com o motivo.
3. **Investigar.** Cada achado vira uma [ficha de evidência](instrumentos/02-ficha-de-evidencia.md).
4. **Cruzar.** Os temas se encontram. Um achado que não conversa com nenhum outro precisa justificar a presença.
5. **Contar e mostrar.** Uma história, um texto principal e uma página. O resto é anexo.
6. **Tentar derrubar.** Auditoria de dados, leitura crítica, design e jurídico, com a [nota de qualidade e coesão](instrumentos/03-nota-qualidade-coesao.md) e a [checagem de design](instrumentos/04-checagem-de-design.md).
7. **Aprender.** A [avaliação](instrumentos/05-avaliacao-da-sprint.md) alimenta as [lições aprendidas](LICOES_APRENDIDAS.md). Lição só conta quando muda uma ficha, um instrumento ou uma regra.

## Regras da equipe

**Verdade**
- Todo número tem fonte primária, período e data de consulta. Sem isso, é `PENDENTE_VERIFICACAO`.
- Separe OBSERVADO, CALCULADO e INFERIDO. Coincidência não é causa.
- "Não achamos" não é "não existe". Diga onde procurou.
- Soma por categoria tem de bater com o total da própria fonte.
- Vazio na fonte continua vazio na tabela, nunca zero.
- Mostre também o resultado do mesmo recorte que enfraquece a frase.
- Se o dado contraria a hipótese, isso é resultado e aparece com destaque.

**Gente**
- Nada de dado pessoal, registro individual de saúde ou nome de pessoa física.
- Em saúde, só arquivo público já sem identificação, lido fora do repositório. Aqui entram apenas totais. Cruzamento por bairro, idade ou exposição não sai com menos de 10 pessoas.
- Nada de ranking que estigmatize lugar. Fale de condição e de prioridade de cuidado.
- Não publique onde ficam pessoas em situação de rua nem contagem que permita identificar alguém.

**Fontes**
- Só leitura. Não crie conta, não envie formulário ou pedido, não contorne bloqueio, CAPTCHA ou login. Bloqueio é resultado: registre e procure outra fonte.
- Um acesso por vez em cada site, com 1 segundo ou mais entre eles e no máximo 3 tentativas. Identificação genérica, sem nome, e-mail ou nome do projeto.
- `dados.fortaleza.ce.gov.br` pede 10 segundos entre acessos e exclui `/api/` para robôs: use as páginas e os arquivos.
- Não automatize o Diário Oficial. Não baixe registros individuais de ITBI ou OMI.
- Arquivo bruto de terceiro fica em `raw/`, fora do git, com manifesto: endereço, data, tamanho, SHA-256 e licença. Acima de 50 MB, só registre.
- Dado sem licença confirmada pode ser citado em poucos números, com fonte e aviso. A base não é republicada.

**Convivência**
- Edite só os arquivos da sua spec. Não use `git add`, `commit`, `stash`, `checkout` nem troca de branch.
- Python com `uv run`, dependências e versões no próprio script. Nada instalado no computador todo.
- Testes e medições em cerca de um minuto; divida o que for lento em partes paralelas.
- Sem caminho local nem nome de usuário nos arquivos.
- O teste confere também os números escritos nas frases e no report contra o CSV. O manifesto registra o modelo que construiu.
- Quem constrói não aprova.

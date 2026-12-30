# Fortaleza em Dados

**Fortaleza produz uma montanha de dados sobre a própria cidade. A gente quer que qualquer pessoa consiga usar.**

Quantas pessoas moram em rua sem árvore? O que mudou no seu bairro? O que diz a lei? Parte das respostas já é pública, mas está espalhada em vários sites, mapas, planilhas e PDFs que não conversam entre si.

Este projeto junta essas peças, confere cada número na fonte e explica em português claro. É aberto, gratuito e feito para a cidade.

> 🚧 **Estamos no começo.** Já temos a primeira história completa e uma página pronta, que ainda não está no ar. Tudo é rascunho até a revisão de um advogado e de um profissional de saúde.

## Do calorão à chuva: onde Fortaleza se protege?

[![Do calorão à chuva: onde Fortaleza se protege?](site/cartoes/previa-1200x630.png)](reports/010-do-calorao-a-chuva.md)

**Fortaleza tem onde se proteger do calor e da chuva, mas nem sempre aberto, perto ou pronto na hora da necessidade.**

- **O posto é perto. E no domingo?** De segunda a sexta, 87% dos moradores têm um posto de saúde a até 1 km. No domingo, contando os postos que a Prefeitura anunciou com atendimento, foram 11% ou menos em metade dos 43 domingos de 2026 que conseguimos medir.
- **O posto fica mais perto de quem tem menos renda.** Biblioteca, museu e centro cultural abertos no domingo, não: esses alcançam mais quem tem mais renda.
- **Escola com ar não é sala com ar.** Em 2025, 68,3% das escolas municipais tinham ao menos uma sala climatizada. Das salas, só 25,5%.
- **O plano de calor lembra de quem vive na rua, mas não diz o que fazer por essas pessoas.** Isso é o que está escrito, não o que foi feito.
- **Ano seco também tem temporal.** Foi assim nas 7 estações chuvosas secas que comparamos.
- **Das 10 obras com drenagem iniciadas em 2026, só uma tem fim previsto antes de fevereiro,** quando a chuva começa.

**[Leia a história completa, com o que fazer hoje e o que perguntar à Prefeitura →](reports/010-do-calorao-a-chuva.md)**

<sub>Rascunho auditado por agentes de IA. Não é orientação médica: em emergência, ligue 192. Distâncias em linha reta. Fontes: Prefeitura de Fortaleza, IBGE, INEP, Funceme e TCE-CE. Fontes e licenças de cada arquivo em [FONTES.md](data/sprint4/FONTES.md).</sub>

### 🌡️ E o El Niño? E a dengue em 2027?

2026 não foi o ano mais quente da história, mas as noites quentes chamaram atenção: desde 1940, só 2021 teve mais. Não dá para pôr a culpa no El Niño, nem para garantir que a dengue vai estourar. **[Veja o que dá e o que não dá para dizer →](reports/009-calor-chuva-e-dengue-o-que-sabemos.md)**

## O que já descobrimos

### 🌳 4 em cada 10 moradores vivem em trecho de rua sem árvore

🌳🌳🌳🌳🌳🌳⬜⬜⬜⬜

São **974.085 pessoas**. Em Fortaleza, 59,7% dos moradores têm pelo menos uma árvore no trecho da rua onde moram. No Brasil, são 66%.

<sub>Fonte: IBGE, Censo 2022, Entorno dos Domicílios (SIDRA 6591). Considera os moradores incluídos nessa pesquisa.</sub>

### 🗺️ A "Regional 2" de hoje não é a "Regional 2" de antes

Fortaleza passou de 7 para 12 regionais, e só **62 dos 121 bairros** ficaram com o mesmo número. Quem compara a mesma regional antes e depois da mudança pode estar comparando lugares diferentes, e tirando a conclusão errada.

<sub>Fontes: Prefeitura Municipal de Fortaleza - Fortaleza em Mapas (Ipplan Fortaleza), acesso via API de Dados Abertos; Lei Complementar 278/2019.</sub>

### 🏙️ O novo Plano Diretor foi publicado, mas o começo dele foi adiado

É a lei que orienta como a cidade cresce. Saiu em novembro de 2025, e outra lei, de maio de 2026, empurrou o início para **maio de 2027**. Há uma discussão jurídica sobre esse adiamento, e nós não tomamos partido: mostramos os documentos.

<sub>Fontes: Leis Complementares 450/2025 e 461/2026, Câmara Municipal de Fortaleza.</sub>

### 📂 Dado aberto nem sempre vem com regra de uso

O portal de dados abertos da Prefeitura lista 640 conjuntos de dados. Em **279 deles**, o campo de licença, que diz como o material pode ser usado, está vazio.

<sub>Fonte: Portal de Dados Abertos de Fortaleza, consulta em 29/12/2026.</sub>

### 🔍 Também corrigimos a nós mesmos

O plano inicial do projeto tinha números errados. Conferimos, corrigimos e deixamos tudo registrado. O que não conseguimos confirmar aparece como **pendente**, não como verdade.

**[Veja os 194 fatos e a situação de cada um →](reports/facts/FACTS_LOG.md)**

## Para quem é

- **Você, que mora aqui.** Para entender seu bairro e cobrar com número na mão.
- **Jornalistas.** Para achar pautas e chegar rápido ao documento original. Cada fato auditado leva a um laudo com fonte e data.
- **Cientistas e estudantes.** Para partir de uma base territorial pronta e repetir as contas: o código e as tabelas prontas estão aqui, com o endereço de cada fonte original.

## Aonde queremos chegar

Você pergunta do seu jeito, por exemplo *"como é a arborização no Bom Jardim?"*, e recebe uma resposta simples, com fonte, data e aviso quando o dado for fraco.

Próximos passos:

1. Montar uma base de saúde de Fortaleza, com nascimentos, internações, vacinas e atendimentos.
2. Colocar a página no ar.
3. Fazer um retrato do verde na cidade.
4. Abrir as primeiras consultas por inteligência artificial, sempre com a fonte junto.

## Por que confiar

- **Tudo tem fonte.** Sem fonte, não vira fato.
- **Quem faz não aprova.** Agentes de IA diferentes, Claude e Gemini, fazem e auditam o trabalho um do outro. Das 19 entregas até agora, 14 foram reprovadas na primeira auditoria e tiveram de ser corrigidas. Quando os dois lados foram do mesmo modelo, o laudo avisa.
- **Gente não vira alvo.** Não publicamos dados pessoais, contagens de saúde menores que 10 nem rankings de "bairro mais perigoso".
- **Dizemos o que falta.** Os reports são rascunhos, e as análises jurídicas feitas por IA ainda precisam da revisão de um advogado.

**Vai publicar algo?** Confira a situação do fato na lista e abra a fonte original. Se achar um erro, avise: corrigir faz parte do projeto.

## Como participar

Não precisa saber programar. [Abra uma issue](https://github.com/tavares1/FortalezaEmDados/issues) e conte:

- uma pergunta que você sempre quis responder sobre Fortaleza;
- um dado que você conhece e a gente deveria usar;
- um erro que você encontrou.

Procuramos especialmente **advogados** (direito público, urbanístico e proteção de dados), **profissionais de saúde**, **jornalistas**, **pesquisadores**, **programadores** e **lideranças de bairro**.

## Para se aprofundar

| Quero ver | Onde |
| :--- | :--- |
| Todos os fatos e sua situação | [Registro de fatos](reports/facts/FACTS_LOG.md) |
| Do calorão à chuva: a história completa | [Report 010 (rascunho)](reports/010-do-calorao-a-chuva.md) |
| As contas de cada parte da história | [reports/sprint4](reports/sprint4) |
| Calor, chuva e dengue em 2027 | [Report 009 (rascunho)](reports/009-calor-chuva-e-dengue-o-que-sabemos.md) |
| O que fazer no calor: 19 medidas | [Report 008 (rascunho)](reports/008-o-que-fazer-no-calor.md) |
| Onde moram as pessoas mais sensíveis ao calor | [Report 004 (rascunho)](reports/004-grade-e-exposicao.md) |
| O que mudou nas regionais | [Report 003 (rascunho)](reports/003-raio-x-mudancas-territoriais.md) |
| Quais fontes públicas funcionam | [Report 002 (rascunho)](reports/002-mapa-disponibilidade-fontes.md) |
| As contas refeitas | [Report 002b (rascunho)](reports/002b-recalculo-fatos-contestados.md) |
| Tabelas de bairros e regionais | [data/sprint2/canonico](data/sprint2/canonico) |
| As auditorias, inclusive as reprovações | [reports/auditoria](reports/auditoria) |
| Como o projeto funciona | [docs/governance](docs/governance) |
| A equipe de agentes, os instrumentos e as lições | [docs/equipe](docs/equipe/README.md) |
| O que foi bom e ruim na última etapa | [Avaliação da Sprint 4](docs/sprints/sprint-4/RETROSPECTIVA.md) |
| Identidade visual e página | [Guia](docs/design/GUIA.md) e [site](site) |

## Licença

O código é aberto, sob licença [MIT](LICENSE). Os dados pertencem às fontes de origem e seguem as regras de cada uma: veja a [matriz de licenças](docs/legal/MATRIZ_LICENCAS_ATRIBUICAO.md).

As tabelas de bairros são para uso cívico, com citação da fonte, até a Prefeitura esclarecer os termos de redistribuição. Os arquivos originais não são copiados aqui: indicamos o link, a data e a assinatura digital de cada um.

Este é um projeto independente, sem vínculo com a Prefeitura de Fortaleza ou o Governo do Ceará.

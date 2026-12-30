# Sprint 5: uma base de saúde para Fortaleza

**Pedido do dono do projeto:** depois da Sprint 4, aumentar e aprofundar bastante a base de saúde, com banco de dados local se preciso.

**Começa quando** a Sprint 4 estiver publicada.

## O que entregar

1. **Banco local** (DuckDB, um arquivo só, fora do git) com saúde de Fortaleza e das capitais para comparar. Um comando refaz tudo a partir das fontes.
2. **Tabelas agregadas** publicáveis, com dicionário, período, atraso e defeitos conhecidos de cada fonte.
3. **Painel de qualidade:** cobertura, buracos, mudança de critério e atraso, por base e por ano.
4. **Uma história** que nasça dos dados, com a mesma régua de coesão da Sprint 4.

## Fontes a trazer

| Tema | Fonte | Situação |
| :--- | :--- | :--- |
| Mortes | SIM, DATASUS por FTP | Testada |
| Internações | SIH, por FTP | Testada |
| Doenças notificadas | SINAN, por FTP, e SIMDA | Testadas |
| Nascimentos | SINASC, por FTP | A testar |
| Atendimentos | SIA e e-Gestor, só agregados | A testar |
| Unidades, leitos e equipes | CNES | A testar |
| Vacinação | PNI | A testar |
| Dengue e outras, por semana | InfoDengue | Testada |
| População e condições | IBGE | Pronta |
| Dinheiro da saúde | SIOPS e TCE-CE | TCE testado |

## Regras próprias

- O revisor jurídico lê a licença e as regras de acesso de cada fonte **antes** da coleta.
- Ocultar contagens menores que 10 é regra do banco: nenhuma tabela sai sem passar pelo teste de privacidade.
- Toda conta com período escolhido traz a regra de inclusão, escrita antes, e a lista do que ficou de fora.
- O arquivo bruto do DATASUS já vem sem nome, mas cada linha é uma pessoa. Fica só no banco local. Nada de tentar identificar ninguém nem cruzar bases por pessoa.
- Sai do banco apenas total. Recorte por bairro, idade ou causa com menos de 10 fica oculto, inclusive por subtração.
- Suicídio, violência, aborto e HIV exigem cuidado próprio: só entram com necessidade clara e revisão.
- Taxa sempre com denominador, idade padronizada quando comparar lugares, e aviso de atraso.

## Cuidado ao publicar

Os pontos de retorno (`backup/...`) existem só neste computador e podem conter recortes pequenos ainda não corrigidos. Publicar sempre em um commit novo e limpo, sem enviar as etiquetas nem o histórico de trabalho.

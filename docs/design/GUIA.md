# Guia da marca: Cobogó

**A ideia:** o cobogó segura o sol e deixa o vento passar. A nossa parede também conta: cada vão diz alguma coisa.

**A regra que manda em todas: vão sem significado não entra.** Antes de publicar, pergunte: se tirar este desenho, alguma informação se perde? Se não, tire.

Veja tudo aplicado na [amostra](amostra.html). Os arquivos estão em [`site/marca/`](../../site/marca/).

> O cobogó nasceu em Pernambuco. Não diga que é invenção cearense.

## Marca

Um F de blocos com três vãos: sol, gota e porta. São o calor, a chuva e as pessoas.

| Arquivo | Quando usar |
| :--- | :--- |
| `marca.svg` | Sempre que couber, sobre parede, cal ou branco |
| `simbolo.svg` | Espaço apertado, a partir de 32 px de altura |
| `marca-uma-cor.svg`, `simbolo-uma-cor.svg` | Carimbo e impressão em preto |
| `marca-negativo.svg`, `simbolo-negativo.svg` | Só sobre a cor sombra |
| `icone.svg`, `favicon.ico`, `icone-180.png` | Aba do navegador e celular |

Deixe em volta uma folga do tamanho de um bloco, que é um quarto da altura do F. A marca completa tem no mínimo 32 px de altura.

**Não faça:** esticar, girar, trocar as cores dos vãos, pôr sobre foto ou fundo médio, juntar com brasão ou marca de governo.

## Cores

| Nome | Cor | Uso | Contraste medido |
| :--- | :--- | :--- | :--- |
| Parede | `#A9DCC8` | Fundo da marca | texto sombra: 8,9 |
| Cal | `#F2FBF6` | Fundo de leitura | texto sombra: 12,9 |
| Sombra | `#0B3336` | Texto, bloco, botão | texto cal: 12,9 |
| Sol | `#FFC61A` | Luz no bloco | 8,7 na sombra |
| Folha | `#58A98B` | Luz no bloco | 4,8 na sombra |
| Água | `#BFE3FF` | Luz no bloco | 10,2 na sombra |

Sol, folha e água só aparecem dentro do bloco escuro. A exceção é o sol como fundo de aviso ou de foco, com texto sombra.

## Letras

- **Archivo Larga**, peso 800: títulos e números grandes.
- **Archivo Texto**, pesos 400 a 700: todo o resto.

O texto tem 18 px; a nota, 16 px. Nada menor que isso. Escreva em minúsculas, com maiúscula só no começo. As letras têm os acentos do português e o "ñ" de El Niño; outras línguas podem cair na letra reserva. A licença é a OFL: mantenha `LICENCA-OFL.txt` junto dos arquivos.

## Grade

O bloco mede 64 px e os espaços são múltiplos de 8. O texto corre até 40 rem de largura, alinhado à esquerda. Os cantos são retos, como os do bloco. Sem sombra borrada e sem degradê.

## Os seis vãos

| Capítulo | Nome | Desenho |
| :--- | :--- | :--- |
| O calor chega | `calor` | Sol |
| Onde se refrescar | `refrescar` | Folha que faz sombra |
| Quem fica de fora | `fora` | Porta aberta |
| A chuva chega | `chuva` | Gota |
| O que vem com a água | `agua` | Poça com algo dentro |
| A cidade está pronta? | `cidade` | Parede com um bloco faltando |

Use `vaos.svg` até 64 px e os arquivos de `vaos/` em tamanho grande. O tamanho mínimo é 24 px, sempre com o nome ao lado. Para pessoas e doenças, não use figura humana, mosquito, caveira ou sinal de perigo.

## Gráficos

1. Escreva a conclusão no título.
2. Escolha a forma. **Blocos** para gente que dá para contar: um bloco é 1 em cada 100. **Linha** para tempo. **Barra** para comparar tamanhos.
3. Em fundo claro, use `--serie-1`, `--serie-2` e `--serie-3`, nesta ordem e no máximo três. Cada linha tem cor, traço e nome escrito na ponta.
4. Em mapa, use `--escala-1` a `--escala-5`, com os valores escritos. Onde não há dado, use listras e diga "sem dado".
5. Embaixo, ponha unidade, período, fonte e o que ainda é incerto. Ofereça a tabela.

A cor sozinha nunca basta. Sol e folha têm só 1,8 de contraste entre si: quem separa os dois é a forma.

## Tom de voz

Vizinho que conferiu o número: claro, calmo e direto. Diga o que se sabe e o que falta. Fale da condição do lugar, não do defeito de quem mora nele. Sem susto, sem gíria forçada e sem voz de repartição.

## Certo e errado

| Regra | Certo | Errado |
| :--- | :--- | :--- |
| Vão com significado | Gota abre o capítulo da chuva | Faixa de vãos misturados para enfeitar |
| Marca | Versão escura na cal | Versão escura em fundo médio |
| Cor | Sol dentro do bloco | Letra amarela na cal |
| Letras | "Onde se refrescar" | "ONDE SE REFRESCAR" |
| Grade | Blocos do mesmo tamanho, alinhados | Bloco maior só para chamar atenção |
| Ícone | Porta com o nome do capítulo | Desenho de pessoa deitada na rua |
| Gráfico | Linha com nome na ponta | Legenda só de cores |
| Título | "Onde a renda é menor, falta mais árvore" | "Gráfico de arborização por renda" |
| Tom | "Não achamos o número. Procuramos em tal lugar" | "Dados alarmantes!" |

## Cartões

Há dois modelos: `cartao-1200x630.html` e `cartao-1080x1350.html`. Troque número, frase, fonte, data e vão. O número tem até 4 letras, ou até 13 com a classe `longo`; a frase, até 90. A tarja "Exemplo" só sai quando o número tem ficha de evidência. Redes sociais pedem PNG: tire a foto da tela no tamanho exato.

## Impressão

O `tokens.css` troca tudo para preto no branco. A marca negativa some no papel: use a de uma cor.

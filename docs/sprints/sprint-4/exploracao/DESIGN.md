# A cara do projeto: três conceitos e uma escolha

> Etapa 1, 29/12/2026. Protótipos, não guia final. Números só do [report 009](../../../../reports/009-calor-chuva-e-dengue-o-que-sabemos.md), ainda rascunho.

**Escolha: Cobogó.** É a peça que deixa o vento passar e segura o sol. Responde à pergunta da sprint com um objeto que o morador conhece.

## O que as referências resolvem

| Referência | O que ensina |
| :--- | :--- |
| [Com que letras se escreve Fortaleza?](https://repositorio.ufc.br/handle/riufc/83655) (UFC) | A letra do Centro é parte da identidade da cidade |
| [Caderno da renda de Aquiraz](https://www.gov.br/inpi/pt-br/servicos/indicacoes-geograficas/arquivos/cadernos-de-especificacoes-tecnicas/Aquiraz.pdf) (INPI) | Quatro fios se cruzam sobre um molde de papelão: desenho que nasce de regra |
| [Em busca da sombra](https://mais.opovo.com.br/jornal/cidades/2023/10/02/em-busca-da-sombra-o-legado-do-sertao-na-arquitetura-bioclimatica-cearense.html) (O POVO)* | Sombra é estratégia de projeto, não enfeite |
| [Mapa da sombra](https://newsroom.ucla.edu/releases/national-shade-map-ucla-american-forests-combat-urban-heat) (UCLA) | Mostrar onde falta sombra, e não só onde faz calor |
| [Sombras de Nova York](https://engineering.nyu.edu/news/mapping-shadows-new-york-city-every-building-every-block) (NYU) | A sombra pode ser o próprio dado |
| [Population Mountains](https://pudding.cool/2018/12/3d-cities-story/) (The Pudding) | Uma só metáfora visual sustenta a história |
| [Fogo Cruzado](https://acleddata.com/research-local-data-collection-partner/fogo-cruzado) | Dizer como o dado foi conferido gera confiança |
| [data_labe](https://ijnet.org/pt-br/story/os-dados-produzidos-pelo-jornalismo-perif%C3%A9rico)* | Dado contado por quem vive o lugar |

<sub>*Lidas só pelo resumo da busca. Nas demais, consultamos a página ou a ficha, não a obra inteira.</sub>

## Os três conceitos

Em todos, a imagem principal é um dado, não um enfeite.

| | 1. Cobogó | 2. Letreiro | 3. Fio |
| :--- | :--- | :--- | :--- |
| **Ideia** | A parede que protege também conta: cada vão é gente com ou sem árvore | A cidade anuncia seus dados como a feira anuncia o preço | Fios soltos de informação viram renda e ligam o sol à chuva |
| **Dado** | 51 e 26 em 100 sem árvore na quadra | 126 noites quentes | 7 de 9 estações chuvosas secas |
| **Marca** | [F de blocos](design/marca-1-cobogo.svg), com sol, gota e porta | [F na estrela de oferta](design/marca-2-letreiro.svg) | [F de fio torcido](design/marca-3-fio.svg) |
| **Letras** | Archivo | Sansita e Cabin | Piazzolla |
| **Página** | [abrir](design/conceito-1-cobogo.html) | [abrir](design/conceito-2-letreiro.html) | [abrir](design/conceito-3-fio.html) |
| **Telas** | [360](design/telas/conceito-1-cobogo-360.png), [1280](design/telas/conceito-1-cobogo-1280.png) | [360](design/telas/conceito-2-letreiro-360.png), [1280](design/telas/conceito-2-letreiro-1280.png) | [360](design/telas/conceito-3-fio-360.png), [1280](design/telas/conceito-3-fio-1280.png) |

As letras usam a [licença livre OFL](design/licencas/). Marcas e desenhos foram feitos aqui, em código.

## Paletas e contraste

Texto comum pede 4,5; texto grande e desenho, 3.

| Conceito | Cores | Contraste |
| :--- | :--- | :--- |
| Cobogó | parede `#A9DCC8`, sombra `#0B3336`, sol `#FFC61A`, folha `#58A98B`, chuva `#BFE3FF`, cal `#F2FBF6` | texto na parede 8,9; na cal 12,9; sol na sombra 8,7; folha na sombra 4,8 |
| Letreiro | cal `#FFFFFF`, azul `#143C9E`, vermelho `#C8171E`, amarelo `#FFD21F`, tinta `#1B1A3A` | tinta na cal 16,7; vermelho na cal 5,8; vermelho no amarelo 4,0, só em letra grande |
| Fio | mar `#123A6F`, fundo `#0C2A54`, linha `#F4F8FF`, sol `#FFB52E`, papelão `#F2C066` | linha no mar 10,6; sol no mar 6,4; fundo no papelão 8,5 |

No Cobogó, sol e folha têm só 1,8 entre si. Por isso a forma também muda: círculo e folha.

## Checagem de design

| Critério | Cobogó | Letreiro | Fio |
| :--- | :--- | :--- | :--- |
| Identidade | Forte | A mais forte | Forte |
| Primeira tela | Clara, com o gráfico já à vista | Clara, mas parece promoção | Clara, com gráfico que exige legenda |
| Ao sol (julgamento) | Bom: fundo claro | O melhor | O pior: fundo escuro e linha fina |
| Preto e branco | Formas distintas | Marca funciona | O comprimento do fio ajuda |
| Gráficos | Vira unidade, ícone e capítulo | Só destaca número | Serve a poucas histórias |
| Peso da página | 67 KB | 70 KB | 83 KB |

**Por que o Letreiro perde:** grita. Serve ao calorão, mas fica leviano ao falar de doença ou de quem vive na rua. E uma letra digital imita o trabalho de pintores sem incluí-los.

**Por que o Fio perde:** é bonito e delicado demais para celular barato ao sol. Fora desta história, o fio vira enfeite.

## O maior risco do escolhido

O cobogó nasceu em Pernambuco e é muito usado no design brasileiro: pode virar estampa genérica. A defesa é uma regra: **vão sem significado não entra.** Não devemos dizer que é invenção cearense. Falta mostrar a marca a moradores.

## O que testamos

Chrome, em sete larguras, de 320 a 1600 px: nada vazou para o lado e nenhum site externo foi chamado. As páginas não usam JavaScript. Corrigimos sol que parecia folha, número quebrado no celular, estrela encostada no título e um título que confundia calorão com El Niño.

**Falta:** celular real ao sol, leitor de tela e revisão por quem não construiu.

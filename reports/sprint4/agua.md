# RASCUNHO. Capítulo 2: o que está aberto quando faz calor?

Consulta em 29 e 30/12/2026.

**Em uma frase:** na terça à tarde há muita porta aberta. À noite e no domingo há menos, e os lugares públicos e cobertos que abrem no domingo ficam na mesma parte da cidade.

## As [fichas](../../data/sprint4/agua/fichas.json)

| Ficha | O que mostra | Força |
| :--- | :--- | :--- |
| 01 | De 44 lugares públicos e gratuitos, 28 abrem terça às 15h, 7 às 20h e 12 no domingo às 15h | Moderada |
| 02 | Os 7 lugares públicos e cobertos com abertura confirmada no domingo ficam a menos de 3 km uns dos outros | Moderada |
| 03 | Contexto: de 17 lugares conferidos, 7 tinham o mesmo horário no cadastro e 2 estavam fechados | Moderada |
| 04 | Em 26/12, dia de emergência por calor, Biblioteca Estadual e Pinacoteca anunciaram abertura no horário normal | Moderada |
| 05 | Só 2 dos 33 trechos de praia estiveram próprios em todas as 26 semanas lidas; 3 nunca estiveram | Moderada |
| 06 | Trechos próprios: 7 a 10 em maio, 23 a 26 no fim do ano | Moderada |
| 07 | O edital para 150 pontos de água terminou sem interessados | Forte |

## Quantos abrem, com a faixa possível

| Momento | Abre | Fechado | Fontes divergem | Não informado | Faixa |
| :--- | ---: | ---: | ---: | ---: | :--- |
| Terça, 15h | 28 | 10 | 0 | 6 | 28 a 34 |
| Terça, 20h | 7 | 26 | 5 | 6 | 7 a 18 |
| Sábado, 15h | 18 | 13 | 5 | 8 | 18 a 31 |
| Domingo, 15h | 12 | 23 | 2 | 7 | 12 a 21 |

Dos 7 abertos às 20h, 3 são parques. Quem fecha às 20h em ponto conta como fechado às 20h, como a Biblioteca Estadual.

Os 134 postos abrem de segunda a sexta, das 7h às 19h. No domingo há rodízio: de 6 a 13 anunciados com atendimento, em 44 domingos de 2026 com [aviso achado](dados-avisos.md); no Carnaval, dois, só com vacina e farmácia. O sábado fica sem faixa: em cinco houve mutirão, de 67 a 131 postos, com hora marcada.

## Como foi feito

A regra veio antes da conta. Entra lugar público, gratuito, coberto ou com água, que recebe qualquer pessoa. Banco público conta como público. Ficam fora abrigos, UPAs, teatros, bibliotecas comunitárias e praças ou parques sem horário publicado. Sete terminais cobram passagem e não entram na conta.

Três museus privados e gratuitos estão no CSV, fora da conta principal. Dois abrem no domingo às 15h: o da Fotografia, na Varjota, e o da Fundação Edson Queiroz. A lista dos que ficaram fora não é publicada: licença não confirmada.

As praias vêm de boletins da Semace reproduzidos por três jornais: Blog do Eliomar, O Estado CE e iBand CE. O site da Semace bloqueia acesso automático. `praias_descartes.csv` lista as notícias não usadas.

`testar.py` refaz os números e lê estas frases e as das fichas.

## Pontos de água na rua

1. **Set/2023:** primeiro ponto instalado na Beira-Mar (Diário do Nordeste).
2. **Jun/2024:** mapa oficial com 10 pontos.
3. **23/08/2024:** edital para 150 estações, com custo da empresa.
4. **19/11/2024:** os oito do piloto já tinham saído (O POVO, com nota oficial).
5. **26/12/2024:** edital declarado deserto (documento oficial).
6. **Dez/2026:** prefeito promete bebedouros a partir da segunda quinzena de janeiro de 2027; a Câmara aprova uma sugestão sem força de lei (O POVO).

Não achamos ponto desse tipo em funcionamento, o que não prova que não exista. As duas Paradinhas, de 2026, têm bebedouro gratuito, mas foram feitas para trabalhadores de aplicativo.

## O que não permite dizer

- Que o lugar aberto é fresco. Só a Pinacoteca tem climatização confirmada, por reportagem.
- Que o cadastro inteiro erra assim. Os 17 lugares não foram sorteados.
- Que alguém pode entrar no mar hoje. Vale o boletim da semana.
- Que a praia segue a estação ou que a chuva causou a piora. Notícias associam a piora às chuvas. É um ano só, e não medimos a chuva.
- Que não há piscina pública livre. Não achamos; nos Cucas, a natação pede matrícula.

## O que contraria a frase central

- Na terça à tarde, há proteção aberta também nos bairros: 134 postos, cinco Cucas e duas bibliotecas municipais.
- Em 26/12, 8 dos 134 postos estavam na lista de abertos, 2 deles só para vacinação.
- Três parques abrem todos os dias até 21h ou 22h.
- No auge do calor, a praia estava mais própria para banho do que em maio.

## Créditos

As coordenadas de 9 lugares vêm do OpenStreetMap, licença ODbL. [Fontes](../../data/sprint4/FONTES.md).

## O que mudou depois da auditoria

1. A Caixa Cultural entrou na conta: de 43 para 44 lugares, e de 6 para 7 cobertos no domingo.
2. Dois boletins de praia descartados por erro de leitura voltaram: 26 semanas, e 3 trechos nunca próprios, não 4.
3. As fichas 03, 04 e 06 perderam o que ia além do dado. Postos: de 6 a 13 no domingo, não 6 a 11.

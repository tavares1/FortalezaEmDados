# Exploração — Água, lazer e refúgios

> **Etapa superada, guardada como registro.** A conta de 2 em 36 bibliotecas abertas no domingo caiu: o cadastro mistura casos diferentes. Vale o report [agua](../../../../reports/sprint4/agua.md).

**Consulta:** 29/12/2026. **Escopo:** onde Fortaleza se refresca de graça, com segurança, e quem fica sem opção.

## 1. O pedido em uma frase — e o que ficou de fora

Descobrir onde há água potável, banho seguro, sombra e lugar fresco gratuitos — e quem fica sem acesso. **Ficou de fora:** (a) **horários** ([Report 009](../../../../reports/009-calor-chuva-e-dengue-o-que-sabemos.md): 126 noites anômalas em 2026, mas equipamentos fecham à noite, no domingo e no recesso); (b) **chuva**, que interdita praias e lagoas; (c) **custos ocultos** (ônibus, atestado para piscina pública, chuveiros concentrados na orla turística).

## 2. Seis pontos de vista

- **Quem mora (periferia):** há parque, piscina ou biblioteca aberta no domingo a pé?
- **Quem trabalha na rua:** onde beber água de graça e descansar na sombra (9h–14h)?
- **Quem cuida (idoso/criança/PCD):** há banheiro gratuito e banho assistido fora da manhã útil?
- **Quem decide:** por que tendas e água só entram no NC5 (>46 °C UTCI)?
- **Quem visita:** a praia mais própria (Praia do Futuro) concentra mais afogamentos?
- **Quem não aparece:** quem entra em lagoas sem laudo ou dorme sem ventilação.

## 3. A corrente

**Antes:** falta de árvore (51% no quinto mais pobre, Report 009), falhas de água e esgoto em galerias. **No calor:** busca por praias, lagoas, parques, bebedouros e locais frescos. **Depois:** chuva leva esgoto à orla e lagoas, derrubando balneabilidade e elevando risco sanitário e de afogamentos. **Protege:** bebedouros, sombra no trajeto, horários estendidos e boletim claro. **Piora:** fechamento noturno/dominical e falta de manutenção.

## 4. O contrário

A hipótese de escassez desigual cairia se: (1) parques, areninhas e Cucas já tivessem água, sombra e acesso livre noturno/dominical onde há menor renda; (2) o Setor Oeste empatasse com o Leste no ano; ou (3) houvesse rede funcional de bebedouros ausente do OSM. Conferir em `dados.fortaleza`, Cagece e série anual da Semace. **"Não achamos" não é "não existe".**

## 5. Perguntas candidatas (testadas em 29/12/2026)

| # | Pergunta | Importância | Fonte testada, período, detalhe, formato, licença e amostra | Resp.? | Liga com | Nota* |
| :-: | :--- | :--- | :--- | :---: | :--- | :---: |
| 1 | Quando chove, quantos dos 33 pontos da orla ficam impróprios e por quanto tempo? | Banho vira risco na virada calor→chuva | Semace (`https://www.ce.gov.br/semace/boletim-de-balneabilidade/`): **HTTP 403**. Imprensa (`PENDENTE_VERIFICACAO`): 21–27/12/2026 teve 25/33 próprios (Leste 13/13, Centro 6/9, Oeste 6/11). Sem licença. | Parcial (403) | Chuva, Saúde, Clima | 7 (3+1+1+2) |
| 2 | Onde ficam refúgios climatizados gratuitos e quando fecham? | Noites quentes e domingos | Mapa Cultural CE (`https://mapacultural.secult.ce.gov.br/api/space/find?En_Municipio=EQ(Fortaleza)`, JSON, 1.262 espaços, 26/12/2026, sem licença) + BECE (`https://bece.cultura.ce.gov.br/bece-tera-horario-de-funcionamento-especial-em-dezembro/`, HTML, 15/12/2026). **OBSERVADO/CALCULADO:** 74 espaços culturais públicos (48,6% em Centro 21, Moura Brasil 11, Iracema 4); 52 bibliotecas (2 abertas domingo entre 36 com horário); BECE fechou às 17h (22–23, 29–30/12) e fechou 24–25 e 31/12–1º/1. | Sim | Clima, Proteção, Mapas | **9** (3+2+2+2) |
| 3 | Existe rede pública de bebedouros ou só propostas? | Água gratuita 9h–14h na rua | OSM/Overpass (`https://overpass.kumi.systems/api/interpreter`, JSON, ODbL, 29/12/2026) + SAPL (`https://sapl.fortaleza.ce.leg.br/api/materia/materialegislativa/`, JSON, 2026, atos oficiais). **OBSERVADO:** 17 `drinking_water` (0 no NE/orla; maioria em UFC/UECE); 8 matérias em 2026 citam "hidratação" (Ind. 56 PPP Lei 9.783/2011; Ind. 684; Ind. 878; Req. 17559 escolas) e 0 "refúgio climático". | Sim (ressalva OSM) | Proteção, Políticas | **8** (3+2+1+2) |
| 4 | Quantas piscinas públicas livres existem frente às privadas? | Alívio fora da orla esbarra em matrícula | OSM/Overpass (ODbL, 29/12/2026) + IBGE MUNIC Esporte (`https://servicodados.ibge.gov.br/api/v1/pesquisas/10077`, JSON, 2016). **OBSERVADO/CALCULADO:** 4.352 piscinas no OSM (42,2% NE/orla), só 3 `access=yes`. Rede Cuca (5 unidades) exige matrícula/atestado (`PENDENTE_VERIFICACAO`). | Parcial | Proteção, Mapas | 7 (2+2+1+2) |
| 5 | Alguma lagoa urbana tem monitoramento aberto para banho? | Banho sem laudo expõe a esgoto | `siafor.fortaleza.ce.gov.br` (DNS); `portal.cogerh.com.br` (sem série urbana); SAPL (**OBSERVADO:** 513 matérias com "lagoa" em 2026; Ind. 499/2026 pede balneabilidade no Opaia). | Não (lacuna) | Chuva, Saúde | 7 (2+2+1+2) |
| 6 | A praia mais própria (Praia do Futuro) concentra mais afogamentos? | Calor eleva fluxo em área de risco | CBMCE/SUPESP (`ce.gov.br/bombeiros/`, `supesp`): **HTTP 403**; TabNet SIM: timeout. Secundário (`PENDENTE_VERIFICACAO`): 542 vidas salvas jan–out/2026 (+48,9% vs 2025), 452 (82,4%) na 1ª CSMAR/Praia do Futuro. | Parcial (403) | Saúde, Clima | 7 (3+1+1+2) |
| 7 | Onde estão parques, praças e areninhas frente à falta de árvore e renda? | Sombra e lazer noturno a pé | OSM/Overpass (ODbL, 29/12/2026): **OBSERVADO/CALCULADO:** 621 `leisure=park` (84,2% fora do NE/orla) e 54 areninhas (90,7% fora do NE/orla). SEUMA (`urbanismoemeioambiente.fortaleza.ce.gov.br/infocidade/parques`, SPA). | Sim (CKAN) | Clima, Mapas | **8** (3+1+2+2) |
| 8 | Praia Acessível e estações da Beira-Mar cobrem domingos e trechos próprios? | Banho assistido para PCDs e idosos | `fortaleza.ce.gov.br` (notícias 404); `fortalezadigital.fortaleza.ce.gov.br` (SPA). Ter–sáb manhã e 2 estações (set/2026): `PENDENTE_VERIFICACAO`. | Parcial | Proteção, Saúde | 6 (2+1+1+2) |
| 9 | Chuveiros e banheiros gratuitos existem fora da Beira-Mar? | Higiene gratuita na orla | OSM/Overpass (ODbL, 29/12/2026): **OBSERVADO:** 3 `shower` (100% Beira-Mar, `fee=no`) e 90 `toilets` (35 `fee=no`). SAPL: 5 matérias em 2026 (Ind. 392 Beira-Mar; Ind. 818 Barra; Req. 3242 Titanzinho). | Parcial | Políticas, Proteção | 6 (2+1+1+2) |
| 10 | Os 7 terminais de integração têm água e ventilação? | Espera diária sob galpões quentes | Sem base aberta. Ind. 878/2026 cita terminais. Report 008 cita 29/248 ônibus com falha no ar (imprensa). | Não | Clima, Políticas | 5 (3+1+0+1) |

*\*Nota = interesse (0–3) + novidade (0–2) + dado bom (0–3) + ligação (0–2).*

## 6. Três escolhidas e a surpresa

**Escolhidas:** **#2 (9)** — refúgios climatizados e horários invertidos; **#3 (8)** — bebedouros na rua x promessas; **#7 (8)** — parques, praças e areninhas frente a renda e árvores. *(Sem o bloqueio 403 na Semace, **#1** vira ponte para chuva/saneamento.)*

**Surpresa:** **o refúgio fecha quando o calor piora.** Com 126 noites anômalas e alertas em dezembro, 48,6% dos espaços culturais públicos concentram-se em 3 bairros centrais/litorâneos, só 2 de 36 bibliotecas com horário abrem domingo e a BECE fechou às 17h no fim de dezembro. Na rua, o OSM soma 17 bebedouros (quase todos em campi), enquanto 8 propostas na Câmara e o Protocolo (tendas só no NC5) expõem a falta de rede pública.

## 7. O que não perseguir agora

- **IBGE MUNIC (Esporte/Cultura/Meio Ambiente):** defasados (2016, 2014, 2002).
- **Lagoas urbanas (#5):** sem série aberta (SIAFOR fora do ar); registrar a lacuna.
- **Terminais (#10):** sem medição pública aberta.

## 8. Fontes que não abriram (29/12/2026)

- `ce.gov.br/semace/boletim-de-balneabilidade/`, `/sema/...`, `/bombeiros/`, `/supesp/`, `dados.ce.gov.br`: **HTTP 403** (WAF).
- `siafor.fortaleza.ce.gov.br`, `sistemas.semace.ce.gov.br`, `portalpnqa.ana.gov.br`, `mapa.cultura.fortaleza.ce.gov.br`: **DNS inexistente**.
- `portaldajuventude.fortaleza.ce.gov.br`: desconexão; `tabnet.datasus.gov.br`: timeout; `api.funceme.br`: erro TLS; `overpass-api.de`: HTTP 406 (usado `overpass.kumi.systems`).

## 9. PEDIDO À FONTE e pedidos a outros temas

- **PEDIDO À FONTE (`dados.fortaleza.ce.gov.br`):** *Parques e Praças Urbanizados*, *Praças de Fortaleza*, *Limpeza de Lagoas* e camadas de areninhas, Cucas, bibliotecas e bebedouros.
- **PEDIDO À FONTE (ObservAÍ / TCE-CE):** equipamentos de lazer e contratos/empenhos 2025–2026 de bebedouros, chuveiros da orla, piscinas da Rede Cuca e Praia Acessível.
- **Pedido a Chuva/Saneamento e Saúde:** cruzar praias impróprias (Oeste/Centro) com canais/doenças hídricas e checar afogamentos (CID W65–W74) no SIM.

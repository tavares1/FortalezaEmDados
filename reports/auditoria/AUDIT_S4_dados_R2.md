# Auditoria R2: frente `dados`

**Veredito:** `APROVADO_COM_RESSALVA` | **Base:** `backup/s4-07-domingos` | **Modelo:** Gemini (construtor: Claude) | **Consulta:** 30/12/2026.

## Rodada 1, testes e saúde

R1–R3, M1–M4 e refúgios foram corrigidos em `fichas.json`, CSVs, `dados.md`, `manifesto.json` e `testar.py` (em `backup/s4-07-domingos`, `010` l. 6 ainda trazia "três fins de semana... 10% a 15%"). **Testes (R4):** `testar.py --plantar` pega 30/30 (dif. máx. 2,1 pp). De 4 erros em cópia, pegou 1 (CSV refúgios); não pegou `131→13` em `dados-avisos.md`, `ao_ar_livre` em `resumo_refugios.json`, "acaso descartado" nem `010`. **Saúde:** OK — sem contagem 1–9 de pessoas, PII ou caminho local.

## Conferência (caminho próprio)

Setores IBGE 2022 + endereços CNEFE sem H3 (2.428.708 moradores), haversine.

| Item | Ficha/report | Meu valor | Status |
| :--- | :--- | :--- | :--- |
| 01 (10/8/sem orla) | 25%/3%; 24%/1%; 16% | 24,4%/4,6%; 23,5%/2,2%; 16,0% | OK |
| 03 (134 UAPS, 1 km/500 m) | 87%(93%/57%); 44% | 86,6%(93,2%/60,7%); 43,8% | OK |
| 04 (44 dom. c/ Carnaval) | 2%–18%, meio 11% | 1,4%–17,4%, meio 10,9% | Ajustar |
| 04 (43 dom. s/ Carnaval) | 7%–18%, meio 11% | 7,4%–17,4%, meio 10,9% | Coerente |
| 04 (sáb+dom: 45 / 5 mut.) | fora | 1,4%–69,4%(H3 69,8%)/~85%; meio 11% | Teto sobe |
| 05 (ter/dom, lista, praças) | 18%(89%); 2%–6%; 7%–25%; 20%; 96% | 17,5%(89,3%); 2,2%–5,7%; 7,0%–25,4%; 19,5%; 96,1% | OK |
| 06 (calor, dom. 15h) | 465 mil; <1%–5%(2–24 mil) | 510 mil(setor); 0,4%–4,9%(2,0–24,8 mil) | OK |
| 15 dom. fonte (Carn.+13+img.) | nomes/contagens | 15/15 HTTP 200, SHA-256 e imagens OK | OK |
| 7 dom. sem lista + 2–3/5 | não achamos/sem nomes | Sem aviso achado (PMF+web) | OK |

## S4-DADOS-04: domingo, Carnaval e anúncio

Trocar fim de semana por domingo baixa o teto (70%/~85%→18%), mas **mantém o meio (11%)**; justifica-se pelos 5 mutirões agendados. Incluir Carnaval (2 postos só vacina/farmácia, sem consulta) conflita com excluir "só vacina" e com o `010`. E "abrem" (`fichas.json`) / "fechado" (`dados.md`) afirmam abertura real, não anúncio.

## Redação exata a mudar (pedido desta auditoria)

- **`fichas.json` (04 `frase`):** *"No domingo, a Prefeitura anuncia poucos postos. Em 44 dos 52 domingos de 2026 achamos aviso com atendimento clínico (6 a 13 dos 134, fora só vacina ou só vacina e farmácia). Nos 43 com nomes, 7% a 18% tinham um anunciado a até 1 km; meio: 11% (com os 2 do Carnaval, 2% a 18%, mesmo meio). Em dia de semana, 87%."*
- **`010-do-calorao-a-chuva.md` (l. 6):** *"No domingo, a conta muda. Nos 43 domingos de 2026 com aviso de atendimento clínico e nomes, 7% a 18% tinham um posto anunciado a até 1 km — 11% no meio (no Carnaval, só 2 abriram para vacina e farmácia, 2%). Em alguns sábados, mutirões abriram muito mais postos, quase sempre com hora marcada ([S4-DADOS-04](../sprint4/dados.md))."*
- **`dados.md` (l. 11):** *"Perto na semana; poucos anunciados no domingo."*
- **`testar.py`:** checar `010`, coluna sábado de `dados-avisos.md` e `ao_ar_livre` em `resumo_refugios.json`.

## Conferência final (versão corrigida)

**Veredito final:** `APROVADO` | **Modelo:** Gemini | **Data:** 30/12/2026.

1. **Regra e conta:** conferidas e corretas em `REGRA_AVISOS.md`, CSVs, `fichas.json`, `dados.md` e `dados-avisos.md` — 44 domingos com contagem (43 com nomes, 6 a 13 postos, 7,4% a 17,6%, meio 11,0%; meu caminho: 7,4% a 17,4%, meio 10,9%), 1 caso à parte (Carnaval, 1,5%) e 7 sem aviso. Exatamente 22 de 43 domingos ficam em 11,0% ou menos.
2. **Cinco avisos vagos (`23/8`, `30/8`, `27/9`, `18/10`, `25/10`):** aceitável incluí-los com marca `atendimento, sem detalhe`; todos separam esses postos dos exclusivos de vacina, e excluí-los (38 domingos) mantém 7,4% a 17,6% e mediana 11,1% (11%).
3. **Textos e testes:** abertura do `010`, `README.md` e os quatro pedidos do laudo foram atendidos; `testar.py --plantar` passou com 41/41 erros pegos (incl. os da R2) e `report 010: OK`.

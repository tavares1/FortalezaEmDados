# Exploração: o caminho da água (Chuva e Saneamento)

> **Etapa superada, guardada como registro.** "Alagados" é área úmida natural, não alagamento, e a conta de 59 mil casas foi abandonada. Vale o report [chuva](../../../../reports/sprint4/chuva.md).

**Consulta:** 29/12/2026. Números **OBSERVADOS**, salvo indicação **CALCULADO** ou **INFERIDO**.

## 1. Pedido e o que ficou de fora

**Pedido:** explicar onde a chuva forte cai, escoa, para e o que carrega (esgoto/lixo) em Fortaleza.
**Fora do pedido:** ~100 mil economias com esgoto na porta sem ligação, 47,96% de água perdida, poços rasos junto a fossas, subnotificação no S2iD e sensor do Rio Cocó parado desde 2022.

## 2. Seis pontos de vista

1. **Morador:** por que o esgoto volta na chuva e espera 46 h por reparo?
2. **Trabalhador na rua:** que vias sem bueiro/calçada viram correnteza em 2 h de chuva?
3. **Quem cuida:** onde há poço raso ou água guardada perto de fossa e canal?
4. **Gestor:** o gargalo é obra nova ou ligar 99.885 economias já com rede?
5. **Visitante:** por que a chuva suja o Setor Oeste e poupa a Praia do Futuro?
6. **Fora do dado:** 1.380 trechos sem caminhão de lixo e 72 mil fossas rudimentares.

## 3. A corrente e 4. O contrário

**Corrente:** solo impermeável, 67,33% sem bueiro, vias sem coleta e ligações cruzadas (chuva no esgoto; esgoto na galeria pluvial) geram extravasamentos, alagamentos, praias impróprias, doenças hídricas e *Aedes* (cheia/seca). Pioram: chuvas curtas fortes e canais sujos. Protegem: *Se Liga na Rede*, canais limpos, coleta comunitária e caixas vedadas.
**Contrário:** cairia nossa hipótese se extravasamentos predominassem onde há bueiros/rede nova, praias não piorassem após chuva >30 mm/24h, ou a queda de 49,6% no registro de canais em 2026 fosse só erro de sistema, sem alta em `ocorrencias-copdc`.

## Dimensionamento do erro do Report 009

O 009 disse não haver dados abertos de alagamento e falta de água. **Erro:** confundiu falha de busca com inexistência — mas os mapas municipais são parciais e antigos:
- **ZEIS (2019, parciais):** no Fortaleza em Mapas (`mapas.fortaleza.ce.gov.br/api/v1/geojson`, lic. não declarada) e CKAN há `ZEIS Lagamar` (`id=428`, **2 polígonos**, UECE/2019), `ZEIS Pirambu` (`id=472`, **13 pontos**, UECE/2019) e `ZEIS Pici - Risco` (`id=508`, **5.433 polígonos**, UFC/2019). Têm 7 anos e não cobrem a cidade.
- **Drenagem/alagados:** `Rede de Drenagem` (`id=661`, SEINF/2020; CKAN `rede-drenagem-fortaleza`, GFDL) e **IDE-SEFIN WFS 2023** (`geoserver.sefin.fortaleza.ce.gov.br`, **CC BY 4.0**, GeoJSON): **1.981** `ALAGADOS_2023`, **775** `CANAL_2023`, **2.185** `VALA_DRENO_2023`, **122** `CALHA_DRENAGEM_2023`.
- **Defesa Civil:** `ocorrencias-copdc` (CKAN, CC BY) existia, mas caiu em "outro assunto" na Sprint 3.
- **Acerto do 009:** segue sem mapa aberto de **falta de água** (Cagece/ARCE).

## 5. Candidatas (fontes testadas em 29/12/2026)

| Pergunta | Por que importa | Fonte, período, formato e licença | Responde? | Liga com | Nota |
| :--- | :--- | :--- | :---: | :--- | :---: |
| **1. Por que ~100 mil economias com esgoto na porta não ligam e quanto vai à galeria pluvial?** | Explica extravasamentos e praias sujas sem nova obra. | SINISA Esgoto 2023 (mun., XLSX/ZIP, CC BY-ND 3.0); Censo 2022 SIDRA 6805 (mun./setor, JSON/CSV, lic. `PENDENTE_VERIFICACAO`); Se Liga `id=722` (2023, GeoJSON). | Sim | Água/lazer, Saúde, Gasto | **10** |
| **2. Onde faltam bueiros, calçadas e canais junto a baixa renda e sem árvore?** | Risco composto (calor+chuva) na grade H3. | Censo 2022 SIDRA 6591 + setores; IDE-SEFIN WFS 2023 (CC BY 4.0); CKAN drenagem/COPDC (PEDIDO). | Sim | Clima, Saúde, Mapas | **9** |
| **3. Chuva curta (>50 mm) causa alagamentos e praias impróprias até em ano seco?** | Seca não dispensa drenagem. | Funceme `postos.zip` (1974–2026, CSV) + `api1.funceme.br` (22 PCDs ativas 2024–26, JSON, lic. ñ loc.); Cemaden `getJson2.php` (dez/26, JSON); COPDC + Semace (PEDIDO). | Parcial | Clima, Água/lazer, Saúde | **9** |
| **4. Com 47,96% de perda na rede e 72,7 mil poços, onde falta água ou há risco sanitário?** | Liga perda hídrica a dengue e poço raso a fossa. | SINISA Água 2023 (mun., XLSX/ZIP); Censo 2022 SIDRA 6804 (mun./setor). | Parcial | Saúde, Proteção | **8** |
| **5. Por que limpezas de canais caíram 49,6% em 2026 com 55 prazos vencidos?** | Risco imediato para 2027. | Observatório (`observatorio.fortaleza.ce.gov.br/riscos-climaticos/recursos-hidricos`, 2025–26, HTML, interno); TCE/SIM (PEDIDO). | Sim (c/ TCE) | Gasto, Saúde | **8** |
| **6. Onde o caminhão de lixo não entra, há acúmulo em canais e bueiros?** | Coleta difícil entope drenagem. | Censo 2022 SIDRA 6591/6892; Mapas `id=55` (SCSP 2026, GeoJSON); CKAN `pontos-lixo-fortaleza` (PEDIDO). | Sim | Saúde, Proteção | **8** |
| **7. O mapa SGB (2012) caducou e por que o S2iD quase não vê Fortaleza?** | Evita mapa velho; expõe subnotificação. | SGB RIGEO (`rigeo.sgb.gov.br/handle/doc/18950`, abr/2012; `doc/24910`, 2024 só 2 áreas); S2iD CSV (1991–2025, ago/26). | Sim | Gasto, Mapas | **7** |
| **8. Fortaleza perdeu lagoas e alagados entre 2016 e 2023?** | Menos espelho d'água agrava cheias. | IDE-SEFIN WFS (CC BY 4.0): `LAGO_LAGOA_2023` (717) vs `2016` (575); `ALAGADOS_2023` (1.981) vs `2016` (1.102) — checar área. | Sim | Clima, Água/lazer, Mapas | **7** |

*Nota (0–10): interesse (0–3) + novidade (0–2) + dado bom (0–3) + ligação (0–2).*

## Primeiros números (endereços exatos)

- **Esgoto:** Censo 2022 (`servicodados.ibge.gov.br/api/v3/agregados/6805`): **71,72%** (616.849/860.139) em *"rede geral, pluvial ou fossa ligada à rede"*; **243.290 (28,28%)** fora (**72.361** fossa rudimentar, **12.727** rio/lago/mar, **6.851** vala). SINISA 2023/Cagece (`gov.br/cidades/pt-br/acesso-a-informacao/acoes-e-programas/saneamento/sinisa/resultados-sinisa/SINISA_ESGOTO_Planilhas_2023_v2.zip`): **64,87%** (`IES0005`) em rede coletora — brecha de **6,85 p.p. (~59 mil domicílios, CALCULADO)** sugerindo esgoto na galeria pluvial (**INFERIDO**). Há **82.093 ligações / 99.885 economias factíveis** sem conexão (`GTE0005`/`GTE0014`) e **47.504 extravasamentos** (`GTE3001`, reparo **46,09 h**, `IES3002`). Em `Se Liga na Rede` (`id=722`, 2023), 34 setores da Zona Oeste somam **~3.554 imóveis factíveis** em ~12.163 (**29,2%, CALCULADO**).
- **Água:** SINISA 2023 (`SINISA_Resultados_Ref2023.zip`): **98,16%** pop. atendida (`IAG0001`), **47,96% de perdas** (`IAG2013`), **0% macromedição** (`IAG2003`), `IAG0004` bloqueado (*Regra 2*). Censo 2022 (`agregados/6804`): **90,74%** rede geral, **72.674 (8,45%)** poço (**11.646** raso/cacimba), **6.026** sem canalização.
- **Entorno/lixo (`agregados/6591`, `6892`):** de 2.421.758 moradores, **1.630.570 (67,33%)** sem bueiro, **270.574 (11,17%)** sem calçada, **150.024 (6,19%)** sem pavimento, **348.858 (14,40%)** sem acesso de caminhão (38.783 domicílios em caçamba; 2.391 baldio).
- **Chuva/desastres:** Funceme (`cdn.funceme.br/calendario/postos/postos.zip`, 1974–2026): **19 dias ≥50 mm em 2024** (pico **215,1 mm**, 11/02/2024, Pici), **17 em 2025** (178,2 mm), **16 em 2026** (110,0 mm). Cemaden (`resources.cemaden.gov.br/graficos/interativo/getJson2.php?uf=CE`): 12 estações (9 ativas dez/2026); **Rio Cocó (`id=6665`) parado desde 15/06/2022**. S2iD (`atlasdigital.mdr.gov.br/arquivos/2026/BD_Atlas_1991_2025_v1.1_2026.08.06_Consolidado.csv`): **8 registros** em 35 anos (único reconhecido: seca 2017, 1,11 mi afetados; **0 em 2024–2025**).

## 6. Escolhidas, surpresa e 7. Não perseguir

- **Escolhidas:** **#1** (10), **#2** (9) e **#3** (9).
- **Surpresa:** **99.885 economias** com esgoto pronto sem ligação (`GTE0014`), **47,96% de água perdida**, **zero registros no S2iD em 2024** (215 mm/dia) e sensor do Rio Cocó parado há 4 anos.
- **Não perseguir:** **INMET e ANA Telemetria** (zero estações em Fortaleza); **ZEIS 2019/SGB 2012** como retrato atual; **previsão de enchente**.

## Fontes que não abriram e PEDIDO À FONTE

- **Bloqueio/token:** **Semace** (`ce.gov.br/semace/boletim-de-balneabilidade/`, `semace.ce.gov.br`, WAF `403` + TLS); **Cemaden PED** (`sws.cemaden.gov.br/PED/rest/`, `400` token) e **ANA HidroWeb REST** (`snirh.gov.br/hidroweb/rest/api/`, `401` token — abertos: `getJson2.php`, `download_form.php`, `api1.funceme.br`); **SISAGUA** (`dadosabertos.saude.gov.br`, timeout).
- **PEDIDO À FONTE — CKAN (`dados.fortaleza.ce.gov.br`):** metadados/amostras (ver PII) de `ocorrencias-copdc`, `rede-drenagem-fortaleza`, `pontos-lixo-fortaleza`, `meio-ambiente-canais`, `meio-ambiente-valas-e-drenos`, `limpeza-publica-limpeza-de-lagoas`, `nucleo_insalubridade`.
- **PEDIDO À FONTE — Água/Lazer:** série Semace para cruzar com chuva 24h/72h e *Se Liga na Rede*.
- **PEDIDO À FONTE — Políticas/TCE e ObservAÍ:** gastos de canais/drenagem (2024–2026) e saneamento no ObservAÍ.

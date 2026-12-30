# Exploração — Clima e calor: o calor que a pessoa sente

> **Etapa superada, guardada como registro.** A queda de 12% no vento não se confirmou no aeroporto. Vale o report [calor](../../../../reports/sprint4/calor.md).

> **Consulta:** 29/12/2026. **Escopo:** além do [Report #005](../../../../reports/005-calor-e-el-nino.md) (ar/El Niño). **Regra:** ar, sensação térmica, TSM e superfície são grandezas distintas. **Siglas:** OBS (observado), CALC (calculado), INF (inferido), lic. pend. (licença a confirmar).

## 1. O pedido em uma frase e o que ficou de fora

Investigar o calor vivido em Fortaleza (casa, noite, escola, ônibus, trabalho, luz, mar e saúde). **Ficou de fora:** (a) queda dos alísios e barreira da verticalização; (b) lares sem geladeira (água fria/insulina); (c) pico elétrico noturno.

## 2. Seis pontos de vista

- **Quem mora:** com noite abafada e quarto cheio, quem dorme sem ar e quanto pesa a luz?
- **Quem trabalha na rua:** quantos ficam horas ao sol sem pausa obrigatória nem água?
- **Quem cuida:** crianças em salas sem ar e idosos sem geladeira ou sós têm proteção real?
- **Quem decide:** contar "escola com ≥1 sala climatizada" reflete o risco vivido?
- **Quem visita:** mar mais quente reduz a brisa na orla e piora terminais?
- **Quem não aparece:** ambulantes, entregadores informais e casas precárias sem medição interna.

## 3. A corrente

**Antes:** Atlântico aquecido (TSM/TSA), vento mais fraco, verticalização e moradia densa. **Durante:** sensação noturna alta, salas/ônibus quentes, trabalho ao sol. **Depois:** sono pior, gasto elétrico maior (ou restrição), desidratação e risco maior de internações (renais, pediátricas, cardiorrespiratórias). **Piora:** baixa renda, >2 moradores/dormitório, trajeto longo, pouca sombra. **Protege:** ventilação cruzada, água potável, escola/ônibus climatizados, Tarifa Social e pausas ao sol.

## 4. O contrário

O que derrubaria a hipótese: (a) queda do vento no ERA5 não aparecer no aeroporto SBFZ (artefato); (b) salto elétrico noturno vir só de crescimento/MMGD; (c) internações cardiovasculares não subirem no calor — como em [PLOS GPH 2026](https://doi.org/10.1371/journal.pgph.0005294) (maior risco no frio ≤19 °C). Onde testar: METAR SBFZ (IEM), EPE/ONS sem tendência e SIH/SIM local com Saúde.

## 5. Perguntas candidatas (fontes abertas em 29/12/2026)

*Nota (0–10): interesse (0–3) + novidade (0–2) + dado bom (0–3) + história (0–2).*

| # | Pergunta | Por que importa | Fonte testada (endereço, período, detalhe, atualização, formato, licença) e amostra | Resp.? | Liga com | Nota |
| :--- | :--- | :--- | :--- | :---: | :--- | :---: |
| 1 | **Mar quente e vento fraco explicam as noites abafadas de nov–dez/2026?** | Testa resíduo (+0,50 °C) do 005 | [Open-Meteo Marine](https://marine-api.open-meteo.com/v1/marine?latitude=-3.65&longitude=-38.45) (nov/22–28/12/26, −3,65/−38,45, JSON, CC BY 4.0): TSM **28,82 °C** nov, **29,11 °C** dez/26 (+1,22 °C vs dez/25, OBS). [NOAA TSA](https://psl.noaa.gov/data/correlation/tsa.data) (1948–out/26, TXT, dom. público): **+0,72 °C** out/26 (vs +0,12 °C jul). [ERA5](https://archive-api.open-meteo.com/v1/archive?latitude=-3.75&longitude=-38.50) (até 22/12/26, CC BY 4.0): sensação mín. nov–dez **29,99 °C** (+1,72 °C vs 2016–25), vento **16,09 km/h** (vs 18,33, CALC). | Sim | Água, Saúde | **9** |
| 2 | **Quantas salas de aula têm climatização (além de "≥1 sala/escola")?** | Expõe distância entre anúncio e sala | [INEP Censo Escolar 2024](https://download.inep.gov.br/dados_abertos/microdados_censo_escolar_2024.zip) (atual. 08/07/26, CSV/ZIP 33,8 MB, lic. pend.; [2025](https://download.inep.gov.br/dados_abertos/microdados_censo_escolar_2025_.zip) 537 MB, 31/07/26): Fortaleza (`2304400`), municipal (321 escolas, 227.011 matr.): **65,7%** ≥1 sala climatizada, **11,5%** (37) 100%, **só 23,2% das salas (1.293/5.567)** climatizadas; estadual 46,3% (877/1.893); privada 48,3% (4.992/10.336) (OBS/CALC). | Sim | Políticas, Social | **9** |
| 3 | **Quanto tempo o morador passa no calor do ônibus e da rua até o trabalho?** | Mostra desigualdade na exposição | IBGE Censo 2022 ([10330](https://servicodados.ibge.gov.br/api/v3/agregados/10330/metadados), [10331](https://servicodados.ibge.gov.br/api/v3/agregados/10331/metadados), Fortaleza, JSON, lic. pend.): de 802.040 ocupados (≥3 d/sem), **235.080 (29,3%)** usam ônibus (77,2% >30 min; **36,0% >1h** só ida), 110.372 a pé, 57.160 bike, 114.952 moto (**64,5%** fora de carro). >1h: **20,2%** (1/4–1/2 SM) vs **6,0%** (>5 SM; 3,4×; CALC). | Sim | Social, Políticas | **9** |
| 4 | **O calor noturno já eleva o consumo residencial e o pico elétrico da madrugada?** | Liga calor à conta de luz e à rede | [EPE Consumo](https://www.epe.gov.br/sites-pt/publicacoes-dados-abertos/dados-abertos/Documents/Dados_abertos_Consumo_Mensal.xlsx) (CE, jan/04–out/26, atual. 23/12/26, XLSX, lic. pend.): jan/26 = **553.037 MWh** (145,4 kWh/UC); set/26 **+7,8%** vs set/25. [ONS Carga Horária](https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/curva-carga-ho/CURVA_CARGA_2026.csv) (NE, até 28/12/26, atual. 29/12/26, CSV, CC BY): 21h–02h em dez/26 = **17.377 MWmed** (+20,4% vs dez/25; +8,6% vs tarde; descontar MMGD). | Parcial (UF/NE) | Social, Gasto | **8** |
| 5 | **Quantos lares dormem adensados e sem meios básicos de alívio térmico?** | Mede vulnerabilidade noturna em casa | IBGE Censo 2022 ([9933](https://servicodados.ibge.gov.br/api/v3/agregados/9933/metadados), Fortaleza, JSON): **110.813 (12,9%)** têm >2 moradores/dormitório (**27.325; 3,2%** >3). PNADC 2025 ([6677](https://servicodados.ibge.gov.br/api/v3/agregados/6677/metadados), Fortaleza, 2016–25): **~22 mil (2,3%)** sem geladeira (OBS/CALC). | Sim | Social, Saúde | **8** |
| 6 | **Quem tem ar-condicionado e ventilador em Fortaleza e quanto gasta de luz por renda?** | Separa quem consegue se resfriar em casa | [IBGE POF 2017–2018](https://ftp.ibge.gov.br/Orcamentos_Familiares/Pesquisa_de_Orcamentos_Familiares_2017_2018/Microdados/Dados_20230713.zip) (atual. 13/07/23, ZIP 146 MB, >50 MB só registrado, lic. pend.): Quadro 10 traz ar, ventilador e luz por capital/renda (base 2018). | Parcial (2018) | Social, Políticas | **7** |
| 7 | **Quantos trabalham ao sol e qual a carga térmica ocupacional?** | Dimensiona público de pausas/água (NR-15/21) | IBGE PNADC ([5434](https://servicodados.ibge.gov.br/api/v3/agregados/5434/metadados), CE, 2012–3º trim/26, JSON): Construção **320 mil (8,7%)**, Transporte **171 mil (4,6%)**, Agro/pesca **316 mil (8,6%)**, Comércio **724 mil (19,6%)** (OBS). Falta recorte municipal e IBUTG aberto. | Parcial (UF) | Social, Saúde | **7** |
| 8 | **O que estudos provam sobre internações e mortes por calor no Nordeste/Fortaleza?** | Evita alegações sem prova e guia Saúde | [EuropePMC](https://www.ebi.ac.uk/europepmc/webservices/rest/search) (OA/CC BY): [Zhao et al. 2020](https://doi.org/10.1371/journal.pmed.1003369) (1.814 cidades BR, 2000–15, 49M intern.): +5 °C eleva internações em **+5,1%** (menor renda) vs **+2,6%** (alta); **+9,9%** (0–19 anos); **+9,6%** (renais). [PLOS GPH 2026](https://doi.org/10.1371/journal.pgph.0005294) acha maior risco cardiovascular no frio (≤19 °C). | Parcial | Saúde | **7** |
| 9 | **O vento enfraqueceu em Fortaleza ou é efeito de verticalização/modelo?** | Testa se a cidade perde brisa natural | [ERA5](https://archive-api.open-meteo.com/v1/archive?latitude=-3.75&longitude=-38.50) (nov–dez: 19,06 km/h em 2020 → **16,09 km/h** em 2026) + [USP/UFC](https://doi.org/10.11606/d.16.2010.tde-10012011-111509) (OA) sobre barreira de prédios. Falta checar anemômetro SBFZ (IEM). | Sim (com SBFZ) | Dados/Mapas, Políticas | **8** |

## 6. Três escolhidas e a surpresa mais promissora

**Escolhidas:** **#1** (mar quente + vento fraco, nota 9), **#2** (salas climatizadas, nota 9) e **#3** (tempo no ônibus/rua por renda, nota 9).

**Surpresa:** No Censo Escolar 2024 (INEP), **65,7%** das escolas municipais tinham ≥1 sala climatizada (métrica análoga aos "92%" da imprensa em 2026), mas **só 23,2% das salas (1.293/5.567)** eram climatizadas e **11,5%** das escolas tinham 100% (OBS): contar escolas oculta 3 em 4 salas sem ar. *(Bônus físico: TSM costeira bateu 29,11 °C em dez/2026 com vento 12% menor no ERA5 — pista para o resíduo do 005, INF até checar SBFZ.)*

## 7. O que não perseguir agora

- **Medição interna residencial:** sem rede aberta de sensores em Fortaleza.
- **Mortalidade atribuível própria:** exige séries diárias SIM/SIH (tema Saúde), indisponíveis hoje.
- **ANEEL municipal (Tarifa Social/cortes):** falha TLS no servidor.

## Pedidos a outras frentes e fontes que não abriram

- **PEDIDO À FONTE (`dados.fortaleza.ce.gov.br` / ObservAÍ / TCE):** (1) frota de ônibus com ar ativo e vistorias Etufor (2025–2026); (2) cadastro/gasto SME por **sala** climatizada (2025–2026) para atualizar o Censo Escolar 2024.
- **Não abriram (29/12/2026):** `dadosabertos.aneel.gov.br` (SSL/TLS); `coastwatch.pfeg.noaa.gov/erddap` (timeout); `marinha.mil.br/chm/dados-do-goos-brasil/pnboia` (403) e `api.pnboia.mar.mil.br` (DNS); `tabnet.datasus.gov.br` e `opendatasus.saude.gov.br` (timeout); `procelinfo.com.br/resultadospph2019/` (DNS); `monitoributg.fundacentro.gov.br` (shell SPA 558 B, sem API).

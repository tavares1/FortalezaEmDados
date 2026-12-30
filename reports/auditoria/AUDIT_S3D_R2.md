# Laudo de Reauditoria de Dados: Sprint 3, Frente S3-D (Rodada 2, final)

> **Nota do coordenador (29/12/2026), sobre o achado N2:** a redação sugerida neste laudo não foi usada. Conferimos a Figura 10 do Plano da SMS (pág. 34 do PDF): a curva do limite é a mesma de 2022 a 2025, e em 2022 a incidência passa dele nas semanas 22 e 23 e, por pouco, na 24. O texto da pág. 33 do mesmo Plano diz que isso não ocorreu em nenhuma semana. O report 007 registra a contradição. O resto do laudo não mudou.

> **Papel:** Equipe de Auditoria de Dados (independente).
> **Data:** 29/12/2026.
> **Objeto:** [`reports/007-chuva-e-dengue-2027.md`](../007-chuva-e-dengue-2027.md), [`reports/facts/propostas/S3D.md`](../facts/propostas/S3D.md), `scripts/sprint3/d_dengue/` e `data/sprint3/d_dengue/`.
> **Rodada 1:** [`AUDIT_S3D.md`](AUDIT_S3D.md) (`REPROVADO`, 4 bloqueantes).
> **Limite de independência:** quem construiu a S3-D é um agente Claude, e quem assina esta rodada também é (sessão nova, sem participação na construção). A rodada 1 foi feita por outro modelo (Gemini). Modelos iguais podem repetir o mesmo erro. A seção 8 lista 5 verificações que vale repetir com um modelo diferente.
> **Veredito geral:** **`APROVADO_COM_RESSALVA`**. Nenhum bloqueante no trabalho da S3-D. Há 3 ajustes relevantes de texto, 1 lacuna relevante de teste e 5 menores. Fora da S3-D, há **1 impedimento de commit**: o laudo da rodada 1 contém nome de usuário (item 7).

## 1. Vereditos por item

| Item | Veredito | Resumo |
| :--- | :---: | :--- |
| 1. B1, vazamento e atraso | `APROVADO_COM_RESSALVA` | Sem vazamento. Números reproduzidos. Os 36% supõem dado completo em 2 semanas, e não é o que a base mostra (N1) |
| 2. B2, El Niño e chuva | `APROVADO_COM_RESSALVA` | Tudo reproduzido. A troca de regra se justifica, mas o texto não diz que ela fortaleceu o resultado (N4) |
| 3. B3, falsa segurança | `APROVADO_COM_RESSALVA` | Risco resolvido. A comparação com 2022 mistura limites de anos diferentes (N2) |
| 4. B4, testes | `APROVADO_COM_RESSALVA` | 7 de 7 e 19 de 19. Os 4 erros antigos são pegos. Os 6 novos passaram por `checar()` (N3) |
| 5. Contestações | `APROVADO` | As 3 têm razão |
| 6. R1 a R5 e M1 a M5 | `APROVADO` | Todos tratados |
| 7. Direito de uso e privacidade | `APROVADO_COM_RESSALVA` | S3-D limpa. O laudo da rodada 1 não pode ir ao git como está |
| 8. Coerência com 005 e 008 | `APROVADO` | Sem contradição |
| 9. Clareza do resumo | `APROVADO_COM_RESSALVA` | Compreensível; as ressalvas são N1, N2 e N5 |
| 10. Fatos | ver seção 7 | 20 fatos: 18 `AUDITADO`, 2 `CONTESTADO` até o ajuste de redação. Nenhum liberado |

**Como verifiquei.** Reescrevi do zero o modelo, a chuva, as probabilidades e os erros plantados, sem importar as funções de cálculo do construtor. Só `checar()`, que é o objeto do teste, foi chamado, em cópia fora do repositório.

## 2. Achados novos

Nenhum é bloqueante: nenhum muda o sentido de uma conclusão nem cria risco à saúde pública.

### [N1] "36% esperando 2 semanas" supõe um dado que ainda não está completo
- **Gravidade:** relevante. **Local:** report 007, seção 3 (tabela e "O ganho realista é de 27% a 36%"); `NOVO-S3D-20`; `atraso()` em `03_analisar.py`.
- **Evidência:** `espera 2 sem` usa a série final, 100% digitada. Mas a curva que o próprio report usa mostra 5% na SE 50 (a última publicada), 35% na 49, 49% na 48, 72% na 47 e 85% na 46. Duas semanas antes da última publicada, só metade está digitada. Combinei a espera com a digitação parcial:

| O que se usa | Suposição do report | Contagem crua, com a digitação de 2026 | Estimativa do InfoDengue, com erro simulado |
| :--- | ---: | ---: | ---: |
| Casos de 2 semanas antes da última publicada | 35,7% | **10,1%** (IC 95%: -5,6 a 23,6), com 49% digitado | **31% a 33%** |
| Casos de 4 semanas antes da última publicada | 26,9% | **25,8%** (15,5 a 35,0), com 85% digitado | **26%** |

- Se a conta partir da SE 51, a última já encerrada na data da coleta, a digitação é menor: 72% com 4 semanas de espera (ganho de 22,5%) e 35% com 2 semanas (12,5% **pior** que a média). O valor de 27% quase se mantém, entre 22% e 27%. O de 36% só vale se o dado de 2 semanas já estivesse completo.
- **Origem:** a rodada 1 pediu essa faixa de 27% a 36%. O erro é também da auditoria. A lição prática (usar casos estimados) continua certa e fica até mais forte.
- **Limite desta conta:** a curva de digitação vem de um só retrato, no fim de dezembro.
- **Redação sugerida, tabela** (trocar as duas primeiras linhas):
  - `| **Casos de 4 semanas atrás, quase completos** | **27%** (17% a 35%) |`
  - `| Casos de 2 semanas atrás, se já estivessem completos | 36% (26% a 43%) |`
  - `| Casos de 2 semanas atrás, com metade digitada (situação de dezembro de 2026) | 10% (6% pior a 24% melhor) |`
- **Redação sugerida, conclusão:** "**O ganho realista fica entre 22% e 27% com casos de quatro semanas atrás.** Com a estimativa do InfoDengue, a simulação dá de 31% a 42%. Os 36% e os 47% supõem dados completos, o que não acontece na hora. O atraso foi simulado a partir das últimas semanas de 2026, porque não achamos versões antigas da base."
- **Redação sugerida, `NOVO-S3D-20`, valor:** "27% (17% a 35%) com casos de 4 semanas atrás; 36% (26% a 43%) com casos de 2 semanas atrás, só se já estivessem completos". **Observação, acrescentar:** "Com a digitação parcial de dezembro de 2026, o ganho com 4 semanas fica entre 22% e 27%, e o de 2 semanas cai para cerca de 10% ou menos."

### [N2] A comparação com 2022 mistura o limite de 2026 com o limite de 2022
- **Gravidade:** relevante. **Local:** resposta curta 3; seção 1, "O limite da SMS"; `NOVO-S3D-04`.
- **Evidência:** o texto fala do limite de 2026 ("esse limite") e diz que ele "não foi superado nem em 2022". O Plano da SMS (págs. 33 e 34) afirma outra coisa: em cada ano de 2022 a 2025, a incidência não alcançou o limite **do diagrama daquele ano**. Refiz a conta com os confirmados do SIMDA e a população usada pelo projeto: em 2022, **5 semanas passariam do limite de 2026** (SE 20, 22, 23, 24 e 25). Na SE 22 foram 50,1 por 100 mil, para um limite de 44,7.
- **Efeito:** o erro puxa para a cautela, não para a falsa segurança. Mesmo assim, a frase é incorreta e está no resumo.
- **Redação sugerida, resposta 3** (trocar a segunda frase): "Só que esse aviso demora a disparar: em 2022, ano com 17.702 casos confirmados, a SMS também não registrou nenhuma semana acima do limite daquele ano."
- **Redação sugerida, seção 1** (trocar o segundo item): "O limite é recalculado a cada ano. O Plano da SMS (págs. 33 e 34, Figura 10) diz que o limite de cada ano não foi alcançado em nenhuma semana de 2022 a 2025."
- **Redação sugerida, `NOVO-S3D-04`, valor:** "0 de 49. O limite de 2026 chega a 52,1 por 100 mil. Em 2022, com 17.702 confirmados, o limite daquele ano também não foi alcançado, segundo a SMS".

### [N3] Seis erros novos passam pela checagem dos brutos
- **Gravidade:** relevante. **Local:** `checar()` e `conciliar()`.
- **Evidência:** ver a tabela da seção 4. Conferi à parte os números entregues que esses erros atingiriam, e **estão corretos**. A falha é de proteção para as próximas coletas.
- **Correção sugerida:** em `conciliar()`, trocar a faixa `0.7 a 1.5` por `0.9 a 1.1` de 2011 em diante (a razão real vai de 0,984 a 1,057) e manter a faixa larga só em 2010 (1,358). Acrescentar âncoras para o DENV-3, os níveis das semanas 21 a 23, a chikungunya e a classe de 1966 no GHCN. Acrescentar que o estimado das 3 últimas semanas é maior que o registrado.
- **Redação sugerida, report, "Testes"** (acrescentar): "A segunda auditoria plantou outros seis erros, e a checagem dos arquivos brutos não viu nenhum. Os números atingidos foram conferidos à parte e estão certos."

### Menores
- **[N4] A troca de regra não diz o seu efeito.** Local: seção 2, "Regra principal". Trocar "Não foi escolhida pelo resultado: as outras regras estão na tabela seguinte." por: "**A regra mudou depois da primeira auditoria.** A versão anterior usava só dezembro a fevereiro e dava 5 de 7. A nova inclui 1966 e 2010, dois anos secos, e o resultado ficou mais forte: 7 de 9. Por isso, veja também as outras regras na tabela." Acrescentar à tabela: `| Maior ONI de 1,6 ou mais | 5 de 7 | 9% |`.
- **[N5] Motivo do atraso.** Local: resposta curta 3. O diagrama soma confirmados e prováveis, então o atraso não vem só da confirmação. Trocar "O dado também chega com atraso, porque a confirmação demora." por: "Os números das últimas semanas ainda vão mudar, porque o registro e a confirmação demoram."
- **[N6] `NOVO-S3D-12`, observação.** "Até 53% em outras" não bate com a tabela do report, que traz 75% no posto Água Fria. Trocar por "e até 75% em outras (um só posto, 3 eventos)".
- **[N7] Data da informação sobre a Qdenga.** Trocar "O plano de 2026 da SMS a mantém na rede." por: "O plano da SMS, com dados de janeiro de 2026, a mantém na rede." A frase em negrito que vem depois fica como está.
- **[N8] Chance por acaso.** O report já avisa que ela não desconta o número de regras testadas. Repetir isso logo abaixo da tabela: "Essas chances não descontam o fato de termos testado várias regras. Os 2% não são prova."

## 3. Item 1: vazamento e ganho com atraso

**Não encontrei vazamento.** A climatologia sai só dos anos de treino. As linhas cuja origem cai no ano de teste são retiradas. A penalidade é escolhida dentro do treino. Minha versão, escrita à parte, dá o mesmo resultado:

| Medida | Report | Meu cálculo (IC 95%) |
| :--- | ---: | ---: |
| Clima + época contra época | 1,6% pior | -1,59% (-3,0 a -0,1) |
| O mesmo, só com anos anteriores | 2,3% pior | -2,33% (-4,7 a 0,7) |
| Clima somado aos casos recentes, 4 semanas | 0,3% pior | -0,25% (-2,0 a 0,9) |
| Teto, dado completo | 47% | 46,8% (37,3 a 54,2) |
| Espera de 2 semanas, dado completo | 36% | 35,7% (25,9 a 43,6) |
| Espera de 4 semanas, dado completo | 27% | 26,9% (17,1 a 35,1) |

- Usando só anos anteriores, as esperas de 2 e 4 semanas dão 35,7% e 27,8%. O resultado não depende de usar anos futuros no treino.
- **O texto diz que o atraso é simulado?** Sim, na seção 3 e em `NOVO-S3D-20`. O que falta dizer é que os 36% supõem dado completo (N1).

## 4. Itens 2 e 4: chuva e testes

**Números da chuva: todos conferem.** Média de 1.080,4 mm; terços em 959,5 e 1.161,0 mm; GHCN com 25 estações, média de 1.018,3 mm e sem 1961; taxa-base de 30 em 75; correlação de -0,245.

| Regra | Secas | Chance por acaso | No report? |
| :--- | :---: | ---: | :---: |
| Maior ONI de 1,5 ou mais | 7 de 9 | 1,8% | sim |
| 1,4 / 1,8 / 2,0 | 8 de 10 / 4 de 6 / 2 de 3 | 0,8% / 17,0% / 35,0% | sim |
| Nov-jan de 1,5; dez-fev de 1,5; dez-fev de 1,8 | 6 de 8 / 5 de 7 / 2 de 4 | 4,1% / 8,6% / 52,7% | sim |
| Só Funceme | 4 de 6 | 16,0% | sim |
| Pici / Castelão / Água Fria | 3 de 5 / 3 de 5 / 1 de 3 | 18,2% / 26,9% / 75,1% | sim |
| Acima de 1,50 (tira só 2010) | 6 de 8 | 4,1% | não |
| 1,6 ou mais | 5 de 7 | 8,6% | não |
| 1,9 ou mais | 2 de 4 | 52,7% | não |

- **A troca de regra se sustenta?** Sim. Medir o maior valor do episódio é usual, foi a rodada 1 que apontou a falta de 1966 e 2010, e a frente S3-B usa os mesmos nove eventos. Mas o resultado ficou mais forte depois da troca, e isso precisa estar escrito (N4). A frase "não foi escolhida pelo resultado" não pode ser verificada por um leitor.
- **A mistura de fontes distorce 1958, 1966 e 1973?** Não. Os três são secos pelo terço da GHCN de 1951 a 1976 (772 mm), pelo da GHCN desde 1920 (883 mm) e pelo da Funceme (959 mm). O caso mais próximo do corte é 1966: 749 mm, o 8º mais seco de 25. Mudei a escala da GHCN de -20% a +20% e usei o terço da Funceme: segue 7 de 9. O que muda é a chance por acaso, que vai de 2,3% a 8,3%. Nos anos em comum (1974 a 1976), a GHCN mede de 3% a 7% a mais que o posto da Funceme.

**Testes:** 7 de 7 reais e 19 de 19 plantados, em 15 segundos, em paralelo e sem deixar nenhum de fora. A repetição dá 5 arquivos idênticos byte a byte.

| Erro plantado pela auditoria, com código próprio | `checar()` |
| :--- | :---: |
| Rodada 1: diagrama de 2026 zerado | pego |
| Rodada 1: InfoDengue 2026 com +50% | pego |
| Rodada 1: sinal do ONI de dez-fev de 2024 invertido | pego |
| Rodada 1: casos deslocados 2 semanas | pego |
| Novo: DENV-1 e DENV-3 trocados na tabela de sorotipos | **passou** |
| Novo: níveis de alerta de 2026 todos verdes | **passou** |
| Novo: estimados das SE 47 a 50 iguais aos registrados | **passou** |
| Novo: InfoDengue 2022 com +40% | **passou** |
| Novo: chuva de 1966 na GHCN multiplicada por 1,5 | **passou** (ver nota) |
| Novo: chikungunya de 2017, confirmados clínicos pela metade | **passou** |

Nota: `t_recontagem` exige 7 de 9 em `resultados.json`. Ele deve acusar o caso de 1966 se o cálculo for refeito; não executei esse caminho.

## 5. Item 3 e item 5: falsa segurança e contestações

**Resposta curta 3.** Já não dá falsa segurança. Diz logo no título que "isso não é sinal de segurança", cita o sinal laranja (conferi as SE 21, 22 e 23, nível 3), a epidemia no Ceará e a origem estadual do número. Faltam N2 e N5.

| Contestação do construtor | Veredito | Evidência |
| :--- | :---: | :--- |
| (a) O diagrama usa "confirmados + prováveis" | **Construtor com razão** | A página traz "Dados confirmados + prováveis até Semana Epidemiológica: 49". A rodada 1 errou ao dizer que o diagrama mede só confirmados |
| (b) ONI de dez-fev de 1966 é 1,24 | **Construtor com razão** | O arquivo da NOAA traz `DJF 1966 27.61 1.24`. O 1,38 da rodada 1 estava errado |
| (c) Situação da Qdenga até o fim de 2026 | **Construtor com razão** | O Plano da SMS (pág. 72) sustenta público e início em maio de 2024. Não há ato oficial de dezembro arquivado |

- **Sobre (a), o teste é coerente?** Sim, porque ele não compara só com confirmados. Até a SE 38, compara com os confirmados: a maior diferença é de cerca de 0,4 por 100 mil. Nas SE 39 a 49, compara com os prováveis do InfoDengue. Isso combina com casos antigos já encerrados e casos recentes ainda em aberto: na SE 44, o diagrama marca 2,4, os confirmados 0,58 e os prováveis 2,13.
- **Sobre (c):** duas reportagens, de [15/12/2026](https://portalcanaa.com.br/saude/dengue-no-verao-vacina-do-sus-e-para-10-a-14-anos-veja-como-se-proteger-do-mosquito/) e [28/12/2026](https://www.bra1.com.br/geral/id-760804/dengue_860_mil_casos_previstos_e_vacina_suspensa_veja_o_que_e_verdade_e_como_se_proteger), dizem que a Qdenga segue no SUS para 10 a 14 anos e que a Butantan-DV não tem data de retomada. Nenhuma traz link para documento oficial. Servem de apoio, não de fonte. Manter `PENDENTE_VERIFICACAO` para a Butantan-DV depois de junho.

## 6. Itens 6 a 9

| Achado da rodada 1 | Situação |
| :--- | :--- |
| B1 | **Tratado.** Resta N1, de redação |
| B2 | **Tratado.** Resta N4 |
| B3 | **Tratado.** Restam N2 e N5 |
| B4 | **Tratado.** Os 4 erros são pegos; N3 é lacuna nova |
| R1, vacina | **Tratado.** Traz 500 mil doses e 0,008%, separa as duas vacinas, diz que não há causa estabelecida e que quem se vacinou segue protegido. A frase sem fonte sobre a imprensa saiu |
| R2, sensibilidade | **Tratado** |
| R3, enunciado do modelo | **Tratado** no report e em `NOVO-S3D-15` |
| R4, documentos oficiais | **Tratado:** intervalo de 80%, AL/RN e BA/SE, Figura 12 |
| R5, licença da Agência Gov | **Tratado** no manifesto e no report |
| M1 a M5 | **Tratados:** coleta atual do manifesto; "até 6%" e escala logarítmica; semana 0 e média de 5 semanas; ressalva do DENV-3 e das datas do gráfico; 2 de 12 no Pici |

**Vacina.** Não achei frase que desestimule a vacinação nem orientação médica. O texto deixa claro que a pausa não trata da Qdenga.

**Direito de uso e privacidade.**
- Iriam para o git: o report, os fatos, 4 scripts, o manifesto, o `.gitignore` da pasta e o laudo da rodada 1. `resultados.json`, os 4 CSVs e `raw/` estão ignorados (`git check-ignore` confirma).
- Nenhum caminho local, nome de usuário ou e-mail nos arquivos do construtor. Os `.pyc` têm caminho local, mas `__pycache__/` está ignorado.
- Os 172 arquivos do manifesto conferem em SHA-256, e os 22 SHA-256 dos fatos constam da coleta atual. Nos arquivos que abri, só há dados agregados. Não refiz a varredura completa de dado individual, que a rodada 1 fez sem achar nada.
- **Impedimento de commit (não é da S3-D):** `reports/auditoria/AUDIT_S3D.md` tem caminho local com nome de usuário nas linhas **140 e 296 a 300**, e o repositório tem endereço remoto no GitHub. **Redação sugerida:** na linha 140, trocar o caminho por "uma cópia fora do repositório". Nas linhas 296 a 300, apagar tudo o que vem antes de `audit_s3d` e deixar só o nome do arquivo.
- **Para a revisão jurídica:** o report cita totais do SIMDA, da Funceme e do InfoDengue e diz "só análise interna" para essas fontes. Decidir se os totais citados com a fonte podem ser publicados. Até lá, o rascunho não deve sair.

**Coerência.** O report 005 já cita 7 de 9, 2016 perto do normal, 2024 com +65%, correlação de -0,25 e o aviso sobre a definição de "forte". Os nove eventos e os maiores ONI são iguais aos da S3-B. O report 008 repete os mesmos 498,6%, 1.835 e 10.984, dados como estaduais. N1 a N8 não exigem mudança em nenhum dos dois.

**Resumo.** Uma pessoa sem formação técnica entende. As frases são curtas e as respostas vêm primeiro. "ONI", "El Niño forte" e "nível laranja" aparecem com pouca explicação, mas não atrapalham a conclusão. A única afirmação que vai além do dado no resumo é a de 2022 (N2). Fora dele, é a dos 36% (N1).

## 7. Status dos fatos propostos

`AUDITADO` significa número conferido. Não autoriza publicação. **Nenhum fato está LIBERADO.** A coluna "Base" separa o que refiz agora do que vem da rodada 1.

| Fato | Status | Base | Observação |
| :--- | :---: | :--- | :--- |
| `NOVO-S3D-01` | `AUDITADO` | Refeito | 1.608 |
| `NOVO-S3D-02` | `AUDITADO` | Refeito (410); rodada 1 (301) | |
| `NOVO-S3D-03` | `AUDITADO` | Rodada 1 e testes | |
| `NOVO-S3D-04` | `CONTESTADO` | Refeito | "0 de 49" e 52,1 corretos. Passa a `AUDITADO` com a redação de N2 |
| `NOVO-S3D-05` | `AUDITADO` | Refeito | 7, 271, 19 e 1 |
| `NOVO-S3D-06` | `AUDITADO` | Rodada 1 | Epidemia no Ceará relida no PDF |
| `NOVO-S3D-07` | `AUDITADO` | Rodada 1 | |
| `NOVO-S3D-08` | `AUDITADO` | Rodada 1 | |
| `NOVO-S3D-09` | `AUDITADO` | Rodada 1 | |
| `NOVO-S3D-10` | `AUDITADO` | Rodada 1 | |
| `NOVO-S3D-11` | `AUDITADO` | Refeito | |
| `NOVO-S3D-12` | `AUDITADO` | Refeito | Corrigir "até 53%" para "até 75%" (N6) |
| `NOVO-S3D-13` | `AUDITADO` | Rodada 1 | |
| `NOVO-S3D-14` | `AUDITADO` | Rodada 1 | |
| `NOVO-S3D-15` | `AUDITADO` | Refeito | |
| `NOVO-S3D-16` | `AUDITADO` | Rodada 1 | |
| `NOVO-S3D-17` | `AUDITADO` | Relido na fonte | Só o ato de 08/06/2026. A situação posterior segue `PENDENTE_VERIFICACAO` |
| `NOVO-S3D-18` | `AUDITADO` | Rodada 1 | Só o resumo foi lido |
| `NOVO-S3D-19` | `AUDITADO` | Rodada 1 | Região metropolitana |
| `NOVO-S3D-20` | `CONTESTADO` | Refeito | Passa a `AUDITADO` com a redação de N1 |

## 8. O que vale repetir com um modelo diferente

1. **N1:** o ganho com atraso, combinando espera e digitação parcial. As duas auditorias divergiram aqui.
2. **N2:** a Figura 10 do Plano da SMS, lida na imagem, e a comparação de 2022 com os dois limites.
3. **Regra do El Niño:** se o corte de 1,5 no maior ONI é a escolha certa ou se favorece o resultado.
4. **Tabelas em imagem:** NI 15/2026 (pág. 7) e IMDC (págs. 12, 13 e 19). Nesta rodada, não as reli na imagem.
5. **Trecho sobre vacinas e resposta curta 3:** leitura por outra pessoa ou modelo, em busca de frase que alarme ou tranquilize demais.

## 9. O que não foi verificado

- Não refiz o calendário, os cenários da seção 5, as mortes por calor nem as quadras com 100 mm. Valem a rodada 1 e a repetição byte a byte.
- Não conferi de novo os endereços da internet.
- Não achei ato oficial sobre vacinas posterior a junho de 2026.

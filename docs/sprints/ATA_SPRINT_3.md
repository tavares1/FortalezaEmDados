# Ata da Sprint 3: calor, chuva e dengue

**Data:** 29/12/2026. Execução e auditoria por agentes de IA (Claude e Gemini). **Texto único:** [report 009](../../reports/009-calor-chuva-e-dengue-o-que-sabemos.md).

| Frente | Fez | Auditou a 1ª rodada | Auditou a 2ª rodada | Resultado |
| :--- | :--- | :--- | :--- | :--- |
| A. Quem está exposto (004) | Claude | Gemini | Gemini | Aprovada com ressalva nas duas |
| B. Calor e El Niño (005) | Gemini, com ajustes finais do Claude | Claude | Claude | Reprovada, corrigida e aprovada com ressalva |
| C. Onde a cidade esquenta (006) | Claude | Gemini | Claude | Reprovada, corrigida e aprovada com ressalva |
| D. Chuva e dengue (007) | Claude | Gemini | Claude | Reprovada, corrigida e aprovada com ressalva |
| E. O que fazer (008) | Claude | Gemini | Gemini | Reprovada, corrigida e aprovada com ressalva |
| F. Moradores e calor do chão | Claude | Claude | Não houve | Aprovada com ressalva |
| Texto único (009) | Claude | Claude | Gemini | Reprovado, corrigido e aprovado com ressalva |

**Limite de independência.** O Gemini atingiu o limite de uso durante a sprint. Para não parar, a 2ª rodada de C e D e a auditoria da F foram feitas por agentes Claude novos, que não participaram da construção. Os laudos declaram isso. No fim, o Gemini releu os pontos mais sensíveis de C, D e F e não achou nada grave ([laudo](../../reports/auditoria/AUDIT_009_R2.md)).

O Legal Gate segue **pendente**. Os reports 004 a 009 continuam rascunhos, e nenhum fato está `LIBERADO`.

## As 4 perguntas da revalidação

1. **Valor:** sim. São 110 fatos novos no [registro](../../reports/facts/FACTS_LOG.md), 102 auditados e 8 ainda não verificados, porque só saíram na imprensa. A sprint diz quem precisa de cuidado, o que fazer, quando e com que força de prova, e mostra o que ninguém sabe ainda.
2. **Premissas que caíram:**
   - 2026 como ano mais quente da história;
   - El Niño como explicação do calor do fim do ano;
   - muita chuva e dengue em 2027 como certeza;
   - calor do chão visto por satélite como guia de prioridade.
3. **Squad:** falta advogado(a) humano(a) e falta uma pessoa da área de saúde para ler o 007, o 008 e o 009. A auditoria cruzada deve continuar: reprovou quatro das cinco frentes principais na primeira rodada.
4. **Próximo passo:** conseguir os mapas que faltam (falta de água, alagamento, foco do mosquito, embarques) e atualizar o texto com a previsão da Funceme de janeiro.

## Correções que os próprios agentes acharam depois de uma auditoria

- **Limite epidêmico em 2022:** o laudo da 2ª rodada da D disse que ele não foi superado. O construtor conferiu a figura do plano municipal e viu três semanas acima. O coordenador confirmou na imagem. O plano se contradiz.
- **Filtro pelo calor do chão:** "86% sairiam da lista" é verdade, mas qualquer filtro desse tamanho tira perto de 80%. O texto agora diz as duas coisas.

## Fora do repositório público

- Tabela por hexágono com contagens pequenas de moradores (frente A).
- Derivados de Landsat, Sentinel-2 e Copernicus DEM, e o mapa (frente C), até a leitura das licenças.
- Séries de estações do INMET, do aeroporto e da Prefeitura (frente B) e tabelas de casos e chuva (frente D).
- Laudos integrais das frentes A, B e D. As cópias públicas tiveram valores restritos ou caminhos locais retirados, com aviso quando algum valor saiu.

## Decisões para advogado(a)

1. Termo de uso do IBGE e mínimo para publicar tabela por área pequena.
2. Uso de números de InfoDengue, SMS, Funceme, INMET e da rede de sensação térmica da Prefeitura, que não têm licença aberta confirmada.
3. Termos do Planetary Computer e do Copernicus DEM.
4. Restrição da base GSOD, da NOAA, para dados de fora dos Estados Unidos.
5. Redação das perguntas a órgãos públicos no 008 e no 009.

## Pendências técnicas

- Conferir no texto original o decreto municipal do El Niño e o decreto estadual de emergência, lidos só pela imprensa.
- Saber da Secretaria da Saúde qual versão sobre 2022 está certa.
- Refazer a posição de 2026 com o ano completo.
- Continuam da Sprint 1: `FACT-005`, `FACT-009` e `FACT-010`, e as pendências da [ata anterior](ATA_SPRINTS_1_2.md).

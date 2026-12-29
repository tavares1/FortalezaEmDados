# Ata das Sprints 1 e 2

**Data:** 29/12/2026. Execução e auditoria por agentes de IA (Claude e Gemini), cada frente auditada pelo outro modelo.

| Frente | Fez | Auditou | Resultado |
| :--- | :--- | :--- | :--- |
| 1-A Endpoints | Gemini | Claude | Reprovada, corrigida e aprovada com ressalva |
| 1-B Jurídico | Claude | Gemini | Aprovada com ressalva; correções feitas depois, ainda sem nova revisão |
| 1-C Recálculo | Gemini | Claude | Reprovada, corrigida e aprovada com ressalva |
| 2 Territorial | Claude | Gemini | Reprovada, corrigida e aprovada com ressalva |

O Legal Gate segue **pendente**: há só um [parecer preliminar de IA](../legal/PARECER_GATES_SPRINTS_1_2.md). Os reports 002, 002b e 003 continuam rascunhos.

## As 4 perguntas da revalidação

1. **Valor:** sim. Há 43 fatos registrados (30 auditados), uma base territorial versionada e um catálogo de fontes testadas.
2. **Premissas que caíram:** contagem H3, "piso legal" de 12 m²/hab, comparação da arborização, vigência da LC 450/2025, fundamento nas notas da ANPD e TCO mensal. Ver o [registro de fatos](../../reports/facts/FACTS_LOG.md).
3. **Squad:** é preciso um(a) advogado(a) humano(a). A auditoria cruzada deve continuar: ela barrou três das quatro entregas.
4. **Próximo passo:** Sprint 3 em uma regional piloto, depois das pendências técnicas abaixo.

## Vetos preliminares em vigor

- Não baixar registros individuais de ITBI nem de ofertas de terrenos.
- Não usar em produto datasets sem licença confirmada.
- Não automatizar a coleta do Diário Oficial enquanto houver bloqueio.
- Não redistribuir arquivos brutos de terceiros.

## Decisões para advogado(a)

1. Efeito da LC 461/2026 sobre a vigência da LC 450/2025.
2. Se imóvel individualizado é dado pessoal e qual o mínimo por grupo.
3. Reúso de dado municipal sem licença e uso comercial das camadas do Ipplan.
4. Base legal e via de acesso ao Diário Oficial.
5. Alcance e fim da ressalva do art. 15 da LC 278/2019.
6. Efeito do Decreto Legislativo 903/2019 (Novo Itaperi).
7. Se a definição de área verde do Anexo VI alcança o art. 433 da LC 270/2019.
8. Pedidos LAI, depois de ler o Decreto Estadual 36.552/2025. Nada foi protocolado.

## Pendências técnicas

- Reforçar os testes do recálculo e da base territorial, conforme os laudos da segunda rodada.
- Preservar as amostras a cada coleta: dez da primeira foram perdidas.
- Colocar aviso na consulta operacional das regionais (19 linhas a partir de 2021).
- Verificar `FACT-005`, `FACT-009` e `FACT-010`.

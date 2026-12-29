# Modelos locais na GPU

Tarefas simples rodam no Ollama da máquina local (RTX 3070, 8 GB), sem gastar tokens pagos.

## Quem faz o quê

| Onde | Tarefas |
| :--- | :--- |
| Script comum, sem IA | Cálculos, contagens, hashes, filtros, regex, validação geográfica |
| Modelo local | Classificar textos curtos, extrair datas/normas/valores, resumir rascunhos, sempre em lote |
| Claude e Gemini | Código, parecer jurídico, auditoria, decisões, textos finais |

Se um script resolve, use o script. Se é um texto só que o agente já leu, chamar o modelo local não economiza nada: o ganho está em lotes que o agente não precisa abrir.

## Uso

```
python scripts/local/llm_local.py classificar --rotulos "mobilidade,saude" --entrada titulos.txt
python scripts/local/llm_local.py extrair --campos "norma,data" --entrada trecho.txt
python scripts/local/llm_local.py resumir --frases 3 --entrada texto.txt
```

Limite de 15.000 caracteres por texto. Uma chamada por vez: a GPU é compartilhada por todos os agentes. A primeira chamada pode demorar mais de 25 s enquanto o modelo carrega. `FED_MODELO_LOCAL` troca o modelo.

## Regras

1. A saída é rascunho. Não muda status no `FACTS_LOG.md` e não vale como evidência nem como parecer dos gates.
2. Todo artefato que usar essa saída informa o modelo e a tarefa.
3. Em cada lote, o agente confere uma amostra (pelo menos 10 itens, ou todos se forem menos) e registra os erros.
4. `extrair` só garante que o valor aparece no texto, não que está no campo certo nem que a lista está completa.
5. Rodar localmente não dispensa as regras de dados pessoais.

## Medição de 2026-12-29

`python scripts/local/avaliar_modelos.py qwen3.5:4b gemma4:e4b-it-qat`

| Modelo | Classificação | Extração | Tempo por item |
| :--- | :---: | :---: | :---: |
| `gemma4:e4b-it-qat` (padrão) | 18/18 | 12/12 | 0,18 s / 0,56 s |
| `qwen3.5:4b` | 17/18 | 12/12 | 0,24 s / 0,49 s |

A amostra é pequena e usa frases curtas e limpas; não mede o desempenho em páginas reais do Diário Oficial. Antes de usar lá, repetir com trechos reais e gabarito. Resumos não foram avaliados com gabarito.

# Conferência da triagem local do CKAN (29/12/2026)

`scripts/local/triar_ckan.py`, modelo `gemma4:e4b-it-qat`: 640 títulos em 120 s, 107 marcados em algum tema e 533 em "outro assunto". O CSV guarda a saída do modelo sem correção. **É rascunho: não serve como prova de que um dado não existe.**

## Erros encontrados
- **Relevantes perdidos:** em 25 sorteados de "outro assunto", 3 estavam no tema errado (Informações cadastrais das UAPS; HIS Tipo B, ZEIS Mucuripe; Desenvolvimento Humano por Bairro).
- Uma busca por palavra-chave nos 533 achou outros perdidos, entre eles: Ocorrências da Defesa Civil (COPDC), Canais (2), Limpeza de Lagoas, Área de Risco (ZEIS Pici), Indicadores de Produção das UAPS 2023, Fragilidade Ambiental (ZEIS Poço da Draga) e coleta de resíduos.
- **Alarmes falsos:** Curvas de Nível em "calor e clima" (o único item desse tema); Malha Cicloviária, Parque Escolar e ecopontos em "árvores"; Demanda de ônibus e MEIs em "população".

## Conclusão
O modelo acertou nas 18 frases limpas do teste, mas falhou em títulos curtos e com siglas reais. Triagem futura: palavra-chave e modelo juntos, com revisão do que foi descartado.

Pelo título, nenhum dos 640 conjuntos trata de temperatura ou calor. A busca foi só no título, não no conteúdo.

## Candidatos para a sprint (licença como declarada no portal, a conferir)
| Conjunto | Uso possível | Licença |
|---|---|---|
| Ocorrências da Defesa Civil (COPDC) | chuva e alagamento; checar antes se há dado pessoal | cc-by |
| Rede de Drenagem | alagamento | gfdl |
| Valas e Drenos; Canais | alagamento | cc-by |
| Rede de Abastecimento de Água | água armazenada | gfdl |
| Parques e Praças Urbanizados | sombra e refúgio | cc-by-sa |
| CNES | rede de saúde | cc-by-sa |
| UAPS; Praças de Fortaleza; `equipe_saude_familia` | rede de saúde e refúgio | sem licença: uso só interno |
| Cobertura das Equipes Saúde da Família (`equipe-saude-da-familia-fortaleza`) | rede de saúde | cc-by-sa |

Não usar sem análise de privacidade: AIH (internações) e Relação Anonimizada do Cadastro Único, que podem ter linhas por pessoa.

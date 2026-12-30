# Ajustes finais da rodada 2

- **Papel:** quem corrige, não quem audita. Leia `docs/equipe/README.md`.
- **Leia:** `reports/auditoria/AUDIT_S4_{agua,chuva}_R2.md` e, quando existirem, os de `saude` e `gasto`.
- **Pode editar:** scripts, dados e reports dessas frentes. Não edite `reports/010-*`, `site/`, `social`, `calor`, `dados` nem laudos. Não faça commit.

## Faça

1. **Água:** `data_consulta` correta em R185 e R186, pelo `montar_refugios.py`. O teste passa a exigir `data_fonte <= data_consulta`, a conferir as citações S4-AGUA do report 010 e `conferencia_cadastro.csv` contra os brutos, e ganha `--plantar`, em cópia temporária, com pelo menos 15 erros, incluindo os que o auditor viu escapar.
2. **Chuva:** a ressalva pedida depois de "tinham prazo vencido.", no report e em `03_textos.py`; o teste confere "sem bueiro ou boca de lobo" e os números de `resumo_analise.json`; plante os dois erros que escaparam.
3. **Saúde e gasto:** aplique o que os laudos R2 pedirem, se já estiverem prontos.
4. Mudou `refugios.csv`? Rode também o teste da frente `dados`, sem editá-la.
5. Testes em paralelo, cada um em até 1 minuto.

**worker_done:** o que mudou, resultado real de cada teste e dos plantados, e se algum valor de ficha mudou.

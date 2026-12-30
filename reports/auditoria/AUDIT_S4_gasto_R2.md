# Auditoria R2: Sprint 4, frente `gasto`

> **Data:** 30/12/2026. **Auditor:** Gemini (Antigravity), independente. **Corretor:** Claude Opus 5.6 (`manifesto.json`).
> **Veredito:** `APROVADO_COM_RESSALVA`. Bloqueantes e relevantes da R1 corrigidos; contas e datas conferem nas fontes vivas. Dois ajustes leves.

## 1. Itens da rodada 1

- **B1 (Heráclito):** corrigido em `fichas.json` (`02`: `valor` 231, frase R1, buraco maio/2026), `gasto.md`, `promessas.csv` (L2) e `testar.py`; fora do `010`.
- **B2 (Ancuri):** corrigido em `fichas.json` (`03`), `gasto.md` ("outras 10 obras"), `010` (L101) e `testar.py`.
- **R1 (Obras):** corrigido em `fichas.json` (`01`), `obras.csv` (5 colunas; `Mondubim`), `gasto.md` e `testar.py`. Confere a discordância parcial: ≥365d em 9/10 (2026) vs 5/12 (2023).
- **R2 (Ahmedabad):** corrigido em `fichas.json` (`06`), `estudos.csv` (L3) e `gasto.md`; brecha no teste.
- **R3 (Promessas):** corrigido em `fichas.json` (`04`, contexto), `promessas.csv` (L2), `gasto.md` e `testar.py`.
- **R4 (Testes) e Menores:** `testar.py` valida 6 fichas e `gasto.md` (brechas abaixo); tela/renda alta (`05`), `Mondubim` e GCMais (138) corrigidos.

## 2. Recálculo independente e 10 obras na fonte

Conferido em fontes vivas (TCE-CE SIM 2023–2026, Portal IN, DN, O POVO, Observatório, GCMais e PMC NCBI); Europe PMC deu HTTP 500, então Montreal veio do XML local (SHA-256 igual ao manifesto).

| Ficha | Onde entra | Valor achado | Status |
|:---|:---|:---|:---|
| **S4-GASTO-01** | `010` L99, ficha, `obras.csv` | **10** obras (1 <fev/27, R$ 438,9 mil; 2 mar–abr; 7 >mai/27); **R$ 217,9 mi**/**213,5 mi**; **9/10** ≥365d; 2023: **2/12** <fev/24, **5/12** ≥365d; 2025: **0/6** | Confere |
| **S4-GASTO-03** | `010` L101, ficha, `gasto.md` | **18** ruas em 13/01/2024 (**19**d antes de fev/24; **29**d após 15/12/2023); TCE R$ 2,16 mi (notícia: 2,1 mi) | Confere |
| **S4-GASTO-02** | Extra 1, ficha, `gasto.md` | Fim 11/09/2024 → entrega 30/04/2025 (**231**d); 14 mil m³; buraco 19/05/2026 | Confere |
| **S4-GASTO-06** | Extra 2, ficha, `estudos.csv` | 2.380÷2 = **1.190**/ano (IC 162–2.218); sem 2010 não significativo; Montreal **2,52** (-0,34 a 5,38) | Confere |

**10 obras (TCE-CE):** todas batem em `inicio` (28/01–29/07/2026), `fim_previsto` (28/01/2027–11/08/2028; 350–823d) e valor. Zero drenagens omitidas em 2026 (nem em 2019–2025 com início em 2026; `/status_obras_servico_engenharia` vazio); cadastro de 2026 só traz inícios até 29/07/2026.

## 3. Testes, mutações e saúde

- `testar.py`: **160/160** passaram; `--plantar`: **21/21** pegas.
- Mutações próprias fora do repo: `inicio` em `obras.csv` (PEGO); inverter `limite` de Ahmedabad em `estudos.csv` (ESCAPOU); alterar `consulta` em `fichas.json` (ESCAPOU); inverter `detalhe` em `promessas.csv` (ESCAPOU).
- **Saúde:** zero contagens de saúde de 1 a 9, diretas ou por subtração.

## 4. Redação exata do que ainda precisa mudar

1. **`data/sprint4/gasto/acoes.csv` (L5–L6) e `scripts/sprint4/gasto/construir.py` (L162, L164):** trocar `"Em 2024, 3 em cada 4 salas municipais não tinham ar",calor (exploração; confirmar na ficha da frente)` por `"No Censo Escolar de 2025, 74,5% das salas municipais não eram climatizadas",calor (S4-CALOR-01)` e `social (exploração; confirmar na ficha da frente)` por `social (S4-SOCIAL-03)` (ajustar `testar.py` L141).
2. **`scripts/sprint4/gasto/testar.py` (L154, L219):** trocar `"2010" in e[1]["limite"]` por `"Sem o ano de 2010" in e[1]["limite"] and "deixa de ser estatisticamente significativo" in e[1]["limite"]`, e exigir `f["consulta"] == "2026-12-29"`.

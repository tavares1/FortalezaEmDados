# Auditoria R2: Sprint 4, frente `calor`

> **Data:** 30/12/2026. **Auditor:** Gemini (Antigravity), fora da construção e correção. **Corretor:** Claude Opus 5.6 (`manifesto.json`).
> **Veredito:** `APROVADO_COM_RESSALVA`. Bloqueantes e relevantes da R1 corrigidos sem erro numérico novo; duas ressalvas leves.

## 1. Itens da rodada 1

- **B1:** corrigido. `12,9%`, `3,8%` (Salvador >3/dorm) e `478.948` batem em `calor.md`, CSVs e `testar.py`; `5,3 vezes` bate em `fichas.json` (03), `calor.md`, CSV e `testar.py`.
- **B2:** corrigido. "Busca ativa" saiu de `fichas.json`, `calor.md` e `010` (L28); protocolo V01 citado com URL e SHA-256 conferido (0 menções a "busca ativa"/idoso só; prioriza idosos na p. 10 e ações domiciliares já previstas nas pp. 54–55).
- **B3:** corrigido. Ficha 02 removida de `fichas.json`, `calor.md` e `010`; `calor.md` registra falta de caso "funcionou na hora" e mantém 491/492 no texto/CSV; `testar.py` exige 5 fichas.
- **R1–R4:** corrigidos em `fichas.json`, `calor.md`, `010` (L26) e `testar.py` — passado + avanço (01); 5ª/27, Salvador (`37,1%`) e p. 27 do IBGE `liv102210.pdf` (03); ônibus×ônibus, domicílio per capita e pico vs `17,1%` até 1/4 SM (04); Nordeste (`20,0%`) e "viviam em casas" (05). Menor da 06 (`752` domicílios) anotado em `limite`.
- **R5:** corrigido em `testar.py` (refaz 6 CSVs com pandas, valida fichas e `calor.md`), com brecha abaixo.

## 2. Recálculo independente

IBGE refeito via `apisidra.ibge.gov.br`. INEP 2025 refeito no recorte bruto local (SHA-256 igual ao manifesto e R1; `HEAD` remoto confirmou 537.217.189 bytes, sem rebaixar o ZIP de 537 MB).

| Ficha | Onde entra | Valor achado | Status |
|:---|:---|:---|:---|
| **S4-CALOR-01** | `010` L26, ficha, CSV | 218/319 = **68,3%**; 1.444/5.663 = **25,5%**; 41/319 = **12,9%** | Confere |
| **S4-CALOR-06** | `010` L28, ficha, CSV | **52.396**/365.691 = **14,3%**; BR **17,7%**; 20ª/27 | Confere |
| **S4-CALOR-03** | Extra 1, ficha, CSV | 84.550/235.080 = **36,0%**; carro **6,7%**; **5,3×**; **5ª**/27 | Confere |
| **S4-CALOR-05** | Extra 2, ficha, CSV | 478.948/2.424.828 = **19,8%** (NE **20,0%**, BR **18,0%**); >3 **5,4%** (SSA **3,8%**) | Confere |
| **S4-CALOR-04** | Extra 3, ficha, CSV | **20,2%** vs **6,0%** (**3,4×**); até 1/4 **17,1%**; ônibus **34,6%** vs **16,5%** | Confere |

## 3. Testes, mutações e saúde

- `testar.py`: **0 erros; 16/16 mutações pegas (3,3s)**.
- Mutações próprias fora do repo: `+2pp` em `pct_onibus` (`Superior completo`, CSV instrução) → **PEGO**; `752`→`852` em `limite` da 06 → **PEGO**; apagar `Mais de 2 a 3 salários mínimos` no CSV renda → **ESCAPOU** (`testar.py` L163 usa `<=`).
- **Saúde:** sem base de saúde; menor contagem de pessoas nos CSVs é 24 (zero contagens 1–9, diretas ou por subtração; 1–9 só em escolas federais/água).

## 4. Redação exata do que ainda precisa mudar

1. **`reports/010-do-calorao-a-chuva.md` (L26):** trocar `"Na escola, o ar já chegou a muitos prédios, mas a poucas salas."` por `"Na escola, a climatização já chegou a muitos prédios, mas a poucas salas."`
2. **`scripts/sprint4/calor/testar.py` (L163):** trocar `elif not set(a.index) <= set(b.index) or "Total" not in a.index:` por igualdade contra as categorias esperadas dos CSVs de renda e instrução.

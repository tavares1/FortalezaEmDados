# Auditoria R2: frente `agua`

> **Veredito:** `APROVADO_COM_RESSALVA` | **Modelo:** Gemini (Antigravity), independente (Claude Opus 5.6 construiu e corrigiu; `manifesto.json` cita Gemini só na coleta inicial).

## 1. Rodada 1: conferência

- **B1 (ok):** `praias.py` lê `"P. "` e `"foz"`, recuperando 1º/1 (25 próprios, Bom Jesus própria) e 2/4 do iBand (16 texto, 15 lista). Conferido em `praias_semanas.csv` (26 sem.), `praias_trechos.csv` (2 sempre, 3 nunca), `fichas.json` (05), `agua.md` e `testar.py`.
- **B2 (ok):** Caixa Cultural entrou (R185, dom 10h–19h); 3 museus privados gratuitos entraram com `entra_na_conta=nao` (R186–R188). Conferido em `refugios.csv`, `refugios_por_horario.csv` (7 cobertos dom), `fichas.json` (02), `agua.md`, `010` (L15) e `testar.py`.
- **R1 (ok):** 28/44 (ter 15h), 7 (20h, 3 parques), 12 (dom 15h), faixas 34/18/21 e nota do Dragão do Mar em `fichas.json` (01) e `refugios.csv`. População refeita em `data/sprint4/dados/resumo_refugios.json` (44 lugares, 35 cobertos) e `dados.md`.
- **R2–R4, M1–M2 (ok):** ficha 03 separa 7/3/5/2 com motivos dos 2 fechados (`conferencia_cadastro.csv`, `fichas.json`, `agua.md`, `010` L39); ficha 04 corrige aviso normal, 8 postos (2 só vacina) e rodízio 6–13 (`refugios.csv`, `fichas.json`, `agua.md`); ficha 06 usa `"Em 2026, a praia mudou muito ao longo do ano."` (`fichas.json`, `agua.md`, `010` L47); CCBNB 19h/20h divergente (M1) e modelos no `manifesto.json` (M2).
- **R5 (ressalva):** `testar.py` valida 51 itens (CSVs, brutos, SHA-256, fichas e `agua.md`), mas não lê o report 010 nem valida `conferencia_cadastro.csv` contra os brutos.

## 2. Recálculo próprio, praias ao vivo e saúde

| Item (010) | Valor achado | Status |
|:---|:---|:---|
| **S4-AGUA-02** (L15) | **7** cobertos dom 15h; máx. **2,972 km** (<3 km); 2 privados abertos | Ok |
| **S4-AGUA-03** (L39) | **35** cobertos; **17** conferidos (**7** iguais, **3** s/ horário, **5** Cucas, **2** fechados) | Ok |
| **S4-AGUA-06** (L47) | Maio (5 sem.): **7 a 10**; 15/11–27/12 (6 sem.): **23 a 26**, de **33** | Ok |
| **S4-AGUA-01** (extra) | **28/44** ter 15h, **7** às 20h (**3** parques), **12** dom 15h; faixas **34/18/21** | Ok |
| **S4-AGUA-05** (extra) | **26** sem.; **2** sempre próprios; **3** nunca (2 Mucuripe, foz); Bom Jesus **1/14** | Ok |
| **Praias fonte** (6 sem.) | 04/01 (**25/8**), 15/02 (**8/25**), 05/04 (**15/16**), 03/05 (**7/25**), 15/11 (**26/6**), 27/12 (**25/8**) | 6/6 ok |

- **Erro novo:** em `refugios.csv`, R185 (Caixa Cultural) e R186 (Fotografia) têm `data_fonte=2026-12-30` posterior a `data_consulta=2026-12-29`.
- **Testes e 8 erros plantados (cópia fora do repo):** `testar.py` passou (51/51). Pegou **6/8** (`refugios.csv`, `refugios_por_horario.csv`, `praias_semanas.csv`, `praias_trechos.csv`, `fichas.json`, `agua.md`); **2 escaparam**: `23 a 26`→`20 a 26` no `010` e inversão Bece×CCBJ em `conferencia_cadastro.csv`.
- **Saúde:** sem microdados; zero contagens de 1–9 pessoas (direta ou subtração).

## 3. Redação exata a mudar

1. **`montar_refugios.py` / `refugios.csv` (R185–R186):** usar `data_consulta="2026-12-30"` onde `data_fonte=="2026-12-30"`; em `testar.py`, exigir `data_consulta in ("2026-12-29", "2026-12-30")` e `data_fonte <= data_consulta`.
2. **`testar.py`:** validar citações `S4-AGUA-02`, `03` e `06` no `010-do-calorao-a-chuva.md`, checar `conferencia_cadastro.csv` contra os brutos e adicionar `--plantar`. Report 010 está correto.

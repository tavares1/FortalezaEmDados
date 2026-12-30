# Auditoria R2: frente `social`

**Veredito:** `APROVADO_COM_RESSALVA` | **Modelo:** Gemini (Antigravity); independente das correções (Claude Opus 5.6; Gemini só na 1ª versão, `manifesto.json`).

## 1. Rodada 1: conferência

- **B1 (ok):** 1º/05=`29/04/2025`; 2 feriados 2026 e 2 Higiene Cidadã (Carnaval/2026) na ficha 05, CSV rede, manifesto, `social.md`, 010 e `testar.py`.
- **B2 (ok):** 4 estações N4 (sem "9 dias seguidos") na ficha 02, CSV painel, `social.md`, 010 e `testar.py`, com "conforme a necessidade", 26/12 e piso 8 condicionado.
- **R1, R3, R4, M2 (ok):** p. 28 ("públicos prioritários") na ficha 01, `social.md` e 010; 2.454–3.818 e 6 descartes na ficha 04, RMA e `social.md`; Estação do Cuidado, sopa 17h30 e lacuna 17h30–20h no CSV rede, manifesto e `social.md`; bebedouro `2/2 têm, 1/2 abre`; ficha 07 removida.
- **R2, R5 (ressalva):** tetos 132/186 recalculados; `testar.py` valida 7 CSVs, datas e 6 fichas (39/39), mas ignora report 010 e inversões sem troca numérica.

## 2. Recálculo independente e saúde

| Item (010) | Valor que achei | Status |
| :--- | :--- | :--- |
| Ficha 01 (sim) | N4 p. 52; PSR pp. 2, 8 (0 ações); p. 28 prioritários | Ok |
| Ficha 02 (sim) | 4 est. N4 (29/12); 2 desde ≤21/12; O POVO 26/12 | Ok |
| Ficha 03 (sim) | 0/362 >46 °C; pico 45,3 °C (15/03); painel máx. N4 | Ok |
| Ficha 05 (sim) | 2 avisos 2026 (11/02, 21/12); 1º/05=2025; 20h–7h; 240 | Ok |
| Ficha 04 (não) | 2 POP 5d×8h, 10 chuv., 2.454–3.818/mês, 6 descartes | Ok |
| Ficha 06 (não) | 2.653 (2021); 3.707 (1.215 >24m); 11.349 (dez/2025) | Ok |
| Saúde/SHA | 18/18 SHA-256; 0 contagens 1–9 pessoas (direta/subtração) | Ok |

## 3. Testes e erros plantados

`testar.py` passou (`OK`); `--plantar` pegou 39/39. Em cópia fora do repo, 2 erros meus **escaparam**: ficha 03 (`"máximo 132"`→`"mínimo 132"`) e `social.md` (`"Nenhum dia no nível 5"`→`"Todo dia no nível 5"`).

## 4. Desempate (N4 e N5)

Dias reais de N4 em 2026 (estação/cidade) **não são calculáveis**: faltam série oficial e UTCI horário (simulação oficial: 3 dias). Por pico de 10 min na cidade (≥2 est.):
- **129 vs 132 (PDF, 2 dias):** 3 dias de borda (`01/01`, `02/01`, `20/11`, estreia de 8 est.). Ausente=frio: **129** (1 est.: 171); quente: **132** (1 est.: 173).
- **146 vs 186 (painel, 3 dias, 24h móvel):** **146** move só o bloco atual e zera ausentes (**não é teto**). **186** (1 est.: 229) move todos os blocos (ausente=quente): teto válido, porém frouxo (mesmo dia atende 2 blocos; sem dupla contagem: 141/145).
- **N5=0 em 362 dias:** confirmado (pico 45,3 °C ≤ 46 °C), salva ativação pela coordenação.

## 5. Redação exata a mudar

- **`fichas.json` (03, `limite`):** `"A coordenação pode acionar sem esse calor. Para o nível 4, faltam série oficial e dado horário: pelo pico de 10 min, o teto é 132 dias (PDF) e 186 (painel, janela móvel; ausente conta como quente)."`
- **`social.md` (nota):** incluir `"O teto de 186 é frouxo: sem dado horário, um mesmo dia quente pode atender dois blocos seguidos de 24h."`
- **`testar.py`:** checar polaridade (`máximo`, `nenhum`) e citações `S4-SOCIAL-*` no 010 (seguro como está).

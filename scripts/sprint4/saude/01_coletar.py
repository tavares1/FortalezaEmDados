# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Coleta da frente S4-saude. Só leitura.

Uma linha de execução por site, 1,1 s entre pedidos, até 3 tentativas. O que já
está em raw/ não é baixado de novo. Bruto fica em raw/ (fora do git); o manifesto
registra endereço, data, tamanho, SHA-256 e licença.
Uso: uv run scripts/sprint4/saude/01_coletar.py
"""
import hashlib, json, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

BASE = Path(__file__).resolve().parents[3] / "data/sprint4/saude"
RAW = BASE / "raw"
UA = "Mozilla/5.0 (compatible; data-client/1.0)"
LIMITE = 50 * 1024 * 1024
NAO = "não confirmada"
LIC = {"www.gov.br": "CC BY-ND 3.0 no rodapé geral do gov.br; conferir por documento"}
D = "ftp://ftp.datasus.gov.br/dissemin/publicos/"
S = "https://simda.sms.fortaleza.ce.gov.br/simda/"
G = "https://www.gov.br/saude/pt-br/assuntos/saude-de-a-a-z/"
UFS = "CE AL BA MA PB PE PI RN SE RJ SP RS PA AM MT".split()

F = []
for a in range(2015, 2027):
    F.append((f"LEPTBR{a%100}.dbc", f"{D}SINAN/DADOS/{'FINAIS' if a <= 2024 else 'PRELIM'}/LEPTBR{a%100}.dbc"))
for a in range(2015, 2026):
    F.append((f"DOCE{a}.dbc", f"{D}SIM/CID10/DORES/DOCE{a}.dbc"))
for a in (2023, 2024, 2025):
    for u in UFS[1:]:
        F.append((f"DO{u}{a}.dbc", f"{D}SIM/CID10/DORES/DO{u}{a}.dbc"))
F.append(("DOCE2026.dbc", f"{D}SIM/PRELIM/DORES/DOCE2026.dbc"))
F.append(("Estrutura_do_SIM_2025.pdf", f"{D}SIM/CID10/DOCS/Estrutura_do_SIM_2025.pdf"))
for a in range(2015, 2027):
    F.append((f"diarreia_{a}.html", f"{S}notificacao/mes?agravo=A09&ano={a}&modo=bairro"))
    F.append((f"escorpiao_{a}.html", f"{S}animaisPeconhentos/tabela-mes-inicio-sintomas?ano={a}&modo=bairro&tp_acident=3"))
for a in range(2015, 2026):
    F.append((f"dengue_{a}.html", f"{S}dengue/tabela-mes-inicio-sintomas?ano={a}&modo=municipio"))
    F.append((f"chikungunya_{a}.html", f"{S}chikungunya/tabela-mes-inicio-sintomas?ano={a}&modo=municipio"))
    F.append((f"diarreia_plano_{a}.html", f"{S}notificacao/plano?agravo=A09&ano={a}"))
    F.append((f"diarreia_servico_{a}.html", f"{S}notificacao/tipoDeUnidade?agravo=A09&ano={a}"))
    F.append((f"leptospirose_investigacao_{a}.html", f"{S}leptospirose/tabela-investigacao?ano={a}&modo=municipio"))
    F.append((f"leptospirose_servico_{a}.html", f"{S}leptospirose/tabela-estabelecimento-investigacao?ano={a}"))
F.append(("diarreia_consolidado_2024.html", f"{S}mdda/consolidado?agravo=A09&ano=2024"))
for d in ("dengue", "chikungunya"):
    F.append((f"{d}.csv", "https://info.dengue.mat.br/api/alertcity?geocode=2304400"
              f"&disease={d}&format=csv&ew_start=1&ew_end=53&ey_start=2014&ey_end=2026"))
F.append(("TAB_SINANNET.zip", f"{D}SINAN/AUXILIAR/TAB_SINANNET.zip"))  # definições oficiais dos campos
F.append(("ficha_leptospirose.pdf", "https://portovelho.ro.gov.br/uploads/editor/files/Ficha_Leptospirose.pdf"))


AUTORIA = {"construcao": "Claude Opus 5.6 (claude-opus-5-6), em 2026-12-29",
           "auditoria": "Claude Opus 5.6, sessão nova (reports/auditoria/AUDIT_S4_saude.md): reprovado na primeira rodada",
           "correcao": "Claude Opus 5.6 (claude-opus-5-6), a mesma sessão que construiu, em 2026-12-29"}


def baixar(fs):
    out = []
    for nome, url in fs:
        p, erro = RAW / nome, None
        if not p.exists():
            for t in range(3):
                try:
                    r = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=40)
                    b = r.read(LIMITE + 1)
                    if len(b) > LIMITE:
                        erro = "acima de 50 MB: só registrado"; break
                    p.write_bytes(b); erro = None; break
                except Exception as e:
                    erro = str(e)[:200]
                finally:
                    time.sleep(1.1)
        it = {"arquivo": nome, "url": url, "licenca": LIC.get(urlsplit(url).netloc, NAO)}
        if p.exists():
            b = p.read_bytes()
            it |= {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest(),
                   "consulta": datetime.fromtimestamp(p.stat().st_mtime, timezone.utc).isoformat(timespec="seconds")}
        else:
            it["erro"] = erro
        out.append(it)
        if erro: print(nome, erro, flush=True)
    return out


if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    por = {}
    for x in F: por.setdefault(urlsplit(x[1]).netloc, []).append(x)
    with ThreadPoolExecutor(len(por)) as ex: itens = sum(ex.map(baixar, por.values()), [])
    (BASE / "manifesto.json").write_text(json.dumps({"frente": "saude", "sprint": 4, "autoria": AUTORIA, "fontes": itens}, ensure_ascii=False, indent=1), encoding="utf8")
    print(len(itens), "itens;", sum("erro" in i for i in itens), "erros;", sum(i.get("bytes", 0) for i in itens) // 2**20, "MB")

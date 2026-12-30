# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy==2.6.0", "pandas==3.1.2", "pyarrow==25.0.1", "h3==4.5.1"]
# ///
"""Refaz tudo depois de uma mudanca na S3-A ou na S3-C: cruza, escreve os textos e testa. Para no primeiro erro.

    uv run scripts/sprint3/f_cruzamento/refazer.py
"""
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
for passo in ("cruzar.py", "escrever.py"):
    print(f"== {passo}", flush=True)
    if c := subprocess.run([sys.executable, str(AQUI / passo)]).returncode:
        sys.exit(c)
testes = {t: subprocess.Popen([sys.executable, str(AQUI / t)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT) for t in ("testar.py", "testar_textos.py")}
saidas = {t: p.communicate()[0] for t, p in testes.items()}  # os dois rodam ao mesmo tempo; mostra tudo mesmo se um falhar
for t, s in saidas.items():
    print(f"== {t}", flush=True)
    sys.stdout.buffer.write(s.strip() + b"\n")
    sys.stdout.flush()
sys.exit(any(p.returncode for p in testes.values()))

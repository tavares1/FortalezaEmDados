# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Planta erros em cópias temporárias fora do repositório e mostra o que testar.py detecta.

Uso: uv run scripts/sprint3/e_acao/plantar_erros.py
"""
from concurrent.futures import ThreadPoolExecutor
import json, shutil, subprocess, sys, tempfile
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
R=Path(__file__).resolve().parents[3]; base=Path(tempfile.mkdtemp(prefix='s3e_'))
L=['data/sprint3/e_acao','data/sprint3/triagem','docs/legal','reports/facts/propostas','scripts/sprint3/e_acao']
def copia(n):
    d=base/n
    for l in L: shutil.copytree(R/l,d/l,ignore=shutil.ignore_patterns('__pycache__'))
    [shutil.copy(R/'reports'/f,d/'reports') for f in ('008-o-que-fazer-no-calor.md','007-chuva-e-dengue-2027.md')]; return d
def sub(f,a,b):
    def g(d):
        p=d/f; t=p.read_text(encoding='utf-8'); assert a in t,a; p.write_text(t.replace(a,b,1),encoding='utf-8',newline='\n')
    return g
def dois(*x):
    def g(d):
        for y in x: sub(*y)(d)
    return g
def troca(d):
    m={i['id']:i for i in json.loads((d/'data/sprint3/e_acao/manifesto_coleta.json').read_text(encoding='utf-8')) if i['arquivo']}
    E=d/'data/sprint3/e_acao'; shutil.copy(E/m['ms_ni10']['arquivo'],E/m['ms_ni15']['arquivo'])
ev='data/sprint3/e_acao/evidencias.csv'; afi='data/sprint3/e_acao/afirmacoes.csv'; gra='data/sprint3/e_acao/graus.csv'; rel='reports/008-o-que-fazer-no-calor.md'
P=[('0 cópia sem erro',lambda d:None),
('1 arquivo trocado (ms_ni15 recebe ms_ni10)',troca),
('2 colunas trocadas no CSV',sub(ev,'valor_fonte,valor_relatorio','valor_relatorio,valor_fonte')),
('3 unidade trocada (38,5 °C: dias -> horas)',sub(ev,'132 dias,dias','132 dias,horas')),
('4 período trocado (set/2025 -> set/2024)',sub(ev,'78 dias,dias,1º de setembro de 2025','78 dias,dias,1º de setembro de 2024')),
('5 valor trocado só no relatório (268 -> 286)',sub(rel,'268 limpezas','286 limpezas')),
('6 unidade trocada só no relatório (mil -> milhões)',sub(rel,'866 mil casos','866 milhões de casos')),
('7 trecho de licença inventado',sub('docs/legal/FONTES_SPRINT3.md','There are no restrictions on Landsat','There are some restrictions on Landsat')),
('8 SHA trocado em S3E.md',sub('reports/facts/propostas/S3E.md','cfba2c81','cfba2c82')),
('9 período trocado só no relatório (set/2025 -> set/2024)',sub(rel,'de setembro de 2025 a agosto de 2026','de setembro de 2024 a agosto de 2025')),
('10 limiar sem código trocado (Hong Kong 32 -> 33)',sub(rel,'30, 32 e 34','30, 33 e 34')),
('11 limiar da OMS trocado na tabela de afirmações e no relatório (35 -> 38 °C)',dois((afi,'Acima de 35 °C, pode','Acima de 38 °C, pode'),(rel,'Acima de 35 °C, pode','Acima de 38 °C, pode'))),
('12 número novo sem fonte no relatório',sub(rel,'O custo de se proteger pesa.','O custo de se proteger pesa em 70% dos casos.')),
('13 grau inflado só no relatório (medida 12)',sub(rel,'fraca. A ligação entre seca','moderada. A ligação entre seca')),
('14 grau inflado nos dois lados: prova do problema passa por prova da medida (medida 9)',dois((gra,'estudo_comparado,o problema','estudo_comparado,a medida'),(rel,'fraca. Um estudo do Rio','moderada. Um estudo do Rio'))),
('15 definição de grau afrouxada',sub(rel,'- **Fraca:** todo o resto.','- **Fraca:** quase nada.')),
('16 unidade trocada em número sem código (horas -> dias, OMS)',sub(rel,'de 2 a 3 horas por dia','de 2 a 3 dias por semana')),
('17 Resposta 5 sem a epidemia do Ceará',sub(rel,'**passou por epidemia de dengue em 2026**','teve dengue em 2026')),
('18 marca de imprensa retirada',sub(rel,'29 ônibus [E-19] de 248, ou 11,7% dos vistoriados (imprensa)','29 ônibus [E-19] de 248, ou 11,7% dos vistoriados')),
('19 marca DEPENDE DE esquecida',sub(rel,'Falta o dado de embarques.','**DEPENDE DE S3-C**.')),
('20 superfície volta a escolher onde agir',sub(rel,'espera longa e sem sombra, conferidas no local','superfície mais quente, conferidas no local')),
('21 link com número de outro report',sub(rel,'renda e muitos idosos ([004](004-grade','renda e muitos idosos ([006](004-grade'))]


def caso(par):
    n,f=par
    d=copia(n.split()[0]); f(d)
    r=subprocess.run([sys.executable,'-I',str(R/'scripts/sprint3/e_acao/testar.py'),str(d)],capture_output=True,text=True,encoding='utf-8')
    return n,r.returncode,(r.stdout.strip().splitlines()[:3] or [r.stderr[-200:]])


with ThreadPoolExecutor(4) as ex:
    res=list(ex.map(caso,P))
shutil.rmtree(base)
for n,c,o in res: print(f"{n}: saída {c} | "+' ; '.join(o))
certo=res[0][1]==0 and all(c==1 for _,c,_ in res[1:])
print('RESULTADO:', 'todos os erros detectados' if certo else 'HÁ ERRO NÃO DETECTADO')
sys.exit(not certo)

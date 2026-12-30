"""Todos os avisos de postos abertos em fim de semana de 2026 que achamos. Regra: data/sprint4/dados/REGRA_AVISOS.md.
Cada linha é um fim de semana, pelo sábado. `postos` são os do domingo com atendimento clínico. Quem só tem vacina, só farmácia ou os dois fica fora da conta."""
from datetime import date, timedelta
from baixar_listas import LISTAS

NOMES = {"AM": "AIRTON MONTE", "AT": "ANTONIO TEIXEIRA DE SOUZA", "AC": "ACRISIO EUFRASINO", "AH": "ARGEU HERBSTER", "CC": "CESAR CALS FILHO", "DJ": "DOM JOSE BEZERRA",
         "ES": "ELIEZER STUDART", "FD": "FRANCISCO DOMINGOS DA SILVA", "FF": "FERNANDO FACANHA", "FL": "FABIO MARTINS DE LIMA", "FM": "FRANCISCO MONTEIRO", "GM": "GUARANY MONTALVERNE",
         "JG": "JOSAFA GOMES", "LM": "LIDUINA MARIA", "MB": "MACIEL DE BRITO", "MD": "MATTOS DOURADO", "MS": "MIGUEL SCHETTINI", "MV": "MARCIA MARIA MESQUITA VELOSO", "OV": "OSMAR VIANA",
         "PJ": "PARQUE SAO JOSE", "PS": "PEDRO SAMPAIO", "PX": "PIO XII", "QF": "FATIMA MARIA QUEZADO", "RB": "ROBERTO BRUNO", "RC": "RITA MARIA LEMOS COELHO", "RJ": "REGIS JUCA", "RP": "RAIMUNDO PONTES",
         "SA": "SOBREIRA DE AMORIM", "SG": "SERGIO GOMES DE MATOS", "TB": "TURBAY BARREIRA", "TR": "ALBERTO TROMBINI", "WA": "WALDEMAR ALCANTARA"}
_MES = "jan fev mar abr mai jun jul ago set out nov dez".split()
_L = [  # sábado, postos do domingo, observação
    ("02-14", "MD PX", "Carnaval; só vacina e farmácia"),
    ("02-21", "FD QF SA TB AH RC MD PS", ""),
    ("02-28", "FD QF LM SA WA TB RB AH RC MB MD PS MV", ""),
    ("03-07", "FD QF SA WA TB RP AH RC MB RJ MD PS MV", ""),
    ("03-14", "FD QF SA WA FM RP AH GM MB RJ JG PS TR", ""),
    ("03-21", "AT QF SA ES DJ RP AH GM MB RJ JG PS TR", ""),
    ("04-04", "AM QF ES RP AH MB AC PS", "Páscoa"),
    ("04-11", "AM QF CC RP AH MB AC PS", "véspera de feriado"),
    ("04-18", "AM QF CC FM AH MB AC PS", ""),
    ("04-25", "AM QF ES RP AH MB AC PS", ""),
    ("05-02", None, "feriado; aviso sem os nomes"),
    ("05-09", "MS QF ES FM AH MB AC PS", ""),
    ("05-16", "MS QF CC FM AH MB AC PS", ""),
    ("05-23", "MS QF ES FM AH MB AC PS", ""),
    ("05-30", "MS QF CC FM AH MB JG OV", ""),
    ("06-06", "MS QF ES RP AH MB JG PS", "Corpus Christi"),
    ("06-13", "MS QF ES RP AH MB JG PS", ""),
    ("06-20", "MS QF ES RP AH MB JG PS", ""),
    ("06-27", "FF QF ES RP AH MB JG OV", ""),
    ("07-04", "FF QF ES RP MB OV", "domingo até as 15h"),
    ("07-11", "FF QF ES RP MB OV", ""),
    ("07-18", "FF QF ES RP MB OV", ""),
    ("07-25", "FF QF ES RP MB OV", ""),
    ("08-01", "FF QF ES RP MB OV", ""),
    ("08-08", "FF QF CC RP MB OV", ""),
    ("08-15", "FF QF ES RP MB OV", ""),
    ("08-22", "FF QF ES RP MB OV", ""),
    ("08-29", "FF QF CC FM RP MB PS OV SG", ""),
    ("09-05", "MS QF CC RP FM AH RJ OV JG", "véspera de feriado"),
    ("09-12", "MS LM ES FL FM AH RJ OV PS", ""),
    ("09-19", "MS QF CC DJ FM AH RJ OV PS", ""),
    ("09-26", "MS AT QF CC RP AH RJ OV PS", ""),
    ("10-03", "MS FF QF CC RP AH RJ TR PS", ""),
    ("10-10", "AT FF QF CC FM AH RJ OV SG", "véspera de feriado"),
    ("10-17", "MS AT QF CC RP AH RJ OV PS", ""),
    ("10-24", "MS FF QF CC RP AH RJ OV TR", ""),
    ("10-31", "MS FF QF CC RP MB RJ OV PS", "véspera de feriado"),
    ("11-07", "MS FF QF CC RP MB RJ OV PS", ""),
    ("11-14", "AT FF QF CC FM MB RJ OV PS", ""),
    ("11-21", "AT FF QF CC RP MB RJ TR PS", "feriado na sexta"),
    ("11-28", "AT MS QF FL RP MB RJ TR JG", ""),
    ("12-05", "AM AT MS FF QF CC RP MB RJ TR PS", ""),
    ("12-12", "AM AT MS FF QF CC RP MB RJ TR PS", ""),
    ("12-19", "AT MS FF QF ES FM AH RC PJ OV JG", ""),
    ("12-26", "AT LM ES RP AH TR", "Natal"),
]
ANUNCIADOS = {"05-02": 8}  # aviso sem nomes: só a contagem
CASO_A_PARTE = ["02-14"]  # só vacina e farmácia: fora da faixa, dentro da tabela
# O aviso fala em "atendimento à população" ou "serviços de saúde", sem citar consulta. Contam, com a marca.
GENERICO = ["08-22", "08-29", "09-26", "10-17", "10-24"]
# Sábados em que a lista não era a mesma do domingo: postos e o que faziam
SABADOS = {
    "01-10": (6, "só farmácia"),
    "02-28": (67, "mutirão de saúde bucal, com hora marcada"),
    "03-28": (134, "Dia D, só vacina"),
    "08-22": (84, "mutirão de saúde bucal, com hora marcada; vacina nos 134"),
    "09-26": (131, "mutirão com hora marcada, mais vacina, remédios e cadastro"),
    "10-17": (74, "Dia D da Saúde da Mulher com hora marcada, mais remédios e cadastro"),
    "11-28": (68, "mutirão da saúde do homem, com hora marcada"),
}
# Nomes dos sábados de 10/1, 28/2 e 22/8: data/sprint4/dados/sabados_com_nomes.json
SEM_AVISO = ["01-03", "01-17", "01-24", "01-31", "02-07"]
SO_SABADO = ["01-10", "03-28"]  # domingo sem aviso achado


def quando(sab):
    a = date(2026, int(sab[:2]), int(sab[3:])); b = a + timedelta(1)
    return f"{a.day} e {b.day}/{b.month}/2026" if a.month == b.month else f"{a.day}/{a.month} e {b.day}/{b.month}/2026"


def _grupo(sab):
    a = date(2026, int(sab[:2]), int(sab[3:])); b = a + timedelta(1)
    return f"fim_de_semana_{a.day:02d}_{b.day:02d}_{_MES[a.month - 1]}"


def _urls():
    """Endereço de cada aviso, pelo sábado."""
    import json
    from pathlib import Path
    f = Path(__file__).resolve().parents[3] / "data/sprint4/dados/avisos_urls.json"
    return json.loads(f.read_text("utf-8"))


URLS = _U = _urls()
TODOS = [{"sabado": s, "grupo": _grupo(s), "quando": quando(s), "observacao": obs, "fonte": _U[s],
          "lista": LISTAS.get(s) if s != "10-17" else None, "postos": [NOMES[c] for c in p.split()] if p else None, "n": len(p.split()) if p else ANUNCIADOS[s]} for s, p, obs in _L]
for a in TODOS:
    k = a["sabado"]
    a["estado"] = "caso_a_parte" if k in CASO_A_PARTE else "conta" if a["postos"] else "conta_sem_nomes"
    a["servico"] = "só vacina e farmácia" if k in CASO_A_PARTE else "atendimento, sem detalhe" if k in GENERICO else "atendimento clínico"
AVISOS = [a for a in TODOS if a["estado"] == "conta"]
A_PARTE = [a for a in TODOS if a["estado"] == "caso_a_parte"]

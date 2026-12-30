# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Monta data/sprint4/agua/refugios.csv e os totais por horário.

Regra de inclusão, fixada antes de contar:
- entra: lugar mantido pelo poder público (ou parque público com horário), de entrada gratuita, com
  área coberta ou água, que recebe qualquer pessoa sem evento marcado;
- banco público conta como poder público (Centro Cultural Banco do Nordeste e Caixa Cultural);
- museu privado gratuito, aberto a qualquer pessoa e com horário publicado em 2026, entra na lista como
  categoria própria, com entra_na_conta=nao, para testar se muda o resultado;
- não entra: abrigo ou unidade de acolhimento, UPA e hospital, teatro (abre por espetáculo), biblioteca
  comunitária, praça e parque sem horário publicado, ponto só para categoria profissional;
- terminal fechado cobra passagem: fica na lista com gratuito=nao e fora da conta.
O que ficou fora do cadastro cultural vai para raw/lugares_fora.csv, com o motivo. A lista não é publicada:
a licença do Mapa Cultural não foi confirmada e alguns cadastros podem ser privados.
Aberto às 15h quer dizer: abre até as 15h e fecha depois das 15h. Quem fecha às 20h em ponto conta como fechado às 20h.

Uso: uv run scripts/sprint4/agua/montar_refugios.py
"""
import csv
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
DIR = RAIZ / "data/sprint4/agua"
RAW = DIR / "raw"
CONSULTA = "2026-12-29"  # vale para endereço sem coleta própria no manifesto; os outros usam a data da coleta
FORTALEZA = timezone(timedelta(hours=-3))  # o manifesto grava em UTC
AVISOS = RAIZ / "data/sprint4/dados/avisos_fins_de_semana_2026.csv"  # postos anunciados em cada domingo (frente dados)
DIAS = ["seg", "ter", "qua", "qui", "sex", "sab", "dom"]
MOMENTOS = {"ter_15h": ("ter", 15 * 60), "ter_19h": ("ter", 19 * 60), "ter_20h": ("ter", 20 * 60),
            "sab_15h": ("sab", 15 * 60), "dom_15h": ("dom", 15 * 60)}
MC = "https://mapacultural.secult.ce.gov.br/espaco/{}/"
FM = "https://mapas.fortaleza.ce.gov.br/api/v1/geojson?id={}"
CUCA_AGO = ("https://www.fortaleza.ce.gov.br/noticias/prefeitura-de-fortaleza-oferta-quase-7-mil-vagas-gratuitas-"
            "para-cursos-e-atividades-da-rede-cuca-em-agosto")
DN_MUSEUS = ("https://diariodonordeste.verdesmares.com.br/ceara/fortaleza-reune-museus-com-exposicoes-acervos-variados-"
             "e-experiencias-culturais-1.3786899")


def expandir(texto):
    """'ter-sex 9-20; sab,dom 9-17' -> {dia: [(ini, fim)]}. Dia ausente = fechado; '?' = não informado."""
    if texto == "?":
        return {d: None for d in DIAS}
    r = {d: [] for d in DIAS}
    for parte in filter(None, (p.strip() for p in texto.split(";"))):
        dias, horas = parte.split(" ")
        alvo = []
        for d in dias.split(","):
            if "-" in d:
                a, b = d.split("-")
                alvo += DIAS[DIAS.index(a):DIAS.index(b) + 1]
            else:
                alvo.append(d)
        for d in alvo:
            if horas in ("?", "rodizio"):
                r[d] = None if horas == "?" else "rodizio"
            else:
                r[d] = r[d] + [tuple(minutos(h) for h in f.split("-")) for f in horas.split("+")]
    return r


def minutos(h):
    a, _, b = h.partition(":")
    return int(a) * 60 + int(b or 0)


def estado(horario, dia, m):
    v = horario[dia]
    if v is None:
        return "nao_informado"
    if v == "rodizio":
        return "rodizio"
    return "aberto" if any(a <= m < b for a, b in v) else "fechado"


def escrever(v):
    if v is None:
        return "nao informado"
    if v == "rodizio":
        return "rodizio"
    return " e ".join(f"{a // 60:02d}:{a % 60:02d}-{b // 60:02d}:{b % 60:02d}" for a, b in v) or "fechado"


def postos_no_domingo():
    """Menor e maior número de postos anunciados com atendimento e quantos domingos entram, com ou sem os nomes.
    Domingo sem aviso não é zero. O Carnaval, só com vacina e farmácia, é caso à parte (frente dados)."""
    L = list(csv.DictReader(AVISOS.open(encoding="utf-8")))
    n = [int(r["postos_no_domingo"]) for r in L if r["estado"] in ("conta", "conta_sem_nomes")]
    parte = [(r["ocasiao"], r["postos_fora_da_conta"]) for r in L if r["estado"] == "caso_a_parte"]
    assert parte == [("Carnaval; só vacina e farmácia", "2")], parte  # a nota dos postos depende disto
    return min(n), max(n), len(n)


# nome, tipo, (lat, lon, fonte da coordenada), horário, horário de outra fonte, climatizado, aberto em 26/12 às 15h, fonte, url, data da fonte, nota
def lugares():
    mc = {x["id"]: x for x in json.loads((RAW / "mapacultural_fortaleza.json").read_text("utf-8"))}

    def c(i):
        l = mc[i]["location"]
        return round(float(l["latitude"]), 6), round(float(l["longitude"]), 6), "Mapa Cultural"

    osm = {x["consulta"].split(",")[0]: x["resultado"] for x in json.loads((RAW / "osm_nominatim.json").read_text("utf-8"))}

    def o(q):
        r = osm[q][0]
        return round(float(r["lat"]), 6), round(float(r["lon"]), 6), "OpenStreetMap (ODbL)"

    N = "nao informado"
    L = [
        ("Biblioteca Pública Estadual do Ceará (Bece)", "biblioteca", c(5325), "ter-sex 9-20; sab,dom 9-17", "", N, "aberto",
         "Site oficial", "https://bece.cultura.ce.gov.br/", "2026-12-28", "Fecha às 20h em ponto. De 22 a 30/12 houve dias com fechamento às 17h."),
        ("Biblioteca Municipal Dolor Barreira", "biblioteca", o("Biblioteca Dolor Barreira"), "", "", N, "fechado",
         "O POVO, com base em aviso da Prefeitura de 01/07/2026",
         "https://www.opovo.com.br/vidaearte/2026/12/07/obra-da-biblioteca-dolor-barreira-comeca-no-1-semestre-de-2027.html",
         "2026-12-07", "Fechada desde julho de 2026; reforma prevista para 2027. O cadastro municipal ainda informa 8h às 17h."),
        ("Biblioteca Infantil Herbênia Gurgel", "biblioteca", c(8174), "seg-sex 8-18", "", N, "fechado", "Mapa Cultural do Ceará", MC.format(8174), "2026-02-05",
         "O cadastro municipal de 2023 informa 8h às 17h."),
        ("Biblioteca Cristina Poeta", "biblioteca", c(8175), "seg-sex 8-18", "", N, "fechado", "Mapa Cultural do Ceará", MC.format(8175), "2026-02-05",
         "O cadastro municipal de 2023 informa 8h às 17h."),
        ("Biblioteca Paulo Freire (Academia do Professor)", "biblioteca", c(1846), "seg-sex 8-12+13-17; sab ?", "", N, N,
         "Mapa Cultural do Ceará", MC.format(1846), "2020-02-05", "Cadastro antigo. Sábado: conferir datas."),
        ("Vila das Artes (biblioteca e videoteca)", "centro cultural", c(1567), "seg-sex 8-20; sab,dom ?", "seg-sex 8-17; sab,dom ?", N, N,
         "Mapa Cultural do Ceará", MC.format(1567), "2026-06-23", "A fonte dá as horas sem dizer os dias; tratamos como dia útil."),
        ("Biblioteca Porto Iracema das Artes", "biblioteca", c(894), "seg-sex 8:30-12+13-17:30", "", N, "fechado", "Site oficial",
         "https://portoiracemadasartes.org.br/biblioteca-porto-iracema/", "2026-12-29", ""),
        ("Centro Dragão do Mar", "centro cultural", o("Centro Dragão do Mar"), "ter-dom 9-21", "", N, N, "Site oficial",
         "https://dragaodomar.org.br/funcionamento/", "2026-12-29",
         "Na terça abre só o complexo: os museus funcionam de quarta a domingo; a biblioteca, de quarta a sexta."),
        ("Centro Cultural Bom Jardim", "centro cultural", c(411), "ter-sab 8-21", "", N, N, "Site oficial", "https://ccbj.org.br/sobre-nos/contato/",
         "2026-12-29", "Biblioteca fecha antes, às 17h ou 18h."),
        ("Centro Cultural Banco do Nordeste", "centro cultural", c(5796), "ter-sab 10-20", "ter-sab 10-19", N, N, "Mapa Cultural do Ceará", MC.format(5796),
         "2022-10-17", "Cadastro de 2022 informa 20h; Diário do Nordeste informa 19h. O site do banco não abriu."),
        ("Centro Cultural Belchior", "centro cultural", c(7735), "ter-sab 9-21", "", N, N, "Mapa Cultural do Ceará", MC.format(7735), "2026-01-19", ""),
        ("Hub Cultural Porto Dragão", "centro cultural", c(1632), "ter-sex 9-21; sab,dom 14-21", "", N, "fechado", "Site oficial",
         "https://hubportodragao.cultura.ce.gov.br/", "2026-12-29", "Fechado de 24/12/2026 a 03/01/2027."),
        ("Estação das Artes", "centro cultural", c(5701), "qui 12-18; sex,sab 12-22; dom 10-15", "", N, N, "Site oficial",
         "https://www.institutomirante.org/estacao-das-artes/", "2026-12-29", "Fecha às 15h em ponto no domingo."),
        ("Kuya, Centro de Design do Ceará", "centro cultural", c(5726), "qui-sab 12-17; dom 10-15", "", N, N, "Mapa Cultural do Ceará", MC.format(5726),
         "2025-10-20", "Fecha às 15h em ponto no domingo."),
        ("Casa da Cultura Digital, Praia de Iracema", "centro cultural", c(447), "?", "", N, N, "Fortaleza em Mapas", FM.format(42), "2020-11-26", ""),
        ("Casa de Juvenal Galeno", "centro cultural", c(490), "seg-sex 9-12+13-17", "", N, "fechado", "Mapa Cultural do Ceará", MC.format(490), "2025-06-06", ""),
        ("Pinacoteca do Ceará", "museu", o("Pinacoteca do Ceará"), "qua-sex 10-18; sab 12-20; dom 10-17", "", "sim", "aberto", "Site oficial",
         "https://pinacotecadoceara.org.br/", "2026-12-21", "Ambiente climatizado, com água, segundo a coordenação em reportagem do Diário do Nordeste."),
        ("Museu da Imagem e do Som do Ceará", "museu", c(265), "qua,qui 10-18; sex,sab 13-20; dom 10-18", "", N, "aberto", "Site oficial",
         "https://mis-ce.org.br/", "2026-12-29", "O casarão reabriu em 26/12, segundo o museu."),
        ("Museu Ferroviário Estação João Felipe", "museu", c(5875), "qua-sex 10-18; sab 12-20; dom 10-17", "", N, N, "Mapa Cultural do Ceará", MC.format(5875),
         "2025-10-10", "Mesmo horário em lista do O POVO de 25/12/2026."),
        ("Museu do Ceará", "museu", o("Museu do Ceará"), "", "", N, "fechado", "O POVO, com nota da Secult",
         "https://www.opovo.com.br/vidaearte/2026/12/10/com-obra-finalizada-museu-do-ceara-aguarda-previsao-de-retorno.html", "2026-12-10",
         "Obra concluída, reabertura sem data. O Mapa Cultural ainda informa horário."),
        ("Anexo Bode Ioiô (Museu do Ceará)", "museu", c(6819), "qua-sex 9-17; sab 9-14", "", N, "fechado", "Mapa Cultural do Ceará", MC.format(6819), "2024-03-14", ""),
        ("Sobrado Dr. José Lourenço", "museu", c(305), "ter-sex 9-17; sab 9-14", "", N, "fechado", "Mapa Cultural do Ceará", MC.format(305), "2026-09-10", ""),
        ("Museu de Arte da UFC (Mauc)", "museu", c(1565), "seg-sex 8-12+13-17", "", N, "fechado", "Site oficial", "https://mauc.ufc.br/pt/", "2026-12-17", ""),
        ("Casa de José de Alencar", "museu", c(216), "seg-sex 8-17; sab 8-17", "", N, N, "Mapa Cultural do Ceará", MC.format(216), "2022-11-01",
         "Sábado depois das 12h só a área verde. Mesmo horário no Diário do Nordeste de 26/08/2026."),
        ("Memorial do Ministério Público do Ceará", "museu", c(6021), "seg-sex 8:30-16:30", "", N, "fechado", "Site oficial", "https://memorial.mpce.mp.br/", "2026-12-29", ""),
        ("Memorial do IFCE", "museu", c(7713), "seg-sex 8-12+13-17", "", N, "fechado", "Mapa Cultural do Ceará", MC.format(7713), "2026-11-17", ""),
        ("Memorial da Assembleia Legislativa", "museu", c(6457), "seg-sex 8-17", "", N, "fechado", "Mapa Cultural do Ceará", MC.format(6457), "2024-10-16", ""),
        ("Museu do Corpo de Bombeiros", "museu", c(8296), "ter,qui 9-11; sab 9-11", "", N, "fechado", "Mapa Cultural do Ceará", MC.format(8296), "2026-03-12",
         "Terça e quinta só com visita agendada."),
        ("Memorial da Resistência", "museu", c(8019), "?", "", N, N, "Mapa Cultural do Ceará", MC.format(8019), "2026-04-01", ""),
        ("Parque do Cocó", "parque com horário", o("Parque Estadual do Cocó"), "seg-dom 5:30-21", "", "nao", N, "Visit Fortaleza",
         "https://visit-fortaleza.com/experiencias/parque-do-coco/", "2026-12-29", "Área aberta. Trilhas de terça a domingo, até 17h30."),
        ("Parque Adahil Barreto", "parque com horário", o("Parque Adahil Barreto"), "seg-dom 5:30-21", "", "nao", N, "Visit Fortaleza",
         "https://visit-fortaleza.com/experiencias/parque-do-coco/", "2026-12-29", "Área aberta."),
        ("Parque Rachel de Queiroz", "parque com horário", c(8063), "seg-dom 5-22", "", "nao", N, "Visit Fortaleza",
         "https://visit-fortaleza.com/experiencias/parque-rachel-de-queiroz/", "2026-12-29", "Área aberta. Ponto no trecho Presidente Kennedy."),
        ("Cidade da Criança", "parque com horário", o("Cidade da Criança"), "seg-sex 11-13+17-19; sab,dom 7-19", "", "nao", N, "Prefeitura de Fortaleza",
         "https://www.fortaleza.ce.gov.br/noticias/cidade-da-crianca-oferece-programacao-especial-aos-domingos", "2025-08-22",
         "Em dia útil, das 14h às 17h, só visita escolar."),
        ("Parque Zoobotânico do Passaré", "parque com horário", o("Zoológico Municipal Sargento Prata"), "ter-dom 9-16", "", "nao", N, "Prefeitura de Fortaleza",
         "https://www.fortaleza.ce.gov.br/noticias/parque-ecologico-do-passare-se-consolida-como-espaco-de-lazer-em-fortaleza", "2022-06-15",
         "Aberto em 20/11/2026 das 9h às 16h30, segundo a Prefeitura."),
    ]
    linhas = [dict(zip(("nome", "tipo", "coord", "h", "alt", "climatizado", "dez26", "fonte", "fonte_url", "data_fonte", "nota"), x),
                   gratuito="sim", conta="sim") for x in L]
    # Cucas: o cadastro diz 22h; a Prefeitura informou atendimento até 18h (e 12h no sábado) em 2025.
    for f in json.loads((RAW / "fm_735_cucas.geojson").read_text("utf-8"))["features"]:
        lon, lat = f["geometry"]["coordinates"][:2]
        nome = f["properties"]["Nome"]
        alt = "ter-sex 8-18; sab 8-12"
        nota = "Aviso da Prefeitura de 05/08/2025 informa atendimento de terça a sexta até 18h e sábado até 12h. Piscina e esporte pedem matrícula."
        if "Jangurussu" in nome:
            alt += "; dom 14-18"
            nota += " Mapa Cultural informa domingo das 14h às 18h."
        if "Barra" in nome:
            alt += "; dom 8-22"
            nota += " Mapa Cultural informa domingo das 8h às 22h."
        linhas.append(dict(nome=nome.replace("CUCA", "Cuca"), tipo="cuca", coord=(round(lat, 6), round(lon, 6), "Fortaleza em Mapas"), h="ter-sex 8-22; sab 8-18",
                           alt=alt, climatizado=N, dez26=N, fonte="Fortaleza em Mapas", fonte_url=FM.format(735), data_fonte="2023", nota=nota, gratuito="sim", conta="sim"))
    for f in json.loads((RAW / "fm_577_terminais.geojson").read_text("utf-8"))["features"]:
        p, (lon, lat) = f["properties"], f["geometry"]["coordinates"][:2]
        fechado = p["tipologia"] == "Terminal Fechado"
        nome = re.sub(r"^PRAÇA |, SN$", "", p["nome_parad"]).title()
        linhas.append(dict(nome=nome, tipo="terminal", coord=(round(lat, 6), round(lon, 6), "Fortaleza em Mapas"), h="?", alt="", climatizado=N, dez26=N, fonte="Fortaleza em Mapas",
                           fonte_url=FM.format(577), data_fonte="2024", nota="Entrada com passagem." if fechado else "Terminal aberto, sem catraca na entrada.",
                           gratuito="nao" if fechado else "sim", conta="nao" if fechado else "sim"))
    # Postos: coordenadas e horário da frente de dados; domingo por rodízio; sábado varia.
    pmin, pmax, pn = postos_no_domingo()
    seis = ("LIDUINA", "ELIEZER STUDART", "RAIMUNDO PONTES", "ARGEU HERBSTER", "TROMBINI", "ANTONIO TEIXEIRA")
    csv24 = {r[1].strip() for r in csv.reader((RAW / "ckan_uaps_2024.csv").read_text("latin-1").splitlines(), delimiter=";") if len(r) > 7 and "07 AS 19" in r[7]}
    postos = json.loads((RAIZ / "data/sprint4/dados/raw/fm_uaps.geojson").read_text("utf-8"))["features"]
    for f in postos:
        p, (lon, lat) = f["properties"], f["geometry"]["coordinates"][:2]
        tem = p["cnes"].strip() in csv24
        dez = any(s in p["nome"] for s in seis) and "ANISIO" not in p["nome"] and "SANTA LIDUINA" not in p["nome"]
        vacina = any(s in p["nome"] for s in ("MATTOS DOURADO", "PIO XII"))  # Pio XII: "Geraldo Madeira Sobrinho-Pio XII" na lista de 26/12
        linhas.append(dict(nome=p["nome"].title().replace("Uaps", "Posto"), tipo="posto de saúde", coord=(round(lat, 6), round(lon, 6), "Fortaleza em Mapas"),
                           h="seg-sex 7-19; sab,dom rodizio", alt="", climatizado=N, dez26="aberto" if dez else "só vacina" if vacina else "fechado",
                           fonte="Dados Abertos de Fortaleza (cadastro de 2024)" if tem else "Prefeitura de Fortaleza, horário geral da rede (frente dados)",
                           fonte_url="https://dados.fortaleza.ce.gov.br/dataset/608636d3-f9ae-4e25-a41f-689eb8e6fc17" if tem else FM.format(824),
                           data_fonte="2024-06-20" if tem else "2026", nota=f"Lugar de atendimento. No domingo há rodízio: de {pmin} a {pmax} anunciados com atendimento, em {pn} domingos de 2026 com aviso achado; no Carnaval, dois, só com vacina e farmácia. O sábado varia: em alguns houve mutirão.", gratuito="sim", conta="sim"))
    # Acrescentados depois da auditoria, no fim para não mudar o id dos outros.
    novo = lambda nome, tipo, coord, h, fonte, url, data, nota, conta: linhas.append(dict(
        nome=nome, tipo=tipo, coord=coord, h=h, alt="", climatizado=N, dez26=N, fonte=fonte, fonte_url=url, data_fonte=data, nota=nota, gratuito="sim", conta=conta))
    novo("Caixa Cultural Fortaleza", "centro cultural", c(448), "ter-sab 10-20; dom 10-19", "Site oficial",
         "https://www.caixacultural.gov.br/Paginas/Fortaleza.aspx", "2026-12-30", "Banco público. Visitação gratuita; espetáculo pode ser pago. Fecha às 20h em ponto.", "sim")
    P = "museu privado gratuito"
    novo("Museu da Fotografia Fortaleza", P, c(6044), "ter-dom 12-17", "Site oficial", "https://museudafotografia.com.br/", "2026-12-30", "Privado; fora da conta principal.", "nao")
    novo("Museu da Fundação Edson Queiroz", P, o("Museu da Fundação Edson Queiroz"), "ter-sex 9-19; sab,dom 12-18", "GCMais",
         "https://gcmais.com.br/noticias/2026/11/11/fortaleza-ganha-museu-gratuito-com-obras-de-picasso-dali-e-monet", "2026-11-11",
         "Privado; fora da conta principal. Aberto em novembro de 2026; pode pedir reserva.", "nao")
    novo("Museu da Indústria", P, c(862), "ter-sab 9-17; dom 9-13", "Diário do Nordeste", DN_MUSEUS, "2026-08-26", "Privado; fora da conta principal.", "nao")
    return linhas


# Cadastros públicos do Mapa Cultural que não viraram linha em refugios.csv: motivo -> ids
MOTIVOS = {
    "repetido ou parte de lugar que já está na lista": (441, 492, 508, 510, 512, 528, 529, 1189, 1551, 1554, 1626, 5853, 5856, 5867, 5868, 5869, 5934, 6022, 6030, 7676, 7686,
                                                        7689, 7701, 7911, 7912, 7976, 7978, 8419),
    "só abre para evento ou visita marcada": (883, 941, 1113, 1701, 1704, 1707, 1710, 6947, 8725),
    "linha de teste, sem horário válido": (466,),
    "sem horário publicado": (1674, 5952),
    "universidade privada, sem confirmação de entrada livre": (1758, 1762, 1765, 1769),
}


def fora():
    """Todo museu, centro cultural, galeria ou biblioteca do cadastro que não está em refugios.csv, com o motivo."""
    usados = {int(i) for i in re.findall(r"\bc\((\d+)\)", Path(__file__).read_text("utf-8"))}
    motivo = {i: m for m, ids in MOTIVOS.items() for i in ids}
    r = []
    for x in json.loads((RAW / "mapacultural_fortaleza.json").read_text("utf-8")):
        tipo = (x["type"] or {}).get("name", "").replace("\xad", "")
        if x["id"] in usados or not re.search("Museu|Centro Cultural|Biblioteca|Galeria", tipo):
            continue
        m = motivo.get(x["id"]) or ("privado ou comunitário, segundo o cadastro" if re.search("Privad|Comunit", tipo) else "o cadastro não mostra que é mantido pelo poder público")
        # O nome só aparece nos casos conferidos um a um: alguns cadastros levam nome de pessoa.
        r.append({"id_mapa_cultural": x["id"], "nome": " ".join(x["name"].split()) if x["id"] in motivo else "", "tipo": tipo.split(" (")[0], "motivo": m, "url": MC.format(x["id"])})
    return sorted(r, key=lambda l: (l["motivo"], l["id_mapa_cultural"]))


def consultas():
    """Endereço -> dia da coleta, no horário de Fortaleza."""
    m = json.loads((DIR / "manifesto.json").read_text("utf-8"))["coletas"]
    return {c["url"]: datetime.fromisoformat(c["data_utc"]).astimezone(FORTALEZA).date().isoformat() for c in m if "T" in c["data_utc"]}


def main():
    linhas = lugares()
    dia = consultas()
    saida = []
    for i, l in enumerate(linhas, 1):
        h = expandir(l["h"])
        alt = expandir(l["alt"]) if l["alt"] else None
        r = {"id": f"R{i:03d}", "nome": l["nome"], "tipo": l["tipo"], "lat": l["coord"][0], "lon": l["coord"][1], "coord_fonte": l["coord"][2]}
        r |= {d: escrever(h[d]) for d in DIAS}
        r["outro_horario"] = "; ".join(f"{d} {escrever(alt[d])}" for d in DIAS if alt[d] != h[d]) if alt else ""
        for m, (d, t) in MOMENTOS.items():
            e = estado(h, d, t)
            if alt and estado(alt, d, t) != e:
                e = "divergente"
            r[m] = e
        r |= {"aberto_2026_12_26_15h": l["dez26"], "climatizado": l["climatizado"], "coberto": {"parque com horário": "nao", "terminal": "nao informado"}.get(l["tipo"], "sim"),
              "gratuito": l["gratuito"], "entra_na_conta": l["conta"],
              "fonte": l["fonte"], "fonte_url": l["fonte_url"], "data_fonte": l["data_fonte"], "data_consulta": dia.get(l["fonte_url"], CONSULTA), "nota": l["nota"]}
        saida.append(r)
    gravar(DIR / "refugios.csv", saida)
    fr = fora()
    gravar(RAW / "lugares_fora.csv", fr)
    for m in sorted({l["motivo"] for l in fr}):
        print("fora:", sum(l["motivo"] == m for l in fr), m)

    tot = []
    for grupo, filtro in (("lugares sem postos", lambda r: r["tipo"] != "posto de saúde"),
                          ("só os cobertos, sem postos nem terminais", lambda r: r["coberto"] == "sim" and r["tipo"] != "posto de saúde"), ("postos de saúde", lambda r: r["tipo"] == "posto de saúde")):
        g = [r for r in saida if filtro(r) and r["entra_na_conta"] == "sim"]
        for m in MOMENTOS:
            n = {e: sum(r[m] == e for r in g) for e in ("aberto", "fechado", "divergente", "nao_informado", "rodizio")}
            lo, hi = n["aberto"], n["aberto"] + n["divergente"] + n["nao_informado"]
            if n["rodizio"]:  # a faixa do domingo não vale para o sábado, que teve mutirões: sábado fica vazio, sem conta
                lo, hi = postos_no_domingo()[:2] if m.startswith("dom") else ("", "")
            tot.append({"grupo": grupo, "momento": m, "total": len(g), **n, "minimo_aberto": lo, "maximo_aberto": hi})
    gravar(DIR / "refugios_por_horario.csv", tot)
    for t in tot:
        print(t)
    for x in ("aberto", "só vacina", "fechado", "nao informado"):
        print("26/12 15h", x, [sum(r["aberto_2026_12_26_15h"] == x and (r["tipo"] == "posto de saúde") == p and r["entra_na_conta"] == "sim" for r in saida) for p in (False, True)])


def gravar(p, linhas):
    with p.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(linhas[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(linhas)


if __name__ == "__main__":
    main()

"""Compara modelos locais em tarefas do projeto com gabarito escrito à mão.

Uso: python scripts/local/avaliar_modelos.py qwen3.5:4b gemma4:e4b-it-qat
"""
import sys
import time

from llm_local import ErroLocal, aparece, classificar, extrair

ROTULOS = ["mobilidade", "saude", "educacao", "meio ambiente", "financas", "seguranca", "urbanismo"]
CLASSIFICACAO = [
    ("Linhas e paradas de ônibus (GTFS)", "mobilidade"),
    ("Estações do Bicicletar", "mobilidade"),
    ("Sinistros de trânsito com vítimas por via", "mobilidade"),
    ("Unidades básicas de saúde e UPAs", "saude"),
    ("Casos confirmados de dengue por semana epidemiológica", "saude"),
    ("Nascidos vivos por maternidade (SINASC)", "saude"),
    ("Matrículas da rede municipal por escola", "educacao"),
    ("Centros de Educação Infantil", "educacao"),
    ("Inventário de árvores em praças", "meio ambiente"),
    ("Qualidade do ar: PM10 e PM2,5 por hora", "meio ambiente"),
    ("Áreas de preservação do Parque do Cocó", "meio ambiente"),
    ("Execução orçamentária por secretaria", "financas"),
    ("Notas de empenho e pagamentos a fornecedores", "financas"),
    ("Arrecadação de ISS por mês", "financas"),
    ("Crimes violentos letais intencionais por AIS", "seguranca"),
    ("Apreensões de armas de fogo", "seguranca"),
    ("Zonas Especiais de Interesse Social (ZEIS)", "urbanismo"),
    ("Zoneamento do Plano Diretor", "urbanismo"),
]
EXTRACAO = [
    ("A Lei Complementar nº 450, de 27 de novembro de 2025, revoga a Lei Complementar nº 62, de 2 de fevereiro de 2009.",
     {"numero_da_norma": {"450", "62"}, "data": {"27 de novembro de 2025", "2 de fevereiro de 2009"}}),
    ("O Decreto nº 14.899/2020 dispõe sobre as Secretarias Regionais. Não há valores envolvidos.",
     {"numero_da_norma": {"14.899/2020"}, "valor_em_reais": set()}),
    ("Contrato nº 12/2026, assinado em 03/02/2026, no valor de R$ 1.250.000,00, para drenagem no bairro Bom Jardim.",
     {"data": {"03/02/2026"}, "valor_em_reais": {"R$ 1.250.000,00"}, "bairro": {"Bom Jardim"}}),
    ("As obras atendem Messejana, Conjunto Palmeiras e Barra do Ceará, com investimento de R$ 3,2 milhões.",
     {"bairro": {"Messejana", "Conjunto Palmeiras", "Barra do Ceará"}, "valor_em_reais": {"R$ 3,2 milhões"}}),
    ("A audiência pública foi adiada sem nova data definida.",
     {"data": set(), "bairro": set(), "numero_da_norma": set()}),
]


def bate(achado, esperado):
    """Mesmo valor, aceitando diferença de prefixo como 'nº 450' ou '1.250.000,00'."""
    return aparece(esperado, achado) or aparece(achado, esperado)


def avaliar(modelo):
    classificar("aquecimento", ROTULOS, modelo)  # carrega o modelo fora da medição
    t = time.time()
    erros = []
    for texto, certo in CLASSIFICACAO:
        r = classificar(texto, ROTULOS, modelo)
        if r != certo:
            erros.append(f"{texto}: {r} (esperado {certo})")
    seg_c = time.time() - t
    t, achou, total, extras, rejeitados = time.time(), 0, 0, [], 0
    for texto, gabarito in EXTRACAO:
        aceitos, ruins = extrair(texto, list(gabarito), modelo)
        rejeitados += sum(map(len, ruins.values()))
        for campo, certos in gabarito.items():
            total += len(certos)
            achou += sum(any(bate(v, c) for v in aceitos[campo]) for c in certos)
            extras += [f"{campo}={v}" for v in aceitos[campo] if not any(bate(v, c) for c in certos)]
    seg_e = time.time() - t
    n = len(CLASSIFICACAO)
    print(f"{modelo}: classificação {n - len(erros)}/{n} ({seg_c / n:.2f} s/item); "
          f"extração {achou}/{total}, {len(extras)} indevidos, {rejeitados} rejeitados "
          f"({seg_e / len(EXTRACAO):.2f} s/item)")
    for e in erros + extras:
        print("   -", e, flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for m in sys.argv[1:] or ["gemma4:e4b-it-qat"]:
        try:
            avaliar(m)
        except ErroLocal as e:
            print(f"{m}: falhou: {e}")

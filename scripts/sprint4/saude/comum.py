"""Leitura rápida de DBC/DBF e contas simples, usadas pelos scripts da frente."""
import math
from pathlib import Path
import numpy as np
import datasus_dbc

BASE = Path(__file__).resolve().parents[3] / "data/sprint4/saude"
RAW = BASE / "raw"
FOR = "230440"
CAPITAIS = {"110020": "Porto Velho", "120040": "Rio Branco", "130260": "Manaus", "140010": "Boa Vista",
 "150140": "Belém", "160030": "Macapá", "172100": "Palmas", "211130": "São Luís", "221100": "Teresina",
 "230440": "Fortaleza", "240810": "Natal", "250750": "João Pessoa", "261160": "Recife", "270430": "Maceió",
 "280030": "Aracaju", "292740": "Salvador", "310620": "Belo Horizonte", "320530": "Vitória",
 "330455": "Rio de Janeiro", "355030": "São Paulo", "410690": "Curitiba", "420540": "Florianópolis",
 "431490": "Porto Alegre", "500270": "Campo Grande", "510340": "Cuiabá", "520870": "Goiânia", "530010": "Brasília"}


def ler(nome, campos):
    """Devolve {campo: vetor de texto} de um DBC. O DBF fica ao lado, em raw/."""
    dbc = RAW / f"{nome}.dbc"
    dbf = RAW / f"{nome}.dbf"
    if not dbf.exists():
        datasus_dbc.decompress(str(dbc), str(dbf))
    b = dbf.read_bytes()
    n, cab, tam = int.from_bytes(b[4:8], "little"), int.from_bytes(b[8:10], "little"), int.from_bytes(b[10:12], "little")
    nomes, tipos, off, pos = [], [], [], 1
    i = 32
    while b[i] != 13:
        nm = b[i:i + 11].split(b"\0")[0].decode("latin1"); w = b[i + 16]
        nomes.append(nm); tipos.append(f"S{w}"); off.append(pos); pos += w; i += 32
    falta = [c for c in campos if c not in nomes]
    if falta:
        raise KeyError(f"{nome}: sem {falta}")
    t = np.frombuffer(b, np.dtype({"names": nomes, "formats": tipos, "offsets": off, "itemsize": tam}), n, cab)
    return {c: np.char.strip(np.char.decode(t[c], "latin1"), " \0") for c in campos}


def wilson(x, n, z=1.959964):
    p = x / n; d = 1 + z * z / n; c = p + z * z / 2 / n
    h = z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n)
    return 100 * (c - h) / d, 100 * (c + h) / d

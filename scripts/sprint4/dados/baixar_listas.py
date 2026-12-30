# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Baixa as listas de postos (PDF ou imagem) ligadas nos avisos da Prefeitura. Um acesso por vez, 1,5 s entre eles.
As imagens foram lidas a olho; os nomes estão em avisos.py. uv run scripts/sprint4/dados/baixar_listas.py"""
import hashlib, json, time, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

DIR = Path(__file__).resolve().parents[3] / "data/sprint4/dados/raw/avisos/listas"
S = "https://ms.dados.sms.fortaleza.ce.gov.br/"; I = "https://www.fortaleza.ce.gov.br/images/"; M = I + "images3/midias/2026/"
LISTAS = {
    "01-10_farmacias": S + "aberturafarmaciaolo1001.pdf",
    "02-21": S + "aberturadepostos21fev22fev.jpeg", "02-28": S + "uapsfimdesemana28020103.png", "02-28_bucal": S + "LOCAIS2DIAB.pdf",
    "03-07": S + "POSTODESAUDEABERTO07E080326.jpeg", "03-14": S + "UAPSFIMDESEMNA140326.pdf", "03-21": S + "Postossazonalidade210326e220326.jpeg",
    "04-04": I + "0710/1_4_SMS.jpeg", "06-06": S + "Postosabertos04a06_06.pdf", "09-05": I + "0119/03_09_2026_Postos_abertos.jpeg",
    "10-10": M + "Outubro/08-10-2026-SMS-postos.jpeg", "10-31": M + "Outubro/3/30 a 02 Postos fim de semana.png", "11-21": M + "Novembro/4/19-11-2026-Postos.png",
    "04-11": S + "SAZONALIDADE_11A1304.pdf", "04-18": S + "UAPS18192104.pdf", "04-25": S + "UAPS25e2604.pdf",
    "05-16": I + "images3/midias/Saude/UAPS-16e17.05.png", "05-30": S + "UAPS_30_e_31_05.pdf",
    "06-13": S + "UAPS13e14.pdf", "06-20": S + "UAPS202106.pdf", "06-27": S + "a4UAPS27e2806.pdf",
    "07-04": S + "a4UAPS04e0507.pdf", "07-11": S + "a4UAPS11e1207.pdf", "07-18": S + "a4UAPS18e1907.pdf", "07-25": S + "a4UAPS25e2607.pdf",
    "08-01": I + "WhatsApp_Image_2026-07-31_at_15.18.08.jpeg", "08-08": M + "Agosto/1/07-08-2026-SMS-0000.jpeg",
    "08-15": M + "Agosto/2/15-e-16-SMS-postos-fim-de-semana.png", "08-22": M + "Agosto/2/20-08-2026-SMS-003.png", "08-22_bucal": S + "mutiraosaudebucal2208.pdf",
    "08-29": M + "Agosto/4/27-08-2026-SMS-002.jpeg", "09-12": M + "Setembro/1/10-09-2026-postosfimdesemana.png", "09-19": M + "Setembro/3/17-09-2026-SMS-000.jpeg",
    "10-03": M + "Outubro/02-10-2026-Posto.jpeg", "10-17": M + "Outubro/1/16-10-2026-SMS.png", "11-07": M + "Novembro/1/06-11-2026-SMS-Postos.jpeg",
    "11-14": M + "Novembro/3/13-11-2026-Postos.png", "11-28": M + "Novembro/5/28--29-11_postosfimdesemana.png", "12-05": M + "Dezembro/04-12-2026-Postos.jpeg",
    "12-12": M + "Dezembro/1/11-12-2026-Postos.jpeg", "12-19": M + "Dezembro/2/19e20.12_postosfimdesemana.jpg.jpeg",
}
if __name__ == "__main__":
    DIR.mkdir(parents=True, exist_ok=True); reg = DIR / "registro.json"
    R = json.loads(reg.read_text("utf-8")) if reg.exists() else {}
    for k, u in LISTAS.items():
        f = DIR / (k + "." + u.rsplit(".", 1)[1].lower())
        if f.exists(): continue
        time.sleep(1.5)
        try:
            with urllib.request.urlopen(urllib.request.Request(urllib.parse.quote(u, safe=":/"), headers={"User-Agent": "Mozilla/5.0 (compatible; pesquisa-dados-abertos)"}), timeout=60) as r: b = r.read()
            f.write_bytes(b); R[k] = {"url": u, "arquivo": f.name, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest(), "coletado_em_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        except Exception as e: R[k] = {"url": u, "erro": str(e)}
        print(k, R[k].get("bytes"), R[k].get("erro", ""), flush=True)
    reg.write_text(json.dumps(R, ensure_ascii=False, indent=1), "utf-8")

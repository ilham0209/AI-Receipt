import json
from pathlib import Path

import numpy as np

from rag.guide_chunker import muat_petikan
from rag.embedding_client import tukar_vektor

# Tempat simpan hasil, supaya vektor tidak perlu dikira setiap kali
FOLDER_INDEKS = Path(__file__).parent / "index"
FAIL_VEKTOR = FOLDER_INDEKS / "vektor.npy"
FAIL_PETIKAN = FOLDER_INDEKS / "petikan.json"


# Kira vektor bagi semua petikan, kemudian simpan kedua-duanya
def bina():
    semua = muat_petikan()
    # Konteks disertakan supaya vektor tahu tajuk induk dan had
    vektor = tukar_vektor([p["konteks"] + p["teks"] for p in semua])

    FOLDER_INDEKS.mkdir(exist_ok=True)
    np.save(FAIL_VEKTOR, vektor)
    FAIL_PETIKAN.write_text(
        json.dumps(semua, ensure_ascii=False, indent=2), encoding="utf-8"
    )


# Baca semula indeks: baris ke-i dalam vektor ialah petikan ke-i
def muat_indeks():
    vektor = np.load(FAIL_VEKTOR)
    semua = json.loads(FAIL_PETIKAN.read_text(encoding="utf-8"))
    return semua, vektor


# Bina indeks, kemudian baca semula untuk pastikan ia betul
if __name__ == "__main__":
    bina()
    semua, vektor = muat_indeks()

    print("Bilangan petikan:", len(semua))
    print("Bentuk vektor   :", vektor.shape)
    print("Ada nilai rosak :", bool(np.isnan(vektor).any()))
    print("Baris pertama   :", semua[0]["kod"], "| tahun", semua[0]["tahun"])
    print("Baris terakhir  :", semua[-1]["kod"], "| ms", semua[-1]["muka_mula"])
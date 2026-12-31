import re
from pathlib import Path

from pypdf import PdfReader

FAIL_PDF = Path(__file__).parent / "documents" / "notapenerangan_be2025_1.pdf"
HALAMAN_MULA = 17
HALAMAN_AKHIR = 33


def baca_halaman(fail_pdf):
    pembaca = PdfReader(fail_pdf)
    hasil = []
    for nombor, halaman in enumerate(pembaca.pages, start=1):
        teks = halaman.extract_text()
        hasil.append({"halaman_pdf": nombor, "teks": teks})
    return hasil

def ambil_pelepasan(semua):
    return [h for h in semua if HALAMAN_MULA <= h["halaman_pdf"] <= HALAMAN_AKHIR]


def cari_kod(halaman):
    hasil = {}
    for h in halaman:
        for nombor in re.findall(r"^G(\d+)", h["teks"], re.MULTILINE):
            senarai = hasil.setdefault(int(nombor), [])
            if h["halaman_pdf"] not in senarai:
                senarai.append(h["halaman_pdf"])
    return hasil

if __name__ == "__main__":
    pelepasan = ambil_pelepasan(baca_halaman(FAIL_PDF))
    print("Halaman pelepasan:", len(pelepasan))

    kod = cari_kod(pelepasan)
    for nombor in range(1, 24):
        print(f"G{nombor}", "|", kod.get(nombor, "TIADA"))

    print("\n===== AWAL HALAMAN 17 =====")
    print(pelepasan[0]["teks"][:500])
    print("\n===== AKHIR HALAMAN 33 =====")
    print(pelepasan[-1]["teks"][-500:])
import sys
import tempfile
from pathlib import Path

from image_straightener import luruskan
from receipt_reader import baca_butiran, salin_resit
from rag.tax_relief_checker import semak_cukai
from rag.receipt_item_extractor import ambil_item, ambil_tahun


# Baca gambar resit menjadi teks, guna kod Fasa 1 tanpa mengubahnya
def baca_teks(fail_gambar):
    # Folder sementara dipadam sendiri selepas selesai
    with tempfile.TemporaryDirectory() as folder:
        fail_lurus = str(Path(folder) / "lurus.jpg")
        luruskan(fail_gambar, fail_lurus)
        return salin_resit(fail_lurus)


# Semak setiap item dalam satu resit. tahun boleh diberi untuk simulasi
def semak_resit(teks, tahun=None):
    # Fasa 1 membaca nama kedai dan tarikh sekali gus
    butiran = baca_butiran(teks)
    if tahun is None:
        tahun = ambil_tahun(butiran["tarikh"])
    # Tanpa tahun, kita tidak tahu panduan mana yang terpakai
    if tahun is None:
        return {"tahun": None, "masalah": "tarikh tidak dapat dibaca", "item": []}

    # Jika nama kedai tidak dapat dibaca, guna teks kosong
    kedai = butiran["kedai"] or ""
    hasil = []
    for nama in ambil_item(teks):
        # ** menyalin semua medan jawapan ke dalam dictionary baru
        hasil.append({"item": nama, **semak_cukai(nama, tahun, kedai)})
    return {"tahun": tahun, "masalah": "", "item": hasil}


# Guna: python -m rag.receipt_tax_pipeline <gambar> [tahun simulasi]
if __name__ == "__main__":
    simulasi = int(sys.argv[2]) if len(sys.argv) > 2 else None
    teks = baca_teks(sys.argv[1])
    print("===== TEKS RESIT =====")
    print(teks)

    hasil = semak_resit(teks, simulasi)
    print("\n===== HASIL =====")
    print("Tahun:", hasil["tahun"], "(SIMULASI)" if simulasi else "", hasil["masalah"])
    for h in hasil["item"]:
        print(f"{h['item'][:35]:<35} | {h['keputusan']:<15} | {h['rujukan'] or h['sebab'] or h['masalah']}")
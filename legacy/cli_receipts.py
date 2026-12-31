# PROGRAM UTAMA: proses semua gambar resit dalam folder "inbox".
# Luruskan, baca guna AI, semak kiraan, kemudian simpan ke database.
from pathlib import Path
from receipt_validator import semak

import ollama

from image_straightener import luruskan
from receipt_reader import baca_butiran, baca_resit, ialah_resit, salin_resit
from legacy.sqlite_store import cap_jari, pernah_diproses, simpan_resit, tanda_diproses

Path("processed").mkdir(exist_ok=True)

for fail in sorted(Path("inbox").iterdir()):
    if fail.suffix.lower() not in [".jpg", ".jpeg", ".png"]:
        continue

    # Langkau kalau gambar ini pernah diproses.
    cap = cap_jari(fail)
    if pernah_diproses(cap):
        print(fail.name, "| langkau, pernah diproses")
        continue

    # Luruskan dan baca tulisan.
    fail_lurus = "processed/" + fail.name
    luruskan(str(fail), fail_lurus)
    try:
        teks = salin_resit(fail_lurus)
    except ollama.ResponseError:
        print(fail.name, "| AI gagal membaca, akan dicuba semula nanti")
        continue

    # Tolak kalau bukan resit.
    if not ialah_resit(teks):
        print(fail.name, "| DITOLAK, bukan resit")
        Path(fail_lurus).unlink()
        tanda_diproses(cap, "DITOLAK")
        continue

    # Ambil nombor dan semak.
    data = baca_resit(teks)
    status = semak(data, teks)

    # Minta gambar baru kalau jumlah tidak dapat disahkan.
    if status == "MUAT NAIK SEMULA":
        print(fail.name, "| Jumlah tidak dapat disahkan. Sila muat naik gambar yang lebih jelas.")
        Path(fail_lurus).unlink()
        tanda_diproses(cap, status)
        continue

    # Tambah nama kedai, tarikh dan nombor resit, kemudian simpan.
    data.update(baca_butiran(teks))

    if simpan_resit(teks, data, status):
        print(fail.name, "| disimpan |", status, "|", data)
    else:
        print(fail.name, "| sudah ada, tidak disimpan")
    tanda_diproses(cap, status)
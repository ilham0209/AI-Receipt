# PROGRAM UTAMA: proses semua gambar resit dalam folder "masuk".
# Luruskan, baca guna AI, semak kiraan, kemudian simpan ke database.
from pathlib import Path

from lurus import luruskan
from pembaca import baca_resit, salin_teks
from simpan import simpan_resit


# Tentukan sama ada bacaan AI boleh dipercayai.
def semak(data):
    jumlah = data["jumlah"]
    ada_tunai = data["tunai"] is not None and data["baki"] is not None

    if jumlah is None:
        return "SEMAK"
    if data["kad"] == jumlah:
        return "OK"
    if ada_tunai and round(data["tunai"] - data["baki"], 2) == jumlah:
        return "OK"
    return "SEMAK"


Path("siap").mkdir(exist_ok=True)

for fail in sorted(Path("masuk").glob("*.jpg")):
    fail_lurus = "siap/" + fail.name
    luruskan(str(fail), fail_lurus)

    teks = salin_teks(fail_lurus)
    data = baca_resit(teks)
    status = semak(data)

    if simpan_resit(teks, data, status):
        print(fail.name, "| disimpan |", status, "|", data)
    else:
        print(fail.name, "| sudah ada, tidak disimpan")
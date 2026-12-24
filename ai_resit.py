# PROGRAM UTAMA: proses semua gambar resit dalam folder "masuk".
# Luruskan, baca guna AI, semak kiraan, kemudian simpan ke database.
from pathlib import Path

from lurus import luruskan
from pembaca import baca_resit, salin_teks, ialah_resit
from simpan import simpan_resit


# Tentukan sama ada bacaan AI boleh dipercayai.
def semak(data, teks):
    jumlah = data["jumlah"]
    ada_tunai = data["tunai"] is not None and data["baki"] is not None
    ada_kad = any(kata in teks.lower() for kata in ["kad", "card", "visa"])

    if jumlah is None:
        return "SEMAK"
    if ada_tunai and round(data["tunai"] - data["baki"], 2) == jumlah:
        return "OK"
    if ada_kad and data["kad"] == jumlah:
        return "OK"
    return "SEMAK"


Path("siap").mkdir(exist_ok=True)

for fail in sorted(Path("masuk").iterdir()):
    if fail.suffix.lower() not in [".jpg", ".jpeg", ".png"]:
        continue
    fail_lurus = "siap/" + fail.name
    luruskan(str(fail), fail_lurus)

    teks = salin_teks(fail_lurus)

    if not ialah_resit(teks):
        print(fail.name, "| DITOLAK, bukan resit")
        Path(fail_lurus).unlink()
        continue

    data = baca_resit(teks)
    status = semak(data, teks)

    if simpan_resit(teks, data, status):
        print(fail.name, "| disimpan |", status, "|", data)
    else:
        print(fail.name, "| sudah ada, tidak disimpan")
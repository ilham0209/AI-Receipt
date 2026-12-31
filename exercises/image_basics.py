# Luruskan gambar, salin tulisannya, kemudian ambil nombor. Belum simpan ke database.
import time
from image_straightener import luruskan
from receipt_reader import baca_resit, salin_teks

for fail in ["resit1.jpg", "resit2.jpg", "resit3.jpg"]:
    fail_lurus = "lurus_" + fail
    luruskan(fail, fail_lurus)

    mula = time.time()
    teks = salin_teks(fail_lurus)
    data = baca_resit(teks)

    print("=====", fail, "|", round(time.time() - mula, 1), "saat")
    print(teks)
    print(data)
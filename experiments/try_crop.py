# EKSPERIMEN: uji belah dua automatik pada lima resit sebenar.
import cv2
import ollama
from receipt_reader import salin_teks
from image_cropper import belah_dua

# Awal nama fail, dan teks yang patut dijumpai.
ujian = [
    ("493bfc23", ["2026.04.26", "0002604261806396", "16.00"]),
    ("7efe6216", ["08/Dec/2026", "006668", "45.00"]),
    ("801f2ec0", ["18/11/2025", "458-10641017-8-3861287-5", "13.90"]),
    ("9e2807e0", ["10/08/2026", "73409", "78.00"]),
    ("c5d96544", ["17 Dec 2026", "000200049847010020", "38.75"]),
]

markah = 0

for nama, dicari in ujian:
    # Cari fail dalam folder processed yang bermula dengan nama ini.
    from pathlib import Path
    fail = next(Path("processed").glob(nama + "*"))

    teks = ""
    for gambar in belah_dua(cv2.imread(str(fail))):
        cv2.imwrite("sementara.jpg", gambar)
        try:
            teks += salin_teks("sementara.jpg") + "\n"
        except ollama.ResponseError as ralat:
            print("   AI gagal:", ralat)

    hilang = [d for d in dicari if d not in teks]
    markah += len(dicari) - len(hilang)
    print(nama, "|", len(dicari) - len(hilang), "/ 3 | tak jumpa:", hilang)

print("Markah:", markah, "/ 15")
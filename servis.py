# SERVIS: buka sistem baca resit sebagai API supaya .NET boleh memanggilnya.
# Tidak menyimpan ke database. Kerja itu akan dibuat oleh .NET.
import tempfile
from pathlib import Path

import cv2
import ollama
from fastapi import FastAPI, HTTPException, UploadFile

from lurus import luruskan
from pembaca import baca_butiran, baca_resit, ialah_resit, salin_resit
from semakan import semak

app = FastAPI(title="AI Resit")


@app.post("/baca")
def baca(gambar: UploadFile):
    # Simpan gambar dalam folder sementara yang dipadam secara automatik.
    with tempfile.TemporaryDirectory() as folder:
        asal = Path(folder) / "asal.jpg"
        lurus = Path(folder) / "lurus.jpg"
        asal.write_bytes(gambar.file.read())

        if cv2.imread(str(asal)) is None:
            raise HTTPException(400, "Fail ini bukan gambar yang sah.")

        luruskan(str(asal), str(lurus))
        try:
            teks = salin_resit(str(lurus))
        except (ollama.ResponseError, ConnectionError):
            raise HTTPException(503, "AI tidak dapat membaca gambar sekarang. Cuba lagi.")

    if not ialah_resit(teks):
        return {"status": "DITOLAK"}

    data = baca_resit(teks)
    status = semak(data, teks)
    if status == "MUAT NAIK SEMULA":
        return {"status": status}

    data.update(baca_butiran(teks))
    return {"status": status, **data}
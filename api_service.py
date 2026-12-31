# SERVIS: buka sistem baca resit sebagai API supaya .NET boleh memanggilnya.
# Tidak menyimpan ke database. Kerja itu akan dibuat oleh .NET.
import tempfile
from functools import lru_cache
from pathlib import Path

import cv2
import ollama
from fastapi import FastAPI, Form, HTTPException, UploadFile

from image_straightener import luruskan
from receipt_reader import baca_butiran, baca_resit, ialah_resit, salin_resit
from rag.receipt_tax_pipeline import semak_resit
from receipt_validator import semak

app = FastAPI(title="AI Resit")


# Gambar kepada teks. 20 hasil terakhir diingat dalam memori,
# jadi /cukai tidak perlu membaca semula gambar yang sama selepas /baca.
@lru_cache(maxsize=20)
def baca_teks(gambar: bytes) -> str:
    # Simpan gambar dalam folder sementara yang dipadam secara automatik.
    with tempfile.TemporaryDirectory() as folder:
        asal = Path(folder) / "asal.jpg"
        lurus = Path(folder) / "lurus.jpg"
        asal.write_bytes(gambar)

        if cv2.imread(str(asal)) is None:
            raise HTTPException(400, "Fail ini bukan gambar yang sah.")

        luruskan(str(asal), str(lurus))
        try:
            return salin_resit(str(lurus))
        except (ollama.ResponseError, ConnectionError):
            raise HTTPException(503, "AI tidak dapat membaca gambar sekarang. Cuba lagi.")


@app.post("/baca")
def baca(gambar: UploadFile):
    teks = baca_teks(gambar.file.read())

    if not ialah_resit(teks):
        return {"status": "DITOLAK"}

    data = baca_resit(teks)
    status = semak(data, teks)
    if status == "MUAT NAIK SEMULA":
        return {"status": status}

    data.update(baca_butiran(teks))
    return {"status": status, **data}


# Semak pelepasan cukai bagi setiap item dalam resit.
# tahun hanya untuk simulasi. Jika kosong, tahun dibaca daripada resit.
@app.post("/cukai")
def cukai(gambar: UploadFile, tahun: int | None = Form(None, ge=2020, le=2100)):
    teks = baca_teks(gambar.file.read())
    try:
        # Tolak penyata gaji dan dokumen lain sebelum menyemak apa-apa
        if not ialah_resit(teks):
            return {"tahun": None, "masalah": "dokumen ini bukan resit", "item": []}
        return semak_resit(teks, tahun)
    except (ollama.ResponseError, ConnectionError):
        raise HTTPException(503, "AI tidak dapat menyemak cukai sekarang. Cuba lagi.")
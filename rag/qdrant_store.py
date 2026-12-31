import atexit
from functools import cache

from qdrant_client import QdrantClient, models

from rag.index_builder import FOLDER_INDEKS, muat_indeks
from rag.numpy_search import ada_anak
from rag.embedding_client import tukar_vektor

# Koleksi dalam Qdrant sama seperti table dalam SQL
KOLEKSI = "panduan"


# Buka database sekali sahaja. Mod setempat: satu folder, tiada server
@cache
def buka():
    klien = QdrantClient(path=str(FOLDER_INDEKS / "qdrant"))
    # BARU: tutup sendiri apabila program tamat
    atexit.register(klien.close)
    return klien


# Isi database daripada indeks numpy, tanpa mengira vektor sekali lagi
def bina_koleksi():
    semua, vektor = muat_indeks()
    klien = buka()

    # Bina dari kosong setiap kali, supaya tiada data lama tertinggal
    if klien.collection_exists(KOLEKSI):
        klien.delete_collection(KOLEKSI)
    klien.create_collection(
        KOLEKSI,
        vectors_config=models.VectorParams(
            size=vektor.shape[1], distance=models.Distance.COSINE
        ),
    )

    # Satu point = satu baris: id, vektor, dan payload (semua medan petikan)
    points = [
        models.PointStruct(id=i, vector=vektor[i].tolist(), payload=p)
        for i, p in enumerate(semua)
        if not ada_anak(p["kod"], semua)
    ]
    klien.upsert(KOLEKSI, points)
    return len(points)


# BARU: sama seperti WHERE Tahun = @tahun, dikongsi oleh dua fungsi di bawah
def tapis_tahun(tahun):
    return models.Filter(
        must=[models.FieldCondition(key="tahun", match=models.MatchValue(value=tahun))]
    )


# BARU: ambil semua petikan bagi satu tahun, tanpa carian vektor
def ambil_semua(tahun):
    points, _ = buka().scroll(KOLEKSI, scroll_filter=tapis_tahun(tahun), limit=1000)
    return [point.payload for point in points]


# Cari seperti rag.numpy_search.cari, tetapi kerja penapisan dan susunan dibuat oleh Qdrant
def cari_qdrant(soalan, tahun, k=3):
    respons = buka().query_points(
        KOLEKSI,
        query=tukar_vektor([soalan])[0].tolist(),
        query_filter=tapis_tahun(tahun),
        limit=k,
    )
    # Bentuk yang sama seperti versi numpy: (skor, petikan)
    return [(point.score, point.payload) for point in respons.points]


if __name__ == "__main__":
    print("Petikan disimpan:", bina_koleksi())
# Uji: Qdrant mesti memberi petikan dan skor yang sama seperti versi numpy
from rag.numpy_search import cari
from rag.qdrant_store import buka, cari_qdrant

SOALAN = [
    ("Buku latihan matematik (buku pelajaran)", 2025),
    ("iPhone 16 128GB (telefon pintar)", 2025),
    ("Raket badminton (peralatan sukan)", 2025),
    ("Dental scaling and polishing (Rawatan gigi)", 2025),
    ("Monthly gym membership", 2025),
    ("Electric breast pump", 2025),
    ("Beras 5kg (Makanan)", 2025),
    ("Buku latihan matematik (buku pelajaran)", 2024),
]

betul = 0
for soalan, tahun in SOALAN:
    lama = cari(soalan, tahun)
    baru = cari_qdrant(soalan, tahun)
    kod_lama = [p["kod"] for _, p in lama]
    kod_baru = [p["kod"] for _, p in baru]
    # Skor boleh berbeza sedikit kerana pembundaran, jadi beri ruang 0.001
    skor_sama = all(abs(a - b) < 0.001 for (a, _), (b, _) in zip(lama, baru))
    lulus = kod_lama == kod_baru and skor_sama
    betul += lulus
    print("LULUS" if lulus else "GAGAL", "|", soalan[:35], tahun, "|", kod_lama, kod_baru)

print(f"\nMarkah: {betul}/{len(SOALAN)}")
buka().close()
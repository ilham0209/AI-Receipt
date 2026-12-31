from rag.answer_validator import sahkan
from rag.guide_chunker import muat_petikan

BUKTI_BUKU = "Perbelanjaan bagi pembelian atau langganan buku, jurnal, majalah"
BUKTI_LUCAH = "TIDAK termasuk bahan bacaan yang terlarang seperti majalah lucah"
BUKTI_BERAS = "Sekiranya taksiran suami dan isteri dibuat secara berasingan"
BUKTI_REKAAN = "Pembelian buku dibenarkan sehingga RM5,000 setahun"

# (nama kes, keputusan LLM, kod, bukti, keputusan akhir yang betul)
KES = [
    ("bukti betul", "MUNGKIN_LAYAK", "G9(i)", BUKTI_BUKU, "MUNGKIN_LAYAK"),
    ("bukti rekaan", "MUNGKIN_LAYAK", "G9(i)", BUKTI_REKAAN, "TIDAK_PASTI"),
    ("bukti betul, kod salah", "MUNGKIN_LAYAK", "G9(ii)", BUKTI_BUKU, "TIDAK_PASTI"),
    ("tiada kod", "MUNGKIN_LAYAK", "TIADA", BUKTI_BUKU, "TIDAK_PASTI"),
    ("bukti kosong", "MUNGKIN_LAYAK", "G9(i)", "", "TIDAK_PASTI"),
    ("pengecualian betul", "DIKECUALIKAN", "G9(i)", BUKTI_LUCAH, "DIKECUALIKAN"),
    ("kes beras", "DIKECUALIKAN", "G12", BUKTI_BERAS, "TIDAK_PASTI"),
    ("tidak berkaitan", "TIDAK_BERKAITAN", "TIADA", "", "TIDAK_BERKAITAN"),
]

# Bentuk sama seperti hasil carian: (skor, petikan)
hasil = [(1.0, p) for p in muat_petikan()]

betul = 0
for nama, keputusan, kod, bukti, jangkaan in KES:
    jawapan = {"keputusan": keputusan, "kod": kod, "bukti": bukti, "sebab": ""}
    akhir = sahkan(jawapan, hasil)
    lulus = akhir["keputusan"] == jangkaan
    betul += lulus
    print("LULUS" if lulus else "GAGAL", "|", nama, "|", akhir["keputusan"], "|", akhir["masalah"])

print(f"\nMarkah: {betul}/{len(KES)}")
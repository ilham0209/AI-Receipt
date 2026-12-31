# Banding: adakah nama kedai membantu LLM memahami item yang disingkatkan?
from rag.numpy_search import cari
from rag.item_describer import huraikan
from rag.category_classifier import KATEGORI_BIASA, pilih_kategori

# Semua item ini tidak layak, jadi memilih kod G ialah SALAH
CONTOH = [
    ("Low chair 100 – Bro", "DECATHLON"),
    ("BETIK", "SABASUN HYPERRUNCIT SDN BHD"),
    ("OREN L", "SABASUN HYPERRUNCIT SDN BHD"),
    ("KC PANJANG", "SABASUN HYPERRUNCIT SDN BHD"),
    ("AYAM SEGAR STD GRED", "SABASUN HYPERRUNCIT SDN BHD"),
    ("FRAME MJ-RJ-030/C1", "FACTORY EYEWEAR (SRI GOMBAK) SDN BHD"),
    ("LENS TECHNO-FSV 1.56 UV400 HMC", "FACTORY EYEWEAR (SRI GOMBAK) SDN BHD"),
    ("PREPAID ENV L 2KG 1", "Pos Malaysia Berhad"),
    ("Pos Coverage 1", "Pos Malaysia Berhad"),
]

salah = {"tanpa kedai": 0, "dengan kedai": 0}
for item, kedai in CONTOH:
    print(f"\n{item}")
    # Jalankan item yang sama dua kali, hanya nama kedai yang berbeza
    for versi, nama_kedai in [("tanpa kedai", ""), ("dengan kedai", kedai)]:
        huraian = huraikan(item, nama_kedai)
        soalan = f"{item} ({huraian})"
        dipilih = pilih_kategori(soalan, cari(soalan, 2025))
        if dipilih not in KATEGORI_BIASA:
            salah[versi] += 1
        print(f"  {versi:<12} | {huraian[:40]:<40} | {dipilih}")

print("\nJumlah SALAH:", salah)
# Uji pembetulan ejaan nama kedai. Kod sahaja, tiada LLM, jadi pantas.
from receipt_reader import cari_baris_serupa

RESIT = """KEDAI SERBANEKA CONTOH
**CONTOH UJIAN SAHAJA**
Tarikh 12/08/2025
No Resit D0004
Buku Latihan Matematik 15.90
Teh Tarik 2.50
JUMLAH 132.40"""

# (nama daripada LLM, teks resit, baris yang betul, atau None jika nama itu direka)
KES = [
    ("Serbanaeka Contoh", RESIT, "KEDAI SERBANEKA CONTOH"),
    ("kedai serbaneka contoh", RESIT, "KEDAI SERBANEKA CONTOH"),
    ("Warung Pak Contoh", "WARUNG PAK C0NTOH\nNasi Lemak 8.00", "WARUNG PAK C0NTOH"),
    ("Kedai Runcit Maju", RESIT, None),
    ("Restoran Selera Kita", RESIT, None),
    ("Kedai Makan", "Nasi Lemak 8.00\nJumlah 8.00", None),
    ("Kedai Makan", "", None),
]

markah = 0
for nama, teks, betul in KES:
    jawapan = cari_baris_serupa(nama, teks)
    markah += jawapan == betul
    print("LULUS" if jawapan == betul else "GAGAL", "|", nama, "|", jawapan)

print(f"\nMarkah: {markah}/{len(KES)}")

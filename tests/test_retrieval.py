import sys

from rag.numpy_search import cari, cari_item

# Tambah "huraian" pada arahan untuk mengukur versi query rewriting
fungsi_cari = cari_item if "huraian" in sys.argv else cari
print("Versi:", fungsi_cari.__name__)

# Set bangun: boleh dilihat dan digunakan untuk membaiki carian
BANGUN = [
    ("Buku latihan matematik", "G9(i)"),
    ("Monthly gym membership", "G10(iv)"),
    ("Raket badminton", "G10(i)"),
    ("Cermin mata", "G3"),
    ("iPhone 16 128GB", "G9(ii)"),
    ("Unifi Home 300Mbps bil Mac", "G9(iii)"),
    ("Sewa gelanggang futsal 2 jam", "G10(ii)"),
    ("Yuran penyertaan larian 10km", "G10(iii)"),
    ("Dental scaling and polishing", "G6(iv)"),
    ("Influenza vaccine injection", "G6(iii)"),
    ("Yuran tadika bulan Januari", "G12"),
    ("Electric breast pump", "G11"),
]

# Set simpanan: lihat markah sahaja, jangan baiki kod berdasarkan set ini
SIMPANAN = [
    ("Novel Melayu", "G9(i)"),
    ("Samsung Galaxy Tab A9", "G9(ii)"),
    ("Bola sepak saiz 5", "G10(i)"),
    ("Swimming pool entrance ticket", "G10(ii)"),
    ("Full body medical check-up", "G7(i)"),
    ("Blood pressure monitor", "G7(ii)"),
    ("EV home charger installation", "G21(i)"),
    ("Mesin kompos sisa makanan", "G21(ii)"),
]


# Pulangkan kedudukan petikan yang betul (1 = teratas) dan kod yang teratas
def kedudukan(soalan, kod_betul):
    # k besar supaya semua petikan disusun
    kod = [p["kod"] for _, p in fungsi_cari(soalan, 2025, k=1000)]
    return kod.index(kod_betul) + 1, kod[0]


# Kira hit@k: berapa soalan yang jawapannya ada dalam k teratas
def papar_markah(nama, senarai):
    for k in (1, 3, 5):
        kena = sum(1 for n in senarai if n <= k)
        print(f"{nama} hit@{k}: {kena}/{len(senarai)}")


# Set bangun: papar butiran setiap soalan
hasil_bangun = []
for soalan, kod_betul in BANGUN:
    nombor, teratas = kedudukan(soalan, kod_betul)
    hasil_bangun.append(nombor)
    print(f"tempat {nombor:>2} | betul {kod_betul:<8} | teratas {teratas:<8} | {soalan}")

# Set simpanan: kira sahaja, tanpa butiran
hasil_simpanan = [kedudukan(soalan, kod)[0] for soalan, kod in SIMPANAN]

print()
papar_markah("Bangun  ", hasil_bangun)
print()
papar_markah("Simpanan", hasil_simpanan)
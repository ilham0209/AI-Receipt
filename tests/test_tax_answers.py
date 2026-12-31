# BARU: sys diperlukan untuk membaca arahan, seperti args dalam Main
import sys

# BARU: import kedua-dua versi
from rag.tax_relief_checker import semak_cukai
from rag.legacy_answerer import jawab

# BARU: pilih fungsi yang hendak diuji. Tanpa "lama", guna versi baru
fungsi_jawab = jawab if "lama" in sys.argv else semak_cukai
print("Versi:", fungsi_jawab.__name__)

# (item resit, keputusan yang betul, kod yang betul)
KES = [
    ("Majalah Dewan Masyarakat", "MUNGKIN_LAYAK", "G9(i)"),
    ("Laptop Acer Aspire 5", "MUNGKIN_LAYAK", "G9(ii)"),
    ("Time Fibre bil bulanan", "MUNGKIN_LAYAK", "G9(iii)"),
    ("Bola tampar Mikasa", "MUNGKIN_LAYAK", "G10(i)"),
    ("Tiket masuk kolam renang", "MUNGKIN_LAYAK", "G10(ii)"),
    ("Yuran gim Anytime Fitness", "MUNGKIN_LAYAK", "G10(iv)"),
    ("Rawatan akar gigi", "MUNGKIN_LAYAK", "G6(iv)|G2"),    
    ("Yuran taska bulan Mac", "MUNGKIN_LAYAK", "G12"),
    ("Kanta lekap", "DIKECUALIKAN", "G3"),
    ("Basikal bermotor", "DIKECUALIKAN", "G10(i)"),
    ("Minyak masak 2kg", "TIDAK_BERKAITAN", "TIADA"),
    ("Nasi lemak ayam", "TIDAK_BERKAITAN", "TIADA"),
    ("Petrol RON95", "TIDAK_BERKAITAN", "TIADA"),
    ("Baju kemeja lelaki", "TIDAK_BERKAITAN", "TIADA"),
    ("Kerusi pejabat", "TIDAK_BERKAITAN", "TIADA"),
    ("Tiket wayang", "TIDAK_BERKAITAN", "TIADA"),
]
# Item yang belum pernah dilihat oleh kod. Kunci ditulis sebelum ujian dijalankan
SIMPANAN = [
    ("Creatine", "TIDAK_BERKAITAN", "TIADA"),
    ("RainCoat", "TIDAK_BERKAITAN", "TIADA"),
    ("Casio Watch", "TIDAK_BERKAITAN", "TIADA"),
    ("Neflix 1 Month", "TIDAK_BERKAITAN", "TIADA"),
    ("Kasut Sukan", "TIDAK_BERKAITAN", "TIADA"),
    ("Laptop Macbook M3", "MUNGKIN_LAYAK", "G9(ii)"),
    ("Yuran Degree Semester 6", "MUNGKIN_LAYAK", "G5"),
    ("Atomic Habits James Clear", "MUNGKIN_LAYAK", "G9(i)"),
    ("HPV Vaccine Dose 1", "MUNGKIN_LAYAK", "G6(iii)"),
    ("Omron Digital Thermometer", "MUNGKIN_LAYAK", "G7(ii)"),
]

# Jika arahan ada perkataan "simpanan", guna senarai ini menggantikan KES
if "simpanan" in sys.argv:
    KES = SIMPANAN


# BETUL = tepat, SELAMAT = sistem mengaku tidak pasti, SALAH = yakin tetapi silap
def nilai(j, keputusan, kod):
    if j["keputusan"] == keputusan and j["kod"] in kod.split("|"):
          return "BETUL"
    if j["keputusan"] == "TIDAK_PASTI":
        return "SELAMAT"
    return "SALAH"


kiraan = {"BETUL": 0, "SELAMAT": 0, "SALAH": 0}
for item, keputusan, kod in KES:
    # BARU: panggil fungsi yang dipilih di atas
    j = fungsi_jawab(item, 2025)
    n = nilai(j, keputusan, kod)
    kiraan[n] += 1
    print(f"{n:<7} | {item:<26} | {j['keputusan']:<15} | {j['kod']:<8} | {j['masalah']}")
    # Untuk jawapan yang tidak tepat, papar jangkaan dan bukti
    if n != "BETUL":
        print(f"          jangkaan: {keputusan} {kod}")
        print(f"          bukti   : {j['bukti'][:90]}")

print("\nJumlah:", kiraan)
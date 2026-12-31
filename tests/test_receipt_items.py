# Uji senarai item dan tahun. Semua resit di sini rekaan.
from rag.receipt_item_extractor import ambil_item, ambil_tahun
from rag.answer_validator import ringkaskan

RESIT = [
    ("""KEDAI BUKU REKAAN
12/03/2025
Buku Latihan Matematik T4 15.90
Pen Pilot G2 0.5 4.50
Majalah Sains 8.00
SUBTOTAL 28.40
TOTAL 28.40
CASH 50.00
CHANGE 21.60""",
     ["Buku Latihan Matematik T4", "Pen Pilot G2 0.5", "Majalah Sains"]),
    ("""SPORTS REKAAN SDN BHD
Invoice Date: 2025.08.14
1 x BADMINTON RACKET AX99 289.00
2 x SHUTTLECOCK TUBE 70.00
1 x FOLDING CHAIR 59.00
Member Discount -10.00
Total 408.00
Visa 408.00""",
     ["BADMINTON RACKET AX99", "SHUTTLECOCK TUBE", "FOLDING CHAIR"]),
    ("""KLINIK PERGIGIAN REKAAN
Tarikh: 05-11-25
Scaling & Polishing 120.00
Dental X-Ray 45.00
Jumlah 165.00
Kad Debit 165.00""",
     ["Scaling & Polishing", "Dental X-Ray"]),
    ("""PASARAYA REKAAN
23/12/2026
Beras Wangi 5kg 32.90
Minyak Masak 2kg 13.50
Beg Plastik 0.20
Jumlah 46.60
Pembundaran 0.00
Tunai 50.00
Baki 3.40""",
     ["Beras Wangi 5kg", "Minyak Masak 2kg", "Beg Plastik"]),
]

TARIKH = [
    ("12/03/2025", 2025),
    ("08/Dec/2026", 2026),
    ("2026.04.26", 2026),
    ("05-11-25", 2025),
    ("23 Dis 2025", 2025),
    (None, None),
    ("tiada tarikh", None),
]

# Ujian tahun: kod sahaja, jadi pantas
betul = 0
for tarikh, jangkaan in TARIKH:
    tahun = ambil_tahun(tarikh)
    betul += tahun == jangkaan
    if tahun != jangkaan:
        print("Salah:", tarikh, "| dapat:", tahun, "| betul:", jangkaan)
print(f"Tahun: {betul}/{len(TARIKH)}")

# Ujian item: kira yang dijumpai, yang tertinggal dan yang berlebihan
jumpa = tertinggal = berlebihan = 0
for teks, jangkaan in RESIT:
    dapat = ambil_item(teks)
    set_betul = {ringkaskan(n) for n in jangkaan}
    set_dapat = {ringkaskan(n) for n in dapat}
    jumpa += len(set_betul & set_dapat)
    tertinggal += len(set_betul - set_dapat)
    berlebihan += len(set_dapat - set_betul)
    print(f"\n{teks.splitlines()[0]}\n  dapat: {dapat}")
    if set_betul != set_dapat:
        print(f"  betul: {jangkaan}")

print(f"\nItem: jumpa {jumpa}, tertinggal {tertinggal}, berlebihan {berlebihan}")
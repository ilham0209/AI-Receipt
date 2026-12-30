from rag.jawab import jawab

# (item resit, keputusan yang betul, kod yang betul)
KES = [
    ("Majalah Dewan Masyarakat", "MUNGKIN_LAYAK", "G9(i)"),
    ("Laptop Acer Aspire 5", "MUNGKIN_LAYAK", "G9(ii)"),
    ("Time Fibre bil bulanan", "MUNGKIN_LAYAK", "G9(iii)"),
    ("Bola tampar Mikasa", "MUNGKIN_LAYAK", "G10(i)"),
    ("Tiket masuk kolam renang", "MUNGKIN_LAYAK", "G10(ii)"),
    ("Yuran gim Anytime Fitness", "MUNGKIN_LAYAK", "G10(iv)"),
    ("Rawatan akar gigi", "MUNGKIN_LAYAK", "G6(iv)"),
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


# BETUL = tepat, SELAMAT = sistem mengaku tidak pasti, SALAH = yakin tetapi silap
def nilai(j, keputusan, kod):
    if j["keputusan"] == keputusan and j["kod"] == kod:
        return "BETUL"
    if j["keputusan"] == "TIDAK_PASTI":
        return "SELAMAT"
    return "SALAH"


kiraan = {"BETUL": 0, "SELAMAT": 0, "SALAH": 0}
for item, keputusan, kod in KES:
    j = jawab(item, 2025)
    n = nilai(j, keputusan, kod)
    kiraan[n] += 1
    print(f"{n:<7} | {item:<26} | {j['keputusan']:<15} | {j['kod']:<8} | {j['masalah']}")
    # Untuk jawapan yang tidak tepat, papar jangkaan dan bukti
    if n != "BETUL":
        print(f"          jangkaan: {keputusan} {kod}")
        print(f"          bukti   : {j['bukti'][:90]}")

print("\nJumlah:", kiraan)
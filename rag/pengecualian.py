import re

from rag.bina_indeks import muat_indeks

# Ambil teks selepas "tidak termasuk", berhenti di titik, koma bertitik atau kurungan
POLA_KECUALI = re.compile(r"tidak\s+termasuk\s+([^.;()\[\]]{3,150})", re.IGNORECASE)

# Pemisah antara benda yang dikecualikan, contoh "cermin mata dan kanta lekap"
POLA_PEMISAH = re.compile(r",|\bdan\b|\batau\b|\bseperti\b")


# Pecahkan teks kepada set perkataan huruf kecil
def ke_perkataan(teks):
    return set(re.findall(r"\w+", teks.lower()))

def kemaskan(teks):
    return " ".join(teks.lower().split())

# Senaraikan semua benda yang dikecualikan, bersama petikan asalnya
# def senarai_pengecualian(semua):
#     hasil = []
#     for p in semua:
#         # Cantumkan baris terputus dahulu
#         teks = " ".join(p["teks"].split())
#         for klausa in POLA_KECUALI.findall(teks):
#             for frasa in POLA_PEMISAH.split(klausa.lower()):
#                 if frasa.strip():
#                     hasil.append((frasa.strip(), p))
#     return hasil

# Senaraikan semua benda yang dikecualikan, bersama petikan asalnya
def senarai_pengecualian(semua):
    hasil = []
    for p in semua:
        for klausa in POLA_KECUALI.findall(kemaskan(p["teks"])):
            for frasa in POLA_PEMISAH.split(klausa):
                frasa = frasa.strip()
                # Jika petikan lain juga menyebutnya, ia mungkin layak di sana
                di_tempat_lain = any(
                    frasa in kemaskan(q["teks"]) for q in semua if q is not p
                )
                if frasa and not di_tempat_lain:
                    hasil.append((frasa, p))
    return hasil

# Pulangkan (frasa, petikan) jika item ini dikecualikan, atau None
def cari_pengecualian(item, semua):
    kata_item = ke_perkataan(item)
    for frasa, p in senarai_pengecualian(semua):
        kata_frasa = ke_perkataan(frasa)
        # Satu perkataan terlalu umum, contoh "majalah"
        if len(kata_item) < 2 or len(kata_frasa) < 2:
            continue
        # <= bermaksud "semua perkataan di kiri ada di kanan"
        if kata_frasa <= kata_item or kata_item <= kata_frasa:
            return frasa, p
    return None


# Lihat semua pengecualian, kemudian cuba beberapa item. Tiada LLM di sini
if __name__ == "__main__":
    semua, _ = muat_indeks()

    print("===== SENARAI PENGECUALIAN =====")
    for frasa, p in senarai_pengecualian(semua):
        print(f"{p['kod']:<8} | ms {p['muka_mula']} | {frasa}")

    # (item, kod yang dijangka, atau None jika tidak dikecualikan)
    contoh = [
        ("Kanta lekap", "G3"),
        ("Cermin mata Ray-Ban", "G3"),
        ("Basikal bermotor", "G10(i)"),
        ("Basikal lipat", None),
        ("Majalah Dewan Masyarakat", None),
        ("Majalah", None),
        ("Kerusi pejabat", None),
        ("Skim persaraan swasta", None),
    ]

    print("\n===== UJIAN =====")
    betul = 0
    for item, jangkaan in contoh:
        jumpa = cari_pengecualian(item, semua)
        kod = jumpa[1]["kod"] if jumpa else None
        betul += kod == jangkaan
        print("LULUS" if kod == jangkaan else "GAGAL", "|", item, "|", kod)
    print(f"\nMarkah: {betul}/{len(contoh)}")
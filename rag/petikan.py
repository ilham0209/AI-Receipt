import re

from rag.ambil_teks import FAIL_PDF, ambil_pelepasan, baca_halaman

# Calon: baris yang bermula dengan G dan nombor, contoh "G9" atau "G5(iii)]"
POLA_CALON = re.compile(r"^G\d+")

# Tajuk: kod, kemudian ruang, kemudian huruf besar, contoh "G9(i) Pembelian"
POLA_TAJUK = re.compile(r"^G\d+[a-z]?(\([ivx]+\))?\s+[A-Z]")

# Kod sahaja dalam satu baris, contoh "G12" (tajuknya di baris bawah)
POLA_KOD_SAHAJA = re.compile(r"^G\d+[a-z]?(\([ivx]+\))?$")

# Baris yang belum habis, contoh "G22(i) atau"
POLA_BERSAMBUNG = re.compile(r"(\b(atau|dan|hingga|untuk|ruang)|,)$")

# Ambil kod di awal tajuk, contoh "G9(i)" daripada "G9(i) Pembelian atau"
POLA_KOD = re.compile(r"^G\d+[a-z]?(\([ivx]+\))?")

# Ayat had bersama, contoh "Jumlah potongan untuk G9 adalah terhad kepada RM2,500"
POLA_HAD = re.compile(
    r"Jumlah\s+potongan\s+untuk\s+(.{1,100}?)\s+adalah\s+terhad\s+kepada\s+(RM[\d,]+)",
    re.DOTALL,
)

# Tahun panduan, disimpan dalam setiap petikan
TAHUN_TAKSIRAN = 2025

# G23 hanya jumlah keseluruhan, jadi kita berhenti di situ
KOD_TAMAT = "G23"


# Tentukan sama ada satu baris ialah tajuk item, sebutan sahaja, atau bukan calon
# def jenis_baris(baris):
#     if not POLA_CALON.match(baris):
#         return None
#     if POLA_TAJUK.match(baris):
#         return "TAJUK"
#     return "SEBUTAN"

def jenis_baris(baris, sebelum):
    if not POLA_CALON.match(baris):
        return None
    if POLA_TAJUK.match(baris):
        return "TAJUK"
    # Kod sahaja ialah tajuk, kecuali ia menyambung ayat di baris sebelumnya
    if POLA_KOD_SAHAJA.match(baris) and not POLA_BERSAMBUNG.search(sebelum):
        return "TAJUK"
    return "SEBUTAN"

# Potong teks: satu tajuk item menjadi satu petikan
def potong(halaman):
    hasil = []
    semasa = None  # petikan yang sedang diisi

    for h in halaman:
        nombor = h["halaman_pdf"]
        # Buang ruang di tepi dan baris kosong
        semua_baris = [b.strip() for b in h["teks"].splitlines() if b.strip()]

        for i, baris in enumerate(semua_baris):
            # Langkau nombor muka surat di atas halaman
            if i == 0 and baris == str(nombor):
                continue

            sebelum = semua_baris[i - 1] if i > 0 else ""
            if jenis_baris(baris, sebelum) == "TAJUK":
                kod = POLA_KOD.match(baris).group()
                if kod == KOD_TAMAT:
                    return hasil
                # Tajuk baru: mulakan petikan baru
                semasa = {
                    "kod": kod,
                    "tahun": TAHUN_TAKSIRAN,
                    "muka_mula": nombor,
                    "muka_akhir": nombor,
                    "teks": "",
                }
                hasil.append(semasa)

            # Teks sebelum G1 bukan pelepasan, jadi abaikan
            if semasa is None:
                continue

            # Masukkan baris ini ke dalam petikan semasa
            semasa["teks"] += baris + "\n"
            semasa["muka_akhir"] = nombor

    return hasil

# Cari semua ayat had bersama, pulangkan had bagi setiap kod induk
def cari_had(semua):
    hasil = {}
    for p in semua:
        for senarai_kod, jumlah in POLA_HAD.findall(p["teks"]):
            # Cantumkan baris yang terputus menjadi satu baris
            senarai_kod = " ".join(senarai_kod.split())
            ayat = f"Jumlah potongan untuk {senarai_kod} adalah terhad kepada {jumlah}."
            # Satu ayat boleh meliputi beberapa induk, contoh G6, G7 dan G8
            for induk in re.findall(r"G\d+", senarai_kod):
                # Satu induk boleh ada lebih daripada satu had, contoh G8
                senarai = hasil.setdefault(induk, [])
                if ayat not in senarai:
                    senarai.append(ayat)
    return hasil


# Beri setiap petikan konteks daripada induknya: tajuk induk dan had bersama
def tambah_konteks(semua):
    had = cari_had(semua)
    teks_ikut_kod = {p["kod"]: p["teks"] for p in semua}

    for p in semua:
        # "G9(i)" -> "G9"
        induk = p["kod"].split("(")[0]
        konteks = ""
        # Anak mendapat tajuk induk
        if induk != p["kod"]:
            konteks += teks_ikut_kod.get(induk, "")
        # Induk dan anak mendapat ayat had
        for ayat in had.get(induk, []):
            konteks += ayat + "\n"
        p["konteks"] = konteks

    return semua


# Pintu masuk tunggal: PDF -> petikan yang siap digunakan
def muat_petikan():
    halaman = ambil_pelepasan(baca_halaman(FAIL_PDF))
    return tambah_konteks(potong(halaman))


# Papar semua calon supaya peraturan boleh disemak dengan mata
# if __name__ == "__main__":
#     kiraan = {"TAJUK": 0, "SEBUTAN": 0}

#     for h in ambil_pelepasan(baca_halaman(FAIL_PDF)):
#         for baris in h["teks"].splitlines():
#             baris = baris.strip()
#             jenis = jenis_baris(baris)
#             # Langkau baris biasa
#             if jenis is None:
#                 continue
#             kiraan[jenis] += 1
#             print(h["halaman_pdf"], "|", jenis, "|", baris[:70])

#     print("\nJumlah:", kiraan)

# if __name__ == "__main__":
#     kiraan = {"TAJUK": 0, "SEBUTAN": 0}

#     for h in ambil_pelepasan(baca_halaman(FAIL_PDF)):
#         # Buang ruang di tepi dan baris kosong
#         semua_baris = [b.strip() for b in h["teks"].splitlines() if b.strip()]

#         for i, baris in enumerate(semua_baris):
#             sebelum = semua_baris[i - 1] if i > 0 else ""
#             jenis = jenis_baris(baris, sebelum)
#             # Langkau baris biasa
#             if jenis is None:
#                 continue
#             kiraan[jenis] += 1
#             print(h["halaman_pdf"], "|", jenis, "|", baris[:70])

#             # Untuk kod sahaja, papar baris atas dan bawah sebagai bukti
#             if POLA_KOD_SAHAJA.match(baris):
#                 selepas = semua_baris[i + 1] if i + 1 < len(semua_baris) else ""
#                 print("      atas :", sebelum[:60])
#                 print("      bawah:", selepas[:60])

#     print("\nJumlah:", kiraan)

# if __name__ == "__main__":
#     semua = potong(ambil_pelepasan(baca_halaman(FAIL_PDF)))

#     for p in semua:
#         print(p["kod"], "| ms", p["muka_mula"], "-", p["muka_akhir"], "|", len(p["teks"]), "huruf")
#     print("\nJumlah petikan:", len(semua))

#     # Semak: adakah setiap petikan G9 membawa had RM2,500?
#     print("\n===== HAD G9 =====")
#     for p in semua:
#         if p["kod"].startswith("G9"):
#             print(p["kod"], "|", "RM2,500" in p["teks"])

#     # Papar satu petikan penuh yang tajuknya di baris bawah kod
#     print("\n===== PETIKAN G12 =====")
#     for p in semua:
#         if p["kod"] == "G12":
#             print(p["teks"])

if __name__ == "__main__":
    semua = muat_petikan()

    # Papar had yang dijumpai
    print("===== HAD BERSAMA =====")
    for induk, ayat in cari_had(semua).items():
        print(induk, "|", ayat)

    # Papar dua contoh petikan untuk disemak
    for p in semua:
        if p["kod"] in ("G9(i)", "G8(ii)"):
            print("\n=====", p["kod"], "=====")
            print("[KONTEKS]")
            print(p["konteks"])
            print("[TEKS]")
            print(p["teks"])
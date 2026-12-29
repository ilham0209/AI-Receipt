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

if __name__ == "__main__":
    kiraan = {"TAJUK": 0, "SEBUTAN": 0}

    for h in ambil_pelepasan(baca_halaman(FAIL_PDF)):
        # Buang ruang di tepi dan baris kosong
        semua_baris = [b.strip() for b in h["teks"].splitlines() if b.strip()]

        for i, baris in enumerate(semua_baris):
            sebelum = semua_baris[i - 1] if i > 0 else ""
            jenis = jenis_baris(baris, sebelum)
            # Langkau baris biasa
            if jenis is None:
                continue
            kiraan[jenis] += 1
            print(h["halaman_pdf"], "|", jenis, "|", baris[:70])

            # Untuk kod sahaja, papar baris atas dan bawah sebagai bukti
            if POLA_KOD_SAHAJA.match(baris):
                selepas = semua_baris[i + 1] if i + 1 < len(semua_baris) else ""
                print("      atas :", sebelum[:60])
                print("      bawah:", selepas[:60])

    print("\nJumlah:", kiraan)
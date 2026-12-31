import re

# Bukti yang terlalu pendek, contoh "buku", tidak cukup untuk menjadi rujukan
PANJANG_MINIMUM = 20

# Perkataan yang mesti ada jika LLM kata item dikecualikan
POLA_KECUALI = re.compile(r"tidak\s+termasuk|kecuali|selain\s+daripada", re.IGNORECASE)


# Buang ruang, baris baru dan tanda baca, supaya hanya huruf dan nombor dibandingkan
def ringkaskan(teks):
    return re.sub(r"[\W_]+", "", teks.lower())


# Cari masalah dalam jawapan LLM. Pulangkan teks kosong jika tiada masalah
def cari_masalah(jawapan, petikan):
    if petikan is None:
        return "tiada petikan yang dirujuk"

    bukti = ringkaskan(jawapan["bukti"])
    if len(bukti) < PANJANG_MINIMUM:
        return "bukti terlalu pendek"
    if bukti not in ringkaskan(petikan["konteks"] + petikan["teks"]):
        return "bukti tiada dalam petikan"

    if jawapan["keputusan"] == "DIKECUALIKAN" and not POLA_KECUALI.search(jawapan["bukti"]):
        return "bukti tidak menyebut pengecualian"
    return ""


# Sahkan jawapan LLM. Kod hanya boleh menurunkan keputusan kepada TIDAK_PASTI
def sahkan(jawapan, hasil):
    # Salin supaya jawapan asal tidak berubah
    akhir = dict(jawapan, rujukan="", masalah="")

    if jawapan["keputusan"] == "TIDAK_BERKAITAN":
        return dict(akhir, kod="TIADA", bukti="")

    # Cari petikan yang dirujuk oleh LLM
    petikan = next((p for _, p in hasil if p["kod"] == jawapan["kod"]), None)

    masalah = cari_masalah(jawapan, petikan)
    if masalah:
        return dict(akhir, keputusan="TIDAK_PASTI", masalah=masalah)

    # Muka surat diambil daripada metadata, bukan daripada LLM
    mula, tamat = petikan["muka_mula"], petikan["muka_akhir"]
    muka = str(mula) if mula == tamat else f"{mula}-{tamat}"
    akhir["rujukan"] = f"Nota Penerangan BE {petikan['tahun']}, {petikan['kod']}, muka surat {muka}"
    return akhir
from rag.bina_indeks import muat_indeks
from rag.carian import cari
from rag.huraian import huraikan
from rag.kategori import KATEGORI_BIASA, pilih_kategori
from rag.pengecualian import cari_pengecualian


# Bina jawapan supaya semua medan sentiasa ada
def bina_jawapan(keputusan, kod="TIADA", bukti="", sebab="", rujukan="", masalah=""):
    return {
        "keputusan": keputusan,
        "kod": kod,
        "bukti": bukti,
        "sebab": sebab,
        "rujukan": rujukan,
        "masalah": masalah,
    }


# Rujukan dibina daripada metadata, bukan daripada LLM
def bina_rujukan(p):
    mula, tamat = p["muka_mula"], p["muka_akhir"]
    muka = str(mula) if mula == tamat else f"{mula}-{tamat}"
    return f"Nota Penerangan BE {p['tahun']}, {p['kod']}, muka surat {muka}"


# RAG penuh: huraikan, cari petikan, LLM pilih kategori, kod bina jawapan
def semak_cukai(item, tahun, kedai=""):
        # soalan = f"{item} ({huraikan(item)})"

    # # R: retrieval
    # hasil = cari(soalan, tahun)
    # if not hasil:
    #     return bina_jawapan("TIADA_PANDUAN")
        # Tiada panduan bagi tahun ini: berhenti sebelum memanggil LLM
    semua = [p for p in muat_indeks()[0] if p["tahun"] == tahun]
    if not semua:
        return bina_jawapan("TIADA_PANDUAN")

    # Pengecualian yang jelas diputuskan oleh kod, tanpa LLM
    jumpa = cari_pengecualian(item, semua)
    if jumpa:
        frasa, petikan = jumpa
        return bina_jawapan(
            "DIKECUALIKAN",
            kod=petikan["kod"],
            bukti=" ".join(petikan["teks"].split()),
            sebab=f"Panduan menyatakan tidak termasuk {frasa}",
            rujukan=bina_rujukan(petikan),
        )

    # R: retrieval
    soalan = f"{item} ({huraikan(item, kedai)})"
    hasil = cari(soalan, tahun)

    # A dan G: petikan menjadi pilihan dalam prompt, LLM pilih satu
    kategori = pilih_kategori(soalan, hasil)

    # LAIN bermaksud LLM tidak jumpa padanan, jadi kita mengaku tidak pasti
    if kategori == "LAIN":
        return bina_jawapan("TIDAK_PASTI", masalah="tiada kategori yang sesuai")
    if kategori in KATEGORI_BIASA:
        return bina_jawapan("TIDAK_BERKAITAN", sebab=f"Dikelaskan sebagai {kategori}")

    # Bukti disalin oleh kod terus daripada petikan
    petikan = next(p for _, p in hasil if p["kod"] == kategori)
    return bina_jawapan(
        "MUNGKIN_LAYAK",
        kod=kategori,
        bukti=" ".join(petikan["teks"].split()),
        rujukan=bina_rujukan(petikan),
    )


# Cuba tiga jenis jawapan
if __name__ == "__main__":
    for item, tahun in [("iPhone 16 128GB", 2025), ("Beras 5kg", 2025), ("Beras 5kg", 2024)]:
        j = semak_cukai(item, tahun)
        print(f"\n=== {item} ({tahun}) ===")
        for medan, nilai in j.items():
            print(f"{medan:<9}: {nilai[:150]}")
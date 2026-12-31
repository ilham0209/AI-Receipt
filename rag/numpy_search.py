from rag.index_builder import muat_indeks
from rag.item_describer import huraikan
from rag.embedding_client import kehampiran, tukar_vektor

# G7 ialah induk jika wujud kod seperti "G7(i)"
def ada_anak(kod, semua):
    return any(p["kod"].startswith(kod + "(") for p in semua)

# Cari k petikan yang maksudnya paling hampir dengan soalan
def cari(soalan, tahun, k=3):
    semua, vektor = muat_indeks()

    # Langkau tajuk induk seperti G7, kerana isinya hanya tajuk
    calon = [
        i for i, p in enumerate(semua)
        if p["tahun"] == tahun and not ada_anak(p["kod"], semua)
    ]
    if not calon:
        return []

    # Soalan mesti ditukar dengan model yang sama seperti petikan
    vektor_soalan = tukar_vektor([soalan])[0]

    # Beri skor kepada setiap calon
    hasil = [(kehampiran(vektor_soalan, vektor[i]), semua[i]) for i in calon]

    # Susun daripada skor tertinggi, ambil k teratas
    hasil.sort(key=lambda x: x[0], reverse=True)
    return hasil[:k]

def cari_item(item, tahun, k=3):
    # Nama asal dikekalkan, kerana huraian LLM boleh hilang maklumat
    soalan = f"{item} ({huraikan(item)})"
    return cari(soalan, tahun, k)

# Cuba beberapa item resit
if __name__ == "__main__":
    contoh = [
        ("Buku latihan matematik", 2025),
        ("Monthly gym membership", 2025),
        ("Raket badminton", 2025),
        ("Cermin mata", 2025),
        ("Kerusi lipat", 2025),
        ("Beras 5kg", 2025),
        ("Buku latihan matematik", 2024),
    ]

    for soalan, tahun in contoh:
        print(f"\n=== {soalan} ({tahun}) ===")
        hasil = cari(soalan, tahun)
        if not hasil:
            print("Panduan tahun ini belum dimuatkan")

        for skor, p in hasil:
            # Cantumkan baris supaya tajuk muat dalam satu baris
            tajuk = " ".join(p["teks"].split())[:60]
            print(f"{skor:.3f} | ms {p['muka_mula']} | {tajuk}")
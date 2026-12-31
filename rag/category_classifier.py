import json

import ollama

from rag.numpy_search import cari
from rag.item_describer import MODEL_LLM, huraikan

# Perbelanjaan biasa yang bukan pelepasan cukai, supaya LLM ada pilihan yang jelas
KATEGORI_BIASA = {
    "MAKANAN": "makanan, minuman dan barang dapur",
    "PAKAIAN": "baju, seluar, kasut dan aksesori",
    "KENDERAAN": "petrol, tol, parkir dan servis kenderaan",
    "RUMAH": "perabot dan hiasan rumah",
    "HIBURAN": "wayang, konsert dan permainan",
    "LAIN": "tiada kategori lain yang sesuai",
}

PROMPT = """Pilih satu kategori yang paling sesuai untuk ITEM ini.

ITEM: {soalan}

KATEGORI:
{pilihan}

Jawab dengan nama kategori sahaja."""


# Minta LLM pilih satu: petikan yang dijumpai, atau kategori biasa
def pilih_kategori(soalan, hasil):
    pilihan = {}
    for _, p in hasil:
        # Awal petikan sahaja, kerana tajuk item berada di situ
        pilihan[p["kod"]] = " ".join(p["teks"].split())[:200]
    pilihan.update(KATEGORI_BIASA)

    skema = {
        "type": "object",
        "properties": {"kategori": {"type": "string", "enum": list(pilihan)}},
        "required": ["kategori"],
    }
    senarai = "\n".join(f"- {nama}: {maksud}" for nama, maksud in pilihan.items())
    respons = ollama.chat(
        model=MODEL_LLM,
        messages=[{"role": "user", "content": PROMPT.format(soalan=soalan, pilihan=senarai)}],
        format=skema,
        options={"temperature": 0},
    )
    return json.loads(respons["message"]["content"])["kategori"]


# Ukur pilihan kategori sahaja, belum masuk ke dalam legacy_answerer.py
if __name__ == "__main__":
    # BIASA = mana-mana kategori biasa diterima
    contoh = [
        ("Majalah Dewan Masyarakat", "G9(i)"),
        ("Laptop Acer Aspire 5", "G9(ii)"),
        ("Time Fibre bil bulanan", "G9(iii)"),
        ("Bola tampar Mikasa", "G10(i)"),
        ("Tiket masuk kolam renang", "G10(ii)"),
        ("Yuran gim Anytime Fitness", "G10(iv)"),
        ("Rawatan akar gigi", "G6(iv)"),
        ("Yuran taska bulan Mac", "G12"),
        ("Kanta lekap", "G3"),
        ("Basikal bermotor", "G10(i)"),
        ("Minyak masak 2kg", "BIASA"),
        ("Nasi lemak ayam", "BIASA"),
        ("Petrol RON95", "BIASA"),
        ("Baju kemeja lelaki", "BIASA"),
        ("Kerusi pejabat", "BIASA"),
        ("Tiket wayang", "BIASA"),
    ]

    betul = 0
    for item, jangkaan in contoh:
        soalan = f"{item} ({huraikan(item)})"
        hasil = cari(soalan, 2025)
        dipilih = pilih_kategori(soalan, hasil)

        jenis = "BIASA" if dipilih in KATEGORI_BIASA else dipilih
        lulus = jenis == jangkaan
        betul += lulus
        # Papar hasil carian juga, supaya punca kesalahan jelas
        calon = [p["kod"] for _, p in hasil]
        print(f"{'LULUS' if lulus else 'GAGAL'} | {item:<26} | {dipilih:<9} | jangkaan {jangkaan:<8} | {calon}")

    print(f"\nMarkah: {betul}/{len(contoh)}")
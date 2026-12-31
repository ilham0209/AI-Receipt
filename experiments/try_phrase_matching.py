import json

import ollama

from rag.numpy_search import cari
from rag.item_describer import MODEL_LLM, huraikan
from rag.legacy_answerer import susun_petikan
from rag.answer_validator import ringkaskan
from rag.embedding_client import kehampiran, tukar_vektor

# Contoh dalam prompt sengaja tidak diambil daripada soalan ujian
PROMPT = """Cari perkataan dalam PETIKAN yang menamakan jenis ITEM ini.

PETIKAN:
{petikan}

ITEM: {soalan}

Peraturan:
- sebutan: salin 1 hingga 6 perkataan tepat daripada PETIKAN yang menamakan jenis item ini.
- Jika PETIKAN tidak menamakan jenis item ini, tulis TIADA.
- kod: kod petikan tempat perkataan itu dijumpai, atau TIADA.

Contoh:
ITEM: Akhbar Sinar Harian (surat khabar) -> sebutan: surat khabar
ITEM: Payung lipat (payung) -> sebutan: TIADA"""


# Minta LLM buat satu kerja sahaja: cari nama jenis item dalam petikan
def cari_sebutan(soalan, hasil):
    senarai_kod = [p["kod"] for _, p in hasil]
    skema = {
        "type": "object",
        "properties": {
            "sebutan": {"type": "string"},
            "kod": {"type": "string", "enum": senarai_kod + ["TIADA"]},
        },
        "required": ["sebutan", "kod"],
    }
    prompt = PROMPT.format(petikan=susun_petikan(hasil), soalan=soalan)
    respons = ollama.chat(
        model=MODEL_LLM,
        messages=[{"role": "user", "content": prompt}],
        format=skema,
        options={"temperature": 0, "num_ctx": 8192},
    )
    return json.loads(respons["message"]["content"])


# Lihat setiap peringkat secara berasingan untuk mencari punca kesalahan
if __name__ == "__main__":
    contoh = [
        "Majalah Dewan Masyarakat",
        "Laptop Acer Aspire 5",
        "Time Fibre bil bulanan",
        "Bola tampar Mikasa",
        "Tiket masuk kolam renang",
        "Yuran gim Anytime Fitness",
        "Rawatan akar gigi",
        "Yuran taska bulan Mac",
        "Kanta lekap",
        "Basikal bermotor",
        "Minyak masak 2kg",
        "Nasi lemak ayam",
        "Petrol RON95",
        "Baju kemeja lelaki",
        "Kerusi pejabat",
        "Tiket wayang",
    ]
    for item in contoh:
        soalan = f"{item} ({huraikan(item)})"
        hasil = cari(soalan, 2025)
        s = cari_sebutan(soalan, hasil)

        # Semak dengan kod: adakah sebutan itu wujud dalam petikan yang dirujuk?
        teks = "".join(p["konteks"] + p["teks"] for _, p in hasil if p["kod"] == s["kod"])
        wujud = bool(teks) and ringkaskan(s["sebutan"]) in ringkaskan(teks)

        # Ukur: sejauh mana sebutan itu hampir dengan item?
        v_soalan, v_sebutan = tukar_vektor([soalan, s["sebutan"]])
        skor = kehampiran(v_soalan, v_sebutan)

        print(f"\n{soalan}")
        print("  carian :", [p["kod"] for _, p in hasil])
        print(f"  sebutan: {s['sebutan']} | {s['kod']} | wujud: {wujud} | skor: {skor:.3f}")
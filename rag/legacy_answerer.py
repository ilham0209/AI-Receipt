import json
import ollama
from rag.numpy_search import cari_item
from rag.item_describer import MODEL_LLM
from rag.answer_validator import sahkan

PROMPT = """Tentukan sama ada satu item resit mungkin layak pelepasan cukai.
Guna PETIKAN di bawah sahaja. Jangan guna pengetahuan lain.

PETIKAN:
{petikan}

ITEM RESIT: {item}

Pilih satu keputusan:
- MUNGKIN_LAYAK: satu petikan menyebut jenis item ini sebagai perbelanjaan yang dibenarkan.
- DIKECUALIKAN: satu petikan menyatakan jenis item ini TIDAK termasuk.
- TIDAK_BERKAITAN: tiada petikan yang menyebut jenis item ini.

Isi:
- kod: kod petikan yang digunakan, atau TIADA
- bukti: salin ayat tepat daripada petikan itu, atau biarkan kosong
- sebab: satu ayat pendek
- keputusan: satu daripada tiga pilihan di atas"""


# Gabungkan petikan menjadi satu teks untuk dimasukkan ke dalam prompt
def susun_petikan(hasil):
    bahagian = []
    for _, p in hasil:
        bahagian.append(f"[{p['kod']}]\n{p['konteks']}{p['teks']}")
    return "\n---\n".join(bahagian)


# Bentuk JSON yang LLM wajib ikut
def bina_skema(senarai_kod):
    return {
        "type": "object",
        "properties": {
            # LLM hanya boleh memilih kod yang dijumpai oleh carian
            "kod": {"type": "string", "enum": senarai_kod + ["TIADA"]},
            "bukti": {"type": "string"},
            "sebab": {"type": "string"},
            # Keputusan di akhir, selepas LLM menulis bukti dan sebab
            "keputusan": {
                "type": "string",
                "enum": ["MUNGKIN_LAYAK", "DIKECUALIKAN", "TIDAK_BERKAITAN"],
            },
        },
        "required": ["kod", "bukti", "sebab", "keputusan"],
    }


# RAG penuh: cari petikan, masukkan ke dalam prompt, minta LLM jawab
def jawab(item, tahun):
    # R: retrieval
    hasil = cari_item(item, tahun)
    if not hasil:
        return {
            "keputusan": "TIADA_PANDUAN",
            "kod": "TIADA",
            "bukti": "",
            "sebab": "tiada petikan yang dijumpai",
            "rujukan": "",
            "masalah": "",
        }
    # A: augmented
    prompt = PROMPT.format(petikan=susun_petikan(hasil), item=item)

    # G: generation
    respons = ollama.chat(
        model=MODEL_LLM,
        messages=[{"role": "user", "content": prompt}],
        format=bina_skema([p["kod"] for _, p in hasil]),
        # num_ctx besar supaya tiga petikan panjang tidak terpotong
        options={"temperature": 0, "num_ctx": 8192},
    )
    return sahkan(json.loads(respons["message"]["content"]), hasil)

# Lihat jawapan mentah LLM, belum disemak oleh kod
if __name__ == "__main__":
    contoh = [
        ("Buku latihan matematik", 2025),
        ("Raket badminton", 2025),
        ("iPhone 16 128GB", 2025),
        ("Cermin mata", 2025),
        ("Kerusi lipat", 2025),
        ("Beras 5kg", 2025),
        ("Buku latihan matematik", 2024),
    ]
    for item, tahun in contoh:
        j = jawab(item, tahun)
        print(f"\n=== {item} ({tahun}) ===")
        print("keputusan:", j["keputusan"], "| kod:", j["kod"])
        print("bukti    :", j["bukti"])
        print("sebab    :", j["sebab"])
        print("rujukan  :", j["rujukan"])
        print("masalah  :", j["masalah"])
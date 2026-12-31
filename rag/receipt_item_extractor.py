import json
import re

import ollama

from rag.item_describer import MODEL_LLM
from rag.answer_validator import ringkaskan

PROMPT = """Senaraikan semua barang atau perkhidmatan yang dibeli dalam resit ini.
Salin nama tepat seperti tertulis, tanpa harga dan tanpa kuantiti.
Jangan masukkan jumlah, cukai, diskaun, cara bayaran, baki, nama kedai atau tarikh.

RESIT:
{teks}"""

# Baris resit yang bukan barang, sebagai jaring keselamatan jika LLM tersilap
POLA_BUKAN_ITEM = re.compile(
    r"^(sub\s*total|grand total|total|jumlah|amount due|tunai|cash|baki|change"
    r"|rounding|pembundaran|sst|gst|discount|diskaun|visa|mastercard"
    r"|(kad|card) (debit|kredit|credit)|(debit|credit) card)\b",
    re.IGNORECASE,
)


# Ambil senarai nama item daripada teks resit
def ambil_item(teks):
    respons = ollama.chat(
        model=MODEL_LLM,
        messages=[{"role": "user", "content": PROMPT.format(teks=teks)}],
        # Senarai teks, seperti List<string>
        format={
            "type": "object",
            "properties": {"item": {"type": "array", "items": {"type": "string"}}},
            "required": ["item"],
        },
        options={"temperature": 0, "num_ctx": 8192},
    )
    calon = json.loads(respons["message"]["content"])["item"]

    teks_ringkas = ringkaskan(teks)
    hasil = []
    sudah_ada = set()
    for nama in calon:
        kunci = ringkaskan(nama)
        # Buang yang kosong, yang direka LLM, dan yang berulang
        if not kunci or kunci not in teks_ringkas or kunci in sudah_ada:
            continue
        # Buang baris seperti TOTAL dan CASH
        if POLA_BUKAN_ITEM.match(nama.strip()):
            continue
        sudah_ada.add(kunci)
        hasil.append(nama.strip())
    return hasil


# Ambil tahun daripada tarikh, contoh "08/Dec/2026" atau "05-11-25". Tiada LLM
def ambil_tahun(tarikh):
    if not tarikh:
        return None
    # Cuba empat digit dahulu
    penuh = re.search(r"(?<!\d)20\d{2}(?!\d)", tarikh)
    if penuh:
        return int(penuh.group())
    # Jika tiada, ambil dua digit di hujung
    pendek = re.search(r"\D(\d{2})$", tarikh.strip())
    return 2000 + int(pendek.group(1)) if pendek else None
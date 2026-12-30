import ollama

MODEL_LLM = "gemma3:4b"

# Contoh dalam prompt sengaja tidak diambil daripada soalan ujian
PROMPT = """Nyatakan jenis barang atau perkhidmatan ini secara umum dalam Bahasa Melayu.
Guna 2 hingga 5 perkataan. Jangan tulis jenama, model atau saiz.
Jawab jenis itu sahaja.

Item: Panadol 500mg
Jenis: ubat tahan sakit

Item: Milo 1kg
Jenis: minuman coklat

Item: Grab ride to KLCC
Jenis: perkhidmatan pengangkutan

Item: {item}
Jenis:"""


# Minta LLM tukar nama item resit kepada jenis umum
def huraikan(item, kedai=""):
    # Nama kedai memberi konteks, contoh "FRAME" di kedai cermin mata
    if kedai:
        item = f"{item} (dibeli di {kedai})"
    respons = ollama.chat(
        model=MODEL_LLM,
        messages=[{"role": "user", "content": PROMPT.format(item=item)}],
        # temperature 0: jawapan yang sama setiap kali, supaya boleh diukur
        options={"temperature": 0},
    )
    return respons["message"]["content"].strip()


# Lihat huraian dahulu sebelum menggunakannya dalam carian
if __name__ == "__main__":
    contoh = [
        "iPhone 16 128GB",
        "Buku latihan matematik",
        "Raket badminton",
        "Dental scaling and polishing",
        "Unifi Home 300Mbps bil Mac",
        "Cermin mata",
        "Beras 5kg",
    ]
    for item in contoh:
        print(f"{item:<30} -> {huraikan(item)}")
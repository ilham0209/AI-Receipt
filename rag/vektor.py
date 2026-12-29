import numpy as np
import ollama

MODEL_EMBEDDING = "bge-m3"


# Tukar senarai teks kepada vektor: satu baris nombor bagi setiap teks
def tukar_vektor(senarai_teks):
    respons = ollama.embed(model=MODEL_EMBEDDING, input=senarai_teks, truncate=False)
    return np.array(respons["embeddings"])


# Cosine similarity: hampir 1 = maksud hampir, lebih rendah = maksud jauh
def kehampiran(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


# Uji: adakah ayat yang sama maksud mendapat skor lebih tinggi?
if __name__ == "__main__":
    soalan = "yuran keahlian gim"
    ayat = [
        "Bayaran fi keahlian gimnasium",
        "Monthly gym membership fee",
        "Pembelian peralatan sukan",
        "Langganan internet bulanan",
        "Pembelian buku dan majalah",
    ]

    vektor = tukar_vektor([soalan] + ayat)
    print("Bentuk vektor:", vektor.shape)
    print("Lima nombor pertama:", vektor[0][:5])

    # Vektor pertama ialah soalan, selebihnya ialah ayat
    skor = [kehampiran(vektor[0], v) for v in vektor[1:]]

    print("\nSoalan:", soalan)
    # Susun daripada skor tertinggi
    for s, a in sorted(zip(skor, ayat), reverse=True):
        print(f"{s:.3f} | {a}")
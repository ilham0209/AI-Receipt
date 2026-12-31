# AI baca resit (teks atau gambar) dan pulangkan jumlah, tunai, baki, kad.
# Fail ini tidak dijalankan sendiri. Fail lain yang panggil.

from difflib import SequenceMatcher
import json
import ollama
import re
import cv2
from image_cropper import belah_dua

nombor = {"type": ["number", "null"]}

schema = {
    "type": "object",
    "properties": {"jumlah": nombor, "tunai": nombor, "baki": nombor, "kad": nombor},
    "required": ["jumlah", "tunai", "baki", "kad"],
}

# Semak sama ada resit ada menyebut bayaran kad.
def ada_kad(teks):
    return any(kata in teks.lower() for kata in ["kad", "card", "visa"])

# Kumpul semua nombor berbentuk harga dalam teks, contohnya 8.00 atau 1,250.00.
def nombor_dalam_teks(teks):
    return [float(n.replace(",", "")) for n in re.findall(r"\d[\d,]*\.\d{2}", teks)]

#Untuk baca teks resit dan ambil jumlah bayaran, tunai, baki dan bayaran kad. Kalau tiada, guna null.
def baca_resit(teks):
    prompt = """Baca teks resit di bawah dan ambil nombor berikut:
    - jumlah: harga akhir yang perlu dibayar, contohnya Jumlah, Total, Grand Total atau Amount Due. Bukan Subtotal dan bukan duit yang pelanggan hulur.
    - tunai: duit tunai yang pelanggan hulur, contohnya Tunai atau Cash.
    - baki: duit yang dipulangkan, contohnya Baki atau Change.
    - kad: amaun yang dibayar guna kad, contohnya Kad Debit, Credit Card atau Visa. Kalau bayar tunai, QR atau e-wallet, kad ialah null.
    Jumlah mesti sentiasa diisi, walaupun nombornya sama dengan kad.
    Salin nombor seperti yang tertulis. Jangan kira sendiri. Kalau tiada, guna null.

    """ + teks
    jawapan = ollama.chat(
        model="gemma3:4b",
        messages=[{"role": "user", "content": prompt}],
        format=schema,
        options={"temperature": 0},
    )
    data = json.loads(jawapan["message"]["content"])
    if not ada_kad(teks):
        data["kad"] = None

    # Buang nombor yang tiada dalam resit.
    senarai = nombor_dalam_teks(teks)
    for medan in data:
        if data[medan] not in senarai:
            data[medan] = None
    return data

#untuk baca gambar resit dan ambil jumlah bayaran, tunai, baki dan bayaran kad. Kalau tiada, guna null.
def baca_gambar(fail):
    prompt = """Baca gambar resit ini dan ambil nombor berikut:
    - jumlah: harga akhir yang perlu dibayar, contohnya Jumlah, Grand Total atau Amount Due. Bukan Subtotal dan bukan duit yang pelanggan hulur.
    - tunai: duit tunai yang pelanggan hulur, contohnya Tunai atau Cash.
    - baki: duit yang dipulangkan, contohnya Baki atau Change.
    - kad: amaun yang dibayar guna kad, contohnya Kad Debit, Kad Kredit, Visa atau Mastercard.
    Salin nombor seperti yang tertulis. Jangan kira sendiri. Kalau tiada, guna null."""
    jawapan = ollama.chat(
        model="gemma3:4b",
        messages=[{"role": "user", "content": prompt, "images": [fail]}],
        format=schema,
        options={"temperature": 0},
    )
    return json.loads(jawapan["message"]["content"])

#untuk salin semua tulisan dalam gambar resit, baris demi baris. Letak label dan nombornya pada baris yang sama. Jangan tambah penerangan.
def salin_teks(fail):
    prompt = "Salin semua tulisan dalam gambar resit ini, baris demi baris. Letak label dan nombornya pada baris yang sama. Jangan tambah penerangan."
    jawapan = ollama.chat(
        model="gemma3:4b",
        messages=[{"role": "user", "content": prompt, "images": [fail]}],
        options={"temperature": 0},
    )
    return jawapan["message"]["content"]

# Tentukan jenis dokumen. Pulangkan True kalau resit sahaja.
def ialah_resit(teks):
    prompt = """Apakah jenis dokumen ini? Pilih satu:
- resit: bukti pembelian barang atau servis daripada kedai
- penyata gaji: ada gaji pokok, potongan atau gaji bersih
- penyata bank: senarai transaksi akaun
- surat: ditulis kepada seseorang
- borang: ada ruang untuk diisi
- lain-lain: tiada yang sepadan

Dokumen:
""" + teks
    jenis = ["resit", "penyata gaji", "penyata bank", "surat", "borang", "lain-lain"]
    jawapan = ollama.chat(
        model="gemma3:4b",
        messages=[{"role": "user", "content": prompt}],
        format={
            "type": "object",
            "properties": {"jenis": {"type": "string", "enum": jenis}},
            "required": ["jenis"],
        },
        options={"temperature": 0},
    )
    return json.loads(jawapan["message"]["content"])["jenis"] == "resit"

# LLM kadang-kadang tersilap mengeja nama kedai. Cari baris resit yang paling serupa,
# dan pulangkan baris asal itu. None jika tiada yang cukup serupa, supaya nama rekaan tetap ditolak.
def cari_baris_serupa(nama, teks, had=0.75):
    def skor(baris):
        return SequenceMatcher(None, nama.lower(), baris.lower()).ratio()

    semua = [baris.strip() for baris in teks.splitlines() if baris.strip()]
    terbaik = max(semua, key=skor, default="")
    return terbaik if skor(terbaik) >= had else None

# Ambil nama kedai, tarikh dan nombor resit.
def baca_butiran(teks):
    prompt = """Baca teks resit di bawah dan salin butiran ini tepat seperti tertulis:
- kedai: nama kedai atau syarikat
- tarikh: tarikh sahaja, tanpa masa
- no_resit: nombor resit atau invois. Bukan nombor telefon, order, terminal atau kelulusan.
Kalau tiada, guna null.

""" + teks
    tulisan = {"type": ["string", "null"]}
    jawapan = ollama.chat(
        model="gemma3:4b",
        messages=[{"role": "user", "content": prompt}],
        format={
            "type": "object",
            "properties": {"kedai": tulisan, "tarikh": tulisan, "no_resit": tulisan},
            "required": ["kedai", "tarikh", "no_resit"],
        },
        options={"temperature": 0},
    )
    data = json.loads(jawapan["message"]["content"])

    # Betulkan ejaan nama kedai sahaja. Tarikh dan nombor mesti sepadan dengan tepat.
    if data["kedai"] and data["kedai"] not in teks:
        data["kedai"] = cari_baris_serupa(data["kedai"], teks)

    # Buang jawapan yang tiada dalam resit.
    for medan in data:
        if not data[medan] or data[medan] not in teks:
            data[medan] = None

    # Nombor resit tidak mungkin berbentuk harga.
    if data["no_resit"] and re.fullmatch(r"[\d,]+\.\d{2}", data["no_resit"]):
        data["no_resit"] = None
    return data

# Belah gambar kepada dua, baca setiap bahagian, kemudian cantumkan teksnya.
def salin_resit(fail):
    teks = []
    for gambar in belah_dua(cv2.imread(fail)):
        data_gambar = cv2.imencode(".jpg", gambar)[1].tobytes()
        teks.append(salin_teks(data_gambar))
    return "\n".join(teks)
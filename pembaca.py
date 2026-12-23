# AI baca resit (teks atau gambar) dan pulangkan jumlah, tunai, baki, kad.
# Fail ini tidak dijalankan sendiri. Fail lain yang panggil.

import json
import ollama

nombor = {"type": ["number", "null"]}

schema = {
    "type": "object",
    "properties": {"jumlah": nombor, "tunai": nombor, "baki": nombor, "kad": nombor},
    "required": ["jumlah", "tunai", "baki", "kad"],
}

#Untuk baca teks resit dan ambil jumlah bayaran, tunai, baki dan bayaran kad. Kalau tiada, guna null.
def baca_resit(teks):
    prompt = """Baca teks resit di bawah dan ambil nombor berikut:
    - jumlah: harga akhir yang perlu dibayar, contohnya Jumlah, Total, Grand Total atau Amount Due. Bukan Subtotal dan bukan duit yang pelanggan hulur.
    - tunai: duit tunai yang pelanggan hulur, contohnya Tunai atau Cash.
    - baki: duit yang dipulangkan, contohnya Baki atau Change.
    - kad: amaun yang dibayar guna kad, contohnya Kad Debit, Kad Kredit, Visa atau Mastercard.
    Jumlah dan kad boleh jadi nombor yang sama. Isi kedua-duanya.
    Salin nombor seperti yang tertulis. Jangan kira sendiri. Kalau tiada, guna null.

    """ + teks
    jawapan = ollama.chat(
        model="gemma3:4b",
        messages=[{"role": "user", "content": prompt}],
        format=schema,
        options={"temperature": 0},
    )
    return json.loads(jawapan["message"]["content"])


#untuk baca gambar resit dan ambil jumlah bayaran, tunai, baki dan bayaran kad. Kalau tiada, guna null.
def baca_gambar(fail):
    # prompt = "Ambil jumlah bayaran, tunai, baki dan bayaran kad daripada gambar resit ini. Jangan kira sendiri. Kalau tiada, guna null."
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
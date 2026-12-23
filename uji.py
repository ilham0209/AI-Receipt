# Uji ketepatan AI guna resit contoh yang kita dah tahu jawapannya.
# Jalankan setiap kali ubah prompt, schema atau model.

from pembaca import baca_resit

ujian = [
    ("Kedai Ali\nNasi Lemak 8.00\nKena Bayar 8.00\nTunai 10.00\nBaki 2.00",
     {"jumlah": 8.0, "tunai": 10.0, "baki": 2.0,"kad": None}),
    ("Selera Kita\nNasi Ayam 9.00\nTeh Ais 2.50\nTotal 11.50\nCash 20.00\nChange 8.50",
     {"jumlah": 11.5, "tunai": 20.0, "baki": 8.5, "kad": None}),
    ("Runcit Maju\nBeras 20.40\nAmount Due 20.40\nKad Kredit 20.40",
     {"jumlah": 20.4, "tunai": None, "baki": None, "kad": 20.4}),
    ("""KEDAI RUNCIT REKAAN
**CONTOH UJIAN SAHAJA**

Tarikh 23/12/2026
No Resit B0002

Beras 5kg 26.90
Minyak 1kg 6.50

Amount Due 33.40
Kad Debit 33.40

Terima Kasih""",
     {"jumlah": 33.4, "tunai": None, "baki": None, "kad": 33.4}),
]

markah = 0
penuh = 0

for teks, betul in ujian:
    data = baca_resit(teks)
    for medan in betul:
        penuh += 1
        if data[medan] == betul[medan]:
            markah += 1
        else:
            print("Salah:", medan, "| AI:", data[medan], "| Betul:", betul[medan])

print("Markah:", markah, "/", penuh)
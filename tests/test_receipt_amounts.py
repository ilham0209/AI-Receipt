# Uji ketepatan AI guna resit contoh yang kita dah tahu jawapannya.
# Jalankan setiap kali ubah prompt, schema atau model.

from receipt_reader import baca_resit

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
    ("""Pos Malaysia Berhad
        Sub Total 13.11
        SST 6% 0.79
        Total with SST 13.90
        Rounding Adjustment 0.00
        Total After Rounding 13.90
        BMMB QR Pay 13.90
        Grand Total 13.90""",
            {"jumlah": 13.9, "tunai": None, "baki": None, "kad": None}),
    ("""SABASUN HYPERRUNCIT SDN BHD
        Subtotal: 38.76
        Rounding: -0.01
        Total: 38.75
        Cash: 50.00
        Change: 11.25""",
            {"jumlah": 38.75, "tunai": 50.0, "baki": 11.25, "kad": None}),
    ("""KEDAI PERABOT REKAAN
        Almari 1,250.00
        Grand Total 1,250.00
        Cash 1,300.00
        Change 50.00""",
            {"jumlah": 1250.0, "tunai": 1300.0, "baki": 50.0, "kad": None}),
    ("WARUNG PAK CONTOH\nTarikh 23/12/2026\nNo Resit A0001\nNasi Lemak 8.00\nTeh Tarik 2.50",
     {"jumlah": None, "tunai": None, "baki": None, "kad": None}),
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
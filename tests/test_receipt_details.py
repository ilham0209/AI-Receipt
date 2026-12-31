# Uji ketepatan AI membaca nama kedai, tarikh dan nombor resit.
from receipt_reader import baca_butiran

ujian = [
    ("WARUNG PAK CONTOH\nTarikh 23/12/2026\nNo Resit A0001\nJUMLAH 10.50",
     {"kedai": "WARUNG PAK CONTOH", "tarikh": "23/12/2026", "no_resit": "A0001"}),
    ("KEDAI SUKAN REKAAN\nTOTAL 45.00\nDATE/TIME: 08/Dec/2026 21:02:11\nINVOICE NO: 006668\nTERMINAL ID: 13134179\nAPPROVAL CODE: 205655",
     {"kedai": "KEDAI SUKAN REKAAN", "tarikh": "08/Dec/2026", "no_resit": "006668"}),
    ("Restoran Olok-Olok\nOrder # 138\nReceipt Date: 2026.04.26 18:06:39\nReceipt #: 0002604261806396\nTOTAL RM 16.00",
     {"kedai": "Restoran Olok-Olok", "tarikh": "2026.04.26", "no_resit": "0002604261806396"}),
    ("Kedai Ali\nNasi Lemak 8.00\nJumlah 8.00",
     {"kedai": "Kedai Ali", "tarikh": None, "no_resit": None}),
]

markah = 0
penuh = 0

for teks, betul in ujian:
    data = baca_butiran(teks)
    for medan in betul:
        penuh += 1
        if data[medan] == betul[medan]:
            markah += 1
        else:
            print("Salah:", medan, "| AI:", data[medan], "| Betul:", betul[medan])

print("Markah:", markah, "/", penuh)
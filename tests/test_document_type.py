# Uji sama ada AI boleh bezakan resit dengan dokumen lain.
from receipt_reader import ialah_resit

ujian = [
    ("Kedai Ali\nNasi Lemak 8.00\nJumlah 8.00\nTunai 10.00\nBaki 2.00", True),
    ("KEDAI CERMIN MATA REKAAN\nOFFICIAL RECEIPT\nFrame 39.00\nBill Amount 39.00\nSPH -1.00 CYL -0.50", True),
    ("PENYATA GAJI DISEMBER\nGaji Pokok 3,000.00\nPotongan 500.00\nGaji Bersih 2,500.00", False),
    ("Tuan, dimaklumkan mesyuarat akan diadakan pada 5 Januari jam 10 pagi. Sekian, terima kasih.", False),
    ("BORANG PERMOHONAN CUTI\nNama:\nTarikh mula:\nTarikh tamat:\nJumlah hari: 3", False),
    ("PENYATA AKAUN\nBaki Awal 500.00\n01/12 Pindahan 200.00\n05/12 Pengeluaran 100.00\nBaki Akhir 600.00", False),
    ("BENGKEL REKAAN\nTukar minyak hitam 85.00\nUpah 20.00\nTotal 105.00\nDuitNow QR 105.00", True),
]

markah = 0

for teks, betul in ujian:
    jawapan = ialah_resit(teks)
    if jawapan == betul:
        markah += 1
    else:
        print("Salah:", teks.splitlines()[0], "| AI:", jawapan, "| Betul:", betul)

print("Markah:", markah, "/", len(ujian))

# Buang latar belakang kiri dan kanan, kemudian belah resit kepada dua bahagian.
# Fail ini tidak dijalankan sendiri. Fail lain yang panggil.
import cv2
import numpy as np


# Cari sempadan kiri dan kanan berdasarkan kedudukan baris tulisan.
def cari_kiri_kanan(gambar):
    tinggi, lebar = gambar.shape[:2]
    skala = 800 / max(tinggi, lebar)
    kecil = cv2.resize(gambar, None, fx=skala, fy=skala, interpolation=cv2.INTER_AREA)
    kelabu = cv2.cvtColor(kecil, cv2.COLOR_BGR2GRAY)
    tulisan = cv2.adaptiveThreshold(kelabu, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 21, 12)

    # Simpan bentuk yang bersaiz huruf sahaja.
    bilangan, label, info, _ = cv2.connectedComponentsWithStats(tulisan)
    huruf = np.zeros_like(tulisan)
    for i in range(1, bilangan):
        _, _, l, t, luas = info[i]
        if 3 <= t <= 30 and l <= 60 and luas >= 5:
            huruf[label == i] = 255

    # Cantumkan huruf menjadi baris, kemudian kira baris pada setiap lajur.
    baris = cv2.morphologyEx(huruf, cv2.MORPH_CLOSE, np.ones((5, 25), np.uint8))
    _, _, info, _ = cv2.connectedComponentsWithStats(baris)
    kiraan = np.zeros(kecil.shape[1])
    for x, _, l, t, _ in info[1:]:
        if l >= 25 and l > 1.5 * t:
            kiraan[x:x + l] += 1

    if kiraan.max() < 2:
        return 0, lebar

    # Kumpulan lajur bertulisan yang mengandungi lajur paling padat.
    lajur = np.where(kiraan >= max(2, 0.12 * kiraan.max()))[0]
    kumpulan = np.split(lajur, np.where(np.diff(lajur) > 25)[0] + 1)
    utama = next(k for k in kumpulan if kiraan.argmax() in k)

    tepi = 0.04 * kecil.shape[1]
    kiri = max(0, int((utama[0] - tepi) / skala))
    kanan = min(lebar, int((utama[-1] + tepi) / skala))
    return kiri, kanan


# Pulangkan bahagian atas dan bawah yang bertindih sedikit.
def belah_dua(gambar):
    kiri, kanan = cari_kiri_kanan(gambar)
    resit = gambar[:, kiri:kanan]
    tinggi = resit.shape[0]
    return [resit[:int(tinggi * 0.6)], resit[int(tinggi * 0.4):]]

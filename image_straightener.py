# Kesan sudut senget gambar resit dan luruskan secara automatik.
# Fail ini tidak dijalankan sendiri. image_basics.py yang panggil.
import cv2
import numpy as np


def pusing(gambar, sudut):
    tinggi, lebar = gambar.shape[:2]
    matriks = cv2.getRotationMatrix2D((lebar / 2, tinggi / 2), sudut, 1)
    return cv2.warpAffine(gambar, matriks, (lebar, tinggi), borderMode=cv2.BORDER_REPLICATE)


def cari_sudut(gambar):
    kelabu = cv2.cvtColor(gambar, cv2.COLOR_BGR2GRAY)
    kelabu = cv2.GaussianBlur(kelabu, (5, 5), 0)
    tulisan = cv2.adaptiveThreshold(kelabu, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 31, 12)

    def markah(sudut):
        baris = pusing(tulisan, sudut).sum(axis=1, dtype=np.float64)
        return ((baris[1:] - baris[:-1]) ** 2).sum()

    return max(np.arange(-20, 20.5, 0.5), key=markah)


def luruskan(fail, fail_baru):
    gambar = cv2.imread(fail)
    lebar = gambar.shape[1]
    if lebar > 1000:
        gambar = cv2.resize(gambar, None, fx=1000 / lebar, fy=1000 / lebar, interpolation=cv2.INTER_AREA)
    sudut = cari_sudut(gambar)
    cv2.imwrite(fail_baru, pusing(gambar, sudut))
    return float(sudut)
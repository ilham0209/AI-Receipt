from rag.petikan import muat_petikan

# (kod petikan, teks yang mesti ada di dalamnya)
KES = [
    ("G9(i)", "RM2,500"),
    ("G9(ii)", "RM2,500"),
    ("G9(iii)", "RM2,500"),
    ("G9(iv)", "RM2,500"),
    ("G10(i)", "RM1,000"),
    ("G10(ii)", "RM1,000"),
    ("G10(iii)", "RM1,000"),
    ("G10(iv)", "RM1,000"),
    ("G6(i)", "RM10,000"),
    ("G7(i)", "RM10,000"),
    ("G8(ii)", "RM10,000"),
    ("G8(ii)", "6,000"),
    # G8 ada dua had, kedua-duanya mesti dibawa
    ("G8(ii)", "G8 adalah terhad kepada RM10,000"),
]

semua = muat_petikan()
# Dictionary supaya petikan boleh dicari terus dengan kod
ikut_kod = {p["kod"]: p for p in semua}

betul = 0
for kod, mesti_ada in KES:
    p = ikut_kod[kod]
    lulus = mesti_ada in p["konteks"] + p["teks"]
    betul += lulus
    print("LULUS" if lulus else "GAGAL", "|", kod, "|", mesti_ada)

# Bilangan petikan tidak boleh berubah tanpa disedari
lulus = len(semua) == 45
betul += lulus
print("LULUS" if lulus else "GAGAL", "| jumlah petikan |", len(semua))

print(f"\nMarkah: {betul}/{len(KES) + 1}")
# LATIHAN: baca resit guna regex, tanpa AI. Tidak digunakan dalam sistem.

# import json
# import re

# resit_a = """KEDAI RUNCIT MAJU
# Tarikh: 22/12/2026
# BAHAN : Roti         3.50
# BAHAN : Susu         7.90
# JUMLAH RM 11.40"""

# resit_b = """*** SELAMAT DATANG ***Restoran Selera Kita
# 22/12/2026  1:15 PM
# BAHAN : Nasi Ayam    9.00
# BAHAN : Teh Ais      2.50
# JUMLAH RM 11.50"""

# resit_c = """KEDAI RUNCIT MAJU
# Tarikh: 22/12/2026
# JUMLAH RM 20.40"""

# def baca_resit(teks):
#     baris = teks.splitlines()
#     tarikh = re.search(r"\d{2}/\d{2}/\d{4}", teks)
#     jumlah = re.search(r"JUMLAH RM (\d+\.\d{2})", teks)
#     bahan = re.search(r"BAHAN : (\d+\.\d{2})", teks)

#     return {
#         "kedai": baris[0],
#         "tarikh": tarikh.group() if tarikh else None,
#         "bahan": float(bahan.group(1)) if bahan else None,
#         "jumlah": float(jumlah.group(1)) if jumlah else None,
#     }


# for resit in [resit_a, resit_b, resit_c]:
#     print(json.dumps(baca_resit(resit), indent=2))
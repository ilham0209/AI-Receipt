# LATIHAN: belajar asas regex. Tidak digunakan dalam sistem.

# import re

# teks1 = "JUMLAH RM 25.500 JUMLAH RM 50.000"
# teks2 = "JUMLAH RM 50.500 JUMLAH RM 50.000"
# hasil1 = re.search(r"JUMLAH RM (\d+\.\d{3})", teks1),
# hasil2 = re.findall(r"JUMLAH RM (\d+\.\d{3})", teks2)
# print(hasil2)

import re

teks = "JUMLAH RM 25.50 Total: 50.00 Amount Due: 75.00"
hasil = re.findall(r"(?:JUMLAH RM|Total:|Amount Due:) (\d+\.\d{2})", teks)
print(hasil)
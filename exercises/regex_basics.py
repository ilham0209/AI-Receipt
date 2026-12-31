# LATIHAN: belajar asas regex. Tidak digunakan dalam sistem.

import re

teks = "JUMLAH RM 25.50 Total: 50.00 Amount Due: 75.00"
hasil = re.findall(r"(?:JUMLAH RM|Total:|Amount Due:) (\d+\.\d{2})", teks)
print(hasil)
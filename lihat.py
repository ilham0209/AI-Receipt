# Papar semua resit dalam database resit.db.

import sqlite3

db = sqlite3.connect("resit.db")
for baris in db.execute("SELECT Id, Kedai, Tarikh, NoResit, Jumlah, Status FROM Resit"):
        print(baris)
db.close()
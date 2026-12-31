# Cuba baca butiran daripada teks resit yang sudah ada dalam database.
import sqlite3
from receipt_reader import baca_butiran

db = sqlite3.connect("resit.db")
for id_resit, teks in db.execute("SELECT Id, TeksAsal FROM Resit").fetchall():
    print(id_resit, baca_butiran(teks))
db.close()
# Simpan resit ke database resit.db dan tolak resit pendua.
# Fail ini tidak dijalankan sendiri. ai_resit.py yang panggil.

import sqlite3

def simpan_resit(teks, data, status):
    db = sqlite3.connect("resit.db")
    db.execute("""CREATE TABLE IF NOT EXISTS Resit (
        Id INTEGER PRIMARY KEY,
        Jumlah REAL,
        Tunai REAL,
        Baki REAL,
        Kad REAL,
        Status TEXT,
        TeksAsal TEXT UNIQUE)""")
    hasil = db.execute(
        "INSERT OR IGNORE INTO Resit (Jumlah, Tunai, Baki, Kad, Status, TeksAsal) VALUES (?, ?, ?, ?, ?, ?)",
        (data["jumlah"], data["tunai"], data["baki"], data["kad"], status, teks),
    )
    db.commit()
    db.close()
    return hasil.rowcount == 1
# Simpan resit ke database resit.db dan tolak resit pendua.
# Fail ini tidak dijalankan sendiri. legacy/cli_receipts.py yang panggil.

import sqlite3
import hashlib
from pathlib import Path

def simpan_resit(teks, data, status):
    db = sqlite3.connect("resit.db")
    db.execute("""CREATE TABLE IF NOT EXISTS Resit (
        Id INTEGER PRIMARY KEY,
        Kedai TEXT,
        Tarikh TEXT,
        NoResit TEXT,
        Jumlah REAL,
        Tunai REAL,
        Baki REAL,
        Kad REAL,
        Status TEXT,
        TeksAsal TEXT UNIQUE,
        UNIQUE (NoResit, Tarikh, Jumlah))""")
    hasil = db.execute(
        """INSERT OR IGNORE INTO Resit
        (Kedai, Tarikh, NoResit, Jumlah, Tunai, Baki, Kad, Status, TeksAsal)
        VALUES (:kedai, :tarikh, :no_resit, :jumlah, :tunai, :baki, :kad, :status, :teks)""",
        {**data, "status": status, "teks": teks},
    )
    db.commit()
    db.close()
    return hasil.rowcount == 1

# Kira cap jari (hash) gambar. Gambar sama = cap jari sama.
def cap_jari(fail):
    return hashlib.sha256(Path(fail).read_bytes()).hexdigest()

# Semak sama ada gambar ini pernah diproses.
def pernah_diproses(cap):
    db = sqlite3.connect("resit.db")
    db.execute("CREATE TABLE IF NOT EXISTS Proses (CapJari TEXT PRIMARY KEY, Keputusan TEXT)")
    jumpa = db.execute("SELECT 1 FROM Proses WHERE CapJari = ?", (cap,)).fetchone()
    db.close()
    return jumpa is not None

# Catat gambar yang sudah siap diproses.
def tanda_diproses(cap, keputusan):
    db = sqlite3.connect("resit.db")
    db.execute("INSERT OR IGNORE INTO Proses (CapJari, Keputusan) VALUES (?, ?)", (cap, keputusan))
    db.commit()
    db.close()
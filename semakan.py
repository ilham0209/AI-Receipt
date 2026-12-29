# Tentukan sama ada bacaan AI boleh dipercayai.
def semak(data, teks):
    jumlah = data["jumlah"]
    ada_tunai = data["tunai"] is not None and data["baki"] is not None
    ada_kad = any(kata in teks.lower() for kata in ["kad", "card", "visa"])

    if jumlah is None:
        return "MUAT NAIK SEMULA"
    if ada_tunai:
        sepadan = round(data["tunai"] - data["baki"], 2) == jumlah
        return "OK" if sepadan else "MUAT NAIK SEMULA"
    if ada_kad and data["kad"] == jumlah:
        return "OK"
    return "SEMAK"
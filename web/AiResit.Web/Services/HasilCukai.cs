namespace AiResit.Web.Services;

// Bentuk JSON daripada POST /cukai
public record HasilCukai(int? Tahun, string Masalah, List<ItemCukai> Item);

// Jawapan bagi satu barang dalam resit
public record ItemCukai(
    string Item,
    string Keputusan,
    string Kod,
    string Bukti,
    string Sebab,
    string Rujukan,
    string Masalah);
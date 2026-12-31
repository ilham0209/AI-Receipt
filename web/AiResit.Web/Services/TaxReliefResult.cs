namespace AiResit.Web.Services;

// Bentuk JSON daripada POST /cukai
public record TaxReliefResult(int? Tahun, string Masalah, List<TaxReliefItem> Item);

// Jawapan bagi satu barang dalam resit
public record TaxReliefItem(
    string Item,
    string Keputusan,
    string Kod,
    string Bukti,
    string Sebab,
    string Rujukan,
    string Masalah);
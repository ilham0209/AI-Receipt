namespace AiResit.Web.Services;

public record ReceiptResult(
    string Status,
    decimal? Jumlah,
    decimal? Tunai,
    decimal? Baki,
    decimal? Kad,
    string? Kedai,
    string? Tarikh,
    string? NoResit);
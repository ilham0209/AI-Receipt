namespace AiResit.Web.Data;

public class Resit
{
    public int Id { get; set; }
    public string? Kedai { get; set; }
    public string? Tarikh { get; set; }
    public string? NoResit { get; set; }
    public decimal Jumlah { get; set; }
    public decimal? Tunai { get; set; }
    public decimal? Baki { get; set; }
    public decimal? Kad { get; set; }
    public string Status { get; set; } = string.Empty;
    public string CapJari { get; set; } = string.Empty;
    public DateTime DiciptaPada { get; set; }
}
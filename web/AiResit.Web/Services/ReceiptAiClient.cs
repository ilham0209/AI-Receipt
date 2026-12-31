using System.Text.Json;

namespace AiResit.Web.Services;

public class ReceiptAiClient(HttpClient http)
{
    private static readonly JsonSerializerOptions Options = new(JsonSerializerDefaults.Web)
    {
        PropertyNamingPolicy = JsonNamingPolicy.SnakeCaseLower
    };

    public Task<ReceiptResult> BacaAsync(Stream gambar, string namaFail) =>
        HantarAsync<ReceiptResult>("baca", gambar, namaFail);

    public Task<TaxReliefResult> SemakCukaiAsync(Stream gambar, string namaFail) =>
        HantarAsync<TaxReliefResult>("cukai", gambar, namaFail);

    // Kedua-dua endpoint menerima gambar, jadi cara menghantarnya dikongsi
    private async Task<T> HantarAsync<T>(string alamat, Stream gambar, string namaFail)
    {
        using var kandungan = new MultipartFormDataContent
        {
            { new StreamContent(gambar), "gambar", namaFail }
        };

        using var respons = await http.PostAsync(alamat, kandungan);

        if (!respons.IsSuccessStatusCode)
        {
            var ralat = await respons.Content.ReadFromJsonAsync<RalatServis>(Options);
            throw new InvalidOperationException(ralat?.Detail ?? "Servis AI gagal memproses gambar.");
        }

        return (await respons.Content.ReadFromJsonAsync<T>(Options))!;
    }

    private record RalatServis(string? Detail);
}
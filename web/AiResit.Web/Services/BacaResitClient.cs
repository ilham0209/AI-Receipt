using System.Text.Json;

namespace AiResit.Web.Services;

public class BacaResitClient(HttpClient http)
{
    private static readonly JsonSerializerOptions Options = new(JsonSerializerDefaults.Web)
    {
        PropertyNamingPolicy = JsonNamingPolicy.SnakeCaseLower
    };

    public async Task<HasilResit> BacaAsync(Stream gambar, string namaFail)
    {
        using var kandungan = new MultipartFormDataContent
        {
            { new StreamContent(gambar), "gambar", namaFail }
        };

        using var respons = await http.PostAsync("baca", kandungan);

        if (!respons.IsSuccessStatusCode)
        {
            var ralat = await respons.Content.ReadFromJsonAsync<RalatServis>(Options);
            throw new InvalidOperationException(ralat?.Detail ?? "Servis AI gagal memproses gambar.");
        }

        return (await respons.Content.ReadFromJsonAsync<HasilResit>(Options))!;
    }

    private record RalatServis(string? Detail);
}
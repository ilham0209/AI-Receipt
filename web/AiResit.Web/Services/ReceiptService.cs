using System.Security.Cryptography;
using AiResit.Web.Data;
using Microsoft.Data.SqlClient;
using Microsoft.EntityFrameworkCore;

namespace AiResit.Web.Services;

public record KeputusanResit(ReceiptResult Hasil, bool SudahAda);

public class ReceiptService(IDbContextFactory<AppDbContext> factory, ReceiptAiClient client)
{
    // Tidak menyentuh database, hanya meneruskan gambar kepada servis AI
    public Task<TaxReliefResult> SemakCukaiAsync(byte[] gambar, string namaFail) =>
        client.SemakCukaiAsync(new MemoryStream(gambar), namaFail);

    public async Task<KeputusanResit> ProsesAsync(byte[] gambar, string namaFail)
    {
        var capJari = Convert.ToHexString(SHA256.HashData(gambar));
        await using var db = await factory.CreateDbContextAsync();

        var lama = await db.Resit.AsNoTracking().FirstOrDefaultAsync(x => x.CapJari == capJari);
        if (lama is not null)
        {
            return new KeputusanResit(
                new ReceiptResult(lama.Status, lama.Jumlah, lama.Tunai, lama.Baki, lama.Kad, lama.Kedai, lama.Tarikh, lama.NoResit),
                true);
        }

        var hasil = await client.BacaAsync(new MemoryStream(gambar), namaFail);
        if (hasil.Status is not ("OK" or "SEMAK") || hasil.Jumlah is null)
        {
            return new KeputusanResit(hasil, false);
        }

        db.Resit.Add(new Resit
        {
            Kedai = hasil.Kedai,
            Tarikh = hasil.Tarikh,
            NoResit = hasil.NoResit,
            Jumlah = hasil.Jumlah.Value,
            Tunai = hasil.Tunai,
            Baki = hasil.Baki,
            Kad = hasil.Kad,
            Status = hasil.Status,
            CapJari = capJari,
            DiciptaPada = DateTime.Now
        });

        try
        {
            await db.SaveChangesAsync();
            return new KeputusanResit(hasil, false);
        }
        catch (DbUpdateException ex) when (ex.InnerException is SqlException { Number: 2601 or 2627 })
        {
            return new KeputusanResit(hasil, true);
        }
    }
}
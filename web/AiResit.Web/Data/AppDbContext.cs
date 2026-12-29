using Microsoft.EntityFrameworkCore;

namespace AiResit.Web.Data;

public class AppDbContext(DbContextOptions<AppDbContext> options) : DbContext(options)
{
    public DbSet<Resit> Resit => Set<Resit>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<Resit>(entity =>
        {
            entity.Property(x => x.Kedai).HasMaxLength(200);
            entity.Property(x => x.Tarikh).HasMaxLength(50);
            entity.Property(x => x.NoResit).HasMaxLength(100);
            entity.Property(x => x.Status).HasMaxLength(20);
            entity.Property(x => x.CapJari).HasMaxLength(64);

            entity.Property(x => x.Jumlah).HasPrecision(18, 2);
            entity.Property(x => x.Tunai).HasPrecision(18, 2);
            entity.Property(x => x.Baki).HasPrecision(18, 2);
            entity.Property(x => x.Kad).HasPrecision(18, 2);

            entity.HasIndex(x => x.CapJari).IsUnique();
            entity.HasIndex(x => new { x.NoResit, x.Tarikh, x.Jumlah })
                .IsUnique()
                .HasFilter("[NoResit] IS NOT NULL AND [Tarikh] IS NOT NULL");
        });
    }
}
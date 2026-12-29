using System;
using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace AiResit.Web.Migrations
{
    /// <inheritdoc />
    public partial class Mula : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.CreateTable(
                name: "Resit",
                columns: table => new
                {
                    Id = table.Column<int>(type: "int", nullable: false)
                        .Annotation("SqlServer:Identity", "1, 1"),
                    Kedai = table.Column<string>(type: "nvarchar(200)", maxLength: 200, nullable: true),
                    Tarikh = table.Column<string>(type: "nvarchar(50)", maxLength: 50, nullable: true),
                    NoResit = table.Column<string>(type: "nvarchar(100)", maxLength: 100, nullable: true),
                    Jumlah = table.Column<decimal>(type: "decimal(18,2)", precision: 18, scale: 2, nullable: false),
                    Tunai = table.Column<decimal>(type: "decimal(18,2)", precision: 18, scale: 2, nullable: true),
                    Baki = table.Column<decimal>(type: "decimal(18,2)", precision: 18, scale: 2, nullable: true),
                    Kad = table.Column<decimal>(type: "decimal(18,2)", precision: 18, scale: 2, nullable: true),
                    Status = table.Column<string>(type: "nvarchar(20)", maxLength: 20, nullable: false),
                    CapJari = table.Column<string>(type: "nvarchar(64)", maxLength: 64, nullable: false),
                    DiciptaPada = table.Column<DateTime>(type: "datetime2", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_Resit", x => x.Id);
                });

            migrationBuilder.CreateIndex(
                name: "IX_Resit_CapJari",
                table: "Resit",
                column: "CapJari",
                unique: true);

            migrationBuilder.CreateIndex(
                name: "IX_Resit_NoResit_Tarikh_Jumlah",
                table: "Resit",
                columns: new[] { "NoResit", "Tarikh", "Jumlah" },
                unique: true,
                filter: "[NoResit] IS NOT NULL AND [Tarikh] IS NOT NULL");
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropTable(
                name: "Resit");
        }
    }
}

using System;
using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

#pragma warning disable CA1814 // Prefer jagged arrays over multidimensional

namespace wt_lab7_7postgres_efcore_ostashevskaya.Migrations
{
    /// <inheritdoc />
    public partial class SeedProducts : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.InsertData(
                table: "Products",
                columns: new[] { "Id", "Category", "CreatedAt", "Description", "IsAvailable", "Name", "Price", "Quantity", "ReceivedAt", "Sku", "Supplier" },
                values: new object[,]
                {
                    { 1, "Компьютеры", new DateTime(2026, 1, 1, 0, 0, 0, 0, DateTimeKind.Utc), "Корпоративный ноутбук: 16 ГБ ОЗУ, SSD 512 ГБ, экран 14″.", true, "Ноутбук Lenovo ThinkPad E14", 2899m, 12, new DateTime(2026, 1, 5, 0, 0, 0, 0, DateTimeKind.Utc), "SKU-1001", "ООО «ТехноСнаб»" },
                    { 2, "Аксессуары", new DateTime(2026, 1, 2, 0, 0, 0, 0, DateTimeKind.Utc), "Компактная беспроводная мышь с USB-приёмником.", true, "Беспроводная мышь Logitech M185", 79m, 48, new DateTime(2026, 1, 6, 0, 0, 0, 0, DateTimeKind.Utc), "SKU-1002", "ООО «ТехноСнаб»" },
                    { 3, "Мебель", new DateTime(2026, 1, 3, 0, 0, 0, 0, DateTimeKind.Utc), "Эргономичное кресло с поясничной поддержкой.", true, "Офисное кресло ErgoLine Comfort", 529m, 7, new DateTime(2026, 1, 7, 0, 0, 0, 0, DateTimeKind.Utc), "SKU-2001", "Мебельная фабрика «Комфорт»" },
                    { 4, "Компьютеры", new DateTime(2026, 1, 4, 0, 0, 0, 0, DateTimeKind.Utc), "27-дюймовый IPS-монитор с разрешением 2560×1440.", false, "Монитор Dell UltraSharp 27″", 1099m, 0, new DateTime(2026, 1, 8, 0, 0, 0, 0, DateTimeKind.Utc), "SKU-1003", "ООО «ТехноСнаб»" },
                    { 5, "Расходники", new DateTime(2026, 1, 5, 0, 0, 0, 0, DateTimeKind.Utc), "Белая офисная бумага плотностью 80 г/м².", true, "Бумага офисная А4, 500 листов", 12.90m, 120, new DateTime(2026, 1, 9, 0, 0, 0, 0, DateTimeKind.Utc), "SKU-3001", "ООО «Офис-Маркет»" },
                    { 6, "Мебель", new DateTime(2026, 1, 6, 0, 0, 0, 0, DateTimeKind.Utc), "Разборный стеллаж, нагрузка до 150 кг на полку.", true, "Стеллаж складской металлический", 249m, 15, new DateTime(2026, 1, 10, 0, 0, 0, 0, DateTimeKind.Utc), "SKU-2002", "Мебельная фабрика «Комфорт»" }
                });
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DeleteData(
                table: "Products",
                keyColumn: "Id",
                keyValue: 1);

            migrationBuilder.DeleteData(
                table: "Products",
                keyColumn: "Id",
                keyValue: 2);

            migrationBuilder.DeleteData(
                table: "Products",
                keyColumn: "Id",
                keyValue: 3);

            migrationBuilder.DeleteData(
                table: "Products",
                keyColumn: "Id",
                keyValue: 4);

            migrationBuilder.DeleteData(
                table: "Products",
                keyColumn: "Id",
                keyValue: 5);

            migrationBuilder.DeleteData(
                table: "Products",
                keyColumn: "Id",
                keyValue: 6);
        }
    }
}

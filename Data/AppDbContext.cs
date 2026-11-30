using Microsoft.EntityFrameworkCore;
using wt_lab7_7postgres_efcore_ostashevskaya.Models;

namespace wt_lab7_7postgres_efcore_ostashevskaya.Data;

/// <summary>
/// Контекст базы данных приложения. Через DbSet&lt;Product&gt; выполняются
/// все операции чтения и записи, а EF Core формирует SQL для PostgreSQL.
/// </summary>
public class AppDbContext : DbContext
{
    public AppDbContext(DbContextOptions<AppDbContext> options)
        : base(options)
    {
    }

    /// <summary>Набор товаров. Соответствует таблице Products в PostgreSQL.</summary>
    public DbSet<Product> Products => Set<Product>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<Product>(entity =>
        {
            entity.ToTable("Products");
            entity.HasKey(product => product.Id);

            // decimal в PostgreSQL хранится как numeric(12, 2).
            entity.Property(product => product.Price).HasPrecision(12, 2);

            // Артикул товара уникален.
            entity.HasIndex(product => product.Sku).IsUnique();

            // Начальные данные создаются миграцией SeedProducts.
            entity.HasData(
                new Product
                {
                    Id = 1,
                    Name = "Ноутбук Lenovo ThinkPad E14",
                    Sku = "SKU-1001",
                    Category = "Компьютеры",
                    Supplier = "ООО «ТехноСнаб»",
                    Quantity = 12,
                    Price = 2_899m,
                    Description = "Корпоративный ноутбук: 16 ГБ ОЗУ, SSD 512 ГБ, экран 14″.",
                    Warehouse = "Основной склад",
                    IsAvailable = true,
                    ReceivedAt = new DateTime(2026, 1, 5, 0, 0, 0, DateTimeKind.Utc),
                    CreatedAt = new DateTime(2026, 1, 1, 0, 0, 0, DateTimeKind.Utc)
                },
                new Product
                {
                    Id = 2,
                    Name = "Беспроводная мышь Logitech M185",
                    Sku = "SKU-1002",
                    Category = "Аксессуары",
                    Supplier = "ООО «ТехноСнаб»",
                    Quantity = 48,
                    Price = 79m,
                    Description = "Компактная беспроводная мышь с USB-приёмником.",
                    Warehouse = "Основной склад",
                    IsAvailable = true,
                    ReceivedAt = new DateTime(2026, 1, 6, 0, 0, 0, DateTimeKind.Utc),
                    CreatedAt = new DateTime(2026, 1, 2, 0, 0, 0, DateTimeKind.Utc)
                },
                new Product
                {
                    Id = 3,
                    Name = "Офисное кресло ErgoLine Comfort",
                    Sku = "SKU-2001",
                    Category = "Мебель",
                    Supplier = "Мебельная фабрика «Комфорт»",
                    Quantity = 7,
                    Price = 529m,
                    Description = "Эргономичное кресло с поясничной поддержкой.",
                    Warehouse = "Основной склад",
                    IsAvailable = true,
                    ReceivedAt = new DateTime(2026, 1, 7, 0, 0, 0, DateTimeKind.Utc),
                    CreatedAt = new DateTime(2026, 1, 3, 0, 0, 0, DateTimeKind.Utc)
                },
                new Product
                {
                    Id = 4,
                    Name = "Монитор Dell UltraSharp 27″",
                    Sku = "SKU-1003",
                    Category = "Компьютеры",
                    Supplier = "ООО «ТехноСнаб»",
                    Quantity = 0,
                    Price = 1_099m,
                    Description = "27-дюймовый IPS-монитор с разрешением 2560×1440.",
                    Warehouse = "Основной склад",
                    IsAvailable = false,
                    ReceivedAt = new DateTime(2026, 1, 8, 0, 0, 0, DateTimeKind.Utc),
                    CreatedAt = new DateTime(2026, 1, 4, 0, 0, 0, DateTimeKind.Utc)
                },
                new Product
                {
                    Id = 5,
                    Name = "Бумага офисная А4, 500 листов",
                    Sku = "SKU-3001",
                    Category = "Расходники",
                    Supplier = "ООО «Офис-Маркет»",
                    Quantity = 120,
                    Price = 12.90m,
                    Description = "Белая офисная бумага плотностью 80 г/м².",
                    Warehouse = "Основной склад",
                    IsAvailable = true,
                    ReceivedAt = new DateTime(2026, 1, 9, 0, 0, 0, DateTimeKind.Utc),
                    CreatedAt = new DateTime(2026, 1, 5, 0, 0, 0, DateTimeKind.Utc)
                },
                new Product
                {
                    Id = 6,
                    Name = "Стеллаж складской металлический",
                    Sku = "SKU-2002",
                    Category = "Мебель",
                    Supplier = "Мебельная фабрика «Комфорт»",
                    Quantity = 15,
                    Price = 249m,
                    Description = "Разборный стеллаж, нагрузка до 150 кг на полку.",
                    Warehouse = "Основной склад",
                    IsAvailable = true,
                    ReceivedAt = new DateTime(2026, 1, 10, 0, 0, 0, DateTimeKind.Utc),
                    CreatedAt = new DateTime(2026, 1, 6, 0, 0, 0, DateTimeKind.Utc)
                });
        });
    }
}

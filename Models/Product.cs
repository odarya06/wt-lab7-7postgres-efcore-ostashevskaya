using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace wt_lab7_7postgres_efcore_ostashevskaya.Models;

/// <summary>
/// Товар на складе — основная сущность предметной области «Склад и логистика».
/// Модель перенесена из лабораторных работ WT-4 (MVC), WT-5 (Razor Pages) и WT-6 (Minimal API).
/// </summary>
public class Product
{
    /// <summary>Идентификатор товара. Генерируется базой данных.</summary>
    public int Id { get; set; }

    /// <summary>Наименование товара.</summary>
    [Required]
    [StringLength(100)]
    public string Name { get; set; } = string.Empty;

    /// <summary>Артикул товара.</summary>
    [Required]
    [StringLength(20)]
    public string Sku { get; set; } = string.Empty;

    /// <summary>Категория товара.</summary>
    [Required]
    [StringLength(50)]
    public string Category { get; set; } = string.Empty;

    /// <summary>Поставщик.</summary>
    [Required]
    [StringLength(100)]
    public string Supplier { get; set; } = string.Empty;

    /// <summary>Количество на складе, шт.</summary>
    [Range(0, 100_000)]
    public int Quantity { get; set; }

    /// <summary>Цена за единицу, BYN.</summary>
    [Range(0.01, 1_000_000)]
    public decimal Price { get; set; }

    /// <summary>Описание товара.</summary>
    [StringLength(300)]
    public string? Description { get; set; }

    /// <summary>Склад, на котором хранится товар.</summary>
    [StringLength(50)]
    public string Warehouse { get; set; } = "Основной склад";

    /// <summary>Доступен к продаже.</summary>
    public bool IsAvailable { get; set; } = true;

    /// <summary>Дата поступления на склад.</summary>
    public DateTime ReceivedAt { get; set; } = DateTime.UtcNow;

    /// <summary>Дата и время создания записи в базе данных.</summary>
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;

    /// <summary>
    /// Стоимость партии: цена × количество. Вычисляемое свойство,
    /// в таблицу Products не сохраняется.
    /// </summary>
    [NotMapped]
    public decimal TotalValue => Price * Quantity;
}

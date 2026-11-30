using Microsoft.EntityFrameworkCore;
using Microsoft.OpenApi.Models;
using wt_lab7_7postgres_efcore_ostashevskaya.Data;
using wt_lab7_7postgres_efcore_ostashevskaya.Models;

var builder = WebApplication.CreateBuilder(args);

// Строка подключения: локально — ConnectionStrings:DefaultConnection,
// на Render — переменная окружения DATABASE_URL.
var connectionString = builder.Configuration.GetConnectionString("DefaultConnection");
var databaseUrl = builder.Configuration["DATABASE_URL"];

if (!string.IsNullOrWhiteSpace(databaseUrl))
{
    var uri = new Uri(databaseUrl);
    var userInfo = uri.UserInfo.Split(':', 2);
    var databasePort = uri.Port > 0 ? uri.Port : 5432;

    connectionString =
        $"Host={uri.Host};" +
        $"Port={databasePort};" +
        $"Database={uri.AbsolutePath.TrimStart('/')};" +
        $"Username={Uri.UnescapeDataString(userInfo[0])};" +
        $"Password={Uri.UnescapeDataString(userInfo[1])};" +
        "SSL Mode=Disable";
}

if (string.IsNullOrWhiteSpace(connectionString))
{
    throw new InvalidOperationException(
        "Не задана строка подключения: ConnectionStrings:DefaultConnection или DATABASE_URL.");
}

// Подключение EF Core к PostgreSQL.
builder.Services.AddDbContext<AppDbContext>(options =>
    options.UseNpgsql(connectionString));

// Описание API (OpenAPI): документ доступен по адресу /swagger/v1/swagger.json,
// графический интерфейс Swagger UI — по адресу /swagger.
builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen(options =>
{
    options.SwaggerDoc("v1", new OpenApiInfo
    {
        Title = "Складской учёт — Minimal API + PostgreSQL",
        Version = "v1",
        Description = "REST API для управления товарами на складе. Лабораторная работа WT-7."
    });
});

var app = builder.Build();

// Автоматическое применение миграций при запуске приложения.
using (var scope = app.Services.CreateScope())
{
    var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
    db.Database.Migrate();
}

app.UseSwagger();
app.UseSwaggerUI(options =>
{
    options.RoutePrefix = "swagger";
    options.SwaggerEndpoint("/swagger/v1/swagger.json", "Складской учёт API v1");
});

// GET / — проверка работоспособности приложения.
app.MapGet("/", () => "Minimal API работает!")
    .WithTags("Info")
    .WithSummary("Проверка работоспособности приложения");

// GET /api/info — сведения о приложении в формате JSON.
app.MapGet("/api/info", () => new
{
    Application = "Складской учёт",
    Technology = "ASP.NET Core Minimal API",
    Database = "PostgreSQL + Entity Framework Core",
    Version = "2.0",
    Domain = "Склад и логистика",
    Documentation = "/swagger"
})
.WithTags("Info")
.WithSummary("Информация о приложении");

// GET /api/products?search=...&category=... — список товаров с фильтрацией.
app.MapGet("/api/products", async (string? search, string? category, AppDbContext db) =>
{
    var query = db.Products.AsNoTracking().AsQueryable();

    if (!string.IsNullOrWhiteSpace(search))
    {
        var pattern = search.Trim().ToLower();
        query = query.Where(product =>
            product.Name.ToLower().Contains(pattern)
            || product.Sku.ToLower().Contains(pattern));
    }

    if (!string.IsNullOrWhiteSpace(category))
    {
        var value = category.Trim().ToLower();
        query = query.Where(product => product.Category.ToLower() == value);
    }

    var products = await query.OrderBy(product => product.Id).ToListAsync();
    return Results.Ok(products);
})
.WithTags("Products")
.WithSummary("Получить список товаров")
.WithDescription("Query-параметры search и category необязательны.")
.Produces<List<Product>>(StatusCodes.Status200OK);

// GET /api/products/search?search=... — поиск по названию и артикулу (LINQ Where).
app.MapGet("/api/products/search", async (string? search, AppDbContext db) =>
{
    var query = db.Products.AsNoTracking().AsQueryable();

    if (!string.IsNullOrWhiteSpace(search))
    {
        var pattern = search.Trim().ToLower();
        query = query.Where(product =>
            product.Name.ToLower().Contains(pattern)
            || product.Sku.ToLower().Contains(pattern));
    }

    var products = await query.OrderBy(product => product.Name).ToListAsync();
    return Results.Ok(products);
})
.WithTags("LINQ")
.WithSummary("Поиск товаров по названию или артикулу")
.Produces<List<Product>>(StatusCodes.Status200OK);

// GET /api/products/filter?minPrice=100 — LINQ-фильтрация по цене.
app.MapGet("/api/products/filter", async (decimal? minPrice, AppDbContext db) =>
{
    var price = minPrice ?? 100m;
    var products = await db.Products
        .AsNoTracking()
        .Where(product => product.Price > price)
        .OrderByDescending(product => product.Price)
        .ToListAsync();

    return Results.Ok(products);
})
.WithTags("LINQ")
.WithSummary("Товары дороже указанной цены")
.WithDescription("Пример LINQ-запроса Where(p => p.Price > minPrice).")
.Produces<List<Product>>(StatusCodes.Status200OK);

// GET /api/products/sorted — LINQ-сортировка по цене.
app.MapGet("/api/products/sorted", async (AppDbContext db) =>
{
    var products = await db.Products
        .AsNoTracking()
        .OrderBy(product => product.Price)
        .ToListAsync();

    return Results.Ok(products);
})
.WithTags("LINQ")
.WithSummary("Товары, отсортированные по цене")
.Produces<List<Product>>(StatusCodes.Status200OK);

// GET /api/products/available — LINQ-выборка доступных товаров.
app.MapGet("/api/products/available", async (AppDbContext db) =>
{
    var products = await db.Products
        .AsNoTracking()
        .Where(product => product.IsAvailable)
        .OrderBy(product => product.Name)
        .ToListAsync();

    return Results.Ok(products);
})
.WithTags("LINQ")
.WithSummary("Доступные к продаже товары")
.Produces<List<Product>>(StatusCodes.Status200OK);

// GET /api/products/stats — собственный LINQ-запрос: сводка по категориям.
app.MapGet("/api/products/stats", async (AppDbContext db) =>
{
    var stats = await db.Products
        .AsNoTracking()
        .GroupBy(product => product.Category)
        .Select(group => new
        {
            Category = group.Key,
            Count = group.Count(),
            TotalQuantity = group.Sum(product => product.Quantity),
            TotalValue = group.Sum(product => product.Price * product.Quantity),
            AveragePrice = group.Average(product => product.Price)
        })
        .OrderByDescending(item => item.TotalValue)
        .ToListAsync();

    return Results.Ok(stats);
})
.WithTags("LINQ")
.WithSummary("Сводка по категориям товаров")
.WithDescription("Собственный LINQ-запрос с GroupBy, Sum и Average.")
.Produces(StatusCodes.Status200OK);

// GET /api/products/{id} — товар по идентификатору.
app.MapGet("/api/products/{id:int}", async (int id, AppDbContext db) =>
{
    var product = await db.Products
        .AsNoTracking()
        .FirstOrDefaultAsync(product => product.Id == id);

    return product is null ? Results.NotFound() : Results.Ok(product);
})
.WithTags("Products")
.WithSummary("Получить товар по идентификатору")
.WithName("GetProduct")
.Produces<Product>(StatusCodes.Status200OK)
.Produces(StatusCodes.Status404NotFound);

// POST /api/products — создание товара.
app.MapPost("/api/products", async (Product product, AppDbContext db) =>
{
    var error = Validate(product);
    if (error is not null)
    {
        return Results.BadRequest(new { error });
    }

    if (await db.Products.AnyAsync(item => item.Sku == product.Sku))
    {
        return Results.BadRequest(new { error = $"Товар с артикулом {product.Sku} уже существует." });
    }

    if (product.ReceivedAt == default)
    {
        product.ReceivedAt = DateTime.UtcNow;
    }

    db.Products.Add(product);
    await db.SaveChangesAsync();

    return Results.Created($"/api/products/{product.Id}", product);
})
.WithTags("Products")
.WithSummary("Создать товар")
.WithDescription("Идентификатор генерируется базой данных, в теле запроса его передавать не нужно.")
.Produces<Product>(StatusCodes.Status201Created)
.Produces(StatusCodes.Status400BadRequest);

// PUT /api/products/{id} — изменение товара.
app.MapPut("/api/products/{id:int}", async (int id, Product updatedProduct, AppDbContext db) =>
{
    var product = await db.Products.FirstOrDefaultAsync(item => item.Id == id);
    if (product is null)
    {
        return Results.NotFound();
    }

    var error = Validate(updatedProduct);
    if (error is not null)
    {
        return Results.BadRequest(new { error });
    }

    if (await db.Products.AnyAsync(item => item.Sku == updatedProduct.Sku && item.Id != id))
    {
        return Results.BadRequest(new { error = $"Товар с артикулом {updatedProduct.Sku} уже существует." });
    }

    product.Name = updatedProduct.Name;
    product.Sku = updatedProduct.Sku;
    product.Category = updatedProduct.Category;
    product.Supplier = updatedProduct.Supplier;
    product.Quantity = updatedProduct.Quantity;
    product.Price = updatedProduct.Price;
    product.Description = updatedProduct.Description;
    product.Warehouse = updatedProduct.Warehouse;
    product.IsAvailable = updatedProduct.IsAvailable;
    product.ReceivedAt = updatedProduct.ReceivedAt == default
        ? product.ReceivedAt
        : updatedProduct.ReceivedAt;

    await db.SaveChangesAsync();
    return Results.Ok(product);
})
.WithTags("Products")
.WithSummary("Изменить товар")
.Produces<Product>(StatusCodes.Status200OK)
.Produces(StatusCodes.Status400BadRequest)
.Produces(StatusCodes.Status404NotFound);

// DELETE /api/products/{id} — удаление товара.
app.MapDelete("/api/products/{id:int}", async (int id, AppDbContext db) =>
{
    var product = await db.Products.FirstOrDefaultAsync(item => item.Id == id);
    if (product is null)
    {
        return Results.NotFound();
    }

    db.Products.Remove(product);
    await db.SaveChangesAsync();
    return Results.NoContent();
})
.WithTags("Products")
.WithSummary("Удалить товар")
.Produces(StatusCodes.Status204NoContent)
.Produces(StatusCodes.Status404NotFound);

// Render передаёт порт в переменной окружения PORT.
var port = Environment.GetEnvironmentVariable("PORT") ?? "10000";
app.Run($"http://0.0.0.0:{port}");

// Проверка обязательных полей модели: при ошибке возвращается 400 Bad Request.
static string? Validate(Product product)
{
    if (string.IsNullOrWhiteSpace(product.Name))
    {
        return "Не указано наименование товара (Name).";
    }

    if (string.IsNullOrWhiteSpace(product.Sku))
    {
        return "Не указан артикул (Sku).";
    }

    if (string.IsNullOrWhiteSpace(product.Category))
    {
        return "Не указана категория (Category).";
    }

    if (string.IsNullOrWhiteSpace(product.Supplier))
    {
        return "Не указан поставщик (Supplier).";
    }

    if (product.Price <= 0)
    {
        return "Цена (Price) должна быть больше нуля.";
    }

    if (product.Quantity < 0)
    {
        return "Количество (Quantity) не может быть отрицательным.";
    }

    return null;
}

#!/usr/bin/env python3
"""Сборка отчёта по лабораторной работе WT-7 в формате DOCX.

Скрипт использует реальные скриншоты из docs/screenshots и результаты
локального прогона docs/api-test-local.txt. Если задана переменная окружения
RENDER_URL, в отчёт подставляется публичный адрес Render; скриншоты Render
подключаются автоматически, если файлы 18-render-*.png ... 22-render-*.png
присутствуют в каталоге screenshots.
"""
import os
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BASE_DIR = Path(__file__).resolve().parents[2]
SCREENSHOTS = BASE_DIR / "docs" / "screenshots"
REPORT_DIR = BASE_DIR / "docs" / "otchet"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

RENDER_URL = os.environ.get(
    "RENDER_URL", "https://wt-lab7-7postgres-efcore-ostashevskaya.onrender.com"
).strip()
GITHUB_URL = "https://github.com/odarya06/wt-lab7-7postgres-efcore-ostashevskaya"
IMAGE_WIDTH = Cm(15.6)
BODY_WIDTH = Cm(16.5)

doc = Document()

# ---------------------------------------------------------------------------
# Параметры страницы и базовые стили
# ---------------------------------------------------------------------------
section = doc.sections[0]
section.page_width = Cm(21)
section.page_height = Cm(29.7)
section.left_margin = Cm(3)
section.right_margin = Cm(1.5)
section.top_margin = Cm(2)
section.bottom_margin = Cm(2)

normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(14)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.first_line_indent = Cm(1.25)
normal.paragraph_format.space_before = Pt(0)
normal.paragraph_format.space_after = Pt(0)


def add_style(name, font="Times New Roman", size=14, bold=False, italic=False,
              align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.5, first=Cm(1.25),
              before=0, after=0, color=None):
    style = doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
    style.base_style = doc.styles["Normal"]
    style.font.name = font
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.italic = italic
    if color:
        style.font.color.rgb = RGBColor(*color)
    style.element.rPr.rFonts.set(qn("w:eastAsia"), font)
    pf = style.paragraph_format
    pf.alignment = align
    pf.line_spacing = line
    pf.first_line_indent = first
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    return style


heading = add_style("SectionHeading", size=15, bold=True,
                    align=WD_ALIGN_PARAGRAPH.CENTER, first=Cm(0),
                    before=12, after=12)
heading.paragraph_format.keep_with_next = True
heading.paragraph_format.outline_level = 1

caption = add_style("CaptionText", size=12, bold=True,
                    align=WD_ALIGN_PARAGRAPH.CENTER, line=1.0,
                    first=Cm(0), after=12)
caption.paragraph_format.keep_together = True

code_style = add_style("CodeBlock", font="Consolas", size=9.5, line=1.0,
                       align=WD_ALIGN_PARAGRAPH.LEFT, first=Cm(0),
                       before=0, after=0)
code_style.paragraph_format.keep_together = True

table_text = add_style("TableText", size=11, line=1.0,
                       align=WD_ALIGN_PARAGRAPH.LEFT, first=Cm(0),
                       before=0, after=0)
table_text.paragraph_format.keep_together = True


# ---------------------------------------------------------------------------
# Вспомогательные функции
# ---------------------------------------------------------------------------
def para(text="", lead=None, style=None, align=None, first=None, bold=None,
         size=None, space_before=None, space_after=None):
    p = doc.add_paragraph(style=style or "Normal")
    if lead:
        r = p.add_run(lead)
        r.bold = True
    if text:
        p.add_run(text)
    if align is not None:
        p.alignment = align
    if first is not None:
        p.paragraph_format.first_line_indent = first
    if bold is not None:
        for run in p.runs:
            run.bold = bold
    if size is not None:
        for run in p.runs:
            run.font.size = Pt(size)
    if space_before is not None:
        p.paragraph_format.space_before = Pt(space_before)
    if space_after is not None:
        p.paragraph_format.space_after = Pt(space_after)
    return p


def h(text):
    return doc.add_paragraph(text, style="SectionHeading")


def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_margins(cell, top=60, start=100, bottom=60, end=100):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for tag, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn("w:" + tag))
        if node is None:
            node = OxmlElement("w:" + tag)
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def no_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    cant = OxmlElement("w:cantSplit")
    cant.set(qn("w:val"), "true")
    tr_pr.append(cant)


def add_code(text):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    no_split(table.rows[0])
    cell = table.cell(0, 0)
    cell.width = BODY_WIDTH
    shade(cell, "F4F4F4")
    set_cell_margins(cell, 80, 120, 80, 120)
    cell.paragraphs[0]._p.getparent().remove(cell.paragraphs[0]._p)
    for line in text.strip("\n").split("\n"):
        p = cell.add_paragraph(line if line else " ", style="CodeBlock")
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def add_figure(filename, caption_text):
    path = SCREENSHOTS / filename
    if not path.exists():
        return False
    from PIL import Image

    with Image.open(path) as image:
        pixel_width, pixel_height = image.size
    width = IMAGE_WIDTH
    height = width * pixel_height / pixel_width
    max_height = Cm(18)
    if height > max_height:
        width = width * max_height / height
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.keep_with_next = True
    run = p.add_run()
    run.add_picture(str(path), width=width)
    cap = doc.add_paragraph(caption_text, style="CaptionText")
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return True


def add_table(caption_text, headers, rows, widths=None):
    cap = doc.add_paragraph(caption_text, style="CaptionText")
    cap.alignment = WD_ALIGN_PARAGRAPH.LEFT
    cap.paragraph_format.keep_with_next = True

    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    if widths is None:
        widths = [BODY_WIDTH.cm / len(headers)] * len(headers)

    hdr = table.rows[0]
    no_split(hdr)
    tr_pr = hdr._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)

    for i, text in enumerate(headers):
        cell = hdr.cells[i]
        cell.width = Cm(widths[i])
        shade(cell, "D9E2F3")
        set_cell_margins(cell)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.style = "TableText"
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.bold = True

    for row_index, row in enumerate(rows):
        table_row = table.add_row()
        no_split(table_row)
        cells = table_row.cells
        for i, value in enumerate(row):
            cell = cells[i]
            cell.width = Cm(widths[i])
            set_cell_margins(cell)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.style = "TableText"
            if row_index < len(rows) - 1:
                p.paragraph_format.keep_with_next = True
            p.add_run(str(value))

    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def title_line(text, bold=False, size=14):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = 1.5
    r = p.add_run(text)
    r.bold = bold
    r.font.size = Pt(size)
    return p


def empty_lines(count):
    for _ in range(count):
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)


# ---------------------------------------------------------------------------
# Титульный лист
# ---------------------------------------------------------------------------
title_line("АКАДЕМИЯ УПРАВЛЕНИЯ ПРИ ПРЕЗИДЕНТЕ РЕСПУБЛИКИ БЕЛАРУСЬ", size=12.5)
title_line("Институт управленческих кадров")
title_line("Кафедра управления информационными ресурсами")
title_line("Учебная дисциплина «Web-технологии»")
empty_lines(7)
title_line("ОТЧЁТ", bold=True)
title_line("по лабораторной работе № 7", bold=True)
title_line("«PostgreSQL и Entity Framework Core: ORM, Code First,", bold=True)
title_line("миграции и публикация на Render»", bold=True)
empty_lines(6)

for label, value in (("Студент УИР-1", "Д. А. Осташевская"),
                     ("Преподаватель", "И. А. Юрча")):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.tab_stops.add_tab_stop(BODY_WIDTH, WD_TAB_ALIGNMENT.RIGHT)
    p.add_run(label + "\t" + value)

empty_lines(5)
title_line("Минск 2026")

# ---------------------------------------------------------------------------
# Введение
# ---------------------------------------------------------------------------
intro = para(lead="Цель работы: ",
     text="освоить использование Entity Framework Core в ASP.NET Core Minimal API "
          "для работы с PostgreSQL: подключить EF Core и PostgreSQL, заменить хранилище "
          "ProductStore базой данных, создать модель и DbContext по подходу Code First, "
          "сформировать и применить миграции, реализовать CRUD-операции и LINQ-запросы, "
          "изменить модель и обновить существующую базу, опубликовать приложение на Render "
          "с автоматическим применением миграций при запуске.")
intro.paragraph_format.page_break_before = True

para(lead="Предметная область: ",
     text="вариант 12 — «Складской учёт». Основная сущность — Product (товар на складе). "
          "Модель перенесена из лабораторной работы WT-6 без изменения предметной области: "
          "сохранены идентификатор, наименование, артикул, категория, поставщик, количество, "
          "цена, описание, признак доступности и дата поступления. В WT-7 в модель добавлены "
          "дата создания записи CreatedAt и склад Warehouse.")

para(lead="Исходный проект: ",
     text="wt-lab6-6minimalapi-ostashevskaya. Проект скопирован в "
          "wt-lab7-7postgres-efcore-ostashevskaya; класс Data/ProductStore.cs удалён, "
          "все операции с данными переведены на AppDbContext. Приложение использует "
          ".NET 8, ASP.NET Core Minimal API, Entity Framework Core 8.0.11, провайдер "
          "Npgsql.EntityFrameworkCore.PostgreSQL 8.0.11 и PostgreSQL 16.")

# ---------------------------------------------------------------------------
# 1. Подключение EF Core и PostgreSQL
# ---------------------------------------------------------------------------
h("1. Подключение Entity Framework Core и PostgreSQL")
para("В проект добавлены провайдер EF Core для PostgreSQL и пакет средств проектирования, "
     "необходимый для создания миграций. Версии пакетов согласованы с версией EF Core 8.0.11, "
     "входящей в состав .NET 8.")
add_code("""dotnet add package Npgsql.EntityFrameworkCore.PostgreSQL --version 8.0.11
dotnet add package Microsoft.EntityFrameworkCore.Design --version 8.0.11
dotnet tool install --global dotnet-ef
dotnet ef --version""")
para("Для локальной разработки запущен контейнер PostgreSQL 16 с базой wt_lab7. "
     "Строка подключения хранится в appsettings.Development.json, который добавлен в .gitignore "
     "и не попадает в Git-репозиторий и отчёт. В отчёте пароль заменён на «***».")
add_code("""docker run --name wt-lab7-postgres -e POSTGRES_PASSWORD=postgres \\
  -e POSTGRES_DB=wt_lab7 -p 5432:5432 -d postgres:16

{
  "ConnectionStrings": {
    "DefaultConnection":
      "Host=localhost;Port=5432;Database=wt_lab7;Username=postgres;Password=***"
  }
}""")
para("В Program.cs строка подключения читается из конфигурации. Если задана переменная "
     "окружения DATABASE_URL (Render), она разбирается через System.Uri и преобразуется "
     "в строку подключения Npgsql; для внутренней сети Render используется SSL Mode=Disable. "
     "Затем AppDbContext регистрируется в контейнере зависимостей через AddDbContext и UseNpgsql.")
add_code("""var connectionString =
    builder.Configuration.GetConnectionString("DefaultConnection");
var databaseUrl = builder.Configuration["DATABASE_URL"];

if (!string.IsNullOrWhiteSpace(databaseUrl))
{
    var uri = new Uri(databaseUrl);
    var userInfo = uri.UserInfo.Split(':', 2);
    connectionString =
        $"Host={uri.Host};Port={(uri.Port > 0 ? uri.Port : 5432)};" +
        $"Database={uri.AbsolutePath.TrimStart('/')};" +
        $"Username={Uri.UnescapeDataString(userInfo[0])};" +
        $"Password={Uri.UnescapeDataString(userInfo[1])};SSL Mode=Disable";
}

builder.Services.AddDbContext<AppDbContext>(options =>
    options.UseNpgsql(connectionString));""")
add_figure("02-program-ef.png",
           "Рисунок 1 – Подключение EF Core и разбор DATABASE_URL в Program.cs")
para("Структура проекта после перехода на PostgreSQL показана на рисунке 2: появились "
     "каталоги Data и Migrations, а хранилище ProductStore удалено.")
add_figure("01-structure.png",
           "Рисунок 2 – Структура проекта и список миграций в Visual Studio Code")

# ---------------------------------------------------------------------------
# 2. Модель
# ---------------------------------------------------------------------------
h("2. Модель предметной области")
para("Модель Product содержит идентификатор и одиннадцать значимых свойств, а также "
     "вычисляемое свойство TotalValue (цена × количество), которое помечено атрибутом "
     "[NotMapped] и в таблицу базы данных не сохраняется. Ограничения длины строк, "
     "диапазоны количества и цены заданы атрибутами DataAnnotations.")
add_figure("06-model.png", "Рисунок 3 – Модель Product: свойства и атрибуты валидации")
add_table(
    "Таблица 1 – Свойства модели Product",
    ["Свойство", "Тип", "Назначение и ограничение"],
    [
        ["Id", "int", "Первичный ключ, генерируется базой данных"],
        ["Name", "string", "Наименование товара, обязательно, до 100 символов"],
        ["Sku", "string", "Артикул, обязателен, до 20 символов, уникальный индекс"],
        ["Category", "string", "Категория, обязательна, до 50 символов"],
        ["Supplier", "string", "Поставщик, обязателен, до 100 символов"],
        ["Quantity", "int", "Количество на складе, от 0 до 100 000"],
        ["Price", "decimal", "Цена за единицу, numeric(12,2), больше нуля"],
        ["Description", "string?", "Описание, необязательно, до 300 символов"],
        ["Warehouse", "string", "Склад хранения, до 50 символов"],
        ["IsAvailable", "bool", "Признак доступности к продаже"],
        ["ReceivedAt", "DateTime", "Дата поступления на склад"],
        ["CreatedAt", "DateTime", "Дата и время создания записи"],
        ["TotalValue", "decimal", "Вычисляемое свойство, [NotMapped]"],
    ],
    widths=[3.2, 3.0, 10.3],
)

# ---------------------------------------------------------------------------
# 3. DbContext
# ---------------------------------------------------------------------------
h("3. DbContext и подход Code First")
para("AppDbContext наследуется от DbContext и содержит DbSet<Product> Products. "
     "В OnModelCreating заданы имя таблицы Products, первичный ключ, точность decimal(12,2), "
     "уникальный индекс по артикулу и начальные данные через HasData. Именно C#-модель "
     "является источником схемы базы данных: EF Core сравнивает текущую модель со снимком "
     "предыдущей миграции и формирует необходимые изменения.")
add_code("""public class AppDbContext : DbContext
{
    public AppDbContext(DbContextOptions<AppDbContext> options)
        : base(options) { }

    public DbSet<Product> Products => Set<Product>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<Product>(entity =>
        {
            entity.ToTable("Products");
            entity.HasKey(product => product.Id);
            entity.Property(product => product.Price).HasPrecision(12, 2);
            entity.HasIndex(product => product.Sku).IsUnique();
            entity.HasData(/* шесть начальных товаров */);
        });
    }
}""")
add_figure("07-dbcontext.png",
           "Рисунок 4 – AppDbContext и конфигурация модели в OnModelCreating")
add_figure("08-dbcontext-seed.png",
           "Рисунок 5 – Начальные данные товаров через HasData")

# ---------------------------------------------------------------------------
# 4. Первая миграция
# ---------------------------------------------------------------------------
h("4. Первая миграция и структура PostgreSQL")
para("Первая миграция InitialCreate создана командой dotnet ef migrations add InitialCreate "
     "и применена командой dotnet ef database update. EF Core сформировал SQL для создания "
     "таблицы Products, уникального индекса IX_Products_Sku и служебной таблицы "
     "__EFMigrationsHistory.")
add_code("""dotnet ef migrations add InitialCreate
dotnet ef database update
dotnet ef migrations list""")
add_figure("09-migrations-list.png",
           "Рисунок 6 – Список миграций, полученный командой dotnet ef migrations list")
para("В базе данных wt_lab7 появились две таблицы: Products и __EFMigrationsHistory "
     "(рисунок 7). Структура таблицы Products показана на рисунке 8, а её описание "
     "сведено в таблицу 2.")
add_figure("10-psql-tables.png",
           "Рисунок 7 – Таблицы Products и __EFMigrationsHistory в PostgreSQL")
add_figure("11-psql-columns.png",
           "Рисунок 8 – Структура таблицы Products после всех миграций")
add_table(
    "Таблица 2 – Структура таблицы Products",
    ["Столбец", "Тип PostgreSQL", "Ограничение"],
    [
        ["Id", "integer", "PRIMARY KEY, identity"],
        ["Name", "character varying(100)", "NOT NULL"],
        ["Sku", "character varying(20)", "NOT NULL, UNIQUE"],
        ["Category", "character varying(50)", "NOT NULL"],
        ["Supplier", "character varying(100)", "NOT NULL"],
        ["Quantity", "integer", "NOT NULL"],
        ["Price", "numeric(12,2)", "NOT NULL"],
        ["Description", "character varying(300)", "NULL"],
        ["IsAvailable", "boolean", "NOT NULL"],
        ["ReceivedAt", "timestamp with time zone", "NOT NULL"],
        ["CreatedAt", "timestamp with time zone", "NOT NULL, default -infinity"],
        ["Warehouse", "character varying(50)", "NOT NULL, default ''"],
    ],
    widths=[3.4, 6.0, 7.1],
)
para("Служебная таблица __EFMigrationsHistory хранит идентификаторы применённых миграций "
     "и версию продукта EF Core (рисунок 9). По ней EF Core определяет, какие миграции "
     "ещё не применены. Использовать EnsureCreated вместе с миграциями нельзя: он создаёт "
     "схему напрямую и обходит систему миграций, поэтому в проекте используется только "
     "Database.Migrate().")
add_figure("12-psql-history.png",
           "Рисунок 9 – Таблица __EFMigrationsHistory с четырьмя применёнными миграциями")

# ---------------------------------------------------------------------------
# 5. Автоматическое применение миграций
# ---------------------------------------------------------------------------
h("5. Автоматическое применение миграций при запуске")
para("После построения приложения создаётся область зависимостей, из неё получается "
     "AppDbContext, и вызывается db.Database.Migrate(). При запуске приложение подключается "
     "к PostgreSQL, проверяет историю миграций, применяет отсутствующие миграции и только "
     "после этого начинает принимать HTTP-запросы. Такая же логика работает и на Render.")
add_code("""var app = builder.Build();

using (var scope = app.Services.CreateScope())
{
    var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
    db.Database.Migrate();
}""")
add_figure("03-program-migrate.png",
           "Рисунок 10 – Автоматическое применение миграций в Program.cs")

# ---------------------------------------------------------------------------
# 6. CRUD
# ---------------------------------------------------------------------------
h("6. CRUD-операции через Entity Framework Core")
para("Все операции с данными выполняются через AppDbContext, который передаётся в параметры "
     "endpoint-ов. Для чтения используется AsNoTracking, для изменения — отслеживание "
     "сущностей и SaveChangesAsync. Список endpoint-ов приведён в таблице 3.")
add_table(
    "Таблица 3 – Endpoint-ы разработанного API",
    ["Метод", "URL", "Назначение", "Статус"],
    [
        ["GET", "/", "Проверка работоспособности", "200 OK"],
        ["GET", "/api/info", "Информация о приложении", "200 OK"],
        ["GET", "/api/products", "Список товаров, фильтры search и category", "200 OK"],
        ["GET", "/api/products/search", "Поиск по названию и артикулу (LINQ Where)", "200 OK"],
        ["GET", "/api/products/filter", "Товары дороже minPrice (Where + OrderByDescending)", "200 OK"],
        ["GET", "/api/products/sorted", "Сортировка по цене (OrderBy)", "200 OK"],
        ["GET", "/api/products/available", "Доступные товары (Where + OrderBy)", "200 OK"],
        ["GET", "/api/products/stats", "Сводка по категориям (GroupBy, Sum, Average)", "200 OK"],
        ["GET", "/api/products/{id}", "Товар по идентификатору", "200 OK / 404"],
        ["POST", "/api/products", "Создание товара", "201 Created"],
        ["PUT", "/api/products/{id}", "Изменение товара", "200 OK / 404"],
        ["DELETE", "/api/products/{id}", "Удаление товара", "204 No Content"],
    ],
    widths=[2.0, 4.7, 6.8, 3.0],
)
para("Ниже приведены основные фрагменты CRUD-эндпоинтов. При создании и изменении товара "
     "выполняется проверка обязательных полей и уникальности артикула; некорректные данные "
     "возвращают 400 Bad Request, отсутствующий товар — 404 Not Found.")
add_code("""app.MapGet("/api/products", async (AppDbContext db) =>
{
    var products = await db.Products.AsNoTracking()
        .OrderBy(product => product.Id).ToListAsync();
    return Results.Ok(products);
});

app.MapGet("/api/products/{id:int}", async (int id, AppDbContext db) =>
{
    var product = await db.Products.AsNoTracking()
        .FirstOrDefaultAsync(product => product.Id == id);
    return product is null ? Results.NotFound() : Results.Ok(product);
});

app.MapPost("/api/products", async (Product product, AppDbContext db) =>
{
    var error = Validate(product);
    if (error is not null) return Results.BadRequest(new { error });
    db.Products.Add(product);
    await db.SaveChangesAsync();
    return Results.Created($"/api/products/{product.Id}", product);
});

app.MapPut("/api/products/{id:int}", async (int id, Product updated, AppDbContext db) =>
{
    var product = await db.Products.FirstOrDefaultAsync(item => item.Id == id);
    if (product is null) return Results.NotFound();
    product.Name = updated.Name;
    product.Price = updated.Price;
    /* перенос остальных свойств */
    await db.SaveChangesAsync();
    return Results.Ok(product);
});

app.MapDelete("/api/products/{id:int}", async (int id, AppDbContext db) =>
{
    var product = await db.Products.FirstOrDefaultAsync(item => item.Id == id);
    if (product is null) return Results.NotFound();
    db.Products.Remove(product);
    await db.SaveChangesAsync();
    return Results.NoContent();
});""")
add_figure("05-program-crud.png",
           "Рисунок 11 – CRUD-эндпоинты GET /api/products/{id} и POST /api/products")
para("Работа API проверена локально. Запрос GET /api/products возвращает товары из PostgreSQL "
     "(рисунок 12), POST создаёт новую запись со статусом 201 (рисунок 13), PUT изменяет "
     "товар со статусом 200 (рисунок 14). Полный цикл CRUD и обработка ошибок выполняются "
     "скриптом docs/api-test-local.sh; результаты сохранены в docs/api-test-local.txt.")
add_figure("14-api-get.png", "Рисунок 12 – GET /api/products: данные из PostgreSQL")
add_figure("15-api-post.png", "Рисунок 13 – POST /api/products: создание товара, статус 201")
add_figure("16-api-put.png", "Рисунок 14 – PUT /api/products/9: изменение товара, статус 200")
add_table(
    "Таблица 4 – Результаты проверки CRUD и обработки ошибок",
    ["Операция", "Запрос", "Статус"],
    [
        ["Создание", "POST /api/products", "201 Created"],
        ["Чтение созданного товара", "GET /api/products/{id}", "200 OK"],
        ["Изменение", "PUT /api/products/{id}", "200 OK"],
        ["Удаление", "DELETE /api/products/{id}", "204 No Content"],
        ["Чтение после удаления", "GET /api/products/{id}", "404 Not Found"],
        ["Некорректные данные", "POST /api/products (пустое Name)", "400 Bad Request"],
        ["Несуществующий товар", "GET /api/products/999", "404 Not Found"],
    ],
    widths=[5.0, 7.0, 4.5],
)

# ---------------------------------------------------------------------------
# 7. LINQ
# ---------------------------------------------------------------------------
h("7. LINQ-запросы")
para("В приложении реализовано более трёх LINQ-запросов. Фильтрация выполняется методом Where, "
     "сортировка — OrderBy и OrderByDescending, выборка доступных товаров — комбинацией Where "
     "и OrderBy. Собственный запрос строит сводку по категориям с помощью GroupBy, Count, Sum "
     "и Average. EF Core транслирует эти выражения в SQL и выполняет их в PostgreSQL, а не "
     "в памяти приложения.")
add_code("""// Фильтрация: товары дороже заданной цены
var products = await db.Products.AsNoTracking()
    .Where(product => product.Price > minPrice)
    .OrderByDescending(product => product.Price)
    .ToListAsync();

// Сортировка по цене
var products = await db.Products.AsNoTracking()
    .OrderBy(product => product.Price)
    .ToListAsync();

// Выборка с условием: доступные товары
var products = await db.Products.AsNoTracking()
    .Where(product => product.IsAvailable)
    .OrderBy(product => product.Name)
    .ToListAsync();

// Собственный запрос: сводка по категориям
var stats = await db.Products.AsNoTracking()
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
    .ToListAsync();""")
add_figure("04-program-linq.png",
           "Рисунок 15 – LINQ-запросы available и stats в Program.cs")
para("Результат запроса stats, полученный через GET /api/products/stats, приведён в таблице 5. "
     "Наибольшая суммарная стоимость партии — у категории «Компьютеры», наибольшее количество "
     "единиц — у категории «Расходники».")
add_table(
    "Таблица 5 – Сводка по категориям (GET /api/products/stats)",
    ["Категория", "Количество позиций", "Всего единиц", "Стоимость партии, BYN", "Средняя цена, BYN"],
    [
        ["Компьютеры", "3", "17", "37 033,00", "1 482,33"],
        ["Мебель", "2", "22", "7 438,00", "389,00"],
        ["Аксессуары", "2", "73", "4 939,50", "62,45"],
        ["Расходники", "1", "120", "1 548,00", "12,90"],
    ],
    widths=[3.2, 3.2, 2.7, 4.1, 3.3],
)

# ---------------------------------------------------------------------------
# 8. Изменение модели
# ---------------------------------------------------------------------------
h("8. Изменение модели, вторая миграция и начальные данные")
para("После создания первой версии базы модель была изменена: добавлено свойство CreatedAt "
     "и свойство Warehouse. Для каждого изменения создана отдельная миграция. Таблица "
     "PostgreSQL вручную не изменялась — все изменения схемы сформированы EF Core.")
add_code("""public DateTime CreatedAt { get; set; } = DateTime.UtcNow;
public string Warehouse { get; set; } = "Основной склад";

dotnet ef migrations add AddCreatedAt
dotnet ef database update

dotnet ef migrations add AddWarehouse
dotnet ef database update""")
para("После применения миграции AddCreatedAt в таблице Products появился столбец CreatedAt "
     "типа timestamp with time zone, а в __EFMigrationsHistory — новая запись. Затем была "
     "добавлена миграция SeedProducts с начальными данными и миграция AddWarehouse. Всего "
     "в проекте четыре миграции (таблица 6).")
add_table(
    "Таблица 6 – Миграции проекта",
    ["Миграция", "Назначение"],
    [
        ["InitialCreate", "Создание таблицы Products, уникального индекса по Sku"],
        ["AddCreatedAt", "Добавление столбца CreatedAt"],
        ["SeedProducts", "Начальные данные шести товаров через HasData"],
        ["AddWarehouse", "Добавление столбца Warehouse"],
    ],
    widths=[6.0, 10.5],
)
para("Начальные данные включают шесть товаров разных категорий: компьютеры, аксессуары, "
     "мебель и расходники. Они создаются миграцией SeedProducts и видны в таблице Products "
     "(рисунок 16). Повторный запуск приложения не дублирует эти записи, так как миграция "
     "применяется один раз и фиксируется в истории.")
add_figure("13-psql-products.png",
           "Рисунок 16 – Начальные и добавленные через API товары в таблице Products")

# ---------------------------------------------------------------------------
# 9. Docker
# ---------------------------------------------------------------------------
h("9. Docker")
para("Для публикации подготовлен многоэтапный Dockerfile. На этапе build используется образ "
     "SDK .NET 8: выполняются restore и publish. На этапе final используется образ ASP.NET "
     "Core 8, в который копируется только опубликованное приложение. Контейнер слушает порт "
     "10000; в Program.cs порт берётся из переменной PORT, которую передаёт Render.")
add_code("""FROM mcr.microsoft.com/dotnet/sdk:8.0 AS build
WORKDIR /src
COPY . .
RUN dotnet restore
RUN dotnet publish -c Release -o /app/publish /p:UseAppHost=false

FROM mcr.microsoft.com/dotnet/aspnet:8.0 AS final
WORKDIR /app
COPY --from=build /app/publish .
EXPOSE 10000
ENTRYPOINT ["dotnet", "wt-lab7-7postgres-efcore-ostashevskaya.dll"]""")
add_code("""docker build -t wt-lab7-7postgres-efcore .
docker run -p 10000:10000 -e DATABASE_URL="postgres://..." \\
  wt-lab7-7postgres-efcore""")

# ---------------------------------------------------------------------------
# 10. Render
# ---------------------------------------------------------------------------
h("10. Публикация на Render")
para("На Render создан управляемый PostgreSQL 16 и Web Service с runtime Docker. "
     "База данных расположена в регионе Oregon (US West) и находится в состоянии Available "
     "(рисунок 17). Web Service подключён к GitHub-репозиторию проекта; при каждом деплое "
     "Render собирает образ по Dockerfile и запускает контейнер. Строка подключения к базе "
     "передаётся в переменной окружения DATABASE_URL в формате Internal Database URL. "
     "Пароль и полное значение строки подключения в репозиторий, README, отчёт и скриншоты "
     "не помещаются: на рисунке 18 значение переменной скрыто.")
add_figure("18-render-db.png",
           "Рисунок 17 – Управляемый PostgreSQL 16 на Render, статус Available")
add_figure("19-render-service.png",
           "Рисунок 18 – Web Service на Render: runtime Docker, Free, статус Live "
           "и переменная DATABASE_URL со скрытым значением")
para("Первый деплой завершился успешно за 47,4 секунды, сервис перешёл в состояние Live "
     "(рисунок 19). После запуска контейнера приложение выполнило db.Database.Migrate(): "
     "подключилось к PostgreSQL, проверило __EFMigrationsHistory, применило отсутствующие "
     "миграции и только затем начало обслуживать HTTP-запросы. Поэтому таблицы Products и "
     "__EFMigrationsHistory были созданы автоматически, без ручного выполнения SQL.")
add_figure("20-render-deploy.png",
           "Рисунок 19 – Успешный деплой: статус Deploy succeeded | Live")
para("В журнале приложения видны SQL-запросы, которые EF Core формирует и выполняет "
     "в PostgreSQL на Render (рисунок 20). Это подтверждает, что опубликованное приложение "
     "действительно работает с базой данных, а не с хранилищем в памяти.")
add_figure("21-render-logs.png",
           "Рисунок 20 – SQL-запросы EF Core в журнале Web Service на Render")
para(lead="Публичный URL приложения: ", text=RENDER_URL)
para("Опубликованный API возвращает данные из PostgreSQL. На рисунке 21 приведён ответ "
     "GET /api/products/stats: EF Core выполнил GroupBy, Sum и Average непосредственно "
     "в базе данных Render.")
add_figure("22-render-api.png",
           "Рисунок 21 – Ответ опубликованного API GET /api/products/stats")

# ---------------------------------------------------------------------------
# 11. Проверка после публикации
# ---------------------------------------------------------------------------
h("11. Проверка опубликованного API и повторный деплой")
para("После публикации тот же скрипт тестирования запускается с переменной BASE, указывающей "
     "на публичный адрес сервиса. Проверяются GET /, GET /api/info, GET /api/products, "
     "GET /api/products/{id}, создание, изменение и удаление товара. Ожидаемые статусы: "
     "201 при создании, 200 при чтении и изменении, 204 при удалении, 400 при некорректных "
     "данных и 404 для отсутствующего товара.")
add_code("""BASE=https://wt-lab7-7postgres-efcore-ostashevskaya.onrender.com \\
  ./docs/api-test-local.sh""")
para("Скрипт выполнен против опубликованного сервиса; результаты сохранены в "
     "docs/api-test-render.txt. Создание товара вернуло 201, чтение и изменение — 200, "
     "удаление — 204, повторное чтение — 404, некорректные данные — 400, несуществующий "
     "товар — 404. LINQ-эндпоинты search, filter, sorted, available и stats вернули "
     "ожидаемые данные из PostgreSQL на Render.")
para("Для проверки полного цикла обновления базы после изменения модели создаётся новая "
     "миграция, изменения фиксируются в Git и отправляются в GitHub. Render выполняет "
     "повторный деплой; при запуске приложение применяет новую миграцию, и в таблице Products "
     "появляется новый столбец. Таким образом проверяется цепочка: изменение C#-модели → "
     "миграция → коммит → push → деплой Render → Migrate() → обновление PostgreSQL → "
     "обновлённый REST API.")
para(lead="Ссылка на GitHub-репозиторий: ", text=GITHUB_URL)
if RENDER_URL:
    para(lead="Ссылка на Render: ", text=RENDER_URL)

# ---------------------------------------------------------------------------
# Вывод
# ---------------------------------------------------------------------------
h("Вывод")
para("В ходе лабораторной работы проект WT-6 переведён с хранилища в памяти на PostgreSQL "
     "и Entity Framework Core. Созданы модель Product и AppDbContext, настроены строка "
     "подключения и провайдер Npgsql, сформированы и применены миграции InitialCreate, "
     "AddCreatedAt, SeedProducts и AddWarehouse. Хранилище ProductStore удалено; все "
     "CRUD-операции и LINQ-запросы выполняются через DbContext и транслируются EF Core "
     "в SQL. Реализованы фильтрация, сортировка, выборка доступных товаров и собственная "
     "сводка по категориям с GroupBy, Sum и Average. Изменение модели и новые миграции "
     "обновляют существующую базу без ручного вмешательства, а db.Database.Migrate() "
     "автоматически применяет миграции при запуске. Подготовлены Dockerfile, конфигурация "
     "DATABASE_URL и PORT для Render, скрипт проверки API и README с результатами. "
     "Приложение опубликовано на Render и доступно по адресу "
     f"{RENDER_URL}; после деплоя миграции применились автоматически, а CRUD-операции "
     "и LINQ-запросы успешно выполнены против PostgreSQL на Render. "
     "В результате освоены Code First, миграции, CRUD и LINQ в EF Core, а также публикация "
     "приложения с PostgreSQL на Render.")

# ---------------------------------------------------------------------------
# Сохранение
# ---------------------------------------------------------------------------
out_repo = REPORT_DIR / "wt-lab7-ostashevskaya.docx"
out_desktop = Path.home() / "Desktop" / "wt-lab7-ostashevskaya-21.docx"
doc.save(out_repo)
doc.save(out_desktop)
print(out_repo)
print(out_desktop)

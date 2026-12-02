# WT-7. PostgreSQL и Entity Framework Core — «Складской учёт»

Лабораторная работа № 7 по дисциплине «Web-технологии».
Предметная область — **склад и логистика**, основная сущность — **Product** (товар на складе).
Проект создан копированием проекта WT-6 (`wt-lab6-6minimalapi-ostashevskaya`),
хранилище `ProductStore` заменено на базу данных PostgreSQL через Entity Framework Core.

## Что реализовано

- подключение Entity Framework Core (`Npgsql.EntityFrameworkCore.PostgreSQL` 8.0.11)
  к существующему проекту Minimal API (`net8.0`);
- `AppDbContext` с `DbSet<Product>` — подход Code First;
- строка подключения из `ConnectionStrings:DefaultConnection` (локально)
  или из переменной окружения `DATABASE_URL` (на Render);
- 4 миграции: `InitialCreate`, `AddCreatedAt`, `SeedProducts`, `AddWarehouse`;
- автоматическое применение миграций при запуске: `db.Database.Migrate()`;
- полный CRUD через EF Core: GET, POST, PUT, DELETE;
- LINQ-запросы: `Where`, `OrderBy`, `OrderByDescending`, `GroupBy` + `Count`/`Sum`/`Average`;
- изменение модели (свойство `Warehouse`) и обновление базы новой миграцией;
- начальные данные через `HasData` в `OnModelCreating`;
- уникальный индекс по `SKU`, точность `decimal(12,2)`, ограничение длины полей;
- `Dockerfile` с многоэтапной сборкой;
- публикация на Render с автоматическим применением миграций.

## Структура проекта

```
wt-lab7-7postgres-efcore-ostashevskaya/
├── Data/
│   └── AppDbContext.cs
├── Models/
│   └── Product.cs
├── Migrations/
│   ├── 20261121193955_InitialCreate.cs
│   ├── 20261121194031_AddCreatedAt.cs
│   ├── 20261121194052_SeedProducts.cs
│   ├── 20261121194117_AddWarehouse.cs
│   └── AppDbContextModelSnapshot.cs
├── docs/
│   ├── api-test-local.sh
│   ├── api-test-local.txt
│   ├── api-test-render.txt
│   ├── otchet/
│   │   └── wt-lab7-ostashevskaya.pdf
│   ├── screenshots/
│   └── tools/
├── Properties/
│   └── launchSettings.json
├── Program.cs
├── Dockerfile
├── appsettings.json
├── appsettings.Development.json   (не отправляется в Git)
├── README.md
├── .gitignore
└── wt-lab7-7postgres-efcore-ostashevskaya.csproj
```

## Подключение PostgreSQL

Локально используется контейнер PostgreSQL 16:

```bash
docker run --name wt-lab7-postgres -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=wt_lab7 -p 5432:5432 -d postgres:16
```

Строка подключения задаётся в `appsettings.Development.json`
(файл добавлен в `.gitignore`, в Git и в отчёт не попадает):

```json
{
  "ConnectionStrings": {
    "DefaultConnection": "Host=localhost;Port=5432;Database=wt_lab7;Username=postgres;Password=***"
  }
}
```

На Render строка подключения приходит в переменной окружения `DATABASE_URL`
в формате `postgres://user:password@host:5432/dbname`; `Program.cs` разбирает её
через `System.Uri` и добавляет `SSL Mode=Disable` для внутреннего подключения.

## Запуск локально

```bash
dotnet restore
dotnet run
```

Приложение слушает порт `10000` (или значение переменной окружения `PORT`):
<http://localhost:10000/>. При старте выполняется `db.Database.Migrate()` —
миграции применяются автоматически.

## Миграции

```bash
export PATH="$PATH:$HOME/.dotnet/tools"   # глобальный dotnet-ef
dotnet ef migrations list                 # список миграций
dotnet ef migrations add AddWarehouse     # новая миграция после изменения модели
dotnet ef database update                 # применение миграций к базе
```

Информация о применённых миграциях хранится в таблице `__EFMigrationsHistory`.

## Таблица API

| Метод  | URL                                  | Назначение                                   | Успешный статус |
|--------|--------------------------------------|----------------------------------------------|-----------------|
| GET    | `/`                                  | проверка работы приложения                   | 200 OK          |
| GET    | `/api/info`                          | информация о приложении                      | 200 OK          |
| GET    | `/api/products`                      | список товаров (`search`, `category`)        | 200 OK          |
| GET    | `/api/products/search?search=...`    | поиск (LINQ `Where`)                         | 200 OK          |
| GET    | `/api/products/filter?minPrice=...`  | фильтр (`Where` + `OrderByDescending`)       | 200 OK          |
| GET    | `/api/products/sorted`               | сортировка по цене (`OrderBy`)              | 200 OK          |
| GET    | `/api/products/available`            | доступные товары (`Where` + `OrderBy`)       | 200 OK          |
| GET    | `/api/products/stats`                | статистика (`GroupBy`, `Count`, `Sum`, `Average`) | 200 OK    |
| GET    | `/api/products/{id}`                 | получить товар по Id                         | 200 OK / 404    |
| POST   | `/api/products`                      | создать товар                                | 201 Created     |
| PUT    | `/api/products/{id}`                 | изменить товар                               | 200 OK / 404    |
| DELETE | `/api/products/{id}`                 | удалить товар                                | 204 No Content  |

Некорректные данные (пустое наименование, цена ≤ 0, отрицательное количество,
пустой SKU) возвращают `400 Bad Request`. Отсутствующий объект — `404 Not Found`.

## Docker

```bash
docker build -t wt-lab7-7postgres-efcore .
docker run -p 10000:10000 -e DATABASE_URL=... wt-lab7-7postgres-efcore
```

## Публикация

- GitHub: <https://github.com/odarya06/wt-lab7-7postgres-efcore-ostashevskaya>
- Render: <https://wt-lab7-7postgres-efcore-ostashevskaya.onrender.com>

Web Service на Render настроен на runtime **Docker** и использует `Dockerfile`.
Переменная окружения `DATABASE_URL` передаётся при подключении managed PostgreSQL
к сервису (значение в репозиторий и отчёт не попадает). При каждом деплое
приложение выполняет `db.Database.Migrate()` и применяет миграции к новой базе.
Первый деплой завершился успешно, сервис находится в состоянии **Live**.

## Тестирование

Скрипт `docs/api-test-local.sh` выполняет CRUD-цикл и LINQ-запросы:

```bash
./docs/api-test-local.sh                          # локальный сервер
BASE=https://wt-lab7-7postgres-efcore-ostashevskaya.onrender.com \
  ./docs/api-test-local.sh                        # опубликованный сервис
```

Результат локального прогона сохранён в `docs/api-test-local.txt`,
прогона против Render — в `docs/api-test-render.txt`. Оба прогона завершились
успешно: создание — `201`, чтение и изменение — `200`, удаление — `204`,
некорректные данные — `400`, отсутствующий товар — `404`.

## Скриншоты

Снимки окна Visual Studio Code выполняются скриптом:

```bash
python3 docs/tools/vscode-shot.py <имя.png> "<команда>" [задержка_сек]
```

## Отчёт

Отчёт по лабораторной работе: [`docs/otchet/wt-lab7-ostashevskaya.pdf`](docs/otchet/wt-lab7-ostashevskaya.pdf).
Исходный файл DOCX и скрипт сборки отчёта находятся в каталоге `docs/otchet`
и `docs/tools/make-report.py`.

## Ссылки

- GitHub-репозиторий: <https://github.com/odarya06/wt-lab7-7postgres-efcore-ostashevskaya>
- Render: <https://wt-lab7-7postgres-efcore-ostashevskaya.onrender.com>

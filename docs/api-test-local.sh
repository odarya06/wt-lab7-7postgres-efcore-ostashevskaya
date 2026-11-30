#!/bin/bash
# Проверка CRUD и LINQ-запросов через REST API.
# По умолчанию используется локальный адрес, для Render задайте BASE:
#   BASE=https://<service>.onrender.com ./docs/api-test-local.sh
BASE=${BASE:-http://localhost:10000}
line() { printf '%s\n' "------------------------------------------------------------"; }

# Читает JSON со стандартного ввода и печатает выбранное поле.
json_field() {
  python3 -c '
import json, sys
data = json.load(sys.stdin)
value = data
for key in sys.argv[1].split("."):
    value = value[key]
print(value)
' "$1"
}

# Печатает список товаров в компактном виде.
print_products() {
  python3 -c '
import json, sys
data = json.load(sys.stdin)
for product in data:
    print("%s. %s — %s BYN, склад: %s" % (
        product["id"], product["name"], product["price"], product["warehouse"]))
'
}

line; echo "1) GET /api/products — список товаров из PostgreSQL"; line
curl -s "$BASE/api/products" | python3 -c '
import json, sys
data = json.load(sys.stdin)
print("Получено товаров:", len(data))
for product in data:
    print("%s. %s — %s BYN, склад: %s" % (
        product["id"], product["name"], product["price"], product["warehouse"]))
'

# Уникальный артикул, чтобы повторный запуск скрипта не упирался в уникальный индекс.
SKU="SKU-$(date +%s)$RANDOM"

line; echo "2) POST /api/products — создание товара ($SKU)"; line
CREATE_RESPONSE=$(curl -s -w $'\n%{http_code}' -X POST "$BASE/api/products" \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Клавиатура Logitech K120\",\"sku\":\"$SKU\",\"category\":\"Аксессуары\",\"supplier\":\"ООО «ТехноСнаб»\",\"quantity\":25,\"price\":45.90,\"description\":\"Проводная клавиатура для офиса\",\"warehouse\":\"Основной склад\",\"isAvailable\":true,\"receivedAt\":\"2026-11-18T00:00:00Z\"}")
CREATE_BODY=$(printf '%s\n' "$CREATE_RESPONSE" | sed '$d')
CREATE_STATUS=$(printf '%s\n' "$CREATE_RESPONSE" | tail -n 1)
printf 'Статус: %s\n' "$CREATE_STATUS"
printf '%s\n' "$CREATE_BODY" | python3 -m json.tool --no-ensure-ascii
PRODUCT_ID=$(printf '%s\n' "$CREATE_BODY" | json_field id)
echo "Создан товар с Id = $PRODUCT_ID"

line; echo "3) GET /api/products/$PRODUCT_ID — чтение созданного товара"; line
curl -s -w "\nСтатус: %{http_code}\n" "$BASE/api/products/$PRODUCT_ID"

line; echo "4) PUT /api/products/$PRODUCT_ID — изменение товара"; line
curl -s -w "\nСтатус: %{http_code}\n" -X PUT "$BASE/api/products/$PRODUCT_ID" \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Клавиатура Logitech K120 (обновлено)\",\"sku\":\"$SKU\",\"category\":\"Аксессуары\",\"supplier\":\"ООО «ТехноСнаб»\",\"quantity\":30,\"price\":49.90,\"description\":\"Проводная клавиатура, обновлённая цена\",\"warehouse\":\"Склад №2\",\"isAvailable\":true,\"receivedAt\":\"2026-11-18T00:00:00Z\"}"

line; echo "5) DELETE /api/products/$PRODUCT_ID — удаление товара"; line
curl -s -o /dev/null -w "Статус: %{http_code}\n" -X DELETE "$BASE/api/products/$PRODUCT_ID"

line; echo "6) GET /api/products/$PRODUCT_ID — товар удалён"; line
curl -s -o /dev/null -w "Статус: %{http_code}\n" "$BASE/api/products/$PRODUCT_ID"

line; echo "7) GET /api/products/search?search=ноут — LINQ-поиск"; line
curl -s -G --data-urlencode "search=ноут" "$BASE/api/products/search" | python3 -c '
import json, sys
for product in json.load(sys.stdin):
    print("%s. %s" % (product["id"], product["name"]))
'

line; echo "8) GET /api/products/filter?minPrice=100 — LINQ Where + OrderByDescending"; line
curl -s "$BASE/api/products/filter?minPrice=100" | python3 -c '
import json, sys
for product in json.load(sys.stdin):
    print("%s — %s BYN" % (product["name"], product["price"]))
'

line; echo "9) GET /api/products/sorted — LINQ-сортировка по цене"; line
curl -s "$BASE/api/products/sorted" | python3 -c '
import json, sys
for product in json.load(sys.stdin):
    print("%8s — %s" % (product["price"], product["name"]))
'

line; echo "10) GET /api/products/available — доступные товары"; line
curl -s "$BASE/api/products/available" | python3 -c '
import json, sys
for product in json.load(sys.stdin):
    print(product["name"])
'

line; echo "11) GET /api/products/stats — собственный LINQ-запрос GroupBy"; line
curl -s "$BASE/api/products/stats" | python3 -m json.tool --no-ensure-ascii

line; echo "12) POST /api/products — некорректные данные"; line
curl -s -w "\nСтатус: %{http_code}\n" -X POST "$BASE/api/products" \
  -H "Content-Type: application/json" \
  -d '{"name":"","sku":"SKU-9999","category":"Тест","supplier":"Тест","quantity":1,"price":10}'

line; echo "13) GET /api/products/999 — несуществующий товар"; line
curl -s -o /dev/null -w "Статус: %{http_code}\n" "$BASE/api/products/999"

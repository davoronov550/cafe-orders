# Café Orders — система управления заказами в кафе

Веб-приложение на Django для управления заказами в кафе: добавление, удаление,
поиск, редактирование, отображение заказов, смена статуса и расчёт выручки за
смену. Доступны два интерфейса поверх общей бизнес-логики — **веб (Django-шаблоны)**
и **REST API (DRF)**.

Проект построен по **гексагональной архитектуре** (ports & adapters): доменная
логика заказов не зависит от Django. ORM, веб и API — это сменные адаптеры на краях.

---

## Содержание

- [Возможности](#возможности)
- [Стек](#стек)
- [Архитектура](#архитектура)
- [Структура проекта](#структура-проекта)
- [Установка и запуск](#установка-и-запуск)
- [Конфигурация (переменные окружения)](#конфигурация-переменные-окружения)
- [Веб-интерфейс](#веб-интерфейс)
- [REST API](#rest-api)
- [Тестирование](#тестирование)
- [Проектные решения](#проектные-решения)

---

## Возможности

- ➕ **Создание заказа** — номер стола + список блюд с ценами; ID, сумма и статус
  «в ожидании» проставляются автоматически
- 🗑️ **Удаление заказа** по ID (с подтверждением; несуществующий ID обрабатывается)
- 🔎 **Поиск** по номеру стола или статусу через поисковую строку
- 📋 **Список всех заказов** — таблица (ID, стол, блюда, сумма, статус)
- 🔁 **Смена статуса** — «в ожидании» → «готово» → «оплачено» (с правилами переходов)
- 💰 **Выручка за смену** — сумма по заказам со статусом «оплачено»
- ✏️ **Редактирование заказа** — добавление/удаление блюд с пересчётом суммы
- 🧩 **Фильтрация** списка по статусу
- 🔌 **REST API** для всех операций

## Стек

- **Python 3.8+** (разрабатывается на 3.14)
- **Django 5.x** (удовлетворяет требованию «Django 4+»; совместимо с Python 3.14)
- **Django REST Framework** — REST API
- **SQLite** (по умолчанию) / **PostgreSQL** (через переменные окружения)
- **pytest**, **pytest-django**, **pytest-cov** — тесты и покрытие
- **python-dotenv** — загрузка `.env`

## Архитектура

Направление зависимостей — всегда внутрь. Домен не знает ни про Django, ни про БД:

```
┌─────────────────────────────────────────────────────────────┐
│  Inbound adapters                                            │
│  ┌───────────────┐   ┌───────────────┐                      │
│  │ Web (шаблоны) │   │  REST API DRF │   ← транспорт        │
│  └───────┬───────┘   └───────┬───────┘                      │
│          └───────────┬───────┘                              │
│                      ▼                                       │
│              ┌───────────────┐                              │
│              │   Use cases    │   ← сценарии приложения      │
│              └───────┬───────┘                              │
│                      ▼                                       │
│         ┌────────────────────────┐                          │
│         │ OrderRepositoryPort (ABC)│  ← порт (контракт)      │
│         └────────────┬───────────┘                          │
│         ┌────────────┴───────────┐                          │
│         ▼                        ▼                          │
│  ┌─────────────┐        ┌─────────────────┐                 │
│  │  In-memory  │        │  Django ORM     │  ← outbound     │
│  │  repository │        │  repository     │    adapters     │
│  └─────────────┘        └────────┬────────┘                 │
│                                  ▼                          │
│                          SQLite / PostgreSQL                │
│                                                             │
│   Domain: Order, OrderItem, OrderStatus  ← чистый Python    │
└─────────────────────────────────────────────────────────────┘
```

Оба репозитория взаимозаменяемы за портом, поэтому use cases тестируются без БД
(с in-memory адаптером), а оба inbound-адаптера используют одни и те же сценарии.

## Структура проекта

```
cafe-orders/
├── config/                     # проект Django
│   ├── settings.py             # SQLite↔PostgreSQL через env, продакшн-хардненинг
│   ├── urls.py                 # /  → web,  /api/ → REST,  /admin/
│   └── wsgi.py
├── orders/
│   ├── domain/                 # ЧИСТЫЙ Python (без Django)
│   │   ├── entities.py         # Order, OrderItem (иммутабельные dataclasses)
│   │   ├── value_objects.py    # OrderStatus + правила переходов
│   │   └── exceptions.py       # доменные исключения
│   ├── application/
│   │   ├── dto.py              # DTO ввода/вывода
│   │   ├── ports/repositories.py   # OrderRepositoryPort (ABC)
│   │   └── use_cases/          # create, delete, change_status, edit_items,
│   │                           #   get, list, shift_revenue
│   ├── adapters/
│   │   ├── inbound/
│   │   │   ├── web/            # views, forms, urls (Django-шаблоны)
│   │   │   └── api/            # serializers, views, urls, exception_handler (DRF)
│   │   └── outbound/
│   │       ├── orm.py          # OrderModel, OrderItemModel
│   │       ├── mappers.py      # ORM ↔ домен
│   │       ├── django_repository.py
│   │       └── memory_repository.py
│   ├── composition.py          # composition root (фабрики use cases)
│   ├── models.py               # реэкспорт ORM-моделей для Django
│   ├── admin.py
│   └── tests/                  # domain / application / adapters
├── templates/                  # base + orders/{list,form,confirm_delete,revenue}
├── static/css/style.css
├── requirements.txt
├── pytest.ini · .coveragerc · .env.example · .gitignore
└── README.md
```

## Установка и запуск

```bash
# 1. Клонировать
git clone https://github.com/davoronov550/cafe-orders.git
cd cafe-orders

# 2. Виртуальное окружение
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

# 3. Зависимости
pip install -r requirements.txt

# 4. (опционально) настроить окружение
cp .env.example .env        # по умолчанию работает и без этого — SQLite

# 5. Миграции
python manage.py migrate

# 6. (опционально) админка
python manage.py createsuperuser

# 7. Запуск
python manage.py runserver
```

Приложение: <http://127.0.0.1:8000/> · Админка: <http://127.0.0.1:8000/admin/> ·
API: <http://127.0.0.1:8000/api/orders/>

## Конфигурация (переменные окружения)

Все переменные необязательны — без них используется SQLite и dev-настройки.
См. `.env.example`.

| Переменная | По умолчанию | Назначение |
|------------|--------------|------------|
| `DJANGO_SECRET_KEY` | insecure dev-ключ | секретный ключ (обязателен в продакшене) |
| `DJANGO_DEBUG` | `1` | режим отладки; `0` включает продакшн-хардненинг |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1` | разрешённые хосты |
| `DB_ENGINE` | `sqlite` | `sqlite` или `postgres` |
| `DB_NAME/USER/PASSWORD/HOST/PORT` | — | параметры PostgreSQL |

**Переключение на PostgreSQL:**

```env
DB_ENGINE=postgres
DB_NAME=cafe_orders
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
```

(нужен драйвер `psycopg`, уже в `requirements.txt`), затем `python manage.py migrate`.

## Веб-интерфейс

| URL | Страница |
|-----|----------|
| `/` | список заказов + поиск + фильтр по статусу |
| `/orders/new/` | создание заказа (стол + блюда) |
| `/orders/<id>/edit/` | редактирование блюд |
| `/orders/<id>/delete/` | подтверждение удаления |
| `/orders/<id>/status/` | смена статуса (POST из строки списка) |
| `/revenue/` | выручка за смену |

## REST API

Базовый префикс: `/api`. Формат — JSON. Статусы: `pending`, `ready`, `paid`.

### Список заказов

```
GET /api/orders/
GET /api/orders/?status=paid
GET /api/orders/?table_number=5
GET /api/orders/?search=ожид        # по столу (цифры) или статусу (текст)
```

### Создать заказ

```bash
curl -X POST http://127.0.0.1:8000/api/orders/ \
  -H "Content-Type: application/json" \
  -d '{"table_number": 5, "items": [
        {"name": "Капучино", "price": "180.00"},
        {"name": "Круассан", "price": "120.50"}
      ]}'
```

```json
{
  "id": 1, "table_number": 5,
  "items": [{"name": "Капучино", "price": "180.00"},
            {"name": "Круассан", "price": "120.50"}],
  "total_price": "300.50",
  "status": "pending", "status_display": "в ожидании",
  "created_at": "2026-08-06T12:00:00Z"
}
```

### Прочие операции

| Метод и путь | Действие | Тело / ответ |
|--------------|----------|--------------|
| `GET /api/orders/<id>/` | получить заказ | → объект заказа |
| `PATCH /api/orders/<id>/` | заменить блюда | `{"items": [...]}` |
| `DELETE /api/orders/<id>/` | удалить | → `204 No Content` |
| `POST /api/orders/<id>/status/` | сменить статус | `{"status": "ready"}` |
| `GET /api/orders/revenue/` | выручка | → `{"total": "...", "orders_count": N}` |

**Коды ошибок:** `400` — некорректные данные или недопустимый переход статуса;
`404` — заказ не найден.

```bash
# сменить статус
curl -X POST http://127.0.0.1:8000/api/orders/1/status/ \
  -H "Content-Type: application/json" -d '{"status": "paid"}'

# выручка
curl http://127.0.0.1:8000/api/orders/revenue/
```

## Тестирование

```bash
pytest                 # весь набор с покрытием (порог 80%)
pytest --no-cov -q     # быстрый прогон без покрытия
```

Тесты организованы по границам гексагона:

- **domain** — чистые юнит-тесты сущностей и правил (без БД)
- **application** — use cases с in-memory репозиторием (без БД)
- **adapters** — интеграционные тесты Django ORM, веб-вьюх и REST API (реальная БД)

Порог покрытия — **80%** (`--cov-fail-under=80` в `pytest.ini`); фактически ~99%.

## Проектные решения

- **Гексагональная архитектура** — домен и use cases не импортируют Django;
  вся привязка к фреймворку живёт в адаптерах, а сборка — в `composition.py`.
- **Иммутабельный домен** — `Order`/`OrderItem` это frozen-dataclasses; операции
  (`add_item`, `change_status`, …) возвращают новый экземпляр, а не мутируют.
- **Правила переходов статусов** — `в ожидании → готово/оплачено`,
  `готово → оплачено`, `оплачено` — терминальный; недопустимый переход → ошибка.
- **`total_price`** вычисляется в домене и хранится денормализованно в БД
  (пересчитывается при каждой записи) — дешёвые запросы выручки.
- **Единая бизнес-логика** — веб и API работают поверх одних и тех же use cases,
  без дублирования.
- **Деньги** — `Decimal` на всех уровнях (без ошибок float).
```

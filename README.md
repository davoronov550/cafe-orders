# Café Orders

Веб-приложение на Django для управления заказами в кафе: добавление, удаление,
поиск, редактирование и отображение заказов, смена статуса и расчёт выручки за
смену. Есть веб-интерфейс (Django-шаблоны) и REST API (DRF).

Проект построен по **гексагональной архитектуре** (ports & adapters): доменная
логика заказов не зависит от Django, а ORM / веб / API — это адаптеры на краях.

> 🚧 Проект в разработке. Полная инструкция по установке, запуску и описанию API
> будет здесь по завершении. Текущий статус: **Фаза 1 — каркас проекта**.

## Стек

- Python 3.8+ (разрабатывается на 3.14)
- Django 5.x (совместимо с требованием «Django 4+»)
- Django REST Framework, django-filter
- SQLite (по умолчанию) / PostgreSQL (через переменные окружения)
- pytest, pytest-django, pytest-cov

## Быстрый старт (dev)

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate

pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## Тесты

```bash
pytest
```

## Структура

```
config/            настройки, корневой urls, wsgi
orders/
├── domain/        чистая доменная модель (без Django)
├── application/   порты и use cases
├── adapters/
│   ├── inbound/   web (шаблоны) и api (DRF)
│   └── outbound/  Django ORM репозиторий
└── tests/         domain / application / adapters
templates/         HTML-шаблоны
static/            CSS
```

# ИС учета МТЦ «Склад бытовой химии» (WMS)

Учебный проект по дисциплине «Технологии программирования».
Система учета материально-технических ценностей: поступление, хранение
и списание бытовой химии и расходных материалов.

**Вариант:** 13 — Склад бытовой химии  
**Выполнил:** Мельников Н.Ш., группа 4ИСТ-2

---

## Возможности

- Учет номенклатуры МТЦ (моющие средства, кислоты, растворители, расходники)
- Учет складских ячеек с контролем свободного объема (м³)
- Приемка товара с автоматическим обновлением остатков
- Регистрация пользователей и JWT-аутентификация
- Ролевая модель: **Admin**, **Worker**, **Analyst**
- REST API на FastAPI с документацией Swagger UI
- Асинхронная работа с PostgreSQL через SQLAlchemy 2.0 + asyncpg
- Управление схемой БД через миграции Alembic
- Unit-тесты бизнес-логики (pytest)

## Архитектура

Проект построен по принципам **Чистой архитектуры (Clean Architecture)**:

```
src/
├── domain/         # Сущности, доменные ошибки, интерфейсы репозиториев (чистый Python)
├── services/       # Use Cases: проверка вместимости, приемка товара
├── adapters/
│   ├── memory_repo.py     # In-memory репозитории для тестов
│   └── postgres/          # SQLAlchemy 2.0 (async) + asyncpg
└── api/            # FastAPI: роутеры, Pydantic-схемы, JWT, RBAC
```

**Ключевое правило:** слой `domain` и `services` **не импортирует** SQLAlchemy, FastAPI, psycopg2 — только чистый Python.

### Слои

| Слой | Назначение | Зависимости |
|---|---|---|
| Domain | Бизнес-сущности (`Item`, `Cell`, `Stock`, `Order`), доменные исключения, абстрактные репозитории | Нет |
| Services | Use Cases (`CheckCellCapacityService`, `ReceiveItemService`) | Только `domain` |
| Adapters | Реализации репозиториев: in-memory (тесты), PostgreSQL (prod) | SQLAlchemy, asyncpg |
| API | HTTP-эндпоинты, схемы запросов/ответов, аутентификация | FastAPI, JWT |

## Стек технологий

- Python 3.9+
- FastAPI + Uvicorn
- SQLAlchemy 2.0 (async) + asyncpg
- PostgreSQL 15+
- Alembic (миграции БД)
- python-jose (JWT), passlib + bcrypt (хеширование паролей)
- pydantic-settings (конфигурация через `.env`)
- pytest + pytest-asyncio (unit-тесты)

## Установка

### 1. Системные зависимости (ALT Linux)

```bash
sudo apt-get update
sudo apt-get install postgresql16-server postgresql16-devel libpq-devel -y
sudo systemctl enable --now postgresql
```

### 2. Клонирование и виртуальное окружение

```bash
git clone <url-репозитория> mtz_accounting_melnikov
cd mtz_accounting_melnikov

python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Настройка PostgreSQL

```bash
sudo -u postgres psql
```

```sql
CREATE DATABASE mtz_db_melnikov;
CREATE USER mtz_user WITH PASSWORD 'mtz_password';
GRANT ALL PRIVILEGES ON DATABASE mtz_db_melnikov TO mtz_user;
\c mtz_db_melnikov
GRANT ALL ON SCHEMA public TO mtz_user;
ALTER SCHEMA public OWNER TO mtz_user;
\q
```

### 4. Конфигурация `.env`

Скопируйте `.env.example` в `.env` и заполните реальные значения:

```bash
cp .env.example .env
```

```env
DATABASE_URL=postgresql+asyncpg://mtz_user:mtz_password@localhost:5432/mtz_db_melnikov
JWT_SECRET_KEY=<сгенерируйте случайный ключ>
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
ADMIN_USERNAME=admin
ADMIN_PASSWORD=admin123
```

Сгенерировать `JWT_SECRET_KEY`:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

⚠️ Файл `.env` **не коммитится** в Git — добавлен в `.gitignore`.

### 5. Применение миграций

```bash
alembic upgrade head
```

Должны создаться таблицы: `users`, `locations`, `items`, `batches`, `item_balances`, `orders`, `order_items`.

При первом запуске API автоматически создастся администратор из `.env` (`ADMIN_USERNAME` / `ADMIN_PASSWORD`).

## Запуск

```bash
uvicorn src.api.main:app --reload
```

Сервис будет доступен по адресу **http://127.0.0.1:8000**.

- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc

## Запуск тестов

```bash
pytest -v
```

Ожидается 3 теста (бизнес-логика сервисов) в статусе PASSED.  
Тесты используют in-memory репозитории и не требуют PostgreSQL.

## REST API

Базовый префикс: `/api/v1`

### Аутентификация

| Метод | Эндпоинт | Описание | Роли |
|---|---|---|---|
| POST | `/auth/login` | Вход, получение JWT-токена | все |
| POST | `/auth/register` | Регистрация пользователя | Admin |
| GET | `/auth/me` | Текущий пользователь | все |

### Номенклатура МТЦ (`items`)

| Метод | Эндпоинт | Описание | Роли |
|---|---|---|---|
| GET | `/items` | Список номенклатуры | Admin, Worker, Analyst |
| GET | `/items/{id}` | Позиция по ID | Admin, Worker, Analyst |
| POST | `/items` | Создание позиции | Admin |
| PUT | `/items/{id}` | Обновление позиции | Admin |
| DELETE | `/items/{id}` | Удаление (если нет связанных данных) | Admin |

### Складские ячейки (`cells`)

| Метод | Эндпоинт | Описание | Роли |
|---|---|---|---|
| GET | `/cells` | Список ячеек | Admin, Worker, Analyst |
| GET | `/cells/{id}` | Ячейка по ID | Admin, Worker, Analyst |
| POST | `/cells` | Создание ячейки | Admin |
| PUT | `/cells/{id}` | Обновление | Admin |
| DELETE | `/cells/{id}` | Удаление (если остаток = 0) | Admin |

### Складские операции (`stock`)

| Метод | Эндпоинт | Описание | Роли |
|---|---|---|---|
| GET | `/stock` | Все остатки | Admin, Worker, Analyst |
| GET | `/stock/{item_id}` | Остатки по номенклатуре | Admin, Worker, Analyst |
| POST | `/stock/reception` | Приёмка товара | Admin, Worker |

## Роли и права доступа

| Операция | Admin | Worker | Analyst |
|---|:---:|:---:|:---:|
| Просмотр номенклатуры, ячеек, остатков | ✅ | ✅ | ✅ |
| Создание / изменение / удаление номенклатуры | ✅ | ❌ | ❌ |
| Создание / изменение / удаление ячеек | ✅ | ❌ | ❌ |
| Приёмка товара | ✅ | ✅ | ❌ |
| Регистрация пользователей | ✅ | ❌ | ❌ |

**Авторизация** — через заголовок `Authorization: Bearer <access_token>`.  
В Swagger UI: кнопка **Authorize** → вставить токен (без префикса `Bearer`).

## Формат ошибок

| Код | Когда |
|---|---|
| 400 | Доменная ошибка |
| 401 | Нет токена / невалидный токен / неверные учётные данные |
| 403 | Роль не имеет прав |
| 404 | Ресурс не найден |
| 409 | Конфликт (дубликат кода, превышение вместимости, нельзя удалить используемый ресурс) |
| 422 | Ошибка валидации Pydantic (например, пароль < 6 символов) |
| 500 | Внутренняя ошибка сервера |

## Структура проекта

```
mtz_accounting_melnikov/
├── alembic/                    # Миграции БД
│   ├── versions/
│   ├── env.py
│   └── script.py.mako
├── docs/                       # C4-диаграммы, ER-диаграмма (PlantUML)
│   ├── c4_1_context.puml
│   ├── c4_2_container.puml
│   ├── c4_3_component.puml
│   └── erd_mtz.puml
├── src/
│   ├── config.py               # Загрузка настроек из .env
│   ├── domain/
│   │   ├── entities.py
│   │   ├── exceptions.py
│   │   └── interfaces.py
│   ├── services/
│   │   ├── capacity.py
│   │   └── reception.py
│   ├── adapters/
│   │   ├── memory_repo.py
│   │   └── postgres/
│   │       ├── database.py
│   │       ├── models.py
│   │       └── repositories.py
│   └── api/
│       ├── main.py
│       ├── schemas.py
│       ├── security.py
│       ├── dependencies.py
│       └── routers/
│           ├── auth.py
│           ├── items.py
│           ├── cells.py
│           └── stock.py
├── tests/
│   └── test_services.py
├── alembic.ini
├── pytest.ini
├── requirements.txt
├── .env.example
├── .gitignore
├── REQUIREMENTS.md             # Требования (ЛР1)
└── README.md
```

## Лабораторные работы

| ЛР | Тема | Что сделано |
|---|---|---|
| ЛР1 | Инженерия требований, C4-диаграммы, БД в 3NF | REQUIREMENTS.md, диаграммы PlantUML, ER-диаграмма, Alembic-миграция |
| ЛР3 | Clean Architecture (Domain + Services) | `src/domain/`, `src/services/`, in-memory репозитории, unit-тесты |
| ЛР4 | FastAPI + async SQLAlchemy + JWT + RBAC | REST API, JWT, роли Admin/Worker/Analyst, PostgreSQL-адаптеры |

## Пример запроса

```bash
# 1. Вход
curl -X POST http://127.0.0.1:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'

# 2. Создание номенклатуры (с токеном)
curl -X POST http://127.0.0.1:8000/api/v1/items \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"code":"CHEM-001","title":"Средство для мытья полов","unit":"л","volume_per_unit":0.5}'

# 3. Создание ячейки
curl -X POST http://127.0.0.1:8000/api/v1/cells \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"code":"A-1","max_capacity_volume":100}'

# 4. Приёмка товара
curl -X POST http://127.0.0.1:8000/api/v1/stock/reception \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"cell_id":1,"item_id":1,"quantity":10,"price":250}'

# 5. Просмотр остатков
curl http://127.0.0.1:8000/api/v1/stock \
  -H "Authorization: Bearer <token>"
```

## Лицензия

Учебный проект. Свободное использование в образовательных целях.
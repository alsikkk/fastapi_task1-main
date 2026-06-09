# Решение задания FastAPI (Task 1)

Проект реализован на основе шаблона `fastapi_task1-main` с сохранением исходной структуры каталогов.

## Структура проекта

```
fastapi_task1-main/
├── alembic/                    # Миграции Alembic
│   ├── env.py
│   └── versions/
│       └── 001_initial_schema.py
├── alembic.ini
├── data/                       # SQLite базы данных
│   └── app.db                  # создаётся после alembic upgrade
├── docker-compose.yaml
├── Dockerfile
├── main.py                     # Точка входа uvicorn
├── requirements.txt
├── .env                        # Переменные окружения
└── src/
    ├── app.py                  # FastAPI приложение
    ├── api/
    │   ├── depends.py          # DI для use-case
    │   ├── middleware/
    │   │   └── user_action_logger.py  # Логирование действий
    │   └── routers/            # REST API (GET/POST/PUT/DELETE)
    ├── core/
    │   ├── config.py           # Pydantic Settings
    │   ├── exceptions/         # domain / database / auth
    │   └── utils/
    ├── domain/use_cases/       # Бизнес-логика
    ├── infrastructure/
    │   ├── database.py         # SQLAlchemy + SQLite
    │   ├── models/             # ORM-модели (из Django до 6 спринта)
    │   └── repositories/       # Работа с БД
    ├── resources/              # auth helpers
    ├── schemas/                # Pydantic-схемы + валидаторы
    └── services/               # JWT auth service
```

## 1. Модели и REST API

ORM-модели перенесены из Django-приложения (спринты 1–6):

| Модель    | Таблица      | Описание                          |
|-----------|--------------|-----------------------------------|
| User      | users        | Пользователь (username, password) |
| Location  | locations    | Локация поста                     |
| Category  | categories   | Категория (title, slug)           |
| Post      | posts        | Пост с FK на user/location/category |
| Comment   | comments     | Комментарий к посту               |

### Эндпоинты

| Метод  | URL                          | Auth | Описание              |
|--------|------------------------------|------|-----------------------|
| GET    | /users                       | —    | Список пользователей  |
| GET    | /users/me                    | JWT  | Текущий пользователь  |
| GET    | /users/{id}                  | JWT  | Пользователь по id    |
| POST   | /users                       | —    | Регистрация           |
| PUT    | /users/{username}            | JWT  | Обновление профиля    |
| DELETE | /users/{username}          | JWT  | Удаление аккаунта     |
| POST   | /auth/token                  | —    | Получение JWT         |
| GET    | /posts, /posts/{id}          | —    | Посты                 |
| POST   | /posts                       | JWT  | Создание поста        |
| PUT    | /posts/{id}                  | JWT  | Обновление поста      |
| DELETE | /posts/{id}                  | JWT  | Удаление поста        |
| GET    | /locations, /categories, /comments | — | CRUD-сущности |
| POST/DELETE | /locations, /categories, /comments | JWT | Запись/удаление |

> Префикс API: `/api/v1` (настраивается через `ROOT_PATH`).

## 2. SQLite база данных

- **Новая БД**: `data/app.db` — создаётся Alembic-миграцией.
- **Django БД**: скопируйте `db.sqlite3` из Django-проекта в `data/db.sqlite3` и укажите путь в `.env`:

```env
SQLITE_DATABASE_PATH=data/db.sqlite3
```

> Если схема Django отличается (таблицы `auth_user`, `blog_post` и т.д.), используйте `data/app.db` с миграцией — модели SQLAlchemy соответствуют шаблону задания.

## 3. Alembic

```bash
# Создать пустую БД и применить миграции
alembic upgrade head
```

Миграция `001_initial_schema.py` создаёт все таблицы автоматически.

## 4. Обработка ошибок по слоям

| Слой             | Файлы                                      | Поведение |
|------------------|--------------------------------------------|-----------|
| infrastructure   | `repositories/*.py`, `db_error.py`         | Ловит `IntegrityError`, бросает `UserNotFound`, `PostNotFound` и др. |
| domain           | `domain/use_cases/*.py`, `domain_exceptions.py` | Обогащает ошибки контекстом (id, username, slug) |
| api              | `api/routers/*.py`                         | Преобразует domain-исключения в `HTTPException` с корректным status code |
| schemas          | `schemas/*.py`                             | Pydantic `@field_validator` / `@model_validator` |

## 5. JWT-аутентификация

1. `POST /api/v1/auth/token` — логин/пароль → JWT.
2. Заголовок `Authorization: Bearer <token>` для защищённых роутов.
3. Пароли хешируются через `passlib[bcrypt]`.
4. Секрет и TTL задаются в `.env` (`SECRET_KEY_AUTH`, `ACCESS_TOKEN_EXPIRE_MINUTES`).

## 6. Docker

```bash
docker compose up --build
```

- Автоматически выполняется `alembic upgrade head`.
- БД монтируется в `./data`.
- Порт: `8000`.

## Быстрый старт (локально)

```bash
cd fastapi_task1-main
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
alembic upgrade head
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Swagger UI: http://localhost:8000/docs

### Пример работы с API

```bash
# Регистрация
curl -X POST http://localhost:8000/api/v1/users \
  -H "Content-Type: application/json" \
  -d '{"username":"AdminUser","password":"SecretPass1"}'

# Получение токена
curl -X POST http://localhost:8000/api/v1/auth/token \
  -d "username=AdminUser&password=SecretPass1"

# Создание поста (с токеном)
curl -X POST http://localhost:8000/api/v1/posts \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"title":"Hello","text":"My first post text here"}'
```

## Логирование

Middleware `UserActionLoggingMiddleware` пишет в лог каждый HTTP-запрос: метод, путь, статус, пользователь, IP.

## Переменные окружения (.env)

| Переменная                  | Описание                    |
|-----------------------------|-----------------------------|
| SECRET_KEY_AUTH             | Секрет для JWT              |
| SQLITE_DATABASE_PATH        | Путь к SQLite               |
| ACCESS_TOKEN_EXPIRE_MINUTES | TTL токена                  |
| LOG_LEVEL                   | Уровень логирования         |
| PORT                        | Порт приложения             |
| ROOT_PATH                   | Префикс API (/api/v1)       |

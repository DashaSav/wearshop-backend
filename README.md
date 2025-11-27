# Рекомендательная система для интернет-магазина одежды

## Описание проекта
Backend для рекомендательной системы интернет-магазина одежды, построенный на Python + FastAPI.

## Технологический стек
- **Backend**: Python 3.11+ + FastAPI
- **База данных**: PostgreSQL
- **Аутентификация**: JWT токены
- **Валидация**: Pydantic
- **Миграции**: Alembic

## Функционал (текущая версия)

### Реализовано:
- **Аутентификация**: регистрация, авторизация, JWT токены
- **Управление пользователями**: профиль, обновление данных
- **Управление товарами**: CRUD операции, фильтрация
- **База данных**: модели User и Product
- **API документация**: автоматическая генерация в Swagger UI

### В разработке:
- Рекомендательные алгоритмы (ML)
- Система взаимодействий пользователей с товарами
- Аналитика и метрики

## API Endpoints

### Аутентификация
- `POST /api/auth/register` - Регистрация
- `POST /api/auth/login` - Авторизация
- `GET /api/auth/me` - Текущий пользователь

### Пользователи
- `PUT /api/users/me` - Обновление профиля
- `DELETE /api/users/me` - Деактивация аккаунта

### Товары
- `GET /api/products` - Список товаров (с фильтрацией)
- `GET /api/products/{id}` - Детали товара
- `POST /api/products` - Создание товара
- `PUT /api/products/{id}` - Обновление товара
- `DELETE /api/products/{id}` - Удаление товара

## Установка и запуск

### Запуск с Docker

```bash
# Запуск проекта (миграции создаются автоматически)
docker-compose up --build

# В фоновом режиме
docker-compose up --build -d

# Остановка
docker-compose down
```

**Автоматическая инициализация:**
- При первом запуске автоматически создается директория `alembic/versions`
- Если миграций нет, создается первая миграция с таблицами `users` и `products`
- Миграции применяются автоматически
- Приложение запускается после успешной инициализации БД

**Доступ к сервисам:**
- **API**: http://localhost:8000
- **Документация**: http://localhost:8000/docs
- **База данных**: localhost:5432

### Локальная установка

1. **Установка зависимостей:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Настройка базы данных:**
   - Установите PostgreSQL
   - Создайте базу данных `wearshop_db`
   - Обновите `DATABASE_URL` в `.env`

3. **Запуск миграций:**
   ```bash
   alembic upgrade head
   ```

4. **Запуск сервера:**
   ```bash
   uvicorn app.main:app --reload
   ```

### Документация API
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Структура проекта

```
wearshop-backend/
├── app/
│   ├── main.py                 # Точка входа FastAPI
│   ├── core/                   # Основные настройки
│   │   ├── config.py          # Конфигурация
│   │   ├── database.py        # Подключение к БД
│   │   └── security.py        # JWT и безопасность
│   ├── models/                 # SQLAlchemy модели
│   │   ├── user.py
│   │   └── product.py
│   ├── schemas/                 # Pydantic схемы
│   │   ├── user.py
│   │   └── product.py
│   └── api/                     # API endpoints
│       ├── auth.py
│       ├── users.py
│       └── products.py
├── alembic/                     # Миграции БД
├── requirements.txt
└── README.md
```

## Примеры использования

### Регистрация пользователя
```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "user123",
    "password": "password123",
    "first_name": "Иван",
    "last_name": "Иванов"
  }'
```

### Авторизация
```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "password123"
  }'
```

### Получение товаров с фильтрацией
```bash
curl -X GET "http://localhost:8000/api/products?category=одежда&min_price=100&max_price=1000"
```

## Рекомендательная система (новое)

В проект добавлен простой рекомендательный сервис на основе признаков товара и взаимодействий пользователей.

- Эндпоинты:
  - `GET /api/products/{product_id}/recommendations?top_n=5` — возвращает похожие товары по признакам (категория, бренд, размер, цвет, цена).
  - `GET /api/users/me/recommendations?top_n=10` — рекомендации для текущего пользователя (требуется Bearer токен).

- Как это работает:
  - Сервис собирает признаки товаров в `app/services/recommender.py`, строит векторы признаков (one-hot + нормализованная цена) и вычисляет косинусное сходство.
  - Для рекомендаций пользователю агрегируются похожие товары на основе его последних взаимодействий (таблица `user_product_interactions`).

## Запуск в Docker (обновлено для рекомендаций)

В репозитории уже есть `Dockerfile` и `docker-compose.yml`. Контейнер приложения автоматически ожидает базу и выполняет миграции Alembic перед запуском.

1) Убедитесь, что Docker Desktop запущен на вашей машине.

2) Сборка и запуск (в корне проекта):
```pwsh
docker-compose up --build
```

Запуск в фоновом режиме:
```pwsh
docker-compose up -d --build
```

3) Проверка логов приложения:
```pwsh
docker-compose logs -f app
```

4) Если нужно вручную применить миграции:
```pwsh
docker-compose exec app alembic upgrade head
```

5) Заполнение тестовыми взаимодействиями (для демонстрации рекомендаций):
```pwsh
docker-compose exec app python scripts/seed_recs.py
```

6) Доступ к API и документации:
- Swagger UI: `http://localhost:8000/docs`
- API: `http://localhost:8000`

7) Частые проблемы и заметки:
- Если база данных инициализируется дольше (например, на медленной машине), увеличьте паузу в `docker-compose.yml` в секции `app.command` (сейчас `sleep 10`).
- Alembic автоматически генерирует миграции при первом запуске (задача в `docker-compose`), но если вы хотите полный контроль — используйте `docker-compose exec app alembic revision --autogenerate -m "..."` локально и затем `alembic upgrade head`.

Если хотите, могу добавить в `README.md` примеры curl-запросов к новым эндпоинтам с реальным форматом ответа — скажите, нужны ли примеры (короткие) или полный пример workflow (регистрация → логин → seed → рекомендации).

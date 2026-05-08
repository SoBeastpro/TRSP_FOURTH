# Контрольная работа №4 по ТРСП
## Структура проекта

```
.
├── task_9_1/          # Миграции баз данных с Alembic
├── task_10_1/         # Пользовательская обработка ошибок
├── task_10_2/         # Валидация данных и обработка ошибок
├── task_11_1/         # Модульные тесты (pytest + TestClient)
└── task_11_2/         # Асинхронные тесты (httpx.AsyncClient + Faker)
```

## Установка

### 1. Клонирование репозитория
```bash
git clone https://github.com/SoBeastpro/TRSP_FOURTH
cd <repo-folder>
```

### 2. Создание виртуального окружения
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/macOS
python -m venv venv
source venv/bin/activate
```

### 3. Установка зависимостей
```bash
pip install -r requirements.txt
```

### 4. Настройка переменных окружения
```bash
# Скопируйте пример файла .env
cp .env.example .env

# Отредактируйте .env, указав ваши данные для PostgreSQL
# DATABASE_URL=postgresql://user:password@localhost:5432/your_db
```

---
## Задания

### Задание 9.1: Миграции баз данных

**Расположение:** `task_9_1/`

**Что реализовано:**
- Настройка Alembic для PostgreSQL
- Модель `Product` с полями: `id`, `title`, `price`, `count`, `description`
- Две миграции: создание таблицы и добавление поля `description`
- Скрипты для сидинга (`seed.py`) и проверки (`verify.py`)

**Запуск:**
```bash
cd task_9_1

# Применить миграции
alembic upgrade head

# Добавить тестовые данные
python seed.py

# Откатить миграцию (при необходимости)
alembic downgrade -1
```

---

### Задание 10.1: Пользовательская обработка ошибок

**Расположение:** `task_10_1/`

**Что реализовано:**
- Два пользовательских исключения (`ResourceNotFoundException`, `BusinessRuleException`)
- Обработчики исключений через `@app.exception_handler`
- Pydantic модель для ответов об ошибках
- Логирование ошибок

**Запуск:**
```bash
cd task_10_1

# Запуск сервера
uvicorn main:app --reload

# Тестирование (в другом терминале)
curl http://localhost:8000/items/5        # Успех
curl http://localhost:8000/items/0        # 404 ошибка
curl -X POST http://localhost:8000/process -H "Content-Type: application/json" -d '{"amount": 150}'  # Успех
curl -X POST http://localhost:8000/process -H "Content-Type: application/json" -d '{"amount": -10}'  # 400 ошибка
```

---

### Задание 10.2: Валидация данных

**Расположение:** `task_10_2/`

**Что реализовано:**
- Pydantic модель `User` с валидацией (`username`, `age`, `email`, `password`, `phone`)
- Кастомный валидатор для `username`
- Обработчик `RequestValidationError`
- Форматированные ответы на ошибки валидации

**Запуск:**
```bash
cd task_10_2

# Запуск сервера
uvicorn main:app --reload

# Тестирование валидации
curl -X POST http://localhost:8000/register -H "Content-Type: application/json" -d '{"username":"test_user","age":25,"email":"test@example.com","password":"secure123"}'

# Ошибка валидации (короткое имя)
curl -X POST http://localhost:8000/register -H "Content-Type: application/json" -d '{"username":"ab","age":25,"email":"test@example.com","password":"secure123"}'
```

---

### Задание 11.1: Модульные тесты

**Расположение:** `task_11_1/`

**Что реализовано:**
- FastAPI приложение с 3 эндпоинтами (создание, получение, удаление пользователя)
- Модульные тесты через `pytest` и `TestClient`
- Фикстуры для очистки БД между тестами
- 11 тестовых сценариев

**Запуск:**
```bash
cd task_11_1

# Запуск всех тестов
pytest

# Запуск с подробным выводом
pytest -v

# Запуск конкретного файла
pytest tests/test_main.py -v
```

---

### Задание 11.2: Асинхронные тесты

**Расположение:** `task_11_2/`

**Что реализовано:**
- Асинхронные тесты через `pytest-asyncio`
- `httpx.AsyncClient` с `ASGITransport`
- Генерация тестовых данных через `Faker`
- 13 тестовых сценариев

**Запуск:**
```bash
cd task_11_2

# Запуск всех тестов
pytest

# Запуск с подробным выводом
pytest -v

# Запуск с измерением времени
pytest --durations=5
```
---

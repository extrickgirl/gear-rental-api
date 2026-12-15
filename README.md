# Gear Rental API

REST API для учёта оборудования на складе, оформления аренды и возврата.

## Стек

Python 3.13, FastAPI, Pydantic, SQLAlchemy 2, SQLite, pytest, pytest-cov, Docker.

## Запуск в Docker

```bash
docker compose up --build -d
```

Swagger: http://localhost:8005/docs. Проверка: http://localhost:8005/health.
Порт хоста 8005 можно изменить в `docker-compose.yml`. База сохраняется в Docker volume `rental_data`.

## Запуск локально

```bash
python -m venv .venv
```

Активация Windows PowerShell: `.venv\Scripts\Activate.ps1`.
Активация macOS/Linux: `source .venv/bin/activate`.

```bash
python -m pip install -r requirements-dev.txt
python -m uvicorn rental_api.main:app --reload --port 8005
```

## Архитектура

```text
HTTP -> routers -> RentalService -> Repository -> SQLite
```

- `main.py` — фабрика приложения, обработчик ошибок, подключение роутеров.
- `routers/equipment.py` и `routers/rentals.py` — HTTP-обработчики.
- `services.py` — бизнес-правила.
- `repository.py` — операции с базой данных.
- `models.py` — ORM-модели Equipment и Rental (связь 1:N).
- `schemas.py` — входные и выходные схемы Pydantic.
- `database.py` — соединение с SQLite и управление сессией. Запись сериализуется через BEGIN IMMEDIATE; изменение остатков и аренды сохраняется одной транзакцией.

## API

| Метод | Путь | Назначение | Успех |
|---|---|---|---|
| GET | `/health` | Проверка приложения | 200 |
| GET | `/equipment` | Список оборудования | 200 |
| POST | `/equipment` | Добавление | 201 |
| GET | `/equipment/{id}` | Получение | 200 |
| PATCH | `/equipment/{id}` | Переименование | 200 |
| POST | `/equipment/{id}/restock` | Пополнение | 200 |
| DELETE | `/equipment/{id}` | Удаление при отсутствии истории | 204 |
| GET | `/rentals` | Список аренд (`returned=true/false` — необязательный фильтр) | 200 |
| POST | `/rentals` | Выдача | 201 |
| GET | `/rentals/{id}` | Получение аренды | 200 |
| POST | `/rentals/{id}/return` | Возврат | 200 |

Пример сценария в Swagger:

1. `POST /equipment`: `{"name":"Camera","quantity":5}`.
2. `POST /rentals`: `{"equipment_id":1,"borrower":"Alex","quantity":2}`. Используйте ID из ответа первого запроса.
3. `GET /equipment/1`: в наличии остаётся 3 единицы из 5.
4. `POST /rentals/1/return`: используйте ID аренды из второго запроса. В наличии снова 5 единиц.

Ошибки: 404 — объект отсутствует, 409 — конфликт бизнес-правил, 422 — ошибка валидации. Нельзя выдавать больше доступного остатка, повторно возвращать аренду или удалять оборудование с историей. Поле `quantity` — целое число от 1 до 10000 для каждой операции.

## Тестирование

```bash
python -m pytest --cov --cov-report=term-missing
```

Через Docker:

```bash
docker compose exec api python -m pytest --cov --cov-report=term-missing
```

Отдельные наборы:

```bash
python -m pytest tests/test_routes.py tests/test_services.py -v
python -m pytest tests/test_api.py -v
```

- `test_routes.py` — прямые вызовы каждого HTTP-обработчика с mock-сервисом; не требуют сервера или БД.
- `test_services.py` — юнит-тесты бизнес-логики с mock-репозиторием.
- `test_api.py` — интеграционные тесты через TestClient и отдельную SQLite in-memory БД на каждый тест.

Проверяются успешные операции, граничные значения, ошибки валидации, отсутствие объектов, нехватка остатков, повторный возврат, сохранение истории и изменение складских остатков.

Покрытие строк и ветвей настроено в `pyproject.toml`; порог 100%. CI запускает тесты на push и pull request. Фактический результат локального прогона см. `test-results.txt`. Docker-сборка и удалённый CI не проверялись в среде подготовки проекта.

Ограничения: учебный сервис без авторизации, платежей, сроков аренды и миграций. Поддерживается SQLite. Нагрузочное и конкурентное тестирование не проводилось.

# Парсер судебных решений

Проект для парсинга судебных решений из текстовых файлов и сохранения их в базу данных. Также есть возможность парсить сайт sudact.ru через Selenium.

## Стек технологий

- Python 3.10+
- FastAPI — веб-сервер и API
- SQLAlchemy — ORM для работы с БД
- SQLite / PostgreSQL — базы данных
- BeautifulSoup4 + Selenium — парсинг сайтов
- Docker + docker-compose — контейнеризация

## Структура проекта

```
judicial_decisions_parser/
├── src/
│   ├── __init__.py
│   ├── main.py               # Точка входа FastAPI
│   ├── settings.py             # Настройки (БД, пути)
│   ├── models/
│   │   ├── orm_models.py       # SQLAlchemy модель Ruling
│   │   └── pydantic_models.py  # Pydantic схемы (запросы/ответы)
│   ├── parsing/
│   │   ├── patterns.py         # Регулярные выражения для парсинга
│   │   └── text_parser.py      # Класс TextRulingParser
│   ├── database/
│   │   ├── connection.py       # Подключение к БД, сессии
│   │   └── crud.py             # CRUD (репозиторий)
│   ├── services/
│   │   └── decision_service.py # Бизнес-логика
│   ├── scraper/
│   │   ├── scraper.py          # Скрапер для sudact.ru (Selenium + BS4)
│   │   └── cli_scraper.py      # CLI для скрапера
│   └── api/
│       └── endpoints.py        # Эндпоинты FastAPI
├── data/                       # Папка с текстовыми файлами
│   ├── ruling_001.txt
│   ├── ruling_002.txt
│   ├── ruling_003.txt
│   ├── ruling_004.txt
│   └── ruling_005.txt
├── manage.py                   # CLI утилита
├── runner.py                   # Быстрый старт (всё сразу)
├── requirements.txt
├── Dockerfile
└── docker-compose.yml
```

## Как запустить

### 1. Установить зависимости

```
pip install -r requirements.txt
```

### 2. Распарсить файлы и записать в БД

```
python manage.py ingest
```

Будут обработаны все `.txt` файлы из папки `data/`. Данные сохранятся в SQLite (`legal_db.db`).

### 3. Посмотреть что сохранилось

```
python manage.py show      # список документов
python manage.py stats     # статистика
python manage.py search    # поиск по тексту
```

### 4. Запустить веб-сервер

```
python -m uvicorn src.main:app --reload
```

Открыть в браузере: [http://localhost:8000/docs](http://localhost:8000/docs) (Swagger UI с эндпоинтами)

### 5. Быстрый старт (всё сразу)

```
python runner.py
```

## Что парсится из каждого файла

Из каждого текстового файла извлекаются:

1. **Номер решения** — если указан явно (в наших файлах не указан, поэтому None)
2. **Дата решения** — например "15 мая 2024 года" → `2024-05-15`
3. **Номер дела** — например "Дело № А07-54321/2024"
4. **Место принятия** — например "г. Уфа" или из названия суда
5. **Судья** — например "Ибрагимов Р.М."
6. **Полный текст** — всё содержимое файла целиком

Парсер использует регулярные выражения. Если дата не находится по основному шаблону, используется запасной (любая дата в тексте).

### Результаты тестирования

Из 5 тестовых файлов успешно распаршены и сохранены все 5 (100%).

Файл | Номер дела | Дата | Место | Судья
---|---|---|---|---
ruling\_001.txt | А07-54321/2024 | 2024-05-15 | Уфа | Ибрагимов Р.М.
ruling\_002.txt | А53-87654/2023 | 2023-10-03 | Ростов-на-Дону | Белова О.Г.
ruling\_003.txt | А43-112233/2024 | 2024-08-28 | Нижний Новгород | Соколов И.В.
ruling\_004.txt | А51-44556/2024 | 2024-12-12 | Владивосток | Ким Е.С.
ruling\_005.txt | А27-98765/2024 | 2024-06-05 | Кемерово | Кузнецов А.П.

## API эндпоинты

Метод | URL | Описание
---|---|---
GET | `/` | Редирект на Swagger
GET | `/api/v1/rulings` | Список всех документов
GET | `/api/v1/rulings/{id}` | Документ по ID
POST | `/api/v1/rulings` | Создать новый документ
PUT | `/api/v1/rulings/{id}` | Обновить документ
DELETE | `/api/v1/rulings/{id}` | Удалить документ
GET | `/api/v1/stats` | Статистика по БД
GET | `/api/v1/search?q=keyword` | Поиск по тексту
POST | `/api/v1/parse/file` | Распарсить один файл
POST | `/api/v1/parse/folder` | Распарсить всю папку

## Работа с PostgreSQL через Docker

```
docker-compose up -d
```

Поднимутся два контейнера:

- `db` — PostgreSQL 16 на порту 5432
- `app` — FastAPI сервер на порту 8000

Переменные окружения для БД настраиваются в `docker-compose.yml`.

## Парсинг сайта sudact.ru

Для работы скрапера нужен ChromeDriver (или можно использовать уже установленный Chrome):

```
python -m src.scraping.cli_scraper article https://sudact.ru/law/apk-rf/razdel-i/glava-1/statia-1/
```

Скрапер открывает страницу через Selenium, получает HTML, парсит его через BeautifulSoup и извлекает текст, даты, судей. Результат можно сохранить в БД.

## Что сделано

**Основное:**

- Парсер текстовых файлов через регулярные выражения (6 разных паттернов)
- ООП: классы Ruling, TextRulingParser, RulingRepository, RulingService
- Читабельная структура с разделением на пакеты и модули

**Дополнительно:**

- SQLAlchemy ORM с таблицей на 7 полей (id + 6 информационных)
- Поддержка SQLite и PostgreSQL (переключение через config)
- FastAPI микросервис с 10 эндпоинтами и Swagger документацией
- CLI утилита для парсинга и просмотра
- Поиск по тексту решений
- Docker + docker-compose

**Повышенной сложности:**

- Скрапер sudact.ru на Selenium + BeautifulSoup4
- Автоматическое создание таблиц при старте

## Заметки

- Для смены БД на PostgreSQL нужно установить переменную окружения `DB_KIND=postgresql` или настроить `docker-compose.yml`
- Файлы для парсинга должны быть в кодировке UTF-8
- Если не получается запустить `python`, используйте `py` — это системный лаунчер Python на Windows

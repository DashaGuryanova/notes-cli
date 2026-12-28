# notes-cli — система управления заметками

Итоговый проект по курсу «Программирование на Python».
Автор: Гурьянова Дарья, группа ИТ-6.

## Предметная область
Система управления заметками

## Описание проекта
Консольное приложение для хранения, поиска, фильтрации и категоризации заметок.
Пользователь хранит заметки в JSON-файле и ищет их по тегам, ключевым словам
и датам. Утилита находит дубликаты по названию, группирует по тегам и строит
статистику по датам.

## Структура
    notes-cli/
    ├── main.py            # CLI-точка входа
    ├── conftest.py        # страховка импортов для pytest
    ├── src/notescli/      # пакет: factories, decorators, analyzers, pipeline, logger
    ├── tests/             # pytest-тесты
    ├── profiling/         # cProfile и timeit
    └── data/              # notes.json (вход), output.json и app.log (в .gitignore)

## Формат входного файла
JSON-массив объектов:
    [{"title": "...", "content": "...", "tags": ["..."], "created_at": "YYYY-MM-DD"}]

	[{"title": "Купить хлеб", "content": "молоко", "tags": ["дом"],
         "created_at": "2026-01-01"},
        {"title": "Сдать отчёт", "content": "python", "tags": ["учёба"],
         "created_at": "2026-02-01"},
        {"title": "Отдых", "content": "прогулка", "tags": ["отдых", "дом"],
         "created_at": "2026-03-01"}]

## Примеры запуска
    python main.py -i data/notes.json --mode process --tag работа
    python main.py -i data/notes.json --mode analyze --keyword "проект"
    python main.py -i data/notes.json --mode stats --after-date 2026-11-01
    python main.py -i data/notes.json --mode process -v

## Аргументы CLI

| Аргумент | Тип | Описание | Пример |
| --- | --- | --- | --- |
| `-i`, `--input` | строка | Путь к входному JSON-файлу | `-i data/notes.json` |
| `-o`, `--output` | строка | Путь для сохранения результата (режим `process`) | `-o data/output.json` |
| `--mode` | выбор | Режим работы: `process` / `analyze` / `stats` | `--mode analyze` |
| `--tag` | строка | Фильтр по конкретному тегу | `--tag работа` |
| `--keyword` | строка | Поиск по ключевому слову в заголовке/тексте | `--keyword проект` |
| `--after-date` | строка | Оставить только заметки после даты (ISO 8601) | `--after-date 2026-11-01` |
| `--verbose` | флаг | Включить подробный вывод в консоль | `--verbose` |


## Коды выхода
| Код | Значение |
|:---:|---|
| 0 | успех |
| 1 | входной файл не найден |
| 2 | невалидные данные (битый JSON, не массив, элементы не словари) или ошибка argparse |
| 3 | непредвиденная ошибка (страховочная защита, трейсбек — только в лог) |

## Декораторы
Реализованы `@log_calls`, `@count_calls`, `@retry` (ЛР 8) и новые
`@measure_time`, `@cache_result`. Применены в проекте: `@log_calls` — на
сборке фильтров в `main.py`, `@count_calls` — на `NoteBook.group_by_tags`,
`@measure_time` — на `NoteBook.stats_by_dates`.

## Тестирование и покрытие
Проект покрыт тестами на **99%** по бизнес‑логике (модуль `src/notescli`).
Общее покрытие проекта (включая точку входа `main.py`) — **97%**.

Две непокрытые строки — это защитные ветки (fallback‑логика), до которых невозможно добраться
при корректной работе конвейера. Писать ради них хрупкие тесты было бы избыточно.

    pytest tests/ -v
    coverage run -m pytest tests/ -v && coverage report (для 99%)

    coverage erase
    coverage run --source=. -m pytest tests/   # . = вся папка проекта
    coverage report -m (для 97%)


## Профилирование
    python profiling/profile.py
    python -m cProfile -s cumulative main.py -i data/notes.json --mode process

## Логирование
Логи пишутся в консоль (INFO, с -v — DEBUG) и в data/app.log (всегда DEBUG),
режим дозаписи, формат [YYYY-MM-DD HH:MM:SS] [LEVEL] сообщение.
 Утилита избегает избыточных WARNING: ожидаемые ситуации (отсутствие необязательных полей, пустые теги) 
обрабатываются корректно и логируются на уровне DEBUG.
 Критические ошибки приводят к немедленному завершению с соответствующим кодом выхода.

## Примеры

Посмотреть все заметки:

    python main.py --all

Добавить заметку:

    python main.py --add "Купить хлеб" --tag покупки

Фильтр по дате:

    python main.py --after-date 2026-12-01

## Установка

Склонируйте репозиторий и установите зависимости:

```bash
git clone https://github.com/DashaGuryanova/notes-cli.git
cd notes-cli

# создание и активация виртуального окружения
python3 -m venv .venv
source .venv/bin/activate        # Linux/macOS
# .venv\Scripts\activate          # Windows (PowerShell: .venv\Scripts\Activate.ps1)

# установка зависимостей
pip install -r requirements.txt

# запуск
python main.py --all


## Ссылка на репозиторий

https://github.com/DashaGuryanova/notes-cli.git

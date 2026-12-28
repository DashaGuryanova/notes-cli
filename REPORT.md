## Итоговый проект: notes-cli — CLI-утилита для анализа заметок
## Разработка профессиональной консольной утилиты Курс «Программирование на Python»

## 1. Титульная часть
Поле	Значение
Название проекта	notes-cli — консольная утилита для анализа заметок
Предметная область	Система работы с заметками (поиск дубликатов, статистика)
Автор	Гурьянова Дарья
Группа	ИТ-6
Репозиторий https://github.com/DashaGuryanova/notes-cli.git
Дата сдачи	28.12.2026
Версия	1.0.0
## 2. Описание предметной области
## 2.1. Что делает проект
Консольное приложение для хранения, поиска и анализа заметок. Пользователь хранит заметки в JSON-файле
и может находить дубликаты, фильтровать заметки по ключевому слову и датам, смотреть статистику и
сохранять результат обработки в выходной файл. Утилита предназначена для работы с личными заметками
из терминала без графического интерфейса.

## 2.2. Какие данные обрабатываются
Поле  |	Тип	Описание
title  |	str  |	заголовок заметки
content  |	str  |	текст заметки
created_at  |	str (ISO-дата)  |	дата создания заметки
tags  |	list[str]  |	список тегов заметки
Формат входного файла: .json

Обоснование выбора формата: заметки представляют собой записи с несколькими разнотипными полями 
(строки, даты, списки), поэтому выбран формат JSON — он нативно поддерживается Python и читается вручную.

## 2.3. Пример входных данных
  [{"title": "...", "content": "...", "tags": ["..."], "created_at": "YYYY-MM-DD"}]

        [{"title": "Купить хлеб", "content": "молоко", "tags": ["дом"],
         "created_at": "2026-01-01"},
        {"title": "Сдать отчёт", "content": "python", "tags": ["учёба"],
         "created_at": "2026-02-01"},
        {"title": "Отдых", "content": "прогулка", "tags": ["отдых", "дом"],
         "created_at": "2026-03-01"}]

## 3. Архитектура проекта
## 3.1. Структура каталогов
notes-cli/
├── README.md
├── REPORT.md
├── .gitignore
├── .coveragerc
├── conftest.py
├── requirements.txt
├── main.py
├── data/
│   ├── notes.json
│   ├── bad_items.json
│   ├── bad_json.json
│   ├── output.json
│   └── app.log
├── examples/
│   └── demo_usage.sh
├── profiling/
│   ├── __init__.py
│   └── profile.py
├── src/
│   └── notescli/
│       ├── __init__.py
│       ├── logger.py
│       ├── analyzers/
│       │   ├── __init__.py
│       │   └── analyzer.py
│       ├── decorators/
│       │   ├── __init__.py
│       │   └── tools.py
│       ├── factories/
│       │   ├── __init__.py
│       │   └── transformers.py
│       └── pipeline/
│           ├── __init__.py
│           └── processor.py
└── tests/
    ├── test_analyzers.py
    ├── test_decorators.py
    ├── test_edge_cases.py
    ├── test_factories.py
    ├── test_logger.py
    ├── test_main.py
    └── test_pipeline.py
## 3.2. Описание модулей

| Модуль | Назначение | Связь с ЛР |
|---|---|:---:|
| `factories/` | Фабрики-замыкания для трансформации данных | ЛР 8 |
| `decorators/` | Декораторы логирования и подсчёта вызовов | ЛР 8 |
| `analyzers/` | Класс-анализатор с магическими методами | ЛР 7, 9 |
| `pipeline/` | Класс-конвейер последовательной обработки | ЛР 8 |
| `logger.py` | Настройка логирования | ЛР 11 |
| `main.py` | CLI-интерфейс | ЛР 10 |
| `tests/` | Юнит-тесты | ЛР 12 |

## 3.3. Реализованные компоненты
Фабрики-замыкания:
- `create_keyword_filter(keyword)` — фабрика фильтра заметок по ключевому слову (в заголовке или тексте)
- `create_date_filter(after_date)` — фабрика фильтра заметок, созданных после указанной даты
- `create_uppercase_transformer()` — фабрика преобразователя текста заметок в верхний регистр
- `create_pipeline(*steps)` — конвейерная фабрика: собирает последовательность фильтров и преобразователей в один обработчик

Декораторы:
- `@log_calls` — логирование каждого вызова функции (уровень DEBUG)
- `@count_calls` — подсчёт количества вызовов функции
- `@measure_time` — замер времени выполнения функции (новый декоратор, отличный от ЛР 8)
- все декораторы реализованы с использованием `@functools.wraps`

Класс-методы:
- `NotesAnalyzer.from_json(path)` — альтернативный конструктор: загрузка заметок из JSON-файла
- `NotesAnalyzer.from_list(data)` — альтернативный конструктор: создание анализатора из готового списка заметок

Магические методы:
- `__len__` — возвращает количество заметок в анализаторе
- `__str__` — человекочитаемое представление анализатора (сводка по заметкам)
- `__call__` — позволяет вызывать анализатор как функцию для применения конвейера
- `__iter__` — итерация по заметкам

### 3.4. Аргументы CLI

| Аргумент | Короткий | Тип | Назначение |
|---|:---:|---|---|
| `--input` | `-i` | `str` | путь к входному JSON-файлу с заметками (обязательный) |
| `--output` | `-o` | `str` | путь к выходному файлу с результатом (по умолчанию `data/output.json`) |
| `--mode` | — | `str` | режим работы (`process` / `analyze` / `stats`), обязательный |
| `--tag` | — | `str` | фильтрация заметок по тегу |
| `--keyword` | — | `str` | поиск по заголовку и тексту заметок |
| `--after-date` | — | `str` (YYYY-MM-DD) | оставить заметки после указанной даты |
| `--verbose` | `-v` | флаг | подробный вывод (уровень логирования DEBUG) |

## 4. Результаты тестирования

### 4.1. Сводка тестов

| Показатель | Значение |
|---|:---:|
| Всего тестов | 57 |
| Пройдено | 57 |
| Провалено | 0 |
| Покрытие кода (бизнес-логика, `src/`) | 99% |
| Покрытие всего проекта | 97% |

## 4.2 — вывод запуска тестов

================================================= test session starts ==================================================
platform linux -- Python 3.14.4, pytest-9.2.0, pluggy-1.7.0 -- /home/dasha/notes-cli/.venv/bin/python
cachedir: .pytest_cache
rootdir: /home/dasha/notes-cli
collected 57 items

tests/test_analyzers.py::test_len PASSED                                                                         [  1%]
tests/test_analyzers.py::test_call_applies_transform_and_updates_history PASSED                                  [  3%]
tests/test_analyzers.py::test_str_no_memory_address PASSED                                                       [  5%]
tests/test_analyzers.py::test_iter PASSED                                                                        [  7%]
tests/test_analyzers.py::test_notes_returns_copy PASSED                                                          [  8%]
tests/test_analyzers.py::test_find_duplicates PASSED                                                             [ 10%]
tests/test_analyzers.py::test_group_by_tags PASSED                                                               [ 12%]
tests/test_analyzers.py::test_stats_by_dates PASSED                                                              [ 14%]
tests/test_analyzers.py::test_from_notes_list_classmethod PASSED                                                 [ 15%]
tests/test_analyzers.py::test_from_json PASSED                                                                   [ 17%]
tests/test_decorators.py::test_log_calls_returns_result PASSED                                                   [ 19%]
tests/test_decorators.py::test_count_calls_counts PASSED                                                         [ 21%]
tests/test_decorators.py::test_count_calls_independent PASSED                                                    [ 22%]
tests/test_decorators.py::test_retry_succeeds_after_failures PASSED                                              [ 24%]
tests/test_decorators.py::test_retry_raises_after_all_attempts PASSED                                            [ 26%]
tests/test_decorators.py::test_wraps_preserves_metadata PASSED                                                   [ 28%]
tests/test_decorators.py::test_measure_time_and_cache PASSED                                                     [ 29%]
tests/test_edge_cases.py::test_empty_input_returns_empty PASSED                                                  [ 31%]
tests/test_edge_cases.py::test_missing_key_uses_default PASSED                                                   [ 33%]
tests/test_edge_cases.py::test_note_without_created_at_never_passes_date_filter PASSED                           [ 35%]
tests/test_edge_cases.py::test_no_note_passes_filter PASSED                                                      [ 36%]
tests/test_edge_cases.py::test_single_note PASSED                                                                [ 38%]
tests/test_edge_cases.py::test_from_json_broken_json_raises PASSED                                               [ 40%]
tests/test_edge_cases.py::test_from_json_not_list_raises PASSED                                                  [ 42%]
tests/test_edge_cases.py::test_from_json_array_of_non_dicts_raises PASSED                                        [ 43%]
tests/test_edge_cases.py::test_from_json_not_found_raises PASSED                                                 [ 45%]
tests/test_edge_cases.py::test_run_invalid_data_returns_code_2 PASSED                                            [ 47%]
tests/test_factories.py::test_tag_filter[\u0434\u043e\u043c-2] PASSED                                            [ 49%]
tests/test_factories.py::test_tag_filter[\u0443\u0447\u0451\u0431\u0430-1] PASSED                                [ 50%]
tests/test_factories.py::test_tag_filter[\u0441\u043f\u043e\u0440\u0442-0] PASSED                                [ 52%]
tests/test_factories.py::test_date_filter[2025-12-31-3] PASSED                                                   [ 54%]
tests/test_factories.py::test_date_filter[2026-01-01-2] PASSED                                                   [ 56%]
tests/test_factories.py::test_date_filter[2026-03-01-0] PASSED                                                   [ 57%]
tests/test_factories.py::test_date_filter_boundary PASSED                                                        [ 59%]
tests/test_factories.py::test_keyword_search_case_insensitive[\u0445\u043b\u0435\u0431-1] PASSED                 [ 61%]
tests/test_factories.py::test_keyword_search_case_insensitive[PYTHON-1] PASSED                                   [ 63%]
tests/test_factories.py::test_keyword_search_case_insensitive[\u043e\u0442\u0447\u0451\u0442 \u043f\u0440\u043e\u0433\u0443\u043b\u043a\u0430-0] PASSED [ 64%]
tests/test_factories.py::test_sorter_orders_by_date PASSED                                                       [ 66%]
tests/test_factories.py::test_factories_independent PASSED                                                       [ 68%]
tests/test_factories.py::test_create_pipeline_applies_in_order PASSED                                            [ 70%]
tests/test_factories.py::test_empty_input PASSED                                                                 [ 71%]
tests/test_logger.py::test_setup_logging_writes_to_file PASSED                                                   [ 73%]
tests/test_logger.py::test_setup_logging_verbose_enables_debug PASSED                                            [ 75%]
tests/test_main.py::test_parser_parses_all_flags PASSED                                                          [ 77%]
tests/test_main.py::test_parser_rejects_bad_mode PASSED                                                          [ 78%]
tests/test_main.py::test_run_missing_file_returns_1 PASSED                                                       [ 80%]
tests/test_main.py::test_run_bad_json_returns_2 PASSED                                                           [ 82%]
tests/test_main.py::test_run_non_dict_items_returns_2 PASSED                                                     [ 84%]
tests/test_main.py::test_run_process_writes_output PASSED                                                        [ 85%]
tests/test_main.py::test_run_process_without_filters_keeps_all PASSED                                            [ 87%]
tests/test_main.py::test_run_analyze_prints_json_and_duplicates PASSED                                           [ 89%]
tests/test_main.py::test_run_stats_prints_stats PASSED                                                           [ 91%]
tests/test_main.py::test_run_empty_stats PASSED                                                                  [ 92%]
tests/test_pipeline.py::test_process_applies_steps_in_order PASSED                                               [ 94%]
tests/test_pipeline.py::test_len_returns_number_of_steps PASSED                                                  [ 96%]
tests/test_pipeline.py::test_iter_yields_steps PASSED                                                            [ 98%]
tests/test_pipeline.py::test_process_empty_pipeline PASSED                                                       [100%]

================================================== 57 passed in 0.06s ==================================================

## 4.3. Отчёт о покрытии кода

Name                                    Stmts   Miss   Cover  Missing
------------------------------------------------------------------
conftest.py                                 5      1     80%  7
main.py                                    80      9     89%  123-130, 134
src/notescli/analyzers/analyzer.py         64      1     98%  61
src/notescli/decorators/tools.py           52      0    100%
src/notescli/factories/transformers.py     29      0    100%
src/notescli/logger.py                     19      1     95%  19
src/notescli/pipeline/processor.py         14      0    100%
tests/test_analyzers.py                    40      0    100%
tests/test_decorators.py                   57      1     98%  65
tests/test_edge_cases.py                   51      0    100%
tests/test_factories.py                    33      0    100%
tests/test_logger.py                       27      2     93%  14-15
tests/test_main.py                         55      0    100%
tests/test_pipeline.py                     14      0    100%
------------------------------------------------------------------
TOTAL                                     540     15     97%

## 4.4. Что покрывают тесты

| Модуль | Тестов | Что проверяется |
|---|:---:|---|
| Фабрики (`test_factories.py`) | 14 | фильтрация по тегу, дате и ключевому слову, преобразования, пустой ввод |
| Анализатор (`test_analyzers.py`) | 10 | магические методы, `@classmethod`-конструкторы, поиск дубликатов |
| Граничные случаи (`test_edge_cases.py`) | 10 | пустой файл, несуществующий файл, некорректный JSON |
| CLI (`test_main.py`) | 10 | парсинг аргументов, режимы `process` / `analyze` / `stats`, коды выхода |
| Декораторы (`test_decorators.py`) | 7 | подсчёт вызовов, логирование, замер времени |
| Конвейер (`test_pipeline.py`) | 4 | последовательное применение шагов, итерация |
| Логгер (`test_logger.py`) | 2 | вывод в консоль и файл, уровень DEBUG при `--verbose` |
| **Итого** | **57** | |

Тесты распределены по семи файлам, каждый соответствует одному модулю проекта.
Граничные случаи (`test_edge_cases.py`) проверяют устойчивость утилиты к
некорректному вводу: отсутствующему файлу, пустому и повреждённому JSON.

## 5.1. Топ-5 функций по накопленному времени

| Функция | Время (cumtime) | Доля |
|---|:---:|:---:|
| `exec` — запуск программы | 0,026 с | 100% |
| импорт модулей (`importlib._find_and_load`) | 0,024 с | ~92% |
| `main()` — основная функция | 0,005 с | ~19% |
| `build_parser()` — настройка argparse | 0,004 с | ~15% |
| `NoteBook.from_json` — загрузка данных | <0,001 с | <5% |

## 5.2. Замеры времени выполнения (timeit)

| Операция | Повторов | Лучшее время |
|---|:---:|:---:|
| фильтрация по тегу «работа» | 10 000 | 1,1 мкс |
| полный проход конвейера | 10 000 | 1,0 мкс |
| создание NoteBook из JSON | 10 000 | 11,3 мкс |
| сортировка по дате (фабрика) | 10 000 | 0,3 мкс |

## 5.3. Сравнение режимов работы

| Режим | Время выполнения (сек) |
|---|:---:|
| `process` (конвейер обработки) | 0,045 |
| `analyze` (анализ дубликатов) | 0,054 |
| `stats` (статистика) | 0,044 |

## 5.4. Узкое место и рекомендация по оптимизации

Найденное узкое место: чтение и разбор JSON-файла (`NoteBook.from_json`,
11,3 мкс на одну операцию по данным 5.2) — единственная операция, где
производительность определяется вводом-выводом на диск. Остальные операции
(фильтрация — 1,1 мкс, конвейер — 1,0 мкс, сортировка — 0,3 мкс) выполняются
в памяти и на порядок быстрее. На уровне программы в целом (5.1) основную
долю времени занимает импорт модулей при запуске (~92%), однако эта константа
не зависит от данных и не подлежит оптимизации в рамках логики приложения.

Рекомендация: при росте объёма данных кэшировать разобранный JSON
(`functools.lru_cache` на `NoteBook.from_json` или хранение данных
в бинарном формате вроде pickle/sqlite) и индексировать заметки по ключам
фильтрации (тегам и дате) — это снизит повторные разборы файла и ускорит
массовые фильтрации. При текущем объёме данных (4 заметки) оптимизация
не требуется: все операции укладываются в микросекунды.

## 6. Выводы

## 6.1. Что удалось

- Реализованы фабрики-замыкания, декораторы, класс-анализатор с магическими
  методами и класс-конвейер последовательной обработки.
- Собран полноценный CLI с тремя режимами (`process`, `analyze`, `stats`).
- Настроено логирование с уровнями и выводом одновременно в консоль и файл
  `data/app.log`.
- Написано 57 юнит-тестов, все проходят; покрытие бизнес-логики — 99%.
- Подготовлена документация (README, примеры запуска, отчёт о покрытии).

## 6.2. Что не удалось / возникшие трудности

- Возникли трудности с настройкой импортов при запуске профилировочных
  скриптов как модулей (`python -m profiling.timing`): потребовалось
  программное добавление корня проекта в `sys.path`.
- При построении замеров выяснилось расхождение в контракте фабрик:
  трансформеры (`tag_filter`, конвейер) принимают и возвращают список заметок
  целиком, а не одиночный элемент, из-за чего первоначальная схема замера
  с встроенной функцией `filter` приводила к ошибкам и потребовала
  переработки.

## 6.3. Что можно улучшить в будущем

- Добавить поддержку формата CSV на вход.
- Настроить CI/CD через GitHub Actions.
- Оформить пакет для установки через pip.
- Реализовать кэширование разбора JSON (`functools.lru_cache`) и индексацию
  заметок по тегам при росте объёма данных (см. раздел 5.4).

## Приложение А. Примеры запуска

    python main.py -i data/notes.json --mode process --tag работа
[2026-12-28 07:41:46] [INFO] Обработано: 4 -> 2 заметок, результат: data/output.json
Готово: 2 заметок записано в data/output.json

    python main.py -i data/notes.json --mode analyze --keyword "проект"
[2026-12-28 07:43:10] [INFO] Найдено по фильтрам: 2
[2026-12-28 07:43:10] [WARNING] Обнаружены дубликаты: идеи для проекта
{
  "found": [
    {
      "title": "Идеи для проекта",
      "content": "Сделать CLI-утилиту для анализа данных",
      "tags": [
        "работа",
        "python"
      ],
      "created_at": "2026-10-15"
    },
    {
      "title": "Идеи для проекта",
      "content": "Дубль: продумать архитектуру",
      "tags": [
        "работа"
      ],
      "created_at": "2026-11-05"
    }
  ],
  "duplicates": [
    "идеи для проекта"
  ]
}

     python main.py -i data/notes.json --mode stats --after-date 2026-11-01
[2026-12-28 07:45:57] [INFO] stats_by_dates выполнена за 0.0000 с
[2026-12-28 07:45:57] [INFO] Статистика по 2 заметкам: {'stats_by_dates': {'total': 2, 'earliest': '2026-11-05', 'latest': '2026-11-20', 'by_month': {'2026-11': 2}}, 'tags': {'работа': 1, 'дом': 1, 'кулинария': 1}}
{
  "stats_by_dates": {
    "total": 2,
    "earliest": "2026-11-05",
    "latest": "2026-11-20",
    "by_month": {
      "2026-11": 2
    }
  },
  "tags": {
    "работа": 1,
    "дом": 1,
    "кулинария": 1
  }
}

    python main.py -i data/notes.json --mode process -v
[2026-12-28 07:47:47] [DEBUG] Загружено заметок: 4
[2026-12-28 07:47:47] [DEBUG] Вызов build_filters(args=(Namespace(input='data/notes.json', output='data/output.json', mode='process', tag=None, keyword=None, after_date=None, verbose=True),), kwargs={})
[2026-12-28 07:47:47] [DEBUG] build_filters вернула []
[2026-12-28 07:47:47] [DEBUG] Шаги конвейера: []
[2026-12-28 07:47:47] [INFO] Обработано: 4 -> 4 заметок, результат: data/output.json
Готово: 4 заметок записано в data/output.json

## Приложение Б. Пример содержимого data/app.log

tail -20 data/app.log
[2026-12-28 07:44:23] [DEBUG] Шаги конвейера: ["keyword_search('проект')"]
[2026-12-28 07:44:23] [INFO] Найдено по фильтрам: 2
[2026-12-28 07:44:23] [WARNING] Обнаружены дубликаты: идеи для проекта
[2026-12-28 07:45:57] [DEBUG] Загружено заметок: 4
[2026-12-28 07:45:57] [DEBUG] Вызов build_filters(args=(Namespace(input='data/notes.json', output='data/output.json', mode='stats', tag=None, keyword=None, after_date='2026-11-01', verbose=False),), kwargs={})
[2026-12-28 07:45:57] [DEBUG] build_filters вернула [<function create_date_filter.<locals>.date_filter at 0x76de8d001220>]
[2026-12-28 07:45:57] [DEBUG] Шаги конвейера: ['date_filter(>2026-11-01)']
[2026-12-28 07:45:57] [INFO] stats_by_dates выполнена за 0.0000 с
[2026-12-28 07:45:57] [INFO] Статистика по 2 заметкам: {'stats_by_dates': {'total': 2, 'earliest': '2026-11-05', 'latest': '2026-11-20', 'by_month': {'2026-11': 2}}, 'tags': {'работа': 1, 'дом': 1, 'кулинария': 1}}
[2026-12-28 07:46:06] [DEBUG] Загружено заметок: 4
[2026-12-28 07:46:06] [DEBUG] Вызов build_filters(args=(Namespace(input='data/notes.json', output='data/output.json', mode='analyze', tag=None, keyword='проект', after_date=None, verbose=False),), kwargs={})
[2026-12-28 07:46:06] [DEBUG] build_filters вернула [<function create_keyword_search.<locals>.keyword_search at 0x7b1490c6d220>]
[2026-12-28 07:46:06] [DEBUG] Шаги конвейера: ["keyword_search('проект')"]
[2026-12-28 07:46:06] [INFO] Найдено по фильтрам: 2
[2026-12-28 07:46:06] [WARNING] Обнаружены дубликаты: идеи для проекта
[2026-12-28 07:47:47] [DEBUG] Загружено заметок: 4
[2026-12-28 07:47:47] [DEBUG] Вызов build_filters(args=(Namespace(input='data/notes.json', output='data/output.json', mode='process', tag=None, keyword=None, after_date=None, verbose=True),), kwargs={})
[2026-12-28 07:47:47] [DEBUG] build_filters вернула []
[2026-12-28 07:47:47] [DEBUG] Шаги конвейера: []
[2026-12-28 07:47:47] [INFO] Обработано: 4 -> 4 заметок, результат: data/output.json

## Приложение В. История коммитов

9438de5 feat: initial project structure and notes data
977a53d feat: add closure factories (transformers)
b68ef59 feat: add NotesPipeline (processor)
655c38e feat: add NoteBook analyzer with magic methods
3fe9f50 feat: add decorators and logging setup
ddee5a8 test: add unit tests with coverage 99%
7eade09 chore: add profiling scripts (cProfile, timeit)
2c78043 (HEAD -> master) chore: finalize project

## Ссылка на репозиторий

https://github.com/DashaGuryanova/notes-cli.git

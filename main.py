"""Точка входа notes-cli — консольная утилита управления заметками.

Коды выхода: 0 — успех, 1 — файл не найден, 2 — невалидные данные
(битый JSON, не массив, элементы не словари) и ошибки argparse,
3 — непредвиденная ошибка (страховочная защита).
"""
import argparse
import json
import logging
import sys
from pathlib import Path

from src.notescli import (
    NoteBook,
    create_date_filter,
    create_keyword_search,
    create_pipeline,
    create_sorter,
    create_tag_filter,
    log_calls,
    setup_logging,
)

logger = logging.getLogger("notescli")


def build_parser() -> argparse.ArgumentParser:
    """Собирает парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="notes-cli",
        description="Консольная утилита управления заметками в JSON.",
    )
    parser.add_argument("-i", "--input", required=True,
                        help="путь к JSON-файлу с заметками")
    parser.add_argument("-o", "--output", default="data/output.json",
                        help="файл результата (используется в режиме process; "
                             "по умолчанию data/output.json)")
    parser.add_argument("--mode", required=True,
                        choices=["process", "analyze", "stats"],
                        help="режим: process — фильтрация и сохранение, "
                             "analyze — поиск и дубликаты, stats — статистика")
    parser.add_argument("--tag", help="фильтр по тегу")
    parser.add_argument("--keyword", help="поиск по заголовку и тексту")
    parser.add_argument("--after-date", help="оставить заметки после даты (YYYY-MM-DD)")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="подробный вывод (уровень DEBUG)")
    return parser


@log_calls
def build_filters(args: argparse.Namespace):
    """Собирает список преобразователей из аргументов командной строки."""
    steps = []
    if args.keyword:
        steps.append(create_keyword_search(args.keyword))
    if args.tag:
        steps.append(create_tag_filter(args.tag))
    if args.after_date:
        steps.append(create_date_filter(args.after_date))
    return steps


def run(args: argparse.Namespace) -> int:
    """Основная логика: загрузка, обработка, вывод. Возвращает код выхода."""
    input_path = Path(args.input)
    if not input_path.is_file():
        logger.error("Файл не найден: %s", input_path)
        return 1

    try:
        book = NoteBook.from_json(input_path)
    except json.JSONDecodeError as exc:
        logger.error("Невалидный JSON в %s: %s", input_path, exc)
        return 2
    except ValueError as exc:
        logger.error("Невалидный формат данных: %s", exc)
        return 2

    logger.debug("Загружено заметок: %d", len(book))
    steps = build_filters(args)
    pipeline = create_pipeline(steps)
    logger.debug("Шаги конвейера: %s", [getattr(s, "__name__", "?") for s in pipeline])

    if args.mode == "process":
        result = pipeline.process(book.notes)
        result = create_sorter()(result)  # сортировка по дате — шаг конвейера
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(
            json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        logger.info("Обработано: %d -> %d заметок, результат: %s",
                    len(book), len(result), out_path)
        print(f"Готово: {len(result)} заметок записано в {out_path}")

    elif args.mode == "analyze":
        if args.output != "data/output.json":
            logger.warning("Аргумент --output игнорируется в режиме %s", args.mode)
        filtered = pipeline.process(book.notes)
        logger.info("Найдено по фильтрам: %d", len(filtered))
        duplicates = book.find_duplicates()
        if duplicates:
            logger.warning("Обнаружены дубликаты: %s", ", ".join(duplicates))
        print(json.dumps({"found": filtered, "duplicates": duplicates},
                         ensure_ascii=False, indent=2))

    else:  # stats
        if args.output != "data/output.json":
            logger.warning("Аргумент --output игнорируется в режиме %s", args.mode)
        filtered = pipeline.process(book.notes)
        stats_book = NoteBook.from_notes_list(filtered)
        stats = {
            "stats_by_dates": stats_book.stats_by_dates(),
            "tags": stats_book.group_by_tags(),
        }
        logger.info("Статистика по %d заметкам: %s", len(filtered), stats)
        print(json.dumps(stats, ensure_ascii=False, indent=2))
    return 0


def main() -> None:
    """Точка входа: разбор аргументов, настройка логов, запуск."""
    args = build_parser().parse_args()
    setup_logging(Path("data/app.log"), verbose=args.verbose)
    try:
        sys.exit(run(args))
    except Exception as exc:  # страховка: трейсбек не должен дойти до пользователя
        logger.exception("Непредвиденная ошибка: %s", exc)
        print(f"Ошибка: {exc}. Подробности в data/app.log")
        sys.exit(3)


if __name__ == "__main__":
    main()

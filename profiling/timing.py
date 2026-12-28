"""Замеры времени через timeit: запускается как `python -m profiling.timing`."""
import sys
import timeit
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.notescli import create_pipeline, create_tag_filter
from src.notescli.analyzers import NoteBook
from src.notescli.factories.transformers import create_sorter

book = NoteBook.from_json(ROOT / "data" / "notes.json")
NOTES = book.notes

filter_fn = create_tag_filter("работа")
pipeline = create_pipeline([filter_fn])
sorter = create_sorter("date")

CHECKS = [
    ("фильтрация по тегу", lambda: filter_fn(NOTES)),
    ("полный проход конвейера", lambda: list(pipeline.process(NOTES))),
    ("создание NoteBook из JSON", lambda: NoteBook.from_json(ROOT / "data" / "notes.json")),
    ("сортировка по дате (фабрика)", lambda: sorter(NOTES)),
]

NUMBER = 10_000
print(f"{'Операция':<32}{'Повторов':>10}{'Лучшее время':>14}")
print("-" * 58)
for name, fn in CHECKS:
    t = timeit.timeit(fn, number=NUMBER)
    print(f"{name:<32}{NUMBER:>10}{t / NUMBER * 1e6:>10.1f} мкс")

"""Профилирование notes-cli: запускается как `python -m profiling.profile <аргументы>`."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import cProfile
import pstats

from src.notescli import create_pipeline, create_tag_filter
from src.notescli.analyzers import NoteBook


def main():
    book = NoteBook.from_json(Path(ROOT) / "data" / "notes.json")
    pipeline = create_pipeline([create_tag_filter("работа")])

    profiler = cProfile.Profile()
    profiler.enable()
    result = pipeline.process(book.notes)
    profiler.disable()

    print(f"Отфильтровано заметок: {len(result)}")
    stats = pstats.Stats(profiler)
    stats.sort_stats("cumulative").print_stats(15)

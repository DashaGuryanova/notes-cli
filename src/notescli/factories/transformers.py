"""Фабрики-замыкания для фильтров и преобразователей заметок.

Каждая фабрика возвращает замыкание, «запомнившее» свои параметры.
"""
from typing import Any, Callable, Dict, List

from src.notescli.pipeline import NotesPipeline

Note = Dict[str, Any]
Notes = List[Note]
Transform = Callable[[Notes], Notes]


def create_tag_filter(tag: str) -> Transform:
    """Возвращает фильтр: оставляет заметки с указанным тегом (без регистра)."""
    target = tag.strip().lower()

    def tag_filter(notes: Notes) -> Notes:
        return [
            n for n in notes
            if target in (t.lower() for t in n.get("tags", []))
        ]
    tag_filter.__name__ = f"tag_filter({tag!r})"
    return tag_filter


def create_date_filter(after_date: str) -> Transform:
    """Возвращает фильтр: заметки, созданные строго после after_date (YYYY-MM-DD)."""
    def date_filter(notes: Notes) -> Notes:
        return [n for n in notes if n.get("created_at", "") > after_date]
    date_filter.__name__ = f"date_filter(>{after_date})"
    return date_filter


def create_keyword_search(keyword: str) -> Transform:
    """Возвращает фильтр: подстрока в заголовке или тексте (без регистра).

    Оптимизация: needle вычисляется один раз при создании фильтра,
    а не для каждой заметки.
    """
    needle = keyword.lower().strip()

    def keyword_search(notes: Notes) -> Notes:
        return [
            n for n in notes
            if needle in n.get("title", "").lower()
            or needle in n.get("content", "").lower()
        ]
    keyword_search.__name__ = f"keyword_search({keyword!r})"
    return keyword_search


def create_sorter(key: str = "created_at", reverse: bool = False) -> Transform:
    """Возвращает преобразователь: сортировка по ключу (по умолчанию — по дате)."""
    def sorter(notes: Notes) -> Notes:
        return sorted(notes, key=lambda n: n.get(key, ""), reverse=reverse)
    sorter.__name__ = f"sorter({key!r})"
    return sorter


def create_pipeline(filters: List[Transform]) -> NotesPipeline:
    """Конвейерная фабрика: собирает NotesPipeline из списка преобразователей."""
    return NotesPipeline(filters)

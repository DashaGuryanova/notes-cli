"""Тесты класса NoteBook."""
import pytest

from src.notescli.analyzers import NoteBook
from src.notescli.factories import create_tag_filter


@pytest.fixture
def book():
    return NoteBook([
        {"title": "A", "tags": ["x"], "created_at": "2026-01-01"},
        {"title": "A", "tags": ["y"], "created_at": "2026-02-01"},
        {"title": "B", "tags": ["x"], "created_at": "2026-03-01"},
    ])


def test_len(book):
    assert len(book) == 3


def test_call_applies_transform_and_updates_history(book):
    book(create_tag_filter("x"))
    assert len(book) == 2
    assert book.history() == ["tag_filter('x')"]


def test_str_no_memory_address(book):
    text = str(book)
    assert "Заметки" in text
    assert "0x" not in text


def test_iter(book):
    assert [n["title"] for n in book] == ["A", "A", "B"]


def test_notes_returns_copy(book):
    snapshot = book.notes
    snapshot.append({"title": "фейк"})
    assert len(book) == 3


def test_find_duplicates(book):
    assert book.find_duplicates() == ["a"]


def test_group_by_tags(book):
    assert book.group_by_tags() == {"x": 2, "y": 1}


def test_stats_by_dates(book):
    stats = book.stats_by_dates()
    assert stats["total"] == 3
    assert stats["earliest"] == "2026-01-01"
    assert stats["latest"] == "2026-03-01"
    assert stats["by_month"] == {"2026-01": 1, "2026-02": 1, "2026-03": 1}


def test_from_notes_list_classmethod():
    m = NoteBook.from_notes_list([{"title": "T"}])
    assert len(m) == 1 and m.notes[0]["title"] == "T"


def test_from_json(tmp_path):
    path = tmp_path / "notes.json"
    path.write_text('[{"title": "T", "created_at": "2026-01-01"}]', encoding="utf-8")
    m = NoteBook.from_json(path)
    assert len(m) == 1

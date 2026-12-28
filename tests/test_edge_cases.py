"""Тесты граничных случаев и исключений."""
import json
import sys

import pytest

from src.notescli.analyzers import NoteBook
from src.notescli.factories import create_date_filter, create_tag_filter


def test_empty_input_returns_empty():
    assert create_tag_filter("x")([]) == []
    assert NoteBook([]).stats_by_dates()["total"] == 0


def test_missing_key_uses_default():
    """Отсутствующие ключи обрабатываются через dict.get() с дефолтом — без KeyError."""
    notes = [{"title": "без полей"}]  # нет ни tags, ни created_at
    # нет KeyError; заметка без created_at отфильтровывается, т.к. "" не больше любой даты
    assert create_tag_filter("x")(notes) == []
    assert create_date_filter("2000-01-01")(notes) == []


def test_note_without_created_at_never_passes_date_filter():
    """Заметка без created_at не проходит фильтр по дате при любой границе."""
    notes = [{"title": "без даты"}]
    assert create_date_filter("1000-01-01")(notes) == []


def test_no_note_passes_filter():
    notes = [{"tags": ["a"], "created_at": "2026-01-01"}]
    assert create_date_filter("2026-01-01")(notes) == []


def test_single_note():
    book = NoteBook([{"title": "одна", "tags": ["x"], "created_at": "2026-01-01"}])
    assert book.find_duplicates() == []
    assert len(book) == 1


def test_from_json_broken_json_raises(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("{broken", encoding="utf-8")
    with pytest.raises(json.JSONDecodeError):
        NoteBook.from_json(path)


def test_from_json_not_list_raises(tmp_path):
    path = tmp_path / "wrong.json"
    path.write_text('{"not": "a list"}', encoding="utf-8")
    with pytest.raises(ValueError):
        NoteBook.from_json(path)


def test_from_json_array_of_non_dicts_raises(tmp_path):
    """JSON-массив из не-словарей — валидная ошибка, а не AttributeError в конвейере."""
    path = tmp_path / "numbers.json"
    path.write_text("[1, 2, 3]", encoding="utf-8")
    with pytest.raises(ValueError):
        NoteBook.from_json(path)


def test_from_json_not_found_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        NoteBook.from_json(tmp_path / "missing.json")


def test_run_invalid_data_returns_code_2(tmp_path):
    """Интеграционно: [1, 2, 3] на входе даёт код выхода 2, а не сырой трейсбек."""
    import main as cli
    path = tmp_path / "numbers.json"
    path.write_text("[1, 2, 3]", encoding="utf-8")
    argv_backup = sys.argv
    sys.argv = ["notes-cli", "-i", str(path), "--mode", "process"]
    try:
        args = cli.build_parser().parse_args()
        code = cli.run(args)
    finally:
        sys.argv = argv_backup
    assert code == 2

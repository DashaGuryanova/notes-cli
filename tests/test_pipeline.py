"""Тесты конвейера."""
from src.notescli.factories import create_pipeline, create_sorter, create_tag_filter


def test_process_applies_steps_in_order():
    pipeline = create_pipeline([create_tag_filter("дом"), create_sorter("created_at")])
    notes = [
        {"title": "1", "tags": ["дом"], "created_at": "2026-02-01"},
        {"title": "2", "tags": ["дом"], "created_at": "2026-01-01"},
        {"title": "3", "tags": ["учёба"], "created_at": "2026-03-01"},
    ]
    result = pipeline.process(notes)
    assert [n["title"] for n in result] == ["2", "1"]


def test_len_returns_number_of_steps():
    pipeline = create_pipeline([create_tag_filter("x"), create_sorter()])
    assert len(pipeline) == 2


def test_iter_yields_steps():
    steps = [create_tag_filter("x")]
    assert list(create_pipeline(steps)) == steps


def test_process_empty_pipeline():
    assert create_pipeline([]).process([{"title": "a"}]) == [{"title": "a"}]

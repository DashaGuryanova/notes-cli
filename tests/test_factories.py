"""Тесты фабрик-замыканий."""
import pytest

from src.notescli.factories import (
    create_date_filter, create_keyword_search, create_pipeline,
    create_sorter, create_tag_filter,
)


@pytest.fixture
def sample_notes():
    """Тестовый набор заметок."""
    return [
        {"title": "Купить хлеб", "content": "молоко", "tags": ["дом"],
         "created_at": "2026-01-01"},
        {"title": "Сдать отчёт", "content": "python", "tags": ["учёба"],
         "created_at": "2026-02-01"},
        {"title": "Отдых", "content": "прогулка", "tags": ["отдых", "дом"],
         "created_at": "2026-03-01"},
    ]


@pytest.mark.parametrize("tag, expected", [
    ("дом", 2),
    ("учёба", 1),
    ("спорт", 0),
])
def test_tag_filter(tag, expected, sample_notes):
    assert len(create_tag_filter(tag)(sample_notes)) == expected


@pytest.mark.parametrize("after_date, expected", [
    ("2025-12-31", 3),
    ("2026-01-01", 2),
    ("2026-03-01", 0),
])
def test_date_filter(after_date, expected, sample_notes):
    assert len(create_date_filter(after_date)(sample_notes)) == expected


def test_date_filter_boundary(sample_notes):
    """Граничный случай: created_at == after_date НЕ проходит (строгое >)."""
    result = create_date_filter("2026-01-01")(sample_notes)
    assert all(n["created_at"] > "2026-01-01" for n in result)


@pytest.mark.parametrize("query, expected", [
    ("хлеб", 1), ("PYTHON", 1), ("отчёт прогулка", 0),
])
def test_keyword_search_case_insensitive(query, expected, sample_notes):
    assert len(create_keyword_search(query)(sample_notes)) == expected


def test_sorter_orders_by_date(sample_notes):
    result = create_sorter()(sample_notes)
    assert [n["created_at"] for n in result] == ["2026-01-01", "2026-02-01", "2026-03-01"]


def test_factories_independent(sample_notes):
    """Две фабрики с разными параметрами не влияют друг на друга."""
    f1 = create_tag_filter("дом")
    f2 = create_tag_filter("учёба")
    f1(sample_notes)
    f2(sample_notes)
    assert len(f1(sample_notes)) == 2


def test_create_pipeline_applies_in_order(sample_notes):
    pipeline = create_pipeline([create_keyword_search("python"), create_tag_filter("учёба")])
    assert len(pipeline.process(sample_notes)) == 1
    assert len(pipeline) == 2


def test_empty_input():
    assert create_tag_filter("любой")([]) == []
    assert create_date_filter("2000-01-01")([]) == []

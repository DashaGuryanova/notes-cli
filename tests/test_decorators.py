"""Тесты декораторов."""
import logging

import pytest

from src.notescli.decorators import (
    cache_result, count_calls, log_calls, measure_time, retry,
)


def test_log_calls_returns_result(caplog):
    @log_calls
    def add(a, b):
        return a + b
    with caplog.at_level(logging.DEBUG, logger="notescli"):
        assert add(2, 3) == 5
    assert any("add" in r.message for r in caplog.records)


def test_count_calls_counts():
    @count_calls
    def f():
        return 1
    f(); f(); f()
    assert f.calls == 3


def test_count_calls_independent():
    @count_calls
    def f():
        return 1

    @count_calls
    def g():
        return 2
    f(); f(); g()
    assert f.calls == 2 and g.calls == 1


def test_retry_succeeds_after_failures():
    attempts = {"n": 0}

    @retry(times=3, exceptions=(ValueError,))
    def flaky():
        attempts["n"] += 1
        if attempts["n"] < 3:
            raise ValueError("нет")
        return "ок"
    assert flaky() == "ок"
    assert attempts["n"] == 3


def test_retry_raises_after_all_attempts():
    @retry(times=2, exceptions=(ValueError,))
    def always_fails():
        raise ValueError("всегда падаю")
    with pytest.raises(ValueError):
        always_fails()


def test_wraps_preserves_metadata():
    @log_calls
    def documented():
        """Мой docstring."""
        return None
    assert documented.__name__ == "documented"
    assert documented.__doc__ == "Мой docstring."


def test_measure_time_and_cache():
    calls = {"n": 0}

    @cache_result
    def slow_double(x):
        calls["n"] += 1
        return x * 2
    assert slow_double(4) == 8
    assert slow_double(4) == 8
    assert calls["n"] == 1
    measure_time(lambda: None)()

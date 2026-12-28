"""Тесты setup_logging: файл создаётся, verbose переключает уровень."""
import logging

import pytest

from src.notescli.logger import setup_logging


@pytest.fixture(autouse=True)
def _clean_handlers():
    """Сбрасывает обработчики notescli до и после теста — иначе они живут глобально."""
    logger = logging.getLogger("notescli")
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()
    yield
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()


def test_setup_logging_writes_to_file(tmp_path):
    log_path = tmp_path / "app.log"
    setup_logging(log_path, verbose=False)
    logging.getLogger("notescli").info("сообщение из теста")
    text = log_path.read_text(encoding="utf-8")
    assert "сообщение из теста" in text
    assert "INFO" in text


def test_setup_logging_verbose_enables_debug(tmp_path):
    log_path = tmp_path / "app.log"
    setup_logging(log_path, verbose=True)
    logging.getLogger("notescli").debug("debug-строка")
    text = log_path.read_text(encoding="utf-8")
    assert "debug-строка" in text
    assert "DEBUG" in text

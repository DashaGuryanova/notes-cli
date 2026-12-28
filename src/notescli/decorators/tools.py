"""Декораторы проекта: логирование вызовов, счётчики, повтор, время, кэш."""
import functools
import logging
import time
from typing import Any, Callable, Tuple, Type

logger = logging.getLogger("notescli")


def log_calls(func: Callable) -> Callable:
    """Логирует вход и выход декорируемой функции на уровне DEBUG."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        logger.debug("Вызов %s(args=%r, kwargs=%r)", func.__name__, args, kwargs)
        result = func(*args, **kwargs)
        logger.debug("%s вернула %r", func.__name__, result)
        return result
    return wrapper


def count_calls(func: Callable) -> Callable:
    """Считает количество вызовов; счётчик доступен как func.calls."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.calls += 1
        return func(*args, **kwargs)
    wrapper.calls = 0
    return wrapper


def retry(times: int = 3,
          exceptions: Tuple[Type[BaseException], ...] = (Exception,)) -> Callable:
    """Повторяет вызов до times раз; после всех неудач бросает последнее исключение."""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exc: BaseException | None = None
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as exc:
                    last_exc = exc
                    logger.warning(
                        "Попытка %d/%d функции %s не удалась: %s",
                        attempt, times, func.__name__, exc,
                    )
            raise last_exc  # type: ignore[misc]
        return wrapper
    return decorator


def measure_time(func: Callable) -> Callable:
    """НОВЫЙ декоратор: замеряет время выполнения, пишет в лог уровня INFO."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        logger.info("%s выполнена за %.4f с", func.__name__, elapsed)
        return result
    return wrapper


def cache_result(func: Callable) -> Callable:
    """НОВЫЙ декоратор: кэширует результат по аргументам (для чистых функций)."""
    cache: dict = {}

    @functools.wraps(func)
    def wrapper(*args: Any) -> Any:
        if args not in cache:
            cache[args] = func(*args)
        return cache[args]
    wrapper.cache = cache  # type: ignore[attr-defined]
    return wrapper

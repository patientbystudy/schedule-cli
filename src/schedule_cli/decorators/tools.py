"""Декораторы для логирования, подсчёта вызовов и замера времени."""

from __future__ import annotations

import functools
import logging
import time
from typing import Any, Callable, TypeVar

FuncT = TypeVar("FuncT", bound=Callable[..., Any])
_logger = logging.getLogger("schedule_cli")


def log_calls(func: FuncT) -> FuncT:
    """Логирует вызов функции и её результат через logger.debug()."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        _logger.debug("Вызов %s (args=%d, kwargs=%s)", func.__name__, len(args), list(kwargs.keys()))
        result = func(*args, **kwargs)
        _logger.debug("Завершён %s", func.__name__)
        return result

    return wrapper  # type: ignore[return-value]


def count_calls(func: FuncT) -> FuncT:
    """Считает количество вызовов функции независимо для каждого экземпляра."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.calls += 1  # type: ignore[attr-defined]
        _logger.debug("Счётчик %s: %d", func.__name__, wrapper.calls)  # type: ignore[attr-defined]
        return func(*args, **kwargs)

    wrapper.calls = 0  # type: ignore[attr-defined]
    return wrapper  # type: ignore[return-value]


def measure_time(func: FuncT) -> FuncT:
    """Новый декоратор (сверх ЛР 8): замеряет время выполнения и пишет в DEBUG."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            elapsed_ms = (time.perf_counter() - start) * 1000
            _logger.debug("%s выполнен за %.3f мс", func.__name__, elapsed_ms)

    return wrapper  # type: ignore[return-value]

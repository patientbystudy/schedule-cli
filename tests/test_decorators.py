"""Тесты декораторов с проверкой functools.wraps и логирования."""

from __future__ import annotations

import logging
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from schedule_cli.decorators import count_calls, log_calls, measure_time  # noqa: E402


def test_log_calls_logs_and_returns_value(caplog) -> None:
    @log_calls
    def add(a: int, b: int) -> int:
        """Складывает два числа."""
        return a + b

    with caplog.at_level(logging.DEBUG, logger="schedule_cli"):
        assert add(2, 3) == 5

    assert any("Вызов add" in rec.message for rec in caplog.records)


def test_count_calls_independent_counters() -> None:
    @count_calls
    def fn_a() -> int:
        return 1

    @count_calls
    def fn_b() -> int:
        return 2

    fn_a()
    fn_a()
    fn_b()

    assert fn_a.calls == 2  # type: ignore[attr-defined]
    assert fn_b.calls == 1  # type: ignore[attr-defined]


def test_measure_time_preserves_metadata_and_result(caplog) -> None:
    @measure_time
    def compute(x: int) -> int:
        """Удваивает значение."""
        return x * 2

    with caplog.at_level(logging.DEBUG, logger="schedule_cli"):
        assert compute(21) == 42

    assert compute.__name__ == "compute"
    assert "Удваивает значение." in (compute.__doc__ or "")
    assert any("compute выполнен за" in rec.message for rec in caplog.records)


def test_log_calls_preserves_wraps_metadata() -> None:
    @log_calls
    def sample() -> str:
        """Документация функции."""
        return "ok"

    assert sample.__name__ == "sample"
    assert sample.__doc__ == "Документация функции."

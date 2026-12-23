"""Конвейер последовательной обработки расписания."""

from __future__ import annotations

import logging
from typing import Any, Callable, Iterator

from schedule_cli.decorators.tools import measure_time

ScheduleItem = dict[str, Any]
ScheduleFilter = Callable[[list[ScheduleItem]], list[ScheduleItem]]

_logger = logging.getLogger("schedule_cli")


class SchedulePipeline:
    """Последовательно прогоняет список занятий через набор фильтров."""

    def __init__(self, steps: list[ScheduleFilter] | None = None) -> None:
        self._steps: list[ScheduleFilter] = list(steps or [])

    @measure_time
    def process(self, items: list[ScheduleItem]) -> list[ScheduleItem]:
        """Применяет все шаги конвейера и логирует каждый шаг через DEBUG."""
        current = [dict(item) for item in items]
        for idx, step in enumerate(self._steps, start=1):
            step_name = getattr(step, "__name__", str(step))
            before_count = len(current)
            current = [dict(row) for row in step(current)]
            _logger.debug(
                "Шаг %d/%d (%s): %d -> %d",
                idx,
                len(self._steps),
                step_name,
                before_count,
                len(current),
            )
        return current

    def __len__(self) -> int:
        return len(self._steps)

    def __iter__(self) -> Iterator[ScheduleFilter]:
        return iter(self._steps)

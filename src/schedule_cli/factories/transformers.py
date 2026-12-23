"""Фабрики-замыкания для фильтрации и сборки конвейера расписания."""

from __future__ import annotations

import logging
from typing import Any, Callable

ScheduleItem = dict[str, Any]
ScheduleFilter = Callable[[list[ScheduleItem]], list[ScheduleItem]]

_logger = logging.getLogger("schedule_cli")


def create_day_filter(day: str) -> ScheduleFilter:
    """Возвращает фильтр занятий по дню недели (без учёта регистра и пробелов)."""
    target = day.strip().lower()

    def day_filter(items: list[ScheduleItem]) -> list[ScheduleItem]:
        if not target:
            return list(items)
        result = [item for item in items if str(item.get("day", "")).strip().lower() == target]
        _logger.debug("day_filter(%s): %d -> %d", day, len(items), len(result))
        return result

    day_filter.__name__ = f"day_filter({day})"
    return day_filter


def create_room_filter(room: str) -> ScheduleFilter:
    """Возвращает фильтр занятий по аудитории."""
    target = room.strip().lower()

    def room_filter(items: list[ScheduleItem]) -> list[ScheduleItem]:
        if not target:
            return list(items)
        result = [item for item in items if str(item.get("room", "")).strip().lower() == target]
        _logger.debug("room_filter(%s): %d -> %d", room, len(items), len(result))
        return result

    room_filter.__name__ = f"room_filter({room})"
    return room_filter


def create_duration_filter(min_minutes: int) -> ScheduleFilter:
    """Возвращает фильтр занятий с длительностью >= min_minutes."""
    if min_minutes < 0:
        raise ValueError("min_minutes не может быть отрицательным")

    def duration_filter(items: list[ScheduleItem]) -> list[ScheduleItem]:
        result = [
            item
            for item in items
            if int(item.get("duration_min", 0)) >= min_minutes
        ]
        _logger.debug("duration_filter(>=%d): %d -> %d", min_minutes, len(items), len(result))
        return result

    duration_filter.__name__ = f"duration_filter(>={min_minutes})"
    return duration_filter


def create_pipeline(*filters: ScheduleFilter) -> ScheduleFilter:
    """Собирает последовательный конвейер из переданных фильтров."""
    steps = list(filters)

    def pipeline_filter(items: list[ScheduleItem]) -> list[ScheduleItem]:
        current = list(items)
        for step in steps:
            current = step(current)
        return current

    pipeline_filter.__name__ = "create_pipeline"
    return pipeline_filter

"""Анализатор расписания с альтернативными конструкторами и историей операций."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Callable, Iterator

ScheduleItem = dict[str, Any]
ScheduleFilter = Callable[[list[ScheduleItem]], list[ScheduleItem]]


class ScheduleAnalyzer:
    """Хранит расписание, применяет фильтры и ведёт историю изменений."""

    def __init__(self, items: list[ScheduleItem] | None = None) -> None:
        self._items: list[ScheduleItem] = [dict(item) for item in (items or [])]
        self._history: list[str] = []

    @classmethod
    def from_items(cls, items: list[ScheduleItem]) -> ScheduleAnalyzer:
        """Альтернативный конструктор из готового списка словарей."""
        return cls(items=items)

    @classmethod
    def from_json_file(cls, path: Path) -> ScheduleAnalyzer:
        """Альтернативный конструктор: загружает расписание из JSON-файла."""
        raw_text = path.read_text(encoding="utf-8")
        data = json.loads(raw_text)
        if not isinstance(data, list) or not all(isinstance(row, dict) for row in data):
            raise ValueError("JSON расписания должен содержать список объектов (list[dict])")
        return cls(items=data)

    def __call__(self, filter_func: ScheduleFilter) -> list[ScheduleItem]:
        """Применяет фильтр к копии расписания и записывает шаг в историю."""
        filtered = [dict(item) for item in filter_func(self.items)]
        step_name = getattr(filter_func, "__name__", str(filter_func))
        self._history.append(step_name)
        self._items = filtered
        return self.items

    def __len__(self) -> int:
        return len(self._items)

    def __iter__(self) -> Iterator[ScheduleItem]:
        return iter(self.items)

    def __str__(self) -> str:
        total = len(self._items)
        preview = ", ".join(
            f"{item.get('day', '?')} {item.get('start', '?')} {item.get('title', '?')}"
            for item in self._items[:3]
        )
        suffix = f"; ещё {total - 3}" if total > 3 else ""
        return f"ScheduleAnalyzer(занятий={total}: {preview}{suffix})"

    @property
    def items(self) -> list[ScheduleItem]:
        """Возвращает защищённую копию списка занятий."""
        return [dict(item) for item in self._items]

    def history(self) -> list[str]:
        """Возвращает копию истории применённых фильтров."""
        return list(self._history)

    def stats(self) -> dict[str, Any]:
        """Считает сводную статистику по расписанию и выявляет конфликты слотов."""
        by_day: dict[str, int] = {}
        by_room: dict[str, int] = {}
        total_minutes = 0
        seen_slots: set[tuple[str, str, str]] = set()
        conflicts: list[dict[str, str]] = []

        for item in self._items:
            day = str(item.get("day", "unknown"))
            room = str(item.get("room", "unknown"))
            start = str(item.get("start", ""))
            duration = int(item.get("duration_min", 0))

            by_day[day] = by_day.get(day, 0) + 1
            by_room[room] = by_room.get(room, 0) + 1
            total_minutes += duration

            slot = (day, start, room)
            if slot in seen_slots:
                conflicts.append({"day": day, "start": start, "room": room})
            else:
                seen_slots.add(slot)

        count = len(self._items)
        avg_duration = round(total_minutes / count, 2) if count else 0.0
        return {
            "total_lessons": count,
            "total_minutes": total_minutes,
            "avg_duration_min": avg_duration,
            "by_day": by_day,
            "by_room": by_room,
            "conflicts_count": len(conflicts),
            "conflicts": conflicts,
        }

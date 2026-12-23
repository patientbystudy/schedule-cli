"""Тесты класса ScheduleAnalyzer и альтернативных конструкторов."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from schedule_cli.analyzers import ScheduleAnalyzer  # noqa: E402
from schedule_cli.factories import create_day_filter, create_room_filter  # noqa: E402


@pytest.fixture
def analyzer() -> ScheduleAnalyzer:
    items = [
        {"id": 1, "title": "Python", "day": "Mon", "start": "09:00", "room": "101", "duration_min": 90},
        {"id": 2, "title": "Math", "day": "Mon", "start": "09:00", "room": "101", "duration_min": 90},
        {"id": 3, "title": "SQL", "day": "Tue", "start": "11:00", "room": "202", "duration_min": 60},
    ]
    return ScheduleAnalyzer.from_items(items)


def test_analyzer_len_str_iter_and_history(analyzer: ScheduleAnalyzer) -> None:
    assert len(analyzer) == 3
    assert "ScheduleAnalyzer(" in str(analyzer)
    assert len(list(iter(analyzer))) == 3

    remaining = analyzer(create_day_filter("Mon"))
    assert len(remaining) == 2
    assert analyzer.history() == ["day_filter(Mon)"]


def test_analyzer_items_returns_copy(analyzer: ScheduleAnalyzer) -> None:
    snapshot = analyzer.items
    snapshot.clear()
    assert len(analyzer) == 3


def test_analyzer_from_json_file_and_stats(tmp_path: Path, analyzer: ScheduleAnalyzer) -> None:
    json_path = tmp_path / "schedule.json"
    json_path.write_text(json.dumps(analyzer.items), encoding="utf-8")

    loaded = ScheduleAnalyzer.from_json_file(json_path)
    stats = loaded.stats()
    assert stats["total_lessons"] == 3
    assert stats["conflicts_count"] == 1
    assert stats["by_room"]["101"] == 2


def test_analyzer_from_json_invalid_structure(tmp_path: Path) -> None:
    bad_file = tmp_path / "bad.json"
    bad_file.write_text('{"not": "a list"}', encoding="utf-8")

    with pytest.raises(ValueError):
        ScheduleAnalyzer.from_json_file(bad_file)


def test_analyzer_missing_keys_in_stats_do_not_crash() -> None:
    sparse = ScheduleAnalyzer.from_items([{"title": "Seminar"}])
    stats = sparse.stats()
    assert stats["total_lessons"] == 1
    assert stats["total_minutes"] == 0
    assert sparse.history() == []

    sparse(create_room_filter("999"))
    assert len(sparse) == 0

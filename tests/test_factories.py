"""Тесты фабрик-замыканий и сборки конвейера."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from schedule_cli.factories import (  # noqa: E402
    create_day_filter,
    create_duration_filter,
    create_pipeline,
    create_room_filter,
)


@pytest.fixture
def sample_schedule() -> list[dict[str, object]]:
    return [
        {"id": 1, "title": "Python", "day": "Mon", "start": "09:00", "room": "101", "duration_min": 90},
        {"id": 2, "title": "Algorithms", "day": "Mon", "start": "10:45", "room": "102", "duration_min": 60},
        {"id": 3, "title": "Databases", "day": "Tue", "start": "13:00", "room": "204", "duration_min": 120},
        {"id": 4, "title": "Networks", "day": "Wed", "start": "09:00", "room": "101", "duration_min": 45},
    ]


@pytest.mark.parametrize(
    "day,expected_ids",
    [
        ("Mon", [1, 2]),
        (" mon ", [1, 2]),
        ("Tue", [3]),
        ("Sun", []),
    ],
)
def test_day_filter_parametrized(sample_schedule, day: str, expected_ids: list[int]) -> None:
    flt = create_day_filter(day)
    result = flt(sample_schedule)
    assert [item["id"] for item in result] == expected_ids


def test_room_filter_selects_matching_room(sample_schedule) -> None:
    flt = create_room_filter("101")
    result = flt(sample_schedule)
    assert [item["title"] for item in result] == ["Python", "Networks"]


def test_duration_filter_boundary_inclusive(sample_schedule) -> None:
    flt = create_duration_filter(60)
    result = flt(sample_schedule)
    assert [item["id"] for item in result] == [1, 2, 3]


def test_duration_filter_negative_raises() -> None:
    with pytest.raises(ValueError):
        create_duration_filter(-10)


def test_factories_are_independent(sample_schedule) -> None:
    mon_filter = create_day_filter("Mon")
    tue_filter = create_day_filter("Tue")

    assert len(mon_filter(sample_schedule)) == 2
    assert len(tue_filter(sample_schedule)) == 1
    assert len(sample_schedule) == 4


def test_create_pipeline_applies_filters_in_order(sample_schedule) -> None:
    pipe = create_pipeline(create_day_filter("Mon"), create_duration_filter(90))
    result = pipe(sample_schedule)
    assert [item["id"] for item in result] == [1]


def test_empty_input_returns_empty_list() -> None:
    assert create_day_filter("Mon")([]) == []
    assert create_room_filter("101")([]) == []
    assert create_duration_filter(30)([]) == []

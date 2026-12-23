"""Пакет консольной утилиты управления расписанием."""

from schedule_cli.analyzers import ScheduleAnalyzer
from schedule_cli.decorators import count_calls, log_calls, measure_time
from schedule_cli.factories import (
    create_day_filter,
    create_duration_filter,
    create_pipeline,
    create_room_filter,
)
from schedule_cli.logger import setup_logging
from schedule_cli.pipeline import SchedulePipeline

__version__ = "0.1.0"

__all__ = [
    "ScheduleAnalyzer",
    "SchedulePipeline",
    "count_calls",
    "create_day_filter",
    "create_duration_filter",
    "create_pipeline",
    "create_room_filter",
    "log_calls",
    "measure_time",
    "setup_logging",
]

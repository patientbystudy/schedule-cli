"""CLI-точка входа для утилиты управления расписанием (schedule-cli)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from schedule_cli.analyzers import ScheduleAnalyzer  # noqa: E402
from schedule_cli.decorators import log_calls  # noqa: E402
from schedule_cli.factories import (  # noqa: E402
    ScheduleFilter,
    create_day_filter,
    create_duration_filter,
    create_room_filter,
)
from schedule_cli.logger import setup_logging  # noqa: E402
from schedule_cli.pipeline import SchedulePipeline  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="schedule-cli",
        description="Консольная утилита фильтрации, анализа и проверки расписания.",
    )
    parser.add_argument("--input", required=True, type=Path, help="Путь к входному JSON-файлу.")
    parser.add_argument("--output", required=True, type=Path, help="Путь к выходному JSON-файлу.")
    parser.add_argument(
        "--mode",
        required=True,
        choices=["process", "analyze", "stats"],
        help="Режим работы: process, analyze или stats.",
    )
    parser.add_argument("--day", default="", help="Фильтр по дню недели (например, Mon).")
    parser.add_argument("--room", default="", help="Фильтр по аудитории (например, 101).")
    parser.add_argument(
        "--min-duration",
        type=int,
        default=0,
        help="Минимальная длительность занятия в минутах.",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Включить подробный вывод (DEBUG) в консоль.",
    )
    parser.add_argument(
        "--log-file",
        type=Path,
        default=ROOT_DIR / "data" / "app.log",
        help="Путь к файлу журнала (по умолчанию data/app.log).",
    )
    return parser


def _collect_filters(args: argparse.Namespace) -> list[ScheduleFilter]:
    filters: list[ScheduleFilter] = []
    if args.day.strip():
        filters.append(create_day_filter(args.day))
    if args.room.strip():
        filters.append(create_room_filter(args.room))
    if args.min_duration > 0:
        filters.append(create_duration_filter(args.min_duration))
    return filters


@log_calls
def run_cli(args: argparse.Namespace) -> tuple[int, dict[str, Any]]:
    logger = setup_logging(args.log_file, verbose=args.verbose)
    logger.info("Старт schedule-cli: mode=%s, input=%s", args.mode, args.input)

    if not args.input.exists():
        logger.error("Входной файл не найден: %s", args.input)
        return 1, {}

    try:
        analyzer = ScheduleAnalyzer.from_json_file(args.input)
    except (json.JSONDecodeError, ValueError, OSError) as exc:
        logger.error("Ошибка чтения или валидации входных данных: %s", exc)
        return 2, {}

    if not analyzer.items:
        logger.warning("Входной файл пуст: %s", args.input)

    filters = _collect_filters(args)

    if args.mode == "process":
        pipeline = SchedulePipeline(filters)
        result_items = pipeline.process(analyzer.items)
        payload: dict[str, Any] = {
            "mode": "process",
            "count": len(result_items),
            "items": result_items,
        }
    elif args.mode == "analyze":
        for step in filters:
            analyzer(step)
        logger.info("Состояние анализатора: %s", str(analyzer))
        payload = {
            "mode": "analyze",
            "count": len(analyzer),
            "history": analyzer.history(),
            "items": analyzer.items,
        }
    else:  # stats
        for step in filters:
            analyzer(step)
        payload = analyzer.stats()
        payload["mode"] = "stats"

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    logger.info("Результат сохранён в %s", args.output)
    return 0, payload


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.min_duration < 0:
        logger = setup_logging(args.log_file, verbose=args.verbose)
        logger.error("Аргумент --min-duration не может быть отрицательным: %d", args.min_duration)
        return 2

    try:
        code, _ = run_cli(args)
        return code
    except Exception as exc:  # noqa: BLE001
        logger = setup_logging(args.log_file, verbose=args.verbose)
        logger.error("Непредвиденная ошибка: %s", exc)
        return 3


if __name__ == "__main__":
    sys.exit(main())

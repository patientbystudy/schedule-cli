"""Тесты конвейера SchedulePipeline и кодов выхода CLI."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import main as cli_main  # noqa: E402
from schedule_cli.factories import create_day_filter, create_room_filter  # noqa: E402
from schedule_cli.pipeline import SchedulePipeline  # noqa: E402


def test_pipeline_process_len_and_iter() -> None:
    items = [
        {"title": "A", "day": "Mon", "room": "101", "duration_min": 90},
        {"title": "B", "day": "Tue", "room": "101", "duration_min": 90},
    ]
    pipe = SchedulePipeline([create_day_filter("Mon"), create_room_filter("101")])

    assert len(pipe) == 2
    assert len(list(iter(pipe))) == 2

    processed = pipe.process(items)
    assert len(processed) == 1
    assert processed[0]["title"] == "A"
    assert items[0]["title"] == "A"


def test_cli_exit_codes_and_modes(tmp_path: Path) -> None:
    log_path = tmp_path / "app.log"
    out_path = tmp_path / "out.json"

    # Несуществующий файл -> код 1
    code_missing = cli_main.main(
        ["--input", str(tmp_path / "nope.json"), "--output", str(out_path), "--mode", "process", "--log-file", str(log_path)]
    )
    assert code_missing == 1

    # Невалидный JSON -> код 2
    bad_json = tmp_path / "bad.json"
    bad_json.write_text("{broken", encoding="utf-8")
    code_bad = cli_main.main(
        ["--input", str(bad_json), "--output", str(out_path), "--mode", "analyze", "--log-file", str(log_path)]
    )
    assert code_bad == 2

    # Валидный запуск stats -> код 0
    good_json = tmp_path / "good.json"
    good_json.write_text(
        json.dumps([{"title": "Python", "day": "Mon", "start": "09:00", "room": "101", "duration_min": 90}]),
        encoding="utf-8",
    )
    code_ok = cli_main.main(
        [
            "--input",
            str(good_json),
            "--output",
            str(out_path),
            "--mode",
            "stats",
            "--day",
            "Mon",
            "-v",
            "--log-file",
            str(log_path),
        ]
    )
    assert code_ok == 0
    saved = json.loads(out_path.read_text(encoding="utf-8"))
    assert saved["total_lessons"] == 1

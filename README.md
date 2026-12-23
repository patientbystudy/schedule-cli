# schedule-cli

Консольная утилита для обработки, фильтрации и анализа учебного расписания.
Входные и выходные данные хранятся в формате JSON (`list[dict]`).

## Структура проекта

- `main.py` — точка входа CLI (`argparse`), обработка исключений и кодов возврата.
- `src/schedule_cli/logger.py` — настройка логирования в консоль и `data/app.log`.
- `src/schedule_cli/factories/transformers.py` — фабрики фильтров и преобразователей записей.
- `src/schedule_cli/decorators/tools.py` — декораторы для замера времени и валидации.
- `src/schedule_cli/analyzers/analyzer.py` — расчет статистики и поиск накладок.
- `src/schedule_cli/pipeline/processor.py` — конвейер загрузки, обработки и сохранения.
- `tests/` — модульные тесты (`pytest`).
- `data/input.json` — пример входного файла с расписанием.

## Использование CLI

Базовый запуск:

    python3 main.py --input data/input.json --output data/output.json --mode process

### Режимы работы (`--mode`)

- `process` — фильтрация и нормализация записей с сохранением в `--output`.
- `analyze` — проверка расписания на конфликты аудиторий и преподавателей.
- `stats` — вывод сводной статистики по нагрузке, дням и длительности занятий.

### Параметры и флаги

- `--input` — путь к входному JSON-файлу (по умолчанию `data/input.json`).
- `--output` — путь для сохранения результата в режиме `process`.
- `--mode` — режим работы: `process`, `analyze` или `stats`.
- `--day` — фильтр по дню недели (например, `Monday`).
- `--room` — фильтр по номеру аудитории.
- `--min-duration` — минимальная длительность занятия в минутах.
- `-v`, `--verbose` — подробный вывод отладочных логов в консоль.
- `--log-file` — путь к файлу логов (по умолчанию `data/app.log`, режим append).

### Коды возврата

- `0` — успешное выполнение.
- `1` — ошибка чтения/записи файлов или невалидный JSON.
- `2` — ошибка аргументов командной строки или параметров фильтрации.
- `3` — внутренняя ошибка обработки данных.

## Логирование

В модулях пакета `src/schedule_cli/` не используется `print()`.
Все события пишутся через стандартный модуль `logging` одновременно
в стандартный поток вывода и в файл `data/app.log` (дозапись).

## Тестирование и покрытие

Запуск тестов:

    pytest -v

Замер покрытия кода тестами:

    pytest --cov=src --cov=main --cov-report=term-missing

## Профилирование

Профилирование времени вызовов функций через `cProfile`:

    python3 -m cProfile -s tottime main.py --input data/input.json --mode analyze

Точечный замер производительности через `timeit`:

    python3 -m timeit -s "import json; from src.schedule_cli.analyzers.analyzer import analyze_schedule; data = json.load(open('data/input.json'))" "analyze_schedule(data)"

# Итоговый проект: `schedule-cli`

> Разработка профессиональной консольной утилиты (с GUI-оболочкой `app.py`)  
> Курс «Программирование на Python» (1 семестр)

---

## 1. Титульная часть

| Поле | Значение |
|---|---|
| Название проекта | `schedule-cli` — Система управления расписанием |
| Предметная область | Тема №7: Система управления расписанием |
| Автор | `Вихарев Игнат` |
| Группа | `ИТ-5` |
| Репозиторий | https://github.com/patientbystudy/schedule-cli |
| Дата сдачи | 2026-12-23 |
| Версия | 1.0.0 |

---

## 2. Описание предметной области

### 2.1. Что делает проект

`schedule-cli` — консольное приложение (дополненное оконной оболочкой `app.py` на `tkinter`) для автоматизации работы с учебным расписанием. Утилита позволяет отбирать занятия по дню недели, аудитории и минимальной длительности, выявлять временные пересечения в одной аудитории и формировать сводную статистику по нагрузке.

### 2.2. Какие данные обрабатываются

| Поле | Тип | Описание |
|---|---|---|
| `subject` | `str` | Название учебного предмета |
| `day` | `str` | День недели (например, `Mon`, `Tue`) |
| `start_time` | `str` | Время начала занятия (`HH:MM`) |
| `duration` | `int` | Длительность занятия в минутах |
| `room` | `str` | Номер или название аудитории |
| `teacher` | `str` | ФИО / фамилия преподавателя |

Формат входного файла: `.json` (`list[dict]`).  
Обоснование выбора формата: каждая запись расписания содержит несколько разнотипных полей (строки и числа), поэтому JSON обеспечивает наглядную структуру и удобную сериализацию стандартными средствами Python.

### 2.3. Пример входных данных

```json
[
  {
    "subject": "Python",
    "day": "Mon",
    "start_time": "09:00",
    "duration": 90,
    "room": "101",
    "teacher": "Ivanov"
  },
  {
    "subject": "Algorithms",
    "day": "Mon",
    "start_time": "10:45",
    "duration": 90,
    "room": "101",
    "teacher": "Petrov"
  }
]
```

---

## 3. Архитектура проекта

### 3.1. Структура каталогов

```text
schedule-cli/
├── README.md
├── REPORT.md
├── LICENSE
├── requirements.txt
├── .gitignore
├── main.py              # CLI-точка входа
├── app.py               # GUI-обёртка на tkinter
├── data/
│   ├── input.json
│   ├── output.json      # в .gitignore
│   └── app.log          # в .gitignore
├── src/
│   └── schedule_cli/
│       ├── __init__.py
│       ├── factories/
│       │   ├── __init__.py
│       │   └── transformers.py
│       ├── decorators/
│       │   ├── __init__.py
│       │   └── tools.py
│       ├── analyzers/
│       │   ├── __init__.py
│       │   └── analyzer.py
│       ├── pipeline/
│       │   ├── __init__.py
│       │   └── processor.py
│       └── logger.py
├── tests/
│   ├── __init__.py
│   ├── test_factories.py
│   ├── test_decorators.py
│   ├── test_analyzers.py
│   └── test_pipeline.py
└── examples/
    └── demo_usage.sh
```

### 3.2. Описание модулей

| Модуль | Назначение | Связь с ЛР |
|---|---|:---:|
| `factories/` | Фабрики-замыкания для фильтрации и трансформации расписания | ЛР 8 |
| `decorators/` | Декораторы для логирования, подсчёта вызовов и замера времени | ЛР 8 |
| `analyzers/` | Класс `ScheduleAnalyzer` с магическими методами и `@classmethod` | ЛР 7, 9 |
| `pipeline/` | Класс-конвейер последовательной обработки JSON | ЛР 8 |
| `logger.py` | Единая настройка `logging` (консоль + `data/app.log` в режиме `append`) | ЛР 11 |
| `main.py` | Парсинг аргументов `argparse`, маппинг исключений на коды выхода | ЛР 10 |
| `app.py` | Графическая оболочка (`tkinter`), вызывающая `main.py` без дублирования логики | Дополнительно |
| `tests/` | Модульные тесты `pytest` | ЛР 12 |

### 3.3. Аргументы CLI

| Аргумент | Короткий | Тип | Назначение |
|---|:---:|---|---|
| `--input` | `-i` | `str` | Путь к входному JSON-файлу |
| `--output` | `-o` | `str` | Путь к выходному JSON-файлу |
| `--mode` | `-m` | `str` | Режим работы (`process` / `analyze` / `stats`) |
| `--day` | — | `str` | Фильтр по дню недели (например, `Mon`) |
| `--room` | — | `str` | Фильтр по аудитории (например, `101`) |
| `--min-duration` | — | `int` | Минимальная длительность занятия (в минутах) |
| `--verbose` | `-v` | флаг | Подробный вывод (`DEBUG`) в консоль |
| `--log-file` | — | `str` | Путь к файлу журнала (по умолчанию `data/app.log`) |

---

## 4. Результаты тестирования

### 4.1. Сводка тестов

| Показатель | Значение |
|---|:---:|
| Всего тестов | 21 |
| Пройдено | 21 |
| Провалено | 0 |
| Покрытие кода | **94%** |

### 4.2. Вывод запуска тестов (чистый клон)

```text
$ python3 -m pytest tests/ -q
.....................
21 passed in 0.05s
```

### 4.3. Детализация покрытия по модулям

- `src/schedule_cli/logger.py` — **100%**
- `src/schedule_cli/decorators/tools.py` — **100%**
- `src/schedule_cli/analyzers/analyzer.py` — **100%**
- `src/schedule_cli/pipeline/processor.py` — **100%**
- `src/schedule_cli/factories/transformers.py` — **95%**
- `main.py` — **77%** (непокрытые строки относятся к блоку `if __name__ == "__main__":` и редким системным исключениям ввода-вывода).

---

## 5. Результаты профилирования

### 5.1. Профилирование через `cProfile`

Команда запуска:

```bash
python3 -m cProfile -s tottime main.py --input data/input.json --output data/output.json --mode analyze | head -n 20
```

Итоговые показатели:
- Общее время выполнения: `0.030` сек.
- Количество вызовов функций: `35671` calls (`34711` primitive calls).

Топ-5 функций по `tottime`:

| Функция | Вызовов (`ncalls`) | `tottime` (сек) | `cumtime` (сек) |
|---|:---:|:---:|:---:|
| `{built-in method marshal.loads}` | `38` | `0.004` | `0.004` |
| `{built-in method builtins.exec}` | `45/1` | `0.002` | `0.030` |
| `{built-in method builtins.__build_class__}` | `174/172` | `0.002` | `0.007` |
| `importlib._bootstrap_external:1357(find_spec)` | `159` | `0.001` | `0.003` |
| `{built-in method posix.stat}` | `335` | `0.001` | `0.001` |

### 5.2. Профилирование через `timeit`

Команда запуска:

```bash
PYTHONPATH=src python3 -m timeit -n 1000 -r 5 \
  -s "from pathlib import Path; from schedule_cli.analyzers import ScheduleAnalyzer; a = ScheduleAnalyzer.from_json_file(Path('data/input.json'))" \
  "a.stats()"
```

| Функция | Параметры замера | Результат |
|---|---|---|
| `ScheduleAnalyzer.stats()` | `1000 loops, best of 5` | `1.21` мкс на цикл |

### 5.3. Сравнение режимов работы

| Режим | Время выполнения (сек) |
|---|:---:|
| `process` | `0.0494` (`49.4` мс) |
| `analyze` | `0.0490` (`49.0` мс) |
| `stats` | `0.0512` (`51.2` мс) |

### 5.4. Узкое место и рекомендация по оптимизации

На малых наборах данных основное время работы утилиты (`0.030` с) уходит на импорт стандартных модулей Python (`marshal.loads`, `builtins.exec`, `find_spec`), а не на бизнес-логику (`stats()` выполняется за `1.21` мкс).

При росте числа записей в расписании попарное сравнение интервалов для поиска накладок имеет квадратичную сложность $O(N^2)$. **Рекомендация:** предварительно группировать занятия по ключу `(day, room)` и сортировать их по времени начала. Это снизит сложность поиска конфликтов до $O(N \log N)$ за счёт однократного прохода по соседним интервалам.

---

## 6. Выводы

### 6.1. Что удалось
- Разработана модульная консольная утилита `schedule-cli` с чётким разделением на CLI-слой и пакет `src/schedule_cli/`.
- Добавлена графическая оболочка `app.py` на `tkinter` для удобного запуска и просмотра результатов без ввода команд вручную.
- Реализованы фабрики-замыкания, декораторы, класс-анализатор `ScheduleAnalyzer`, конвейер обработки и централизованное логирование.
- Написан набор из **21 модульного теста** с общим покрытием **94%**.
- Репозиторий опубликован на GitHub с соблюдением Conventional Commits и `feature/*`-веток, слитых в `main` через `git merge --no-ff`.
- Проверена воспроизводимость через чистый клон в `/tmp/check-repo`.

### 6.2. Что не удалось / возникшие трудности
- На этапе настройки Git пришлось перенести `.git` из домашней директории `~` внутрь `~/schedule-cli` и заново собрать историю коммитов.

### 6.3. Что можно улучшить в будущем
- Оптимизировать поиск временных конфликтов до $O(N \log N)$ через группировку по `(day, room)` и сортировку.
- Добавить поддержку формата CSV на вход и настроить CI/CD через GitHub Actions.

---

## Приложение А. Примеры запуска

```bash
# Графическое приложение (GUI)
python3 app.py

# Консольный режим (CLI)
python3 main.py --input data/input.json --output data/output.json --mode process --day Mon --room 101
python3 main.py --input data/input.json --output data/output.json --mode process --min-duration 90
python3 main.py --input data/input.json --output data/output.json --mode analyze
python3 main.py --input data/input.json --output data/output.json --mode stats --verbose
```

## Приложение Б. Пример содержимого `data/app.log`

```text
[2026-12-23 14:17:17] [INFO] Старт schedule-cli: mode=analyze, input=data/input.json
[2026-12-23 14:17:17] [INFO] Состояние анализатора: ScheduleAnalyzer(занятий=4: Mon 09:00 Python, Mon 10:45 Algorithms, Tue 13:00 Databases; ещё 1)
[2026-12-23 14:17:17] [INFO] Результат сохранён в data/output.json
```

## Приложение В. История коммитов

```text
*   483e0ca (HEAD -> main) Merge branch 'feature/tests'
|\
| * f049045 (feature/tests) test: add pytest suite with 94 percent coverage
|/
*   4ac7ac2 Merge branch 'feature/core-cli'
|\
| * 891a301 (feature/core-cli) feat: implement analyzer, pipeline and CLI entry point
| * 8d63bad feat: add logger, factories and decorators
|/
* 6952396 docs: add README and project report
* 92265a9 chore: initialize schedule-cli repository
```

---

*Отчёт подготовлен в рамках итогового проекта курса «Программирование на Python».*

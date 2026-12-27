# schedule-cli

Консольная утилита (с графической оболочкой `app.py`) для фильтрации, анализа и проверки учебного расписания (Тема №7, ИКМ по дисциплине «Программирование на Python», 1 семестр).

- **Репозиторий:** https://github.com/patientbystudy/schedule-cli
- **Автор:** `Вихарев Игнат`
- **Группа:** `ИТ-5`
- **Формат данных:** JSON (`list[dict]`)

---

## 1. Описание и возможности

Утилита автоматизирует работу с учебным расписанием в формате JSON:
- **Фильтрация (`process`)**: отбор занятий по дню недели, аудитории и минимальной длительности.
- **Анализ (`analyze`)**: поиск пересечений занятий по времени в одной аудитории.
- **Статистика (`stats`)**: подсчёт общей и средней нагрузки, группировка по параметрам.
- **Графический интерфейс (`app.py`)**: оконная обёртка на `tkinter`, позволяющая выбирать файлы, задавать фильтры, запускать нужный режим и просматривать результат без ввода команд в терминале.

---

## 2. Структура проекта

```text
schedule-cli/
├── README.md
├── REPORT.md
├── LICENSE
├── requirements.txt
├── .gitignore
├── main.py                 # CLI-точка входа
├── app.py                  # GUI-обёртка на tkinter
├── data/
│   ├── input.json          # пример входного расписания (в Git)
│   ├── output.json         # результат работы (в .gitignore)
│   └── app.log             # журнал работы (в .gitignore)
├── src/
│   └── schedule_cli/
│       ├── __init__.py
│       ├── logger.py       # настройка логирования (консоль + файл)
│       ├── factories/
│       │   ├── __init__.py
│       │   └── transformers.py
│       ├── decorators/
│       │   ├── __init__.py
│       │   └── tools.py
│       ├── analyzers/
│       │   ├── __init__.py
│       │   └── analyzer.py
│       └── pipeline/
│           ├── __init__.py
│           └── processor.py
├── tests/
│   ├── __init__.py
│   ├── test_factories.py
│   ├── test_decorators.py
│   ├── test_analyzers.py
│   └── test_pipeline.py
└── examples/
    └── demo_usage.sh
```

---

## 3. Формат входного файла

Входной файл (`data/input.json`) представляет собой JSON-массив словарей:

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

## 4. Аргументы CLI

| Аргумент | Короткий | Тип | Обязательный | Описание |
|---|:---:|:---:|:---:|---|
| `--input` | `-i` | `str` | Да | Путь к входному JSON-файлу |
| `--output` | `-o` | `str` | Да | Путь к выходному JSON-файлу |
| `--mode` | `-m` | `str` | Да | Режим работы: `process`, `analyze`, `stats` |
| `--day` | — | `str` | Нет | Фильтр по дню недели (например, `Mon`) |
| `--room` | — | `str` | Нет | Фильтр по аудитории (например, `101`) |
| `--min-duration` | — | `int` | Нет | Минимальная длительность занятия в минутах |
| `--verbose` | `-v` | flag | Нет | Подробный вывод (`DEBUG`) в консоль |
| `--log-file` | — | `str` | Нет | Путь к файлу журнала (по умолчанию `data/app.log`) |

**Коды возврата ОС:**
- `0` — успешное выполнение;
- `1` — ошибка чтения/записи файла;
- `2` — невалидный JSON или аргументы CLI;
- `3` — внутренняя ошибка обработки.

---

## 5. Примеры запуска

### Графическое приложение (GUI)

```bash
# Запуск оконного приложения на tkinter
python3 app.py
```

*(Если на Linux/Ubuntu отсутствует `tkinter`, установите пакет: `sudo apt update && sudo apt install -y python3-tk`.)*

### Командная строка (CLI)

```bash
# 1. Фильтрация занятий по дню недели и аудитории
python3 main.py --input data/input.json --output data/output.json --mode process --day Mon --room 101

# 2. Фильтрация по минимальной длительности
python3 main.py --input data/input.json --output data/output.json --mode process --min-duration 90

# 3. Анализ расписания и поиск накладок
python3 main.py --input data/input.json --output data/output.json --mode analyze

# 4. Расчёт статистики с подробным логированием
python3 main.py --input data/input.json --output data/output.json --mode stats --verbose
```

---

## 6. Тестирование и профилирование

```bash
# Запуск модульных тестов
python3 -m pytest tests/ -v

# Проверка покрытия кода (coverage)
python3 -m pytest tests/ --cov=src --cov=main --cov-report=term-missing

# Профилирование cProfile
python3 -m cProfile -s tottime main.py --input data/input.json --output data/output.json --mode analyze | head -n 20

# Микробенчмарк timeit
PYTHONPATH=src python3 -m timeit -n 1000 -r 5 \
  -s "from pathlib import Path; from schedule_cli.analyzers import ScheduleAnalyzer; a = ScheduleAnalyzer.from_json_file(Path('data/input.json'))" \
  "a.stats()"
```

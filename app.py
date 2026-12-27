"""GUI-обёртка (app.py) для консольной утилиты schedule-cli."""

import json
import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, scrolledtext, ttk


BASE_DIR = Path(__file__).resolve().parent
MAIN_PY = BASE_DIR / "main.py"
DEFAULT_INPUT = BASE_DIR / "data" / "input.json"
DEFAULT_OUTPUT = BASE_DIR / "data" / "output.json"


class ScheduleApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("schedule-cli — Анализ расписания")
        self.root.geometry("760x560")
        self.root.minsize(640, 460)

        self.input_var = tk.StringVar(value=str(DEFAULT_INPUT))
        self.output_var = tk.StringVar(value=str(DEFAULT_OUTPUT))
        self.mode_var = tk.StringVar(value="analyze")
        self.day_var = tk.StringVar()
        self.room_var = tk.StringVar()
        self.min_dur_var = tk.StringVar()
        self.verbose_var = tk.BooleanVar(value=False)

        self._build_ui()

    def _build_ui(self) -> None:
        pad = {"padx": 8, "pady": 4}
        frame = ttk.Frame(self.root, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)

        # Файлы
        file_box = ttk.LabelFrame(frame, text="Файлы данных", padding=8)
        file_box.pack(fill=tk.X, **pad)
        file_box.columnconfigure(1, weight=1)

        ttk.Label(file_box, text="Входной JSON:").grid(row=0, column=0, sticky=tk.W)
        ttk.Entry(file_box, textvariable=self.input_var).grid(row=0, column=1, sticky=tk.EW, padx=6)
        ttk.Button(file_box, text="Обзор...", command=self._choose_input).grid(row=0, column=2)

        ttk.Label(file_box, text="Выходной JSON:").grid(row=1, column=0, sticky=tk.W, pady=(6, 0))
        ttk.Entry(file_box, textvariable=self.output_var).grid(row=1, column=1, sticky=tk.EW, padx=6, pady=(6, 0))
        ttk.Button(file_box, text="Обзор...", command=self._choose_output).grid(row=1, column=2, pady=(6, 0))

        # Параметры
        opt_box = ttk.LabelFrame(frame, text="Параметры запуска", padding=8)
        opt_box.pack(fill=tk.X, **pad)

        ttk.Label(opt_box, text="Режим:").grid(row=0, column=0, sticky=tk.W)
        mode_cb = ttk.Combobox(
            opt_box,
            textvariable=self.mode_var,
            values=("process", "analyze", "stats"),
            state="readonly",
            width=12,
        )
        mode_cb.grid(row=0, column=1, sticky=tk.W, padx=(6, 16))

        ttk.Label(opt_box, text="День (Mon):").grid(row=0, column=2, sticky=tk.W)
        ttk.Entry(opt_box, textvariable=self.day_var, width=8).grid(row=0, column=3, sticky=tk.W, padx=(6, 16))

        ttk.Label(opt_box, text="Аудитория:").grid(row=0, column=4, sticky=tk.W)
        ttk.Entry(opt_box, textvariable=self.room_var, width=8).grid(row=0, column=5, sticky=tk.W, padx=(6, 16))

        ttk.Label(opt_box, text="Мин. длит.:").grid(row=1, column=0, sticky=tk.W, pady=(6, 0))
        ttk.Entry(opt_box, textvariable=self.min_dur_var, width=10).grid(row=1, column=1, sticky=tk.W, padx=(6, 16), pady=(6, 0))

        ttk.Checkbutton(
            opt_box,
            text="Подробные логи (--verbose / DEBUG)",
            variable=self.verbose_var,
        ).grid(row=1, column=2, columnspan=4, sticky=tk.W, pady=(6, 0))

        # Кнопки
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, **pad)
        ttk.Button(btn_frame, text="Запустить", command=self._run_cli).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(btn_frame, text="Показать output.json", command=self._show_output).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(btn_frame, text="Очистить вывод", command=lambda: self.log_text.delete("1.0", tk.END)).pack(side=tk.LEFT)

        # Вывод
        out_box = ttk.LabelFrame(frame, text="Результат и журнал", padding=6)
        out_box.pack(fill=tk.BOTH, expand=True, **pad)
        self.log_text = scrolledtext.ScrolledText(out_box, wrap=tk.WORD, font=("Monospace", 10))
        self.log_text.pack(fill=tk.BOTH, expand=True)

    def _choose_input(self) -> None:
        path = filedialog.askopenfilename(
            title="Выберите входной JSON-файл",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
        )
        if path:
            self.input_var.set(path)

    def _choose_output(self) -> None:
        path = filedialog.asksaveasfilename(
            title="Куда сохранить результат",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
        )
        if path:
            self.output_var.set(path)

    def _append(self, text: str) -> None:
        self.log_text.insert(tk.END, text + "\n")
        self.log_text.see(tk.END)

    def _run_cli(self) -> None:
        cmd = [
            sys.executable,
            str(MAIN_PY),
            "--input",
            self.input_var.get().strip(),
            "--output",
            self.output_var.get().strip(),
            "--mode",
            self.mode_var.get(),
        ]
        if self.day_var.get().strip():
            cmd.extend(["--day", self.day_var.get().strip()])
        if self.room_var.get().strip():
            cmd.extend(["--room", self.room_var.get().strip()])
        if self.min_dur_var.get().strip():
            cmd.extend(["--min-duration", self.min_dur_var.get().strip()])
        if self.verbose_var.get():
            cmd.append("--verbose")

        self.log_text.delete("1.0", tk.END)
        self._append("$ " + " ".join(cmd))
        self._append("-" * 60)

        try:
            proc = subprocess.run(cmd, cwd=BASE_DIR, capture_output=True, text=True)
        except OSError as exc:
            messagebox.showerror("Ошибка запуска", str(exc))
            return

        if proc.stdout.strip():
            self._append(proc.stdout.strip())
        if proc.stderr.strip():
            self._append(proc.stderr.strip())
        self._append("-" * 60)
        self._append(f"Код возврата: {proc.returncode}")

    def _show_output(self) -> None:
        out_path = Path(self.output_var.get().strip())
        if not out_path.exists():
            messagebox.showinfo("Файл не найден", f"Файл ещё не создан:\n{out_path}")
            return
        try:
            data = json.loads(out_path.read_text(encoding="utf-8"))
            self.log_text.delete("1.0", tk.END)
            self._append(json.dumps(data, ensure_ascii=False, indent=2))
        except Exception as exc:
            messagebox.showerror("Ошибка чтения", str(exc))


def main() -> None:
    root = tk.Tk()
    ScheduleApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Графическая оболочка для clean_csv.py
"""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path
import sys

# Импортируем логику из твоего скрипта
try:
    from clean_csv import clean_file
except ImportError:
    messagebox.showerror("Ошибка", "Не найден файл clean_csv.py рядом с программой")
    sys.exit(1)


class CleanCSVApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Очистка CSV")
        self.geometry("420x380")
        self.resizable(False, False)
        self.configure(bg="#5a5a5a")          # цвет фона как на фото

        # Переменные
        self.sep_var = tk.StringVar(value="|")   # по умолчанию |
        self.output_name = None

        self.create_widgets()

    def create_widgets(self):
        # --- Кнопки ---
        btn_style = {
            "font": ("Arial", 14, "bold"),
            "fg": "white",
            "bg": "#1a1a1a",
            "activebackground": "#333333",
            "activeforeground": "white",
            "relief": "solid",
            "bd": 2,
            "highlightbackground": "white",
            "highlightthickness": 1,
            "width": 22,
            "height": 1,
            "cursor": "hand2"
        }

        frame_btns = tk.Frame(self, bg="#5a5a5a")
        frame_btns.pack(pady=(40, 20))

        tk.Button(
            frame_btns,
            text="Один файл?",
            command=self.one_file,
            **btn_style
        ).pack(pady=8)

        tk.Button(
            frame_btns,
            text="Указать имя",
            command=self.one_file_with_name,
            **btn_style
        ).pack(pady=8)

        tk.Button(
            frame_btns,
            text="Несколько файлов?",
            command=self.multi_files,
            **btn_style
        ).pack(pady=8)

        # --- Разделитель ---
        frame_sep = tk.Frame(self, bg="#5a5a5a")
        frame_sep.pack(pady=30)

        tk.Label(
            frame_sep,
            text="Тип разделителя:",
            font=("Arial", 13),
            fg="white",
            bg="#5a5a5a"
        ).pack(side="left", padx=(0, 15))

        # Чекбоксы (взаимоисключающие)
        self.cb_pipe = tk.Checkbutton(
            frame_sep,
            text="|",
            variable=self.sep_var,
            onvalue="|",
            offvalue="",
            font=("Arial", 14, "bold"),
            fg="white",
            bg="#5a5a5a",
            selectcolor="#333333",
            activebackground="#5a5a5a",
            activeforeground="white",
            command=lambda: self.sep_var.set("|")
        )
        self.cb_pipe.pack(side="left", padx=8)

        self.cb_semi = tk.Checkbutton(
            frame_sep,
            text=";",
            variable=self.sep_var,
            onvalue=";",
            offvalue="",
            font=("Arial", 14, "bold"),
            fg="white",
            bg="#5a5a5a",
            selectcolor="#333333",
            activebackground="#5a5a5a",
            activeforeground="white",
            command=lambda: self.sep_var.set(";")
        )
        self.cb_semi.pack(side="left", padx=8)

        # Сразу ставим галочку на |
        self.cb_pipe.select()

        # --- Статус ---
        self.status = tk.Label(
            self,
            text="",
            font=("Arial", 10),
            fg="#cccccc",
            bg="#5a5a5a",
            wraplength=380
        )
        self.status.pack(pady=15)

    # ================== Логика кнопок ==================

    def one_file(self):
        """Один файл → результат *_cleaned.csv"""
        path = filedialog.askopenfilename(
            title="Выберите CSV файл",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if not path:
            return

        self.run_clean([Path(path)])

    def one_file_with_name(self):
        """Один файл + указать имя результата"""
        path = filedialog.askopenfilename(
            title="Выберите CSV файл",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if not path:
            return

        # Спрашиваем имя выходного файла
        out_path = filedialog.asksaveasfilename(
            title="Сохранить результат как",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile=Path(path).stem + "_cleaned.csv"
        )
        if not out_path:
            return

        self.run_clean([Path(path)], output=Path(out_path))

    def multi_files(self):
        """Несколько файлов сразу"""
        paths = filedialog.askopenfilenames(
            title="Выберите несколько CSV файлов",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if not paths:
            return

        self.run_clean([Path(p) for p in paths])

    def run_clean(self, files: list[Path], output: Path = None):
        sep = self.sep_var.get() or "|"
        success = 0
        errors = []

        for f in files:
            try:
                # Если указан output — только для одного файла
                out = output if (output and len(files) == 1) else None
                result = clean_file(f, out, sep=sep)
                success += 1
            except Exception as e:
                errors.append(f"{f.name}: {e}")

        if success:
            msg = f"Успешно обработано: {success} файл(ов)"
            if output:
                msg += f"\nСохранено → {output.name}"
            self.status.config(text=msg, fg="#90EE90")
            messagebox.showinfo("Готово", msg)
        else:
            self.status.config(text="Ошибки при обработке", fg="#FF6B6B")

        if errors:
            messagebox.showerror("Ошибки", "\n".join(errors))


if __name__ == "__main__":
    app = CleanCSVApp()
    app.mainloop()
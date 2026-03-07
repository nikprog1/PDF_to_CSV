"""
Минимальное Tkinter-приложение PDF → CSV.

Функции:
- загрузка PDF;
- предпросмотр распознанных строк (CSV-представление);
- сохранение результата в CSV.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import filedialog, messagebox, ttk, simpledialog
from pathlib import Path
from typing import Optional

from mini_pdf_app.core import extract_rows, save_csv
from app.core.pdf_io import PdfPasswordCancelled


class PdfCsvApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("PDF → CSV (банковские выписки)")
        self.geometry("1400x650")
        self.minsize(800, 400)

        self.pdf_path: Optional[Path] = None
        self.rows = []

        self._create_widgets()

    # ────────────────────────── UI setup ──────────────────────────
    def _create_widgets(self) -> None:
        top_frame = ttk.Frame(self)
        top_frame.pack(side=tk.TOP, fill=tk.X, padx=8, pady=8)

        btn_open = ttk.Button(top_frame, text="Открыть PDF…", command=self.on_open_pdf)
        btn_open.pack(side=tk.LEFT)

        ttk.Label(top_frame, text="Колонки (опц.):").pack(side=tk.LEFT, padx=(12, 4))
        self.columns_var = tk.StringVar()
        entry_cols = ttk.Entry(top_frame, textvariable=self.columns_var, width=5)
        entry_cols.pack(side=tk.LEFT)

        ttk.Label(top_frame, text="Gap (опц.):").pack(side=tk.LEFT, padx=(12, 4))
        self.gap_var = tk.StringVar(value="3")
        entry_gap = ttk.Entry(top_frame, textvariable=self.gap_var, width=4)
        entry_gap.pack(side=tk.LEFT)
        ttk.Label(top_frame, text="(меньше = больше колонок)", font=("", 8)).pack(side=tk.LEFT, padx=(2, 0))

        btn_save = ttk.Button(top_frame, text="Сохранить CSV…", command=self.on_save_csv)
        btn_save.pack(side=tk.LEFT, padx=(12, 0))

        # Область предпросмотра
        preview_frame = ttk.Frame(self)
        preview_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=8, pady=(0, 8))

        self.tree = ttk.Treeview(preview_frame, show="headings")
        vsb = ttk.Scrollbar(preview_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(preview_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        preview_frame.rowconfigure(0, weight=1)
        preview_frame.columnconfigure(0, weight=1)

    # ────────────────────────── Helpers ──────────────────────────
    def _parse_columns(self) -> Optional[int]:
        raw = (self.columns_var.get() or "").strip()
        if not raw:
            return None
        try:
            value = int(raw)
            return value if value > 0 else None
        except ValueError:
            messagebox.showwarning(
                "Неверное значение",
                "Число колонок должно быть целым положительным числом.",
                parent=self,
            )
            return None

    def _parse_gap(self) -> int:
        raw = (self.gap_var.get() or "3").strip()
        if not raw:
            return 3
        try:
            value = int(raw)
            return max(1, min(20, value))
        except ValueError:
            return 3

    def _password_callback(self) -> Optional[str]:
        pwd = simpledialog.askstring(
            "Пароль PDF",
            "Введите пароль к PDF (оставьте пустым для отмены):",
            show="*",
            parent=self,
        )
        if pwd is None or not pwd.strip():
            return None
        return pwd.strip()

    def _set_busy(self, busy: bool) -> None:
        self.config(cursor="watch" if busy else "")
        self.update_idletasks()

    # ────────────────────────── Actions ──────────────────────────
    def on_open_pdf(self) -> None:
        filename = filedialog.askopenfilename(
            title="Выберите PDF-файл",
            filetypes=[("PDF файлы", "*.pdf"), ("Все файлы", "*.*")],
            parent=self,
        )
        if not filename:
            return

        self.pdf_path = Path(filename)

        if not self.pdf_path.exists():
            messagebox.showerror("Ошибка", f"Файл не найден:\n{self.pdf_path}", parent=self)
            return

        columns = self._parse_columns()
        gap = self._parse_gap()

        self._set_busy(True)
        try:
            self.rows = extract_rows(
                str(self.pdf_path),
                columns=columns,
                gap_threshold=gap,
                password_callback=self._password_callback,
            )
        except PdfPasswordCancelled:
            messagebox.showinfo("Отмена", "Операция отменена пользователем.", parent=self)
            self.rows = []
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось обработать PDF:\n{e}", parent=self)
            self.rows = []
        finally:
            self._set_busy(False)

        if not self.rows:
            messagebox.showwarning(
                "Нет данных",
                "Не удалось извлечь ни одной строки. Попробуйте изменить число колонок или gap.",
                parent=self,
            )
            self._clear_preview()
            return

        self._update_preview()

    def on_save_csv(self) -> None:
        if not self.rows:
            messagebox.showwarning(
                "Нет данных", "Сначала загрузите PDF и дождитесь распознавания.", parent=self
            )
            return

        filename = filedialog.asksaveasfilename(
            title="Сохранить как CSV",
            defaultextension=".csv",
            filetypes=[("CSV файлы", "*.csv"), ("Все файлы", "*.*")],
            parent=self,
        )
        if not filename:
            return

        try:
            path = save_csv(self.rows, filename)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить CSV:\n{e}", parent=self)
            return

        messagebox.showinfo("Готово", f"CSV сохранён:\n{path}", parent=self)

    # ────────────────────────── Preview ──────────────────────────
    def _clear_preview(self) -> None:
        for col in self.tree["columns"]:
            self.tree.heading(col, text="")
        self.tree.delete(*self.tree.get_children())

    def _update_preview(self, max_rows: int = 50) -> None:
        self._clear_preview()

        if not self.rows:
            return

        sample = self.rows[:max_rows]
        max_cols = max(len(row) for row in sample)
        columns = [f"col_{i+1}" for i in range(max_cols)]

        self.tree["columns"] = columns
        col_width = max(80, min(150, 1200 // max(1, len(columns))))  # подогнать по количеству колонок
        for i, col in enumerate(columns, start=1):
            self.tree.heading(col, text=f"Колонка {i}")
            self.tree.column(col, width=col_width, stretch=True)

        for row in sample:
            values = [str(row[i]) if i < len(row) else "" for i in range(max_cols)]
            self.tree.insert("", tk.END, values=values)


def main() -> None:
    app = PdfCsvApp()
    app.mainloop()


if __name__ == "__main__":
    main()


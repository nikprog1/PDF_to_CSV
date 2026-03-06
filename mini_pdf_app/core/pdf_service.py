"""
Сервисный слой для работы с PDF:
- извлечение табличных данных (строки) из PDF;
- сохранение строк в CSV.

Использует ядро pdf→CSV из пакета app.core.pipeline.
"""

from __future__ import annotations

from typing import Callable, Optional, List

from app.core.pipeline import run as core_run
from app.core.pdf_io import PdfPasswordCancelled


Rows = List[List[str]]


def extract_rows(
    pdf_path: str,
    columns: Optional[int] = None,
    gap_threshold: int = 5,
    password_callback: Optional[Callable[[], Optional[str]]] = None,
) -> Rows:
    """
    Извлечь табличные данные из PDF как список строк.

    Возвращает только данные, без побочных эффектов в UI.
    Исключения (ошибки чтения, PdfPasswordCancelled и т.п.)
    пробрасываются наверх для обработки в слое UI.
    """
    result = core_run(
        pdf_path,
        gap_threshold=gap_threshold,
        target_column_count=columns,
        output_path=None,
        output_format="csv",
        password_callback=password_callback,
    )
    return result.get("rows", [])


def save_csv(rows: Rows, output_path: str) -> str:
    """
    Сохранить строки в CSV (UTF-8, разделитель запятая).
    """
    import csv

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        for row in rows:
            writer.writerow(row)
    return output_path


__all__ = ["extract_rows", "save_csv", "PdfPasswordCancelled"]


"""
Export rows to CSV, TSV, JSON, JSONL, Markdown, Excel. All files UTF-8. No console I/O.

Based on pdfcsv by stexz01, https://github.com/stexz01/pdfcsv
Copyright (c) 2025 stexz01. MIT License.
"""

import csv
import json
from typing import List


class ExportError(Exception):
    """Raised when export fails (e.g. missing openpyxl for Excel)."""


def save_csv(rows: List[List[str]], output_path: str) -> str:
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        for row in rows:
            writer.writerow(row)
    return output_path


def save_tsv(rows: List[List[str]], output_path: str) -> str:
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, delimiter="\t")
        for row in rows:
            writer.writerow(row)
    return output_path


def save_json(rows: List[List[str]], output_path: str) -> str:
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2, ensure_ascii=False)
    return output_path


def save_jsonl(rows: List[List[str]], output_path: str) -> str:
    with open(output_path, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return output_path


def save_markdown(rows: List[List[str]], output_path: str) -> str:
    if not rows:
        return output_path
    with open(output_path, "w", encoding="utf-8") as f:
        header = rows[0]
        f.write("| " + " | ".join(str(cell) for cell in header) + " |\n")
        f.write("|" + "|".join(["---" for _ in header]) + "|\n")
        for row in rows[1:]:
            f.write("| " + " | ".join(str(cell) for cell in row) + " |\n")
    return output_path


def save_excel(rows: List[List[str]], output_path: str) -> str:
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment
    except ImportError as e:
        raise ExportError(
            "Excel export requires openpyxl. Install with: pip install openpyxl"
        ) from e
    wb = Workbook()
    ws = wb.active
    ws.title = "Extracted Data"
    for row in rows:
        ws.append(row)
    if rows:
        header_fill = PatternFill(
            start_color="4472C4", end_color="4472C4", fill_type="solid"
        )
        header_font = Font(bold=True, color="FFFFFF")
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center")
        for col in ws.columns:
            max_length = 0
            column = col[0].column_letter
            for cell in col:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except Exception:
                    pass
            ws.column_dimensions[column].width = min(max_length + 2, 50)
    wb.save(output_path)
    return output_path


OUTPUT_FORMATS = {
    "csv": {"ext": ".csv", "func": save_csv, "desc": "Comma-separated values"},
    "tsv": {"ext": ".tsv", "func": save_tsv, "desc": "Tab-separated values"},
    "json": {"ext": ".json", "func": save_json, "desc": "JSON array"},
    "jsonl": {"ext": ".jsonl", "func": save_jsonl, "desc": "JSON Lines"},
    "markdown": {"ext": ".md", "func": save_markdown, "desc": "Markdown table"},
    "md": {"ext": ".md", "func": save_markdown, "desc": "Markdown table"},
    "excel": {"ext": ".xlsx", "func": save_excel, "desc": "Excel workbook"},
    "xlsx": {"ext": ".xlsx", "func": save_excel, "desc": "Excel workbook"},
}

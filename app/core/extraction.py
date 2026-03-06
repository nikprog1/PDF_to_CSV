"""
PDF extraction: tables and gap-based column detection. No console I/O.

Based on pdfcsv by stexz01, https://github.com/stexz01/pdfcsv
Copyright (c) 2025 stexz01. MIT License.
"""

import re
from collections import Counter
from typing import Any, Callable, List, Optional

import pdfplumber


def _extract_tables(pdf: Any) -> List[List[str]]:
    """Extract rows from PDF using pdfplumber table detection."""
    all_rows = []
    for page in pdf.pages:
        tables = page.extract_tables()
        for table in tables:
            for row in table:
                cleaned = []
                for cell in row:
                    if cell:
                        text = re.sub(r"\s+", " ", cell.replace("\n", " ").strip())
                        cleaned.append(text)
                    else:
                        cleaned.append("")
                all_rows.append(cleaned)
    return all_rows


def clean_table_rows(rows: List[List[str]], min_filled: int = 2) -> List[List[str]]:
    """Remove empty rows and rows with too few meaningful cells."""
    if not rows:
        return []
    cleaned = []
    for row in rows:
        meaningful = sum(
            1 for cell in row if cell and cell.strip() and cell.strip() != "-"
        )
        if meaningful >= min_filled:
            cleaned.append(row)
    return cleaned


def _table_has_concatenated_cells(rows: List[List[str]]) -> bool:
    """True if cells look like concatenated multi-record data."""
    if len(rows) < 2:
        return False
    data_rows = rows[1 : min(6, len(rows))]
    if not data_rows:
        data_rows = rows[: min(5, len(rows))]
    for row in data_rows:
        for cell in row:
            if not cell or len(cell) < 20:
                continue
            if len(re.findall(r"\d{2}/\d{2}/\d{2,4}", cell)) > 1:
                return True
            if len(re.findall(r"\d{1,2}\s+\w{3}\s+\d{2,4}", cell)) > 1:
                return True
    return False


def check_broken_headers(
    raw_rows: List[List[str]], cleaned_rows: List[List[str]]
) -> Optional[dict]:
    """
    Detect if table extraction missed header row (e.g. vector graphics).
    Returns a warning dict for UI, or None if nothing to report.
    """
    if not raw_rows or not cleaned_rows:
        return None
    col_counts = Counter(len(r) for r in cleaned_rows)
    target_cols = col_counts.most_common(1)[0][0]
    cleaned_set = {tuple(r) for r in cleaned_rows}
    for row in raw_rows:
        if tuple(row) in cleaned_set or len(row) != target_cols:
            continue
        empty_count = sum(1 for cell in row if not cell or not cell.strip())
        if empty_count > len(row) // 2:
            filled = [cell.strip() for cell in row if cell and cell.strip()]
            return {
                "broken_headers": True,
                "partial_header": filled,
                "message": "Column headers not extractable (rendered as vector graphics in PDF)",
            }
    return None


def table_rows_to_lines(rows: List[List[str]]) -> List[dict]:
    """Convert table rows to line dicts with dummy x_positions."""
    return [
        {
            "col_count": len(row),
            "columns": row,
            "x_positions": list(range(len(row))),
        }
        for row in rows
    ]


def _extract_gaps(pdf: Any, gap_threshold: int = 5) -> List[dict]:
    """Gap-based column extraction from an open pdfplumber PDF."""
    all_lines = []
    for page in pdf.pages:
        chars = page.chars
        if not chars:
            continue
        lines_by_y = {}
        for c in chars:
            y = round(c["top"])
            if y not in lines_by_y:
                lines_by_y[y] = []
            lines_by_y[y].append(c)
        for y in sorted(lines_by_y.keys()):
            row_chars = sorted(lines_by_y[y], key=lambda c: c["x0"])
            columns = []
            x_positions = []
            current_col = []
            col_start_x = None
            for i, char in enumerate(row_chars):
                if i > 0:
                    gap = char["x0"] - row_chars[i - 1]["x1"]
                    if gap > gap_threshold:
                        col_text = "".join(c["text"] for c in current_col)
                        if col_text.strip():
                            columns.append(col_text.strip())
                            x_positions.append(col_start_x)
                        current_col = []
                        col_start_x = None
                if col_start_x is None:
                    col_start_x = char["x0"]
                current_col.append(char)
            if current_col:
                col_text = "".join(c["text"] for c in current_col)
                if col_text.strip():
                    columns.append(col_text.strip())
                    x_positions.append(col_start_x)
            if columns:
                all_lines.append(
                    {"col_count": len(columns), "columns": columns, "x_positions": x_positions}
                )
    return all_lines


def extract_lines_with_gaps(
    pdf_path: str,
    gap_threshold: int = 5,
    open_pdf_fn: Optional[Callable[[str], Any]] = None,
) -> List[dict]:
    """
    Extract lines from PDF using gap-based column detection.
    open_pdf_fn: optional opener (e.g. from pdf_io.open_pdf). If None, uses pdfplumber.open.
    """
    if open_pdf_fn is None:
        open_pdf_fn = pdfplumber.open
    with open_pdf_fn(pdf_path) as pdf:
        return _extract_gaps(pdf, gap_threshold)


def extract_lines_from_pdf(
    pdf_path: str,
    gap_threshold: int = 5,
    open_pdf_fn: Optional[Callable[[str], Any]] = None,
) -> tuple:
    """
    Try table extraction first; fall back to gap-based. Returns (lines, is_table_mode, warnings).
    warnings: optional dict from check_broken_headers (for table mode).
    """
    if open_pdf_fn is None:
        from app.core.pdf_io import open_pdf
        open_pdf_fn = open_pdf
    with open_pdf_fn(pdf_path) as pdf:
        raw_table_rows = _extract_tables(pdf)
        table_rows = clean_table_rows(raw_table_rows)
        if (
            table_rows
            and len(table_rows) >= 3
            and not _table_has_concatenated_cells(table_rows)
        ):
            lines = table_rows_to_lines(table_rows)
            warn = check_broken_headers(raw_table_rows, table_rows)
            return lines, True, warn
        lines = _extract_gaps(pdf, gap_threshold)
        return lines, False, None

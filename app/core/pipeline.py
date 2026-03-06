"""
Single facade: extract → detect → choose columns → fill_empty (if bank) → clean → export.
No console I/O. All I/O via callbacks or return values.

Based on pdfcsv by stexz01, https://github.com/stexz01/pdfcsv
Copyright (c) 2025 stexz01. MIT License.
"""

from typing import Any, Callable, List, Optional

from app.core.extraction import extract_lines_from_pdf
from app.core.detection import (
    check_bank_statement,
    find_winning_column_count,
    filter_non_date_rows,
)
from app.core.positioning import (
    find_header_row,
    find_debit_credit_column_indices,
    fill_empty_columns,
)
from app.core.cleaning import deduplicate_rows, deduplicate_columns
from app.core.export import OUTPUT_FORMATS, ExportError


def run(
    pdf_path: str,
    *,
    gap_threshold: int = 5,
    target_column_count: Optional[int] = None,
    output_path: Optional[str] = None,
    output_format: str = "csv",
    password_callback: Optional[Callable[[], Optional[str]]] = None,
) -> dict:
    """
    Extract tabular data from PDF and optionally save to file.

    Args:
        pdf_path: Path to PDF file.
        gap_threshold: Pixel gap for column detection (gap-based mode).
        target_column_count: If set, use this column count; else auto-detect (winning count).
        output_path: If set, save result to this path (extension can be overridden by output_format).
        output_format: Key from OUTPUT_FORMATS (csv, tsv, json, jsonl, markdown, md, excel, xlsx).
        password_callback: Called when PDF is password-protected; return password or None to cancel.

    Returns:
        {
            "rows": list of list (data rows),
            "is_bank_statement": bool,
            "column_count": int,
            "warnings": list (e.g. broken_headers),
            "saved_path": str or None,
        }
    """
    from app.core.pdf_io import open_pdf

    def open_fn(path: str):
        return open_pdf(path, password_callback=password_callback)

    lines, is_table_mode, extract_warnings = extract_lines_from_pdf(
        pdf_path, gap_threshold=gap_threshold, open_pdf_fn=open_fn
    )
    warnings = []
    if extract_warnings:
        warnings.append(extract_warnings)

    bank_info = check_bank_statement(lines)
    header_row = find_header_row(lines) if bank_info["is_bank"] else None

    if target_column_count is not None:
        winner = target_column_count
    else:
        winner = find_winning_column_count(lines)
    if winner == 0:
        return {
            "rows": [],
            "is_bank_statement": bank_info["is_bank"],
            "column_count": 0,
            "warnings": warnings,
            "saved_path": None,
        }

    if not is_table_mode and bank_info["is_bank"] and header_row:
        debit_idx, credit_idx = find_debit_credit_column_indices(header_row)
        header_col_count = len(header_row["columns"])
        if debit_idx is not None and credit_idx is not None:
            filled = fill_empty_columns(lines, header_row, winner)
            data_rows = [row for row in filled if len(row) == winner]
            if not data_rows and winner == header_col_count:
                data_rows = [row for row in filled if len(row) >= header_col_count - 1]
            if not data_rows:
                data_rows = [line["columns"] for line in lines if line["col_count"] == winner]
        else:
            data_rows = [line["columns"] for line in lines if line["col_count"] == winner]
    else:
        data_rows = [line["columns"] for line in lines if line["col_count"] == winner]

    data_rows, _ = filter_non_date_rows(data_rows)
    data_rows, _ = deduplicate_rows(data_rows)
    data_rows, _ = deduplicate_columns(data_rows)

    saved_path = None
    if output_path and data_rows:
        fmt = OUTPUT_FORMATS.get(output_format) or OUTPUT_FORMATS["csv"]
        path_base = output_path.rstrip("/\\")
        if not path_base.lower().endswith(fmt["ext"].lower()):
            output_path = path_base + fmt["ext"]
        try:
            saved_path = fmt["func"](data_rows, output_path)
        except ExportError:
            raise

    return {
        "rows": data_rows,
        "is_bank_statement": bank_info["is_bank"],
        "column_count": winner,
        "warnings": warnings,
        "saved_path": saved_path,
    }

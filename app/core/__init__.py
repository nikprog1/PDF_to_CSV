"""
Core PDF-to-CSV extraction logic (no UI dependencies).

Based on pdfcsv by stexz01, https://github.com/stexz01/pdfcsv
Copyright (c) 2025 stexz01. MIT License.
"""

from app.core.pdf_io import open_pdf
from app.core.extraction import (
    extract_lines_with_gaps,
    extract_lines_from_pdf,
    table_rows_to_lines,
)
from app.core.detection import (
    check_bank_statement,
    find_winning_column_count,
    extract_data_rows,
)
from app.core.cleaning import deduplicate_rows, deduplicate_columns
from app.core.export import save_csv, OUTPUT_FORMATS
from app.core.pipeline import run

__all__ = [
    "open_pdf",
    "extract_lines_with_gaps",
    "extract_lines_from_pdf",
    "table_rows_to_lines",
    "check_bank_statement",
    "find_winning_column_count",
    "extract_data_rows",
    "deduplicate_rows",
    "deduplicate_columns",
    "save_csv",
    "OUTPUT_FORMATS",
    "run",
]

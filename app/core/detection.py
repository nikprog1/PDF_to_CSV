"""
Detection: bank statement check, winning column count, data rows, date filter. No I/O.

Based on pdfcsv by stexz01, https://github.com/stexz01/pdfcsv
Copyright (c) 2025 stexz01. MIT License.
"""

import re
from collections import Counter
from typing import List, Tuple

try:
    from app.banking_keywords import (
        DEBIT_KEYWORDS,
        CREDIT_KEYWORDS,
        is_bank_statement,
    )
    _BANKING_AVAILABLE = True
except ImportError:
    DEBIT_KEYWORDS = set()
    CREDIT_KEYWORDS = set()
    is_bank_statement = lambda text: False
    _BANKING_AVAILABLE = False


_DATE_RE = re.compile(
    r"^\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4}$"
    r"|^\d{1,2}\s+\w{3}\s+\d{2,4}$"
    r"|^\d{4}[/\-\.]\d{1,2}[/\-\.]\d{1,2}$"
)


def filter_non_date_rows(data_rows: List[List[str]]) -> Tuple[List[List[str]], int]:
    """Filter out rows whose first column is not a date when >50% rows are date-indexed."""
    if not data_rows or len(data_rows) < 3:
        return data_rows, 0
    date_count = sum(
        1 for row in data_rows if row and _DATE_RE.match(str(row[0]).strip())
    )
    date_ratio = date_count / len(data_rows)
    if date_ratio < 0.5:
        return data_rows, 0
    filtered = [
        row
        for row in data_rows
        if row and _DATE_RE.match(str(row[0]).strip())
    ]
    return filtered, len(data_rows) - len(filtered)


def find_winning_column_count(lines: List[dict], min_columns: int = 2) -> int:
    """Most common column count among lines with >= min_columns."""
    counts = [line["col_count"] for line in lines if line["col_count"] >= min_columns]
    if not counts:
        return 0
    counter = Counter(counts)
    winner, _ = counter.most_common(1)[0]
    return winner


def extract_data_rows(lines: List[dict]) -> Tuple[List[List[str]], int]:
    """Return (rows with winning column count, winning count)."""
    winner = find_winning_column_count(lines)
    data_rows = [line["columns"] for line in lines if line["col_count"] == winner]
    return data_rows, winner


def check_bank_statement(lines: List[dict]) -> dict:
    """Return { is_bank, debit_found, credit_found }."""
    if not _BANKING_AVAILABLE:
        return {"is_bank": False, "debit_found": [], "credit_found": []}
    all_text = " ".join((" ".join(line["columns"]) for line in lines)).lower()
    debit_found = [kw for kw in DEBIT_KEYWORDS if kw in all_text]
    credit_found = [kw for kw in CREDIT_KEYWORDS if kw in all_text]
    is_bank = is_bank_statement(all_text)
    return {
        "is_bank": is_bank,
        "debit_found": debit_found[:3],
        "credit_found": credit_found[:3],
    }

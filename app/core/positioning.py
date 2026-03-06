"""
Position-based logic: header detection, debit/credit indices, gap-filling. No I/O.

Based on pdfcsv by stexz01, https://github.com/stexz01/pdfcsv
Copyright (c) 2025 stexz01. MIT License.
"""

import re
from typing import List, Optional, Set

try:
    from app.banking_keywords import (
        DEBIT_KEYWORDS,
        CREDIT_KEYWORDS,
    )
    _BANKING_AVAILABLE = True
except ImportError:
    DEBIT_KEYWORDS = set()
    CREDIT_KEYWORDS = set()
    _BANKING_AVAILABLE = False


def keyword_matches(col: str, keywords: Set[str]) -> bool:
    """Match column header to keywords with word-boundary awareness for short keywords."""
    col_lower = col.lower().strip()
    for kw in keywords:
        if len(kw) <= 3:
            if col_lower == kw or re.search(rf"\b{re.escape(kw)}\b", col_lower):
                return True
        else:
            if kw in col_lower:
                return True
    return False


def find_header_row(lines: List[dict]) -> Optional[dict]:
    """Find the header row (contains both debit and credit keywords). Prefer more columns."""
    if not _BANKING_AVAILABLE:
        return None
    best_match = None
    best_score = 0
    for line in lines:
        text = " ".join(line["columns"]).lower()
        score = 0
        for kw in DEBIT_KEYWORDS:
            if kw in text:
                score += 1
                break
        for kw in CREDIT_KEYWORDS:
            if kw in text:
                score += 1
                break
        if score >= 2 and line["col_count"] > best_score:
            best_match = line
            best_score = line["col_count"]
    return best_match


def find_debit_credit_column_indices(header: Optional[dict]) -> tuple:
    """Return (debit_index, credit_index) or (None, None)."""
    if not header or not _BANKING_AVAILABLE:
        return None, None
    debit_idx = None
    credit_idx = None
    for i, col in enumerate(header["columns"]):
        if debit_idx is None and keyword_matches(col, DEBIT_KEYWORDS):
            debit_idx = i
        if credit_idx is None and keyword_matches(col, CREDIT_KEYWORDS):
            credit_idx = i
    return debit_idx, credit_idx


def fill_empty_columns(
    lines: List[dict], header: Optional[dict], target_col_count: int
) -> List[List[str]]:
    """
    Fill missing debit/credit columns with '-' using gap analysis.
    Uses header x_positions to decide whether amount is in debit or credit position.
    """
    if not header or "x_positions" not in header:
        return [line["columns"] for line in lines if line["col_count"] == target_col_count]
    header_x = header["x_positions"]
    header_cols = header["columns"]
    debit_idx, credit_idx = find_debit_credit_column_indices(header)
    if debit_idx is None or credit_idx is None:
        return [line["columns"] for line in lines if line["col_count"] == target_col_count]
    balance_idx = len(header_cols) - 1
    header_debit_to_balance = header_x[balance_idx] - header_x[debit_idx]
    header_credit_to_balance = header_x[balance_idx] - header_x[credit_idx]
    filled_rows = []

    for line in lines:
        if line["col_count"] == len(header_cols):
            filled_rows.append(line["columns"])
            continue
        if line["col_count"] == len(header_cols) - 1:
            columns = list(line["columns"])
            x_pos = line.get("x_positions", [])
            if not x_pos or len(x_pos) < 2:
                filled_rows.append(line["columns"])
                continue
            amount_col_idx = debit_idx
            balance_col_idx = len(columns) - 1
            if amount_col_idx < len(x_pos) and balance_col_idx < len(x_pos):
                amount_x = x_pos[amount_col_idx]
                balance_x = x_pos[balance_col_idx]
                data_gap = balance_x - amount_x
                diff_to_debit_pattern = abs(data_gap - header_debit_to_balance)
                diff_to_credit_pattern = abs(data_gap - header_credit_to_balance)
                if diff_to_debit_pattern < diff_to_credit_pattern:
                    columns.insert(credit_idx, "-")
                else:
                    columns.insert(debit_idx, "-")
                filled_rows.append(columns)
            else:
                filled_rows.append(line["columns"])
        elif line["col_count"] == len(header_cols) - 2:
            columns = list(line["columns"])
            x_pos = line.get("x_positions", [])
            if not x_pos or len(x_pos) < 2:
                filled_rows.append(line["columns"])
                continue
            chq_idx = 1
            if chq_idx < debit_idx:
                columns.insert(chq_idx, "-")
            amount_col_idx = debit_idx
            balance_col_idx = len(columns) - 2
            if amount_col_idx < len(x_pos) and balance_col_idx < len(x_pos):
                orig_amount_idx = amount_col_idx - 1
                orig_balance_idx = balance_col_idx - 1
                if (
                    orig_amount_idx >= 0
                    and orig_amount_idx < len(x_pos)
                    and orig_balance_idx < len(x_pos)
                ):
                    amount_x = x_pos[orig_amount_idx]
                    balance_x = x_pos[orig_balance_idx]
                    data_gap = balance_x - amount_x
                    diff_to_debit = abs(data_gap - header_debit_to_balance)
                    diff_to_credit = abs(data_gap - header_credit_to_balance)
                    if diff_to_debit < diff_to_credit:
                        columns.insert(credit_idx, "-")
                    else:
                        columns.insert(debit_idx, "-")
                    filled_rows.append(columns)
                else:
                    if credit_idx > debit_idx:
                        columns.insert(credit_idx, "-")
                    else:
                        columns.insert(debit_idx, "-")
                    filled_rows.append(columns)
            else:
                columns.insert(credit_idx, "-")
                filled_rows.append(columns)
        elif line["col_count"] == target_col_count:
            filled_rows.append(line["columns"])

    return filled_rows

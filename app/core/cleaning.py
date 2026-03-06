"""
Deduplication of rows and columns. No I/O.

Based on pdfcsv by stexz01, https://github.com/stexz01/pdfcsv
Copyright (c) 2025 stexz01. MIT License.
"""

from typing import List, Tuple


def deduplicate_rows(rows: List[List[str]]) -> Tuple[List[List[str]], int]:
    """Remove duplicate rows, keep first. Return (unique_rows, count_removed)."""
    seen = set()
    unique = []
    duplicates = 0
    for row in rows:
        row_tuple = tuple(row)
        if row_tuple not in seen:
            seen.add(row_tuple)
            unique.append(row)
        else:
            duplicates += 1
    return unique, duplicates


def deduplicate_columns(rows: List[List[str]]) -> Tuple[List[List[str]], int]:
    """Remove columns that are identical across all rows. Return (cleaned_rows, columns_removed)."""
    if not rows or len(rows) < 1:
        return rows, 0
    num_cols = len(rows[0])
    if num_cols <= 1:
        return rows, 0
    columns_data = [
        tuple(row[col_idx] if col_idx < len(row) else "" for row in rows)
        for col_idx in range(num_cols)
    ]
    seen_columns = {}
    keep_indices = []
    for col_idx, col_data in enumerate(columns_data):
        if col_data not in seen_columns:
            seen_columns[col_data] = col_idx
            keep_indices.append(col_idx)
    columns_removed = num_cols - len(keep_indices)
    if columns_removed == 0:
        return rows, 0
    cleaned_rows = [
        [row[i] if i < len(row) else "" for i in keep_indices]
        for row in rows
    ]
    return cleaned_rows, columns_removed

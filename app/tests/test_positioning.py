"""Tests for core.positioning."""
import pytest
from app.core.positioning import (
    keyword_matches,
    find_header_row,
    find_debit_credit_column_indices,
    fill_empty_columns,
)


def test_keyword_matches_debit():
    from app.banking_keywords import DEBIT_KEYWORDS
    assert keyword_matches("Debit", DEBIT_KEYWORDS) is True
    assert keyword_matches("description", DEBIT_KEYWORDS) is False


def test_keyword_matches_credit():
    from app.banking_keywords import CREDIT_KEYWORDS
    assert keyword_matches("Credit", CREDIT_KEYWORDS) is True


def test_find_header_row():
    lines = [
        {"col_count": 2, "columns": ["A", "B"]},
        {"col_count": 5, "columns": ["Date", "Part", "Debit", "Credit", "Balance"]},
        {"col_count": 5, "columns": ["01/01/24", "X", "100", "", "500"]},
    ]
    header = find_header_row(lines)
    assert header is not None
    assert header["columns"][2] == "Debit"
    assert header["columns"][3] == "Credit"


def test_find_debit_credit_column_indices():
    header = {"columns": ["Date", "Particulars", "Debit", "Credit", "Balance"]}
    d, c = find_debit_credit_column_indices(header)
    assert d == 2
    assert c == 3


def test_fill_empty_columns_same_count():
    header = {"columns": ["D", "P", "Deb", "Cr", "Bal"], "x_positions": [0, 50, 100, 150, 200]}
    lines = [
        {"col_count": 5, "columns": ["1", "2", "3", "4", "5"], "x_positions": [0, 50, 100, 150, 200]},
    ]
    out = fill_empty_columns(lines, header, 5)
    assert out == [["1", "2", "3", "4", "5"]]


def test_fill_empty_columns_one_less():
    header = {"columns": ["D", "Debit", "Credit", "Bal"], "x_positions": [0, 80, 120, 200]}
    lines = [
        {"col_count": 3, "columns": ["01/01", "100", "500"], "x_positions": [0, 80, 200]},
    ]
    out = fill_empty_columns(lines, header, 4)
    assert len(out) == 1
    assert len(out[0]) == 4
    assert out[0].count("-") == 1

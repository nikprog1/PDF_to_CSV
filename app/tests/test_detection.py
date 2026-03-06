"""Tests for core.detection."""
import pytest
from app.core.detection import (
    find_winning_column_count,
    filter_non_date_rows,
    check_bank_statement,
    extract_data_rows,
)


def test_find_winning_column_count_empty():
    assert find_winning_column_count([]) == 0


def test_find_winning_column_count():
    lines = [
        {"col_count": 2, "columns": ["a", "b"]},
        {"col_count": 3, "columns": ["a", "b", "c"]},
        {"col_count": 3, "columns": ["x", "y", "z"]},
    ]
    assert find_winning_column_count(lines) == 3


def test_filter_non_date_rows_mostly_dates():
    rows = [
        ["01/02/2024", "x"],
        ["03/04/24", "y"],
        ["not a date", "z"],
        ["05.06.2024", "w"],
    ]
    out, removed = filter_non_date_rows(rows)
    assert len(out) == 3
    assert removed == 1


def test_filter_non_date_rows_under_half():
    rows = [["01/02/2024", "x"], ["foo", "y"], ["bar", "z"]]
    out, removed = filter_non_date_rows(rows)
    assert out == rows
    assert removed == 0


def test_check_bank_statement_false():
    lines = [{"columns": ["Hello", "World"]}]
    info = check_bank_statement(lines)
    assert info["is_bank"] is False


def test_check_bank_statement_true():
    lines = [
        {"columns": ["Date", "Particulars", "Debit", "Credit", "Balance"]},
        {"columns": ["01/01/24", "Txn", "100", "", "500"]},
    ]
    info = check_bank_statement(lines)
    assert info["is_bank"] is True


def test_extract_data_rows():
    lines = [
        {"col_count": 2, "columns": ["a", "b"]},
        {"col_count": 2, "columns": ["c", "d"]},
        {"col_count": 3, "columns": ["x", "y", "z"]},
    ]
    rows, winner = extract_data_rows(lines)
    assert winner == 2
    assert rows == [["a", "b"], ["c", "d"]]

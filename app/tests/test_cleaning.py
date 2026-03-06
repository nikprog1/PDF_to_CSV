"""Tests for core.cleaning."""
import pytest
from app.core.cleaning import deduplicate_rows, deduplicate_columns


def test_deduplicate_rows_empty():
    rows, n = deduplicate_rows([])
    assert rows == []
    assert n == 0


def test_deduplicate_rows_no_dupes():
    rows = [["a", "b"], ["c", "d"]]
    out, n = deduplicate_rows(rows)
    assert out == rows
    assert n == 0


def test_deduplicate_rows_removes_dupes():
    rows = [["H1", "H2"], ["a", "b"], ["H1", "H2"], ["c", "d"], ["a", "b"]]
    out, n = deduplicate_rows(rows)
    assert out == [["H1", "H2"], ["a", "b"], ["c", "d"]]
    assert n == 2


def test_deduplicate_columns_empty():
    out, n = deduplicate_columns([])
    assert out == []
    assert n == 0


def test_deduplicate_columns_no_dupes():
    rows = [["a", "b", "c"], ["d", "e", "f"]]
    out, n = deduplicate_columns(rows)
    assert out == rows
    assert n == 0


def test_deduplicate_columns_removes_identical_col():
    # Two columns with same values across rows are considered duplicate
    rows = [["a", "x", "x", "b"], ["c", "x", "x", "d"]]
    out, n = deduplicate_columns(rows)
    assert out == [["a", "x", "b"], ["c", "x", "d"]]
    assert n == 1

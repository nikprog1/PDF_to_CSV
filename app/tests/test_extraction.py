"""Tests for core.extraction."""
import pytest
from app.core.extraction import (
    table_rows_to_lines,
    clean_table_rows,
    _table_has_concatenated_cells,
    check_broken_headers,
)


def test_table_rows_to_lines():
    rows = [["a", "b"], ["c", "d", "e"]]
    lines = table_rows_to_lines(rows)
    assert len(lines) == 2
    assert lines[0]["col_count"] == 2
    assert lines[0]["columns"] == ["a", "b"]
    assert lines[0]["x_positions"] == [0, 1]
    assert lines[1]["col_count"] == 3
    assert lines[1]["x_positions"] == [0, 1, 2]


def test_clean_table_rows():
    rows = [["", ""], ["a", "b"], ["x", ""], ["c", "d"]]
    out = clean_table_rows(rows, min_filled=1)
    assert len(out) == 3
    assert ["a", "b"] in out
    assert ["c", "d"] in out


def test_table_has_concatenated_cells_false():
    rows = [["Header"], ["01/01/24", "Single date"]]
    assert _table_has_concatenated_cells(rows) is False


def test_table_has_concatenated_cells_true():
    rows = [["Header"], ["01/01/24 02/02/24 03/03/24", "Multiple dates in one cell"]]
    assert _table_has_concatenated_cells(rows) is True


def test_check_broken_headers_none():
    raw = [["a", "b"], ["c", "d"]]
    cleaned = [["a", "b"], ["c", "d"]]
    assert check_broken_headers(raw, cleaned) is None


def test_check_broken_headers_detects():
    raw = [["", ""], ["a", "b"], ["c", "d"]]
    cleaned = [["a", "b"], ["c", "d"]]
    w = check_broken_headers(raw, cleaned)
    assert w is not None
    assert w.get("broken_headers") is True
    assert "partial_header" in w

"""Tests for core.export."""
import os
import tempfile
import pytest
from app.core.export import save_csv, save_tsv, save_json, save_markdown, OUTPUT_FORMATS, ExportError


def test_save_csv():
    with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as f:
        path = f.name
    try:
        save_csv([["a", "b"], ["c", "d"]], path)
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
        assert "a,b" in text or "a," in text
    finally:
        os.unlink(path)


def test_save_tsv():
    with tempfile.NamedTemporaryFile(suffix=".tsv", delete=False) as f:
        path = f.name
    try:
        save_tsv([["x", "y"]], path)
        with open(path, "r", encoding="utf-8") as f:
            assert "\t" in f.read()
    finally:
        os.unlink(path)


def test_save_json():
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        path = f.name
    try:
        save_json([["1", "2"]], path)
        with open(path, "r", encoding="utf-8") as f:
            import json
            data = json.load(f)
        assert data == [["1", "2"]]
    finally:
        os.unlink(path)


def test_save_markdown_empty():
    with tempfile.NamedTemporaryFile(suffix=".md", delete=False) as f:
        path = f.name
    try:
        save_markdown([], path)
        assert os.path.exists(path)
    finally:
        os.unlink(path)


def test_output_formats_keys():
    assert "csv" in OUTPUT_FORMATS
    assert "xlsx" in OUTPUT_FORMATS
    assert OUTPUT_FORMATS["csv"]["ext"] == ".csv"

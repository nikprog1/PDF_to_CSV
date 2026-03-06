"""
Core-слой мини-приложения PDF → CSV.

Здесь находятся обёртки над уже существующим ядром pdf→CSV
из пакета app.core, без какой-либо UI-логики.
"""

from .pdf_service import extract_rows, save_csv

__all__ = ["extract_rows", "save_csv"]


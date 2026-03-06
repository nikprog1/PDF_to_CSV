"""
Open PDF with optional password callback. No console I/O.

Based on pdfcsv by stexz01, https://github.com/stexz01/pdfcsv
Copyright (c) 2025 stexz01. MIT License.
"""

from typing import Callable, Optional

import pdfplumber


def open_pdf(
    pdf_path: str,
    password_callback: Optional[Callable[[], Optional[str]]] = None,
):
    """
    Open a PDF file. Handles encrypted PDFs via optional callback.

    Args:
        pdf_path: Path to the PDF file.
        password_callback: If set, called when PDF is password-protected.
            Return password string to try, or None/empty to cancel.
            Repeated calls allow retries.

    Returns:
        pdfplumber.PDF object.

    Raises:
        Exception: Re-raised from pdfplumber on open failure.
        PdfPasswordCancelled: When password_callback returns None/empty
            and PDF is password-protected (define and raise in this module).
    """
    try:
        return pdfplumber.open(pdf_path)
    except Exception as e1:
        try:
            return pdfplumber.open(pdf_path, password="")
        except Exception:
            error_info = f"{str(e1).lower()} {repr(e1).lower()} {str(type(e1))}"
            if "password" not in error_info and "encrypt" not in error_info:
                raise e1
            if not password_callback:
                raise e1
            while True:
                password = password_callback()
                if password is None or (isinstance(password, str) and password.strip() == ""):
                    raise PdfPasswordCancelled("Password entry cancelled") from e1
                try:
                    return pdfplumber.open(pdf_path, password=password)
                except Exception:
                    continue


class PdfPasswordCancelled(Exception):
    """Raised when user cancels password entry for a protected PDF."""

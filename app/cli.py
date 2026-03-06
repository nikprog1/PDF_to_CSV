"""
CLI for PDF to CSV app. Calls core.pipeline only. No interactive column selector.
"""
import argparse
import sys
from pathlib import Path

from app.core.pipeline import run
from app.core.export import ExportError
from app.core.pdf_io import PdfPasswordCancelled


def main():
    parser = argparse.ArgumentParser(
        description="Extract tabular data from PDF (e.g. bank statements) to CSV or other formats."
    )
    parser.add_argument("pdf_file", help="Path to PDF file")
    parser.add_argument("-o", "--output", dest="output_path", help="Output file path")
    parser.add_argument(
        "-f", "--format",
        dest="output_format",
        default="csv",
        choices=["csv", "tsv", "json", "jsonl", "markdown", "md", "excel", "xlsx"],
        help="Output format (default: csv)",
    )
    parser.add_argument(
        "--columns",
        type=int,
        default=None,
        metavar="N",
        help="Target column count (default: auto-detect)",
    )
    parser.add_argument(
        "--gap",
        type=int,
        default=5,
        metavar="N",
        help="Gap threshold in pixels for column detection (default: 5)",
    )
    parser.add_argument(
        "--version",
        action="version",
        version="pdfcsv-app 0.1.0 (core from pdfcsv by stexz01)",
    )
    args = parser.parse_args()

    pdf_path = args.pdf_file
    if not Path(pdf_path).exists():
        print(f"Error: file not found: {pdf_path}", file=sys.stderr)
        sys.exit(1)

    def password_callback():
        try:
            return input("PDF password (or press Enter to cancel): ").strip() or None
        except (KeyboardInterrupt, EOFError):
            return None

    try:
        result = run(
            pdf_path,
            gap_threshold=args.gap,
            target_column_count=args.columns,
            output_path=args.output_path,
            output_format=args.output_format,
            password_callback=password_callback,
        )
    except PdfPasswordCancelled:
        print("Cancelled.", file=sys.stderr)
        sys.exit(1)
    except ExportError as e:
        print(f"Export error: {e}", file=sys.stderr)
        sys.exit(1)
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    rows = result["rows"]
    if not rows:
        print("No data rows extracted. Try --columns N or adjust --gap.", file=sys.stderr)
        sys.exit(1)

    for w in result.get("warnings") or []:
        if isinstance(w, dict) and w.get("message"):
            print(f"Warning: {w['message']}", file=sys.stderr)

    if result.get("saved_path"):
        print(f"Saved {len(rows)} rows to {result['saved_path']}")
    else:
        print(f"Extracted {len(rows)} rows (use -o to save)", file=sys.stderr)


if __name__ == "__main__":
    main()

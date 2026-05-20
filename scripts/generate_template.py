"""
Generate a sample Facebook Marketplace bulk upload template.

Run once to create templates/fb_marketplace_template.xlsx.
The file mimics the real FB template structure with metadata rows
above the header row.

Usage:
  python scripts/generate_template.py
"""

from pathlib import Path

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter


def generate():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Catalog"

    # Row 1: Title
    ws["A1"] = "Facebook Marketplace Catalog Upload Template"
    ws["A1"].font = Font(bold=True, size=13)

    # Row 2: Instructions
    ws["A2"] = (
        "Instructions: Fill in your listing data starting at row 5. "
        "Do not modify or delete the header row (row 4)."
    )
    ws["A2"].font = Font(italic=True, color="666666", size=10)

    # Row 3: Empty separator
    ws["A3"] = ""

    # Row 4: Header row — these names are what the exporter looks for
    headers = [
        ("Title", 40),
        ("Price", 12),
        ("Description", 60),
        ("Category", 20),
        ("Condition", 15),
        ("Availability", 15),
        ("Quantity", 12),
        ("SKU", 15),
    ]

    header_fill = PatternFill(start_color="1877F2", end_color="1877F2", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=11)

    for col_idx, (header, width) in enumerate(headers, start=1):
        cell = ws.cell(row=4, column=col_idx)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")
        ws.column_dimensions[get_column_letter(col_idx)].width = width

    ws.row_dimensions[4].height = 22

    # Row 5 onwards: empty (users fill these in or exporter appends here)

    output_path = Path(__file__).parent.parent / "templates" / "fb_marketplace_template.xlsx"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(output_path))
    print(f"Template saved to {output_path}")


if __name__ == "__main__":
    generate()

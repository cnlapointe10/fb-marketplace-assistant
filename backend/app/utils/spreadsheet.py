"""
Spreadsheet utilities for the FB Marketplace export.

Critical contract:
- detect_header_row scans up to MAX_SCAN_ROWS rows to locate the header.
- All rows ABOVE the header row are preserved exactly (never touched).
- All rows BELOW the header row are cleared before appending new data.
"""

from __future__ import annotations

from io import BytesIO

import openpyxl
from openpyxl.worksheet.worksheet import Worksheet

MAX_SCAN_ROWS = 50

# FB Marketplace known header column names (case-insensitive)
KNOWN_FB_HEADERS: frozenset[str] = frozenset(
    {
        "title",
        "price",
        "description",
        "category",
        "condition",
        "availability",
        "quantity",
        "sku",
        "brand",
        "link",
        "image urls",
        "image url",
    }
)

REQUIRED_MATCH_COUNT = 2  # minimum known headers in a row to call it the header row


def detect_header_row(ws: Worksheet) -> int | None:
    """
    Scan rows top-to-bottom.
    Return the 1-based row index of the header row, or None if not found within MAX_SCAN_ROWS.
    """
    for row_idx, row in enumerate(ws.iter_rows(max_row=MAX_SCAN_ROWS), start=1):
        cell_values = [
            str(cell.value).strip().lower()
            for cell in row
            if cell.value is not None and str(cell.value).strip()
        ]
        matches = sum(1 for v in cell_values if v in KNOWN_FB_HEADERS)
        if matches >= REQUIRED_MATCH_COUNT:
            return row_idx
    return None


def build_column_index(
    ws: Worksheet,
    header_row: int,
    column_map: dict[str, str],
) -> dict[str, str]:
    """
    Returns {field_name: column_letter} for each field in column_map whose
    header value was found in the spreadsheet header row.
    Matching is case-insensitive.
    """
    result: dict[str, str] = {}
    for cell in ws[header_row]:
        if cell.value is None:
            continue
        cell_val = str(cell.value).strip()
        for field, expected_header in column_map.items():
            if cell_val.lower() == expected_header.lower():
                result[field] = cell.column_letter
                break
    return result


def clear_data_rows(ws: Worksheet, header_row: int) -> None:
    """
    Delete all rows strictly below header_row.
    Deletes from bottom up to avoid row-index shifting.
    """
    max_row = ws.max_row
    if max_row <= header_row:
        return
    # Delete rows from bottom to (header_row + 1)
    for row_idx in range(max_row, header_row, -1):
        ws.delete_rows(row_idx)


def write_data_row(
    ws: Worksheet,
    col_index: dict[str, str],
    row_data: dict,
    row_num: int,
) -> None:
    """Write one listing's data dict to the given row number."""
    for field, col_letter in col_index.items():
        value = row_data.get(field)
        if value is not None:
            ws[f"{col_letter}{row_num}"] = value


def build_export_bytes(
    template_path: str,
    listings_data: list[dict],
    column_map: dict[str, str],
) -> bytes:
    """
    Load the template, locate the header row, clear existing data rows,
    append new rows, and return the resulting workbook as bytes.

    Raises ValueError if the header row cannot be found and there are no
    column_map matches (i.e., we have no idea where to write).
    """
    wb = openpyxl.load_workbook(template_path, keep_vba=False, data_only=False)
    ws = wb.active

    header_row = detect_header_row(ws)
    if header_row is None:
        # Fallback: create a minimal header at row 1
        header_row = 1
        for col_idx, header_name in enumerate(column_map.values(), start=1):
            ws.cell(row=1, column=col_idx).value = header_name

    col_index = build_column_index(ws, header_row, column_map)

    if not col_index:
        raise ValueError(
            f"No columns from the column map were found in the template header row {header_row}. "
            f"Expected: {list(column_map.values())}"
        )

    clear_data_rows(ws, header_row)

    for i, row_data in enumerate(listings_data):
        write_data_row(ws, col_index, row_data, header_row + 1 + i)

    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()

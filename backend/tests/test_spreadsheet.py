import pytest
from openpyxl import Workbook

from app.utils.spreadsheet import (
    build_column_index,
    build_export_bytes,
    clear_data_rows,
    detect_header_row,
)


@pytest.fixture
def template_wb():
    """Workbook that mimics the real FB Marketplace template structure."""
    wb = Workbook()
    ws = wb.active
    # Preamble rows (must be preserved)
    ws["A1"] = "Facebook Marketplace Catalog Upload Template"
    ws["A2"] = "Instructions: Do not modify the header row below."
    ws["A3"] = ""
    # Header row at row 4
    ws["A4"] = "Title"
    ws["B4"] = "Price"
    ws["C4"] = "Description"
    ws["D4"] = "Category"
    ws["E4"] = "Condition"
    # Old data rows that should be cleared
    ws["A5"] = "Old Item 1"
    ws["B5"] = 50.00
    ws["C5"] = "Old description"
    ws["A6"] = "Old Item 2"
    ws["B6"] = 75.00
    return wb


def test_detect_header_row_at_row_4(template_wb):
    assert detect_header_row(template_wb.active) == 4


def test_detect_header_row_at_row_1():
    wb = Workbook()
    ws = wb.active
    ws["A1"] = "Title"
    ws["B1"] = "Price"
    ws["C1"] = "Description"
    assert detect_header_row(ws) == 1


def test_detect_header_row_returns_none_if_not_found():
    wb = Workbook()
    ws = wb.active
    ws["A1"] = "Random text"
    ws["A2"] = "More random text"
    assert detect_header_row(ws) is None


def test_clear_data_rows_preserves_preamble(template_wb):
    ws = template_wb.active
    clear_data_rows(ws, header_row=4)
    # Preamble preserved
    assert ws["A1"].value == "Facebook Marketplace Catalog Upload Template"
    assert ws["A2"].value is not None
    # Header preserved
    assert ws["A4"].value == "Title"
    # Data rows cleared
    assert ws["A5"].value is None
    assert ws["A6"].value is None


def test_clear_data_rows_preserves_header(template_wb):
    ws = template_wb.active
    clear_data_rows(ws, header_row=4)
    assert ws["A4"].value == "Title"
    assert ws["B4"].value == "Price"
    assert ws["E4"].value == "Condition"


def test_build_column_index(template_wb):
    ws = template_wb.active
    col_map = {
        "generated_title": "Title",
        "generated_price": "Price",
        "generated_description": "Description",
        "category": "Category",
        "condition": "Condition",
    }
    index = build_column_index(ws, 4, col_map)
    assert index["generated_title"] == "A"
    assert index["generated_price"] == "B"
    assert index["category"] == "D"


def test_build_column_index_case_insensitive():
    wb = Workbook()
    ws = wb.active
    ws["A1"] = "TITLE"
    ws["B1"] = "price"
    col_map = {"t": "TITLE", "p": "Price"}
    index = build_column_index(ws, 1, col_map)
    assert "t" in index
    assert "p" in index


def test_build_export_bytes_end_to_end(template_wb, tmp_path):
    """Full round-trip: load template, clear old data, append new rows, check result."""
    template_path = tmp_path / "template.xlsx"
    template_wb.save(str(template_path))

    col_map = {
        "generated_title": "Title",
        "generated_price": "Price",
        "generated_description": "Description",
        "category": "Category",
        "condition": "Condition",
    }
    listings = [
        {
            "generated_title": "Test Widget",
            "generated_price": 29.99,
            "generated_description": "A fine widget",
            "category": "Electronics",
            "condition": "Good",
        }
    ]

    xlsx_bytes = build_export_bytes(str(template_path), listings, col_map)
    assert len(xlsx_bytes) > 0

    # Re-open and verify
    from io import BytesIO
    import openpyxl

    wb2 = openpyxl.load_workbook(BytesIO(xlsx_bytes))
    ws2 = wb2.active

    # Preamble still intact
    assert ws2["A1"].value == "Facebook Marketplace Catalog Upload Template"
    # Header intact
    assert ws2["A4"].value == "Title"
    # New data in row 5
    assert ws2["A5"].value == "Test Widget"
    assert ws2["B5"].value == 29.99
    # Old data replaced
    assert ws2["A6"].value is None

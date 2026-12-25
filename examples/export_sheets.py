"""Write each sheet of Judge_Link.xlsx to its own CSV file.

    python3 examples/export_sheets.py OUTPUT_FOLDER

Needs Python 3.8 or later and no packages. The workbook is read, never changed.

    dates    written as YYYY-MM-DD
    numbers  written with the digits the workbook stores, so an id stays 1377086, not 1377086.0
    text     written exactly as stored: spaces, accents and any leading zeros are kept
    blanks   left empty, and blank rows and columns stay, so CSV positions match the sheet

The CSV files are UTF-8.
"""
import argparse
import csv
import datetime
import posixpath
import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

WORKBOOK = Path(__file__).resolve().parent.parent / "Judge_Link.xlsx"

# An .xlsx file is a zip of XML files, and these prefixes are part of its tag names.
MAIN = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
RELATION = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"

# Excel stores a date as a number of days. Counting from here is right from 1 March 1900 on.
DAY_ZERO = datetime.date(1899, 12, 30)
BUILT_IN_DATE_FORMATS = {"14", "15", "16", "17", "22"}


def read_workbook(path=WORKBOOK):
    """Return {sheet name: rows}. Every row is a list of strings, as wide as the sheet."""
    with zipfile.ZipFile(path) as book:
        shared = shared_text(book)
        dates = date_styles(book)
        links = ET.fromstring(book.read("xl/_rels/workbook.xml.rels"))
        targets = {link.get("Id"): link.get("Target") for link in links}
        sheets = {}
        for sheet in ET.fromstring(book.read("xl/workbook.xml")).iter(MAIN + "sheet"):
            part = posixpath.join("/xl", targets[sheet.get(RELATION + "id")]).lstrip("/")
            with book.open(part) as xml:
                sheets[sheet.get("name")] = read_rows(xml, shared, dates)
    return sheets


def shared_text(book):
    """Excel usually keeps all text in one list, and cells give positions in it."""
    if "xl/sharedStrings.xml" not in book.namelist():
        return []
    return [all_text(item) for item in ET.fromstring(book.read("xl/sharedStrings.xml"))]


def all_text(element):
    return "".join(piece.text or "" for piece in element.iter(MAIN + "t"))


def date_styles(book):
    """The cell styles that show a number as a date. Nothing else marks a cell as a date."""
    styles = ET.fromstring(book.read("xl/styles.xml"))
    custom = {f.get("numFmtId"): f.get("formatCode") for f in styles.iter(MAIN + "numFmt")}
    found = set()
    for number, style in enumerate(styles.find(MAIN + "cellXfs")):
        date_format = style.get("numFmtId")
        # Drop quoted words, escaped characters and [colors], then look for a day or a year.
        code = re.sub(r'"[^"]*"|\\.|\[[^]]*\]', "", custom.get(date_format, ""))
        if date_format in BUILT_IN_DATE_FORMATS or re.search("[dy]", code, re.IGNORECASE):
            found.add(str(number))
    return found


def read_rows(xml, shared, dates):
    cells = {}
    for _, row in ET.iterparse(xml):
        if row.tag == MAIN + "row":
            for cell in row:
                text = cell_text(cell, shared, dates)
                if text:
                    cells[int(row.get("r")), column_number(cell.get("r"))] = text
            row.clear()
    height = max((row for row, _ in cells), default=0)
    width = max((column for _, column in cells), default=0)
    return [[cells.get((row, column), "") for column in range(1, width + 1)]
            for row in range(1, height + 1)]


def column_number(reference):
    """Turn a cell reference into its column number: A1 is 1, D7 is 4, AA3 is 27."""
    number = 0
    for letter in re.match("[A-Z]+", reference).group():
        number = number * 26 + ord(letter) - ord("A") + 1
    return number


def cell_text(cell, shared, dates):
    kind = cell.get("t", "n")
    if kind == "inlineStr":
        return all_text(cell)
    value = cell.findtext(MAIN + "v") or ""
    if value and kind == "s":
        return shared[int(value)]
    if value and kind == "n" and cell.get("s") in dates:
        return str(DAY_ZERO + datetime.timedelta(days=int(value)))
    return value


def main():
    parser = argparse.ArgumentParser(description="Write each sheet of Judge_Link.xlsx to CSV.")
    parser.add_argument("folder", type=Path, help="where to put the CSV files")
    parser.add_argument("--workbook", type=Path, default=WORKBOOK,
                        help="read this .xlsx file instead, such as an earlier release")
    options = parser.parse_args()
    options.folder.mkdir(parents=True, exist_ok=True)
    for name, rows in read_workbook(options.workbook).items():
        path = options.folder / f"{name}.csv"
        with open(path, "w", newline="", encoding="utf-8") as file:
            csv.writer(file, lineterminator="\n").writerows(rows)
        print(f"{path}: {len(rows):,} rows, {len(rows[0]) if rows else 0} columns")


if __name__ == "__main__":
    main()

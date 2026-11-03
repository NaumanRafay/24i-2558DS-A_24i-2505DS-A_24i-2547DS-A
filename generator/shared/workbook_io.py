import hashlib
import json
import math
from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill
from generator.shared.schema import SCHEMA, TEXT, empty_case, sorted_rows


def write_workbook(cases, path):
    book = Workbook()
    book.remove(book.active)
    for name, columns in SCHEMA.items():
        sheet = book.create_sheet(name)
        sheet.append(columns)
        excel_row = 2
        for case in sorted(cases, key=lambda c: c["_id"]):
            for data in sorted_rows(name, case[name]):
                values = [case["_id"]] + [data[f] for f in columns[1:]]
                sheet.append(values)
                for index, field in enumerate(columns, 1):
                    cell = sheet.cell(excel_row, index)
                    if field in TEXT:
                        cell.data_type = "s"
                        cell.number_format = "@"
                excel_row += 1
        sheet.freeze_panes = "B2"
        sheet.auto_filter.ref = sheet.dimensions
        for cell in sheet[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="17365D")
        for col in sheet.columns:
            field = columns[col[0].column - 1]
            sheet.column_dimensions[col[0].column_letter].width = 55 if field in {"text", "report_a", "report_b", "pattern"} else max(13, len(field) + 2)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    book.save(path)
    book.close()


def read_workbook(path):
    errors, cases = [], {}
    book = load_workbook(path, data_only=False)
    if book.sheetnames != list(SCHEMA):
        errors.append("WORKBOOK V1_SHEETS exact sheet names/order required")
    for name, fields in SCHEMA.items():
        if name not in book.sheetnames:
            continue
        sheet = book[name]
        if list(sheet.merged_cells.ranges):
            errors.append(f"WORKBOOK V1_MERGE {name}")
        headers = [cell.value for cell in sheet[1]]
        if headers != fields:
            errors.append(f"WORKBOOK V1_HEADER {name} expected={fields} actual={headers}")
            continue
        previous = None
        for cells in sheet.iter_rows(min_row=2):
            values, valid = [], True
            for cell, field in zip(cells, fields):
                value = cell.value
                label = f"{name}!{cell.coordinate}"
                if cell.data_type == "f":
                    errors.append(f"WORKBOOK V1_FORMULA {label}")
                    valid = False
                elif field in TEXT:
                    if not isinstance(value, str) or not value.isascii() or cell.data_type not in {"s", "inlineStr"}:
                        errors.append(f"WORKBOOK V1_TEXT {label}")
                        valid = False
                elif cell.data_type != "n" or isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or int(value) != value:
                    errors.append(f"WORKBOOK V1_INTEGER {label}")
                    valid = False
                else:
                    value = int(value)
                values.append(value)
            if not valid:
                continue
            key = tuple(values)
            if previous is not None and key < previous:
                errors.append(f"WORKBOOK V1_ORDER {name} row={cells[0].row}")
            previous = key
            cid = values[0]
            if cid not in cases:
                cases[cid] = empty_case(cid)
            cases[cid][name].append(dict(zip(fields[1:], values[1:])))
    book.close()
    return list(cases.values()), errors


def content_hash(cases):
    content = []
    for name, fields in SCHEMA.items():
        content.append([name, fields])
        for case in sorted(cases, key=lambda c: c["_id"]):
            for data in case[name]:
                content.append([case["_id"]] + [data[f] for f in fields[1:]])
    return hashlib.sha256(json.dumps(content, ensure_ascii=True, separators=(",", ":")).encode()).hexdigest()


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

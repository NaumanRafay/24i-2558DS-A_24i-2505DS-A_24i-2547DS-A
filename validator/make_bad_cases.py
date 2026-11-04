import copy
import json
import shutil
from pathlib import Path
from openpyxl import load_workbook
from generator.shared.schema import ALPHABET
from generator.shared.workbook_io import read_workbook, write_workbook, file_hash
from generator.claims import windows_opt
from validator.reference import occurrences


def change(cases, number):
    by_number = {c["cases"][0]["case_no"]: c for c in cases}
    a, b = by_number[0], by_number[2]
    if number == 1:
        a["crates"][0]["weight"] = 0
    elif number == 2:
        a["cases"][0]["target_0"] = 0
    elif number == 3:
        first = next(r["road_no"] for r in a["waves"] if r["wave_no"] == 0)
        next(r for r in a["waves"] if r["wave_no"] == 1)["road_no"] = first
    elif number == 4:
        a["claims"][0]["cargo_opt"] += 1
    elif number == 5:
        a["rations"][0]["planted"] = 1-a["rations"][0]["planted"]
    elif number == 7:
        b["radio_patterns"][0]["count"] += 1
    elif number == 8:
        b["tour"][2]["site_no"] = b["tour"][1]["site_no"]
    elif number == 9:
        targets = {b["cases"][0][f"target_{i}"] for i in range(3)}
        for r in b["locations"]:
            if r["type"] == "S" and r["loc_id"] not in targets:
                r["type"] = "J"
    elif number == 10:
        b["safety_rules"][0]["lit_2"] = b["safety_rules"][0]["lit_1"]
    elif number == 14:
        crates = by_number[46]["crates"]
        other = len(crates)//2
        for f in ["value", "weight", "expiry", "serial"]:
            crates[0][f], crates[other][f] = crates[other][f], crates[0][f]
    elif number == 15:
        by_number[47]["cases"][0]["capacity"] = 38
    elif number == 16:
        for r in by_number[48]["roads"]:
            r["minutes"] = 1
        for r in by_number[48]["locations"]:
            r["penalty"] = 0
    elif number == 17:
        c = by_number[49]
        length = sum(len(r["text"]) for r in c["radio_log"])
        a_symbol = c["radio_patterns"][0]["pattern"][0]
        b_symbol = c["radio_patterns"][2]["pattern"][-1]
        separator = next(s for s in ALPHABET if s not in {a_symbol, b_symbol})
        text = a_symbol*100+separator+(ALPHABET*((length+37)//38))[:length-101]
        for r in c["radio_log"]:
            start = (r["part"]-1)*10000
            r["text"] = text[start:start+10000]
        for r in c["radio_patterns"]:
            r["count"] = occurrences(text, r["pattern"])
    elif number == 18:
        for k in range(20):
            for r in by_number[k]["roads"]:
                r["minutes"] = 1
            for r in by_number[k]["locations"]:
                r["penalty"] = 0 if r["loc_id"] == 0 else 2
    elif number == 19:
        for k in range(20, 46):
            c = by_number[k]
            original = c["safety_rules"]
            c["safety_rules"] = []
            for i in range(4*c["cases"][0]["safety_vars"]):
                r = dict(original[i%len(original)])
                r["rule_no"] = i
                c["safety_rules"].append(r)
    elif number == 20:
        c = by_number[5]
        c["windows"] = copy.deepcopy(a["windows"])
        count, value = windows_opt(c["windows"])
        c["claims"][0]["window_count_opt"] = count
        c["claims"][0]["window_value_opt"] = value


EXPECTED = ["V2_VALUE", "V3_TARGET", "V4_WAVE_DISJOINT", "V5_CLAIM", "V6_RATIONS",
            "V1_ID_SET", "V5_PATTERN_COUNT", "V6_TOUR", "V7_COAST_SHELTERS", "V3_CLAUSE",
            "V1_HEADER", "V1_FORMULA", "V1_MERGE", "V8_T46", "V8_T47", "V8_T48_COST",
            "V8_T49_REPEAT", "V7_ROUTE", "V7_RATIO_BINS", "V7_DUPLICATE"]


def create(source="cases.xlsx", destination="validator/tests"):
    cases, errors = read_workbook(source)
    if errors:
        raise ValueError("Source workbook structure invalid: " + "; ".join(errors))
    folder = Path(destination)
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, folder/"valid_control.xlsx")
    manifest = {"source_sha256": file_hash(source), "source_cases": ["62-00", "62-02"], "tests": []}
    for number, expected in enumerate(EXPECTED, 1):
        mutated = copy.deepcopy(cases)
        change(mutated, number)
        path = folder/f"bad_{number:02d}.xlsx"
        write_workbook(mutated, path)
        if number in [6, 11, 12, 13]:
            book = load_workbook(path)
            if number == 6:
                sheet = book["cases"]
                for cells in sheet.iter_rows(min_row=2):
                    if cells[0].value == "62-02":
                        cells[0].value = "62-2"
                        break
            elif number == 11:
                book["crates"]["B1"] = "wrong_header"
            elif number == 12:
                book["crates"]["D2"] = "=1+1"
            else:
                book["crates"].merge_cells("D2:E2")
            book.save(path)
            book.close()
        manifest["tests"].append({"file": path.name, "expected": expected, "sha256": file_hash(path)})
        print(f"Created {path.name}, expects {expected}", flush=True)
    (folder/"manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


if __name__ == "__main__":
    create()

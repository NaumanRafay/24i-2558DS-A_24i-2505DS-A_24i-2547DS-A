import argparse
import json
import platform
from datetime import datetime, timezone, timedelta
from pathlib import Path
from generator.shared.workbook_io import read_workbook, content_hash, file_hash
from validator.checks import check_case, check_variety
from validator.evidence import source_hash


def validate(path, seed=62):
    lines, errors, stats = [], [], []
    try:
        cases, structural = read_workbook(path)
    except Exception as exc:
        return {"ok": False, "errors": [f"WORKBOOK V1_READ {type(exc).__name__}: {exc}"], "cases": [], "stats": []}
    errors.extend(structural)
    ids = [c["_id"] for c in cases]
    if set(ids) != {f"{seed}-{k:02d}" for k in range(50)} or len(ids) != 50:
        errors.append("WORKBOOK V1_ID_SET expected exactly 50 correctly formatted case IDs")
    if not structural:
        for case in sorted(cases, key=lambda c: c["_id"]):
            failures, metrics = check_case(case, seed)
            errors.extend(failures)
            stats.append(metrics)
            lines.append(f"{'FAIL' if failures else 'PASS'} {case['_id']} V1-V8 applicable checks")
        if not errors:
            failures, bins = check_variety(cases, stats)
            errors.extend(failures)
            lines.append(f"Safety ratio bins: {bins}")
        else:
            lines.append("Global variety checks deferred because prerequisite case checks failed")
    if not errors:
        lines.append("PASS WORKBOOK global variety and module uniqueness")
    return {"ok": not errors, "errors": errors, "lines": lines, "cases": cases, "stats": stats}


def main():
    parser = argparse.ArgumentParser(description="Independently validate saved LIFELINE data")
    parser.add_argument("input", nargs="?", default="cases.xlsx")
    parser.add_argument("--seed", type=int, default=62)
    parser.add_argument("--report", default="validation_report.txt")
    parser.add_argument("--metrics", help="Optional JSON metrics path, for report preparation")
    args = parser.parse_args()
    result = validate(args.input, args.seed)
    header = [f"Run: {datetime.now(timezone(timedelta(hours=5))).isoformat()}", f"Python: {platform.python_version()}", f"Input: {args.input}"]
    if Path(args.input).exists():
        header.append(f"SHA256: {file_hash(args.input)}")
    text = "\n".join(header + result.get("lines", []) + result["errors"] + ["OVERALL PASS" if result["ok"] else "OVERALL FAIL"])+"\n"
    Path(args.report).write_text(text, encoding="utf-8")
    print(text)
    if result["ok"] and args.metrics:
        payload = {"input_sha256": file_hash(args.input), "source_sha256": source_hash(), "content_sha256": content_hash(result["cases"]), "stats": result["stats"]}
        Path(args.metrics).write_text(json.dumps(payload, indent=2), encoding="utf-8")
    raise SystemExit(0 if result["ok"] else 1)


if __name__ == "__main__":
    main()

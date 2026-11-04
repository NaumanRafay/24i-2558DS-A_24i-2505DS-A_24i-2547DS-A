import json
import platform
import unittest
from datetime import datetime, timezone, timedelta
from pathlib import Path
from generator.shared.workbook_io import file_hash
from validator.evidence import source_hash
from validator.main import validate
from validator.make_bad_cases import create


def main():
    positive = validate("cases.xlsx")
    lines = [f"Run: {datetime.now(timezone(timedelta(hours=5))).isoformat()}", f"Python: {platform.python_version()}",
             f"Input SHA256: {file_hash('cases.xlsx')}", f"Source SHA256: {source_hash()}"]
    lines += positive.get("lines", [])+positive["errors"]
    if not positive["ok"]:
        Path("validation_report.txt").write_text("\n".join(lines+["OVERALL FAIL: positive control failed"]), encoding="utf-8")
        raise SystemExit("Fix the positive workbook first; corruption tests were not run")
    lines.append("Per-case recomputed metrics:")
    lines.extend(json.dumps(s, sort_keys=True) for s in positive["stats"])
    suite = unittest.defaultTestLoader.loadTestsFromName("validator.unit_tests")
    unit_result = unittest.TextTestRunner(verbosity=2).run(suite)
    lines.append(f"Unit tests: run={unit_result.testsRun} failures={len(unit_result.failures)} errors={len(unit_result.errors)}")
    for test, trace in unit_result.failures+unit_result.errors:
        lines.append(str(test)+"\n"+trace)
    manifest = create()
    results = []
    control = validate("validator/tests/valid_control.xlsx")
    lines.append(f"Positive fixture: {'PASS' if control['ok'] else 'FAIL'}")
    for entry in manifest["tests"]:
        print(f"Checking {entry['file']}", flush=True)
        path = Path("validator/tests")/entry["file"]
        result = validate(path)
        diagnostics = "\n".join(result["errors"])
        passed = not result["ok"] and entry["expected"] in diagnostics
        results.append({**entry, "passed": passed, "diagnostics": result["errors"]})
        lines.append(f"{'PASS' if passed else 'FAIL'} rejection {entry['file']} expected={entry['expected']}")
        lines.extend(result["errors"])
    ok = unit_result.wasSuccessful() and control["ok"] and all(r["passed"] for r in results)
    payload = {"ok": ok, "input_sha256": file_hash("cases.xlsx"), "source_sha256": source_hash(),
               "unit_tests": unit_result.testsRun, "results": results}
    Path("validator/tests/suite_results.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    lines.append("OVERALL PASS" if ok else "OVERALL FAIL")
    Path("validation_report.txt").write_text("\n".join(lines)+"\n", encoding="utf-8")
    print(lines[-1])
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()

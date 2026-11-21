# Iteration 1 independent validator — Group 62

Our validator reads the saved workbook and independently checks its structure, data domains, references, witnesses, claims and trap properties. It reports failed rules and returns a nonzero exit code for invalid input.

## Run the validator

From the main project folder:

```powershell
python -m pip install openpyxl==3.1.5
Set-Location data/phase1
python -m validator.main cases.xlsx --report validation_reproduced.txt
python -m unittest validator.unit_tests -v
```

The workbook command checks the original 50 cases and writes a separate report. The unit-test command runs the six independent reference tests.

To rebuild the complete positive-control and corrupted-workbook evidence from `data/phase1/`:

```powershell
python -m validator.run_tests
```

This validates the positive workbook, runs the reference tests, recreates twenty independently corrupted copies and checks their rejection diagnostics. It replaces `validation_report.txt` with the complete suite output and can take several minutes because the fixtures are full workbooks.

## Rule coverage

| Rules | Checks |
|---|---|
| V1 | Exact sheets/headers, types, formulas, merged cells, IDs, tiers/scenarios and physical row order |
| V2 | Size/value bounds and capacity |
| V3 | Identifier uniqueness and references |
| V4 | Original road connectivity and bounded, disjoint waves |
| V5 | Overlapping pattern counts, edit upper bound and all six exact S claims |
| V6 | Planted feasible witnesses |
| V7 | Scenario signatures, global diversity and module uniqueness |
| V8 | All four constructed traps |

`reference.py` uses separate DP, permutation and bitmask routines. The route-trap check evaluates the cheapest among minimum-hop paths using BFS layers. Cargo ratios use integer cross-products; touching windows are compatible; phrase matches may overlap. A failed prerequisite can defer dependent checks, which remain distinct from passing checks.

## Saved fixtures

The fixture folder is `validator/tests/`. `valid_control.xlsx` is a complete valid 50-case workbook containing source cases 62-00 and 62-02 used by the targeted faults. Each corrupted fixture starts from the valid source independently.

| Copies | Deliberate faults |
|---|---|
| `bad_01`–`bad_05` | Case 62-00: zero crate weight, HQ target, repeated wave road, incorrect cargo claim, incorrect planted ration sum |
| `bad_06`–`bad_10` | Case 62-02: malformed ID, wrong pattern count, duplicate tour site, too few shelters, repeated variable in a clause |
| `bad_11`–`bad_13` | Wrong header, formula cell, merged cells |
| `bad_14`–`bad_17` | Broken dock-order, cargo-ratio, shortest-cost and near-miss traps |
| `bad_18`–`bad_20` | Missing S route counterexamples, missing safety-ratio bins, duplicated windows module |

`validator/tests/manifest.json` maps fixtures to expected rules and checksums. `validator/tests/suite_results.json` records the run outcomes, and `validation_report.txt` contains rejection diagnostics. The first ten fixtures exercise five faults on each of two source cases; the remaining fixtures cover structural, global and trap rules.

## Validation interpretations

The repeated-block rule uses a contiguous periodic run covering at least 90% of the log. Prefix frequency is compared conservatively with half the full log length. Module equality compares input content without `case_id`, including all sheets belonging to a multi-sheet module. These interpretations are applied consistently to the generated workbook.

This workbook suite belongs to Iteration 1. Iteration 2 algorithm correctness and fault injection are implemented separately in the main `tests/` folder.

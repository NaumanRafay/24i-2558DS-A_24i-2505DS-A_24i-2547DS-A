# LIFELINE independent validator - Group 62

Use Python 3.10 or newer. Run from the submission's top-level folder, not from inside validator/.

Install the only runtime dependency if needed:

```powershell
python -m pip install openpyxl==3.1.5
```

Validate the workbook and print PASS or the broken rules for every case:

```powershell
python -m validator.main cases.xlsx --report validation_report.txt
```

Run all six reference tests, the positive control, and twenty deliberately corrupted copies; this produces the complete required validation report:

```powershell
python -m validator.run_tests
```

The second command independently validates the positive workbook, runs unit tests, regenerates each damaged copy from the positive source, and verifies rejection with the intended diagnostic. It can take several minutes because it writes and checks complete 50-case workbooks. Run it after the first command when preparing the final submission: it replaces validation_report.txt with the full passing-case and bad-copy evidence. All tests are rerunnable; never handwrite PASS output.

Optional quick reference-test command:

```powershell
python -m unittest validator.unit_tests -v
```

## Checks

V1: exact sheets/headers, types, formulas, merged cells, IDs, tiers/scenarios and physical row order. V2: all size/value bounds and capacity. V3: identifiers/references. V4: original road connectivity and disjoint bounded waves. V5: overlapping pattern counts, valid edit upper bound and all six exact S claims. V6: planted witnesses. V7: scenario signatures, global diversity and module uniqueness. V8: all four traps.

reference.py uses separate DP, permutation and bitmask routines. A cheapest-among-minimum-hop calculation checks every minimum-hop route via BFS layers. Ratios use integer cross-products; touching windows are compatible; phrase matches overlap. Invalid input returns nonzero and is never silently repaired. A prerequisite failure may defer dependent global checks; it is not reported as a pass.

## Retained test fixtures

tests/valid_control.xlsx contains the valid source cases 62-00 and 62-02 within the complete valid 50-case workbook. Each bad file is a fresh independent copy, not a cumulatively damaged workbook.

| Copies | Source and deliberate fault |
|---|---|
| bad_01 to bad_05 | 62-00: zero crate weight; HQ target; repeated wave road; incorrect cargo claim; incorrect planted ration sum |
| bad_06 to bad_10 | 62-02: malformed ID; wrong pattern count; duplicate tour site; too few shelters; repeated variable in a clause |
| bad_11 to bad_13 | Wrong header, formula cell, merged cells |
| bad_14 to bad_17 | Broken dock-order, cargo-ratio, shortest-cost and near-miss traps |
| bad_18 to bad_20 | Missing S route counterexamples, missing safety ratio bins, duplicated windows module |

tests/manifest.json maps files to the expected rules and checksums. tests/suite_results.json records the actual run outcomes; validation_report.txt includes their rejection diagnostics. The first ten copies alone meet the two-cases/five-faults-each minimum; the rest exercise high-risk global and trap rules.

The repeated-block rule uses a contiguous periodic run covering at least 90% of the log. Prefix frequency is compared conservatively with half the full log length. Module equality compares input content without case_id, including combined multi-sheet modules; metadata alone cannot create variety. These interpretations are explicit, and the generated dataset satisfies them.

The proposal and approach note are supplied as finished PDFs. No PDF authoring program or document-setup workflow is required to run this submission.

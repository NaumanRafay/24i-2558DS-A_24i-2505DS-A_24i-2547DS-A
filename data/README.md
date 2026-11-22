# Project data

We use `master_release_v1/` as the operational dataset for Iteration 2. Our original Iteration 1 files are retained separately in `phase1/` so the generated workbook and validation process remain available for reference.

| Item | Contents and purpose |
|---|---|
| `master_release_v1/` | The eight operational CSV tables, original release checksum list and a guide to the release |
| `manifest.json` | Release name, group seed 62 and the SHA-256 fingerprints of the operational CSV files |
| `dataset_issues.md` | Wave-label compatibility, row-order assumptions and radio-report multiplicity |
| `one_based_wave_cases.json` | Case IDs affected by the one-based wave-label convention |
| `phase1/cases.xlsx` | Our group's original generated 50-case workbook |
| `phase1/generator/` | Deterministic workbook generator and shared schema/I/O helpers |
| `phase1/validator/` | Independent validator, reference routines and corrupted-workbook fixtures |
| `phase1/validation_report.txt` | Saved Iteration 1 validation results |
| `phase1/approach.pdf` | Iteration 1 approach document |
| `phase1/members.txt` | Original group details; the repository link is in the main-folder `repository.txt` |

The engine joins tables using the released `case_id`. It parses group identifiers as strings, retains case-metadata order for sampling and explicitly orders module rows before algorithm execution. Our original XLSX is provenance; operational campaigns and experimental pools use the master CSV release.

From the main project folder, verify the operational release with:

```powershell
python -m src.main verify
```

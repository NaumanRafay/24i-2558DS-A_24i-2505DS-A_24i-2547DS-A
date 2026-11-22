# Master dataset — master_release_v1

We use the combined course release dated 12 November 2026 for Iteration 2 operations and experiments. It contains Iteration 1 data from 75 groups: 3,622 cases, comprising 1,429 S, 1,461 M, 440 L and 292 X cases. The course release notes describe accepted cases as having passed staff validation; excluded cases leave gaps in some groups' case numbers.

## Files and identifiers

This project includes eight UTF-8 CSV tables with header rows for A–D operations and claim checks. `CHECKSUMS.txt` records their SHA-256 hashes. Our loader verifies these files before campaign execution. Several tables exceed Excel's 1,048,576-row worksheet limit; load the CSVs programmatically to retain every row.

The table schemas follow the Iteration 1 workbook with two additional fields: `group_no`, identifying the source group, and `orig_case_id`, retaining that group's original case ID. We parse both as strings. The released `case_id`, such as `16-07`, is unique across the release and joins the tables. `case_no`, `tier` and `scenario` retain their source meanings.

## Tables

| Table | Rows | Content |
|---|---:|---|
| `cases` | 3,622 | one row per case: tier, scenario, capacity, targets and the parameters of each module |
| `crates` | 859,467 | relief crates (module A): category, weight, value, expiry, serial |
| `locations` | 979,481 | network locations (module B): type D/S/H/J and penalty; location 0 is the HQ |
| `roads` | 1,343,950 | roads between locations: minutes and cable cost |
| `waves` | 403,563 | road closures, one row per closed road, grouped in waves |
| `windows` | 1,535,262 | rescue windows (module C): start, finish, value |
| `incidents` | 3,193,832 | alarms (module D): arrival tick and priority |
| `claims` | 1,429 | tier S only: exhaustive-search optima for checking your algorithms |

## Use in our project

From the main project folder:

```powershell
python -m src.main verify
python -m src.main campaign --case 2-48 --both --output results_example
```

The engine loads the eight retained A–D and metadata/claim tables. The original release checksum list and manifest identify their provenance. `data/dataset_issues.md` explains the wave-label adapter, group-46 radio-report multiplicity and validation scope. The main README explains seed-62 sampling, the eight campaign cases and experimental construction.

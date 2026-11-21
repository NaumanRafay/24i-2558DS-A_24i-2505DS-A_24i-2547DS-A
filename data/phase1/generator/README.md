# Iteration 1 dataset generator — Group 62

We generated our original 50-case workbook with seed 62. This generator is retained as Iteration 1 provenance; the Iteration 2 engine uses the combined master release.

## Run the generator

From the main project folder, install the workbook dependency and enter the preserved Iteration 1 folder:

```powershell
python -m pip install openpyxl==3.1.5
Set-Location data/phase1
python -m generator.main --seed 62 --output cases_reproduced.xlsx
python -m validator.main cases_reproduced.xlsx --report validation_reproduced.txt
```

The reproduced workbook uses a separate filename so the original `cases.xlsx` remains available for comparison. The generator writes the specified 20 sheets using integer fields, plain ASCII text cells and ordered rows. Cases 00–19 are S, 20–39 are M, 40–45 are L and 46–49 are X. It generates every data module, including those outside our selected Iteration 2 implementation scope.

## Source files

| File or folder | Responsibility |
|---|---|
| `main.py` | Assemble cases and enforce deterministic module uniqueness |
| `data.py` | Generate crates, capacity, radio data, rescue windows and alarms |
| `network.py` | Generate connected roads, destinations, penalties and closure waves |
| `planted.py` | Generate tours, covers, safety assignments, rations, dimensions and prices |
| `claims.py` | Compute S-case claims using exhaustive cargo/window subsets, drum compositions, tour permutations and sensor-node subsets |
| `shared/` | Schema and Excel I/O helpers shared with the validator |

The validator's reference algorithms recompute the answers independently; sharing schema and I/O helpers does not share the optimal-answer routines.

## Reproducibility and constructed cases

Each case uses `random.Random(seed * 100 + case_no)`. Module-uniqueness retries discard a deterministic number of draws. The recorded original workbook used Python 3.12.14 and openpyxl 3.1.5. Reproduction compares ordered typed cell contents because XLSX archive timestamps can change the binary file hash.

The four trap cases are constructed programmatically: monotone cargo at case 46, a capacity-20 ratio-greedy counterexample at 47, an expensive direct route with a long alternative tail at 48, and repeated-symbol radio near misses at 49. Scenario quotas and planted witnesses are checked independently from the saved workbook. Feasible planted witnesses are distinguished from optimal claims.

The generator uses standard Python containers and sorting for data handling, with openpyxl for workbook I/O. Core claims are computed by the project's own routines. See the validator README for the full rule checks and corrupted-workbook suite.

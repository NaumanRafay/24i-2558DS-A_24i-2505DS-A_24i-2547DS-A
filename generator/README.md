# LIFELINE dataset generator - Group 62

Run commands from the submission's top-level folder (the folder containing cases.xlsx, generator/ and validator/).

Install the only runtime dependency:

```powershell
python -m pip install openpyxl==3.1.5
```

One command reproduces all 50 cases from the official group seed:

```powershell
python -m generator.main --seed 62 --output cases.xlsx
```

Close Excel before overwriting a workbook it has open. Never manually edit the submitted dataset. The generator writes exactly the specified 20 sheets and uses plain ASCII text cells, integer fields and sorted rows. Cases 00-19 are S, 20-39 M, 40-45 L and 46-49 X. All data modules are generated, including those outside the proposed Phase 2 scope.

## Source files

- main.py: case assembly and deterministic module-uniqueness checks.
- data.py: crates/capacity, radio logs/reports/patterns, rescue windows and alarms.
- network.py: connected roads, destinations, penalties and closure waves.
- planted.py: tours, sensor covers, satisfied safety rules, rations, dimensions and prices.
- claims.py: exhaustive S cargo/window subsets, drum compositions, tour permutations and sensor-node subsets.
- shared/: schema and Excel I/O used by both programs. Sharing I/O does not share optimal-answer algorithms; validator/reference.py independently recomputes them.

Each case uses random.Random(seed*100+case_no). Duplicate-module retries discard a deterministic number of draws. No clock or system entropy affects the dataset. The executed validation report records Python version; the final workbook was generated using Python 3.12.14 and openpyxl 3.1.5. Reproducibility is checked on ordered typed cell contents, because XLSX archive timestamps may change binary hashes.

The four traps are constructed programmatically: monotone cargo (46), capacity-20 ratio-greedy counterexample (47), expensive direct route plus long tail (48), and repeated-symbol near misses (49). Scenario quotas and planted witnesses are built into the constructors, then verified independently from the saved file. A planted feasible witness is not assumed optimal.

The generator uses Python standard containers/sorting for data handling and openpyxl only for workbook I/O. It does not use a library to solve the core claims. Code and documentation were prepared with AI assistance; group members remain responsible for understanding the submission.

After generation, run the independent validator using validator/README.md. A newly written workbook is not automatically a passing workbook.

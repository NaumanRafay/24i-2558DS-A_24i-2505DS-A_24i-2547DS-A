# LIFELINE relief command engine

**Group 62, DS-A:** Nauman Rafay (24i-2558), Ahmed Sohail (24i-2505), Saad Sabir (24i-2547).

LIFELINE coordinates relief loading, route planning, rescue-window scheduling and emergency alarms during a seven-day campaign. In Iteration 1, we generated and independently validated our group's dataset. In Iteration 2, we implement our four proposed algorithm pairs and evaluate them using the combined course dataset, `master_release_v1`.

## Setup and first run

Run these commands from the project's main folder. Use Python 3.12 or newer. Our recorded performance round used Python 3.13.12 on Windows 11.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m src.main run --data data/master_release_v1 --seed 62 --output results_rerun_campaign
```

This checks the master CSV checksums and headers, runs all eight campaign cases with both algorithm families, prints daily summaries and writes detailed JSON and CSV outputs. Each output includes the actual transformed input, decisions and invariant checks. The core engine and correctness tests use the Python standard library. NumPy, SciPy and Matplotlib support analysis and plots; openpyxl supports our Iteration 1 workbook tools.

The remaining examples use `python` from an environment containing the installed dependencies. With the environment above, it can be replaced with `.venv\Scripts\python.exe`.

```powershell
python -m src.main verify
python -m src.main campaign --case 2-48 --both --output results_demo_route
python -m unittest discover -s tests -v
python tests/fault_injection.py
python tests/master_claims.py
python tests/verify_instances.py
```

## Project contents

| File or folder | Purpose |
|---|---|
| `src/` | CSV loading, input validation, algorithms, campaign coordination, experimental inputs, measurements and analysis |
| `tests/` | Unit, integration, independent-reference, fault-injection and reproducibility checks |
| `data/` | Operational master release, data manifest, compatibility notes and Iteration 1 provenance |
| `results/` | Raw runs, summaries, comparisons, growth fits, campaign decisions, plots, screenshots and verification evidence |
| `proposal/` | Original proposal and explanation of implementation choices |
| `prediction_log.md` | Committed pre-experiment numerical forecasts and the measured review |
| `report.pdf`, `report.docx` | Project report and editable source with native tables |
| `REPRODUCTION.md` | Commands and comparison criteria for reproducing the project |
| `LIVE_DEMO.md` | Demonstration sequence using representative cases |
| `IMPLEMENTATION_PROGRESS.md` | Implemented capabilities and recorded verification results |
| `SUBMISSION_CHECKS.md` | Submission contents and technical verification guide |
| `repository.txt` | Existing GitHub repository link |

## Data and case selection

We use `master_release_v1` for all operational campaigns and experimental source data. It contains 3,622 cases from 75 groups across tiers S, M, L and X. The eight A–D CSV tables and the original release checksum list are retained in `data/master_release_v1/`. Our original workbook, generator, validator and saved validation evidence are in `data/phase1/`.

Tables join on released `case_id`. Group identifiers are strings, including `43R`. Sampling retains the released order of the case metadata. With seed 62, the starting offset is `62 % 7 = 6`, giving zero-based positions `6, 13, 20, ...` within each tier. Sampling selects repeatable source cases; it does not generate a new dataset on every run.

The seven-day campaign coverage set is **1-06, 1-13, 1-26, 1-33, 2-40, 6-17, 2-48 and 4-47**. Eight cases, seven days and two algorithm families produce 112 daily records. Independent cargo and scheduling claim checks use the first 20 eligible sampled S cases. Growth experiments use 30 constructed inputs across the six series described below.

The release contains both zero-based and one-based wave labels. We map each case's sorted distinct labels to zero-based logical positions before applying the campaign modulo rule. The source labels remain unchanged. This interpretation and the multiple radio-report rows in group 46 are explained in `data/dataset_issues.md`.

## Problems, algorithms and ordering

| Module | Primary method | Baseline | Objective |
|---|---|---|---|
| A: inventory | Exact 0/1 CapacityDP | Exact-ratio greedy | Maximize total value of indivisible crates within capacity W |
| B: routes | Array Dijkstra | Ascending-neighbour BFS | Minimize directed travel cost; BFS also supplies reachability and fewest-road paths |
| C: windows | Earliest finish | Earliest start | Maximize the number of compatible rescue windows |
| D: alarms | Ten FIFO priority buckets | Pending-list scan | Release one available alarm per tick in the prescribed priority order |

We implement the evaluated algorithms and ordering ourselves. A shared merge sort supplies deterministic ordering. Cargo ratios use integer cross-products. DP processes ascending crate IDs, skips an item when values tie and reconstructs the selected IDs. Dijkstra settles equal-distance nodes by ID and retains the first equal-cost predecessor. BFS visits neighbours in ascending ID order. Touching rescue windows are compatible. Alarm priority is descending, then arrival tick and ID ascending; all arrivals at a tick enter before that tick's release. Empty periods are skipped.

DP uses O(nW) time, O(nW) decision bytes and O(W) rolling values. Its decision-storage guard is 512 MiB. Array Dijkstra uses O(V² + E) solve work; BFS uses O(V + E). Scheduling uses O(n log n) sorting and an O(n) scan. Buckets use O(n) service work after O(n log n) arrival sorting; the pending scan is O(n²) in the worst case. Independent reference solvers are kept under `tests/reference/`.

## Seven-day campaign

Every day starts at HQ and rebuilds its input from the base case. The daily changes are:

| Day | Changes |
|---|---|
| 1 | Base values and roads |
| 2 | Road minutes become ceil(1.5 × minutes), tool values double, and a priority-9 alarm is injected |
| 3 | Food values double |
| 4 | Location penalties of at least 2 double |
| 5 | Medicine values triple and a priority-10 alarm is injected |
| 6 | The union of the day-2 through day-5 road closures remains blocked |
| 7 | The same closure union remains blocked; no cargo is loaded |

Days 2–5 block logical wave positions 0–3, reduced modulo the number of waves. Destinations cycle through `target_0`, `target_1` and `target_2`. Windows satisfying `(ID + day) % 5 == 0` are unavailable. Injected alarm IDs exceed the original maximum.

Travel cost is road minutes plus the destination location's penalty, so opposite directions can have different costs. An unreachable trip has null cost and skips loading; scheduling and alarm processing still run. Both algorithm families receive identical daily inputs. The model evaluates outbound trips independently each day.

## Tests and recorded evidence

Our recorded checks include 21 named unit/integration tests, 40 matching cargo/window-count claims across 20 sampled S cases, four detected algorithm mutants and 112 campaign records with passing invariants and paired comparisons. Independent references include exhaustive subset search, Bellman–Ford and event simulation. Fault injection runs targeted tests on isolated faulty copies and checks the restored production implementation.

The performance round contains 300 measured executions: 30 growth inputs, two algorithms per input and five measured repetitions. All recorded statuses are OK. `results/tests/` contains saved verification evidence; `results/README.md` explains the result files.

## Measurement and reproduction

Each algorithm/input group has one discarded warm-up and five measured executions. We report the median and IQR. CSV loading and experimental input construction are excluded from solve timing. Sorting and graph preparation are measured separately, so deployment comparisons should consider preparation plus solve time. Operation counting and memory measurement use separate passes.

Memory is the incremental tracemalloc peak beyond prepared input, including algorithm and output allocations. Preprocessing has a separate peak. This measures Python allocations rather than total process memory. A supervising process enforces a 300-second timeout and records DNF for an unfinished execution. The recorded round has no DNF or FAIL rows.

`results/results.csv` stores one row per measured repetition using the columns `module, experiment, algorithm, instance, size, size2, time_s, time_iqr_s, ops, mem_bytes, status, note`. `summaries.csv` stores the 60 median/IQR groups. Separate-pass counts and memory values repeat across a group's raw rows and are labelled in `note`.

The main operation counts are feasible DP transitions, crates scanned by greedy, candidate-node scans by Dijkstra, edges examined by BFS, windows scanned by scheduling and bucket/urgency checks by alarm processing. These units describe each algorithm's work; they are not interchangeable across modules. Detailed sorting, reconstruction and list-removal counters appear in the supporting CSVs.

Every growth series has five geometric sizes:

| Series | Sizes and construction |
|---|---|
| A-N | n = 64, 128, 256, 512, 1,024; W = 256 |
| A-W | W = 32, 64, 128, 256, 512; n = 512 |
| A-JOINT | n = 64, 128, 256, 512, 1,024; W = floor(0.4 × prefix weight) |
| B-GROWTH | V = 128, 256, 512, 1,024, 2,048; E = floor(1.5V); connected synthetic graphs, seed 62 + V |
| C-GROWTH | 256, 512, 1,024, 2,048, 4,096 windows; consecutive master cases shifted by multiples of 1,440 minutes |
| D-GROWTH | 256, 512, 1,024, 2,048, 4,096 alarms; consecutive cases shifted beyond the preceding final arrival |

Cargo inputs use consecutive-case pools and fixed prefixes. Networks are constructed separately rather than pooled. Input hashes, source cases, environment and settings are in `results/manifests/round1.json`. Growth fits use log2 least squares over five medians, Student-t 95% slope intervals, R² and relative residual errors. A-JOINT is also fitted against nW.

The pre-experiment prediction commit is `8d58e2839f94742831c6f5898cb0b2d91af823e7`. The committed forecasts and measured review are in `prediction_log.md`. To reproduce the performance round from the repository checkout:

```powershell
python -m src.experiments --data data/master_release_v1 --output results_new_measurement
python -c "from src.analysis import run; run('results_new_measurement')"
```

Use a new output directory. The experiment runner checks that the prediction log begins with its committed version. A changed experimental design requires a new numerical prediction committed before execution. An extracted submission supports the engine and correctness tests; the prediction check for performance runs additionally needs repository history. Deterministic decisions, source hashes and operation counts should reproduce exactly; elapsed times can vary.

## Recommendations

We recommend algorithms by whether they satisfy the required decision objective within practical resource limits. Runtime is one part of that decision. A faster method that produces a worse answer is useful only when that quality trade-off is acceptable. The timing examples below come from growth experiments; the quality examples come from campaign cases.

**A: CapacityDP.** Use exact DP when maximum cargo value is required and nW fits the memory and latency budget. At n = 1,024 and W = 256, solve time was 0.02826 seconds versus 0.000265 seconds for greedy. However, case 4-47 on day 1 loaded value 198 with DP versus 113 with greedy. Greedy is the faster approximate alternative. Monitor n(W + 1) decision bytes and solve latency; the implementation rejects decision storage above 512 MiB.

**B: Array Dijkstra.** Use Dijkstra when cheapest travel is required under the current nonnegative-cost model. At V = 2,048 and E = 3,072, solve time was 0.2947 seconds versus 0.001375 seconds for BFS. In case 2-48 on day 1, the route costs were 12 versus 64. BFS remains suitable for reachability and fewest-road paths. Larger maps may require revisiting the array-selection implementation; negative costs require a different shortest-path method.

**C: Earliest finish.** Use finish-first scheduling for the maximum-count objective. It matches all eight sampled count claims and selected 62 windows versus 15 for start-first in case 2-48 on day 1. Both methods have similar scan costs. If the objective changes to total rescued value, a weighted scheduling method would be required.

**D: Priority buckets.** Use ten FIFO buckets for the fixed priority domain 1–10. At 4,096 alarms, service time was 0.0050 seconds versus 1.2340 seconds for pending scan, with identical service traces. Monitor waiting time and backlog because only one alarm can be served per tick. A broader priority domain would require a different queue representation.

Road disconnection is the main feasibility concern: no route algorithm can deliver through a disconnected map. Capacity and network growth are the main computational concerns. Changes to objectives or input domains require reviewing the corresponding algorithm contracts.

## Limitations

- The released wave-label conventions are inconsistent. Ordinal mapping is a documented interpretation; a different official interpretation would change which roads close on each day.
- Group 46 has multiple radio-report rows per case. We preserve these rows. Modules E–I are outside our selected implementation scope, and A–D validation does not establish their full semantic correctness.
- DP is pseudo-polynomial in integer capacity and stores a decision byte for each item/capacity state. Large capacities can exceed practical memory or latency limits.
- Array Dijkstra has quadratic vertex-selection work. BFS minimizes road count rather than weighted travel cost, and cargo greedy does not guarantee maximum value.
- Rescue scheduling maximizes window count rather than total value. Alarm service assumes ten integer priority levels and one release per tick; sustained arrivals can create a backlog.
- Days are independent base snapshots apart from the specified closure union. Persistent inventory depletion, expiry rejection, return journeys and shared vehicle scheduling are outside this model. Network locations have no geographic coordinates; the separate site table does not supply a road-map embedding.
- Measurements cover finite sizes on one computer. Background desktop activity and residual instrumentation guards affect short runtimes. Python allocation peaks are not operating-system memory usage, and empirical fits are not proofs of asymptotic complexity.
- Shifted case pools alter overlap and arrival patterns. Growth measurements describe those recorded constructions; campaign outputs provide the complementary case-level quality evidence.

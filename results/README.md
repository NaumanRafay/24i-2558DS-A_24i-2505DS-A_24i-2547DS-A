# Results and evidence guide

Our performance study contains 300 measured runs across 60 algorithm/input groups. Each group has five repetitions, with one additional discarded warm-up. The campaign contains 112 daily records: eight cases, seven days and two algorithm families.

| File or folder | How to read it |
|---|---|
| `results.csv` | Raw per-repetition solve times, group IQR, separate-pass operation counts, Python allocation peaks and execution status |
| `summaries.csv` | One median/IQR summary per algorithm/input group |
| `measurement_details.json` | Individual timings, preprocessing timings, detailed counters, allocation peaks and paired objectives |
| `preprocessing.csv` | Preparation costs and associated counters, kept separate from solve measurements |
| `operation_counts.csv` | Detailed algorithm-specific work, including ordering and reconstruction |
| `growth_fits.csv` | Fitted growth slopes, 95% intervals, R² and residual errors |
| `prediction_review.csv` | Numerical comparison between pre-run forecasts and measured ratios |
| `comparison_tables.csv` | Primary/baseline performance comparisons |
| `quality_comparisons.csv` | Objective-quality comparisons for the measured inputs |
| `campaign_days.csv` | Daily route status/cost, loaded value/weight, scheduled count and alarm count |
| `campaign_comparison.csv` | Paired daily cost savings, cargo improvements, extra windows and queue equality |
| `campaign_details/` | Actual transformed inputs, chosen IDs, routes, schedules, alarm traces and invariant checks for every day/family |
| `plots/` | Monochrome timing, memory and supporting figures |
| `tests/` | Unit/integration output, master-claim matches, fault-injection results and instance-reproduction evidence |

The round manifest is `manifests/round1.json`. The forecast record is the main-folder `prediction_log.md`.

Solve time excludes loading, input construction and algorithmic preparation. Add preparation when comparing complete decision latency. Memory describes incremental Python allocations rather than operating-system RSS. Operation counts have method-specific units and should be interpreted alongside the counter definitions in the main README.

Read runtime and decision quality together. Greedy cargo and BFS can finish faster while producing lower cargo value or higher weighted travel cost. Scheduling is compared by window count, and both alarm methods must return the same service trace. Campaign quality examples and growth timings describe different inputs, identified in their respective records.

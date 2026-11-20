# LIFELINE prediction log

## Purpose

This log records expectations **before performance experiments are run**. After each round, the measured results will be added below the original predictions. Incorrect predictions will remain visible, with an explanation of what differed and why.

The predictions below concern runtime growth and relative speed. They are forecasts, not measured results. The project has not yet been timed on this computer, so this round uses ratios rather than guesses about absolute execution times.

## Round 1 — algorithm performance and growth

**Prepared:** 20 November 2026 
**Random seed:** 62.  

### What has already been observed

Before this performance round, functional tests and untimed campaign checks were run to verify correctness. The campaign produced 112 primary/baseline daily records across eight cases. Its decisions and invariant checks are available in the campaign result files. Those outputs are **existing correctness observations**, not predictions. No runtime, memory or empirical growth results have been collected for this round.

### How the experiments will be measured

Each primary algorithm and its baseline will receive the same input. Each algorithm/input pair will have one discarded warm-up execution followed by five measured executions. The reported runtime will be the median of those five measurements, accompanied by their interquartile range (IQR).

Experiments will run one at a time, with single-threaded algorithm execution. Reading the CSV files and constructing the experimental inputs will be excluded from algorithm timing. Algorithmic preprocessing, such as sorting arrivals and building adjacency lists, will be recorded separately. Operation counts and memory will be measured in separate passes. Any execution exceeding 300 seconds will be recorded as DNF rather than as a completed result.

The execution manifest will record the actual computer specifications, Python version, source version, input hashes and measurement settings before the round starts.

### Reading the numerical predictions

A doubling ratio compares the runtime at one size with the runtime at the preceding size. For example, a predicted ratio of 2.0 means that doubling the input is expected to double runtime.

Each forecast includes an explicit acceptable range. These broad ranges reflect uncertainty before machine-specific calibration. They are not statistical confidence intervals. The final growth analysis will separately report fitted slopes and their 95% confidence intervals.

## A — relief inventory

The exact method is **LifelineCapacityDP**, a 0/1 knapsack dynamic program. The baseline is **LifelineRatioGreedy**, which orders crates by exact value-to-weight ratio and takes each crate that fits.

Three experiments separate the effect of the number of crates from the effect of truck capacity. Crates come from recorded consecutive master cases, appended and renumbered as required by the assignment.

| Experiment | What changes | What stays fixed | Runtime prediction for the exact method |
|---|---|---|---|
| A-N | Crate count: 64, 128, 256, 512, 1,024 | Capacity: 256 | Each doubling takes 2.0 times as long; expected range 1.0–3.0 |
| A-W | Capacity: 32, 64, 128, 256, 512 | The same 512 crates | Each doubling takes 2.0 times as long; expected range 1.0–3.0 |
| A-JOINT | Crate count: 64, 128, 256, 512, 1,024; capacity is 40% of each prefix's total weight, rounded down | The pool and prefix rule | Each doubling takes approximately 4.0 times as long; expected range 2.0–6.0 |

**Expected runtime winner:** ratio greedy. At the largest A-N input, greedy is predicted to be about 5 times faster than DP, with an acceptable forecast range of 2–10 times faster.

**Reasoning:** DP examines capacity states for each crate, so its work depends on both crate count and capacity. Ratio greedy mainly pays for sorting and one scan. When both crate count and capacity increase, DP should grow more quickly than when only one increases. The baseline's speed does not establish that it maximizes value.

**What could make this prediction wrong:** small-input overhead, the number of weights exceeding a small capacity, memory allocation costs, or unexpectedly efficient execution of one method. The actual work in A-JOINT depends on the measured total weight of each prefix; capacity need not double exactly.

## B — route planning

The primary is **LifelineArrayDijkstra**, which minimizes travel cost. The baseline is **LifelineAscendingBFS**, which finds the required fewest-roads path by visiting neighbours in ascending ID order. The baseline path's actual travel cost is computed afterward.

**Inputs:** connected synthetic graphs with 128, 256, 512, 1,024 and 2,048 locations. Each graph has `floor(1.5 × locations)` roads, constructed from a seeded spanning tree plus extra roads. Networks are not pooled. Real master cases are evaluated separately.

| Prediction | Central forecast | Acceptable forecast range |
|---|---:|---:|
| Dijkstra runtime when location count doubles | 4.0 times | 2.0–6.0 times |
| BFS runtime when location count doubles | 2.0 times | 1.0–3.0 times |
| BFS speed advantage at 2,048 locations | 10 times faster | 2–50 times faster |

**Expected runtime winner:** BFS. This is a runtime prediction only; BFS does not optimize weighted travel cost.

**Reasoning:** array Dijkstra repeatedly scans the locations to choose the next node. BFS visits locations and examines roads without those repeated full-array selections. The road count grows proportionally to the location count in this experiment.

**What could make this prediction wrong:** graph construction or adjacency ordering dominating a small instance, timer noise, and implementation overhead. The solve-only and preprocessing-inclusive comparisons will make that distinction visible.

## C — rescue-window scheduling

The primary is **LifelineFinishFirst**. The baseline is **LifelineStartFirst**. Both choose compatible windows under the same maximum-count objective.

**Inputs:** 256, 512, 1,024, 2,048 and 4,096 windows. Consecutive master cases are joined, with each case's times shifted by the required multiple of 1,440 minutes.

| Prediction | Central forecast | Acceptable forecast range |
|---|---:|---:|
| Runtime of either method when window count doubles | 2.3 times | 1.2–3.4 times |
| Finish-first runtime divided by start-first runtime at 4,096 windows | 1.0 | 0.5–2.0 |

**Expected runtime winner:** neither method is expected to win consistently by a large margin. Both require sorting and a scan. The central prediction is approximately equal runtime.

**Reasoning:** the two implementations differ mainly in their ordering key. Both use the same merge-sort implementation and compatibility scan. The pooled cases occupy shifted time ranges, which may influence comparisons and the number of selected windows.

**What could make this prediction wrong:** differences in existing order, tied keys, comparison costs or input structure. Quality comparisons on unpooled master cases will accompany the growth series, because shifting cases apart changes their overlap structure.

## D — emergency queue

The primary is **LifelinePriorityBuckets**. The baseline is **LifelinePendingScan**. Both must release exactly the same alarms in the same order.

**Inputs:** 256, 512, 1,024, 2,048 and 4,096 alarms from consecutive master cases. Later cases' ticks are shifted beyond the preceding case's last arrival tick. A pending backlog continues across case boundaries.

| Prediction | Central forecast | Acceptable forecast range |
|---|---:|---:|
| Bucket processing runtime when alarm count doubles | 2.0 times | 1.0–3.0 times |
| Pending-scan processing runtime when alarm count doubles | 3.0 times | 1.5–4.5 times |
| Bucket speed advantage at 4,096 alarms | 5 times faster | 2–15 times faster |

**Expected runtime winner:** priority buckets, especially when many alarms are waiting at once.

**Reasoning:** there are only ten priority levels. The bucket implementation examines a bounded number of buckets per release. The baseline searches the waiting list and may shift elements after removal. Its cost therefore depends on backlog as well as total alarm count.

**What could make this prediction wrong:** a small backlog can make the baseline much cheaper than its quadratic worst case suggests. Arrival sorting is shared preprocessing and may dominate the complete runtime. Both the processing-only and preprocessing-inclusive results will be reported, together with maximum backlog and arrival span.

## How the forecasts will be checked

For every completed five-run group, the measured median and IQR will be retained. Runtime ratios between adjacent sizes will be compared with the ranges above. The largest-size speed comparisons will use the same input for both algorithms.

For a central numerical forecast, relative error will be calculated as:

`absolute(predicted value − measured value) / absolute(measured value)`

An undefined zero denominator will be reported explicitly. A result outside its forecast range will remain visible and will be discussed. Growth fits, operation counts, memory measurements and backlog statistics will be used to explain disagreements, rather than changing the original predictions.

## Post-run review — to be completed after the experiments

**Run manifest:** Not available yet.  
**Measured results:** Not available yet.  
**Predictions inside/outside their ranges:** Not evaluated.  
**Unexpected results and explanation:** Not evaluated.  
**Changes justified by the evidence:** None recorded yet.


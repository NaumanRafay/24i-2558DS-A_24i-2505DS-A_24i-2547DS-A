# Proposal and implementation choices

We retain all four primary/baseline pairs from our proposal. The original proposal is available as `proposal.pdf`.

| Module | Retained implementation | Contract clarified in the implementation |
|---|---|---|
| A | 0/1 CapacityDP and ratio greedy | Exact value-to-weight comparisons; deterministic ties; selected crate reconstruction |
| B | Array Dijkstra and ascending-neighbour BFS | Directed travel cost for cheapest routes; first-parent BFS for fewest-road paths |
| C | Earliest finish and earliest start | Maximum compatible-window count; touching endpoints are compatible |
| D | Ten FIFO buckets and pending-list scan | Priority descending, arrival ascending, ID ascending; one release per tick |

## Reconstruction and reference methods

Cargo DP uses rolling value arrays plus byte decisions to reconstruct the selected crate IDs. Its reconstruction storage is O(nW), in addition to O(W) value storage. The 512 MiB decision-storage guard makes this cost explicit.

Our production BFS selects the first discovered path under ascending-neighbour traversal. The preserved Iteration 1 trap verifier instead checks the cheapest path among all minimum-hop paths. These are different tie policies; the production baseline follows the proposed traversal contract. Independent reference algorithms remain separate from production.

Scheduling optimizes count. Window values are reported for context and are not used to replace the objective with weighted scheduling. Array Dijkstra remains the selected route algorithm.

## Data and campaign integration

Iteration 2 uses `master_release_v1`; our original workbook is retained as Iteration 1 provenance. `data/dataset_issues.md` documents the wave-label adapter, string group IDs and radio-report multiplicity.

Daily inputs are rebuilt from the base case. Days 6 and 7 use the specified union of earlier closure waves. An unreachable outbound trip skips loading while window and alarm processing continue. The model evaluates outbound travel without adding persistent stock depletion, expiry rejection or return-trip scoring.

## Experimental construction

Preparation is measured separately from solve time. Counts and allocation peaks use separate passes; lightweight disabled instrumentation guards remain in timed loops. The resulting overhead and background operating-system activity affect very short measurements.

Network experiments use `random.Random(62 + V)`. Each graph contains a random parent edge for every node from 1 through V−1, then unique extra roads up to E = floor(1.5V). This guarantees connectivity while producing repeatable inputs. The exact draws, input hashes and case-pooling sources are recorded by `src/instances.py` and the round manifest.

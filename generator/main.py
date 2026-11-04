import argparse
import json
import hashlib
import random
from pathlib import Path
from generator.shared.schema import SCHEMA, empty_case, row, tier, sorted_rows
from generator.shared.workbook_io import write_workbook
from generator import data, network, planted, claims


def generate_case(seed, k, attempt=0):
    rng = random.Random(seed*100+k)
    for _ in range(attempt):
        rng.random()
    case = empty_case(f"{seed}-{k:02d}")
    nc, nv, log, report, nw, na, ns, stages, drum, sensors, switches, rations = data.sizes(k)
    capacity = data.crates(case, rng, seed, k, nc)
    targets = network.network(case, rng, k, nv)
    edit = data.radio(case, rng, k, log, report)
    data.windows(case, rng, k, nw)
    data.incidents(case, rng, k, na)
    tour_length = planted.sites(case, rng, k, ns)
    cover_size = planted.sensors(case, rng, sensors)
    planted.safety(case, rng, k, switches)
    ration_target = planted.other(case, rng, stages, drum, rations)
    case["cases"] = [row("cases", seed, k, tier(k), k%6+1, capacity, *targets,
                         edit, tour_length, sensors, cover_size, switches, ration_target)]
    if k < 20:
        case["claims"] = [claims.all_claims(case)]
    return case


def module_keys(case):
    groups = [["crates"], ["locations", "roads", "waves"], ["radio_log", "radio_patterns", "radio_reports"],
              ["windows"], ["incidents"], ["sites", "tour"], ["pipeline_dims", "drum_prices"],
              ["sensor_edges", "sensor_cover"], ["safety_rules", "safety_planted"], ["rations"]]
    keys = []
    for group in groups:
        if max(len(case[name]) for name in group) < 8:
            continue
        payload = [[name, [[r[f] for f in SCHEMA[name][1:]] for r in sorted_rows(name, case[name])]] for name in group]
        digest = hashlib.sha256(json.dumps(payload, separators=(",", ":")).encode()).hexdigest()
        keys.append((tuple(group), digest))
    return keys


def main():
    parser = argparse.ArgumentParser(description="Generate the full LIFELINE workbook")
    parser.add_argument("--seed", type=int, default=62)
    parser.add_argument("--output", default="cases.xlsx")
    args = parser.parse_args()
    if not 1 <= args.seed <= 999:
        parser.error("seed must be 1..999")
    cases, seen, retries = [], set(), {}
    for k in range(50):
        for attempt in range(1000):
            case = generate_case(args.seed, k, attempt)
            keys = module_keys(case)
            if not any(key in seen for key in keys):
                cases.append(case)
                seen.update(keys)
                retries[str(k)] = attempt
                break
        else:
            raise ValueError(f"Could not make unique modules for case {k}")
        print(f"Generated {args.seed}-{k:02d}", flush=True)
    write_workbook(cases, args.output)
    print(f"Wrote {args.output}. Validation has not been assumed.")


if __name__ == "__main__":
    main()

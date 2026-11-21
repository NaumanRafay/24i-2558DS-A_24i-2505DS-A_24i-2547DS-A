from validator import reference as ref


def check_trap(case, text, need, stats):
    m = case["cases"][0]
    k = m["case_no"]
    if k == 46:
        monotone = []
        crates = case["crates"]
        for field in ["value", "weight", "expiry", "serial", "ratio"]:
            differences = []
            for a, b in zip(crates, crates[1:]):
                differences.append(a["value"]*b["weight"]-b["value"]*a["weight"] if field == "ratio" else a[field]-b[field])
            if all(v <= 0 for v in differences) or all(v >= 0 for v in differences):
                monotone.append(field)
        stats["trap"] = {"monotone_fields": monotone}
        need(len(monotone) >= 3, "V8_T46", f"monotone fields={monotone}")
    elif k == 47:
        optimum = ref.cargo_opt(case["crates"], m["capacity"])
        greedy = ref.greedy_cargo(case["crates"], m["capacity"])
        stats["trap"] = {"greedy": greedy, "optimum": optimum, "ratio": greedy/optimum}
        need(5*greedy <= 3*optimum, "V8_T47", f"greedy={greedy} optimum={optimum}")
    elif k == 48:
        cheapest, fewest, levels = ref.route_costs(case)
        witness = [0, max(range(len(levels)), key=levels.__getitem__), max(levels)]
        if witness[2] < 500:
            adjacency = ref.graph(case)
            for source in range(1, len(adjacency)):
                level = ref.bfs(adjacency, source)
                if max(level) >= 500:
                    witness = [source, max(range(len(level)), key=level.__getitem__), max(level)]
                    break
        targets = [m[f"target_{i}"] for i in range(3)]
        gaps = [[t, cheapest[t], fewest[t]] for t in targets]
        stats["trap"] = {"diameter_witness": witness, "target_costs": gaps}
        need(witness[2] >= 500, "V8_T48_DIAMETER", f"witness={witness}")
        need(any(cheapest[t] < float("inf") and 2*fewest[t] >= 3*cheapest[t] for t in targets), "V8_T48_COST", f"target costs={gaps}")
    else:
        coverage, period = ref.periodic_coverage(text)
        prefixes = [ref.occurrences(text, r["pattern"][:-1]) for r in case["radio_patterns"]]
        stats["trap"] = {"period": period, "repeated_symbols": coverage, "prefix_counts": prefixes}
        need(10*coverage >= 9*len(text), "V8_T49_REPEAT", f"coverage={coverage}/{len(text)}")
        need(sum(2*count >= len(text) for count in prefixes) >= 4, "V8_T49_PREFIX", f"prefix counts={prefixes}")

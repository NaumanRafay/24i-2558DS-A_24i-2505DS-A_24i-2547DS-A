import json
from collections import Counter
from generator.shared.schema import ALPHABET, SCHEMA, limits, tier
from validator import reference as ref


def check_case(case, seed):
    errors, stats = [], {"case_id": case["_id"]}
    cid = case["_id"]

    def need(condition, code, detail):
        if not condition:
            errors.append(f"{cid} {code} {detail}")

    need(len(case["cases"]) == 1, "V1_META", "one metadata row required")
    if len(case["cases"]) != 1:
        return errors, stats
    m = case["cases"][0]
    k = m["case_no"]
    need(0 <= k < 50 and m["group_seed"] == seed and cid == f"{seed}-{k:02d}", "V1_ID", "case ID/seed/number mismatch")
    if not 0 <= k < 50:
        return errors, stats
    need(m["tier"] == tier(k) and m["scenario"] == k%6+1, "V1_TIER", "tier/scenario mismatch")
    stats.update(tier=m["tier"], scenario=k%6+1)
    for name in RANGED_TABLES:
        lo, hi = limits(name, k)
        actual = sum(len(r["text"]) for r in case[name]) if name == "radio_log" else len(case[name])-1 if name == "pipeline_dims" else len(case[name])
        need(lo <= actual <= hi, "V2_SIZE", f"{name} size={actual} allowed={lo}..{hi}")
        stats[name+"_size"] = actual
    for name in ["sensor_nodes", "safety_vars"]:
        lo, hi = limits(name, k)
        need(lo <= m[name] <= hi, "V2_SIZE", f"{name}={m[name]}")
    need(len(case["radio_reports"]) == 1, "V2_REPORT_ROWS", "one reports row required")
    need(len(case["claims"]) == (1 if k < 20 else 0), "V5_CLAIM_ROWS", "claims only on S; exactly one each")
    if errors:
        return errors, stats

    sequences = [("crates", "crate_id", 1), ("locations", "loc_id", 0), ("roads", "road_no", 0),
                 ("radio_log", "part", 1), ("radio_patterns", "pattern_no", 0), ("windows", "window_id", 1),
                 ("incidents", "alarm_id", 1), ("sites", "site_no", 0), ("tour", "step", 0),
                 ("pipeline_dims", "idx", 0), ("drum_prices", "length", 1),
                 ("safety_rules", "rule_no", 0), ("safety_planted", "switch", 1), ("rations", "item", 0)]
    for name, field, start in sequences:
        need([r[field] for r in case[name]] == list(range(start, start+len(case[name]))), "V3_IDS", f"{name}.{field}")
    numeric = {
        "crates": {"cat": (0, 4), "weight": (1, 20), "value": (10, 100), "expiry": (0, 999), "serial": (10000000, 99999999)},
        "roads": {"minutes": (1, 60), "cable": (1, 100)},
        "windows": {"start": (0, 1439), "finish": (1, 1440), "value": (1, 100)},
        "incidents": {"priority": (1, 10)},
        "sites": {"x": (0, 999), "y": (0, 999)}, "pipeline_dims": {"dim": (2, 100)},
        "drum_prices": {"price": (1, 500)}, "safety_planted": {"value": (0, 1)},
        "rations": {"value": (1, 1000), "planted": (0, 1)}}
    for name, fields in numeric.items():
        for r in case[name]:
            for field, (lo, hi) in fields.items():
                need(lo <= r[field] <= hi, "V2_VALUE", f"{name}.{field}={r[field]}")
    n = len(case["locations"])
    need(all(r["type"] in {"D", "S", "H", "J"} and r["penalty"] in {0, 1, 2, 4, 6} for r in case["locations"]), "V2_LOCATION", "type/penalty")
    need(case["locations"][0]["type"] == "D" and case["locations"][0]["penalty"] == 0, "V2_HQ", "HQ type/penalty")
    need(any(r["type"] == "S" for r in case["locations"]) and any(r["type"] == "H" for r in case["locations"]), "V2_TYPES", "shelter and hospital required")
    targets = [m[f"target_{i}"] for i in range(3)]
    need(len(set(targets)) == 3 and all(0 < t < n and case["locations"][t]["type"] in {"S", "H"} for t in targets), "V3_TARGET", "three distinct non-HQ S/H targets required")
    need(len({r["serial"] for r in case["crates"]}) == len(case["crates"]), "V3_SERIAL", "duplicate serial")
    weight = sum(r["weight"] for r in case["crates"])
    need(m["capacity"] >= 1 and weight <= 10*m["capacity"] <= 7*weight, "V2_CAPACITY", "capacity outside 10%-70%")
    roads = case["roads"]
    need(n-1 <= len(roads) <= 3*n, "V2_ROADS", "road count")
    need(all(0 <= r["u"] < r["v"] < n for r in roads), "V3_ROAD_END", "invalid endpoint/order")
    need(len({(r["u"], r["v"]) for r in roads}) == len(roads), "V3_ROAD_DUP", "duplicate road")
    waves = case["waves"]
    wave_counts = Counter(r["wave_no"] for r in waves)
    need(2 <= len(wave_counts) <= 5 and sorted(wave_counts) == list(range(len(wave_counts))), "V4_WAVE_IDS", "wave IDs/count")
    need(all(1 <= count <= max(1, len(roads)//4) for count in wave_counts.values()), "V4_WAVE_SIZE", "wave size")
    need(all(0 <= r["road_no"] < len(roads) for r in waves), "V3_WAVE_REF", "missing road")
    need(len({r["road_no"] for r in waves}) == len(waves), "V4_WAVE_DISJOINT", "road repeated across waves")
    need(all(5 <= w["finish"]-w["start"] <= 480 for w in case["windows"]), "V2_DURATION", "window duration")
    ticks = [r["tick"] for r in case["incidents"]]
    need(ticks[0] == 0 and min(ticks) >= 0 and ticks == sorted(ticks), "V2_TICKS", "first tick/order")
    alarm_count, duration = len(ticks), ticks[-1]+1
    priorities = {r["priority"] for r in case["incidents"]}
    if 20 <= k < 46:
        need(6*duration <= 5*alarm_count <= 9*duration and len(priorities) >= 6 and 1 in priorities, "V2_ALARMS", "rate/priority variety")
    need(len({(r["x"], r["y"]) for r in case["sites"]}) == len(case["sites"]), "V3_SITE_DUP", "equal sites")
    order = [r["site_no"] for r in case["tour"]]
    need(len(order) == len(case["sites"]) and sorted(order) == list(range(len(case["sites"]))) and order[0] == 0, "V6_TOUR", "tour must be a permutation starting at 0")
    need(any(r["price"] != r["length"]*case["drum_prices"][0]["price"] for r in case["drum_prices"]), "V2_DRUM", "proportional prices")
    sn, cover = m["sensor_nodes"], [r["node"] for r in case["sensor_cover"]]
    edges = case["sensor_edges"]
    need(len(edges) >= sn-1 and all(0 <= e["u"] < e["v"] < sn for e in edges), "V3_SENSOR_EDGE", "edge count/endpoints")
    need(len({(e["u"], e["v"]) for e in edges}) == len(edges), "V3_SENSOR_DUP", "duplicate sensor edge")
    need(len(cover) == m["sensor_k"] and len(set(cover)) == len(cover) and 2 <= len(cover) <= sn//2 and all(0 <= v < sn for v in cover), "V6_COVER", "cover membership/count")
    switches = m["safety_vars"]
    need(len(case["safety_planted"]) == switches, "V6_ASSIGNMENT", "assignment length")
    clauses = case["safety_rules"]
    need(2*switches <= len(clauses) <= 6*switches, "V2_CLAUSES", "clause ratio")
    if 20 <= k < 46:
        need(2*len(clauses) >= 5*switches, "V2_CLAUSES", "M/L ratio below 2.5")
    for r in clauses:
        literals = [r[f"lit_{j}"] for j in range(1, 4)]
        need(all(1 <= abs(v) <= switches for v in literals) and len({abs(v) for v in literals}) == 3, "V3_CLAUSE", "three different valid variables required")
    need(m["rations_target"] > 0 and sum(r["value"]*r["planted"] for r in case["rations"]) == m["rations_target"], "V6_RATIONS", "planted sum/target")
    if errors:
        return errors, stats

    adjacency = ref.graph(case)
    levels = ref.bfs(adjacency)
    need(all(v >= 0 for v in levels), "V4_CONNECTED", "original network disconnected")
    text = "".join(r["text"] for r in case["radio_log"])
    need(all(1 <= len(r["text"]) <= 10000 for r in case["radio_log"]), "V5_CHUNK", "log chunk length")
    patterns = case["radio_patterns"]
    need(len(patterns) == 6 and [len(r["pattern"]) for r in patterns] == [2, 4, 8, 12, 20, 40], "V5_PATTERNS", "pattern count/lengths")
    strings = [text] + [r["pattern"] for r in patterns]
    reports = case["radio_reports"][0]
    strings += [reports["report_a"], reports["report_b"]]
    need(all(set(s) <= set(ALPHABET) for s in strings), "V2_ALPHABET", "forbidden radio symbol")
    lo, hi = limits("radio_reports", k)
    need(all(lo <= len(reports[f]) <= hi for f in ["report_a", "report_b"]), "V2_REPORT_LENGTH", "report length")
    counts = [ref.occurrences(text, r["pattern"]) for r in patterns]
    need(all(r["count"] >= 0 and r["count"] == count for r, count in zip(patterns, counts)), "V5_PATTERN_COUNT", f"recomputed={counts}")
    need(sum(c > 0 for c in counts) >= 2 and 0 in counts, "V5_PATTERN_PRESENCE", "two present and one absent required")
    if all(lo <= len(reports[f]) <= hi for f in ["report_a", "report_b"]):
        need(ref.edit_bound_valid(reports["report_a"], reports["report_b"], m["edit_bound"]), "V5_EDIT", "invalid edit bound")
    overlap_sum, touching = ref.window_stats(case["windows"])
    need(touching >= 2, "V2_TOUCHING", "two touching pairs required")
    actual_tour = ref.tour_length(case["sites"], order)
    need(actual_tour == m["tour_length"], "V6_TOUR_LENGTH", f"actual={actual_tour}")
    if k >= 40:
        need(actual_tour <= ref.nearest_length(case["sites"]), "V6_NN", "planted tour worse than nearest neighbour")
    cover_set = set(cover)
    need(all(e["u"] in cover_set or e["v"] in cover_set for e in edges), "V6_COVER_EDGE", "uncovered edge")
    assignment = {r["switch"]: r["value"] for r in case["safety_planted"]}
    need(all(any(assignment[abs(r[f"lit_{j}"])] == int(r[f"lit_{j}"] > 0) for j in range(1, 4)) for r in clauses), "V6_SAT", "planted assignment fails clause")
    if k < 20:
        expected = ref.recompute_claims(case)
        for field, value in expected.items():
            need(case["claims"][0][field] == value, "V5_CLAIM", f"{field}: stored={case['claims'][0][field]} recomputed={value}")
        stats["claims"] = expected
        greedy = ref.greedy_cargo(case["crates"], m["capacity"])
        cheapest, fewest, _ = ref.route_costs(case)
        stats["greedy_failure"] = greedy < expected["cargo_opt"]
        stats["greedy_value"] = greedy
        stats["route_failure"] = any(fewest[t] > cheapest[t] for t in targets)
    stats.update(locations=n, roads=len(roads), average_degree=2*len(roads)/n, waves=len(wave_counts),
                 shelter_fraction=sum(r["type"] == "S" for r in case["locations"])/n,
                 risk_fraction=sum(r["penalty"] >= 2 for r in case["locations"])/n,
                 alphabet_size=len(set(text)), dominant_fraction=max(Counter(text).values())/len(text),
                 alarm_rate=alarm_count/duration, mean_priority=sum(r["priority"] for r in case["incidents"])/alarm_count,
                 overlap_mean=overlap_sum/len(case["windows"]), safety_ratio=len(clauses)/switches,
                 touching_pairs=touching, tour_length=actual_tour)
    if k < 46:
        signatures(case, stats, adjacency, levels, need)
    else:
        from validator.traps import check_trap
        check_trap(case, text, need, stats)
    return errors, stats


RANGED_TABLES = ["crates", "locations", "radio_log", "windows", "incidents", "sites", "pipeline_dims", "drum_prices", "rations"]


def signatures(case, stats, adjacency, levels, need):
    m = case["cases"][0]
    scenario = m["scenario"]
    n, e = len(adjacency), len(case["roads"])
    crates = case["crates"]
    nc = len(crates)
    categories = Counter(r["cat"] for r in crates)
    waves = stats["waves"]
    if scenario == 1:
        need(22*n <= 20*e <= 32*n, "V7_DELTA_DEGREE", "degree 2.2..3.2")
        need(5*sum(r["penalty"] >= 2 for r in case["locations"]) >= 2*n, "V7_DELTA_RISK", "risk quota")
        need(waves >= 3 and 100*(categories[0]+categories[1]) >= 55*nc, "V7_DELTA_SUPPLY", "waves/supply quota")
    elif scenario == 2:
        need(20*n <= 20*e <= 26*n, "V7_QUAKE_DEGREE", "degree 2.0..2.6")
        need(100*(categories[2]+categories[3]) >= 45*nc, "V7_QUAKE_SUPPLY", "medicine/tools quota")
        need(sum(r["priority"] for r in case["incidents"]) >= 6*len(case["incidents"]), "V7_QUAKE_PRIORITY", "mean priority >=6")
    elif scenario == 3:
        need(4*sum(r["type"] == "S" for r in case["locations"]) >= n, "V7_COAST_SHELTERS", "at least 25% shelters")
        need(waves >= 3 and stats["overlap_mean"] >= 2, "V7_COAST_WINDOWS", "waves/overlap quota")
        need(stats["alphabet_size"] >= 30, "V7_COAST_ALPHABET", "at least 30 symbols")
    elif scenario == 4:
        need(4*e >= 7*n, "V7_URBAN_DEGREE", "degree >=3.5")
        need(10*categories[4] >= nc, "V7_URBAN_RARE", "rare quota")
        if m["tier"] in {"M", "L"}:
            need(2*len(case["incidents"]) >= 3*(case["incidents"][-1]["tick"]+1), "V7_URBAN_RATE", "rate >=1.5")
    elif scenario == 5:
        need(10*e <= 12*n and max(map(len, adjacency)) <= 4, "V7_LAND_DEGREE", "average/max degree")
        need(max(levels) >= n//4 and waves >= 3, "V7_LAND_DEPTH", "HQ depth/waves")
        closed = {r["road_no"] for r in case["waves"]}
        reachable = ref.bfs(ref.graph(case, closed))
        need(any(reachable[m[f"target_{i}"]] < 0 for i in range(3)), "V7_LAND_CUT", "all-wave union must disconnect a target")
    else:
        need(100*(categories[2]+categories[1]) >= 55*nc, "V7_CAMP_SUPPLY", "medicine/water quota")
        need(2*sum(r["expiry"] <= 300 for r in crates) >= nc, "V7_CAMP_EXPIRY", "expiry quota")
        text = "".join(r["text"] for r in case["radio_log"])
        need(4*max(Counter(text).values()) >= len(text), "V7_CAMP_RADIO", "dominant symbol quota")


MODULES = {"cargo": ["crates"], "network": ["locations", "roads", "waves"],
           "radio": ["radio_log", "radio_patterns", "radio_reports"], "windows": ["windows"],
           "incidents": ["incidents"], "tour": ["sites", "tour"], "pipeline": ["pipeline_dims", "drum_prices"],
           "sensors": ["sensor_edges", "sensor_cover"], "safety": ["safety_rules", "safety_planted"], "rations": ["rations"]}


def check_variety(cases, stats):
    errors = []
    if sum(s.get("greedy_failure", False) for s in stats) < 5:
        errors.append("WORKBOOK V7_GREEDY at least five small greedy failures required")
    if sum(s.get("route_failure", False) for s in stats) < 5:
        errors.append("WORKBOOK V7_ROUTE at least five small route failures required")
    bins = [0, 0, 0]
    for case in cases:
        if len(case["cases"]) == 1 and 20 <= case["cases"][0]["case_no"] < 46:
            n, count = case["cases"][0]["safety_vars"], len(case["safety_rules"])
            bins[0 if 2*count < 7*n else 1 if 5*count <= 24*n else 2] += 1
    if any(a < b for a, b in zip(bins, [5, 8, 5])):
        errors.append(f"WORKBOOK V7_RATIO_BINS actual={bins} minimum=[5,8,5]")
    for module, tables in MODULES.items():
        seen = {}
        for case in cases:
            if max(len(case[t]) for t in tables) < 8:
                continue
            payload = [[name, [[r[f] for f in SCHEMA[name][1:]] for r in case[name]]] for name in tables]
            key = json.dumps(payload, separators=(",", ":"))
            if key in seen:
                errors.append(f"WORKBOOK V7_DUPLICATE module={module} cases={seen[key]},{case['_id']}")
            seen[key] = case["_id"]
    return errors, bins

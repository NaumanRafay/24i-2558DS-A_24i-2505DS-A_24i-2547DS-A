STEM = "24i-2558-DS-A_24i-2547-DS-A_24i-2505-DS-A"
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-"
SCHEMA = {
    "cases": "case_id group_seed case_no tier scenario capacity target_0 target_1 target_2 edit_bound tour_length sensor_nodes sensor_k safety_vars rations_target",
    "crates": "case_id crate_id cat weight value expiry serial",
    "locations": "case_id loc_id type penalty",
    "roads": "case_id road_no u v minutes cable",
    "waves": "case_id wave_no road_no",
    "radio_log": "case_id part text",
    "radio_patterns": "case_id pattern_no pattern count",
    "radio_reports": "case_id report_a report_b",
    "windows": "case_id window_id start finish value",
    "incidents": "case_id alarm_id tick priority",
    "sites": "case_id site_no x y",
    "tour": "case_id step site_no",
    "pipeline_dims": "case_id idx dim",
    "drum_prices": "case_id length price",
    "sensor_edges": "case_id u v",
    "sensor_cover": "case_id node",
    "safety_rules": "case_id rule_no lit_1 lit_2 lit_3",
    "safety_planted": "case_id switch value",
    "rations": "case_id item value planted",
    "claims": "case_id cargo_opt window_count_opt window_value_opt drum_opt tour_opt cover_min",
}
SCHEMA = {name: columns.split() for name, columns in SCHEMA.items()}
TEXT = {"case_id", "tier", "type", "text", "pattern", "report_a", "report_b"}
RANGES = {
    "crates": [(8, 20), (40, 200), (500, 1500)],
    "locations": [(6, 12), (30, 150), (500, 2000)],
    "radio_log": [(200, 500), (2000, 10000), (20000, 100000)],
    "radio_reports": [(10, 30), (30, 150), (200, 1000)],
    "windows": [(8, 20), (50, 300), (1000, 3000)],
    "incidents": [(10, 40), (200, 1000), (2000, 5000)],
    "sites": [(5, 9), (10, 16), (200, 500)],
    "pipeline_dims": [(4, 8), (15, 60), (100, 300)],
    "drum_prices": [(5, 14), (40, 200), (500, 2000)],
    "sensor_nodes": [(6, 14), (20, 40), (100, 400)],
    "safety_vars": [(6, 15), (20, 50), (20, 50)],
    "rations": [(8, 20), (24, 40), (50, 100)],
}


def tier(k):
    return "S" if k < 20 else "M" if k < 40 else "L" if k < 46 else "X"


def limits(name, k):
    overrides = {(46, "crates"): (1500, 3000), (47, "crates"): (12, 60),
                 (48, "locations"): (1500, 3000), (49, "radio_log"): (50000, 100000)}
    return overrides.get((k, name), RANGES[name][0 if k < 20 else 1 if k < 40 else 2])


def row(sheet, *values):
    return dict(zip(SCHEMA[sheet][1:], values))


def empty_case(case_id):
    case = {name: [] for name in SCHEMA}
    case["_id"] = case_id
    return case


def sorted_rows(sheet, rows):
    fields = SCHEMA[sheet][1:]
    return sorted(rows, key=lambda r: tuple(r[f] for f in fields))

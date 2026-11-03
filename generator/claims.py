def cargo(crates, capacity):
    best = 0

    def visit(i, weight, value):
        nonlocal best
        if i == len(crates):
            best = max(best, value)
            return
        visit(i + 1, weight, value)
        crate = crates[i]
        if weight + crate["weight"] <= capacity:
            visit(i + 1, weight + crate["weight"], value + crate["value"])

    visit(0, 0, 0)
    return best


def windows_opt(windows):
    best_count, best_value = 0, 0

    def visit(i, chosen, value):
        nonlocal best_count, best_value
        if i == len(windows):
            best_count = max(best_count, len(chosen))
            best_value = max(best_value, value)
            return
        visit(i + 1, chosen, value)
        current = windows[i]
        if all(current["finish"] <= w["start"] or w["finish"] <= current["start"] for w in chosen):
            visit(i + 1, chosen + [current], value + current["value"])

    visit(0, [], 0)
    return best_count, best_value


def drum(prices):
    best = 0

    def visit(remaining, value):
        nonlocal best
        if remaining == 0:
            best = max(best, value)
        for length in range(1, remaining + 1):
            visit(remaining - length, value + prices[length - 1]["price"])

    visit(len(prices), 0)
    return best


def tour(sites):
    best = float("inf")

    def distance(a, b):
        return abs(sites[a]["x"] - sites[b]["x"]) + abs(sites[a]["y"] - sites[b]["y"])

    def visit(order, remaining, total):
        nonlocal best
        if not remaining:
            best = min(best, total + distance(order[-1], 0))
        for node in remaining:
            visit(order + [node], [v for v in remaining if v != node], total + distance(order[-1], node))

    visit([0], list(range(1, len(sites))), 0)
    return int(best)


def cover(edges, n):
    best = n

    def visit(node, chosen):
        nonlocal best
        if node == n:
            if all(e["u"] in chosen or e["v"] in chosen for e in edges):
                best = min(best, len(chosen))
            return
        visit(node + 1, chosen)
        visit(node + 1, chosen | {node})

    visit(0, set())
    return best


def all_claims(case):
    meta = case["cases"][0]
    count, value = windows_opt(case["windows"])
    return {"cargo_opt": cargo(case["crates"], meta["capacity"]),
            "window_count_opt": count, "window_value_opt": value,
            "drum_opt": drum(case["drum_prices"]), "tour_opt": tour(case["sites"]),
            "cover_min": cover(case["sensor_edges"], meta["sensor_nodes"])}

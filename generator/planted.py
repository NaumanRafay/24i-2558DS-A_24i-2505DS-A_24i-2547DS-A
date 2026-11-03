from generator.shared.schema import row


def distance(points, a, b):
    return abs(points[a]["x"]-points[b]["x"])+abs(points[a]["y"]-points[b]["y"])


def sites(case, rng, k, n):
    used, points = set(), []
    while len(points) < n:
        pair = (rng.randrange(1000), rng.randrange(1000))
        if pair not in used:
            used.add(pair)
            points.append(row("sites", len(points), *pair))
    case["sites"] = points
    order = [0]
    remaining = list(range(1, n))
    if k < 40:
        rng.shuffle(remaining)
        order += remaining
    else:
        while remaining:
            node = min(remaining, key=lambda v: (distance(points, order[-1], v), v))
            remaining.remove(node)
            order.append(node)
    case["tour"] = [row("tour", i, node) for i, node in enumerate(order)]
    return sum(distance(points, order[i], order[(i+1)%n]) for i in range(n))


def sensors(case, rng, n):
    k = max(2, n//3)
    nodes = list(range(n))
    rng.shuffle(nodes)
    cover, outside = nodes[:k], nodes[k:]
    edges = set()

    def add(a, b):
        edges.add(tuple(sorted((a, b))))

    for node in cover[1:]:
        add(cover[0], node)
    for node in outside:
        add(rng.choice(cover), node)
    for a, b in zip(cover, outside):
        add(a, b)
    maximum = k*(n-k)+k*(k-1)//2
    while len(edges) < min(2*n, maximum):
        a = rng.choice(cover)
        b = rng.randrange(n)
        if a != b:
            add(a, b)
    case["sensor_edges"] = [row("sensor_edges", a, b) for a, b in sorted(edges)]
    case["sensor_cover"] = [row("sensor_cover", a) for a in sorted(cover)]
    return k


def safety(case, rng, k, n):
    assignment = [rng.randrange(2) for _ in range(n)]
    case["safety_planted"] = [row("safety_planted", i+1, value) for i, value in enumerate(assignment)]
    multiplier = 3 if k < 20 or k >= 46 or k-20 < 8 else 4 if k-20 < 18 else 5
    clauses = []
    for i in range(multiplier*n):
        variables = rng.sample(range(1, n+1), 3)
        literals = [v*rng.choice([-1, 1]) for v in variables]
        if not any(assignment[abs(lit)-1] == int(lit > 0) for lit in literals):
            j = rng.randrange(3)
            literals[j] = -literals[j]
        clauses.append(row("safety_rules", i, *literals))
    case["safety_rules"] = clauses


def other(case, rng, stages, length, n):
    case["pipeline_dims"] = [row("pipeline_dims", i, rng.randint(2, 100)) for i in range(stages+1)]
    prices = [rng.randint(1, 500) for _ in range(length)]
    if all(price == (i+1)*prices[0] for i, price in enumerate(prices)):
        prices[1] = 1 if 2*prices[0] != 1 else 2
    case["drum_prices"] = [row("drum_prices", i+1, price) for i, price in enumerate(prices)]
    selected = set(rng.sample(range(n), max(1, n//3)))
    case["rations"] = [row("rations", i, rng.randint(1, 1000), int(i in selected)) for i in range(n)]
    return sum(r["value"] for r in case["rations"] if r["planted"])

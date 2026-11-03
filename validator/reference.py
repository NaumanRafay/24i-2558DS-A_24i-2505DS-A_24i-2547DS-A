from bisect import bisect_left, bisect_right
from collections import Counter, deque
from functools import cmp_to_key
from itertools import permutations


def cargo_opt(crates, capacity):
    table = [0]*(capacity+1)
    for crate in crates:
        for w in range(capacity, crate["weight"]-1, -1):
            table[w] = max(table[w], table[w-crate["weight"]]+crate["value"])
    return table[-1]


def greedy_cargo(crates, capacity):
    def compare(a, b):
        difference = a["value"]*b["weight"]-b["value"]*a["weight"]
        if difference:
            return -1 if difference > 0 else 1
        return (a["crate_id"] > b["crate_id"])-(a["crate_id"] < b["crate_id"])
    value = 0
    for crate in sorted(crates, key=cmp_to_key(compare)):
        if crate["weight"] <= capacity:
            capacity -= crate["weight"]
            value += crate["value"]
    return value


def interval_opt(windows, weighted):
    ordered = sorted(windows, key=lambda w: (w["finish"], w["window_id"]))
    finishes = [w["finish"] for w in ordered]
    table = [0]*(len(ordered)+1)
    for j, window in enumerate(ordered):
        previous = bisect_right(finishes, window["start"], 0, j)
        table[j+1] = max(table[j], table[previous]+(window["value"] if weighted else 1))
    return table[-1]


def drum_opt(prices):
    table = [0]*(len(prices)+1)
    for length in range(1, len(table)):
        table[length] = max(prices[cut-1]["price"]+table[length-cut] for cut in range(1, length+1))
    return table[-1]


def manhattan(sites, a, b):
    return abs(sites[a]["x"]-sites[b]["x"])+abs(sites[a]["y"]-sites[b]["y"])


def tour_length(sites, order):
    return sum(manhattan(sites, order[i], order[(i+1)%len(order)]) for i in range(len(order)))


def tour_opt(sites):
    return min(tour_length(sites, [0]+list(p)) for p in permutations(range(1, len(sites))))


def nearest_length(sites):
    order, remaining = [0], set(range(1, len(sites)))
    while remaining:
        node = min(remaining, key=lambda v: (manhattan(sites, order[-1], v), v))
        remaining.remove(node)
        order.append(node)
    return tour_length(sites, order)


def cover_opt(edges, n):
    best = n
    for mask in range(1 << n):
        count = mask.bit_count()
        if count < best and all((mask & (1 << e["u"])) or (mask & (1 << e["v"])) for e in edges):
            best = count
    return best


def recompute_claims(case):
    meta = case["cases"][0]
    return {"cargo_opt": cargo_opt(case["crates"], meta["capacity"]),
            "window_count_opt": interval_opt(case["windows"], False),
            "window_value_opt": interval_opt(case["windows"], True),
            "drum_opt": drum_opt(case["drum_prices"]), "tour_opt": tour_opt(case["sites"]),
            "cover_min": cover_opt(case["sensor_edges"], meta["sensor_nodes"])}


def occurrences(text, pattern):
    return sum(text.startswith(pattern, i) for i in range(len(text)-len(pattern)+1))


def edit_distance(a, b):
    previous = list(range(len(b)+1))
    for i, char_a in enumerate(a, 1):
        current = [i]
        for j, char_b in enumerate(b, 1):
            current.append(min(current[-1]+1, previous[j]+1, previous[j-1]+(char_a != char_b)))
        previous = current
    return previous[-1]


def edit_bound_valid(a, b, bound):
    return edit_distance(a, b) <= bound <= len(a)+len(b)


def window_stats(windows):
    starts = sorted(w["start"] for w in windows)
    finishes = sorted(w["finish"] for w in windows)
    overlap_sum = sum(bisect_left(starts, w["finish"])-bisect_right(finishes, w["start"])-1 for w in windows)
    a, b = Counter(starts), Counter(finishes)
    touching = sum(count*b[t] for t, count in a.items())
    return overlap_sum, touching


def graph(case, blocked=None):
    blocked = set() if blocked is None else blocked
    adjacency = [[] for _ in case["locations"]]
    for road in case["roads"]:
        if road["road_no"] not in blocked:
            a, b, minutes = road["u"], road["v"], road["minutes"]
            adjacency[a].append((b, minutes))
            adjacency[b].append((a, minutes))
    for neighbours in adjacency:
        neighbours.sort()
    return adjacency


def bfs(adjacency, source=0):
    levels = [-1]*len(adjacency)
    levels[source] = 0
    queue = deque([source])
    while queue:
        node = queue.popleft()
        for other, _ in adjacency[node]:
            if levels[other] == -1:
                levels[other] = levels[node]+1
                queue.append(other)
    return levels


def route_costs(case):
    adjacency = graph(case)
    penalties = [r["penalty"] for r in case["locations"]]
    n = len(adjacency)
    distance = [float("inf")]*n
    done = [False]*n
    distance[0] = 0
    for _ in range(n):
        node = -1
        for i in range(n):
            if not done[i] and (node == -1 or distance[i] < distance[node]):
                node = i
        if node == -1 or distance[node] == float("inf"):
            break
        done[node] = True
        for other, minutes in adjacency[node]:
            distance[other] = min(distance[other], distance[node]+minutes+penalties[other])
    levels = bfs(adjacency)
    fewest_cost = [float("inf")]*n
    fewest_cost[0] = 0
    for node in sorted(range(n), key=lambda v: (levels[v], v)):
        if levels[node] < 0:
            continue
        for other, minutes in adjacency[node]:
            if levels[other] == levels[node]+1:
                fewest_cost[other] = min(fewest_cost[other], fewest_cost[node]+minutes+penalties[other])
    return distance, fewest_cost, levels


def periodic_coverage(text):
    best, period = 0, 1
    for p in range(1, 9):
        streak = 0
        for i in range(p, len(text)):
            streak = streak+1 if text[i] == text[i-p] else 0
            length = ((streak+p)//p)*p
            if length > best:
                best, period = length, p
    return best, period

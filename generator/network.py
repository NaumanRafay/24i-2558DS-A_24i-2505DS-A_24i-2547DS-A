from generator.shared.schema import row


def network(case, rng, k, n):
    scenario = k%6+1
    gadget = k < 5 or k == 48
    types = [rng.choice(["S", "H", "J", "J"]) for _ in range(n)]
    types[0], types[1], types[-2], types[-1] = "D", "H", "S", "H"
    if k < 46 and scenario == 3:
        for node in range(2, n-2):
            if types.count("S") >= (n+3)//4:
                break
            types[node] = "S"
    penalties = [rng.choice([0, 1, 2, 4, 6]) for _ in range(n)]
    penalties[0] = 0
    if k < 46 and scenario == 1:
        nodes = list(range(1, n))
        rng.shuffle(nodes)
        for node in nodes[:(4*n+9)//10]:
            penalties[node] = rng.choice([2, 4, 6])
    if k == 48:
        penalties[1] = penalties[2] = 0
    case["locations"] = [row("locations", i, types[i], penalties[i]) for i in range(n)]
    path = [0, 2, 1] + list(range(3, n)) if gadget else list(range(n))
    pairs = {tuple(sorted((a, b))) for a, b in zip(path, path[1:])}
    if gadget:
        pairs.add((0, 1))
    if k == 48 or (k < 46 and scenario == 5):
        target_edges = len(pairs)
    else:
        factor = {1: 13, 2: 11, 3: 14, 4: 19, 5: 12, 6: 12}[scenario]
        target_edges = max(len(pairs), (factor*n+9)//10)
    attempts = 0
    while len(pairs) < target_edges:
        a, b = rng.sample(range(n), 2)
        pairs.add(tuple(sorted((a, b))))
        attempts += 1
        if attempts > 1000000:
            raise ValueError("Road construction exceeded retry limit")
    roads = []
    for i, (a, b) in enumerate(sorted(pairs)):
        minutes = rng.randint(1, 60)
        if gadget and (a, b) == (0, 1):
            minutes = 60
        if gadget and (a, b) in {(0, 2), (1, 2)}:
            minutes = 1
        roads.append(row("roads", i, a, b, minutes, rng.randint(1, 100)))
    case["roads"] = roads
    wave_count = 3+k%2
    wave_size = max(1, len(roads)//(2*wave_count))
    available = list(range(len(roads)))
    rng.shuffle(available)
    if k < 46 and scenario == 5:
        bridge = next(r["road_no"] for r in roads if (r["u"], r["v"]) == (n-2, n-1))
        available.remove(bridge)
        available.insert(0, bridge)
    case["waves"] = [row("waves", wave, available[wave*wave_size+j])
                     for wave in range(wave_count) for j in range(wave_size)]
    return [1, n-2, n-1]

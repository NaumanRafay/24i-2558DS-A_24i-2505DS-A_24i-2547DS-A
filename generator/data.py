from generator.shared.schema import ALPHABET, row


def sizes(k):
    if k < 20:
        return [8+k%5, 10+k%3, 200+11*k, 10+k%11, 8+k%5, 10+k%21, 5+k%3, 4+k%5, 5+k%5, 6+2*(k%4), 6+k%5, 8+k%5]
    if k < 40:
        j = k-20
        return [40+8*j, 30+6*j, 2000+400*j, 30+6*j, 50+12*j, 200+40*j, 10+j%7, 15+2*j, 40+8*j, 20+j, 20+j, 24+j%17]
    if k < 46:
        j = k-40
        return [500+150*j, 500+250*j, 20000+10000*j, 200+100*j, 1000+300*j, 2000+500*j, 200+40*j, 100+30*j, 500+250*j, 100+50*j, 30+4*j, 50+8*j]
    t = k-46
    return [1800 if k == 46 else 12 if k == 47 else 600+100*t,
            1800 if k == 48 else 600+100*t, 80000 if k == 49 else 40000+10000*t,
            250+100*t, 1100+100*t, 2200+300*t, 220+40*t, 120+30*t,
            600+200*t, 120+40*t, 24+4*t, 55+10*t]


def crates(case, rng, seed, k, n):
    scenario = k%6+1
    cats = [rng.randrange(5) for _ in range(n)]
    if k < 46:
        categories, numerator = {1: ([0, 1], 55), 2: ([2, 3], 45), 4: ([4], 10), 6: ([2, 1], 55)}.get(scenario, ([], 0))
        for i in range((numerator*n+99)//100):
            cats[i] = rng.choice(categories)
        rng.shuffle(cats)
    serials = [10000000 + 100000*k + 10000*(seed%1000) + i for i in range(n)]
    if k != 46:
        rng.shuffle(serials)
    result = []
    for i in range(n):
        weight, value, expiry = rng.randint(1, 20), rng.randint(10, 100), rng.randrange(1000)
        if k < 5 or k == 47:
            weight = 11 if i == 0 else 10 if i < 3 else 18
            value = rng.randint(58, 60) if i == 0 else rng.randint(50, 52) if i < 3 else rng.randint(10, 25)
        if k == 46:
            weight, value, expiry = 1+19*i//(n-1), 10+90*i//(n-1), 999*i//(n-1)
        if k < 46 and scenario == 6 and i < (n+1)//2:
            expiry = rng.randint(0, 300)
        result.append(row("crates", i+1, cats[i], weight, value, expiry, serials[i]))
    case["crates"] = result
    total = sum(c["weight"] for c in result)
    return 20 if k < 5 or k == 47 else rng.randint(max(1, (total+9)//10), 7*total//10)


def edit_distance(a, b):
    table = [[0]*(len(b)+1) for _ in range(len(a)+1)]
    for i in range(len(a)+1):
        table[i][0] = i
    for j in range(len(b)+1):
        table[0][j] = j
    for i in range(1, len(a)+1):
        for j in range(1, len(b)+1):
            table[i][j] = min(table[i-1][j]+1, table[i][j-1]+1, table[i-1][j-1]+(a[i-1] != b[j-1]))
    return table[-1][-1]


def count_pattern(text, pattern):
    return sum(text[i:i+len(pattern)] == pattern for i in range(len(text)-len(pattern)+1))


def radio(case, rng, k, length, report_length):
    text = "".join(rng.choice(ALPHABET) for _ in range(length))
    if k < 46 and k%6+1 == 3:
        text = ALPHABET + text[len(ALPHABET):]
    if k < 46 and k%6+1 == 6:
        dominant = rng.choice(ALPHABET)
        amount = (35*length+99)//100
        text = dominant*amount + text[amount:]
    if k == 49:
        a, b = rng.sample(ALPHABET, 2)
        text = a*length
        patterns = [a*2, a*4] + [a*(m-1)+b for m in [8, 12, 20, 40]]
    else:
        patterns = []
        for m in [2, 4, 8, 12, 20]:
            start = rng.randrange(length-m+1)
            patterns.append(text[start:start+m])
        absent = None
        for symbol in ALPHABET:
            if symbol*40 not in text:
                absent = symbol*40
                break
        if absent is None:
            raise ValueError("Could not construct absent pattern")
        patterns.append(absent)
    case["radio_log"] = [row("radio_log", i//10000+1, text[i:i+10000]) for i in range(0, length, 10000)]
    case["radio_patterns"] = [row("radio_patterns", i, p, count_pattern(text, p)) for i, p in enumerate(patterns)]
    report_a = "".join(rng.choice(ALPHABET) for _ in range(report_length))
    report_b = list(report_a)
    for _ in range(max(1, report_length//8)):
        report_b[rng.randrange(report_length)] = rng.choice(ALPHABET)
    report_b = "".join(report_b)
    case["radio_reports"] = [row("radio_reports", report_a, report_b)]
    return edit_distance(report_a, report_b)


def windows(case, rng, k, n):
    offset = rng.randrange(1000)
    pairs = [(0, 20), (20, 40), (60, 80), (80, 100)]
    coastal = k < 46 and k%6+1 == 3
    if coastal:
        pairs += [(0, 110), (5, 115)]
    while len(pairs) < n:
        if coastal:
            start = rng.randint(10, 85)
            finish = rng.randint(start+5, 115)
        else:
            start = rng.randint(0, 1420)
            finish = start+rng.randint(5, min(480, 1440-start))
            pairs.append((start, finish))
            continue
        pairs.append((start, finish))
    case["windows"] = [row("windows", i+1, a+offset if coastal or i < 4 else a,
                           b+offset if coastal or i < 4 else b, rng.randint(1, 100))
                       for i, (a, b) in enumerate(pairs)]


def incidents(case, rng, k, n):
    earthquake = k < 46 and k%6+1 == 2
    priorities = [rng.randint(7, 10) if earthquake else rng.randint(1, 10) for _ in range(n)]
    if k >= 20:
        priorities[:6] = list(range(1, 7))
    if earthquake:
        for i in range(6 if k >= 20 else 0, n):
            if sum(priorities) >= 6*n:
                break
            priorities[i] = 10
    ticks = (5*n+7)//8
    case["incidents"] = [row("incidents", i+1, i*ticks//n if k >= 20 else i//2, priorities[i]) for i in range(n)]

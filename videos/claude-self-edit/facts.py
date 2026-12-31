"""The real work shown on screen: nothing here is mocked. Each result is computed."""
import re, time

PUZZLE = ("8........" "..36....." ".7..9.2.." ".5...7..." "....457.."
          "...1...3." "..1....68" "..85...1." ".9....4..")  # Arto Inkala's 2012 puzzle


def solve_sudoku():
    g = [int(ch) if ch != '.' else 0 for ch in PUZZLE]
    peers = [[j for j in range(81) if j != i and (j // 9 == i // 9 or j % 9 == i % 9 or
              (j // 27 == i // 27 and (j % 9) // 3 == (i % 9) // 3))] for i in range(81)]
    steps = []  # (cell, value); value 0 means backtrack

    def rec():
        best, opts = None, None
        for i in range(81):
            if not g[i]:
                o = [v for v in range(1, 10) if all(g[j] != v for j in peers[i])]
                if best is None or len(o) < len(opts):
                    best, opts = i, o
        if best is None:
            return True
        for v in opts:
            g[best] = v
            steps.append((best, v))
            if rec():
                return True
            g[best] = 0
            steps.append((best, 0))
        return False

    t0 = time.perf_counter()
    assert rec()
    ms = (time.perf_counter() - t0) * 1000
    for i in range(81):
        assert sorted([g[i]] + [g[j] for j in peers[i] if j // 9 == i // 9]) == list(range(1, 10))
    guesses = sum(1 for _, v in steps if v)
    backs = len(steps) - guesses
    return dict(steps=steps, solution=g, guesses=guesses, backtracks=backs, ms=ms)


# A traveller's messy notes (an invented example trip).
NOTES = [
    "museum!! tue 10am - $18",
    "flight mon 7:40am $212 (window seat)",
    "hostel 3 nights x $38",
    "dinner w/ Sam, wed 8pm ~$45",
    "boat tour wed 2pm $30",
    "train back thu 5pm $64",
    "tue 7pm food market ($25)",
]
DAYS = ['mon', 'tue', 'wed', 'thu']


def organise():
    rows, extra, total = [], [], 0
    for n in NOTES:
        low = n.lower()
        m = re.search(r'(\d+) nights x \$(\d+)', low)
        if m:
            cost = int(m[1]) * int(m[2])
            extra.append((f'Hostel, {m[1]} nights', cost, n))
            total += cost
            continue
        day = next(d for d in DAYS if d in low)
        h, mm, ap = re.search(r'(\d{1,2})(?::(\d\d))?\s?(am|pm)', low).groups()
        hour = int(h) % 12 + (12 if ap == 'pm' else 0)
        cost = int(re.search(r'\$(\d+)', low)[1])
        name = next(v for k, v in [('museum', 'Museum'), ('flight', 'Flight out'), ('dinner', 'Dinner with Sam'),
                                   ('boat', 'Boat tour'), ('train', 'Train home'), ('market', 'Food market')] if k in low)
        rows.append((DAYS.index(day), hour * 60 + int(mm or 0), day.upper(), f'{hour:02d}:{int(mm or 0):02d}', name, cost, n))
        total += cost
    rows.sort()
    return dict(rows=rows, extra=extra, total=total)

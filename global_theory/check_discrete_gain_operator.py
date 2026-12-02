"""Exact finite checks accompanying discrete_gain_operator.txt. Run with Python 3."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from math import comb


def step(n):
    return ((3 * n + 1) if n % 2 else n) // 2


def paths(v, j):
    """Pairs of positive sources with odd input counts, inverse enumeration."""
    level = [(v, 0)]
    for _ in range(j):
        children = []
        for x, q in level:
            children.append((2 * x, q))
            if x % 9 in (2, 8):
                children.append(((2 * x - 1) // 3, q + 1))
        level = children
    return level


def check_rows():
    total_classes = total_sources = 0
    for j in range(7):
        period = 3 ** (j + 1)
        counts = Counter()
        for base in range(1, period):
            if base % 3 == 0:
                continue
            v = 2 * period + base
            total_classes += 1
            sources = paths(v, j)
            assert len(sources) == len({n for n, _ in sources})
            for n, q in sources:
                x, odds = n, 0
                for _ in range(j):
                    odds += x % 2
                    x = step(x)
                assert x == v and odds == q and n % 3
                counts[q] += 1
            total_sources += len(sources)
        for q in range(j + 1):
            assert counts[q] == (2 * period // 3) * comb(j, q) // 3**q
        for p in range(-1, 5):
            mean = sum(c * F(3**q, 2**j)**(2-p)
                       for q, c in counts.items()) / (2 * period // 3)
            assert mean == (F(2)**(p-2) * (1+F(3)**(1-p)))**j
    print(f"depths 0..6, endpoint classes {total_classes}, "
          f"verified integer sources {total_sources}, 42 row moment identities")


def first_exit(u, Y):
    seen = set()
    n, q, j = u, 0, 0
    while n <= Y and n not in seen:
        seen.add(n)
        q += n % 2
        j += 1
        n = step(n)
    if n > Y:
        return n, F(3**q, 2**j), min(seen)
    return None


def check_exits():
    total, positive, routes, nontrivial = 0, 0, 0, 0
    for Y in list(range(2, 120)) + [2**k for k in range(7, 13)]:
        witnesses = {}
        for u in range(1, Y + 1):
            if u % 3 == 0:
                continue
            result = first_exit(u, Y)
            if result is None:
                continue
            H, gain, r = result
            suffix = first_exit(r, Y)
            assert suffix is not None and suffix[0] == H
            assert suffix[1] >= gain and suffix[2] == r
            routes += 1
            nontrivial += r < u
            if gain**3 < H**2:
                continue
            assert u**3 <= H
            witnesses[H] = r
        assert len(witnesses) == len(set(witnesses.values()))
        total += 1
        positive += bool(witnesses)
    print(f"all-unit first-exit search at {total} cutoffs, "
          f"{positive} qualifying, {routes} ordinary exit routes, "
          f"{nontrivial} with a strictly smaller suffix source")


def check_green():
    graph = set()
    for u in range(1, 201):
        if u % 3 == 0:
            continue
        v = u
        while v not in graph:
            graph.add(v)
            v = step(v)
    weights = defaultdict(F)
    for u in graph:
        v, g = u, F(1)
        while v != 1:
            weights[v] += g**2
            g *= F(3 if v % 2 else 1, 2)
            v = step(v)
        # Starting at 1, one full return via 2 has gain 3/4.
        weights[1] += g**2 / (1-F(3,4)**2)
        weights[2] += (F(3,2)*g)**2 / (1-F(3,4)**2)
    rows = {v: F(1) for v in graph}
    for n, w in weights.items():
        rows[step(n)] += F(3 if n % 2 else 1, 2)**2 * w
    assert rows == dict(weights)
    print(f"Green identity verified on all {len(graph)} vertices of a "
          "forward-closed graph, uniform injection one")


if __name__ == "__main__":
    check_rows()
    check_exits()
    check_green()

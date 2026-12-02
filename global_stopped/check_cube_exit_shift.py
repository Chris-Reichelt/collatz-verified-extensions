"""Exact finite checks for the pruned first-exit shift. Standard library only."""

from collections import defaultdict
from fractions import Fraction


def step(n):
    return (3 * n + 1) // 2 if n % 2 else n // 2


def first_exit(n, bound):
    seen = set()
    x, odd = n, 0
    while x <= bound and x not in seen:
        seen.add(x)
        odd += x % 2
        x = step(x)
    if x <= bound:
        return None
    return x, Fraction(3**odd, 2 ** len(seen))


def whole_orbit(n):
    states, seen = [], set()
    while n not in seen:
        states.append(n)
        seen.add(n)
        n = step(n)
    return states


def audit_graph(edges, check_depth):
    """Compare dynamic least labels with literal ancestor lists and paths."""
    vertices = set(edges) | set(edges.values())
    parents, routes = defaultdict(list), defaultdict(dict)
    for n, h in edges.items():
        assert n < h
        parents[h].append(n)
    for origin in vertices:
        n, length = origin, 0
        while True:
            routes[n][origin] = length
            if n not in edges:
                break
            n = edges[n]
            length += 1
    labels, kept = {}, {}
    for h in sorted(vertices):
        labels[h] = min([h] + [labels[n] for n in parents[h]])
        assert labels[h] == min(routes[h])
        if parents[h]:
            p, = [p for p in parents[h] if labels[p] == labels[h]]
            kept[p] = h
    assert len(set(kept.values())) == len(kept)
    for h in vertices:
        n, length = labels[h], 0
        while n != h:
            n = kept[n]
            length += 1
        assert length == routes[h][labels[h]]
        if check_depth:
            assert length == max(routes[h].values())
    return labels, kept, max((max(r.values()) for r in routes.values()), default=0)


def synthetic():
    # Two successive collisions. Every vertex is a unit and every edge fits
    # the actual crossing band (n^3, (3n^3+1)/2]. The graph is artificial.
    a = 1_200_001
    b = a + 1
    h = b**3 + 2
    if h % 3 == 0:
        h += 1
    z = h**3 + 3
    edges = {97: a, 98: a, 100: b, a: h, b: h, h: z}
    assert all(n % 3 and t % 3 and n**3 < t <= (3 * n**3 + 1) // 2
               for n, t in edges.items())
    labels, kept, depth = audit_graph(edges, True)
    assert labels[z] == 97 and kept == {97: a, 100: b, a: h, h: z}
    assert depth == 3
    return len(edges), len(kept), depth


def physical(limit):
    raw, relaxed, gains = {}, {}, {}
    for n in range(2, limit + 1):
        if n % 3 == 0:
            continue
        states = whole_orbit(n)
        for bound, edges in ((n**3, raw), (2 * n, relaxed)):
            result = first_exit(n, bound)
            i = next((i for i, v in enumerate(states) if v > bound), None)
            if i is None:
                assert result is None
                continue
            h, g = result
            assert h == states[i] and 2 * h <= 3 * bound + 1
            correction = Fraction(1)
            for x in states[:i]:
                if x % 2:
                    correction *= Fraction(3 * x + 1, 3 * x)
            assert h == n * g * correction
            edges[n] = h
            if edges is relaxed:
                gains[n] = g
    audit_graph(raw, True)
    labels, kept, depth = audit_graph(relaxed, False)
    # Critical diagonal similarity along the relaxed physical graph.
    diagonal = {}
    for n in sorted(labels):
        diagonal.setdefault(n, Fraction(1))
        if n in kept:
            h = kept[n]
            assert h not in diagonal
            diagonal[h] = diagonal[n] * gains[n] * Fraction(n, h)
    for n, h in kept.items():
        assert 0 < diagonal[h] <= 1
        assert diagonal[h] / diagonal[n] == gains[n] * Fraction(n, h)
    assert len(relaxed) > len(kept) > 0 and depth >= 2
    return len(raw), len(relaxed), len(kept), depth


if __name__ == '__main__':
    print('Actual cubic edges, relaxed edges, relaxed kept, relaxed longest:',
          physical(4096))
    print('Synthetic cubic edges, kept, longest:', synthetic())

"""Integer checks of first landings, least ancestors, and delayed targets."""
from collections import Counter


def step(n):
    return n // 2 if n % 2 == 0 else (3*n+1)//2


def trace_to_one(n):
    values, seen = [], set()
    while n != 1:
        if n in seen:
            raise ArithmeticError("unexpected cycle in finite test")
        seen.add(n)
        values.append(n)
        n = step(n)
    return values + [1]


def cut(root, cutoff):
    assert root <= cutoff and root % 3
    stack, leaves, seen = [root], set(), set()
    while stack:
        v = stack.pop()
        assert v not in seen
        seen.add(v)
        if v > cutoff:
            assert v % 2 == 0 and v <= 2*cutoff
            leaves.add(v)
            continue
        stack.append(2*v)
        if v % 9 in (2, 8):
            stack.append((2*v-1)//3)
    return leaves


def odd_ancestor(v):
    u = 2*v
    while u % 9 not in (2, 8):
        u *= 2
    assert u <= 16*v
    c = (2*u-1)//3
    assert v < c and 3*c < 32*v and c % 2 and c % 3
    return c


def exact_minimum_labels(roots):
    """Check every possible smaller unit by certified finite forward replay."""
    for c in roots:
        trace = trace_to_one(c)
        assert len(roots.intersection(trace)) == 1 and 4 in trace
    entry = {1: None, **{c: c for c in roots}}
    labels = {}
    for n in range(1, max(roots)+1):
        if n % 3 == 0:
            continue
        x, path, visited = n, [], set()
        while x not in entry:
            assert x not in visited
            visited.add(x)
            path.append(x)
            x = step(x)
        c = entry[x]
        for x in path:
            entry[x] = c
        if c is not None:
            labels.setdefault(c, n)
    assert labels.keys() == roots
    assert all(m % 2 and m % 3 for m in labels.values())
    assert len(set(labels.values())) == len(roots)
    return labels


def test_families():
    total_roots = total_even = total_odd = 0
    details = []
    for y in (16, 32, 64, 128, 256):
        first_cut = cut(4, y)
        roots = {odd_ancestor(n) for n in first_cut}
        assert len(roots) == len(first_cut)
        labels = exact_minimum_labels(roots)
        x = 32*max(roots)
        all_sources = set()
        for m in labels.values():
            assert m > 1 and trace_to_one(m)[-1] == 1
            for n in cut(m, x//2):
                assert n not in all_sources
                all_sources.add(n)
                path = trace_to_one(n)
                i = path.index(m)
                assert min(path[:i]) > m and max(path[1:i+1]) <= x//2
                total_even += 1
            for v in cut(m, x//32):
                w = odd_ancestor(v)
                path = trace_to_one(w)
                i = path.index(m)
                assert w % 2 and x//32 < w <= x and min(path[:i]) > m
                assert next(z for z in path if z % 2 and z <= m) == m
                total_odd += 1
        for n in all_sources:
            assert not all_sources.intersection(trace_to_one(n)[1:])
        total_roots += len(roots)
        details.append((y, len(roots), min(labels.values()), max(labels.values())))
    return total_roots, total_even, total_odd, details


def test_delays():
    stats = Counter()
    for k in (1, 2, 3, 4, 5):
        mod = 3**(k+1)
        for n in cut(4, 256):
            d, j = n, 0
            while (d+1) % mod:
                d *= 2
                j += 1
                assert j < 2*3**k
            c = 2**k*(d+1)//3**k-1
            assert c > 1 and c % 2 and c % 3
            trace = trace_to_one(c)
            assert trace[k] == d and trace[k+j] == n
            assert all(z % 2 for z in trace[:k])
            s = next(i for i,z in enumerate(trace) if z < c)
            assert 2**s > 3**k
            stats[k] += 1
    return sorted(stats.items())


if __name__ == '__main__':
    roots, even, odd, examples = test_families()
    print('First cut (Y, odd roots, least label, largest label):', examples)
    print('Exact least-unit-ancestor labels:', roots)
    print('Even-source first landings and global antichain checks:', even)
    print('Odd-source first landings:', odd)
    print('Increasing-odd-prefix routes by k:', test_delays())

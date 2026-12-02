"""Small exact checks for the shrinking-window and finite-level arguments."""
from fractions import Fraction
from random import Random


def forward(n):
    return n // 2 if n % 2 == 0 else (3 * n + 1) // 2


def cut(root, threshold):
    stack = [root]
    inside, boundary = set(), set()
    while stack:
        n = stack.pop()
        assert n not in inside and n not in boundary
        if n > threshold:
            boundary.add(n)
            continue
        inside.add(n)
        stack.append(2 * n)
        if n % 9 in (2, 8):
            stack.append((2 * n - 1) // 3)
    return boundary


def test_windows():
    q = 11
    normalized = sorted(Fraction(3**i, 2**((3**i).bit_length()-1))
                        for i in range(q+1))
    gap = max(v/u for u, v in zip(normalized, normalized[1:]+[2]))
    assert gap == Fraction(2187, 2048)
    tested = 0
    for root in (4, 5, 7, 11, 13):
        for threshold in (26, 32, 80, 257, 1024, 4097):
            x = 8 * Fraction(32, 3)**q * threshold
            starts = set()
            for seed in cut(root, threshold):
                core = seed
                for i in range(q+1):
                    m = core
                    while 2*m <= x:
                        m *= 2
                    if 9*x/10 < m:
                        break
                    assert i < q
                    u = 2 * core
                    while u % 9 not in (2, 8):
                        u *= 2
                    assert u <= 16*core
                    core = (2*u-1)//3
                assert m not in starts and m % 2 == 0
                starts.add(m)
                v = m
                saw_seed = False
                while v != root:
                    v = forward(v)
                    assert v <= x/2
                    saw_seed |= v == seed
                assert saw_seed
                tested += 1
    return tested


def test_descent():
    rng = Random(58342)
    for k in range(2, 9):
        modulus = 3**k
        units = [y for y in range(modulus) if y % 3]
        active = [y for y in units if y % 9 in (2, 8)]
        h = {y: Fraction(rng.randrange(1, 300)) for y in units}
        a = {y: (3*y+1)*pow(2, -1, modulus) % modulus for y in units}
        fibers = {r: [] for r in active}
        for y in units:
            fibers[a[y]].append(y)
        assert all(len(fiber) == 3 for fiber in fibers.values())

        def descend(f):
            return {y: (2*f[a[y]]-f[2*a[y] % modulus])/3 for y in units}

        lh = descend(h)
        g = {y: h[y]-lh[y] for y in units}
        total = dict(g)
        for j in range(1, k+1):
            g = descend(g)
            factor = Fraction(3, 2) if j == k else 1
            total = {y: total[y]+factor*g[y] for y in units}
        assert total == h and len(set(g.values())) == 1

        minimum = {r: min(h[y] for y in child) for r, child in fibers.items()}
        d = {r: h[2*r % modulus]/2 + Fraction(3, 2)*minimum.get(r, 0)-h[r]
             for r in units}
        e = sum(h[y]-minimum[a[y]] for y in units)
        assert 2*sum(d.values()) == -e
        for y in units:
            assert h[y]-lh[y] == h[y]-minimum[a[y]] + Fraction(2, 3)*d[a[y]]
    return 7


if __name__ == '__main__':
    print(f'Exact upper-tenth routes checked: {test_windows()}')
    print(f'Exact signed descent identities checked at {test_descent()} levels (k=2..8)')
    margin = (Fraction(7939681160603619,7939680200000000)
              * (1-Fraction(28,10)*Fraction(4,10**8)) - 1)
    assert margin > Fraction(1,200000000)
    print(f'Reduced-row excess at exponent 0.88124804 is at least {margin}.')

"""Exact small cases for Sections 1-4 of finite_clock_height_counts.txt."""
from fractions import Fraction
from math import comb


def shortcut(value):
    return (3 * value + 1) // 2 if value % 2 else value // 2


def hits(values, floor, peak):
    for value in values:
        if value >= peak:
            return True
        if value <= floor:
            return False
    return False


def unrestricted_hit(value, floor, peak):
    seen = set()
    while floor < value < peak and value not in seen:
        seen.add(value)
        value = shortcut(value)
    return value >= peak


def word_trace(initial, bits):
    z = [Fraction(initial)]
    slopes = [Fraction(1)]
    offset = Fraction(0)
    ones = 0
    for i, odd in enumerate(bits):
        if odd:
            ones += 1
            offset += Fraction(2**i, 3**ones)
        slopes.append(Fraction(3**ones, 2 ** (i + 1)))
        z.append((3 * z[-1] + 1) / 2 if odd else z[-1] / 2)
        assert z[-1] == slopes[-1] * (initial + offset)
        assert 0 <= offset <= Fraction(2 ** (i + 1) - 1, 3)
    return z, slopes


def shell_check(x):
    t = x.bit_length() - 4
    modulus = 2**t
    count = {}
    words = {}
    for mask in range(modulus):
        bits = tuple((mask >> i) & 1 for i in range(t))
        words[bits] = word_trace(x, bits)
    for n in range(x // 2 + 1, x + 1):
        path = [n]
        for _ in range(t):
            path.append(shortcut(path[-1]))
        bits = tuple(v % 2 for v in path[:-1])
        if n % 3:
            count.setdefault(bits, []).append(path)
    assert len(count) == modulus
    assert all(Fraction(x, 8 * modulus) <= len(paths) <= Fraction(x, modulus)
               for paths in count.values())
    cases = delayed_total = early_total = 0
    for floor in sorted({1, x // 32, x // 8}):
        for peak in [x, 5*x//4, 3*x//2, 2*x, 4*x]:
            a, w = Fraction(2 * floor, x), Fraction(2 * peak, x)
            early = late = 0
            q_success = p_success = q_endpoint = 0
            for bits, (envelope, slopes) in words.items():
                succeeds = hits(slopes, a, w)
                q_weight = 3**sum(bits)
                q_success += q_weight * succeeds
                q_endpoint += q_weight * (slopes[-1] >= w)
                p_success += succeeds
                for path in count[bits]:
                    got = hits(path, floor, peak)
                    assert not succeeds or got
                    assert not got or max(envelope) >= peak
                    assert not got or max(slopes)*25*x >= 24*peak
                    eventual = unrestricted_hit(path[0], floor, peak)
                    assert not got or eventual
                    early += got
                    late += eventual and not got
            qp = Fraction(q_success, 4**t)
            assert qp >= Fraction(q_endpoint, 4**t) - a
            assert Fraction(p_success, modulus) >= 2*qp/(3*w)
            assert early >= Fraction(x, 12*w)*max(0, Fraction(q_endpoint, 4**t)-a)
            assert early <= (x + Fraction(t, 4))*x/peak
            early_total += early
            delayed_total += late
            cases += 1
    return cases, early_total, delayed_total


def check_rotations():
    checked = 0
    for t in range(1, 13):
        nonnegative = [0] * (t + 1)
        for mask in range(2**t):
            power = 1
            good = True
            for i in range(t):
                power *= 3 if (mask >> i) & 1 else 1
                good &= power >= 2**(i + 1)
            nonnegative[mask.bit_count()] += good
        for k in range(t + 1):
            if 3**k > 2**t:
                assert t*nonnegative[k] >= comb(t, k)
                checked += 1
    return checked


def check_endpoint():
    # Take X=2^p and W=2^(1 + floor(p*rho_*)); construct this rounded
    # exponent exactly using 2^(4(p+j)) <= 3^(3p) iff j <= p*rho_*.
    for p in (64, 256, 1024, 2048):
        t = p - 3
        j = ((3**(3*p)).bit_length() - 1) // 4 - p
        assert 2**(4*(p+j)) <= 3**(3*p) < 2**(4*(p+j+1))
        k = 0
        while 3**k < 2**(t+j+1):
            k += 1
        mass = sum(comb(t, r)*3**r for r in range(k, t+1))
        assert mass*8 >= 3*4**t
        print(f'boundary p={p} t={t} required-odds={k} '
              f'Q-tail (floor ppm)={mass*10**6//4**t}')


if __name__ == '__main__':
    for x in (256, 287, 1024, 1157, 4096, 8197):
        cases, early, late = shell_check(x)
        print(f'X={x} cases={cases} counted-within-deadline={early} '
              f'additional-later-hits={late}')
    print(f'positive endpoint rotation classes={check_rotations()}')
    check_endpoint()

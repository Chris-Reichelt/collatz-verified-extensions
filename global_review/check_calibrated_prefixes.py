"""Exact finite tests for the simultaneously calibrated prefix construction."""

from collections import Counter
from fractions import Fraction


def collatz(n):
    return (3 * n + 1) // 2 if n % 2 else n // 2


def physical_words(root, depth):
    """Enumerate legal words without deduplicating paths or stopping at repeats."""
    states = [(root, 0)]
    for length in range(depth + 1):
        for source, odd in states:
            yield length, odd, source
        if length == depth:
            break
        following = []
        for source, odd in states:
            following.append((2 * source, odd))
            candidate, remainder = divmod(2 * source - 1, 3)
            if remainder == 0 and candidate % 3 and candidate > 0:
                following.append((candidate, odd + 1))
        states = following


def dyadic_words(root, depth):
    """Use literal Fraction arithmetic, not the integer residue-class test."""
    stack = [(root, 0, 0)]
    while stack:
        value, length, odd = stack.pop()
        yield length, odd, value
        if length < depth:
            stack.append((2 * value, length + 1, odd))
            candidate = (2 * value - 1) / 3
            if (candidate > 0 and candidate.numerator % 3
                    and candidate.denominator % 3):
                stack.append((candidate, length + 1, odd + 1))


def maximizing_sources(words):
    maximum = Fraction(0)
    sources = []
    counts = Counter()
    for length, odd, source in words:
        counts[(length, odd)] += 1
        gain = Fraction(3**odd, 2**length)
        if gain > maximum:
            maximum, sources = gain, [source]
        elif gain == maximum:
            sources.append(source)
    return maximum, sources, counts


def passes_endpoint(source, length, depth):
    x = source
    odd = 0
    for _ in range(length):
        odd += x % 2
        x = collatz(x)
    target = 3**odd
    for d, q, _ in physical_words(x, depth):
        if (3**q << length) > (target << d):
            return False
    return True


def passes_by_sources(source, k):
    """Check for a beating source using only bounded forward simulations."""
    endpoint = source
    power = 1
    seen = set()
    for j in range(1, k + 1):
        seen.add(endpoint)
        if endpoint % 2:
            power *= 3
        endpoint = collatz(endpoint)
        if power < 1 << j or endpoint in seen:
            return False
    upper = (endpoint << k) // power
    for other in range(1, upper + 1):
        if other % 3 == 0:
            continue
        current = other
        other_power = 1
        visited = set()
        for length in range(2*k + 1):
            if current == endpoint:
                if (other_power << k) > (power << length):
                    return False
                break
            if current in visited:
                break
            visited.add(current)
            if current % 2:
                other_power *= 3
            current = collatz(current)
    return True


def check_least_sources():
    expected = [1] * 2 + [7] * 5 + [31] * 12
    comparisons = 0
    for k, answer in enumerate(expected):
        for source in range(1, answer + 1):
            if source % 3 == 0:
                continue
            accepted = passes_endpoint(source, k, 2*k)
            comparisons += 1
            assert accepted == (source == answer)
            assert accepted == passes_by_sources(source, k)
            if k <= 8:
                all_prefixes = all(
                    passes_endpoint(source, j, j + k) for j in range(k + 1)
                )
                assert all_prefixes == accepted
    return comparisons


def check_longer_plateaus():
    """Nesting permits checking only the two boundaries of each plateau."""
    plateaus = ((0, 1, 1), (2, 6, 7), (7, 55, 31), (56, 80, 703),
                (81, 107, 45055), (108, 128, 45127))
    previous = 1
    comparisons = 0
    for first, last, source in plateaus:
        for candidate in range(previous, source):
            if candidate % 3:
                assert not passes_by_sources(candidate, first)
                comparisons += 1
        assert passes_by_sources(source, last)
        comparisons += 1
        previous = source
    for candidate in range(previous, 100_000):
        if candidate % 3:
            assert not passes_by_sources(candidate, 129)
            comparisons += 1
    return comparisons


def check_smaller_modulus():
    tested = 0
    for extra in range(11):
        modulus = 3
        while 2 * modulus <= 3 << extra:
            modulus *= 3
        assert modulus <= (9 << extra) // 2
        for s in range(10):
            binary = 1 << s
            full_modulus = binary * modulus
            first = 1 + ((-2 * pow(modulus, -1, binary)) % binary) * modulus
            for b in (first, first + full_modulus):
                x = b
                for j in range(s + 1):
                    gain = Fraction(3**j, 2**j)
                    best, sources, _ = maximizing_sources(
                        physical_words(x, j + extra)
                    )
                    assert best == gain and sources == [b]
                    tested += 1
                    if j < s:
                        assert x % 2 == 1
                        x = collatz(x)
    return tested


def check_competitors():
    cases = (
        (10087, 81, 52, 26963, 2215, 17, 13),
        (45055, 108, 69, 115850, 30511, 6, 5),
    )
    for source, k, q, endpoint, other, d, other_q in cases:
        for start, length, odds in ((source, k, q), (other, d, other_q)):
            n = start
            count = 0
            for j in range(1, length + 1):
                count += n % 2
                n = collatz(n)
                if start == source:
                    assert 3**count > 1 << j
            assert (n, count) == (endpoint, odds)
        assert (3**other_q << k) > (3**q << d)


def main():
    endpoint_checks = 0
    actual_words = 0
    dyadic_cache = {}
    for s in range(10):
        for extra in range(8):
            odd_modulus = 2**s
            ternary_modulus = 3 ** (extra + 1)
            modulus = odd_modulus * ternary_modulus
            lift = (-2 * pow(ternary_modulus, -1, odd_modulus)) % odd_modulus
            least_source = 1 + lift * ternary_modulus
            assert 1 <= least_source <= modulus
            for b in (least_source, least_source + modulus):
                assert (b + 1) % odd_modulus == 0
                assert (b - 1) % ternary_modulus == 0
                x = b
                for j in range(s + 1):
                    height = j + extra
                    gain = Fraction(3**j, 2**j)
                    key = (j, height)
                    if key not in dyadic_cache:
                        z = 2 * gain - 1
                        dyadic_cache[key] = maximizing_sources(dyadic_words(z, height))
                    dyadic_max, dyadic_sources, dyadic_counts = dyadic_cache[key]
                    actual_max, actual_sources, counts = maximizing_sources(
                        physical_words(x, height)
                    )
                    assert dyadic_max == actual_max == gain
                    assert actual_sources == [b] and dyadic_sources == [1]
                    assert counts == dyadic_counts
                    actual_words += sum(counts.values())
                    endpoint_checks += 1
                    if j < s:
                        assert x % 2 and collatz(x) > x
                        x = collatz(x)

    # Test the dyadic bound past the transfer horizons independently.
    deeper_words = 0
    for j in range(10):
        gain = Fraction(3**j, 2**j)
        z = 2 * gain - 1
        best, sources, counts = maximizing_sources(dyadic_words(z, j + 15))
        assert best == gain and sources == [1]
        deeper_words += sum(counts.values())
    print(f"{endpoint_checks} physical endpoint checks, {actual_words} legal words")
    print(f"10 extended dyadic tests, {deeper_words} legal words")
    comparisons = check_least_sources()
    print(f"19 exact least-source values (k=0..18), {comparisons} source comparisons")
    print(f"{check_smaller_modulus()} endpoint tests with the smaller CRT modulus")
    check_competitors()
    wide_comparisons = check_longer_plateaus()
    print(f"6 plateaus through k=128, A(129)>99999, {wide_comparisons} comparisons")


if __name__ == "__main__":
    main()

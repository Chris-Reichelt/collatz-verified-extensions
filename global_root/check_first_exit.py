#!/usr/bin/env python3
"""Differential checks against an unpruned exact-rational trajectory oracle."""

from fractions import Fraction
import json

from first_exit_gain import iroot, search


def oracle(y: int, a: int, b: int) -> dict[int, int]:
    # Independently scans ALL unit starts <=Y. It does not use either
    # source localization or shared path caches, and tracks rational
    # gain directly rather than odd and total step counts.
    result: dict[int, int] = {}
    for u in range(1, y + 1):
        if u % 3 == 0:
            continue
        n = u
        gain = Fraction(1)
        seen: set[int] = set()
        while n <= y and n not in seen:
            seen.add(n)
            if n % 2:
                n = (3 * n + 1) // 2
                gain *= Fraction(3, 2)
            else:
                n //= 2
                gain /= 2
        if n > y and gain**b >= n**a:
            result.setdefault(n, u)
    return result


def main() -> None:
    for k in range(1, 8):
        for n in list(range(300)) + [10**30, 10**30 - 1, (2**200 + 5) ** k - 1]:
            r = iroot(n, k)
            assert r**k <= n < (r + 1) ** k
    checks = 0
    nonempty = 0
    for y in list(range(2, 221)) + [255, 511, 1023, 2047, 4095, 4615, 8191]:
        for a, b in [(1, 3), (1, 2), (2, 3)]:
            actual = search(y, a, b)
            got = {w["exit"]: w["source"] for w in actual["witnesses"]}
            expected = oracle(y, a, b)
            assert got == expected, (y, a, b, got, expected)
            checks += 1
            nonempty += bool(got)
    assert nonempty > 0, "Tests must exercise positive as well as empty exit sets"
    print(json.dumps({"differential_cases": checks, "nonempty_cases": nonempty,
                      "exact_integer_root_checks": 7 * 303}, sort_keys=True))
    # A reproducible certificate for very high finite bands is cheap
    # because the source cutoff is only a cube root. These finite rows
    # are not evidence of an established asymptotic theorem.
    for y in [10**3, 10**6, 10**9, 10**12, 10**15]:
        print(json.dumps(search(y), sort_keys=True))


if __name__ == "__main__":
    main()

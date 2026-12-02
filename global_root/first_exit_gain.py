#!/usr/bin/env python3
"""Exact, finite first-exit gain tests for the shortcut Collatz map.

No assertion that the test vanishes at infinitely many cutoffs is made.
Every search terminates: a source either exits [1,Y] or repeats there.
Source localization is proved in elementary_record_gain.txt, and its
gain >= H^(2/3) specialization is independently formalized in Lean.
"""

from __future__ import annotations

import argparse
import hashlib
import json


def iroot(n: int, k: int) -> int:
    """Floor of the positive integer kth root, without floating point."""
    if n < 0 or k < 1:
        raise ValueError("iroot requires n >= 0 and k >= 1")
    lo, hi = 0, 1 << ((n.bit_length() + k - 1) // k)
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if mid**k <= n:
            lo = mid
        else:
            hi = mid
    return lo


def step(n: int) -> int:
    return (3 * n + 1) // 2 if n & 1 else n // 2


def qualifies(h: int, odds: int, length: int, a: int, b: int) -> bool:
    """Test (3^odds / 2^length)^b >= h^a using only integers."""
    return 3 ** (b * odds) >= (h**a << (b * length))


def search(cutoff: int, a: int = 2, b: int = 3) -> dict:
    """Count distinct high-gain first exits, with exponent a/b.

    All unit starts u are logically allowed. The affine inequality
    H >= u*g localizes any qualifying one to u^b <= H^(b-a).
    A first exit is at most floor((3Y+1)/2), so the indicated source
    cutoff is exhaustive. Cached closed paths may contain any cycle;
    neither convergence to 1 nor absence of other cycles is assumed.
    """
    if cutoff < 2 or not (0 < a < b):
        raise ValueError("require Y >= 2 and 0 < a < b")
    exit_ceiling = (3 * cutoff + 1) // 2
    source_ceiling = min(cutoff, iroot(exit_ceiling ** (b - a), b))
    # None means the forward path never exits [1,Y]. Otherwise a tuple
    # is (first exit, number of odd steps, total shortcut steps).
    memo: dict[int, tuple[int, int, int] | None] = {}
    witnesses: dict[int, tuple[int, int, int]] = {}
    sources = 0
    exiting_sources = 0
    max_visited = 0
    closed_cycles: set[tuple[int, ...]] = set()
    for source in range(1, source_ceiling + 1):
        if source % 3 == 0:
            continue
        sources += 1
        path: list[int] = []
        at: dict[int, int] = {}
        n = source
        while n <= cutoff and n not in memo and n not in at:
            at[n] = len(path)
            path.append(n)
            max_visited = max(max_visited, n)
            n = step(n)
        if n > cutoff:
            result = (n, 0, 0)
        elif n in memo:
            result = memo[n]
        else:
            cycle = path[at[n] :]
            start = cycle.index(min(cycle))
            closed_cycles.add(tuple(cycle[start:] + cycle[:start]))
            result = None
        for v in reversed(path):
            if result is not None:
                h, q, t = result
                result = (h, q + (v & 1), t + 1)
            memo[v] = result
        result = memo[source]
        if result is not None:
            exiting_sources += 1
            h, q, t = result
            if qualifies(h, q, t, a, b):
                previous = witnesses.get(h)
                # Store the smallest qualifying source. A witness need
                # not maximize gain; existence determines this test.
                if previous is None or source < previous[0]:
                    witnesses[h] = (source, q, t)

    digest = hashlib.sha256()
    for n in sorted(memo):
        digest.update((json.dumps([n, memo[n]], separators=(",", ":")) + "\n").encode())
    return {
        "cutoff": cutoff,
        "gain_exponent": [a, b],
        "exit_ceiling": exit_ceiling,
        "source_ceiling": source_ceiling,
        "unit_sources": sources,
        "exiting_sources": exiting_sources,
        "resolved_states": len(memo),
        "max_internal_state": max_visited,
        "closed_cycles": [list(c) for c in sorted(closed_cycles)],
        "distinct_qualifying_exits": len(witnesses),
        "witnesses": [
            {"exit": h, "source": u, "odd_steps": q, "steps": t}
            for h, (u, q, t) in sorted(witnesses.items())
        ],
        "resolved_state_sha256": digest.hexdigest(),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cutoff", type=int, nargs="+")
    parser.add_argument("--numerator", type=int, default=2)
    parser.add_argument("--denominator", type=int, default=3)
    args = parser.parse_args()
    for cutoff in args.cutoff:
        print(json.dumps(search(cutoff, args.numerator, args.denominator), sort_keys=True))


if __name__ == "__main__":
    main()

"""Exact finite ancestor counts, with a complete orbit check for each start."""
from bisect import bisect_right
from collections import defaultdict
from fractions import Fraction

def finite_check(limit):
    members = defaultdict(list)
    max_steps = 0
    for n in range(1, limit + 1):
        if n % 3 == 0:
            continue
        v = n
        orbit = set()
        while v not in orbit:
            orbit.add(v)
            v = (3*v+1)//2 if v % 2 else v//2
        # Revisiting any state completes the forward-orbit membership check.
        max_steps = max(max_steps, len(orbit))
        for target in orbit:
            members[target].append(n)
    worst = Fraction(1)
    example = None
    for target, hits in members.items():
        # A new ancestor at X alone can only decrease the ratio. A strict
        # increase requires X/2 to hit an ancestor; the starting ratio is 1.
        for i, n in enumerate(hits, 1):
            X = 2*n
            if X > limit:
                break
            total = bisect_right(hits, X)
            upper = total - i
            assert upper > 0 and total <= 5*upper
            if total*worst.denominator > upper*worst.numerator:
                worst = Fraction(total, upper)
                example = (target, X, total, upper)
    print(f"Cutoffs 0..{limit}, {len(members)} targets with nonempty finite counts")
    print(f"Maximum distinct states observed per start: {max_steps}")
    print(f"Maximum observed cumulative/shell ratio: {worst}")
    print(f"Attaining example (target, cutoff, cumulative, shell): {example}")

if __name__ == "__main__":
    finite_check(50000)

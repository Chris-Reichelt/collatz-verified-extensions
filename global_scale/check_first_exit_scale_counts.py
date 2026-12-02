"""Finite integer checks for the scale-count proof. Run with Python 3."""

from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from math import comb
from pathlib import Path


def step(value):
    if value % 2:
        return (3 * value + 1) // 2
    return value // 2


def barrier_counts(length, left, right):
    """Count words obeying left * 3**a >= right * 2**t at all prefixes."""
    counts = {0: 1}
    for t in range(1, length + 1):
        updated = {}
        for a, count in counts.items():
            for new_a in (a, a + 1):
                if left * 3**new_a >= right * 2**t:
                    updated[new_a] = updated.get(new_a, 0) + count
        counts = updated
    return counts


def physical_filter(length):
    """Examine four full periods directly using actual map iterates."""
    period = 1 << length
    words = [0] * period
    unit_words = [0] * period
    strict_words = set()
    soft_words = set()
    survivors = 0
    soft_unit_lifts = 0
    strict_unit_lifts = 0
    for start in range(4 * period, 8 * period):
        value = start
        bits = 0
        numerator = 1
        strict = True
        soft = True
        survives = True
        for t in range(1, length + 1):
            bit = value % 2
            bits = (bits << 1) | bit
            value = step(value)
            if bit:
                numerator *= 3
            denominator = 1 << t
            strict = strict and numerator >= denominator
            soft = soft and 13 * numerator >= 12 * denominator
            survives = survives and value >= start
        assert not strict or survives
        assert not survives or soft
        words[bits] += 1
        if strict:
            strict_words.add(bits)
        if soft:
            soft_words.add(bits)
        if start % 3:
            unit_words[bits] += 1
            survivors += survives
            strict_unit_lifts += strict
            soft_unit_lifts += soft
    assert all(count == 4 for count in words)
    assert all(2 <= count <= 3 for count in unit_words)
    assert strict_unit_lifts <= survivors <= soft_unit_lifts
    strict_counts = barrier_counts(length, 1, 1)
    soft_counts = barrier_counts(length, 13, 12)
    assert len(strict_words) == sum(strict_counts.values())
    assert len(soft_words) == sum(soft_counts.values())
    if length:
        q = next(q for q in range(length + 1) if 3**q >= period)
        assert strict_counts[q] * length >= comb(length, q)
    return 4 * period, survivors


def exit_height(start, cutoff):
    seen = set()
    value = start
    while value <= cutoff and value not in seen:
        seen.add(value)
        value = step(value)
    return value if value > cutoff else None


def test_exit_transport():
    cap = 400
    sources = [n for n in range(1, cap + 1) if n % 3]
    cutoffs = (400, 401, 499, 700, 1000, 2000, 4000, 8000, 16000,
               32000, 64000, 128000)
    previous = {}
    old_owners = set(sources)
    mergers = deaths = kept = 0
    for cutoff in cutoffs:
        direct = {n: exit_height(n, cutoff) for n in sources}
        owners = {}
        for n in sources:
            if direct[n] is not None:
                owners.setdefault(direct[n], n)
        assert set(owners.values()) <= old_owners
        old_owners = set(owners.values())
        if previous:
            old_heights = {height for height in previous.values()
                           if height is not None}
            continued = {height: exit_height(height, cutoff)
                         for height in old_heights}
            for n in sources:
                old = previous[n]
                assert direct[n] == (continued[old] if old is not None else None)
            active = [height for height in continued.values() if height is not None]
            assert set(active) == set(direct.values()) - {None}
            mergers += len(active) - len(set(active))
            deaths += len(old_heights) - len(active)
            kept += sum(old == new for old, new in continued.items())
        previous = direct
    assert deaths and mergers and kept
    assert set(previous.values()) == {None}
    return len(cutoffs), mergers, deaths, kept


def check_calibrated_source_search():
    """Compare the separate source search with a rational inverse-tree oracle."""
    path = Path(__file__).resolve().parents[1] / "global_review" / "check_calibrated_prefixes.py"
    spec = spec_from_file_location("calibrated_prefixes_check", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)

    def direct_tree(start, k):
        endpoint = start
        gain = Fraction(1)
        for _ in range(k):
            gain *= Fraction(3 if endpoint % 2 else 1, 2)
            endpoint = step(endpoint)
        level = [(endpoint, Fraction(1))]
        for depth in range(2 * k + 1):
            if any(g > gain for _, g in level):
                return False
            if depth == 2 * k:
                break
            children = []
            for value, g in level:
                children.append((2 * value, g / 2))
                if value % 9 in (2, 8):
                    children.append(((2 * value - 1) // 3, 3 * g / 2))
            level = children
        return True

    comparisons = 0
    for k in range(11):
        for start in range(1, 201):
            if start % 3:
                assert direct_tree(start, k) == module.passes_by_sources(start, k)
                comparisons += 1
    return comparisons


def main():
    checked = surviving = 0
    for length in range(14):
        octave_size, survivors = physical_filter(length)
        checked += octave_size
        surviving += survivors
    for length in range(1, 257):
        q = next(q for q in range(length + 1) if 3**q >= (1 << length))
        assert length * barrier_counts(length, 1, 1)[q] >= comb(length, q)
    cutoffs, mergers, deaths, kept = test_exit_transport()
    print(f"Physical starts checked: {checked}; unit survivors: {surviving}.")
    print("Strict and soft parity barriers matched through depth 13.")
    print("Integer rotation lower bound passed through depth 256.")
    print(f"Fixed-source transport and marginal nesting passed on {cutoffs} cutoffs: "
          f"{mergers} merged, {deaths} terminated, {kept} unchanged heights.")
    comparisons = check_calibrated_source_search()
    print(f"Independent calibrated-source predicate comparisons: {comparisons}.")


if __name__ == "__main__":
    main()

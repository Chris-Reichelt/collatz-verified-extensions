#!/usr/bin/env python3
"""Exact image-count bounds for a finite simple shortcut Collatz path.

The theorem and its scope are in window_bound.txt. This does not prove
that every trajectory is bounded, or extend a convergence range.
"""

from fractions import Fraction
from math import comb


def fixed_depth_bound(width: int, depth: int) -> int:
    """Bound states in any interval of `width` consecutive integers.

    At most `depth` terminal states lack an image within a finite path.
    Other states have distinct images. A parity-word count and an image
    interval count both apply to each fixed odd-step count.
    """
    if width < 1 or depth < 0:
        raise ValueError("width must be positive and depth nonnegative")
    modulus = 1 << depth
    representatives = (width + modulus - 1) // modulus
    total = depth
    for odd_count in range(depth + 1):
        by_words = representatives * comb(depth, odd_count)
        numerator = 3**odd_count * (3 * (width - 1) + modulus - 1)
        by_images = numerator // (3 * modulus) + 1
        total += min(by_words, by_images)
    return min(width, total)


def dyadic_reciprocal_certificate(last_shell: int = 512) -> dict:
    """An exact rational certificate that the universal reciprocal sum <34.

    Shell k is [2^k,2^(k+1)). The tail inequality is proved in the note.
    No sample trajectory is used to justify the infinite tail.
    """
    if last_shell < 0:
        raise ValueError("last_shell must be nonnegative")
    first_tail = last_shell + 1
    partial = sum(
        (Fraction(fixed_depth_bound(1 << k, k), 1 << k)
         for k in range(last_shell + 1)),
        Fraction(0),
    )
    r1, r2 = Fraction(967, 1000), Fraction(981, 1000)
    assert r1**5 > Fraction(27, 32)
    assert r2**5 > Fraction(25000, 27648)
    tail = (
        Fraction(2 * last_shell + 5, 1 << last_shell)
        + 2 * r1**first_tail / (1 - r1)
        + r2**first_tail / (1 - r2)
    )
    return {
        "last_shell": last_shell,
        "partial": partial,
        "tail_upper": tail,
        "total_upper": partial + tail,
        "strictly_below_34": partial + tail < 34,
    }


if __name__ == "__main__":
    certificate = dyadic_reciprocal_certificate()
    for key, value in certificate.items():
        print(f"{key}: {float(value):.12f}" if isinstance(value, Fraction)
              else f"{key}: {value}")
    for k in (8, 12, 20, 40, 80, 160):
        print(f"width=2^{k} bound={fixed_depth_bound(1 << k, k)}")

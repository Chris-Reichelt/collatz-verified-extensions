#!/usr/bin/env python3
"""Construct/check a finite inverse-Collatz density certificate.

Build uses NumPy floating-point sweeps to find integer weights. Check uses
only Python's standard library and derives every child from the inverse map.
The witness is a gzip stream of little-endian positive uint32 weights, one
per active residue in increasing order. All weights and transition bounds
used in the proof are checked separately from the search.
"""
import argparse
import array
import gzip
import hashlib
import math
import sys
from fractions import Fraction

Q = 10**9
# An index lookup for each type of inverse step; computed floors are just
# candidates until the integer-power check certifies them.
BASES = [(1, 2**e) for e in range(1, 5)] + [(3, 2**e) for e in range(1, 5)]


def interval_product(x, y):
    """Enclose a product as [lo*2**shift, hi*2**shift]."""
    lo, hi, exp = x
    a, b, f = y
    low, high = lo*a, hi*b
    shift = max(0, high.bit_length() - 160)
    return low >> shift, (high + (1 << shift) - 1) >> shift, exp + f + shift


def int_power(base, exponent):
    value, factor = (1, 1, 0), (base, base, 0)
    while exponent:
        if exponent & 1:
            value = interval_product(value, factor)
        factor = interval_product(factor, factor)
        exponent >>= 1
    return value


def bounded_above(left, right):
    """Prove upper(left) <= lower(right) by exact integer comparison."""
    _, hi, e = left
    lo, _, f = right
    return (hi << max(0, e-f)) <= (lo << max(0, f-e))


def weights(alpha):
    p, q = alpha.numerator, alpha.denominator
    result = []
    for n, d in BASES:
        # w/Q <= (n/d)**(p/q) iff w**q * d**p <= Q**q * n**p.
        w = math.floor(Q * (n / d)**float(alpha))
        right = interval_product(int_power(Q, q), int_power(n, p))
        while w > 0:
            left = interval_product(int_power(w, q), int_power(d, p))
            if bounded_above(left, right):
                break
            w -= 1
        if w <= 0:
            raise ValueError("could not certify a positive coefficient")
        result.append(w)
    return result


def write_witness(path, data):
    with open(path, "wb") as dest:
        with gzip.GzipFile(filename="", fileobj=dest, mode="wb", mtime=0, compresslevel=6) as out:
            out.write(data)


def build(args, alpha):
    import numpy as np
    mod = 3**args.k
    n = 2*(mod//9)
    i = np.arange(n, dtype=np.int64)
    r = 9*(i//2) + np.where(i % 2 == 0, 2, 8)
    first = np.array([0, 1, 0, 0, 1, 2, 0, 3, 0], dtype=np.int64)

    def reach(target):
        s = first[target % 9]
        t = (target << s) % mod
        return (2*(t//9) + (t % 9 == 8)).astype(np.int32), s

    ev, es = reach(2*r)
    # Fold the three odd targets once per sweep: multiplying the three
    # lifts by a power of 2 permutes their offsets modulo 3.
    od, os = reach((2*r-1)//3)
    m = n//3
    od %= m
    we = np.exp2(-float(alpha)*(1+es))
    wo = np.exp2(float(alpha)*(math.log2(1.5)-os))
    h = np.ones(n)
    for sweep in range(1, args.sweeps+1):
        minimum = h.reshape(3, m).min(axis=0)
        nh = we*h[ev] + wo*minimum[od]
        ratio = float((nh / h).min())
        if sweep == 1 or sweep % 25 == 0:
            print(f"sweep={sweep} min_ratio={ratio:.12f}", flush=True)
        if ratio >= args.stop or sweep == args.sweeps:
            break
        h = nh/nh.mean()
    data = np.rint(h * (10**9/h.max())).astype("<u4").tobytes()
    write_witness(args.path, data)
    print(f"saved sweeps={sweep} rows={n} ratio_estimate={ratio:.12f}")


def hit(raw, modulus):
    """Double an actual residue until it first reaches 2 or 8 modulo 9."""
    t = raw % modulus
    for steps in range(4):
        if t % 9 in (2, 8):
            return 2*(t//9) + int(t % 9 == 8), steps
        t = 2*t % modulus
    raise ArithmeticError("nonunit passed as an inverse target")


def check(args, alpha):
    mod = 3**args.k
    n = 2*(mod//9)
    with gzip.open(args.path, "rb") as src:
        data = src.read(4*n+1)
    if len(data) != 4*n:
        raise ValueError("witness byte length incompatible with level")
    print(f"sha256_uncompressed={hashlib.sha256(data).hexdigest()}")
    h = array.array("I")
    if h.itemsize != 4:
        raise RuntimeError("uint32 array unavailable")
    h.frombytes(data)
    if sys.byteorder != "little":
        h.byteswap()
    low, high = min(h), max(h)
    if low <= 0:
        raise ValueError("all weights must be positive")

    w = weights(alpha)
    print(f"Q={Q} lower_numerators={w} bases={BASES}")
    min_num, min_den, worst_r = 0, 1, None
    branch_min = None
    root_min = None
    for i, hr in enumerate(h):
        r = 9*(i//2) + (8 if i % 2 else 2)
        ev, es = hit(2*r, mod)
        ys = (2*r-1)//3 % (mod//3)
        # Evaluate each raw lift separately: no compressed odd index, no
        # stride assumption, and no reliance on the producer's lookup table.
        odd = min(w[4+s]*h[j] for j,s in
                  (hit(ys + t*(mod//3), mod) for t in range(3)))
        even = w[es]*h[ev]
        # The longest first-hit paths ending at 2 and 8 modulo 9 have
        # lengths 3 and 1 respectively (read the unit doubling cycle).
        prefix = w[2] if r % 9 == 2 else w[0]
        mass = prefix*min(even, odd)
        branch_min = mass if branch_min is None else min(branch_min, mass)
        mass = prefix*hr
        root_min = mass if root_min is None else min(root_min, mass)
        rhs = even + odd
        lhs = Q*hr
        if rhs <= lhs:
            raise ValueError(f"failed strict inequality at r={r}")
        if worst_r is None or rhs*min_den < lhs*min_num:
            min_num, min_den, worst_r = rhs, lhs, r
    delta = Fraction(min_num-min_den, min_den)
    if delta < Fraction(args.margin):
        raise ValueError(f"margin too small: {delta}")
    # Delta*low/(8*high) is valid because a* <= 8a and alpha < 1.
    constant = delta*low/(8*high)
    print(f"PASS k={args.k} alpha={alpha} active={n} units={3*n}")
    print(f"min_weight={low} max_weight={high} worst_residue={worst_r}")
    print(f"delta_lower={delta} delta_decimal={float(delta):.12g}")
    print(f"uniform_constant={constant} uniform_constant_decimal={float(constant):.12g}")
    print("strict-margin bound holds for 3 ∤ a and x >= 16a")
    root_constant = min(Fraction(1, 2), Fraction(root_min, Q*high))
    branch_constant = min(Fraction(1, 32), Fraction(branch_min, Q**2*high))
    print(f"nonperiodic_constant={root_constant} decimal={float(root_constant):.12g}")
    print(f"all_unit_constant={branch_constant} decimal={float(branch_constant):.12g}")
    print("root-term bounds: pi_a(x) >= constant * (x/a)^alpha for x >= a")
    one_constant = Fraction(w[2]*h[1], Q*high)
    print(f"h_at_8={h[1]} one_constant={one_constant} decimal={float(one_constant):.12g}")
    print("pi_1(x) >= one_constant * x^alpha for x >= 8 (nonperiodic seed 4)")



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["build", "check"])
    parser.add_argument("path", help="gzip file containing the active weight vector")
    parser.add_argument("--k", type=int, default=15)
    parser.add_argument("--alpha", default="0.8811460")
    parser.add_argument("--sweeps", type=int, default=300)
    parser.add_argument("--stop", type=float, default=1.0000014)
    parser.add_argument("--margin", default="0.000001")
    args = parser.parse_args()
    alpha = Fraction(args.alpha)
    if not 3 <= args.k <= 18 or not 0 < alpha < 1 or args.sweeps < 1:
        parser.error("require 3 <= k <= 18, 0 < alpha < 1, and positive sweeps")
    if args.mode == "build":
        build(args, alpha)
    else:
        check(args, alpha)


if __name__ == "__main__":
    main()

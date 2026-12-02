#!/usr/bin/env python3
"""Bracket feasibility for level 15; regenerate endpoint witnesses using integer sweeps.

Usage: OPENBLAS_NUM_THREADS=1 python density_bracket.py k15-881146.u32.gz
NumPy builds the two witnesses. Python's unbounded integers and literal inverse
children verify each row. The saved base witness is the only required data file.
"""
import gzip
import sys
from fractions import Fraction

import numpy as np

from density_certificate import BASES, bounded_above, hit, int_power, interval_product, weights

MOD = 3**15
ROWS = 2*MOD//9
Q = 10**8
SWEEPS = 100


def coefficient_bounds(alpha):
    p, q = alpha.numerator, alpha.denominator
    # density_certificate.weights uses denominator 10**9. Downscale then
    # independently prove that the next numerator encloses the true weight.
    low = [a//10 for a in weights(alpha)]
    upper = []
    for l, (n, d) in zip(low, BASES):
        u = l+1
        right = interval_product(int_power(Q,q), int_power(n,p))
        while not bounded_above(right, interval_product(int_power(u,q), int_power(d,p))):
            u += 1
        upper.append(u)
    return low, upper


def projected(raw):
    distances = np.array([0,1,0,0,1,2,0,3,0], dtype=np.int64)
    s = distances[raw%9]
    t = (raw << s) % MOD
    return (2*(t//9)+(t%9==8)).astype(np.int32), s


def proposal(base_weights, coeff):
    i = np.arange(ROWS)
    r = 9*(i//2)+np.where(i%2==0, 2, 8)
    ev, es = projected(2*r)
    od, os = projected((2*r-1)//3)
    od %= ROWS//3
    we, wo = np.array(coeff)[es], np.array(coeff)[4+os]
    h = base_weights.astype(np.int64)*8
    for _ in range(SWEEPS):
        # Check a global overestimate before the vectorized int64 operations.
        if int(h.max())*(max(coeff[:4])+max(coeff[4:]))+Q//2 >= 2**63:
            raise ArithmeticError("integer overflow in witness proposal")
        m = h.reshape(3,-1).min(axis=0)
        h = (we*h[ev] + wo*m[od] + Q//2)//Q
    if h.min() <= 0:
        raise ArithmeticError("nonpositive witness")
    return h.tolist()


def verify(lo_h, hi_h, lo_w, hi_w):
    min_num, min_den = 2,1
    max_num, max_den = 0,1
    branch_min, root_min = None, None
    for i in range(ROWS):
        r = 9*(i//2) + (8 if i%2 else 2)
        ev, es = hit(2*r, MOD)
        y = ((2*r-1)//3) % (MOD//3)
        children = [hit(y+j*(MOD//3), MOD) for j in range(3)]
        lhs = Q*lo_h[i]
        even = lo_w[es]*lo_h[ev]
        odd = min(lo_w[4+s]*lo_h[j] for j,s in children)
        rhs = even + odd
        prefix = lo_w[2] if r%9 == 2 else lo_w[0]
        mass = prefix*min(even,odd)
        branch_min = mass if branch_min is None else min(branch_min,mass)
        mass = prefix*lo_h[i]
        root_min = mass if root_min is None else min(root_min,mass)
        if rhs*min_den < lhs*min_num:
            min_num, min_den = rhs,lhs
        lhs = Q*hi_h[i]
        rhs = hi_w[es]*hi_h[ev] + min(hi_w[4+s]*hi_h[j] for j,s in children)
        if rhs*max_den > lhs*max_num:
            max_num, max_den = rhs,lhs
    hmax = max(lo_h)
    root_c = min(Fraction(1,2), Fraction(root_min,Q*hmax))
    all_c = min(Fraction(1,32), Fraction(branch_min,Q**2*hmax))
    one_c = Fraction(lo_w[2]*lo_h[1],Q*hmax)
    return Fraction(min_num,min_den), Fraction(max_num,max_den), (root_c, all_c, one_c)


def main():
    with gzip.open(sys.argv[1], "rb") as src:
        b = np.frombuffer(src.read(4*ROWS+1), dtype="<u4")
    if len(b) != ROWS or not b.min():
        raise ValueError("invalid base witness")
    lo, hi = Fraction("0.881248"), Fraction("0.881249")
    lo_w,_ = coefficient_bounds(lo)
    _,hi_w = coefficient_bounds(hi)
    lo_h = proposal(b,lo_w)
    hi_h = proposal(b,hi_w)
    amin,amax,constants = verify(lo_h,hi_h,lo_w,hi_w)
    print(f"rows={ROWS} integer_sweeps={SWEEPS} Q={Q}")
    print(f"alpha_lo={lo} min_ratio_lower={amin} delta={float(amin-1):.12g}")
    print(f"alpha_hi={hi} max_ratio_upper={amax} deficit={float(1-amax):.12g}")
    if not amin>1>amax:
        raise SystemExit("FAIL")
    for name,c in zip(("nonperiodic_unit","all_unit","target_one"),constants):
        print(f"{name}_constant={c} decimal={float(c):.12g}")
    print("PASS level-15 weak Bellman feasibility supremum lies in [0.881248,0.881249)")


if __name__ == "__main__":
    main()

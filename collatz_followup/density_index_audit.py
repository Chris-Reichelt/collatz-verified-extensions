#!/usr/bin/env python3
"""Compare the paper's rolling indices (one thread) to all literal inverse lifts."""
from density_certificate import hit


def rolling(level, corrected):
    m = 3**(level-3)
    n = 3*m
    def advance(x, step, modulus):
        if corrected:
            return (x + step) % modulus
        total = x+step
        return total-modulus if total >= modulus else total

    e0, e1 = 0, 14%n
    a, b, c, d, e = (v % m for v in (0, 6, 2, 2, 1))
    for u in range(m):
        for offset, odd0, os0, odd1, os1 in ((0, 2*a, 1, 2*d, 2),
                                              (9, 2*b, 3, 2*e, 0),
                                              (18, 2*c+1, 1, 2*e+1, 0)):
            for residue, even, even_shift, odd, odd_shift in (
                    (27*u+offset+2, 2*e0+1, 1, odd0, os0),
                    (27*u+offset+8, 2*e1, 3, odd1, os1)):
                yield residue, even, even_shift, [odd+i*2*m for i in range(3)], odd_shift
            e0, e1 = advance(e0, 4, n), advance(e1, 16, n)
        a, b, c, d, e = [advance(v, step, m) for v,step in zip((a,b,c,d,e),(4,16,4,8,2))]


def audit(k, corrected):
    modulus = 3**k
    for r, ev, es, targets, os in rolling(k, corrected):
        even = hit(2*r, modulus)
        y = (2*r-1)//3
        odd = sorted(hit(y+j*(modulus//3), modulus) for j in range(3))
        if (ev,es) != even or [(t,os) for t in targets] != odd:
            return f"mismatch r={r} even={ev,es} expected={even} odd={targets,os} expected={odd}"
    return "PASS"


if __name__ == "__main__":
    for k in range(4,12):
        original = audit(k, False)
        fixed = audit(k, True)
        print(f"k={k} original={original} modulo_correction={fixed}")
        if fixed != "PASS" or (original == "PASS") != (k >= 6):
            raise SystemExit("unexpected index result")

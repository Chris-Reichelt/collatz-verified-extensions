#!/usr/bin/env python3
"""Exact checks for the two-state size/time upper bound; standard library only."""
from collections import defaultdict
from decimal import Decimal, localcontext
from fractions import Fraction as F
from math import comb


def ln_series(x, terms=100):
    assert 1 <= x <= 2
    z = (x-1)/(x+1)
    zz = z*z
    v, total = z, F(0)
    for i in range(terms):
        total += v/(2*i+1)
        v *= zz
    return 2*total, 2*total + 2*v/((2*terms+1)*(1-zz))


LN2 = ln_series(F(2))


def ln_bounds(x):
    x = F(x)
    assert x > 0
    k = 0
    while x < 1:
        x *= 2
        k -= 1
    while x > 2:
        x /= 2
        k += 1
    a, b = ln_series(x)
    if k >= 0:
        return a+k*LN2[0], b+k*LN2[1]
    return a+k*LN2[1], b+k*LN2[0]


def ratio(x, y):
    assert x[0] >= 0 and y[0] > 0
    return x[0]/y[1], x[1]/y[0]


def dec(x):
    with localcontext() as ctx:
        ctx.prec = 35
        return str(Decimal(x.numerator)/Decimal(x.denominator))


def T(n):
    return (3*n+1)//2 if n % 2 else n//2


def main():
    z = F(3, 4)
    A = F(5376, 3367)
    B = z*A
    assert B == F(4032, 3367)
    assert z+z*z >= 1+z**5
    for v in (1, 2, 4, 5, 7, 8):
        u = z if v % 3 == 1 else F(1)
        terms = F(0)
        for e in range(6):
            parent = (2**e)*v
            if parent % 9 in (2, 8):
                child = (2*parent-1)//3
                assert child > 0 and child % 2 and child % 3
                terms += z**e*(z if child % 3 == 1 else 1)
        assert terms/(1-z**6) <= A*u
    assert B**4 < 3
    assert 2*5**4 < 6**4
    assert F(16,3)*B/(B-1)*F(6,5) == F(129024,3325) < 39
    print('PASS six exact residue rows and constant C<39')

    eta = ratio(ln_bounds(B), ln_bounds(3))
    base = ratio(ln_bounds(F(4,3)), LN2)
    ell = (base[0]+eta[0], base[1]+eta[1])
    beta = (F(9,5)*base[0]+F(4,5)*eta[0],
            F(9,5)*base[1]+F(4,5)*eta[1])
    alpha = F(88124804,100000000)
    coefficient = ratio((alpha+eta[0],alpha+eta[1]),ell)
    assert beta[1] < F(8783170,10000000) < F(881248,1000000)
    assert coefficient[0] > F(18050613,10000000)
    for name, interval in [('eta',eta),('log2_lambda',ell),('beta',beta),
                           ('c_alpha',coefficient)]:
        assert interval[1]-interval[0] < F(1,10**70)
        print(name, dec(interval[0]), dec(interval[1]))
    print('PASS rational logarithm bounds (positive series and explicit tails)')

    # Actual paths, with multiplicities, check the generating bound before
    # any shell/affine comparison. Repeated vertices are deliberately retained.
    path_cases = 0
    for b in (1,2,4,5,7,11,13,17,25,31,41,127):
        layer = {(b,0):1}
        per_q = defaultdict(int)
        for t in range(19):
            for (n,q), count in layer.items():
                per_q[q] += count
            for q, count in per_q.items():
                bound = (z if b % 3 == 1 else F(1))/(z*(1-z))*z**(-t)*B**q
                assert count <= bound, (b,t,q,count,bound)
                path_cases += 1
            nxt = defaultdict(int)
            for (n,q), count in layer.items():
                nxt[2*n,q] += count
                if n % 9 in (2,8):
                    nxt[(2*n-1)//3,q+1] += count
            layer = nxt
    print('PASS weighted reverse-path counts:', path_cases, 'cases')

    # Independent forward orbits check the shell and strict Q condition.
    targets = (1,2,4,5,7,11,13,17,25,31,41,127)
    shell_cases = 0
    for X in (16,31,32,63,64,127,128,255,256,511,1024,2048):
        hits = {b:[0]*25 for b in targets}
        for n in range(X//2+1,X+1):
            if n % 3 == 0:
                continue
            current, seen = n, set()
            for j in range(25):
                if current in hits and current not in seen:
                    seen.add(current)
                    for t in range(j,25):
                        hits[current][t] += 1
                current = T(current)
        for b in targets:
            for t,count in enumerate(hits[b]):
                rhs = (1 << (t+1))*b
                Q, p3 = -1, 1
                while p3*X < rhs:
                    Q += 1
                    p3 *= 3
                if Q < 0:
                    assert count == 0
                else:
                    bound = F(16,3)*F(4,3)**t*(B**(Q+1)-1)/(B-1)
                    assert count <= bound, (b,X,t,count,bound)
                    # Independent binary-word bound from the affine formula.
                    assert count <= (t+1)*sum(comb(t,q) for q in range(min(t,Q)+1))
                shell_cases += 1
    print('PASS direct forward shell counts:',shell_cases,'cases')
    print('ALL CHECKS PASSED')


if __name__ == '__main__':
    main()

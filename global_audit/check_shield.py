"""Exact finite examples for bounded odd-inverse coalescence during a climb."""
from functools import lru_cache


def step(n):
    return (3*n+1)//2 if n%2 else n//2


def convergent_example(t, d):
    """Choose an odd j by lifting the discrete log modulo each power of 3."""
    assert t >= 1 and d >= 1
    modulus = 3**(t+d)
    target = (pow(2, 1-t, modulus)*3**t-1) % modulus
    j, order, current = 1, 2, 3
    assert pow(2, j, current) == target % current
    while current < modulus:
        current *= 3
        j = next(x for x in (j, j+order, j+2*order)
                 if pow(2, x, current) == target % current)
        order *= 3
    while (1 << j) + 1 <= 3**t:
        j += order
    m = (1 << t)*(((1 << j)+1)//3**t)-1
    assert m > 1 and m % (3**d) == 1 and (m+1) % (1 << t) == 0
    path = [m]
    for _ in range(t):
        assert path[-1] % 2
        path.append(step(path[-1]))
    assert path[-1] == 1 << j
    # Subsequent steps are j exact halvings.
    return m, j, path


def smaller_source(m, z, odd_budget):
    """Search all inverse histories with this odd budget, without an even-step cap."""
    seen = set()

    @lru_cache(None)
    def bound(s):
        return m*3**s

    stack = [(z, odd_budget)]
    while stack:
        x, s = stack.pop()
        if (x,s) in seen:
            continue
        seen.add((x,s))
        if x < m:
            return x, len(seen)
        # A source y<m can only reach x if x+1 <= (3/2)^s*(y+1).
        if ((x+1) << s) > bound(s):
            continue
        stack.append((2*x,s))
        if s and x%3 == 2:
            stack.append(((2*x-1)//3,s-1))
    return None, len(seen)


def check():
    for t,d in ((1,1),(2,2),(3,1),(3,3),(4,2),(5,3),(7,2)):
        m,j,path = convergent_example(t,d)
        checked=0
        for i,z in enumerate(path):
            y,nodes=smaller_source(m,z,d+i)
            assert y is None
            checked+=nodes
        print(f"t={t} d={d} m_bits={m.bit_length()} j={j} inverse_states={checked}"
              f" first_descent={next(h for h in range(1,t+j+1) if h>t and (1<<(j-h+t))<m)}")
    count=0
    for d in range(1,5):
        for t in range(1,8):
            mod=2**t * 3**d
            b=1+(3**d)*((-2*pow(3**d,-1,2**t))%2**t)
            for m in (b,b+mod):
                if m<=1:continue
                z=m
                for i in range(t+1):
                    y,_=smaller_source(m,z,d+i)
                    assert y is None
                    z=step(z)
                    count+=1
    print(f"CRT prefix targets separately searched={count}")


if __name__=="__main__":
    check()

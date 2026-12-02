"""Exact count and trajectory checks for logarithmic_false_minima.txt."""
from math import comb
from collections import defaultdict
from heapq import nsmallest


def shortcut(n):
    return (3*n+1)//2 if n % 2 else n//2


def bounds(y, k, u, v):
    t=y.bit_length()-4
    assert y==2**(t+3) and 0<k<t and 0<=u<=k and 0<=v<=t-k
    # t=floor(log_2(Y/8)); upper physical endpoint from the affine formula.
    dnum=(3*y+(2**t-1))*3**(u+v)
    dden=3*2**t
    d=(dnum+dden-1)//dden
    return t,d


def unit_parents(x):
    yield 2*x
    if x%9 in (2,8): yield (2*x-1)//3


def truncated_mins(c, depth):
    found={c}
    layer={c}
    val=[c]
    for _ in range(depth):
        layer={p for x in layer for p in unit_parents(x) if p not in found}
        found.update(layer)
        val.append(min(val[-1],min(layer, default=c)))
    return val


def check_small(y,k,u,v):
    t,d=bounds(y,k,u,v)
    assert d<y//2
    # Enumerate all unit n directly, use actual parity data and actual path.
    seeds={}
    for n in range(y//2+1,y+1):
        if n%3==0: continue
        x=n
        ones=0
        good=True
        first_time=None
        for i in range(1,t+1):
            ones+=x%2
            x=shortcut(x)
            if x<=d and first_time is None:first_time=i
            if i<=k:
                if 3**ones<2**i: good=False
                if i==k and ones!=u: good=False
        if good and ones==u+v:
            assert first_time is not None
            assert x<=d
            seeds[n]=first_time
    assert len(seeds)*k>=2*comb(k,u)*comb(t-k,v)
    # Compute every deterministic first-return segment from the low interval.
    # For these finite examples all return; a cap detects a bad example.
    bad=set()
    for low in range(1,d+1):
        x=shortcut(low)
        seg=[]
        while x>d:
            assert len(seg)<2000
            seg.append(x)
            x=shortcut(x)
        for i,x in enumerate(seg):
            if x in seeds:
                assert len(seg)-i==seeds[x]<=t
                bad.add(x)
    assert len(bad)<=d*t
    classes=defaultdict(list)
    for n,depth in seeds.items():
        if n not in bad:classes[depth].append(n)
    if not classes:
        return (len(seeds),len(bad),0,0,0)
    family=max(classes.values(),key=len)
    marked=set(family)
    # No other retained seed before the low hit, none on any later low orbit.
    for n in family:
        x=n
        for _ in range(seeds[n]):
            x=shortcut(x)
            assert x not in marked
    # For a subset check the exact bounded-depth plateau mechanism and
    # a finite inverse cut against every individual shortcut trajectory.
    checked=routes=0
    for c in nsmallest(100,family):
        L=5
        vals=truncated_mins(c,4*L)
        for j in range(4):
            m=vals[j*L]
            if m==vals[(j+1)*L]:break
        else:continue
        assert m>d and m%2==1
        p=m
        distance=0
        while p!=c:
            assert p>=m and distance<j*L
            p=shortcut(p)
            distance+=1
        p=m
        sigma=0
        while p>=m:
            assert sigma<j*L+t
            p=shortcut(p)
            sigma+=1
        assert 2**sigma>3**u
        # Every unit predecessor of m at depth <=L first lands at m.
        layer={m}
        for depth in range(1,L+1):
            layer={z for x in layer for z in unit_parents(x)}
            for n in layer:
                p=n
                for _ in range(depth):
                    assert p>=m
                    p=shortcut(p)
                assert p==m
                routes+=1
        checked+=1
    return len(seeds),len(bad),len(family),checked,routes


def ceil_threshold_odds(k):
    # Least integer u with 3**u >= 2**k, exact also when k=0.
    low, high=0,k
    threshold=2**k
    while low<high:
        mid=(low+high)//2
        if 3**mid>=threshold:high=mid
        else:low=mid+1
    return low


def check_scale(exp):
    # tau=22/25, p=1/log_2(3), q=1/4. Compute an exact finite guarantee.
    y=2**exp
    t=exp-3
    k=22*t//25
    u=ceil_threshold_odds(k)
    v=(t-k)//4
    _,d=bounds(y,k,u,v)
    seeds=(2*comb(k,u)*comb(t-k,v)+k-1)//k
    usable=(seeds-t*d+t-1)//t
    assert usable>0
    assert 2**k<=3**u<3*2**k
    return (t,k,u,v,d.bit_length(),seeds.bit_length(),usable.bit_length())


if __name__=='__main__':
    for params in [(2**11,3,2,0),(2**12,3,3,0),(2**14,5,4,0),
                   (2**15,7,5,0),(2**16,8,6,0),(2**17,9,6,1)]:
        result=check_small(*params)
        print(f'Y={params[0]} k,u,v={params[1:]} seeds/on-low-orbit/class/plateaus/tested-ancestor-routes={result}')
    for exp in (16384,32768,65536):
        result=check_scale(exp)
        print(f'log2(Y)={exp} t,k,u,v,D-bits,seed-lower-bits,class-lower-bits={result}')

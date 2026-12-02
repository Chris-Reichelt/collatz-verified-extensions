#!/usr/bin/env python3
"""Independent literal-lift reconstruction of the finite breadth potential."""
from hashlib import sha256

M = 3**8
units = [v for v in range(1, M) if v % 3]


def children(a):
    out = [2*a]
    if a % 3 == 2:
        odd = (2*a-1)//3
        if odd % 3:
            out.append(odd)
    return out


w = {v: 1 for v in units}
for _ in range(64):
    candidates = {v: [] for v in units}
    for a in range(1, 3*M):
        if a % 3:
            candidates[a % M].append(sum(w[y % M] for y in children(a)))
    w = {v: max(candidates[v]) for v in units}

vector = [w.get(v, 0) for v in range(M)]
digest = sha256(('\n'.join(map(str, vector))+'\n').encode()).hexdigest()
assert digest == '5b0c4ff996a83d23dc966196f92c3a5befdd8ce681f32f9289b5fe305ca14a1f'
slack = []
for a in range(1, 3*M):
    if a % 3:
        kids = children(a)
        assert all(y > 0 and y % 3 and ((3*y+1)//2 if y % 2 else y//2) == a for y in kids)
        slack.append(107*w[a % M]-80*sum(w[y % M] for y in kids))
assert (min(w.values()),max(w.values()),min(slack)) == (55206206,196992499,4790496)
assert 107**2500 < 2**1049*80**2500
assert 88124804*2500*10 > 10**8*1049*21
print('Independent literal-lift recurrence: PASS')
print('weight_vector_sha256='+digest)
print(f'unit_classes={len(w)} checked_lifts={len(slack)}')
print(f'min_weight={min(w.values())} max_weight={max(w.values())} min_slack={min(slack)}')
print('Exact clock coefficient >21/10: PASS')

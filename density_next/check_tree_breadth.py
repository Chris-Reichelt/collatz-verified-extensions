"""Exact positive-row certificate for the shortcut inverse-tree breadth."""
from hashlib import sha256

MOD = 3**8
NUM, DEN = 107, 80


def make_weight():
    # Inactive residues are marked by zero. Each step takes a maximum over
    # all three lifts, which bounds every actual unit starting value.
    weights = [int(r % 3 != 0) for r in range(MOD)]
    for _ in range(64):
        new = [0] * MOD
        for r in range(1, MOD):
            if r % 3 == 0:
                continue
            total = weights[(2*r) % MOD]
            if r % 9 in (2, 8):
                c0 = (2*r-1)//3
                total += max(weights[(c0 + 2*j*(MOD//3)) % MOD] for j in range(3))
            new[r] = total
        weights = new
    return weights


def main():
    w = make_weight()
    # Reconstruct the physical inverse children separately on all 3*MOD
    # lifts, including the possibility of an odd child divisible by 3.
    slacks = []
    for a in range(1, 3*MOD):
        if a % 3 == 0:
            continue
        children = [2*a]
        if (2*a-1) % 3 == 0:
            odd = (2*a-1)//3
            if odd % 3:
                children.append(odd)
        assert all(c > 0 and c % 3 and ((3*c+1)//2 if c%2 else c//2)==a
                   for c in children)
        slacks.append((NUM*w[a%MOD] - DEN*sum(w[c%MOD] for c in children), a))
    positives = [val for r,val in enumerate(w) if r%3]
    digest = sha256(('\n'.join(map(str,w))+'\n').encode()).hexdigest()
    assert len(positives)==4374 and len(slacks)==13122
    assert min(positives)==55206206 and max(positives)==196992499
    assert min(slacks)==(4790496,1294)
    assert digest=='5b0c4ff996a83d23dc966196f92c3a5befdd8ce681f32f9289b5fe305ca14a1f'
    assert 107**2500 < 2**1049 * 80**2500
    assert 88124804*2500*10 > 10**8*1049*21
    print(f'modulus={MOD} unit_classes={len(positives)} lifts={len(slacks)} iterations=64')
    print(f'weight_min={min(positives)} weight_max={max(positives)}')
    print(f'minimum_slack={min(slacks)[0]} at lift={min(slacks)[1]}')
    print('weight_vector_sha256='+digest)
    print('107^2500 < 2^1049 * 80^2500; (21/10)(1049/2500) < 0.88124804')


if __name__=='__main__':
    main()

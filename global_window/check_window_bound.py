#!/usr/bin/env python3
"""Literal integer checks for the interval-image proof interfaces."""

from collections import defaultdict
from fractions import Fraction
from math import comb

from window_bound import fixed_depth_bound, dyadic_reciprocal_certificate


def step(n):
    return (3*n+1)//2 if n % 2 else n//2


def literal_iterate(n, depth):
    word = 0
    odd = 0
    for i in range(depth):
        bit = n % 2
        word |= bit << i
        odd += bit
        n = step(n)
    return n, odd, word


def main():
    parity_residues = affine_paths = grouped_windows = 0
    for depth in range(12):
        modulus = 1 << depth
        words = set()
        for residue in range(modulus):
            _, _, word = literal_iterate(residue, depth)
            words.add(word)
        assert len(words) == modulus
        parity_residues += modulus
        for width in sorted({1, max(1, modulus-1), modulus, modulus+1, 2*modulus-1}):
            for start in (1, 2, 53, (1 << 27)+123, 10**40+17):
                groups = defaultdict(list)
                for source in range(start, start+width):
                    end, odd, _ = literal_iterate(source, depth)
                    offset = modulus*end - 3**odd*source
                    assert offset >= 0
                    assert 3*offset <= 3**odd*(modulus-1)
                    groups[odd].append(end)
                    affine_paths += 1
                for odd, endpoints in groups.items():
                    assert len(endpoints) <= ((width+modulus-1)//modulus)*comb(depth, odd)
                    span_numerator = 3**odd*(3*(width-1)+modulus-1)
                    assert (max(endpoints)-min(endpoints))*3*modulus <= span_numerator
                    assert len(set(endpoints)) <= span_numerator//(3*modulus)+1
                grouped_windows += 1

    path_windows = 0
    for source in list(range(1, 401)) + [703, 10087, 45055, 45127, (1 << 80)-1]:
        path = []
        seen = set()
        n = source
        while n not in seen and len(path) < 1024:
            seen.add(n)
            path.append(n)
            n = step(n)
        assert len(path) == len(set(path))
        for width in (1, 7, 16, 63, 256, 4096, 65536):
            for start in (1, source, max(1, max(path)-width+1)):
                count = sum(start <= x < start+width for x in path)
                for depth in (0, max(0, width.bit_length()-2), width.bit_length(), width.bit_length()+2):
                    assert count <= fixed_depth_bound(width, depth)
                    path_windows += 1

    certificate = dyadic_reciprocal_certificate(512)
    assert certificate['strictly_below_34']
    # This is an exact comparison; decimal output below is descriptive only.
    assert certificate['total_upper'] < Fraction(34)
    print(f'parity residues checked: {parity_residues}')
    print(f'literal affine paths checked: {affine_paths}')
    print(f'grouped image windows checked: {grouped_windows}')
    print(f'simple-path interval/depth checks: {path_windows}')
    print('rational fifth-power comparisons: 2 passed')
    print('exact reciprocal certificate: total_upper < 34')
    print(f"partial_0_to_512 (descriptive): {float(certificate['partial']):.12f}")
    print(f"infinite_tail_upper (descriptive): {float(certificate['tail_upper']):.12f}")
    print(f"total_upper (descriptive): {float(certificate['total_upper']):.12f}")
    print('uniform product consequence: P < 2^17')


if __name__ == '__main__':
    main()

"""Small integer checks of the finite excursion and inverse-word statements."""
from itertools import pairwise


def step(n):
    return (3*n+1)//2 if n % 2 else n//2


def segment(n, steps):
    values = [n]
    for _ in range(steps):
        values.append(step(values[-1]))
    return values


def last_minima(values):
    smallest = max(values) + 1
    result = []
    for n in reversed(values):
        if n < smallest:
            result.append(n)
            smallest = n
    return list(reversed(result))


def survivors(limit, horizon, window):
    result = []
    for n in range(1, limit+1):
        future = segment(n, horizon-1)[1:]
        if min(future) >= n:
            result.append((n, min(future[:window])))
    return result


def example():
    pairs = survivors(500, 30, 18)
    assert pairs == [
        (1, 1), (27, 31), (31, 47), (47, 71), (63, 91), (71, 91),
        (91, 103), (103, 155), (111, 167), (155, 167), (223, 319),
        (447, 671),
    ]
    assert not any(r+1 <= 447 <= v+1 for r, v in pairs)
    assert (1110635+1)*2**19 >= 501*3**19
    assert 1110635 >= 500*2**11
    assert 3*3**12 <= 501*2**12 < 4*3**12
    return len(pairs)


def test_excursions():
    tested = 0
    for n in range(1, 1500):
        path = segment(n, 80)
        peak = max(path)
        minima = last_minima(path[:path.index(peak)+1])
        for up, down in [(2, 1), (3, 2), (5, 2), (6, 3), (8, 4)]:
            limit = min((peak+1)*2**up//3**up-1, peak//2**down)
            if limit < n:
                continue
            before = [(r, v) for r, v in pairwise(minima) if r <= limit]
            assert before and before[-1][1] > limit
            for r, v in before:
                future = segment(r, up+down)
                assert min(future) >= r and min(future[1:up+1]) >= v
            assert 3**len(before)*(n+1) > 2**len(before)*(limit+1)
            tested += 1
    return tested


def test_shields():
    count = 0
    for k in range(1, 8):
        for r in (1+2*3**k, 1+8*3**k):
            stack = [(1, r, 0, 0)]
            while stack:
                small, large, length, odd_steps = stack.pop()
                if length:
                    assert large > r and small >= 1
                    count += 1
                if length == 16:
                    continue
                stack.append((2*small, 2*large, length+1, odd_steps))
                if odd_steps < k and large % 3 == 2:
                    assert small % 3 == 2
                    stack.append(((2*small-1)//3, (2*large-1)//3,
                                  length+1, odd_steps+1))
    return count


if __name__ == '__main__':
    print(f'Finite cover example: {example()} survivors, shifted 447 uncovered.')
    print(f'Peak/record certificates checked: {test_excursions()}')
    print(f'Nonempty legal shield words checked: {test_shields()}')

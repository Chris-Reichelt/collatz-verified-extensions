"""Compare both counters to exhaustive forward starts and exact prefix arithmetic."""
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent


def count_with(command):
    r = subprocess.run(command, text=True, capture_output=True)
    if r.returncode not in (0, 1):
        raise RuntimeError(f"counter failed: {command}")
    return int(re.search(r"done hits=(\d+)", r.stdout)[1])


def forward(B, M):
    hits = 0
    for x in range(1, 2**B, 2):
        runs = 0
        prev = -1
        for _ in range(M):
            bit = x & 1
            runs += bit != prev
            if runs > 3:
                break
            prev = bit
            x = (3*x+1)//2 if bit else x//2
        else:
            hits += 1
    return hits


def direct(B, M):
    # If odd bits occur at positions i_j, x is congruent to
    # -sum_j 2**i_j * 3**(-j) modulo 2**M (j starts at 1).
    mod = 2**M
    mask = mod-1
    terms = [0] + [pow(3, -j, mod)*2**(j-1) for j in range(1, M+1)]
    partial = [0]
    for t in terms[1:]:
        partial.append((partial[-1]-t) & mask)
    hits = (partial[M] < 2**B)
    for k in range(1, M):
        hits += (partial[k] < 2**B)
        for s in range(1, M-k):
            x = (partial[k]+2**s*(partial[M-s]-partial[k])) & mask
            hits += (x < 2**B)
    return hits


def check():
    sizes = (1,3,8,20,32,50,64,65,90,127,159,200,354,925)
    widths = (1,2,3,6,7,11,14,16,17,18,21,30,46,47,52,58)
    checked = forward_cases = inverse_cases = positive_cases = 0
    for B in sizes:
        for W in widths:
            M = B+W
            upstream = count_with([HERE.parent/'fixed_row', '2', str(B), str(M), '1'])
            sampled = count_with([HERE/'sampled_r2', str(B), str(M), '1'])
            if upstream != sampled:
                raise ValueError((B,M,upstream,sampled))
            if B <= 8:
                if forward(B,M) != sampled:
                    raise ValueError(f"forward mismatch at {(B,M)}")
                forward_cases += 1
            if B <= 200:
                if direct(B,M) != sampled:
                    raise ValueError(f"inverse sum mismatch at {(B,M)}")
                inverse_cases += 1
            checked += 1
            positive_cases += sampled > 0
    print(f"PASS {checked} comparisons with published scanner, {positive_cases} nonzero")
    print(f"PASS {forward_cases} exhaustive forward-start counts")
    print(f"PASS {inverse_cases} exact independent bitwise-inverse counts")


if __name__ == "__main__":
    check()

#!/usr/bin/env python3
"""Independent integer audit of the m<=130 consequence of the B=81 ladder.

External mathematical inputs: the usual cycle product/growth inequalities,
Bařina's verification below 2**71, and Laurent (2008), Corollary 2.
The twenty zero-hit prefix ceilings are computational premises, regenerated
by cycle_driver.c. This script checks their recorded outputs if --logs is
supplied. No floating-point result is used in an exclusion decision.
"""
import argparse
import functools
import hashlib
import json
from pathlib import Path
import re
import subprocess

COMMIT = "805ba3ef5342cab52f725ab7944cf4a8d321fac4"
SCALE = 2**1024
ROUND_SCALE = 2**76


def require(condition, message):
    if not condition:
        raise ArithmeticError(message)


def ceil_div(x, y):
    require(y > 0, "nonpositive divisor")
    return -(-x // y)


def log_interval(q):
    """Integer enclosure for SCALE*log((q+1)/(q-1))."""
    terms = 530
    qpower = q
    lower = 0
    for j in range(terms):
        lower += (2*SCALE) // ((2*j+1)*qpower)
        qpower *= q*q
    # Positive omitted tail is < 1/SCALE; each floor loses < 1/SCALE.
    require(2*SCALE*q*q < (2*terms+1)*qpower*(q*q-1), "tail too large")
    return lower, lower+terms+1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--logs", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    commit = subprocess.check_output(
        ["git", "-C", str(args.repo), "rev-parse", "HEAD"], text=True).strip()
    require(commit == COMMIT, "repository commit differs from reviewed snapshot")
    source_path = args.repo / "src" / "audit_m130_arb.c"
    source = source_path.read_text()
    table = re.search(r"static const Step lad81\[\] = \{(.*?)\};", source, re.S)
    require(table is not None, "B=81 table missing")
    ladder = [tuple(map(int, row)) for row in
              re.findall(r"\{(\d+), (\d+), (\d+), (\d+)\}", table.group(1))]
    require(len(ladder) == 20 and ladder[0][1] == 81, "unexpected ladder")
    for first, second in zip(ladder, ladder[1:]):
        require(first[3] == second[1], "ladder discontinuity")

    recorded = []
    if args.logs:
        for index, (r, B, M, Bnext) in enumerate(ladder, 1):
            path = args.logs / ("row_%d.log" % index)
            content = path.read_text()
            expected = f"start row={index} r={r} B={B} M={M} Bnext={Bnext} "
            require(expected in content, f"row {index}: mismatched parameters")
            require(re.search(rf"done row={index} hits=0\s", content) is not None,
                    f"row {index}: zero-hit completion missing")
            recorded.append({"row": index, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})

    l2, h2 = log_interval(3)
    l3, h3 = log_interval(2)
    require(h3*5 < l2*8, "need log2(3)<8/5")
    require(h2 < SCALE < l3 and h3*5 < 6*SCALE, "elementary log bounds failed")

    # Continued fractions of delta=log(3)/log(2), using rational enclosures.
    a, b, c, d = l3, h2, h3, l2
    p0, p1, q0, q1 = 0, 1, 1, 0
    rows = []
    for index in range(220):
        digit = a // b
        require(c // d == digit, "continued-fraction floor not unique")
        p0, p1 = p1, digit*p1+p0
        q0, q1 = q1, digit*q1+q0
        lower = p1*l2-q1*h3
        upper = p1*h2-q1*l3
        require(lower > 0 or upper < 0, "linear-form interval contains zero")
        rows.append((q1, min(abs(lower), abs(upper))))
        a, b, c, d = d, c-digit*d, b, a-digit*b

    F = ROUND_SCALE
    delta_hi = ceil_div(h3*F, l2)
    eps_hi = ceil_div(SCALE*F, 2**71*l2)
    require(eps_hi < F, "need epsilon<1")
    require(delta_hi+eps_hi < 2*F, "need (K+L)/K<2 in the Laurent tail")

    @functools.lru_cache(None)
    def classical(bits, length):
        v = bits*F
        total = 0
        for _ in range(length):
            total += v
            v = ceil_div(v*delta_hi, F)-F+eps_hi
        return ceil_div(total, F)

    for r, B, M, Bnext in ladder:
        require(B*F+(delta_hi-F)*(M-r)-r*F+r*eps_hi < Bnext*F,
                "prefix growth inequality failed")

    @functools.lru_cache(None)
    def bound(bits, length):
        best = classical(bits, length)
        start = next((i for i, row in enumerate(ladder) if row[1] >= bits), len(ladder))
        if start == len(ladder):
            return best
        end = ladder[start][1]
        left, mass = length, 0
        for r, _, M, new in ladder[start:]:
            if r > left:
                break
            mass += M-r
            left -= r
            end = new
        return min(best, mass+classical(end, left))

    caps = [75, 81, 83, 89]
    dps = []
    for B in caps:
        u = [bound(B, length) for length in range(131)]
        dp = [[0]*131 for _ in range(131)]
        dp[1] = u
        for s in range(2, 131):
            for m in range(s, 131):
                dp[s][m] = max(dp[s-1][m-c]+u[c] for c in range(1, m-s+2))
        dps.append(dp)

    worst = (0, 0, 0, 1)
    checked = filtered = 0
    for m in range(1, 131):
        for index, (q, lam_lower) in enumerate(rows[:-1]):
            if lam_lower*2**71 >= m*SCALE:
                filtered += 1
                continue
            # v_min < log2(1+m/lambda); replace by an integer ceiling.
            integer_argument = ceil_div(lam_lower+m*SCALE, lam_lower)
            bits = (integer_argument-1).bit_length()
            ub = bound(bits, m)
            for B, dp in zip(caps, dps):
                numerator = lam_lower*2**B-m*SCALE
                denominator = SCALE*(2**(B-71)-1)
                s = numerator // denominator+1
                if 1 <= s <= m:
                    ub = min(ub, dp[s][m])
            require(ub < q, f"unexcluded interval m={m}, index={index}")
            checked += 1
            if ub*worst[3] > worst[2]*q:
                worst = (m, index, ub, q)

    # Laurent gives u(K)<41*(ln(3K)+0.46)^2+10. For K>=2**t,
    # u(K)/K decreases, and at 2**t it is <(41*(t+4)^2+10)/2**t.
    # The classical sum is <2**130*u(K), since delta<2 and eps<1.
    qlast = rows[-1][0]
    t = qlast.bit_length()-1
    tail_numerator = 2**130*(41*(t+4)**2+10)
    require(t >= 360 and tail_numerator < 2**t, "Laurent-tail bound failed")
    report = {
        "status": "PASS: conditional cycle exclusion through m=130",
        "upstream_commit": commit,
        "upstream_auditor_sha256": hashlib.sha256(source_path.read_bytes()).hexdigest(),
        "prefix_ladder": "B=81 only, 20 rows",
        "recorded_prefix_completions": recorded,
        "finite_intervals": checked+filtered,
        "threshold_filtered": filtered,
        "chain_checked": checked,
        "tightest": {"m": worst[0], "convergent_index": worst[1],
                     "K_upper": worst[2], "q_lower": worst[3]},
        "last_convergent_denominator": qlast,
        "tail_power_of_two": t,
        "tail_ratio_upper": {"numerator": tail_numerator, "denominator": 2**t},
        "external_inputs": ["Barina convergence below 2^71", "Laurent 2008 Corollary 2",
                            "cycle product/growth inequalities", "correctness of prefix enumeration"],
        "formal_lean_verification": False,
    }
    result = json.dumps(report, indent=2)+"\n"
    if args.output:
        args.output.write_text(result)
    print(result, end="")


if __name__ == "__main__":
    main()

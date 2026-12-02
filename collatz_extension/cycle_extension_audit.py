#!/usr/bin/env python3
"""Integer audit of cycle exclusions from the B=81 prefix rows.
Use --extension for completed runs and --assume-width for explicit what-ifs.
See padic_endpoint.txt for the additional theorem invoked by --padic.
All comparisons governing exclusion are integer comparisons.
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
    parser.add_argument("--logs", type=Path, required=True)
    parser.add_argument("--max-m", type=int, default=131)
    parser.add_argument("--extension", type=Path, help="completed extension log, repeat in ladder order", action="append", default=[])
    parser.add_argument("--assume-width", type=int, help="exploratory hypothetical row, never a certificate", action="append", default=[])
    parser.add_argument("--padic", action="store_true", help="use the optional terminal 3-adic inequality")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    commit = subprocess.check_output(
        ["git", "-C", str(args.repo), "rev-parse", "HEAD"], text=True).strip()
    require(commit == COMMIT, "repository commit differs from reviewed snapshot")
    source_path = args.repo / "src" / "audit_m130_arb.c"
    auditor_hash = hashlib.sha256(source_path.read_bytes()).hexdigest()
    require(auditor_hash == "e422514e7de2de14d01ce94207d91abc0a0b4bff0b1a10eca061a8c042133081", "altered upstream auditor")
    scanner_path = args.repo / "src" / "terras_super_ladder.c"
    scanner_hash = hashlib.sha256(scanner_path.read_bytes()).hexdigest()
    require(scanner_hash == "ca09faf39d455aa841ddaf590c8f986d7a0d72a40f37c397e64e378b3e94937f", "altered upstream scanner")
    source = source_path.read_text()
    table = re.search(r"static const Step lad81\[\] = \{(.*?)\};", source, re.S)
    require(table is not None, "B=81 table missing")
    ladder = [tuple(map(int, row)) for row in
              re.findall(r"\{(\d+), (\d+), (\d+), (\d+)\}", table.group(1))]
    require(len(ladder) == 20 and ladder[0][1] == 81, "unexpected ladder")
    for first, second in zip(ladder, ladder[1:]):
        require(first[3] == second[1], "ladder discontinuity")

    recorded = []
    for index, (r, B, M, Bnext) in enumerate(ladder, 1):
        path = args.logs / f"row_{index}.log"
        pattern = (rf"start row={index} r={r} B={B} M={M} Bnext={Bnext} threads=[1-4]\n"
                   rf"done row={index} hits=0 elapsed_s=\d+\.\d+ maxrss_kib=\d+\n")
        require(re.fullmatch(pattern, path.read_text()) is not None,
                f"row {index}: parameters or zero-hit completion missing")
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

    max_m = args.max_m
    require(1 <= max_m <= 256, "max-m out of range")
    extension_rows = []
    def add_extension(B, M, checked):
        require(B == ladder[-1][3] and 1 <= M-B <= 58, "invalid extension")
        r = 2
        Bnext = (B*F+(delta_hi-F)*(M-r)-r*F+r*eps_hi)//F+1
        ladder.append((r,B,M,Bnext))
        extension_rows.append({"r":r,"B":B,"M":M,"Bnext":Bnext,"checked":checked})
    for path in args.extension:
        content = path.read_text()
        measured = r"elapsed_s=\d+\.\d+ maxrss_kib=\d+\n"
        upstream = re.fullmatch(r"start r=2 B=(\d+) M=(\d+) threads=[1-4]\ndone hits=0 "+measured, content)
        sampled = re.fullmatch(r"sampled start B=(\d+) M=(\d+) threads=[1-4]\nsampled done hits=0 "+measured, content)
        match = upstream or sampled
        require(match is not None, "missing zero completion or malformed extension log")
        add_extension(int(match[1]), int(match[2]), True)
        extension_rows[-1]["counter"] = "upstream" if upstream else "sampled_r2"
        extension_rows[-1]["log_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    for width in args.assume_width:
        B = ladder[-1][3]
        add_extension(B, B+width, False)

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
        u = [bound(B, length) for length in range(max_m+1)]
        dp = [[0]*(max_m+1) for _ in range(max_m+1)]
        dp[1] = u
        for s in range(2, max_m+1):
            for m in range(s, max_m+1):
                dp[s][m] = max(dp[s-1][m-c]+u[c] for c in range(1, m-s+2))
        dps.append(dp)

    worst = (0, 0, 0, 1)
    checked = filtered = 0
    for m in range(1, max_m+1):
        for index, (q, lam_lower) in enumerate(rows[:-1]):
            if lam_lower*2**71 >= m*SCALE:
                filtered += 1
                continue
            # v_min < log2(1+m/lambda); replace by an integer ceiling.
            integer_argument = ceil_div(lam_lower+m*SCALE, lam_lower)
            bits = (integer_argument-1).bit_length()
            ub = bound(bits, m)
            if args.padic:
                # Terminal run before the small minimum. See padic_endpoint.txt.
                E = max(12, rows[index+1][0].bit_length()+2)
                terminal = 148*bits*E**2
                ub = min(ub, bound(bits, m-1)+terminal)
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
    # The classical sum is <2**max_m*u(K), since delta<2 and eps<1.
    require(max_m.bit_length() <= 9, "tail additive constant insufficient")
    qlast = rows[-1][0]
    t = qlast.bit_length()-1
    tail_numerator = 2**max_m*(41*(t+4)**2+10)
    require(t >= 360 and tail_numerator < 2**t, "Laurent-tail bound failed")
    report = {
        "status": (f"EXPLORATORY ONLY through m={max_m}" if args.assume_width else f"PASS: conditional cycle exclusion through m={max_m}"),
        "upstream_commit": commit,
        "upstream_auditor_sha256": auditor_hash,
        "upstream_scanner_sha256": scanner_hash,
        "prefix_ladder": f"B=81 only, {len(ladder)} rows",
        "extension_rows": extension_rows,
        "terminal_3adic_bound": args.padic,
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
                            "cycle product/growth inequalities", "correctness of prefix enumeration"]
                           + (["Bennett, Bugeaud and Mignotte 2012, Theorem 6"] if args.padic else []),
        "formal_lean_verification": False,
    }
    result = json.dumps(report, indent=2)+"\n"
    if args.output:
        args.output.write_text(result)
    print(result, end="")


if __name__ == "__main__":
    main()

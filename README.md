# Collatz cycles and ancestor counts

For the shortcut Collatz map, any nontrivial positive cycle must have **at least 134 local minima**, subject to the published convergence threshold and logarithmic-form bounds used in the computation. A separate Lean theorem proves that **at least one seventh of the positive unit ancestors up to any cutoff lie in its upper half**. The cycle result is a computer-assisted exclusion. The shell inequality has a machine-checked proof for all natural-number targets and cutoffs.

The map is `T(n) = n/2` for even inputs and `T(n) = (3n+1)/2` for odd inputs. A unit is a positive integer coprime to 3. An ancestor of a target is a starting integer that visits the target along a forward orbit, with time zero allowed. These results do not settle the full convergence conjecture. The numerical comparison here is with Brian Daley’s pinned repository and carries no claim of literature priority.

[Detailed research report](REPORT.txt)

## Results and evidence

| Result | Scope and evidence |
| --- | --- |
| Cycle exclusion through 132 minima | The 20 reproduced prefix searches starting at the 81-bit cutoff and two extra zero-hit rows give an exclusion through 132 by the forward and multiple-minimum argument. [Integer audit](collatz_extension/verified_132.json) |
| Cycle exclusion through 133 minima | A 3-adic bound on the odd run leading back to a small minimum closes the remaining interval at 133. The audit covers 29,127 finite cases plus the infinite tail. [Proof](collatz_extension/padic_endpoint.txt) · [Numerical result](collatz_extension/verified_padic_133.json) · [Independent endpoint audit](collatz_extension/cycle_cross_audit.txt) |
| Faster exact prefix search | The independent scanner examines a 16-bit sample every 32 positions for the two new 52-bit-wide searches. A full-width comparison and exact integer check resolve candidates. On row 21, the upstream scanner took 145.57 seconds and the independent scanner took 23.69 seconds at four threads. On row 22, both returned zero in 343.61 and 57.75 seconds respectively. Timings describe these runs. [Completeness argument](collatz_extension/dev/sampled_method.txt) · [Positive-window tests](collatz_extension/dev/check_sampled_window.log) |
| Unit ancestors in dyadic intervals | If νₐ(X) counts distinct unit ancestors up to X, then νₐ(X) ≤ 7[νₐ(X) − νₐ(⌊X/2⌋)]. The theorem includes periodic roots and empty counts and uses no cycle-search or density data. [Lean source](collatz_extension/lean/UnitAncestorShell.lean) · [Verification log](collatz_extension/lean/verify.log) · [Semantic audit](collatz_extension/semantic_audit.txt) |
| Ceiling for the finite residue criterion | At every level k ≥ 2 the specified Bellman criterion requires $\alpha\le 1-\log_2(1+1/(4\cdot2^k-2))$. At level 15, integer witnesses bracket its supremum strictly between 0.881248 and 0.881249. The ceiling concerns the criterion’s attainable exponent. [Proof, §4](collatz_extension/substantialresultproof.txt) · [Level-15 witness check](collatz_followup/density_bracket.log) |
| Ancestors in shrinking intervals | For every positive unit a and sufficiently large z = X/a, the interval $(X-X/(\ln z)^{1/5},X]$ contains at least $c z^{0.881248}$ pairwise incomparable unit ancestors. Each reaches a in at most C·ln(2X) steps with every later value through that visit at most X/2. The constants and onset in this asymptotic statement are uniform in a. [Derivation and hypotheses, §§1–3](collatz_extension/substantialresultproof.txt) · [Independent review](collatz_extension/density_independent_audit.txt) |

The 22-row audit depends on the correctness of the prefix enumeration, the cycle-product inequalities, Bařina’s verification below 2⁷¹ and Laurent’s bound on two logarithms. The 133-minimum conclusion additionally uses Theorem 6 of Bennett, Bugeaud and Mignotte. The tightest interval at 133 would require the number K of odd steps to satisfy

```text
K ≤ 194296108440622271830 < 205632218873398596256 ≤ K.
```

Both scanners independently returned zero for each additional row. The stored 133-minimum report uses the upstream log on row 21 and the sampled log on row 22. [Upstream row 22](collatz_extension/row_22_upstream.log) · [Sampled row 22](collatz_extension/dev/check_row22.log)

The first-stage sources and logs are in `collatz_followup/`. The additional rows, scanner, proof notes and Lean development are in `collatz_extension/`. The first-stage README describes its original 130-minimum result. [Baseline reproduction](collatz_followup/README.txt) · [Extension reproduction and result hierarchy](collatz_extension/extension_reproduction.txt)

## Reproduce the cycle audit

Run these commands from the release root with Git and Python 3. The auditor checks the upstream commit, source hashes, parameters and zero-hit completions before testing its integer inequalities.

```bash
git clone https://github.com/brian-egra/collatz-m130-k23-records.git collatz-m130-k23-records
git -C collatz-m130-k23-records checkout --detach 805ba3ef5342cab52f725ab7944cf4a8d321fac4

python3 collatz_extension/cycle_extension_audit.py \
  --repo collatz-m130-k23-records --logs collatz_followup \
  --extension collatz_extension/row_21.log \
  --extension collatz_extension/dev/check_row22.log --max-m 132

python3 collatz_extension/cycle_extension_audit.py \
  --repo collatz-m130-k23-records --logs collatz_followup \
  --extension collatz_extension/row_21.log \
  --extension collatz_extension/dev/check_row22.log --max-m 133 --padic
```

To rerun the prefix searches, install GCC with OpenMP and the GMP development headers and libraries. The independent scanner requires 64-bit GMP limbs. Keep generated logs in a separate directory to preserve the recorded runs.

```bash
mkdir -p repeat
gcc -O3 -march=native -fopenmp collatz_followup/cycle_driver.c -lgmp -lm -o collatz_followup/cycle_driver
gcc -O3 -march=native -fopenmp collatz_extension/fixed_row.c -lgmp -lm -o collatz_extension/fixed_row
gcc -O3 -march=native -fopenmp collatz_extension/dev/sampled_r2.c -lgmp -o collatz_extension/dev/sampled_r2

python3 collatz_extension/dev/check_sampled.py
python3 collatz_extension/dev/check_sampled_window.py
python3 collatz_followup/run_prefix_checks.py --driver collatz_followup/cycle_driver --output repeat/baseline

collatz_extension/fixed_row 2 1133058 1133110 4 > repeat/upstream21.log
collatz_extension/fixed_row 2 1795882 1795934 4 > repeat/upstream22.log
collatz_extension/dev/sampled_r2 1133058 1133110 4 > repeat/sampled21.log
collatz_extension/dev/sampled_r2 1795882 1795934 4 > repeat/sampled22.log

python3 collatz_extension/cycle_extension_audit.py \
  --repo collatz-m130-k23-records --logs repeat/baseline \
  --extension repeat/upstream21.log --extension repeat/sampled22.log --max-m 133 --padic
```

## Verify the shell theorem and density estimates

Put the official Linux Lean 4.35.0 distribution on `PATH`. The shell proof imports only `Init`. The script checks it with Lean, replays the module with `leanchecker`, then exports the theorems and runs `con-ron --verified`. [Lean verification notes](collatz_extension/lean/README.txt)

```bash
bash collatz_extension/lean/verify.sh
```

The base level-15 witness check and the narrow-window examples run with the Python standard library. Reconstructing the two bracketing vectors also requires NumPy. Their final inequalities are checked with integer arithmetic. [Density certificate and constants](collatz_followup/density_proof.txt)

```bash
python3 collatz_followup/density_certificate.py check collatz_followup/k15-881146.u32.gz
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 collatz_followup/density_bracket.py collatz_followup/k15-881146.u32.gz
python3 collatz_extension/check_narrow_ancestors.py
```

## Provenance

Brian Daley’s repository supplies the original 130-minimum exclusion, the prefix algorithm and tables, and the starting point for the finite-level comparisons. This release uses its B = 81 ladder. The checkout is an external build input. Its original MIT notice credits Brian Daley and is reproduced in full. [Pinned upstream source](https://github.com/brian-egra/collatz-m130-k23-records/tree/805ba3ef5342cab52f725ab7944cf4a8d321fac4) · [Upstream MIT notice](LICENSE.upstream)

The cycle computation takes the convergence threshold from Bařina’s 2025 verification. Laurent’s Corollary 2 handles the infinite tail. Bennett, Bugeaud and Mignotte’s Theorem 6 supplies the odd-run endpoint estimate. [Bařina](https://doi.org/10.1007/s11227-025-07337-0) · [Laurent](https://doi.org/10.4064/aa133-4-3) · [Bennett, Bugeaud and Mignotte](https://doi.org/10.1017/S0305004112000345)

The finite-level method draws on the difference inequalities of Krasikov and Lagarias. The shrinking-window derivation additionally uses Wu and Wang’s theorem on logarithmic linear forms. Its proof note discusses earlier work on dyadic inverse-tree cuts. [Krasikov and Lagarias](https://arxiv.org/abs/math/0205002) · [Wu and Wang](https://doi.org/10.1016/j.jnt.2014.03.007) · [Earlier dyadic-cut result](https://rstation.ai/problems/collatz/papers/220)

## Development and review

This contribution was developed with OpenAI Codex assistance for the derivations, implementation, computational checks, Lean proofs, and documentation. The described independent checks are separate implementations and verification runs. The mathematical arguments outside Lean have not undergone external human peer review.

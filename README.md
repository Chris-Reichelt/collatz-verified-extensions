# Collatz cycles and ancestor counts

Any nontrivial positive cycle of the shortcut Collatz map must have **at least 138 local minima**, under the published convergence threshold and logarithmic-form inputs used in the exclusion. Exact compression of terminal sequences and seven exhaustive searches exclude the 137-minimum case. A separate certificate applies to arbitrary cycle lengths under explicit local and logarithmic-gap hypotheses. [Current global checkpoint](SCALE_PROOF_CHECKPOINT.txt) · [Current verification](SCALE_VERIFICATION.json) · [Cycle and first-exit checkpoint](GLOBAL_PROOF_CHECKPOINT.txt) · [Earlier checkpoint through 136](CONTINUATION_CHECKPOINT.txt)

The map is `T(n) = n/2` for even inputs and `T(n) = (3n+1)/2` for odd inputs. A unit is a positive integer coprime to 3. An ancestor reaches its target after zero or more steps. General convergence of positive integers remains open. The numerical comparison uses Brian Daley’s pinned baseline. [Earlier report through 133 local minima](REPORT.txt)

The global investigation now has a finite first-exit test: count exits above `Y` whose path gain is at least `H^(2/3)`. **Infinitely many empty scales would exclude unbounded orbits.** Every individual test terminates, and Lean verifies that only starts with `u^3 <= H` can qualify. A self-contained inverse-word argument bounds the correction product on every nonrepeating path. The required infinite sequence of empty scales is unproved; finite examples do not establish it. [Elementary criterion and exact tool](global_root/README.md) · [Uniform correction bound](global_audit/reciprocal_gain.txt) · [Gain transport and remaining gap](global_theory/gain_transport.txt)

The latest finite test compares an actual `k`-step route with every positive unit route of at most `2k` steps ending at the same point. Its least surviving start `A(k)` is nondecreasing, and **`A(k)` tends to infinity exactly when all positive orbits are bounded**. Lean proves nesting of the finite tests and the bounded-source rule for finding a better route. The required growth of `A(k)` remains unproved. The new count bound saves an additional logarithmic factor, and exact branch lifetimes describe how first exits merge across scales. [Calibration and its limits](global_review/README.md) · [Lean scope](global_formal/README.md) · [Scale counts](global_scale/README.md)

If a positive orbit is unbounded, then at every sufficiently large cutoff X, at least $(0.08-o(1))\ln X$ distinct attained orbit minima exceed $(\ln X)^{1.05}$. Each such minimum is attained by at least $X^{0.85}$ unit starts in $(X/2,X]$. The starts can be selected so that no one reaches another. This implication uses the verified inverse-tree bound and elementary parity counting. [High-minimum theorem, §5](collatz_research_density/high_floor_branches.txt) · [Independent audit](collatz_research_lean/high_floor_independent_audit.txt)

## Results and evidence

| Result | Scope and evidence |
| --- | --- |
| A monotone finite calibration test | The least surviving source escapes to infinity iff all positive orbits are bounded. Explicit congruences give finite models at every depth. The finite least-source table reaches depth 128; no asymptotic escape bound is proved. [Theorems and exact checks](global_review/calibrated_prefixes.txt) · [Independent review](global_scale/calibration_independent_review.txt) |
| Formal nesting and bounded challenger sources | Lean checks that later calibration implies earlier calibration, every nonempty tested prefix has gain greater than one, and every beating route starts below the exact endpoint-to-gain ratio. The export has 2,596 declarations. [Lean source](global_formal/Calibration.lean) · [Verification](global_formal/verify.log) |
| A stronger physical count and branch lifetimes | `D(Y) = O(Y^(h/3)/(log Y)^(3/2))`, where `h=H2(log_3 2)`, improves the preceding logarithmic factor. Fixed-source exits only merge or terminate; their exact lifetimes give upper and lower counts for `D(Y)`. These bounds permit an exceptional branch at every scale. [Proof](global_scale/first_exit_scale_counts.txt) · [Finite checks](global_scale/check_first_exit_scale_counts.log) |
| Exact interval bounds and an explicit product constant | A finite parity/image bound works in every translated interval along a simple positive path. It gives reciprocal-tail exponent `0.0346155583...` in place of the preceding proof's `0.012899...`, and an exact rational certificate for the loose constant `P < 2^17`. This is not a best-known-bound claim. [Proof and certificate](global_window/window_bound.txt) · [Exact checks](global_window/check_window_bound.log) |
| A critical first-exit operator | A computable pruning of cubic exits preserves every infinite tail and the longest tower at each endpoint. The critical forward shift tends strongly to zero iff every positive orbit is bounded; its spectral radius is below one iff peaks have a uniform polynomial bound. Higher weights give compact, quasinilpotent shifts unconditionally, so that contraction cannot prove boundedness. [Proof and scope](global_stopped/README.md) · [Exact checks](global_stopped/check_cube_exit_shift.log) |
| Cycle exclusion through 137 minima | Seven residual branches reject 3,394,956,229 direct candidates. Any number of consecutive terminal runs can be compressed into one affine equation and congruence. [Proof](cycle_global/cycle137_proof.txt) · [Exact result](cycle_global/verified_137.json) · [Independent audit](global_audit/cycle137_independent_audit.txt) |
| A restriction for arbitrary cycle lengths | An exhaustive certificate forces positive reciprocal mass in the remaining minima for every cycle length `m >= 13` when its logarithmic gap and first twelve minima satisfy explicit bounds. It uses no external convergence threshold. [Theorem and complete hypotheses](cycle_global/cluster_lemma.txt) |
| Finite first-exit gain certificates | A path with gain at least `H^(2/3)` starts at `u <= H^(1/3)`. The source bound is formalized in Lean. An exact finite search and an independent all-source oracle agree in 678 cases, including 79 nonempty cases. [Proof and finite results](global_root/elementary_record_gain.txt) · [Lean source](global_audit/GainLocalization.lean) · [Independent audit](global_audit/root_first_exit_audit.txt) |
| Uniform correction product on simple paths | Finite periodic inverse-gain moments imply a power-saving reciprocal tail and a uniform bound on the product of the additive corrections. Reciprocal summability is attributed to prior work; the note gives the argument used in this project. [Proof](global_audit/reciprocal_gain.txt) |
| Earlier physical count and full-operator obstruction | The earlier count `D(Y) = O(Y^(h/3)/sqrt(log Y))` is strengthened above. A full squared-gain operator has spectral radius greater than one in every counting norm whose weight is comparable to a fixed power of the integer. [Proofs and precise scope](global_theory/discrete_gain_operator.txt) |
| A coupled forward and backward limitation | Long odd climbs can resist every smaller visitor within an odd-step budget at every point of the climb, even for explicit starts that reach 1. Even steps are unrestricted. [Lean theorem](global_audit/ClimbShield.lean) · [Statement and convergent examples](global_audit/coupled_shield.txt) |
| Cycle exclusion through 136 minima | A cycle minimum below 2^86 has at most 108 odd steps in its next six sequences. Two implementations enumerate the same 250,258 exceptional starts, all entering the verified region. Three residual searches reject 194,025,550 direct candidates. [Proof](cycle_next/cycle136_proof.txt) · [Exact result](cycle_next/verified_136.json) · [Independent audit](formal_next/cycle136_independent_audit.txt) · [Second complete enumeration](formal_next/independent_six_method.txt) |
| One-fifth shell bound with a deadline | If N_t unit starts up to X hit any target set by time t, then at least N_t/5 shell starts hit it by t+k whenever (6/5)^k>X. A floor adds an explicit boundary term. [Lean source](formal_next/ClockShell.lean) · [Theorems and verification](formal_next/README.txt) |
| Long finite futures after first landing | Many distinct targets have large first-landing fibers and survive for a number of steps proportional to their logarithm, but later descend strictly below themselves. A bounded-clock variant also controls that eventual descent time. [Proof](density_next/logarithmic_false_minima.txt) · [Independent audit](formal_next/logarithmic_landing_audit.txt) |
| A quantified obstacle to matching clocks | A finite ternary potential bounds all unit ancestors reaching a target by t by C(107/80)^t. A family of the certified inverse-cut size needs at least 2.1005 log2(X/b)−O(1) steps to reach b. [Certificate and consequence](density_next/tree_breadth_clock.txt) · [Independent audit](clock_next/breadth_independent_audit.txt) · [Hand-checkable size-and-time bound](clock_next/ancestor_clock_barrier.txt) |
| Cycle exclusion through 135 minima | Five bounds on consecutive minima reduce the last pair to two arrangements. The checker rejected all 6,081,501 direct candidates in the adjacent-pair search and all 493,102,513 in the singleton search. [Proof](collatz_research_135/cycle135_proof.txt) · [Exact result](collatz_research_135/verified_135.json) · [Independent source audit](collatz_research_135/cycle135_independent_audit.txt) · [Independent implementation checks](collatz_research_135/implementation_audit.txt) |
| Cycle exclusion through 134 minima | At 134, only one interval survives the previous bounds. Its exact step totals and necessary size bounds reduce the search to 46,978,771 direct checks, all rejected. [Proof](collatz_research_cycle/cycle134_proof.txt) · [Integer result](collatz_research_cycle/verified_134.json) · [Independent source audit](collatz_research_lean/cycle134_independent_audit.txt) |
| Historical frontier at 135 minima | The earlier proof reduced this case to a single pair of step counts. The new exclusion closes that pair. [Frontier proof](collatz_research_cycle/cycle135_frontier.txt) · [Earlier result](collatz_research_cycle/verified_135_frontier.json) |
| One-fifth shell bound | At least one fifth of the distinct positive unit ancestors up to X lie in (X/2, X]. This holds for every target and every set closed under unit predecessor steps below the cutoff. A twelve-vertex set forces a factor of at least four in this latter setting. [Shell proof](collatz_research_lean/ShellFive.lean) · [Method optimality](collatz_research_lean/ShellOptimal.lean) · [Lower example](collatz_research_lean/CutoffExample.lean) |
| First landings on convergent orbits | Every sufficiently large shell supplies unit starts for polynomially many odd targets whose sizes grow with X. Each target has polynomially many such starts that first land there and later reach 1. Even requiring a growing finite first-descent time at the target can leave such families. [Proof, §§1–3](collatz_research_density/terminating_landing_atoms.txt) · [Independent audit](collatz_research_density/landing_atoms_independent_audit.txt) |
| Height counts with a finite deadline | For unit starts in $(X/2,X]$ and floors $0<F\le X/8$, the count reaching $H$ before the floor by $t=\lfloor\log_2(X/8)\rfloor$ has order $X^2/H$ uniformly for $X\le H\le X^{(3/4)\log_2 3}$. The note gives the higher-height exponent through the last reachable range. [Proof](collatz_research_density/finite_clock_height_counts.txt) · [Independent audit](collatz_research_density/finite_clock_independent_audit.txt) |
| Finite high excursions | A finite path to a sufficiently high peak forces a cover by intervals from long first-descent survivors and a population of unit starts that reach the peak above a common floor. [Interval cover](collatz_research_density/excursion_bridge.txt) · [Finite amplification](collatz_research_density/finite_high_floor_excursions.txt) · [Lean crossing lemma](collatz_research_lean/ExcursionCore.lean) |
| Cycle exclusion through 132 minima | The 20 reproduced prefix searches starting at the 81-bit cutoff and two extra zero-hit rows give an exclusion through 132 by the forward and multiple-minimum argument. [Integer audit](collatz_extension/verified_132.json) |
| Cycle exclusion through 133 minima | A 3-adic bound on the odd run leading back to a small minimum closes the remaining interval at 133. The audit covers 29,127 finite cases plus the infinite tail. [Proof](collatz_extension/padic_endpoint.txt) · [Numerical result](collatz_extension/verified_padic_133.json) · [Independent endpoint audit](collatz_extension/cycle_cross_audit.txt) |
| Faster exact prefix search | The independent scanner examines a 16-bit sample every 32 positions for the two new 52-bit-wide searches. A full-width comparison and exact integer check resolve candidates. On row 21, the upstream scanner took 145.57 seconds and the independent scanner took 23.69 seconds at four threads. On row 22, both returned zero in 343.61 and 57.75 seconds respectively. Timings describe these runs. [Completeness argument](collatz_extension/dev/sampled_method.txt) · [Positive-window tests](collatz_extension/dev/check_sampled_window.log) |
| Earlier one-seventh dyadic bound | If νₐ(X) counts distinct unit ancestors up to X, then νₐ(X) ≤ 7[νₐ(X) − νₐ(⌊X/2⌋)]. The theorem includes periodic roots and empty counts and uses no cycle-search or density data. [Lean source](collatz_extension/lean/UnitAncestorShell.lean) · [Verification log](collatz_extension/lean/verify.log) · [Semantic audit](collatz_extension/semantic_audit.txt) |
| Ceiling for the finite residue criterion | At every level k ≥ 2 the specified Bellman criterion requires $\alpha\le 1-\log_2(1+1/(4\cdot2^k-2))$. At level 15, integer witnesses bracket its supremum strictly between 0.881248 and 0.881249. The ceiling concerns the criterion’s attainable exponent. [Proof, §4](collatz_extension/substantialresultproof.txt) · [Level-15 witness check](collatz_followup/density_bracket.log) |
| Ancestors in shrinking intervals | For every positive unit a and sufficiently large z = X/a, the interval $(X-X/(\ln z)^{1/5},X]$ contains at least $c z^{0.881248}$ pairwise incomparable unit ancestors. Each reaches a in at most C·ln(2X) steps with every later value through that visit at most X/2. The constants and onset in this asymptotic statement are uniform in a. [Derivation and hypotheses, §§1–3](collatz_extension/substantialresultproof.txt) · [Independent review](collatz_extension/density_independent_audit.txt) |

The 22-row audit depends on the correctness of the prefix enumeration, the cycle-product inequalities, Bařina’s verification below 2⁷¹ and Laurent’s bound on two logarithms. The 133-minimum conclusion additionally uses Theorem 6 of Bennett, Bugeaud and Mignotte. The tightest interval at 133 would require the number K of odd steps to satisfy

```text
K ≤ 194296108440622271830 < 205632218873398596256 ≤ K.
```

Both scanners independently returned zero for each additional row. The stored 133-minimum report uses the upstream log on row 21 and the sampled log on row 22. [Upstream row 22](collatz_extension/row_22_upstream.log) · [Sampled row 22](collatz_extension/dev/check_row22.log)

The first-stage sources and logs are in `collatz_followup/`. The additional rows, scanner, proof notes and Lean development are in `collatz_extension/`. The first-stage README describes its original 130-minimum result. [Baseline reproduction](collatz_followup/README.txt) · [Extension reproduction and result hierarchy](collatz_extension/extension_reproduction.txt)

## Reproduce the cycle audit

Run these commands from the release root with Git, Python 3.9 or later, GCC with OpenMP, a C++17 compiler supporting unsigned 128-bit integers, and the GMP C and C++ development libraries. The auditor checks the upstream commit, source hashes, parameters and zero-hit completions before testing its integer inequalities.

```bash
git clone https://github.com/brian-egra/collatz-m130-k23-records.git collatz-m130-k23-records
git -C collatz-m130-k23-records checkout --detach 805ba3ef5342cab52f725ab7944cf4a8d321fac4

python3 collatz_research_cycle/audit134.py --repo collatz-m130-k23-records --output /tmp/reproduced_134.json
cmp /tmp/reproduced_134.json collatz_research_cycle/verified_134.json
python3 collatz_research_cycle/audit135_frontier.py --repo collatz-m130-k23-records --output /tmp/reproduced_135.json
cmp /tmp/reproduced_135.json collatz_research_cycle/verified_135_frontier.json
python3 collatz_research_135/audit135.py --repo collatz-m130-k23-records --prior collatz_research_cycle --output /tmp/reproduced_135_final.json
cmp /tmp/reproduced_135_final.json collatz_research_135/verified_135.json
python3 cycle_next/audit136.py --repo collatz-m130-k23-records --output /tmp/reproduced_136.json
cmp /tmp/reproduced_136.json cycle_next/verified_136.json
python3 cycle_global/audit137.py --repo collatz-m130-k23-records --prior . --output /tmp/reproduced_137.json
cmp /tmp/reproduced_137.json cycle_global/verified_137.json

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

Put the official Linux Lean 4.35.0 `bin` directory on `PATH`. The verification script uses `lean`, `leanchecker`, `leanexport`, and `con-ron` from that distribution, plus Bash and Python 3. Its combined export contains 2,251 declarations. [Formal theorem scope](collatz_research_lean/README.txt) · [Verification log](collatz_research_lean/verify.log)

```bash
bash collatz_research_lean/verify.sh
bash formal_next/verify.sh
bash global_audit/verify.sh
bash global_formal/verify.sh
python3 global_review/check_calibrated_prefixes.py
python3 global_scale/check_first_exit_scale_counts.py
python3 global_window/check_window_bound.py
python3 global_stopped/check_cube_exit_shift.py
python3 global_root/check_first_exit.py
python3 global_theory/check_gain_transport.py
python3 global_theory/check_discrete_gain_operator.py
python3 collatz_research_density/check_excursions.py
python3 collatz_research_density/check_landing_atoms.py
python3 collatz_research_density/check_finite_clock.py
python3 density_next/check_logarithmic_minima.py
python3 density_next/check_tree_breadth.py
python3 clock_next/check_ancestor_clock.py
python3 clock_next/check_breadth_independent.py
```

The new finite-deadline Lean export has 2,173 declarations, checked with `leanchecker` and `con-ron --verified`. This is a separate export from the 2,251-declaration earlier package. The numerical cycle exclusions and the analytic density notes are not formalized in Lean. The new six-sequence input also has a complete second enumeration, with its [source, method and commands](formal_next/independent_six_method.txt).

The coupled-climb and cubic-source Lean export has 3,016 declarations. The newer calibration export has 2,596 declarations and checks finite-test nesting, positive prefix gain and the challenger-source bound. Both use only the standard axioms `propext`, `Classical.choice`, and `Quot.sound` or a subset thereof. They prove neither general convergence, growth of `A(k)`, nor infinitely many empty first-exit scales. [Earlier verification](global_audit/verify.log) · [Calibration verification](global_formal/verify.log)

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

The reciprocal argument is related to García and Tal's quantitative orbit-sparsity theorem. The inverse gain transform and its squared Haar tail have precedents identified in the proof notes. No priority claim is made for these underlying results. [García and Tal](https://doi.org/10.4064/aa-90-3-245-250) · [Earlier inverse-gain and coalescence analysis](https://rstation.ai/problems/collatz/papers/178)

## Development and review

This contribution was developed with OpenAI Codex assistance for the derivations, implementation, computational checks, Lean proofs, and documentation. The described independent checks are separate implementations and verification runs. The mathematical arguments outside Lean have not undergone external human peer review.

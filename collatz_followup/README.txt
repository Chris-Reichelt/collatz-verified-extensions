COLLATZ CONTINUATION: REPRODUCIBLE CHECKS AND MATHEMATICAL NOTES

This package records a continuation of a review of Brian Daley's repository:
https://github.com/brian-egra/collatz-m130-k23-records
Reviewed commit: 805ba3ef5342cab52f725ab7944cf4a8d321fac4

No proof or disproof of the full Collatz conjecture is claimed. No claim of
literature priority is made for the lemmas or numerical exponents here.

CONTENTS

RESEARCH_NOTE.txt gives the results, precise scope, and remaining gap.
density_proof.txt proves the counting criterion with a nonperiodic root term,
its explicit constants, the endpoint obstruction, and the finite-level bracket.
exception_transfer.txt proves a dyadic interval injection and explains why
polynomial ancestor counts do not force many distinct exceptional minima.

CYCLE REPRODUCTION

All 20 rows of the published B=81 prefix ladder were run, with zero hits.
row_1.log through row_20.log are their actual outputs. Summed elapsed time was
556.61 seconds using four threads. The largest observed memory use was about
1019 MiB. These are reproductions of the upstream C algorithm, supplemented
by 31 independent small/limb-boundary comparisons and a source review.
They are not Lean proofs of the C implementation.

The upstream repository is intentionally not duplicated in this archive.
Place its checkout beside this collatz_followup directory:

  git clone https://github.com/brian-egra/collatz-m130-k23-records
  git -C collatz-m130-k23-records checkout 805ba3ef5342cab52f725ab7944cf4a8d321fac4

From the parent directory, with GCC, GMP development files, and OpenMP:

  gcc -O3 -fopenmp collatz_followup/cycle_driver.c -o collatz_followup/cycle_driver -lgmp -lm
  python collatz_followup/run_prefix_checks.py --driver collatz_followup/cycle_driver --output collatz_followup/reproduced_logs
  python collatz_followup/cycle_integer_audit.py --repo collatz-m130-k23-records --logs collatz_followup/reproduced_logs

The source review is cycle_source_review.txt. The independent comparison is
cycle_crosscheck.c; compile it the same way as cycle_driver.c. Its saved output
is cycle_crosscheck.log. The independent numerical cycle argument uses only
integer interval arithmetic and the Python standard library. Its saved result
is cycle_integer_audit.json. It derives the m<=130 exclusion using this one
ladder and checks all 28,470 pairs of m and continued-fraction interval.

The cycle argument also uses Bařina's published verification below 2^71 and
Laurent's published lower bound for linear forms in logarithms. We did not
repeat Bařina's underlying computation or formalize these inputs in Lean.

DENSITY REPRODUCTION

k15-881146.u32.gz is a saved integer witness, with 3,188,646 active weights.
density_certificate.py checks that base witness using only standard-library
Python. It derives all inverse indices directly from the map and certifies
rational coefficient bounds by integer-power enclosures.

From the collatz_followup directory:

  python density_certificate.py check k15-881146.u32.gz

The following uses NumPy to reconstruct two further integer witnesses from
that saved vector. Every proposed row is subsequently checked with Python's
unbounded integers. The feasible exponent 0.881248 and the infeasible exponent
0.881249 bracket the best exponent of this particular level-15 criterion.

  OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python density_bracket.py k15-881146.u32.gz

The explicit constants for the improved lower exponent are in density_bracket.log
and RESEARCH_NOTE.txt. They also bound the count restricted to integers coprime
to 3, as explained in density_proof.txt.

To reconstruct the base witness itself, NumPy is needed:

  OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python density_certificate.py build rebuilt.u32.gz
  python density_certificate.py check rebuilt.u32.gz

The result can vary with the numerical proposal environment; only the separate
integer checker determines whether an actual witness is valid.

density_index_audit.py reproduces the upstream modular-index defects at k=4
and k=5 and checks the full modular-addition correction at k=4 through k=11.
The source repository was left unmodified. Its k=23 witness was not reproduced.

MANIFEST

MANIFEST.sha256 records the hash of every delivered package member except itself.
The base witness decompresses to SHA256:
30cc11d1f987a79f10b06cf54132c8527982cd91c521c29c9f5bc8a3a2af63d8

EXTERNAL SOURCES

Daley, repository and preprint, commit identified above.
Bařina, Improved verification limit for the convergence of the Collatz conjecture,
Journal of Supercomputing 81, 810 (2025):
https://doi.org/10.1007/s11227-025-07337-0
Laurent, Linear forms in two logarithms and interpolation determinants II,
Acta Arithmetica 133 (2008), 325-348, Corollary 2, Table 1:
https://scispace.com/pdf/linear-forms-in-two-logarithms-and-interpolation-23tmjmyto5.pdf

All reported mathematical deductions have been checked as described, but this
package is neither human peer review nor a proof-assistant development.

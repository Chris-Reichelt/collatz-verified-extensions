# Terminal clusters in positive shortcut Collatz cycles

Two results use the same parity search.

- Under the verification and logarithmic-form inputs from the previous checkpoint, the 137-minimum case is excluded. Including earlier exclusions, every nontrivial positive cycle must have at least **138 local minima**. Seven branches cover the three candidate pairs of total step counts. [137-minimum proof](cycle137_proof.txt)
- A separate certificate applies to **every cycle length of at least 13**. For gaps `430/2^82 <= (K+L) log(2) - K log(3) <= 431/2^82`, a cycle with the stated lower bounds on its next twelve minima must have remaining reciprocal mass greater than `2^-86`. Its seed lower bound follows from the cycle identity itself. The general affine recurrence combines any number of terminal sequences into one logarithmic correction. [General lemmas and exact theorem hypotheses](cluster_lemma.txt)

The finite cycle exclusion and the logarithmic-band restriction leave general positive-orbit convergence unresolved.

## Reproduce

Use Python 3.9 or later, Git, and a C++17 compiler supporting unsigned
128-bit integers and the GMP C++ interface. Run from this companion's root.
The verifier checks the exact source and result hashes it needs from the
previous companion revision `9d1efae1305bfe6563ebf62881701e795226fffa`
and the original 22-row evidence.

```sh
git clone https://github.com/brian-egra/collatz-m130-k23-records.git ../collatz-805ba3
git -C ../collatz-805ba3 checkout --detach 805ba3ef5342cab52f725ab7944cf4a8d321fac4
python3 cycle_global/audit137.py --prior . --repo ../collatz-805ba3 --output /tmp/reproduced_137.json --log-dir /tmp/collatz_137_logs
cmp /tmp/reproduced_137.json cycle_global/verified_137.json
```

`frontier.py` recomputes the convergent intervals and positional lower
bounds. `prepare137.py` generates the directed rational constants and
allowed initial classes. `two_step.py` computes the two-transition
congruences exactly. The verifier compiles the pinned
`collatz_research_135/cluster_check.cpp` for each configuration. No
new prefix-ladder row is used. All eight full search logs are in
`checked_logs` in gzip format. The JSON records hashes of their
uncompressed bytes to facilitate independent reproduction across gzip
implementations.

[Exact certificate and counts](verified_137.json)

## Reproduce the all-length certificate separately

The logarithmic-band check uses exact integer and rational arithmetic.
It can be run from the companion alone, without an upstream clone or
the previous computational convergence bound.

```sh
scratch=$(mktemp -d)
python3 cycle_global/prepare137.py uniform "$scratch"
c++ -O3 -std=c++17 -I"$scratch" collatz_research_135/cluster_check.cpp -lgmpxx -lgmp -o "$scratch/search"
"$scratch/search" "$scratch/cluster_cases.tsv"
```

The final line is `classes=1 nodes=17158071 direct=147917437 survivors=0`.

## Remaining obstruction

The logarithmic-band proof tests a finite interval of starting integers
because its gap interval has a positive lower endpoint. No finite set of
such intervals covers all arithmetically possible positive gaps: the
positive differences `ceil(K log_2(3)) log(2) - K log(3)` approach zero
along infinitely many integers K. A general cycle argument would need
control at those smaller scales, or further orbit constraints that remove
them. The estimated 190-bit Terras row was unnecessary for the results
here and was not computed.

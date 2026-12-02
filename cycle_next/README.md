# Exclusion of a cycle with 136 local minima

Under the companion's computational and logarithmic-form inputs, the
six-sequence prefix bound and three finite searches exclude the 136-minimum
case. Together with the published 135-minimum checkpoint, any nontrivial
positive periodic orbit must have at least 137 local minima. The proof applies
to the shortcut map, which sends odd n to (3n+1)/2 and even n to n/2.

The earlier 22-row calculation leaves two convergent intervals open at 136.
Four new exhaustive descent checks close one interval. From a starting
minimum below 2^86, the new six-sequence computation bounds the total
number of odd steps by 108 and the endpoint by 2^144. The remaining interval
admits two candidate pairs of step totals. The three directed parity searches
reject each permissible arrangement of the small minima.
[Proof](cycle136_proof.txt) · [Exact output](verified_136.json)

## Reproduction

Run from the companion repository root with Python 3.9 or later, GCC and
G++ with OpenMP and unsigned 128-bit integer support, Git, and the GMP C/C++
development libraries. The prior arithmetic and parity checker are drawn
from companion commit `e326c17deeeac866a7c116d980a7463c035ec29a`. The
auditor verifies the required file hashes so it can run from a later
companion checkout containing these files.

```sh
git clone https://github.com/brian-egra/collatz-m130-k23-records.git ../collatz-805ba3
git -C ../collatz-805ba3 checkout --detach 805ba3ef5342cab52f725ab7944cf4a8d321fac4
python3 cycle_next/audit136.py --prior . --repo ../collatz-805ba3 --output /tmp/reproduced_136.json
cmp /tmp/reproduced_136.json cycle_next/verified_136.json
python3 cycle_next/check_six_small.py > /tmp/six_small.log
cmp /tmp/six_small.log cycle_next/small_checks.log
```

`all_hits.c` instruments the pinned MIT-licensed upstream enumerator for the
four shorter rows. `six_run.cpp` independently enumerates the additional
10- and 11-run parity words for the six-sequence row. To export the complete
list of its positive residues, use the following commands. The file contains
one 16-byte unsigned little-endian integer per start in ascending order.

```sh
c++ -O3 -std=c++17 -fopenmp cycle_next/six_run.cpp -lgmpxx -lgmp -o /tmp/six_run
/tmp/six_run 86 114 2 /tmp/six_starts.bin
sha256sum /tmp/six_starts.bin
```

The expected SHA-256 is
`e8058d174b6dc833efede609dabb17416ee6c5c6e4ede3b247b5904131fefabf`.
`prepare136.py` generates the three residual configurations. The auditor
compiles the pinned 135-minimum C++ search separately for each of them.
`double136.log`, `singleton136.log` and `pair136.log` give the complete
branch outputs. Their hashes appear in the recorded JSON.

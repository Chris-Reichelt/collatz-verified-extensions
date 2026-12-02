# The 135-minimum case

Under the previous checkpoint's analytic and computational hypotheses, the
last possible step-count pair for a 135-minimum positive Collatz cycle is
excluded. Together with the checkpoint's exclusions through 134, this
gives a lower bound of 136 odd local minima. The cycle result uses exact
integer computations and is separate from the companion's Lean proofs.

The five new predecessor constraints apply specifically to nontrivial
cycles whose states stay above the verified lower bound. They come from
checking every exceptional start in short Terras prefix enumerations.
They force enough early growth to eliminate both possible arrangements
of minima below `2^81`. See [the proof](cycle135_proof.txt) and
[the recorded result](verified_135.json).

## Reproduce

Use Python 3.9 or later, GCC with OpenMP, a C++17 compiler supporting
unsigned 128-bit arithmetic, and GMP with its C++ interface. The command
below presumes the current directory is the companion repository root.
Use the pinned upstream source and the companion's checked
`collatz_research_cycle` directory. These paths can both be overridden.

```sh
git clone https://github.com/brian-egra/collatz-m130-k23-records.git collatz-m130-k23-records
git -C collatz-m130-k23-records checkout --detach 805ba3ef5342cab52f725ab7944cf4a8d321fac4
python3 collatz_research_135/audit135.py \
  --repo collatz-m130-k23-records --prior collatz_research_cycle \
  --output /tmp/collatz_135.json --log-dir /tmp/collatz_135_logs
cmp /tmp/collatz_135.json collatz_research_135/verified_135.json
for name in local_gates one_run_gate pair_scan singleton_scan
do
  cmp "/tmp/collatz_135_logs/${name}.log" "collatz_research_135/${name}.log" || exit 1
done
```

The replay verifies the previous frontier output and arithmetic-source
hashes, reconstructs the local-gate checks, generates exact rational
bounds and residue classes, compiles both branch configurations, and
reruns the complete searches. The logs provide all class counts and
large-endpoint descent summaries. Reproducing the earlier finite
interval check and its analytic tail is a separate step described in
the companion's `collatz_research_cycle/cycle135_frontier.txt`.

For the new calculations, `short_gates.c` instruments the exact
GMP predicates in the upstream MIT-licensed Terras scanner. The
companion repository includes the upstream authors' license notice.
`one_run_gate.py` checks the one-sequence exceptional starts directly.
`prepare_cluster.py` produces the generated constants and congruence classes.
`cluster_check.cpp` performs the directed parity searches.

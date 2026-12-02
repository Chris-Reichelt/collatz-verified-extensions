# Elementary record gain and finite first-exit certificates

The [proof note](elementary_record_gain.txt) gives an elementary criterion
for excluding unbounded positive Collatz orbits. It leaves one explicit
integer assertion unproved: the exact first-exit count must vanish at
arbitrarily large scales. Nontrivial cycles require a separate argument.

Run the complete recorded checks from the repository root:

```sh
python3 global_root/check_first_exit.py
```

For another finite cutoff:

```sh
python3 global_root/first_exit_gain.py 1000000000000000
```

Only possible high-gain sources are examined, using a cube-root bound
that is [formalized in Lean](../global_audit/GainLocalization.lean).
Every individual search stops on exit or repetition. There is no
assumed logarithmic stopping-time cutoff. The log records finite
examples, not a global proof or a new convergence verification record.

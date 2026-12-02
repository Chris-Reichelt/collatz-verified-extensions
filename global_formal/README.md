# Formal finite calibration lemmas

`Calibration.lean` uses the same shortcut Collatz map, actual iterates,
and actual odd-step count as the preceding formal files.

`Calibrated k u` means that `u` is a positive unit and its actual
`k`-step route attains at least the gain of every positive unit route
of at most `2*k` steps ending at the same point. Fractions are compared
by exact multiplication of natural-number powers.

The exported theorems prove:

- `calibrated_mono`: passing at depth `k` implies passing at every `i ≤ k`.
- `prefix_gain_gt_one`: each nonempty prefix up to `k` then has gain greater
  than one.
- `better_source_bound`: any actual route beating the reference gain
  starts at `v` with `3^q * v < 2^k * endpoint`, where `q` is the actual
  odd count of the reference route. There is no assumed travel-time bound
  in this last theorem.

Run from the repository root with the official Lean 4.35.0 `bin` directory
on `PATH`:

```sh
bash global_formal/verify.sh
```

The script treats warnings as errors, replays the module with
`leanchecker`, and runs `con-ron --verified` on its exported dependencies.
The export has 2,596 declarations. Its listed axioms are a subset of
`propext`, `Classical.choice`, and `Quot.sound`.

The broader mathematical proof that the least calibrated source escapes
to infinity exactly when all positive orbits are bounded is in
[`calibrated_prefixes.txt`](../global_review/calibrated_prefixes.txt).
That equivalence, the CRT existence construction, and the assertion that
the least source actually tends to infinity are **not** claimed as Lean
theorems here. The last assertion remains unproved.

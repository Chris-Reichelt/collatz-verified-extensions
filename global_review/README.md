# Finite calibration on a Collatz component

[The mathematical note](calibrated_prefixes.txt) identifies every eventual maximizing source on a hypothetical divergent unit component. It constructs positive integers whose first s steps expand and whose prefixes maximize gain against all alternatives through j+L steps at their j-th endpoint. It defines A(k) by a single finite endpoint comparison and proves that every positive orbit is bounded if and only if A(k) tends to infinity. The growth of A(k) remains open.

Run the exact integer and dyadic checks from the repository root.

```sh
python3 global_review/check_calibrated_prefixes.py
```

The [verification log](verification.txt) records the finite tests and independent audit. The numeric examples give exact least sources through k=128 and a lower bound at k=129. The [Lean development](../global_formal/Calibration.lean) verifies nesting, strict gain on nonempty prefixes, and challenger localization.

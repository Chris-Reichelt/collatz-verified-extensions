# A critical operator built from actual first exits

For each positive unit `n >= 2`, compute its first Collatz exit above `n^3`, if one exists. Pruning by the least ancestor leaves disjoint paths, preserves the longest tower ending at each endpoint, and retains a complete tail of every infinite tower.

The critical forward shift on these paths tends strongly to zero **if and only if every positive orbit is bounded**. A spectral radius strictly below one is equivalent to a stronger uniform polynomial bound on all orbit peaks. At every higher weight `p > 2`, the operator is compact and quasinilpotent without any assumption about orbit boundedness. That decay therefore cannot establish the missing boundedness conclusion.

[Proof and exact scope](cube_exit_shift.txt) · [Finite checker](check_cube_exit_shift.py) · [Recorded output](check_cube_exit_shift.log) · [Independent review](../global_review/verification.txt)

Run from the repository root:

```bash
python3 global_stopped/check_cube_exit_shift.py
```

The standard-library checker uses exact integer and rational arithmetic. Genuine cube exits are tested for unit starts through 4096; none occur in that finite pool. A relaxed threshold exercises nonempty physical paths, and a separately labelled artificial graph exercises cubic-height merges. These checks do not prove an infinite-scale conclusion. The operator statements are written proofs with separate agent review, not Lean theorems or externally peer-reviewed results.

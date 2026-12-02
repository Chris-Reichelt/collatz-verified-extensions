Unit ancestor concentration in dyadic shells

UnitAncestorShell.lean formalizes two unconditional statements about the
shortcut Collatz map. Write ν_a(X) for the number of positive integers
n ≤ X with n mod 3 ≠ 0 whose orbit visits a, including time zero.
Set S_a(X) = ν_a(X) − ν_a(⌊X/2⌋). For every natural a and X,
including zero, the theorems prove

    ν_a(⌊3X/16⌋) ≤ 4 S_a(X)              (dyadic_shell_bound)
    ν_a(X) ≤ 7 S_a(X)                    (cumulative_le_seven_shell).

These improve the earlier elementary cutoff 3X/32 and give a constant
fraction of the cumulative count in the upper half. No optimality or
priority claim is made for these constants.

The first result chooses the least j ≥ 0 for which 2^j n is 2 or 8
modulo 9. The six unit classes give j = 0, 1, 2, or 3. The odd unit
w = (2^(j+1)n − 1)/3 satisfies 3w < 16n and takes j+1 steps to n.
Doubling w into the shell gives a shell element y. Its odd part
recovers w, and (y,j) recovers n. Each y has four available labels.
This proves the first bound by finite counting even when walking
backwards from a periodic root.

The second statement uses the injection n ↦ 2n from the preceding
dyadic half into the current one. Split the total at X/2, X/4, and
X/8. Each of the three shell counts is at most S_a(X). The first
theorem, with its rounded scale, bounds the residual cumulative count
up to X/8 by 4 S_a(X).

The Lean theorems have natural-number cutoffs. They also imply the
corresponding real-cutoff statements by rounding. For a real x ≥ 0,
put X = ⌊x⌋ and Y = ⌊3x/16⌋. Then 16Y ≤ 3x < 3X+3. The general theorem
dyadic_shell_bound_of_scale permits every Y with 16Y ≤ 3X+3.
For integer n, x < 2n is equivalent to X < 2n. Rounding reals is an
external observation; all finite counting and both displayed
inequalities are formalized. These results concern inverse trees and
do not establish convergence of individual Collatz orbits.

Verification

Use the official Lean 4.35.0 Linux distribution with its bin directory
on PATH. UnitAncestorShell.lean imports only Init. Run ./verify.sh from
this directory, or run lean -DwarningAsError=true UnitAncestorShell.lean
to check the source alone. The full script also replays the module with
leanchecker, exports the three indicated theorems and their dependencies,
and runs con-ron in verified mode on the export. No Mathlib, custom
axioms, proof placeholders, native decision procedures, or network access
are required. The declared statements have only the standard dependencies
propext, Classical.choice, and Quot.sound. Counts use classical logic
because arbitrary Collatz reachability is not assumed decidable.

A one-fifth bound for unit Collatz ancestors in a dyadic shell

For the shortcut map T(n)=n/2 on even n and T(n)=(3n+1)/2 on odd n,
write N_P(X) for the number of positive n<=X prime to 3 that belong to
P. Write S_P(X) for the corresponding count with X/2<n<=X. If P is
closed under unit predecessors whose endpoints both lie below or at X,
then for every natural cutoff X,

    N_P(X) <= 5 S_P(X).

This applies to all ancestors of any natural target, including periodic
targets and time-zero visits. It applies directly to the set of starts
that never reach 1. In that application it makes no assumption that any
such start exists. For real x>=0 choose X=floor(x), since both n<=x and
2n>x are unchanged by this replacement for an integer n. The improvement
from 7 to 5 is relative to the preceding UnitAncestorShell formalization.

An additive finite certificate

For each unit parent n the even child is 2n. The odd unit child is
(2n-1)/3 exactly when n is 2 or 8 modulo 9; in that case it is a positive
odd integer at most n. For an integer weight W periodic modulo 27,
the last column below gives the least sum of the child weights minus
W(n), allowing all three odd lifts when the parent residue is active.

   r    W(r)   W(2r)   minimum odd contribution   gain
   1     15      19                0                4
   2     19      10               15                6
   4     10      14                0                4
   5     11      15                0                4
   7      7      11                0                4
   8     14       7               11                4
  10     15      19                0                4
  11     19      16                7                4
  13     13      17                0                4
  14     11      15                0                4
  16      7      11                0                4
  17     20       7               19                6
  19     15      19                0                4
  20     19      13               10                4
  22     16      20                0                4
  23     11      15                0                4
  25      7      11                0                4
  26     17       7               14                4

Sum the gain inequalities over all selected n<=X. Every child at most
X belongs to the selected set. Each child has a unique parent, T(child),
so all retained children together contribute at most the original total
weight. The only unretained children are doubles of parents in the
upper shell. Each contributes at most 20. Cancelling original weight
gives 4 N_P(X)<=20 S_P(X), including when the counts are zero.

A five-row dual certificate at every level

Suppose a nonnegative W periodic modulo m=3^k has maximum B and every
unit row has child weight sum at least W(n)+d. Assume d>0. Take a
positive u congruent to 7 modulo 9 with 13u=1+3mb for some natural b.
Such a u exists for every k: for k=0 take (u,b)=(7,30), and raising k
by one replaces (u,b) by (27u-2,9b). The odd child of 8u is u+mb, so
its weight is W(u). The phases of u,2u,4u,8u,16u modulo 9 are
7,5,1,2,4. Only the fourth phase is active. Add the five row inequalities
with unit coefficients. Every weight cancels except W(32u), proving

    5d <= W(32u) <= B.

At k=3 the same dual certificate uses rows 25,23,19,11,22, with the
odd lift 25 at row 11 and the final double 17 (all modulo 27). This
explicit choice of one odd lift is legitimate because the constraints
hold for every lift. The proof works for real as well as integer weights.
The Lean obstruction theorem states and checks the natural-valued case.
Scaling integer weights establishes the rational case as well. Lifting
the table above to any modulus 3^k with k>=3 and applying this dual
certificate shows that the exact optimum of this additive one-step
method is 5 at each such level. It leaves open how small the constant
can be for actual ancestor sets. The inverse of 13 here is a modular
residue, so the cancellation produces no positive Collatz cycle.

Computational tests and reproduction

check_shell.py starts every positive unit through 50,000 and follows its
orbit up to a repeated state. This gives complete membership for that
start, without assuming universal convergence. For all cutoffs through
50,000, it checks the count ratio for all 53,559 targets visited by
these orbits. A ratio can rise only when floor(X/2) reaches another
ancestor. Empty counts satisfy the bound directly. The maximum observed
ratio was 3, attained at a=1, X=4, where the three counted units are
1, 2, and 4. This lower example and the proved upper bound leave a
gap from 3 to 5 for actual target sets.

For the more general hypothesis that inverse edges have both endpoints
at most X, CutoffExample.lean proves the interval for the best possible
constant is [4,5]. The twelve vertices 58, 77, 116, 154, 205, 232, 308,
410, 464, 616, 820, 928 satisfy that closure at X=1000. Three lie above
500, giving an exact ratio of 4. The closure and counts are independently
checked in Lean; this example makes no claim about complete ancestor sets.

Use Bash, Python 3 with its standard library and the official Linux Lean
4.35.0 distribution (lean, leanchecker, leanexport and con-ron) with its bin directory on
PATH. From this directory run bash verify.sh. Its optional argument gives
the path to the published UnitAncestorShell.lean dependency. The
script defaults to ../collatz_extension/lean/UnitAncestorShell.lean.
It compiles the proof files, replays them using leanchecker and
checks the exported theorems with con-ron --verified. The final stage
runs the finite-orbit test with standard-library Python. See verify.log
for the observed results. The proofs use only the standard Lean axioms
propext, Classical.choice and Quot.sound. No temporary build files or
network access are needed as inputs.

Finite excursions are treated separately in ExcursionCore.lean and
excursion_audit.txt. The Lean theorem finite_crossing checks the
abstract integer-path step underlying the geometric survivor-interval
criterion. Its time bounds are hypotheses; the growth estimates and
asymptotic deductions in the audit are mathematical arguments.

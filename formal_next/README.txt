Clock-aware transfer of Collatz counts to an upper dyadic shell

Let T be the positive shortcut Collatz map. A unit is a positive integer
coprime to 3. For any target set A, let N_t(X) be the number of units
n<=X reaching A in at most t steps, counting time zero. Let S_t(X)
be the corresponding count in (X/2,X]. The target may be a singleton,
an infinite set, or a set containing periodic points.

For every natural X,t,k,s,
  6^k max(0,N_t-5s) > 5^k max(0,X-5s)  implies  S_(t+k)>s.
In particular, for every k with (6/5)^k>X,
  N_t(X) <= 5 S_(t+k)(X).
One explicit value is k=4(floor(log2 X)+1) for X>=1; the Lean
statement also covers X=0 using Nat.log2. The strict inequality in
the power test matters. The N_t=0 case is immediate.

To obtain the exact one-fifth conclusion for a given N_t>0, set
s=floor((N_t-1)/5), g=N_t-5s in {1,2,3,4,5}. The first displayed
test is met by
  k=1+floor(log_{6/5}(1+(X-N_t)/g)).
For 0<epsilon<1 it suffices to take (6/5)^k epsilon N_t>=X for
5 S_(t+k)>=(1-epsilon)N_t. Indeed a strict failure would give
N_t-5S_(t+k)>epsilon N_t, contradicting the finite inequality.
This may shorten the delay when the initial count is large.

The same result applies to hitting A along a path staying strictly
above an integer floor F, with an explicit boundary term. Write N^F_t,
S^F_t for these counts (both endpoints of the path must exceed F) and
b(F)=#{unit y<=F : T(y)>F}. For (6/5)^k>X,
  N^F_t(X) <= 5 (S^F_(t+k)(X)+b(F)).
For a more precise threshold use the first displayed inequality with
5s on both sides replaced by 5(s+b(F)). The conclusion is again
S^F_(t+k)>s. This includes the excursion target A=[H,infinity).
For integer F the lower-boundary vertices are exactly the numbers
y congruent to 1 or 5 mod 6 in (floor(2F/3),F]. Writing
q(v)=floor((v+5)/6)+floor((v+1)/6) gives
  b(F)=q(F)-q(floor(2F/3))=F/9+O(1).
This elementary formula describes the boundary used by the Lean
theorem; the formal statement uses its cardinality directly.

Proof. The published mod-27 potential W is at most 20. The eligible
children of every positive unit n have summed weight at least W(n)+4.
A child within the cutoff of a unit already counted at time t is counted
by time t+1. Children of distinct parents are disjoint. A child above
X can only be 2n for a parent n in the shell. Thus writing M_t for
the potential summed over eligible starts gives
  4 N_t <= 20 S_t + M_(t+1)-M_t.
Because the eligible sets are nested, their weight increase is at
most 20(N_(t+1)-N_t). Rearrangement gives
  6 N_t <= 5 N_(t+1)+5 S_t.
With a floor, temporarily allow the at most b(F) parents' children
crossing the lower boundary to belong to the next enlarged set. The
same argument yields 6 N^F_t <= 5 N^F_(t+1)+5(S^F_t+b(F)).
Fix an upper bound s on the final shell. Every earlier shell is
bounded by s. Hence the positive part of N_{t+i}-5s grows by a
factor at least 6/5 per step. With a floor, subtract 5(s+b(F)).
The total count is at most X. The finite threshold and exact
one-fifth claims follow, using integrality.

These are deterministic propagation bounds for finite deadlines.
They retain the physical travel time and allow a quantified increase
to it. The uniform extra time can be several times log2 X; the proof
does not put the final deadline inside the floor(log2(X/8)) parity
window from the preceding checkpoint. If the time from a chosen root
to a peak is unknown, the result supplies no bound on that time.

Verification. With the official Linux Lean 4.35.0 bin directory
on PATH, run 'bash verify.sh' from this directory or invoke it by path.
The script compiles the two published imports and ClockShell.lean,
replays the module with leanchecker, exports the displayed theorems,
and checks the export using con-ron --verified. The public theorems
depend on standard choice, propext and Quot.sound. The verified
export contains 2,173 declarations. See verify.log.

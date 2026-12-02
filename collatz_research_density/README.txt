Excursions, first-descent counts and high attained minima

Start with high_floor_branches.txt, particularly section 5. If some
positive Collatz orbit is unbounded, every sufficiently large dyadic
shell contains unit starts with many distinct high attained minima,
each minimum shared by a large family of starts. The proof gives explicit tradeoffs between
the number of minima and the size of each family. Its numerical lower
bounds use the positive level-15 inverse-tree witness in this repository.

excursion_bridge.txt proves a finite interval-cover criterion from a
high peak and gives an obstruction at short observation horizons.
finite_high_floor_excursions.txt turns a finite peak into an antichain
of unit starts reaching high values before their first visit to a
specified low interval. count_law_and_inverse_obstructions.txt examines
the proposed uniform stopping-time count law E and its additive error.

terminating_landing_atoms.txt constructs many large first-landing
families in each sufficiently large shell. All selected starts later
reach 1. Sections 1–3 and their use of the earlier checked inverse
bound are reviewed in landing_atoms_independent_audit.txt. The optional
upper bound in section 4 is conditional on an external first-landing
theorem whose proof has not been independently verified here.

finite_clock_height_counts.txt estimates the number of unit starts
in (X/2,X] that reach a height H before a floor F by the specified
deadline floor(log2(X/8)). It gives the complete exponent for fixed
polynomial heights, and explains which unrestricted comparisons need a
further bound on travel time. The proof and finite checks are reviewed
in finite_clock_independent_audit.txt.

Run the finite checks from the companion repository root with Python 3
and its standard library:

    python3 collatz_research_density/check_excursions.py
    python3 collatz_research_density/check_landing_atoms.py
    python3 collatz_research_density/check_finite_clock.py

The theoretical implications and their hypotheses are stated in the
proof notes. They leave the existence of divergent positive orbits open.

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

Run the finite checks from the companion repository root with Python 3
and its standard library:

    python3 collatz_research_density/check_excursions.py

The theoretical implications and their hypotheses are stated in the
proof notes. They leave the existence of divergent positive orbits open.

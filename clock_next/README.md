# Time needed by large ancestor families

The two-state proof gives a uniform bound on the number of unit starts
in a shell reaching a fixed target by a deadline. It yields a time
coefficient greater than 1.8 times the binary logarithm of the ratio
between the shell size and target. The independently checked finite
ternary potential in `../density_next/` strengthens that coefficient to
more than 2.1 when compared with the prior inverse-cut population bound.

- [Two-state proof](ancestor_clock_barrier.txt)
- [Exact checks](check_ancestor_clock.py) and [recorded output](check_ancestor_clock.log)
- [Finite breadth certificate](../density_next/tree_breadth_clock.txt)
- [Independent breadth audit](breadth_independent_audit.txt)
- [Independent literal-lift reconstruction](check_breadth_independent.py)

Run both Python files with the Python standard library. These results
quantify why the large inverse families do not fit inside the earlier
`floor(log2(X/8))` parity deadline. They leave the later forward behavior
of an orbit unresolved.

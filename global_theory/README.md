# Inverse gain and physical first exits

For the shortcut Collatz map, a path with `q` odd inputs in `j` steps has multiplicative gain `3^q/2^j`. The finite count `D(Y)` records the distinct heights `H` first reached above `Y` by unit starts at or below that cutoff with gain at least `H^(2/3)`. A unit is a positive integer coprime to three.

- [Gain transport](gain_transport.txt) proves that every unbounded orbit would contribute to every sufficiently high cutoff. A single source would eventually realize the largest inverse gain at every subsequent orbit state.
- [Physical counts and the squared-gain operator](discrete_gain_operator.txt) bounds the actual counts, relates eventual empty cutoffs to cubic peak growth, and proves that the full transfer operator has spectral radius greater than one in every counting norm with mass uniformly comparable to a fixed power of height.
- [Reciprocal bound](../global_audit/reciprocal_gain.txt) gives a self-contained finite-word proof of the uniform orbit estimate used in those arguments. Garcia and Tal's 1999 orbit window estimate already implies reciprocal summability. The [independent review](reciprocal_independent_audit.txt) checks the constants, finite endpoints and earlier result.

Infinitely many arbitrarily large empty cutoffs would rule out divergence. Establishing those empty cutoffs and excluding every nontrivial positive cycle remain open here.

Run both finite checks from this directory with Python 3 and its standard library.

```sh
python3 check_gain_transport.py
python3 check_discrete_gain_operator.py
```

The corresponding `.log` files record the expected outputs. The tests exercise capped first exits, inverse words and weighted identities on exact finite examples.

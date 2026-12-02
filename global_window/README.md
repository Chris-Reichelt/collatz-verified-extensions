# Exact interval bounds and reciprocal tails

[window_bound.txt](window_bound.txt) proves a finite bound for the number
of distinct states from one Collatz path in any translated interval.
It supplies a stronger explicit reciprocal-tail exponent than the
preceding checkpoint and an exact rational certificate for a loose
absolute correction-product bound. It does not exclude divergent paths.

Run from this directory:

```sh
python3 check_window_bound.py
python3 window_bound.py
```

The proof explains the connection to prior interval-sparsity work and
the limits of the result. The Python checks validate the finite count
interfaces and the rational constant certificate; they do not constitute
a Lean formalization of the analytic theorem.

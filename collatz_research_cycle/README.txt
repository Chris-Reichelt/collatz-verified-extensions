Checking the m=134 extension

The mathematical argument is cycle134_proof.txt. The deliverables are
that proof, audit134.py, prefix134.cpp, and verified_134.json (the
recorded stdout is also in verified_134.log).

From the companion repository root, use Python 3, Git, g++ with unsigned
128-bit integers, GMP and its C++ development library. Supply a second
checkout of brian-egra/collatz-m130-k23-records at
805ba3ef5342cab52f725ab7944cf4a8d321fac4. The examples place that
checkout in ./collatz-m130-k23-records as in the root README.

  python3 collatz_research_cycle/audit134.py --repo collatz-m130-k23-records --output /tmp/reproduced_134.json
  cmp /tmp/reproduced_134.json collatz_research_cycle/verified_134.json
  python3 collatz_research_cycle/audit135_frontier.py --repo collatz-m130-k23-records --output /tmp/reproduced_135.json
  cmp /tmp/reproduced_135.json collatz_research_cycle/verified_135_frontier.json

Both scripts use this companion repository as their default --release
directory. The 22 recorded prefix completions originate in companion
commit 601651da7173e9c2d3e440c0f60c8f90e70a53b5. The verifier checks
the pinned source hashes, generates its directed-rounding header, and
builds its C++ scanner in a temporary directory. RESEARCH_VERIFICATION.json
records the original and packaged script hashes; the change to each
Python script is its default evidence directory.

An m-cycle has m local minima. Using the external inputs of the
published m<=133 result, the accompanying argument excludes m=134.
The recorded check ran in about 22 seconds on one thread. It does not
search additional large prefix ceilings. The cycle proof and its new
program have no Lean formalization in this package.

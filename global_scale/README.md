# Physical first-exit counts across scales

[The proof](first_exit_scale_counts.txt) bounds the distinct high-gain first exits at cutoff Y by a constant times Y^(h/3)/(1+ln Y)^(3/2), with h the binary entropy at log_3(2). It establishes critical weighted dyadic summability, gives matching counts for the short physical survival filter, and expresses the ordinary first exits of a fixed source pool as a sum of indicator functions of height intervals. The proof leaves the unweighted dyadic mean and global boundedness open.

[The independent review](calibration_independent_review.txt) examines the maximizing-source criterion, finite CRT construction and forward source search in the adjacent global_review directory.

Run the finite checks from the repository root.

```sh
python3 global_scale/check_first_exit_scale_counts.py
```

[Recorded output](check_first_exit_scale_counts.log)

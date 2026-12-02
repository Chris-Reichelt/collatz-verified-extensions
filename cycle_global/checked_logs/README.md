# Recorded exhaustive search logs

These eight gzip files retain the exact uncompressed output of the
seven residual searches for 137 local minima and the separate
arbitrary-length certificate (`uniform.log.gz`).

The source hashes, parameters, uncompressed log hashes and zero-survivor
results are recorded in [verified_137.json](../verified_137.json).
The [auditor](../audit137.py) regenerates the inputs and repeats the
searches. Compressed logs are evidence of the recorded run; the
mathematical coverage arguments are in [the proof](../cycle137_proof.txt)
and [the terminal-cluster lemma](../cluster_lemma.txt).

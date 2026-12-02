#!/usr/bin/env python3
"""Compare sorted MITM residues with exhaustive forward parity counting on small inputs."""
from hashlib import sha256
from pathlib import Path
import subprocess
import tempfile

SOURCE = Path(__file__).resolve().parent / "six_run.cpp"


def direct(b, m):
    accepted = bytearray()
    for start in range(1, 1 << b, 2):
        x, previous, runs = start, -1, 0
        for _ in range(m):
            odd = x & 1
            runs += previous != odd
            previous = odd
            x = (3 * x + 1) // 2 if odd else x // 2
        if runs in (10, 11):
            accepted.extend(start.to_bytes(16, "little"))
    return accepted


def main():
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        exe, output = folder / "checker", folder / "accepted.bin"
        subprocess.run(["c++", "-O3", "-std=c++17", "-fopenmp", str(SOURCE),
                        "-lgmpxx", "-lgmp", "-o", str(exe)], check=True)
        for b, m in ((11, 19), (14, 23), (17, 26), (19, 29)):
            subprocess.run([exe, str(b), str(m), "1", output], stdout=subprocess.DEVNULL, check=True)
            expected = direct(b, m)
            if output.read_bytes() != expected:
                raise ValueError(f"residue mismatch at B={b}, M={m}")
            print(f"B={b} M={m} identical_residues={len(expected)//16} sha256={sha256(expected).hexdigest()}")


if __name__ == "__main__":
    main()

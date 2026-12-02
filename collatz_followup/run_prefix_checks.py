#!/usr/bin/env python3
"""Rerun all twenty published B=81 prefix searches, recording fresh logs."""
import argparse
from pathlib import Path
import subprocess
import sys


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--driver", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True,
                   help="new output directory; existing logs will not be overwritten")
    p.add_argument("--threads", type=int, default=4)
    p.add_argument("--timeout", type=int, default=900,
                   help="maximum seconds per row")
    args = p.parse_args()
    if not 1 <= args.threads <= 4 or args.timeout < 1:
        p.error("require 1..4 threads and a positive timeout")
    driver = args.driver.resolve(strict=True)
    args.output.mkdir(parents=True, exist_ok=True)
    for row in range(1, 21):
        log = args.output / f"row_{row}.log"
        if log.exists():
            p.error(f"refusing to overwrite {log}")
    for row in range(1, 21):
        log = args.output / f"row_{row}.log"
        print(f"checking row {row}/20", flush=True)
        with log.open("w") as output:
            result = subprocess.run([str(driver), str(row), str(args.threads)],
                                    stdout=output, stderr=subprocess.STDOUT,
                                    timeout=args.timeout, check=False)
        print(log.read_text(), end="", flush=True)
        if result.returncode:
            raise SystemExit(f"row {row} failed with exit {result.returncode}")
    print("PASS: twenty zero-hit prefix searches completed")


if __name__ == "__main__":
    main()

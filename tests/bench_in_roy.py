#!/usr/bin/env python3
"""The bench summary tool written in Roy must stay quick and true.

It runs fib, loop and sieve at quick sizes, prints one line for
each with a time in ms and the answer, and says all answers are
correct. The shape matches the plain report roy bench gives,
without building every benchmark at every level.
"""
import os
import re
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    started = time.time()
    tool = subprocess.run(
        [sys.executable, os.path.join(ROOT, "roy.py"), "run",
         os.path.join(ROOT, "tools", "bench.roy")],
        capture_output=True, text=True, cwd=ROOT, timeout=120)
    seconds = time.time() - started
    out = tool.stdout
    ok = (
        tool.returncode == 0
        and "Roy quick bench" in out
        and re.search(r"fib 25\s+[0-9.]+ ms\s+answer 75025", out)
        and re.search(r"loop 3M\s+[0-9.]+ ms\s+answer [0-9]+", out)
        and re.search(r"sieve 300K\s+[0-9.]+ ms\s+answer 25997", out)
        and "all answers correct" in out
        and "full table: roy bench" in out
        and seconds < 60
    )
    print(out.strip())
    print(f"bench tool took {seconds:.1f} seconds")
    print("bench tool matches" if ok else "bench tool differs")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""The examples gallery written in Roy lists every example plainly.

It must name each .roy file in examples, show a description for
every one, count them right, filter by a word, and refuse a
missing folder with a plain fix line and exit code 5.
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def gallery(*args):
    return subprocess.run(
        [sys.executable, os.path.join(ROOT, "roy.py"), "run",
         os.path.join(ROOT, "tools", "examples.roy"), "--", *args],
        capture_output=True, text=True, cwd=ROOT, timeout=120,
        stdin=subprocess.DEVNULL)


def main():
    names = sorted(n for n in os.listdir(os.path.join(ROOT, "examples"))
                   if n.endswith(".roy"))
    full = gallery()
    ok = full.returncode == 0
    ok = ok and all(name in full.stdout for name in names)
    ok = ok and "no description yet" not in full.stdout
    ok = ok and f"{len(names)} examples" in full.stdout
    one = gallery("examples", "travel")
    ok = ok and one.returncode == 0 and "travel.roy" in one.stdout
    ok = ok and "1 example matches travel" in one.stdout
    missing = gallery("no_such_folder")
    ok = ok and missing.returncode == 5 and "fix:" in missing.stdout
    print(full.stdout.strip().splitlines()[-1])
    print(one.stdout.strip().splitlines()[-1])
    print("examples gallery matches" if ok else "examples gallery differs")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

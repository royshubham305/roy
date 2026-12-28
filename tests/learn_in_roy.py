#!/usr/bin/env python3
"""The lessons reader written in Roy must match roy learn.

Every track listing, a spread of lessons from all three tracks and
two bad inputs are run through tools/learn.roy and through
roy learn. Outputs and exit codes must match word for word.
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CASES = [[], ["start"], ["build"], ["expert"], ["1"], ["6"], ["7"],
         ["34"], ["35"], ["36"], ["10"], ["31"], ["99"], ["banana"]]


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True,
                          stdin=subprocess.DEVNULL, cwd=ROOT)


def main():
    failed = 0
    for args in CASES:
        theirs = run([sys.executable, os.path.join(ROOT, "roy.py"),
                      "learn"] + args)
        mine = run([sys.executable, os.path.join(ROOT, "roy.py"), "run",
                    os.path.join(ROOT, "tools", "learn.roy"), "--"] + args)
        if mine.stdout != theirs.stdout or \
                mine.returncode != theirs.returncode:
            print("output differs for", args or "no argument")
            print("roy learn:\n" + theirs.stdout)
            print("tools/learn.roy:\n" + mine.stdout)
            print(theirs.returncode, mine.returncode)
            failed += 1
    if failed:
        return 1
    print(f"lessons reader in Roy matches roy learn on {len(CASES)} cases")
    return 0


if __name__ == "__main__":
    sys.exit(main())

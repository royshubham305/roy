#!/usr/bin/env python3
"""The test runner written in Roy must match roy test output shape.

A folder with one passing and one failing test is run through
tools/test.roy, built as a binary, and through roy test. Outputs
and exit codes must match word for word.
"""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(cmd, cwd):
    return subprocess.run(cmd, capture_output=True, text=True,
                          stdin=subprocess.DEVNULL, cwd=cwd)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        binary = os.path.join(tmp, "roy-test")
        build = run([sys.executable, os.path.join(ROOT, "roy.py"), "build",
                     os.path.join(ROOT, "tools", "test.roy"),
                     "-o", binary], ROOT)
        if build.returncode:
            print(build.stdout, build.stderr)
            return 1
        cases = os.path.join(tmp, "cases")
        os.mkdir(cases)
        with open(os.path.join(cases, "a.roy"), "w") as fh:
            fh.write('check(1 == 1, "one is one")\n')
        with open(os.path.join(cases, "b.roy"), "w") as fh:
            fh.write('check(1 == 2, "one is two")\n')
        env = dict(os.environ, ROY=f"{sys.executable} {ROOT}/roy.py")
        mine = subprocess.run([binary, cases], capture_output=True,
                              text=True, stdin=subprocess.DEVNULL,
                              cwd=ROOT, env=env)
        theirs = run([sys.executable, os.path.join(ROOT, "roy.py"),
                      "test", cases], ROOT)
        if mine.stdout != theirs.stdout or mine.returncode != theirs.returncode:
            print("output differs")
            print("roy test:\n" + theirs.stdout)
            print("tools/test.roy:\n" + mine.stdout)
            print(theirs.returncode, mine.returncode)
            return 1
        missing = subprocess.run([binary, os.path.join(tmp, "nope")],
                                 capture_output=True, text=True,
                                 stdin=subprocess.DEVNULL, cwd=ROOT, env=env)
        if missing.returncode != 5 or "no .roy tests found" not in missing.stdout:
            print("missing folder shape differs", missing.stdout,
                  missing.returncode)
            return 1
    print("test runner in Roy matches roy test")
    return 0


if __name__ == "__main__":
    sys.exit(main())

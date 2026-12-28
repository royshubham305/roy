#!/usr/bin/env python3
"""The package list written in Roy must match roy list.

Clean folder, empty packages folder, and installed packages with a
broken manifest, a missing manifest and a version in the wrong
section must all print word for word the same.
"""
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run_both(label, setup):
    with tempfile.TemporaryDirectory() as tmp:
        setup(tmp)
        a = subprocess.run([sys.executable, os.path.join(ROOT, "roy.py"),
                            "list"], cwd=tmp, capture_output=True,
                           text=True, timeout=60)
        b = subprocess.run([sys.executable, os.path.join(ROOT, "roy.py"),
                            "run", os.path.join(ROOT, "tools", "list.roy")],
                           cwd=tmp, capture_output=True, text=True,
                           timeout=60, stdin=subprocess.DEVNULL)
        ok = (a.stdout, a.returncode) == (b.stdout, b.returncode)
        print(("ok   " if ok else "FAIL ") + label)
        if not ok:
            print("  roy list:", repr(a.stdout), a.returncode)
            print("  list.roy:", repr(b.stdout), b.returncode,
                  b.stderr[:200])
        return ok


def installed(tmp):
    shutil.copytree(os.path.join(ROOT, "tests", "roy_packages"),
                    os.path.join(tmp, "roy_packages"))
    os.makedirs(os.path.join(tmp, "roy_packages", "broken"))
    with open(os.path.join(tmp, "roy_packages", "broken",
                           "roy.toml"), "w") as fh:
        fh.write("not toml at all\n")
    os.makedirs(os.path.join(tmp, "roy_packages", "nomanifest"))
    os.makedirs(os.path.join(tmp, "roy_packages", "zeta"))
    with open(os.path.join(tmp, "roy_packages", "zeta",
                           "roy.toml"), "w") as fh:
        fh.write('[package]\nname = "zeta"\nversion = "2.0.1"\n\n'
                 '[dependencies]\nversion = "9.9.9"\n')


def main():
    results = [
        run_both("clean folder", lambda tmp: None),
        run_both("empty packages folder",
                 lambda tmp: os.mkdir(os.path.join(tmp, "roy_packages"))),
        run_both("installed packages", installed),
    ]
    if all(results):
        print("list in Roy matches roy list")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())

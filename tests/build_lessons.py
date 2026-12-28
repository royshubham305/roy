#!/usr/bin/env python3
"""Every Build lesson example must still check and run.

Indented code blocks in Build lessons are checked one by one,
skipping shell command blocks that start with roy. EXAMPLE blocks
are also run. A stale lesson fails here instead of confusing a
learner.
"""
import importlib.util
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = [10, 11, 12, 13, 14, 20, 32, 33, 21, 22]


def blocks(body):
    out, cur = [], []
    for line in body.splitlines():
        if line.startswith("    ") and line.strip():
            cur.append(line[4:])
        else:
            if cur:
                out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    # EXAMPLE sections in lessons 32 and 33 are not indented
    if "\nEXAMPLE:\n" in body:
        tail = body.split("\nEXAMPLE:\n", 1)[1].strip("\n")
        out.append(tail.splitlines())
    return out


def main():
    spec = importlib.util.spec_from_file_location(
        "roy", os.path.join(ROOT, "roy.py"))
    roy = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(roy)
    checked = ran = failed = 0
    for n in BUILD:
        title, body = roy.LEARN[n - 1]
        for block in blocks(body):
            src = "\n".join(block) + "\n"
            if src.lstrip().startswith("roy "):
                continue
            with tempfile.NamedTemporaryFile(
                    "w", suffix=".roy", dir=ROOT, delete=False) as fh:
                fh.write(src)
                path = fh.name
            try:
                run = subprocess.run(
                    [sys.executable, os.path.join(ROOT, "roy.py"),
                     "check", path],
                    capture_output=True, text=True, cwd=ROOT, timeout=60)
                checked += 1
                if run.returncode != 0:
                    failed += 1
                    print(f"lesson {n} {title}: check failed")
                    print(src)
                    print(run.stdout, run.stderr)
                    continue
                if "check(" in src:
                    run = subprocess.run(
                        [sys.executable, os.path.join(ROOT, "roy.py"),
                         "run", path],
                        capture_output=True, text=True, cwd=ROOT,
                        timeout=60, stdin=subprocess.DEVNULL)
                    ran += 1
                    if run.returncode != 0 or "FAIL" in run.stdout:
                        failed += 1
                        print(f"lesson {n} {title}: run failed")
                        print(src)
                        print(run.stdout, run.stderr)
            finally:
                os.unlink(path)
    print(f"build lessons: {checked} blocks checked, {ran} run, "
          f"{failed} failed")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())

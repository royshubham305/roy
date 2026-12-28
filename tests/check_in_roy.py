#!/usr/bin/env python3
"""The check summary tool written in Roy must count like roy check.

A folder with two clean files and one broken file is checked by
tools/check.roy and by roy check one file at a time. The pass and
fail counts must match, and the exit code must say a check failed.
"""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    with tempfile.TemporaryDirectory() as tmp:
        files = {
            "good_one.roy": 'say "hello"\n',
            "good_two.roy": "set score to 7 times 6\nsay score\n",
            "broken.roy": "say hello\n",
        }
        for name, src in files.items():
            with open(os.path.join(tmp, name), "w") as fh:
                fh.write(src)
        direct_pass = 0
        direct_fail = 0
        for name in sorted(files):
            run = subprocess.run(
                [sys.executable, os.path.join(ROOT, "roy.py"), "check",
                 os.path.join(tmp, name)],
                capture_output=True, text=True, cwd=ROOT)
            if run.returncode == 0:
                direct_pass += 1
            else:
                direct_fail += 1
        tool = subprocess.run(
            [sys.executable, os.path.join(ROOT, "roy.py"), "run",
             os.path.join(ROOT, "tools", "check.roy"), "--", tmp],
            capture_output=True, text=True, cwd=ROOT, timeout=120)
        want = f"{direct_pass} passed, {direct_fail} failed, 3 checked"
        ok = want in tool.stdout and tool.returncode == 4
        print(tool.stdout.strip())
        print("direct roy check:", want)
        print("check tool matches" if ok else "check tool differs")
        return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

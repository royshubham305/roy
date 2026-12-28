#!/usr/bin/env python3
"""The import graph tool written in Roy must report plainly.

A folder with one importing file, one helper, one missing import,
one package import and one file with no imports is read by
tools/imports.roy. The report and exit code must match the truth.
"""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    with tempfile.TemporaryDirectory() as tmp:
        files = {
            "main.roy": 'import "helper.roy"\nimport "gone.roy"\n'
                        'import "pkg:hello"\nsay "hi"\n',
            "helper.roy": 'say "help"\n',
            "alone.roy": 'say "alone"\n',
        }
        for name, src in files.items():
            with open(os.path.join(tmp, name), "w") as fh:
                fh.write(src)
        tool = subprocess.run(
            [sys.executable, os.path.join(ROOT, "roy.py"), "run",
             os.path.join(ROOT, "tools", "imports.roy"), "--", tmp],
            capture_output=True, text=True, cwd=ROOT, timeout=120)
        out = tool.stdout
        checks = [
            ("imports nothing" in out, "file with no imports named"),
            ("helper.roy" in out, "found import listed"),
            ("gone.roy (missing file)" in out, "missing import named"),
            ("pkg:hello (package)" in out, "package import named"),
            ("3 files checked, 1 with imports, 3 imports, 1 missing" in out,
             "summary counts"),
            (tool.returncode == 4, "exit code says a check failed"),
        ]
        failed = 0
        for ok, label in checks:
            print(("ok   " if ok else "FAIL ") + label)
            if not ok:
                failed += 1
        if failed:
            print(out)
            print(tool.stderr)
            return 1
        print("import graph in Roy matches")
        return 0


if __name__ == "__main__":
    sys.exit(main())

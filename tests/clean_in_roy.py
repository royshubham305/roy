#!/usr/bin/env python3
"""The clean report tool in Roy lists junk and deletes nothing."""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    with tempfile.TemporaryDirectory() as tmp:
        os.makedirs(os.path.join(tmp, "__pycache__"))
        os.makedirs(os.path.join(tmp, "build"))
        os.makedirs(os.path.join(tmp, "src"))
        files = {
            "__pycache__/a.pyc": "junk",
            "build/app.o": "junkjunk",
            "src/main.roy": 'say "hello"\n',
            "notes.log": "log",
            "keep.txt": "keep me",
        }
        for name, src in files.items():
            with open(os.path.join(tmp, name), "w") as fh:
                fh.write(src)
        tool = subprocess.run(
            [sys.executable, os.path.join(ROOT, "roy.py"), "run",
             os.path.join(ROOT, "tools", "clean.roy"), "--", tmp],
            capture_output=True, text=True, cwd=ROOT, timeout=120)
        out = tool.stdout
        print(out.strip())
        still_there = all(os.path.exists(os.path.join(tmp, n)) for n in files)
        ok = (tool.returncode == 0 and "__pycache__" in out
              and "build" in out and "notes.log" in out
              and "main.roy" not in out and "keep.txt" not in out
              and "nothing deleted" in out.lower() and still_there)
        print("clean tool dry run ok" if ok else "clean tool differs")
        return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

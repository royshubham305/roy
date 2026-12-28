#!/usr/bin/env python3
"""The folder tree tool written in Roy must show plain counts.

A small folder is built in a temporary place. The tree must show
folders before files, skip hidden and build folders, count three
folders and four files, and refuse a missing folder plainly.
"""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run_tool(path):
    return subprocess.run(
        [sys.executable, os.path.join(ROOT, "roy.py"), "run",
         os.path.join(ROOT, "tools", "tree.roy"), "--", path],
        capture_output=True, text=True, cwd=ROOT, timeout=120)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        for folder in ["src/deep", "docs", ".hidden", "build"]:
            os.makedirs(os.path.join(tmp, folder))
        for name in ["readme.txt", "src/main.roy", "src/deep/notes.txt",
                     "docs/guide.txt", ".hidden/secret.txt",
                     "build/junk.txt"]:
            with open(os.path.join(tmp, name), "w") as fh:
                fh.write("hello\n")
        tool = run_tool(tmp)
        want_lines = [
            "  docs/",
            "    guide.txt",
            "  src/",
            "    deep/",
            "      notes.txt",
            "    main.roy",
            "  readme.txt",
            "Folders counted: 3",
            "Files counted: 4",
        ]
        lines = tool.stdout.splitlines()
        ok = tool.returncode == 0
        place = 0
        for want in want_lines:
            found = want in lines[place:]
            ok = ok and found
            if found:
                place = lines.index(want, place) + 1
        ok = ok and "secret.txt" not in tool.stdout
        ok = ok and "junk.txt" not in tool.stdout
        missing = run_tool(os.path.join(tmp, "missing"))
        ok = ok and missing.returncode == 5
        ok = ok and "no folder found" in missing.stdout
        print(tool.stdout.strip())
        print("tree tool matches" if ok else "tree tool differs")
        return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

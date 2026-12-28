#!/usr/bin/env python3
"""The explain summary tool written in Roy must count plainly.

A sample file with recipes, a list, a promise and a change line is
summarised by tools/explain.roy. The counts and recipe names must
match the file, a website file must read as a website, and a missing
file must stop with exit code 5 and a fix line.
"""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run_tool(target):
    return subprocess.run(
        [sys.executable, os.path.join(ROOT, "roy.py"), "run",
         os.path.join(ROOT, "tools", "explain.roy"), "--", target],
        capture_output=True, text=True, cwd=ROOT, timeout=120,
        stdin=subprocess.DEVNULL)


def main():
    sample = (
        "# a tiny score game\n"
        "set score to 0\n"
        "set friends to [\"Asha\", \"Ravi\"]\n"
        "\n"
        "def win(points: int) -> int:\n"
        "    promise points >= 0\n"
        "    change score to score + points\n"
        "    give back score\n"
        "\n"
        "say win(10)\n"
        "say friends\n"
    )
    ok = True
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "game.roy")
        with open(path, "w") as fh:
            fh.write(sample)
        tool = run_tool(path)
        print(tool.stdout.strip())
        wants = [
            "11 lines in all, 8 lines of code, 1 comment lines, 2 blank lines",
            "1 recipes: win",
            "1 lists made with square brackets",
            "0 website lines",
            "2 say lines, 0 imports, 1 promises, 1 change lines",
            "this file teaches the computer new recipes",
        ]
        for want in wants:
            if want not in tool.stdout:
                print("missing:", want)
                ok = False
        if tool.returncode != 0:
            print("sample exit code:", tool.returncode)
            ok = False
        missing = run_tool(os.path.join(tmp, "no_such.roy"))
        if missing.returncode != 5 or "fix:" not in missing.stdout:
            print("missing file case differs:", missing.returncode,
                  missing.stdout.strip())
            ok = False
    site = run_tool(os.path.join(ROOT, "tests", "website", "rich.roy"))
    print(site.stdout.strip())
    if "23 website lines" not in site.stdout:
        print("website count differs")
        ok = False
    if "this file describes a website in plain words" not in site.stdout:
        print("website summary differs")
        ok = False
    print("explain tool matches" if ok else "explain tool differs")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

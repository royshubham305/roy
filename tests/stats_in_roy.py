#!/usr/bin/env python3
"""The project stats tool written in Roy must count truly.

It runs tools/stats.roy, reads every number from its plain report,
and compares each one with an independent count in Python.
A folder that is not a Roy project must be refused plainly.
"""
import os
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FOLDERS = ["lib", "tools", "examples", "tests"]


def count(folder):
    files = sorted((ROOT / folder).glob("*.roy"))
    lines = 0
    words = 0
    recipes = 0
    checks = 0
    for path in files:
        body = path.read_text(errors="ignore")
        lines += len(body.splitlines())
        words += len(body.split())
        for line in body.splitlines():
            clean = line.strip()
            if clean.startswith("def "):
                recipes += 1
            if clean.startswith("check("):
                checks += 1
    return len(files), lines, words, recipes, checks


def main():
    run = subprocess.run(
        [sys.executable, str(ROOT / "roy.py"), "run",
         str(ROOT / "tools" / "stats.roy")],
        capture_output=True, text=True, stdin=subprocess.DEVNULL,
        cwd=ROOT)
    if run.returncode != 0:
        print("stats tool failed")
        print(run.stdout)
        print(run.stderr)
        return 1
    out = run.stdout
    totals = [0, 0, 0, 0, 0]
    per_folder = {}
    for folder in FOLDERS:
        got = count(folder)
        per_folder[folder] = got
        totals = [a + b for a, b in zip(totals, got)]
    compiler_lines = len((ROOT / "roy.py").read_text().splitlines())
    wanted = [
        f"Roy files counted: {totals[0]}",
        f"lines: {totals[1]}",
        f"words: {totals[2]}",
        f"recipes: {totals[3]}",
        f"library: {per_folder['lib'][3]} functions in "
        f"{per_folder['lib'][0]} modules",
        f"tests: {per_folder['tests'][0]} test files with "
        f"{per_folder['tests'][4]} checks",
        f"examples: {per_folder['examples'][0]} example files",
        f"tools in Roy: {per_folder['tools'][0]} tool files",
        f"compiler: roy.py has {compiler_lines} lines",
    ]
    failed = 0
    for line in wanted:
        if line not in out:
            print("missing or wrong line:", line)
            failed += 1
    bad = subprocess.run(
        [sys.executable, str(ROOT / "roy.py"), "run",
         str(ROOT / "tools" / "stats.roy"), "--", "/tmp"],
        capture_output=True, text=True, stdin=subprocess.DEVNULL,
        cwd=ROOT)
    if bad.returncode != 5 or "no Roy project found" not in bad.stdout:
        print("bad folder was not refused plainly")
        print(bad.stdout)
        print(bad.returncode)
        failed += 1
    if failed:
        return 1
    print("project stats in Roy match independent counts")
    print(out.strip())
    return 0


if __name__ == "__main__":
    sys.exit(main())

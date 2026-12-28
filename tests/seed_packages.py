#!/usr/bin/env python3
"""Seed packages must install locally and work by name.

Installs charthelpers, schoolhelpers and gamehelpers into a
clean temporary project, imports all three with pkg names,
runs a small program, and runs each package test folder.
Nothing is published and no network is used.
"""
import os
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
PACKAGES = ["charthelpers", "schoolhelpers", "gamehelpers"]


def run_roy(args, cwd, env):
    return subprocess.run(
        [sys.executable, str(ROOT / "roy.py"), *args],
        capture_output=True, text=True, stdin=subprocess.DEVNULL,
        cwd=cwd, env=env)


def main():
    failed = 0
    with tempfile.TemporaryDirectory() as tmp:
        base = pathlib.Path(tmp)
        project = base / "project"
        home = base / "home"
        project.mkdir()
        home.mkdir()
        env = dict(os.environ)
        env["HOME"] = str(home)
        for name in PACKAGES:
            folder = ROOT / "packages" / name
            installed = run_roy(
                ["install", str(folder), "--yes"], project, env)
            if installed.returncode != 0:
                print("install failed", name)
                print(installed.stdout)
                print(installed.stderr)
                failed += 1
            if f"installed {name} 0.1.0" not in installed.stdout:
                print("install line missing", name)
                print(installed.stdout)
                failed += 1
            tested = run_roy(
                ["test", str(folder / "tests")], ROOT, env)
            if tested.returncode != 0:
                print("package tests failed", name)
                print(tested.stdout)
                print(tested.stderr)
                failed += 1
        listed = run_roy(["list"], project, env)
        for name in PACKAGES:
            if f"{name} 0.1.0" not in listed.stdout:
                print("list line missing", name)
                print(listed.stdout)
                failed += 1
        (project / "main.roy").write_text(
            'import "pkg:charthelpers"\n'
            'import "pkg:schoolhelpers"\n'
            'import "pkg:gamehelpers"\n'
            'say chart_biggest_label(["Maths", "English"], [8, 6])\n'
            'say school_grade(85.0)\n'
            'say game_winner_text("Asha", 9, "Ravi", 6)\n')
        ran = run_roy(["run", "main.roy"], project, env)
        wanted = ["Maths", "A", "Asha wins"]
        if ran.returncode != 0:
            print("seed package program failed")
            print(ran.stdout)
            print(ran.stderr)
            failed += 1
        for line in wanted:
            if line not in ran.stdout.splitlines():
                print("missing output line", line)
                print(ran.stdout)
                failed += 1
    if failed:
        return 1
    print("seed packages install and work locally")
    return 0


if __name__ == "__main__":
    sys.exit(main())

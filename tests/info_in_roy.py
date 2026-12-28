#!/usr/bin/env python3
"""The package info tool written in Roy must explain roy.toml plainly."""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run_info(target, cwd=None):
    return subprocess.run(
        [sys.executable, os.path.join(ROOT, "roy.py"), "run",
         os.path.join(ROOT, "tools", "info.roy"), "--", target],
        cwd=cwd or ROOT, capture_output=True, text=True, timeout=60,
        stdin=subprocess.DEVNULL)


def expect(label, result, code, pieces):
    ok = result.returncode == code and all(p in result.stdout for p in pieces)
    print(("ok   " if ok else "FAIL ") + label)
    if not ok:
        print("  code:", result.returncode, "stdout:", repr(result.stdout),
              "stderr:", repr(result.stderr[:200]))
    return ok


def write(path, text):
    with open(path, "w") as fh:
        fh.write(text)


def main():
    results = []
    greet = os.path.join(ROOT, "examples", "roy_packages", "greet")
    results.append(expect("example package folder", run_info(greet), 0, [
        "Package: greet", "Version: 0.1.0",
        "Description: a greeting package for the example",
        "Dependencies: none", "Main file: main.roy found"]))
    results.append(expect(
        "example manifest path", run_info(os.path.join(greet, "roy.toml")),
        0, ["Package: greet", "Main file: main.roy found"]))

    with tempfile.TemporaryDirectory() as tmp:
        write(os.path.join(tmp, "roy.toml"),
              '# a note\n[package]\nname = "draw"\nversion = "1.2.0"\n'
              'description = "draw = fun"\n\n[dependencies]\n'
              'zeta = "2.0.0"\nalpha = "0.3.0"\n')
        result = run_info(tmp)
        results.append(expect("dependencies sorted", result, 0, [
            "Package: draw", "Description: draw = fun",
            "Dependencies:", "  alpha 0.3.0", "  zeta 2.0.0",
            "Main file: main.roy missing"]))
        results.append(expect("missing manifest", run_info(
            os.path.join(tmp, "nowhere")), 1,
            ["Package problem: no roy.toml found", "fix:"]))

        write(os.path.join(tmp, "roy.toml"),
              '[package]\nname = "broken"\nversion = 1\n')
        results.append(expect("bad value", run_info(tmp), 1, [
            "Package problem: bad value on line 3",
            "write the value in double quotes"]))

        write(os.path.join(tmp, "roy.toml"),
              '[package]\nname = "noversion"\n')
        results.append(expect("missing version", run_info(tmp), 1, [
            "needs a name and a version", "fix:"]))

    if all(results):
        print("info in Roy explains packages plainly")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())

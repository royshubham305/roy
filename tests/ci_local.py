#!/usr/bin/env python3
"""Run every Roy check on this machine, in CI order, plainly.

This mirrors what CI should prove, without GitHub: the suite,
website tests, README examples, beginner checks, backend compare,
docs audit, playground and lesson checks, every Roy tool compare
script, and the format check. Each step runs even if an earlier
one fails, so one run shows every problem. The last lines give a
plain summary. Exit code 0 means every step passed.

Run: python3 tests/ci_local.py
"""
import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
PY = sys.executable


def steps():
    named = [
        ("test suite", [PY, "roy.py", "test", "tests"]),
        ("website tests", [PY, "tests/website/run.py"]),
        ("README examples", [PY, "tests/readme_examples.py"]),
        ("beginner mistakes", [PY, "tests/beginner_mistakes.py"]),
        ("beginner journey", [PY, "tests/beginner_journey.py"]),
        ("backend compare", [PY, "tests/backend_compare.py"]),
        ("docs audit", [PY, "tests/docs_audit.py"]),
        ("playground examples", [PY, "tests/playground_examples.py"]),
        ("start lessons", [PY, "tests/start_lessons.py"]),
        ("build lessons", [PY, "tests/build_lessons.py"]),
        ("expert lessons", [PY, "tests/expert_lessons.py"]),
        ("editor snippets", [PY, "tests/snippets.py"]),
    ]
    for script in sorted((ROOT / "tests").glob("*_in_roy.py")):
        named.append((script.stem.replace("_", " "),
                      [PY, "tests/" + script.name]))
    named.append(("format check",
                  [PY, "roy.py", "fmt", "lib", "tools", "examples",
                   "--check"]))
    return named


def main():
    all_steps = steps()
    print("Roy local CI: " + str(len(all_steps)) + " checks, in order")
    failed = []
    started = time.time()
    for index, (name, command) in enumerate(all_steps, 1):
        print("")
        print("[" + str(index) + " of " + str(len(all_steps)) + "] "
              + name)
        step_started = time.time()
        run = subprocess.run(command, cwd=ROOT,
                             stdin=subprocess.DEVNULL)
        seconds = time.time() - step_started
        if run.returncode == 0:
            print("ok   " + name + " (" + format(seconds, ".1f")
                  + " seconds)")
        else:
            print("FAIL " + name + " (exit " + str(run.returncode)
                  + ", " + format(seconds, ".1f") + " seconds)")
            failed.append(name)
    print("")
    total = time.time() - started
    passed = len(all_steps) - len(failed)
    print("Local CI summary: " + str(passed) + " of "
          + str(len(all_steps)) + " checks passed in "
          + format(total, ".1f") + " seconds")
    if failed:
        print("Failed checks: " + ", ".join(failed))
        return 1
    print("Every check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

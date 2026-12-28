#!/usr/bin/env python3
"""Every Expert lesson example must run, and stale claims must stay out."""
import importlib.util
import os
import subprocess
import sys
import textwrap

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STALE = [
    "recipe that takes the path",
    "registry lives in ~/.roy/registry/, so it works with no network",
    "On this machine the wins",
    "matrix is three",
    "An unsigned package still installs, with a\nwarning.",
]


def load_roy():
    spec = importlib.util.spec_from_file_location(
        "roy_lessons", os.path.join(ROOT, "roy.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def example_code(body):
    lines = body.splitlines()
    for i, line in enumerate(lines):
        if line.strip() in ("EXAMPLE", "EXAMPLE:"):
            block = []
            for next_line in lines[i + 1:]:
                if next_line.strip() == "":
                    if block:
                        break
                    continue
                if next_line.startswith("    ") or not block:
                    block.append(next_line)
                else:
                    break
            return textwrap.dedent("\n".join(block)).strip() + "\n"
    return ""


def main():
    roy = load_roy()
    expert = next(nums for name, _, nums in roy.LEARN_TRACKS
                  if name == "Expert")
    results = []
    tmp = os.path.join(ROOT, ".expert_lesson_check.roy")
    try:
        for number in expert:
            title, body = roy.LEARN[number - 1]
            stale = [phrase for phrase in STALE if phrase in body]
            code = example_code(body)
            if stale or not code:
                print(f"FAIL lesson {number}: {title}")
                if stale:
                    print("  stale claim:", stale[0].replace("\n", " "))
                if not code:
                    print("  no runnable EXAMPLE block")
                results.append(False)
                continue
            with open(tmp, "w") as fh:
                fh.write(code)
            run = subprocess.run(
                [sys.executable, os.path.join(ROOT, "roy.py"), "run", tmp],
                cwd=ROOT, capture_output=True, text=True, timeout=60,
                stdin=subprocess.DEVNULL)
            ok = run.returncode == 0
            print(("ok   " if ok else "FAIL ") +
                  f"lesson {number}: {title}")
            if not ok:
                print("  code:", repr(code))
                print("  stdout:", repr(run.stdout[:300]))
                print("  stderr:", repr(run.stderr[:300]))
            results.append(ok)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    print(f"expert lessons: {sum(results)} of {len(results)} examples run")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())

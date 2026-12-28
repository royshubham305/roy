#!/usr/bin/env python3
"""Every playground example must check, compile and run.

Examples are read from docs/index.html, checked with roy check,
compiled with roy js, then run in Node with stdin closed.
An example with no output is a failure, because a beginner
clicking Run must see something happen.
"""
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent


def read_examples():
    page = (ROOT / "docs" / "index.html").read_text()
    match = re.search(r"var EXAMPLES = (\[.*?\n        \]);", page, re.S)
    if not match:
        raise SystemExit("playground examples were not found")
    script = "console.log(JSON.stringify(" + match.group(1) + "))"
    run = subprocess.run(["node", "-e", script], capture_output=True,
                         text=True, stdin=subprocess.DEVNULL)
    if run.returncode != 0:
        raise SystemExit("playground examples could not be read: " + run.stderr)
    return json.loads(run.stdout)


def main():
    if not shutil.which("node"):
        print("skip playground examples: node not found on this machine")
        return 0
    examples = read_examples()
    failed = 0
    with tempfile.TemporaryDirectory() as tmp:
        folder = pathlib.Path(tmp)
        for index, example in enumerate(examples):
            label = example["label"]
            path = folder / f"example_{index}.roy"
            path.write_text(example["code"] + "\n")
            check = subprocess.run(
                [sys.executable, str(ROOT / "roy.py"), "check", str(path)],
                capture_output=True, text=True, stdin=subprocess.DEVNULL)
            if check.returncode != 0:
                print(f"FAIL {label} check")
                print(check.stdout + check.stderr)
                failed += 1
                continue
            build = subprocess.run(
                [sys.executable, str(ROOT / "roy.py"), "js", str(path)],
                capture_output=True, text=True, stdin=subprocess.DEVNULL,
                cwd=folder)
            js_path = folder / f"example_{index}.js"
            if build.returncode != 0 or not js_path.exists():
                print(f"FAIL {label} JavaScript build")
                print(build.stdout + build.stderr)
                failed += 1
                continue
            run = subprocess.run(["node", str(js_path)], capture_output=True,
                                 text=True, stdin=subprocess.DEVNULL,
                                 timeout=10)
            if run.returncode != 0 or not run.stdout.strip():
                print(f"FAIL {label} Node run")
                print(run.stdout + run.stderr)
                failed += 1
                continue
            first = run.stdout.strip().splitlines()[0]
            print(f"ok   {label}: {first}")
    print(f"playground examples: {len(examples) - failed} of {len(examples)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

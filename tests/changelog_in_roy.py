#!/usr/bin/env python3
"""The changelog tool written in Roy must summarise plainly.

It reads a markdown changelog and a saved git log text file,
counts sections and changes, names the latest heading, and
refuses a missing or empty file with a plain fix line.
"""
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent


def run_tool(path):
    return subprocess.run(
        [sys.executable, str(ROOT / "roy.py"), "run",
         str(ROOT / "tools" / "changelog.roy"), "--", str(path)],
        capture_output=True, text=True, stdin=subprocess.DEVNULL,
        cwd=ROOT)


def main():
    failed = 0
    with tempfile.TemporaryDirectory() as tmp:
        folder = pathlib.Path(tmp)
        changes = folder / "CHANGELOG.md"
        changes.write_text(
            "# Changelog\n\n"
            "## Roy 0.45\n\n"
            "- Calendar helpers in plain words\n"
            "- Changelog tool written in Roy\n\n"
            "## Roy 0.44\n\n"
            "- Beginner loop fixes\n",
            encoding="utf-8")
        run = run_tool(changes)
        wanted = [
            "Changelog in plain words",
            "sections: 2",
            "changes listed: 3",
            "latest: Roy 0.45",
            "- Calendar helpers in plain words",
            "- Beginner loop fixes",
        ]
        if run.returncode != 0:
            print("markdown changelog failed")
            print(run.stdout)
            print(run.stderr)
            failed += 1
        for line in wanted:
            if line not in run.stdout:
                print("missing line:", line)
                failed += 1

        log = folder / "log.txt"
        log.write_text(
            "abc1234 Add calendar helpers\n"
            "def5678 Fix beginner messages\n",
            encoding="utf-8")
        run = run_tool(log)
        if run.returncode != 0 or "changes listed: 2" not in run.stdout:
            print("git log text failed")
            print(run.stdout)
            print(run.stderr)
            failed += 1
        if "- Add calendar helpers" not in run.stdout:
            print("git log subject missing")
            failed += 1

        empty = folder / "empty.md"
        empty.write_text("# Changelog\n\nNothing yet.\n", encoding="utf-8")
        run = run_tool(empty)
        if run.returncode != 4 or "no changes found yet" not in run.stdout:
            print("empty changelog was not refused plainly")
            print(run.stdout)
            print(run.returncode)
            failed += 1

        run = run_tool(folder / "missing.md")
        if run.returncode != 5 or "no changelog file found" not in run.stdout:
            print("missing changelog was not refused plainly")
            print(run.stdout)
            print(run.returncode)
            failed += 1

    if failed:
        return 1
    print("changelog tool in Roy summarises markdown and git log text")
    return 0


if __name__ == "__main__":
    sys.exit(main())

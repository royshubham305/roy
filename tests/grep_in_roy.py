#!/usr/bin/env python3
"""The grep tool written in Roy must report truly.

It builds a small folder with nested Roy files, a file that is
not Roy, and a hidden folder, then checks the plain report.
Missing word and missing folder must be refused plainly.
"""
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent


def run_tool(*args):
    return subprocess.run(
        [sys.executable, str(ROOT / "roy.py"), "run",
         str(ROOT / "tools" / "grep.roy"), "--", *args],
        capture_output=True, text=True, stdin=subprocess.DEVNULL,
        cwd=ROOT)


def main():
    failed = 0
    with tempfile.TemporaryDirectory() as tmp:
        base = pathlib.Path(tmp)
        (base / "main.roy").write_text(
            "set Score to 10\nsay Score\n")
        nested = base / "games"
        nested.mkdir()
        (nested / "quiz.roy").write_text(
            "# keep the score here\nsay \"done\"\n")
        (base / "notes.md").write_text("score in a note\n")
        hidden = base / ".hidden"
        hidden.mkdir()
        (hidden / "secret.roy").write_text("set score to 99\n")
        run = run_tool("score", str(base))
        out = run.stdout
        wanted = [
            "main.roy:1 set Score to 10",
            "main.roy:2 say Score",
            "quiz.roy:1 # keep the score here",
            "Found 3 matches in 2 files.",
            "Files read: 2",
        ]
        if run.returncode != 0:
            print("grep tool failed", run.returncode)
            print(out)
            print(run.stderr)
            failed += 1
        for line in wanted:
            if line not in out:
                print("missing or wrong line:", line)
                failed += 1
        if "notes.md" in out or "secret.roy" in out:
            print("ignored file was reported")
            failed += 1
        none = run_tool("zebra", str(base))
        if "No matches found." not in none.stdout:
            print("no match was not reported plainly")
            print(none.stdout)
            failed += 1
        no_word = run_tool()
        if no_word.returncode != 2 or "which word" not in no_word.stdout:
            print("missing word was not refused plainly")
            print(no_word.stdout)
            print(no_word.returncode)
            failed += 1
        bad = run_tool("score", str(base / "missing"))
        if bad.returncode != 5 or "no folder found" not in bad.stdout:
            print("missing folder was not refused plainly")
            print(bad.stdout)
            print(bad.returncode)
            failed += 1
    if failed:
        return 1
    print("grep tool in Roy reports truly")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""The todo scanner written in Roy must report truly.

It builds a small folder with nested notes, ignored files and
a hidden folder, then checks the plain report word by word.
A missing folder must be refused plainly.
"""
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
TODO = "TO" + "DO"
FIXME = "FIX" + "ME"


def run_tool(folder):
    return subprocess.run(
        [sys.executable, str(ROOT / "roy.py"), "run",
         str(ROOT / "tools" / "todo.roy"), "--", str(folder)],
        capture_output=True, text=True, stdin=subprocess.DEVNULL,
        cwd=ROOT)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        base = pathlib.Path(tmp)
        (base / "main.roy").write_text(
            "say \"hello\"\n# " + TODO + " add a name\n")
        nested = base / "notes"
        nested.mkdir()
        (nested / "plan.md").write_text(
            "Plan\n" + FIXME + " check the date\n")
        (base / "skip.bin").write_text(TODO + " ignored file kind\n")
        hidden = base / ".hidden"
        hidden.mkdir()
        (hidden / "secret.roy").write_text("# " + TODO + " hidden\n")
        (base / "clean.py").write_text("print('clean')\n")
        run = run_tool(base)
        out = run.stdout
        wanted = [
            "main.roy:2 " + TODO + " # " + TODO + " add a name",
            "plan.md:2 " + FIXME + " " + FIXME + " check the date",
            "Found 2 notes: 1 " + TODO + ", 1 " + FIXME + ".",
            "Files read: 3",
        ]
        failed = 0
        if run.returncode != 0:
            print("todo tool failed", run.returncode)
            print(out)
            print(run.stderr)
            failed += 1
        for line in wanted:
            if line not in out:
                print("missing or wrong line:", line)
                failed += 1
        if "ignored file kind" in out or "hidden" in out:
            print("ignored note was reported")
            failed += 1
        clean = base / "clean"
        clean.mkdir()
        (clean / "ok.roy").write_text("say \"ok\"\n")
        clean_run = run_tool(clean)
        if "No unfinished work notes found." not in clean_run.stdout:
            print("clean folder was not reported plainly")
            print(clean_run.stdout)
            failed += 1
        bad = run_tool(base / "missing")
        if bad.returncode != 5 or "no folder found" not in bad.stdout:
            print("missing folder was not refused plainly")
            print(bad.stdout)
            print(bad.returncode)
            failed += 1
        if failed:
            return 1
    print("todo scanner in Roy reports truly")
    return 0


if __name__ == "__main__":
    sys.exit(main())

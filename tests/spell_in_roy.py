#!/usr/bin/env python3
"""The spelling tool written in Roy must report truly.

It builds a small folder with typos, clean files, an ignored
file kind and a hidden folder, then checks the plain report.
A missing folder must be refused plainly.
"""
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent


def run_tool(folder):
    return subprocess.run(
        [sys.executable, str(ROOT / "roy.py"), "run",
         str(ROOT / "tools" / "spell.roy"), "--", str(folder)],
        capture_output=True, text=True, stdin=subprocess.DEVNULL,
        cwd=ROOT)


def main():
    failed = 0
    with tempfile.TemporaryDirectory() as tmp:
        base = pathlib.Path(tmp)
        (base / "main.roy").write_text(
            "# Teh birtday partty is tommorow\n"
            "say \"hello friend\"\n")
        nested = base / "notes"
        nested.mkdir()
        (nested / "plan.md").write_text(
            "Send teh invitiation to every guset.\n"
            "The address and calendar are correct.\n")
        (base / "skip.bin").write_text("teh ignored file kind\n")
        hidden = base / ".hidden"
        hidden.mkdir()
        (hidden / "secret.roy").write_text("# teh hidden\n")
        (base / "clean.py").write_text("print('clean')\n")
        run = run_tool(base)
        out = run.stdout
        wanted = [
            "main.roy:1 Teh should be The",
            "main.roy:1 birtday should be birthday",
            "main.roy:1 partty should be party",
            "main.roy:1 tommorow should be tomorrow",
            "plan.md:1 teh should be the",
            "plan.md:1 invitiation should be invitation",
            "plan.md:1 guset should be guest",
            "Found 7 spelling mistakes in 2 files.",
            "Files read: 3",
            "common typos only",
        ]
        if run.returncode != 0:
            print("spell tool failed", run.returncode)
            print(out)
            print(run.stderr)
            failed += 1
        for line in wanted:
            if line not in out:
                print("missing or wrong line:", line)
                failed += 1
        if "ignored file kind" in out or "hidden" in out:
            print("ignored typo was reported")
            failed += 1
        clean = base / "clean"
        clean.mkdir()
        (clean / "ok.roy").write_text("# the birthday party is tomorrow\n")
        clean_run = run_tool(clean)
        if "No common spelling mistakes found." not in clean_run.stdout:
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
    print("spelling tool in Roy reports truly")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""The duplicate finder written in Roy must report truly.

It builds known duplicate, unique, empty, nested and hidden files,
then checks groups, counts, extra bytes and the missing folder case.
"""
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent


def run_tool(folder):
    return subprocess.run(
        [sys.executable, str(ROOT / "roy.py"), "run",
         str(ROOT / "tools" / "dupes.roy"), "--", str(folder)],
        capture_output=True, text=True, stdin=subprocess.DEVNULL,
        cwd=ROOT)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        base = pathlib.Path(tmp)
        (base / "a.txt").write_text("same words\n" * 10)
        nested = base / "notes"
        nested.mkdir()
        (nested / "b.txt").write_text("same words\n" * 10)
        (base / "unique.txt").write_text("only here\n")
        (base / "empty1.txt").write_text("")
        (nested / "empty2.txt").write_text("")
        hidden = base / ".hidden"
        hidden.mkdir()
        (hidden / "secret.txt").write_text("same words\n" * 10)
        run = run_tool(base)
        out = run.stdout
        assert run.returncode == 0, out + run.stderr
        assert "Duplicate groups: 2" in out, out
        assert "Files in duplicate groups: 4" in out, out
        assert "Files checked: 5" in out, out
        assert "secret.txt" not in out, out
        assert "a.txt" in out and "b.txt" in out, out
        assert "empty1.txt" in out and "empty2.txt" in out, out
        assert "unique.txt" not in out, out
        assert "Extra copies use about 110 B (110 bytes)." in out, out
        assert "Nothing was deleted." in out, out
        missing = run_tool(base / "nope")
        assert missing.returncode == 5, missing.stdout
        assert "no folder found" in missing.stdout, missing.stdout
    print("duplicate finder in Roy matches real file content")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""The backup preview written in Roy must list truly and copy nothing.

It builds a small folder with known file sizes, a nested folder and
a hidden folder, then checks the file list, sizes, count and total.
The named backup folder must not be created, source files must stay
unchanged, an unknown flag must be refused plainly, and a missing
folder must be refused plainly.
"""
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent


def run_tool(*args):
    return subprocess.run(
        [sys.executable, str(ROOT / "roy.py"), "run",
         str(ROOT / "tools" / "backup.roy"), "--", *args],
        capture_output=True, text=True, stdin=subprocess.DEVNULL,
        cwd=ROOT)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        base = pathlib.Path(tmp) / "project"
        base.mkdir()
        (base / "main.roy").write_text("x" * 3000)
        (base / "notes.txt").write_text("y" * 10)
        nested = base / "lessons"
        nested.mkdir()
        (nested / "one.txt").write_text("z" * 500)
        hidden = base / ".hidden"
        hidden.mkdir()
        (hidden / "secret.txt").write_text("s" * 9999)
        destination = pathlib.Path(tmp) / "my-backup"
        run = run_tool(str(base), str(destination), "--preview")
        out = run.stdout
        assert run.returncode == 0, out + run.stderr
        assert "Backup preview for " + str(base) in out, out
        assert "Would copy to: " + str(destination) in out, out
        assert "2.9 KB" in out and "main.roy" in out, out
        assert "500 B" in out and "one.txt" in out, out
        assert "10 B" in out and "notes.txt" in out, out
        assert "secret.txt" not in out, out
        assert "Files counted: 3" in out, out
        assert "Total size: 3.4 KB (3510 bytes)" in out, out
        assert "Preview only. Nothing was copied" in out, out
        assert not destination.exists(), "preview created the backup folder"
        assert (base / "main.roy").read_text() == "x" * 3000
        refused = run_tool(str(base), str(destination), "--copy")
        assert refused.returncode == 2, refused.stdout + refused.stderr
        assert "preview only" in refused.stdout, refused.stdout
        assert not destination.exists(), "refused run created the backup folder"
        missing = run_tool(str(base / "nope"))
        assert missing.returncode == 5, missing.stdout
        assert "no folder found" in missing.stdout, missing.stdout
    print("backup preview in Roy lists truly and copies nothing")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""The size report written in Roy must report truly.

It builds a small folder with known file sizes, a nested folder
and a hidden folder, then checks largest first order, the count
and the total. A missing folder must be refused plainly.
"""
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent


def run_tool(folder):
    return subprocess.run(
        [sys.executable, str(ROOT / "roy.py"), "run",
         str(ROOT / "tools" / "size.roy"), "--", str(folder)],
        capture_output=True, text=True, stdin=subprocess.DEVNULL,
        cwd=ROOT)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        base = pathlib.Path(tmp)
        (base / "big.txt").write_text("x" * 3000)
        (base / "small.txt").write_text("y" * 10)
        nested = base / "notes"
        nested.mkdir()
        (nested / "mid.txt").write_text("z" * 500)
        hidden = base / ".hidden"
        hidden.mkdir()
        (hidden / "secret.txt").write_text("s" * 9999)
        run = run_tool(base)
        out = run.stdout
        assert run.returncode == 0, out + run.stderr
        lines = [line.strip() for line in out.splitlines() if line.strip()]
        assert lines[0] == "File sizes in " + str(base), out
        assert "big.txt" in lines[2] and "2.9 KB" in lines[2], out
        assert "mid.txt" in lines[3] and "500 B" in lines[3], out
        assert "small.txt" in lines[4] and "10 B" in lines[4], out
        assert "secret.txt" not in out, out
        assert "Files counted: 3" in out, out
        assert "Total size: 3.4 KB (3510 bytes)" in out, out
        missing = run_tool(base / "nope")
        assert missing.returncode == 5, missing.stdout
        assert "no folder found" in missing.stdout, missing.stdout
    print("size report in Roy matches real file sizes")


if __name__ == "__main__":
    main()

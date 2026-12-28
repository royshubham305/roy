#!/usr/bin/env python3
"""The hash tool written in Roy must report true SHA-256 values.

It builds a small folder with two same files, one different file
and a hidden folder, then checks the fingerprints against Python
hashlib, the counts, and a missing path refused plainly.
"""
import hashlib
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent


def run_tool(*paths):
    return subprocess.run(
        [sys.executable, str(ROOT / "roy.py"), "run",
         str(ROOT / "tools" / "hash.roy"), "--", *map(str, paths)],
        capture_output=True, text=True, stdin=subprocess.DEVNULL,
        cwd=ROOT)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        base = pathlib.Path(tmp)
        (base / "a.txt").write_text("hello roy")
        (base / "b.txt").write_text("hello roy")
        nested = base / "notes"
        nested.mkdir()
        (nested / "c.txt").write_text("different")
        hidden = base / ".hidden"
        hidden.mkdir()
        (hidden / "secret.txt").write_text("secret")
        run = run_tool(base)
        out = run.stdout
        assert run.returncode == 0, out + run.stderr
        hello = hashlib.sha256(b"hello roy").hexdigest()
        different = hashlib.sha256(b"different").hexdigest()
        assert hello in out, out
        assert different in out, out
        assert "secret.txt" not in out, out
        assert "Files hashed: 3" in out, out
        assert "Different fingerprints: 2" in out, out
        assert "same content as another file: 1" in out, out
        one = run_tool(base / "a.txt")
        assert one.returncode == 0, one.stdout + one.stderr
        assert "Files hashed: 1" in one.stdout, one.stdout
        missing = run_tool(base / "nope.txt")
        assert missing.returncode == 5, missing.stdout
        assert "no file found" in missing.stdout, missing.stdout
    print("hash tool in Roy matches real SHA-256 fingerprints")


if __name__ == "__main__":
    main()

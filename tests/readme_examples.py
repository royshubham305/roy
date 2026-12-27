"""Check every Roy example in README.md with roy check.

Run: python3 tests/readme_examples.py
A fragment that is not a whole program may be marked by putting
<!-- fragment --> on the line before its code fence.
"""
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
text = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
blocks = re.findall(r"(<!-- fragment -->\n)?```roy\n(.*?)```", text, re.S)
failed = 0
checked = 0
for fragment, code in blocks:
    if fragment:
        continue
    checked += 1
    with tempfile.NamedTemporaryFile("w", suffix=".roy", delete=False) as f:
        f.write(code)
        path = f.name
    proc = subprocess.run([sys.executable, os.path.join(ROOT, "roy.py"),
                           "check", path], capture_output=True, text=True)
    os.unlink(path)
    if proc.returncode != 0:
        failed += 1
        print("FAIL README example:\n" + code + proc.stdout + proc.stderr)
print(f"{checked} README Roy examples checked, {failed} failed")
sys.exit(1 if failed else 0)

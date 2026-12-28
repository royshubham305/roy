#!/usr/bin/env python3
"""The local link checker written in Roy, tools/links.roy.

A small Markdown folder holds a good link, a web link, an anchor,
a titled link, an image, a spaced file name and one broken link.
The tool must name only the broken one, count plainly, say web
links were not checked, and exit 1. A clean folder exits 0.
"""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run_tool(folder):
    return subprocess.run(
        [sys.executable, os.path.join(ROOT, "roy.py"), "run",
         os.path.join(ROOT, "tools", "links.roy"), "--", folder],
        capture_output=True, text=True, cwd=ROOT, timeout=120)


def main():
    ok = True
    with tempfile.TemporaryDirectory() as tmp:
        os.makedirs(os.path.join(tmp, "sub"))
        with open(os.path.join(tmp, "index.md"), "w") as fh:
            fh.write("# Hi\n[ok](sub/page.md) [web](https://example.com) "
                     "[anchor](#hi) [missing](nope.md) "
                     '[titled](sub/page.md "Title") ![img](pic.png)\n')
        with open(os.path.join(tmp, "sub", "page.md"), "w") as fh:
            fh.write("# Page\n[home](../index.md) [spaced](../my%20file.md)\n")
        open(os.path.join(tmp, "my file.md"), "w").close()
        open(os.path.join(tmp, "pic.png"), "w").close()
        tool = run_tool(tmp)
        print(tool.stdout.strip())
        for want in ("broken local link: nope.md",
                     "Broken local links: 1",
                     "Files read: 3, links seen: 7, "
                     "local links checked: 6, web links skipped: 1",
                     "Web links were not checked"):
            if want not in tool.stdout:
                print("missing:", want)
                ok = False
        if tool.returncode != 1:
            print("wanted exit 1, got", tool.returncode)
            ok = False
    with tempfile.TemporaryDirectory() as tmp:
        with open(os.path.join(tmp, "index.md"), "w") as fh:
            fh.write("# Hi\n[ok](other.md)\n")
        open(os.path.join(tmp, "other.md"), "w").close()
        tool = run_tool(tmp)
        print(tool.stdout.strip())
        if "No broken local links found." not in tool.stdout:
            ok = False
        if tool.returncode != 0:
            print("wanted exit 0, got", tool.returncode)
            ok = False
    print("links tool matches" if ok else "links tool differs")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

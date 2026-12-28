#!/usr/bin/env python3
"""The new project tool written in Roy must make a working starter.

It creates hello, helper, test, README and roy.toml files in a temp
folder. The hello program and its test must run. A second run with
the same name must refuse plainly and leave the files untouched.
"""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run_roy(args, cwd):
    return subprocess.run(
        [sys.executable, os.path.join(ROOT, "roy.py")] + args,
        capture_output=True, text=True, cwd=cwd, timeout=120)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        tool = run_roy(
            ["run", os.path.join(ROOT, "tools", "new.roy"), "--", "myapp"],
            tmp)
        project = os.path.join(tmp, "myapp")
        wanted = [
            "main.roy",
            os.path.join("lib", "helpers.roy"),
            os.path.join("tests", "main.roy"),
            "README.md",
            "roy.toml",
        ]
        made = [name for name in wanted
                if os.path.isfile(os.path.join(project, name))]
        hello = run_roy(["run", "main.roy"], project)
        tests = run_roy(["test", "tests"], project)
        before = open(os.path.join(project, "main.roy")).read()
        again = run_roy(
            ["run", os.path.join(ROOT, "tools", "new.roy"), "--", "myapp"],
            tmp)
        after = open(os.path.join(project, "main.roy")).read()
        bad = run_roy(
            ["run", os.path.join(ROOT, "tools", "new.roy"), "--", "9bad"],
            tmp)
        ok = (
            tool.returncode == 0
            and "created myapp/" in tool.stdout
            and made == wanted
            and hello.returncode == 0
            and "Welcome to myapp." in hello.stdout
            and "ROY!" in hello.stdout
            and tests.returncode == 0
            and "1 passed, 0 failed" in tests.stdout
            and again.returncode == 1
            and "already exists" in again.stdout
            and "choose another name" in again.stdout
            and before == after
            and bad.returncode == 1
            and "is not a project name" in bad.stdout
        )
        print(tool.stdout.strip())
        print(hello.stdout.strip())
        print(tests.stdout.strip())
        print(again.stdout.strip())
        print(bad.stdout.strip())
        print("new tool matches" if ok else "new tool differs")
        return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

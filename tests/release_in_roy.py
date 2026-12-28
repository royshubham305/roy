#!/usr/bin/env python3
"""The release notes tool in Roy reads only unreleased changes."""
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent


def run_tool(*args):
    return subprocess.run(
        [sys.executable, str(ROOT / "roy.py"), "run",
         str(ROOT / "tools" / "release.roy"), "--", *map(str, args)],
        capture_output=True, text=True, stdin=subprocess.DEVNULL,
        cwd=ROOT)


def main():
    failed = 0
    with tempfile.TemporaryDirectory() as tmp:
        folder = pathlib.Path(tmp)
        changes = folder / "CHANGELOG.md"
        changes.write_text(
            "# Changelog\n\n"
            "## Unreleased local rounds\n\n"
            "- Garden helpers in plain words\n"
            "- Release notes tool written in Roy,\n"
            "  reading only this section\n\n"
            "## Roy 0.44\n\n"
            "- Old release change\n",
            encoding="utf-8")
        run = run_tool(changes, "Roy next")
        wanted = [
            "Roy next notes in plain words",
            "from: Unreleased local rounds",
            "status: local work, not pushed and not in a download yet",
            "changes: 2",
            "- Garden helpers in plain words",
            "- Release notes tool written in Roy, reading only this section",
            "Before release: run the full checks",
        ]
        if run.returncode != 0:
            print("release notes failed")
            print(run.stdout)
            print(run.stderr)
            failed += 1
        for line in wanted:
            if line not in run.stdout:
                print("missing line:", line)
                failed += 1
        if "Old release change" in run.stdout:
            print("old release change leaked into notes")
            failed += 1

        no_section = folder / "no-section.md"
        no_section.write_text("# Changelog\n\n## Roy 0.44\n\n- Old\n",
                              encoding="utf-8")
        run = run_tool(no_section)
        if run.returncode != 4 or "no unreleased section found" not in run.stdout:
            print("missing unreleased section was not refused plainly")
            print(run.stdout, run.returncode)
            failed += 1

        empty = folder / "empty.md"
        empty.write_text("# Changelog\n\n## Unreleased\n\nNothing yet.\n",
                         encoding="utf-8")
        run = run_tool(empty)
        if run.returncode != 4 or "has no changes yet" not in run.stdout:
            print("empty unreleased section was not refused plainly")
            print(run.stdout, run.returncode)
            failed += 1

        run = run_tool(folder / "missing.md")
        if run.returncode != 5 or "no changelog file found" not in run.stdout:
            print("missing changelog was not refused plainly")
            print(run.stdout, run.returncode)
            failed += 1

    if failed:
        return 1
    print("release tool in Roy reads unreleased notes plainly")
    return 0


if __name__ == "__main__":
    sys.exit(main())

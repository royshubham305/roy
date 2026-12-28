#!/usr/bin/env python3
"""Every VS Code snippet must expand to clean Roy.

The audit reads editors/vscode/snippets/roy.json, checks names,
prefixes and descriptions, expands placeholders with their
default words, mirrors repeated placeholders, removes the final
cursor mark, then runs roy check on every expanded program.
Temporary files sit in the project root while checking, so
snippet imports such as lib/space.roy resolve exactly as a
learner would write them. They are always removed afterwards.
"""
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SNIPPETS = ROOT / "editors" / "vscode" / "snippets" / "roy.json"


def expand(body):
    text = "\n".join(body) if isinstance(body, list) else body
    defaults = {}

    def choice(match):
        number, options = match.group(1), match.group(2)
        value = options.split(",")[0]
        defaults[number] = value
        return value

    text = re.sub(r"\$\{(\d+)\|([^}]*)\|\}", choice, text)

    def placeholder(match):
        number, value = match.group(1), match.group(2)
        defaults[number] = value
        return value

    text = re.sub(r"\$\{(\d+):([^}]*)\}", placeholder, text)
    text = re.sub(r"\$\{(\d+)\}",
                  lambda match: defaults.get(match.group(1), ""), text)
    text = re.sub(r"\$(\d+)",
                  lambda match: defaults.get(match.group(1), ""), text)
    return text.rstrip() + "\n"


def main():
    try:
        snippets = json.loads(SNIPPETS.read_text(encoding="utf-8"))
    except Exception as error:
        print("snippets audit failed: cannot read snippet JSON")
        print(error)
        return 1

    problems = []
    prefixes = {}
    for name, snippet in snippets.items():
        prefix = snippet.get("prefix")
        if isinstance(prefix, list):
            names = prefix
        else:
            names = [prefix]
        if not names or not all(isinstance(item, str) and item
                                for item in names):
            problems.append(name + ": missing prefix")
        for item in names:
            if item in prefixes:
                problems.append(name + ": prefix " + str(item) +
                                " also used by " + prefixes[item])
            prefixes[item] = name
        if not snippet.get("description"):
            problems.append(name + ": missing description")
        body = snippet.get("body")
        if not isinstance(body, (str, list)) or not body:
            problems.append(name + ": missing body")

    checked = 0
    temp_files = []
    try:
        for index, (name, snippet) in enumerate(snippets.items(), 1):
            slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
            path = ROOT / (".snippet-audit-" + str(index) + "-" +
                           slug + ".roy")
            temp_files.append(path)
            path.write_text(expand(snippet.get("body", "")),
                            encoding="utf-8")
            run = subprocess.run(
                [sys.executable, str(ROOT / "roy.py"), "check",
                 str(path)],
                capture_output=True, text=True,
                stdin=subprocess.DEVNULL, cwd=ROOT)
            checked += 1
            if run.returncode != 0:
                problems.append(name + ": expanded snippet is not clean")
                print(run.stdout)
                print(run.stderr)
    finally:
        for path in temp_files:
            try:
                path.unlink()
            except FileNotFoundError:
                pass

    if problems:
        for problem in problems:
            print("FAIL " + problem)
        print("snippets audit: " + str(len(problems)) + " problems")
        return 1
    print("snippets audit: " + str(checked) +
          " snippets expanded and passed roy check")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Docs claims must match the code, checked from the code itself.

Truth comes from roy api --json, the lib folder, the tests folder
and roy.py VERSION. README, SPEC, AGENTS, the language card and the
agent skill are then checked for stale counts, stale version links
and local links that point at missing files. Historical version
mentions inside SPEC are history and are not checked.
"""
import glob
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(name):
    with open(os.path.join(ROOT, name), encoding="utf-8") as fh:
        return fh.read()


def main():
    api = json.loads(subprocess.run(
        [sys.executable, os.path.join(ROOT, "roy.py"), "api", "--json"],
        capture_output=True, text=True, cwd=ROOT, timeout=120).stdout)
    builtins = len(api["builtins"])
    lib_files = sorted(glob.glob(os.path.join(ROOT, "lib", "*.roy")))
    module_counts = {}
    for path in lib_files:
        with open(path, encoding="utf-8") as fh:
            module_counts[os.path.basename(path)[:-4]] = len(
                re.findall(r"^def ", fh.read(), re.M))
    library = sum(module_counts.values())
    modules = len(lib_files)
    suites = len(glob.glob(os.path.join(ROOT, "tests", "*.roy")))
    version_match = re.search(r'VERSION = "Roy ([0-9.]+)', read("roy.py"))
    version = version_match.group(1)

    docs = {
        "README.md": read("README.md"),
        "SPEC.md": read("SPEC.md"),
        "AGENTS.md": read("AGENTS.md"),
        "skills/roy/SKILL.md": read("skills/roy/SKILL.md"),
    }
    card = subprocess.run(
        [sys.executable, os.path.join(ROOT, "roy.py"), "prompt"],
        capture_output=True, text=True, cwd=ROOT, timeout=120).stdout
    docs["language card"] = card

    problems = []

    def expect(name, pattern, wanted, label):
        for found in re.findall(pattern, docs[name]):
            if int(found) != wanted:
                problems.append(
                    f"{name}: {label} says {found}, code says {wanted}")

    for name in docs:
        expect(name, r"(\d+) library functions", library, "library count")
        expect(name, r"all (\d+) builtins", builtins, "builtin count")
        expect(name, r"(\d+) builtins and \d+ library", builtins, "builtin count")
        expect(name, r"lib/`, (\d+) functions", library, "library count")
        expect(name, r"(\d+) test suites", suites, "test suite count")
        expect(name, r"across (\d+) modules", modules, "module count")
        expect(name, r"whole surface, (\d+) names", builtins + library, "surface count")
        for total, b, lib in re.findall(
                r"(\d+) implemented.*?(\d+) builtins \+ (\d+) in", docs[name]):
            if int(total) != builtins + library or int(b) != builtins \
                    or int(lib) != library:
                problems.append(
                    f"{name}: total surface says {total} ({b} + {lib}), "
                    f"code says {builtins + library} ({builtins} + {library})")

    for found in re.findall(r"releases/tag/v([0-9.]+)", docs["README.md"]):
        if found != version:
            problems.append(
                f"README.md: release link v{found}, code version {version}")
    if f"(v{version})" not in card:
        problems.append(f"language card: no Roy {version} header")

    for module, count in module_counts.items():
        line = re.search(r'import "lib/' + module + r'\.roy"\s+(\d+)', card)
        if line and int(line.group(1)) != count:
            problems.append(
                f"language card: {module} says {line.group(1)} helpers, "
                f"code says {count}")

    for name in ("README.md", "SPEC.md"):
        for target in re.findall(r"\]\(([^)]+)\)", docs[name]):
            if target.startswith(("http", "#", "mailto:")):
                continue
            path = target.split("#")[0]
            if path and not os.path.exists(os.path.join(ROOT, path)):
                problems.append(f"{name}: local link {target} is missing")

    print(f"truth: {builtins} builtins, {library} library functions in "
          f"{modules} modules, {suites} test suites, Roy {version}")
    if problems:
        for problem in problems:
            print("FAIL " + problem)
        print(f"docs audit: {len(problems)} stale claims")
        return 1
    print("docs audit: every checked claim matches the code")
    return 0


if __name__ == "__main__":
    sys.exit(main())

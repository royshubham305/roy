"""Score candidate Roy answers for the AI friendly tasks round 6.

Usage: python tests/ai_tasks5/run.py [answers_folder]
Each answer is a file named by task id, like 01.roy, in the folder.
A run task passes when the program prints exactly the expected text.
A contains task passes when the printed text holds every wanted piece.
A website task passes when roy web builds a site whose files together
hold every wanted piece.
Answers run in a clean project folder holding lib and the greet
package, so import "lib/charts.roy" and import "pkg:greet" work the
way the language card describes a project.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.dirname(os.path.dirname(here))
answers = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "answers")
tasks = json.load(open(os.path.join(here, "tasks.json")))


def run_answer(task, path):
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copytree(os.path.join(root, "lib"), os.path.join(tmp, "lib"))
        shutil.copytree(os.path.join(root, "tests", "roy_packages"),
                        os.path.join(tmp, "roy_packages"))
        work = os.path.join(tmp, task["id"] + ".roy")
        shutil.copy(path, work)
        if task["kind"] == "website":
            source = open(work, encoding="utf-8").read()
            missing_src = [w for w in task.get("source_contains", [])
                           if w not in source]
            if missing_src:
                return False, "source is missing: " + ", ".join(missing_src)
            r = subprocess.run(
                [sys.executable, os.path.join(root, "roy.py"), "web", work],
                capture_output=True, text=True, timeout=60, cwd=tmp,
                stdin=subprocess.DEVNULL)
            if r.returncode != 0:
                return False, (r.stderr.strip().splitlines()
                               or ["website build failed"])[0]
            built = ""
            for dirpath, _dirs, files in os.walk(tmp):
                if "lib" in dirpath or "roy_packages" in dirpath:
                    continue
                for name in files:
                    if name.endswith((".html", ".css", ".js")):
                        built += open(os.path.join(dirpath, name),
                                      encoding="utf-8").read()
            missing = [w for w in task["contains"] if w not in built]
            if missing:
                return False, "built site is missing: " + ", ".join(missing)
            return True, ""
        r = subprocess.run(
            [sys.executable, os.path.join(root, "roy.py"), "run", work],
            capture_output=True, text=True, timeout=60, cwd=tmp,
            input=task.get("stdin", ""))
        if r.returncode != 0:
            return False, (r.stderr.strip().splitlines()
                           or ["run failed"])[0]
        if task["kind"] == "contains":
            missing = [w for w in task["contains"] if w not in r.stdout]
            if missing:
                return False, "output is missing: " + ", ".join(missing)
            return True, ""
        if r.stdout == task["expect"]:
            return True, ""
        return False, "wrong output: " + repr(r.stdout)


passed, failed = 0, []
for t in tasks:
    path = os.path.join(answers, t["id"] + ".roy")
    if not os.path.exists(path):
        failed.append((t["id"], "missing answer"))
        continue
    try:
        ok, why = run_answer(t, path)
    except subprocess.TimeoutExpired:
        ok, why = False, "timed out"
    if ok:
        passed += 1
    else:
        failed.append((t["id"], why))
print(f"AI tasks round 6: {passed} of {len(tasks)} passed first try")
for tid, why in failed:
    print(f"  fail {tid}: {why}")
sys.exit(0 if not failed else 1)

"""Score candidate Roy answers for the AI friendly tasks.

Usage: python tests/ai_tasks/run.py [answers_folder]
Each answer is a file named by task id, like 01.roy, in the folder.
A task passes when the program runs and prints exactly the expected text.
"""
import json, os, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.dirname(os.path.dirname(here))
answers = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "answers")
tasks = json.load(open(os.path.join(here, "tasks.json")))
passed, failed = 0, []
for t in tasks:
    path = os.path.join(answers, t["id"] + ".roy")
    if not os.path.exists(path):
        failed.append((t["id"], "missing answer")); continue
    r = subprocess.run([sys.executable, os.path.join(root, "roy.py"), "run", path],
                       capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
    if r.returncode == 0 and r.stdout == t["expect"]:
        passed += 1
    else:
        why = (r.stderr.strip().splitlines() or ["wrong output: " + repr(r.stdout)])[0]
        failed.append((t["id"], why))
print(f"AI tasks: {passed} of {len(tasks)} passed first try")
for tid, why in failed:
    print(f"  fail {tid}: {why}")
sys.exit(0 if not failed else 1)

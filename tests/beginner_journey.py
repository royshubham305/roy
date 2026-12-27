"""Beginner journey: what a 12 to 15 learner does with no help.
Run: python tests/beginner_journey.py"""
import subprocess, tempfile, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails = []
def run(src, inp=""):
    with tempfile.NamedTemporaryFile("w", suffix=".roy", delete=False, dir="/tmp") as f:
        f.write(src); p = f.name
    r = subprocess.run([sys.executable, "roy.py", "run", p], input=inp,
                       capture_output=True, text=True, timeout=60, cwd=ROOT)
    return r.returncode, r.stdout, r.stderr
def check(name, src, want_out=None, inp="", want_rc=0, err_has=None):
    rc, out, err = run(src, inp)
    ok = rc == want_rc and (want_out is None or want_out in out) and (err_has is None or err_has in err)
    print(("ok  " if ok else "FAIL"), name)
    if not ok: fails.append((name, rc, out, err))
check("first program", 'say "hello"\n', "hello")
check("remember and say", 'set name to "Asha"\nsay "hi {name}"\n', "hi Asha")
check("ask number reasks", 'set age to ask number "age? "\nsay age\n', "15", inp="abc\n15\n")
check("decide", 'set x to 2\nif x is 1: say "one"\nor if x is 2: say "two"\notherwise: say "other"\n', "two")
check("repeat list", 'for each fruit in ["apple", "mango"]:\n    say fruit\n', "mango")
check("count words", 'for i in 1 to 3:\n    say i\n', "3")
check("score game", 'set score to 0\ndef win():\n    change score to score + 10\nwin()\nwin()\nsay score\n', "20")
check("promise holds", 'def greet(name: str) -> str:\n    promise name is not empty\n    give back "hi " + name\nsay greet("Asha")\n', "hi Asha")
check("promise breaks plain", 'def greet(name: str) -> str:\n    promise name is not empty\n    give back "hi " + name\nsay greet("")\n', want_rc=1, err_has="a promise broke")
check("mistake quotes", 'say hello\n', want_rc=1, err_has="use quotes")
check("mistake typo", 'sya "hi"\n', want_rc=1, err_has="did you mean")
check("power hint", 'say 2 ** 3\n', want_rc=1, err_has="pow(2, 3)")
check("index plain", 'set xs to [1, 2]\nsay xs[5]\n', want_rc=1, err_has="has no item 5")
check("yes or no reasks", 'set ok to ask yes or no "ok? "\nsay ok\n', "true", inp="maybe\nyes\n")
check("sqrt plain", 'say sqrt(-1)\n', want_rc=1, err_has="below zero")
check("sort say plain", 'say sort([3, 1])\n', want_rc=1, err_has="gives back nothing")
check("add to list plain", 'set xs to [1, 2]\nadd 3 to xs\n', want_rc=1, err_has="push(xs")
# lessons and tracks exist
r = subprocess.run([sys.executable, "roy.py", "learn"], capture_output=True, text=True, cwd=ROOT)
for word in ("START", "BUILD", "EXPERT"):
    print(("ok  " if word in r.stdout else "FAIL"), "learn track", word)
    if word not in r.stdout: fails.append(("learn " + word, r.returncode, r.stdout, r.stderr))
# two page website builds with photo and colours
site = ('create a website called MySite\nadd a homepage\nadd a heading "Home"\n'
        'add a photo "me.jpg" saying "A photo of me"\nmake the background cream\n'
        'add a contact page\nadd a heading "Contact"\nstart the website\n')
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, "site.roy"); open(p, "w").write(site)
    r = subprocess.run([sys.executable, os.path.join(ROOT, "roy.py"), "web", p], capture_output=True, text=True, cwd=d, timeout=60)
    html = ""
    for base, _, files in os.walk(d):
        for fn in files:
            if fn.endswith(".html"): html += open(os.path.join(base, fn)).read()
    ok = "me.jpg" in html and "Contact" in html
    print(("ok  " if ok else "FAIL"), "two page website")
    if not ok: fails.append(("website", r.returncode, r.stdout + html[:400], r.stderr))
print(f"{'FAILURES: ' + str(len(fails)) if fails else 'beginner journey all passed'}")
for f in fails: print(f)
sys.exit(1 if fails else 0)

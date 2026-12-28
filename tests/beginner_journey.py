"""Beginner journey: what a 12 to 15 learner does with no help.
Run: python tests/beginner_journey.py"""
import subprocess, tempfile, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails = []
def run(src, inp=""):
    with tempfile.NamedTemporaryFile("w", suffix=".roy", delete=False, encoding="utf-8") as f:
        f.write(src); p = f.name
    r = subprocess.run([sys.executable, "roy.py", "run", p], input=inp,
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60, cwd=ROOT)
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
check("append works", 'set xs to [1, 2]\nappend(xs, 3)\nsay xs\n', "[1,2,3]")
check("input works", 'set name to input("name? ")\nsay name\n', "Ada", inp="Ada\n")
check("ask name plain", 'ask name\n', want_rc=1, err_has='set name to ask "your name? "')
check("in list and text", 'if 2 in [1, 2, 3]: say "list"\nif "ell" in "hello": say "text"\n', "text")
check("mod word", 'say 7 mod 3\n', "1")
check("slash note", '// a note\nsay "hi"\nsay 7 // 2\n', "3")
check("school maths words", 'say half of 10\nsay double 5\nsay square of 5\nsay 50% of 200\nsay 3 x 4\nsay 8 ÷ 2\n', "100")
check("list words", 'set xs to [7, 8, 9]\nsay first of xs\nsay last of xs\nsay count of xs\nremove 8 from xs\nsay xs\n', "[7,9]")
check("empty and between", 'set xs to []\nset age to 13\nif xs is empty: say "none"\nif age is between 12 and 15: say "teen"\n', "teen")
check("capital words", 'SET x to 5\nSay x\n', "5")
check("repeat short", 'repeat 2:\n    say "hi"\n', "hi")
check("repeat one time", 'repeat 1 time:\n    say "once"\n', "once")
check("age chain", 'set age to 13\nif age >= 12 and <= 15: say "teen"\n', "teen")
# lessons and tracks exist
r = subprocess.run([sys.executable, "roy.py", "learn"], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT)
for word in ("START", "BUILD", "EXPERT"):
    print(("ok  " if word in r.stdout else "FAIL"), "learn track", word)
    if word not in r.stdout: fails.append(("learn " + word, r.returncode, r.stdout, r.stderr))
# two page website builds with photo and colours
site = ('create a website called MySite\nadd a homepage\nadd a heading "Home"\n'
        'add a photo "me.jpg" saying "A photo of me"\nmake the background cream\n'
        'add a contact page\nadd a heading "Contact"\nstart the website\n')
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, "site.roy"); open(p, "w", encoding="utf-8").write(site)
    r = subprocess.run([sys.executable, os.path.join(ROOT, "roy.py"), "web", p], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=d, timeout=60)
    html = ""
    for base, _, files in os.walk(d):
        for fn in files:
            if fn.endswith(".html"): html += open(os.path.join(base, fn), encoding="utf-8", errors="replace").read()
    ok = "me.jpg" in html and "Contact" in html
    print(("ok  " if ok else "FAIL"), "two page website")
    if not ok: fails.append(("website", r.returncode, r.stdout + html[:400], r.stderr))
site2 = ('create a website called MySite\nadd a homepage\n'
         'add a big heading "Hi"\nadd a picture "me.jpg"\n'
         'start the website\n')
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, "site.roy"); open(p, "w", encoding="utf-8").write(site2)
    r = subprocess.run([sys.executable, os.path.join(ROOT, "roy.py"), "web", p], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=d, timeout=60)
    html = ""
    for base, _, files in os.walk(d):
        for fn in files:
            if fn.endswith(".html"): html += open(os.path.join(base, fn), encoding="utf-8", errors="replace").read()
    ok = "<h1>Hi</h1>" in html and "me.jpg" in html
    print(("ok  " if ok else "FAIL"), "picture and big heading")
    if not ok: fails.append(("website aliases", r.returncode, r.stdout + html[:400], r.stderr))
# harder combined project: marks, chart, game, garden and website together
with tempfile.TemporaryDirectory() as d:
    chart_path = os.path.join(d, "marks.svg").replace(os.sep, "/")
    root_fwd = ROOT.replace(os.sep, "/")
    project = (
        f'import "{root_fwd}/lib/school.roy"\n'
        f'import "{root_fwd}/lib/charts.roy"\n'
        f'import "{root_fwd}/lib/game.roy"\n'
        f'import "{root_fwd}/lib/garden.roy"\n'
        'set subjects to ["Maths", "English", "Science"]\n'
        'set marks to [72, 85, 64]\n'
        'say "Total", total_marks(marks)\n'
        'say "Grade", grade_for(marks_percentage(marks, 100.0))\n'
        'say "Best", best_subject(subjects, marks)\n'
        f'say save_bar_chart(marks, "My marks", "{chart_path}")\n'
        'seed(42)\n'
        'say "Dice", roll_dice(6)\n'
        'set board to new_scoreboard()\n'
        'add_points(board, "Asha", 9)\n'
        'add_points(board, "Ravi", 6)\n'
        'say "Winner", winner(board)\n'
        'say garden_summary("Tomato", 3, 3, 8.0)\n'
    )
    main_path = os.path.join(d, "main.roy")
    open(main_path, "w", encoding="utf-8").write(project)
    r = subprocess.run([sys.executable, os.path.join(ROOT, "roy.py"), "run", main_path],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=d, timeout=60)
    chart = open(chart_path, encoding="utf-8", errors="replace").read() if os.path.exists(chart_path) else ""
    site = (
        'create a website called MyProject\n'
        'add a homepage\n'
        'add a big heading "My marks and game"\n'
        'add a list "Maths 72", "English 85", "Science 64"\n'
        'make the background cream\n'
        'add a results page\n'
        'add a heading "Results"\n'
        'add a card "Dice game", "Asha won with 9 points."\n'
        'add a paragraph "Tomato needs a soil check today."\n'
        'start the website\n'
    )
    site_path = os.path.join(d, "site.roy")
    open(site_path, "w", encoding="utf-8").write(site)
    web = subprocess.run([sys.executable, os.path.join(ROOT, "roy.py"), "web", site_path],
                         capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=d, timeout=60)
    html = ""
    for base, _, files in os.walk(d):
        for fn in files:
            if fn.endswith(".html"):
                html += open(os.path.join(base, fn), encoding="utf-8", errors="replace").read()
    ok = (
        r.returncode == 0
        and "Total 221" in r.stdout
        and "Grade B" in r.stdout
        and "Best English" in r.stdout
        and "Dice 5" in r.stdout
        and "Winner Asha" in r.stdout
        and "check the soil" in r.stdout
        and "My marks" in chart
        and web.returncode == 0
        and "My marks and game" in html
        and "English 85" in html
        and "Asha won with 9 points" in html
    )
    print(("ok  " if ok else "FAIL"), "combined marks chart website game project")
    if not ok:
        fails.append(("combined project", r.returncode, r.stdout + chart[:400] + html[:400],
                      r.stderr + web.stderr))
print(f"{'FAILURES: ' + str(len(fails)) if fails else 'beginner journey all passed'}")
for f in fails: print(f)
sys.exit(1 if fails else 0)

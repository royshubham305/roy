"""Website language tests: run with `python3 tests/website/run.py`.

For every valid website program it builds the site with `roy web` and
diffs the three files against the golden copies in golden/. For every
bad_*.roy program it runs `roy check` and wants exactly one failure
with the expected error text. A golden file is refreshed by hand after
a deliberate generator change, never by this script.
"""

import difflib
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ROY = os.path.join(ROOT, "roy.py")

VALID = {
    "portfolio.roy": "golden/portfolio",
    "simple.roy": "golden/simple",
    "pages.roy": "golden/pages",
    "rich.roy": "golden/rich",
    "kids.roy": "golden/kids",
}

BAD = {
    "bad_after_start.roy": "`start the website` goes last",
    "bad_dup_create.roy": "there is already a website called 'First'",
    "bad_dup_page.roy": "there is already a page called 'home'",
    "bad_mixed.roy": "a website file holds website lines only",
    "bad_no_create.roy": "needs a website first",
    "bad_no_page.roy": "add a heading needs a page first",
    "bad_no_start.roy": "the website never starts",
    "bad_open_top.roy": "only goes inside a when",
    "bad_style_no_heading.roy": "there is no heading to style yet",
    "bad_unknown_button.roy": "there is no button called 'missing'",
    "bad_unknown_page.roy": "there is no page called 'nowhere'",
    "bad_empty_page.roy": "the contact page is empty",
    "bad_unknown_line.roy": "on a website Roy can",
    "bad_colour.roy": "Roy does not know the colour 'sparkly'",
    "bad_email.roy": "an email line needs a mail address",
}


def run_roy(args, cwd=None):
    proc = subprocess.run([sys.executable, ROY] + args,
                          capture_output=True, text=True, cwd=cwd)
    return proc.returncode, proc.stdout + proc.stderr


def main():
    failed = 0
    for name, golden_dir in VALID.items():
        path = os.path.join(HERE, name)
        code, out = run_roy(["check", path])
        if code != 0:
            print(f"FAIL {name}: roy check failed\n{out}")
            failed += 1
            continue
        with tempfile.TemporaryDirectory() as tmp:
            # roy web writes the site next to the .roy file, so the file
            # is copied into the temp dir first and built there.
            import shutil
            work = os.path.join(tmp, name)
            shutil.copy(path, work)
            code, out = run_roy(["web", work], cwd=tmp)
            if code != 0:
                print(f"FAIL {name}: roy web failed\n{out}")
                failed += 1
                continue
            built = [d for d in os.listdir(tmp)
                     if os.path.isdir(os.path.join(tmp, d))][0]
            for fname in ("index.html", "style.css", "script.js"):
                got = open(os.path.join(tmp, built, fname),
                           encoding="utf-8").read()
                want = open(os.path.join(HERE, golden_dir, fname),
                            encoding="utf-8").read()
                if got != want:
                    diff = "".join(difflib.unified_diff(
                        want.splitlines(keepends=True),
                        got.splitlines(keepends=True),
                        fromfile=f"golden/{fname}", tofile=f"built/{fname}"))
                    print(f"FAIL {name} {fname}: differs from golden\n{diff}")
                    failed += 1
        if failed == 0:
            print(f"ok   {name}")
    for name, fragment in BAD.items():
        path = os.path.join(HERE, name)
        code, out = run_roy(["check", path])
        if code == 0:
            print(f"FAIL {name}: roy check passed, wanted a failure")
            failed += 1
        elif fragment not in out:
            print(f"FAIL {name}: wanted {fragment!r} in\n{out}")
            failed += 1
        else:
            print(f"ok   {name}")
    if failed:
        print(f"{failed} website test(s) failed")
        return 1
    print("all website tests passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())

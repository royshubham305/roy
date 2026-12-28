#!/usr/bin/env python3
"""Build every website example and check the outputs plainly.

Gallery sites in examples/gallery and the valid website programs
in tests/website are built with roy web in a temp folder. Each
build must give index.html, style.css and script.js, all with
real content, at least one page section, a heading in the page,
and no undefined text. Gallery sites must have two pages or more
and their main heading must reach the page.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def build(path, tmp):
    work = os.path.join(tmp, os.path.basename(path))
    shutil.copy(path, work)
    proc = subprocess.run(
        [sys.executable, os.path.join(ROOT, "roy.py"), "web", work],
        capture_output=True, text=True, cwd=tmp, timeout=120)
    if proc.returncode != 0:
        return None, proc.stdout + proc.stderr
    built = [d for d in os.listdir(tmp)
             if os.path.isdir(os.path.join(tmp, d))]
    if len(built) != 1:
        return None, f"wanted one built folder, got {built}"
    return os.path.join(tmp, built[0]), ""


def check_site(path, gallery):
    name = os.path.relpath(path, ROOT)
    with tempfile.TemporaryDirectory() as tmp:
        folder, error = build(path, tmp)
        if folder is None:
            print(f"FAIL {name}: {error.strip()}")
            return False
        ok = True
        texts = {}
        for fname in ("index.html", "style.css", "script.js"):
            fpath = os.path.join(folder, fname)
            if not os.path.isfile(fpath):
                print(f"FAIL {name}: missing {fname}")
                ok = False
                continue
            texts[fname] = open(fpath, encoding="utf-8").read()
            if len(texts[fname].strip()) == 0:
                print(f"FAIL {name}: empty {fname}")
                ok = False
        if not ok:
            return False
        index = texts["index.html"]
        pages = index.count('class="page"')
        if pages < 1:
            print(f"FAIL {name}: no page section")
            ok = False
        if gallery and pages < 2:
            print(f"FAIL {name}: gallery site wants 2 pages, got {pages}")
            ok = False
        if not re.search(r"<h1[ >]", index):
            print(f"FAIL {name}: no heading in page")
            ok = False
        if "undefined" in index or "undefined" in texts["script.js"]:
            print(f"FAIL {name}: undefined in output")
            ok = False
        if 'href="style.css"' not in index:
            print(f"FAIL {name}: page does not load style.css")
            ok = False
        if 'src="script.js"' not in index:
            print(f"FAIL {name}: page does not load script.js")
            ok = False
        if gallery:
            source = open(path, encoding="utf-8").read()
            match = re.search(r'add a heading "([^"]+)"', source)
            if match and match.group(1) not in index:
                print(f"FAIL {name}: heading {match.group(1)!r} missing")
                ok = False
        if ok:
            print(f"ok   {name} ({pages} pages)")
        return ok


def main():
    gallery_dir = os.path.join(ROOT, "examples", "gallery")
    gallery = sorted(os.path.join(gallery_dir, name)
                     for name in os.listdir(gallery_dir)
                     if name.endswith(".roy"))
    website_dir = os.path.join(ROOT, "tests", "website")
    valid = [os.path.join(website_dir, name) for name in
             ("simple.roy", "pages.roy", "portfolio.roy",
              "rich.roy", "kids.roy")]
    failed = 0
    for path in gallery:
        if not check_site(path, gallery=True):
            failed += 1
    for path in valid:
        if not check_site(path, gallery=False):
            failed += 1
    total = len(gallery) + len(valid)
    if failed:
        print(f"{failed} of {total} website examples failed")
        return 1
    print(f"all {total} website examples built and checked")
    return 0


if __name__ == "__main__":
    sys.exit(main())

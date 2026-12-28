#!/usr/bin/env python3
"""The formatter written in Roy must match the Python formatter.

Each messy program is formatted by tools/fmt.roy, built as a binary,
and by format_source in roy.py. Outputs must match word for word.
"""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import roy  # noqa: E402

CASES = [
    'set   x=1+2*3\nsay x\n',
    'def greet(name: str)->str:\n        promise name is not empty\n        return "hello "+name\n',
    'set score to 0\ndef win():\n    change score to score+10\nwin( )\nsay score\n',
    'set person={"name":"Asha","age":12}\nsay person[ "name" ]\n',
    'set xs=[1,2,3]\nsay xs[0:2],len(xs)\n',
    'set x=-5\nset y=10- -3\nsay x,y\n',
    'say "hi {name} and {len(xs)}"\nsay f"a {x}"\n',
    'set page=link:example.com/path\nsay page\n',
    '# a comment\n\n\nsay "hi"   # trailing\n',
    'if x==1:\n        say "one"\nelif x==2:\n        say "two"\nelse:\n        say "many"\n',
    'set doubled=map(xs,x=>x*2)\nsay doubled\n',
    "set story='''\n  keep   this\n    exactly\n'''\nsay story\n",
    'create a website called Shop\nadd a homepage\nadd a heading "Welcome"\nmake the background cream\n',
    'set ok=x>=1 and y<=2 or not ready\nsay ok\n',
    'for i in range( 10 ):\n    say i\n',
    'set price=3.50\nsay price*2\n',
]


def main():
    with tempfile.TemporaryDirectory() as tmp:
        binary = os.path.join(tmp, "roy-fmt")
        build = subprocess.run(
            [sys.executable, os.path.join(ROOT, "roy.py"), "build",
             os.path.join(ROOT, "tools", "fmt.roy"), "-o", binary],
            capture_output=True, text=True)
        if build.returncode:
            print(build.stdout)
            print(build.stderr)
            return 1
        failed = 0
        for index, src in enumerate(CASES, 1):
            path = os.path.join(tmp, f"case{index}.roy")
            with open(path, "w") as fh:
                fh.write(src)
            run = subprocess.run([binary, path], capture_output=True, text=True)
            with open(path) as fh:
                got = fh.read()
            want = roy.format_source(src)
            if run.returncode or got != want:
                failed += 1
                print(f"case {index} differs")
                print("input:", repr(src))
                print("roy tool:", repr(got))
                print("python:  ", repr(want))
        print(f"{len(CASES)} messy programs, {failed} differed")
        return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

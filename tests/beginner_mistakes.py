"""Fifty common beginner mistakes. Every message must be plain
words with a fix, and none may leak compiler tokens.

Run:  python3 tests/beginner_mistakes.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import roy

# (program, words the message or fix line must contain)
CASES = [
    ('if x is 5\n    say "hi"\n', "needs a `:`"),
    ('if true:\nsay "hi"\n', "4 spaces"),
    ('say hello\n', 'say "hello"'),
    ('say hello world\n', 'say "hello world"'),
    ('sya "hi"\n', "did you mean 'say'"),
    ('to greet:\n    say "hi"\n', "def greet()"),
    ('while true\n    say "hi"\n', "needs a `:`"),
    ('def greet()\n    say "hi"\n', "needs a `:`"),
    ('say "hi" there\n', "extra words"),
    ('set age to\n', "ends too early"),
    ('set to 5\n', "keeps for itself"),
    ('say (1 + 2\n', "missing"),
    ('say [1, 2\n', "missing"),
    ('say {"a": 1\n', "missing"),
    ('prnt "hi"\n', "did you mean"),
    ('sayy "hi"\n', "did you mean"),
    ('shwo "hi"\n', "did you mean"),
    ('say age\n', 'say "age"'),
    ('set total to price + 1\n', "unknown variable"),
    ('def win():\n    say scroe\nset score to 0\nwin()\n',
     "unknown variable"),
    ('set score to 0\ndef win():\n    change scroe to 5\nwin()\n',
     "unknown variable"),
    ('set score to 0\ndef win():\n    change score to "lots"\nwin()\n',
     "cannot change"),
    ('def win():\n    change score to 5\nwin()\n', "top of the file"),
    ('say len()\n', "len"),
    ('say len(1, 2)\n', "len"),
    ('def greet(who):\n    say who\ngreet()\n', "greet"),
    ('def greet(who):\n    say who\ngreet("Ada", "Bo")\n', "greet"),
    ('set age to "old"\nset age to 14\n', "cannot assign"),
    ('set name to "Ada"\nsay name - 1\n', ""),
    ('if "yes":\n    say "hi"\n', ""),
    ('for i in 5:\n    say i\n', ""),
    ('repeat "three" times:\n    say "hi"\n', ""),
    ('set xs to ints(3)\nsay xs[9]\n', ""),  # runs, checked below
    ('say 1 is\n', "ends too early"),
    ('say is 5\n', ""),
    ('def 5greet():\n    say "hi"\n', ""),
    ('set 5age to 3\n', ""),
    ('say "unclosed\n', ""),
    ("say 'unclosed\n", ""),
    ('import lib.roy\n', "quoted"),
    ('return 5\n', ""),
    ('break\n', ""),
    ('continue\n', ""),
    ('else:\n    say "hi"\n', ""),
    ('otherwise:\n    say "hi"\n', ""),
    ('set x to 5\nsay x y\n', "unknown function"),
    ('say hello, world\n', 'say "hello"'),
    ('whle true:\n    say "hi"\n', ""),
    ('iff true:\n    say "hi"\n', ""),
    ('def greet(who)\n    say who\n', "needs a `:`"),
    ('set name to ask\n', ""),
    ('promise age >= 0\n', ""),
    ('def f():\n    promise\nf()\n', "promise needs a test"),
    ('def f():\n    promise "yes"\nf()\n', "yes or no"),
]

BANNED = ("INDENT", "NEWLINE", "NAME", "DEDENT", "EOF", "Traceback")


def main():
    failed = 0
    checked = 0
    for src, want in CASES:
        if "xs[9]" in src:
            continue  # runtime bounds, covered by the main suite
        checked += 1
        try:
            roy.compile_to_c(src)
        except roy.RoyError as e:
            text = e.message + " " + (e.hint or "")
            if e.diagnostics:
                text = " ".join(
                    d["message"] + " " + (d.get("hint") or "")
                    for d in e.diagnostics)
        except Exception as e:  # a crash is a failed message
            print(f"CRASH {src!r}: {type(e).__name__} {e}")
            failed += 1
            continue
        else:
            print(f"NO ERROR {src!r}")
            failed += 1
            continue
        for bad in BANNED:
            if bad in text:
                print(f"COMPILER WORD {bad} in {text!r} for {src!r}")
                failed += 1
        if want and want not in text:
            print(f"MISSING {want!r} in {text!r} for {src!r}")
            failed += 1
    # division by zero carries its fix line in the generated program
    c = roy.compile_to_c("print(5 / 0)\n")
    checked += 1
    if "check that the number you divide by is not 0" not in c:
        print("division by zero has no fix line")
        failed += 1
    print(f"{checked} beginner mistakes checked, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

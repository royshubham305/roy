# Splitting roy.py, the plan

roy.py is the official source of Roy. It stays one file for now because
one file is easy to copy, read and ship, and a split done in a hurry
breaks more than it fixes. The bootstrap copy in bootstrap/ is paused:
new features land in roy.py first and mirroring waits until the split
is done or a release needs it.

When the split happens, one piece at a time, in this order, with the
full suite, website tests, README examples, beginner mistakes and
backend compare green after every single step:

1. The language card and builtin tables into roy_data.py.
2. The lexer into roy_lexer.py.
3. The parser into roy_parser.py.
4. The checker into roy_check.py.
5. The C backend into roy_c.py, then JavaScript, Kotlin and LLVM.
6. The commands into roy_cli.py, leaving roy.py as a thin door.

No step merges with a red suite. No behaviour changes inside a split
step, moving code only.

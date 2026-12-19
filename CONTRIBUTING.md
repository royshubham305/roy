# Contributing to Roy

Thanks for looking. Roy is small on purpose, and help is welcome. A bug
report with a tiny program that shows the problem is worth a lot. So is
a fix, a new example, or a clearer error message.

## The shape of the project

The whole toolchain is one file, `roy.py`. It holds the lexer, the
parser, the type checker, the C, JavaScript, Kotlin and LLVM backends,
and the command line. Pure Roy helper libraries live in `lib`. Tests are
Roy programs in `tests`. Examples are in `examples`. Benchmarks are in
`bench`.

There is no build system and no package install. Clone the repo and run
the compiler with Python 3.12:

```
git clone https://github.com/royshubham305/roylanguage.git
cd roylanguage
python3 roy.py run examples/hello.roy
```

## Before you send a change

Run the test suite. It must pass in full:

```
python3 roy.py test tests
```

Check every file you touched:

```
python3 roy.py check path/to/file.roy
```

A change is done when `roy check` is clean on the files you touched, the
full suite passes, and any new builtin or library function has at least
one `check(...)` in `tests` that proves it works.

## House rules

* One change at a time. Small and clear beats big and clever.
* Prefer adding to `lib` over reaching for C. Reach for C only when the
  library cannot do it.
* Never commit generated C or a built binary. `roy emit` makes the C
  again whenever it is needed.
* Error messages are part of the language. A problem should read as a
  plain sentence with a `fix:` line that tells the person what to do.
  Never a traceback, never a raw C error.
* Keep the same program giving the same result on every backend. If you
  touch one backend, check the others still agree.

## Good first contributions

* An example program in `examples` that teaches one idea well.
* A test in `tests` for a corner you found.
* A clearer error message, with a test that shows the new wording.
* A library function in `lib`, with tests.
* Docs that fix a place where the words confused you.

## Reporting a bug

Open an issue with three things: the smallest Roy program that shows
the problem, what you expected, and what happened instead. If Roy
printed an error, paste the whole error. That is enough to start.

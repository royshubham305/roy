# Roy

Roy was formerly called Nova.

**Roy is the Gen Z first language. It is AI friendly and easy to learn.**

A tiny, Python-flavoured language that compiles to C99 — built to be
**Python-short and C++-fast**, with an English-like surface mode, hyperlink
literals, modules, a standard library that grows in Roy itself, a REPL
and a test runner —
with bounds-checked arrays, defined arithmetic, filtered links, and
records and JSON built into the language.
Programs can hold a **conversation**: `ask "your name? "` prints a question and
reads the answer, so a Roy program can talk with a person while it runs.
A Roy file is also a **script** you run directly — arguments, stdin, files.
It is also meant to be *written by an AI*: syntax carried over from other
languages (`&&`, `!`, `true`, `else if`, `f"..."`, `` `...${x}` ``, a trailing
`;`) is accepted or repaired by `roy fix`, the four classic silent bugs — mixed `and`/`or`, text used as a
condition, `=` where `==` was meant, and `null` — are compile errors with the
repair on the next line, **one pass reports every bad line in the file**,
another language's `xs.append(v)` answers with the Roy way (`push(xs, v)`),
every command answers `--json` with fixed exit codes, every diagnostic quotes
the exact source line it came from, `roy api` describes the whole shipped
surface in one call, `roy agents` writes the `AGENTS.md` that tells a model all
of this the moment it opens the project, and `roy agent` puts the toolchain
behind a JSON-lines channel so a model can check, run, test and repair code in
a single round trip.

Roy is free and open source under the MIT license. Anyone can use it, change
it and share it. It is built so a 12 year old can read it: one statement per
line, plain English, and every mistake answered with a fix hint.

```roy
def fib(n: int) -> int:
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)

for i in range(10):
    print(i, fib(i))
```

The full language reference is in **[SPEC.md](SPEC.md)** — grammar, type
system, memory model, the builtin index, the planned ~200-function standard
library, the feature checklist and the roadmap.

## Quick start

```bash
./roy new   tool.roy                # start a runnable script (shebang, chmod)
./roy tool.roy                      # run a script: same as `python tool.py`
./roy run   examples/hello.roy      # compile and run  (add --fast for -O3)
./roy run   examples/chat.roy       # a programme that asks and answers
./roy run   examples/guess.roy      # the number-guessing game
./roy run   examples/records.roy    # dict() and JSON, nothing to import
./roy run   examples/interp.roy     # values written inside text
./roy learn                        # a 12-lesson beginner course
./roy practice                     # 10 exercises that check themselves
./roy try 'say "hi"'               # run one line, no file needed
./roy lib                          # list the standard library (all Roy)
./roy project myapp                # main, lib, tests, README, AGENTS.md
./roy agents                       # the AGENTS.md an AI reads, on screen
./roy agent                        # JSON-lines channel for AI agents
./roy build examples/fib.roy -o fib # make an executable
./roy emit  examples/fib.roy        # print the generated C
./roy llvm  examples/fib.roy        # print the generated LLVM IR (see SPEC §12.8)
./roy run   examples/fib.roy --llvm # compile and run through the LLVM backend
./roy check examples/fib.roy        # parse + typecheck only, no binary
./roy check examples/fib.roy --json # machine-readable diagnostics
./roy api                          # every builtin, type, word, command, code
./roy api dict                     # one name, explained
./roy explain examples/guess.roy    # read the program back in plain English
./roy fix   examples/english.roy    # rewrite && || ! true else-if ; into Roy
./roy prompt                       # language card for AI agents
./roy doctor                       # verify the compiler + codegen
./roy test  tests                  # run the test suite
./roy fmt   examples/fib.roy        # normalise formatting
./roy fmt   . --check              # report files that are not formatted
./roy repl                         # interactive session
./roy html  examples/links.roy -o page.html   # render a web page
./roy version
./roy help
```

`./roy` is a thin wrapper around `roy.py`, so `python3 roy.py run …` works
too. Roy ships as one standalone binary that needs nothing else: the
Roy also writes JavaScript: `roy js hello.roy` writes a standalone .js file, and `roy js hello.roy --html` writes a web page that runs it in a browser.
toolchain is bundled, and a tiny C compiler (TinyCC) rides along in
`bin/`, so a Roy program builds on a machine with no Python and no
C compiler installed. When a full compiler is present it is used
first; otherwise the bundled TinyCC builds it. `ROY_CC` forces one.

Roy also has an opt-in LLVM backend (`roy llvm`, `roy run --llvm`,
`roy build --llvm`, `roy test --llvm`, full details in SPEC §12.8):
it emits LLVM IR from the same checker and links the same runtime as
bitcode, so a program prints the same output under both backends. The C
backend stays the default. LLVM needs clang plus `llvm-as`, `llvm-link`,
`opt` and `llc` installed (tested with LLVM 18.1.3, `llvm-profdata` for
`--pgo`); `roy doctor`
reports them present or missing without failing the C toolchain, and
the standalone binary cannot carry them, so `--llvm` from it depends on
the tools being on the machine. Since 0.38 stage 8, debug info works
under LLVM (`roy debug`/`gdb`/`lldb` with `--llvm`), `--lto` and
`--pgo` work with `--llvm`, and `cbrt` of a constant-propagated variable
matches C; a parallel `for` still runs serially.

`bench/run.py` times the same algorithm in Roy, C++ and Python.

## Benchmarks

Same algorithm, same output, three implementations, best of 3 runs
(Linux x86-64, gcc 13 `-O2`):

| benchmark | what it does                  | Roy    | C++     | Python  | Python ÷ Roy |
|-----------|-------------------------------|---------|---------|---------|---------------|
| `fib`     | recursive fib(32)             | 2.9 ms  | 2.8 ms  | 231 ms  | **80×**       |
| `loop`    | 30M-iteration modular loop    | 113 ms  | 113 ms  | 4326 ms | **38×**       |
| `sieve`   | sieve of Eratosthenes, n=3M   | 13.6 ms | 12.7 ms | 423 ms  | **31×**       |

Roy ties C++ because it *is* C++ underneath — the gap to Python is what you
save by not interpreting. `./roy run app.roy --fast` (and
`python3 bench/run.py --fast`) switch to `-O3 -march=native`; on these scalar
benchmarks that is within noise of `-O2`, so the honest claim stays "parity
with C++", not "faster".

### "Faster than C++?"

Honestly: not by default, and no general-purpose language beats hand-tuned C++
on arbitrary code. What Roy does is remove the usual reasons a high-level
language is *slower* than C++: it generates the same loops and the same
`int64_t`/`double` arithmetic, so it lands at parity. Beating C++ in specific
cases needs techniques like auto-vectorisation or auto-parallelisation
(`-O3 -march=native`, OpenMP) — a natural next step, not a free lunch.

## Language tour

**Values:** `int` (64-bit), `float` (double), `str`, `bool`, `link`, plus
typed arrays `[int]` and `[float]`.

**Blocks** use indentation, four spaces, like Python. `#` starts a comment.

```roy
# type is inferred from the first assignment
count = 0
pi = 3.14159
name = "Roy"
ok = True

if x % 15 == 0:
    print("FizzBuzz")
elif x % 3 == 0:
    print("Fizz")
else:
    print(x)

while i < 10:
    i = i + 1

for i in range(1, 10, 2):
    print(i)
    if i > 5:
        break

for i in 1..10:          # inclusive
    print(i)
```

**Functions** annotate parameter types; the return type can be inferred or
written with `->`:

```roy
def gcd(a: int, b: int) -> int:
    while b != 0:
        t = b
        b = a % b
        a = t
    return a

def greet(who: str):
    print("hi", who)
```

**Arrays** are allocated by length and indexed:

```roy
a = ints(100)        # 100 int64 slots, zero-filled
b = floats(100)      # 100 double slots
a[0] = 7
print(a[0] + a[1])
```

**Operators:** `+ - * / // %`, comparisons `== != < <= > >=`, `and or not`,
unary `-`. `/` is true division (yields `float`); `//` is integer division.
`+` concatenates strings and converts numbers on the fly: `"n=" + 5`.

**Text fills itself in.** Inside double quotes a value written between braces is
replaced by what it is worth — `"total is {n}"` is the same text as
`"total is " + (n)`, filled in while the file is read, with no format engine:

```roy
name = "Ada"
n = 3
say "hello {name}"                 # hello Ada
say "double {n * 2}"               # double 6
say "ready {n > 1}"                # ready true   (a bool reads as a word)
say 'json {"a": 1}'                # braces stay as typed in single quotes
say "{{ not a value }}"            # {{ and }} each write one real brace
say f"python {n}"                  # the Python f-string shape, same meaning
say `javascript ${n + 1}`          # the JS template shape, same meaning
```

Single quotes and `'''blocks'''` never fill in, which is what JSON, CSS and HTML
text need. `roy run examples/interp.roy` shows all of it running.

**Builtins (297, plus 118 library functions in `lib/`):** `print`, `len`, `ints`, `floats`, the math set
(`sqrt sin cos tan exp log log10 pow abs min max round floor ceil sign asin acos atan atan2 sinh cosh tanh log2 trunc cbrt hypot clamp gcd lcm is_nan is_inf pi e`), the
text set (`upper lower strip contains starts_with ends_with find replace
str_repeat substr char_at to_text to_int to_float trim_start trim_end replace_all last_index_of pad_left pad_right count_sub is_digit is_alpha is_space to_upper_first lines chars`), the random set (`seed rand_int rand_float choice shuffle sample rand_bool uuid`), the time set (`now monotonic time_parts year month day hour minute second weekday add_seconds diff_seconds date_today iso from_iso format_time parse_time args`), the web set (`http_get http_post http_status http_headers url_encode url_decode resolve`), the database set (`db_open db_exec db_query db_close db_param db_begin db_commit db_rollback`), the logging set (`log_debug log_info log_warn log_error log_set_level log_to_file`), the regex set (`re_match re_find re_find_all re_replace re_split re_groups`), the test set (`check assert_eq assert_true assert_throws test_summary`), and the files/system set
(`read_file write_file file_exists delete_file env_var now sleep seed
rand_float rand_int check exit ask ask_int ask_float ask_bool, and the script
set `arg arg_count read_line read_stdin write_append warn file_size line_count
line_at`). Signatures are tabulated in
[SPEC.md §6](SPEC.md#6-built-in-functions-implemented-289) and by `roy api`..

## Plain English mode

The same compiler also accepts a sentence-like surface syntax. It is not a
translation layer: the words map straight onto the same syntax tree, so there
is no speed cost, and you can mix both styles in one file.

```roy
define greet with who as text:
    say "hello,", who

set total to 0
repeat 5 times:
    set total to total plus 1
say "total is", total

for each i from 1 to 15:
    if i is at most 3:
        say "small:", i
    or if i is 15:
        say "the last one:", i
    otherwise:
        say i

define fib with n:
    if n is less than 2:
        give back n
    give back fib(n - 1) + fib(n - 2)

say "fib(10) is", fib(10)
```

| you write | it means |
|---|---|
| `set x to 5`, `let x be 5` | assignment |
| `say a, b` / `show a, b` | `print` (comma-separated) |
| `if x is 5` / `is not 5` / `is greater than` / `is less than` / `is at least` / `is at most` / `is equal to` | comparisons |
| `or if ...:` / `otherwise:` | `elif` / `else` |
| `define add with a and b:`, `taking a as decimal` | function definition, untyped params default to `number` |
| `give back x` | `return x` |
| `repeat 5 times:` | loop with a hidden counter |
| `for each i from 1 to 10:` | inclusive loop; add `by 2` for a step |
| `stop` / `skip` | `break` / `continue` |
| `add 5 to x`, `subtract 2 from x`, `multiply x by 4`, `divide x by 2`, `increase x by 1`, `decrease x by 1` | compound assignment |
| `x is bigger than 5`, `is smaller than`, `is more than`, `is fewer than` | `>`, `<` |
| `ask "your name? "` | print a prompt, read one line |
| `ask number "age? "`, `ask decimal "price? "` | read a line as `int` / `float` |
| `s contains "x"`, `s starts with "x"`, `s ends with "x"` | text tests |
| `if x is 1: say "one"` | one-line body, no indentation |
| `random from 1 to 6` | random whole number, both ends included |
| `ask yes or no "again? "` | `True` / `False` question |
| `x plus y`, `times`, `divided by`, `over`, `modulo` | arithmetic words |
| `as number / decimal / text / truth / numbers / decimals` | `int / float / str / bool / [int] / [float]` |
| `as record / map`, `as value / json` | `dict`, `val` |
| `put 5 into d["score"]`, `set d["score"] to 5` | storing into a record, in words |

`define` bodies need no annotations at all: return types are inferred from
what the function actually gives back, even across recursive calls.

See `examples/english.roy` and `examples/english2.roy`.

## Least ceremony

The shortest form drops the remaining keywords. A function is just
`name(params):`, types are optional, calls don't need parentheses, and
ranges use `..`:

```roy
fib(n):
    if n is less than 2:
        give back n
    give back fib(n - 1) + fib(n - 2)

say "fib of 10 is", fib 10

greet(who: text):
    say "hello,", who

greet "Ada"

sum = 0
for i in 1..100:
    sum = sum + i
say "1 to 100 sums to", sum
```

- `name(a, b):` defines a function — no `define` needed; `a`, `b: int`,
  `who: text` and `n: float` are all valid parameter forms.
- `f x` calls `f` with one value; `f x, y` works as a whole statement.
- `1..10` is an inclusive range; add `by 2` for a step.
- A block can be one line: `fib(n): return n` or `if n < 2: return n`.

See `examples/simple.roy`.

## Modules

`import` splices another source file into the program at compile time, with
paths relative to the importing file and de-duplication across diamond
imports. Public functions are simply the file's top-level `def`s — no export
keyword, no new syntax.

```roy
import "lib/greet.roy"

greet("Ada")
```

See `tests/imports.roy` and `tests/lib/greet.roy`. The planned standard library
(JSON, CSV, regex, HTTP, threading, …) ships the same way: plain `.roy` files.

## Write a script, like Python

A `.roy` file is a script. `roy new` makes one with a shebang and the
executable bit, and then you run it the way you run a Python file:

```bash
./roy new notes.roy
./notes.roy               # or: roy notes.roy
```

Scripts get the same standard pieces Python scripts do:

```roy
# notes.roy - a notebook that survives between runs.
#   ./notes.roy "buy milk"     add a note
#   ./notes.roy                show the notes

file = "notes.txt"

if arg_count() is 0:
    n = line_count(file)
    say "you have", n, "note(s)"
    i = 0
    while i < n:
        say " ", i + 1, ":", line_at(file, i)
        i = i + 1
otherwise:
    write_append(file, arg(0) + "\n")
    say "saved:", arg(0)
```

```bash
$ ./notes.roy "buy milk"     # saved: buy milk
$ ./notes.roy "ship roy"    # saved: ship roy
$ ./notes.roy                # you have 2 note(s): 1 : buy milk  2 : ship roy
```

The scripting set: `arg(i)`, `arg_count()`, `read_line()`, `read_stdin()`,
`write_append(path, text)`, `line_count(path)`, `line_at(path, i)`,
`file_size(path)`, `warn(text)` (stderr) and `exit(code)` — plus the existing
`read_file`, `write_file`, `file_exists`, `delete_file`, `env_var`.

`scripts/` has four working examples: `greet.roy` (arguments), `wordcount.roy`
(stdin), `notes.roy` (persistence) and `upper.roy` (filters). Pipe them together
like any Unix tool:

```bash
cat notes.txt | ./scripts/wordcount.roy
echo "quiet please" | ./scripts/upper.roy
```

> For `./script.roy` to work, the directory holding `roy` must be on `PATH`
> (`export PATH="$PWD:$PATH"`); otherwise use `./roy script.roy`, which is
> exactly the same thing.

## Talking with the machine

The oldest interface is a dialogue, so `ask` is a first-class builtin:
it prints a question, flushes stdout, reads one line and returns it as text.

```roy
say "Roy here. Let's talk."
set name to ask "your name? "
set age to ask number "how old are you? "
say "hello,", name

if age is less than 13: say "you are young - the best time to start building things."
otherwise: say "nice to meet you."

if ask "how are you? " contains "good": say "glad to hear it."
otherwise: say "that is okay. code anyway."

say "goodbye,", name
```

That is nine lines for a real dialogue, and each one reads like the sentence it
is. Three things make it that short:

- **`ask number`** / **`ask decimal`** / **`ask yes or no`** return an
  `int` / `float` / `bool` directly, so no `to_int(...)` wrapper.
- **one-line bodies**: a single statement can follow the `:` on the same line,
  for `if`, `else`, `for`, `while`, `def` and `repeat`.
- **word operators**: `contains`, `starts with`, `ends with` read as English
  and compile to the same boolean test.

```
$ ./roy run examples/chat.roy
Roy here. Let's talk.
your name? Ada
how old are you? 30
hello, Ada
nice to meet you.
how are you? good
glad to hear it.
goodbye, Ada
```

That is the whole trick behind "talking to a machine": the language already
understands sentences (`set name to ask "your name? "`), and the words map
onto the same AST as `name = ask("your name? ")`. Nothing is guessed at runtime
— so the same program is also C-speed, typechecked, and testable.

Two directions grow from here: more sentence forms in the front end (the
`add 5 to total` / `if x is bigger than 5` family), and an optional AI front
end that translates loose prose into these exact sentences, with `roy check
--json` validating every attempt. See `examples/chat.roy`.

## Roy for a 14-year-old

The whole language fits in three ideas: say something, remember something,
decide something. Here is a complete game — no functions, no types, no
punctuation beyond `:` — about 20 lines:

```roy
say "I picked a number from 1 to 100."

set playing to True
while playing:
    set secret to random from 1 to 100
    set tries to 0
    set found to False
    while not found:
        set guess to ask number "your guess? "
        increase tries by 1
        if guess is less than secret: say "bigger!"
        or if guess is bigger than secret: say "smaller!"
        otherwise:
            say "yes! you got it in", tries, "tries."
            set found to True
    if ask yes or no "play again? ": say "here we go again."
    otherwise: set playing to False

say "thanks for playing."
```

Everything in it is a word you already know: `say`, `set ... to`, `while`,
`ask number`, `random from 1 to 100`, `increase ... by`, `if ... is less than`,
`or if`, `otherwise`, `ask yes or no`. There is no `;`, no `{}`, no `void`, no
`import`, no compiler flags. It compiles to C and runs at C speed, which the
beginner never has to think about.

And `roy learn` teaches it in ten short lessons:

```
$ roy learn
ROY IN 10 SHORT LESSONS

   1. Say hello
   2. Remember things
   3. Ask the person
   4. Decide
   5. Repeat
   6. Make a function
   7. Lists of numbers
   8. Text tricks
   9. Random and games
  10. Files, links and tests
```

Mistakes come back in plain language too:

```
$ roy check guess.roy
error: line 4: expected ':', got 'NEWLINE'
  fix: a block header ends with `:` and its body is indented 4 spaces
```

## If you don't code yet

Roy has starter words that read like instructions, not code. Three of them
are enough for a first program:

```roy
make score be 5
put score + 1 into score
show me "your score is", score
```

`make` names a value, `put … into …` changes it, and `show me` prints it.
The same program can also be written with `set`, `score = score + 1` and
`say` — every spelling becomes exactly the same program, so nothing has to
be unlearned later.

And you don't have to decode a file to understand it. `roy explain` uses the
real parser and narrates the program in ordinary English:

```
$ roy explain scripts/greet.roy
greet.roy, in plain English:

  remember argument 0 as name
  if name is "", then:
    change name to "world"
  say "hello," and name
  say "you gave" and how many arguments were given and "argument(s)"
```

Read it, change one word, run `roy explain` again: that loop — write a line,
ask what it means — is the gentlest way into programming I know.

## Learn it here, with nothing else

A beginner should not need a second tool, a video course or an account to
start. Roy carries its own curriculum:

- **`roy try 'say "hi"'`** runs a line of code with no file at all. If you
  pipe code in, it runs that too: `echo 'say 2 + 2' | roy try`.
- **`roy practice`** creates `roy-practice/` with ten exercises. You edit a
  file, run `roy practice`, and it tells you whether the program printed what
  the task asked for — expected next to actual, plus one hint, never a wall of
  compiler output. Solving one writes the next, and progress survives between
  days (`.progress`).
- **`roy learn`** is the twelve-lesson tour, and **`roy explain file.roy`** reads
  any program back in plain English when you meet code you did not write.
- **`roy project myapp`** writes a project that already runs — `main.roy`, a
  `lib/` for your own functions, a `tests/` folder and a README with next
  steps. `roy lib` then lists the 73 functions you can import while the
  project grows, so the first thing you build is a real program, not a demo.

The whole installation is Python 3 and a C compiler, and `roy doctor` checks
both plus the language's own safety rules. No package manager, no editor
plugin, no file layout to learn.

```
$ roy practice
EXERCISE 1 of 10 - Say hello
file: roy-practice/01_say_hello.roy
  print exactly:  hello, world

  edit the file, then run:  roy practice

$ roy practice
not yet.
  expected:
    hello, world
  your program printed:
    hello

  hint: `say` prints all of its parts with a space between them: say "hello,", "world"

$ nano roy-practice/01_say_hello.roy    # change one line
$ roy practice
solved!  that is 1 of 10.

EXERCISE 2 of 10 - Values that remember
...
```

Ten exercises walk the whole beginner path: printing, values, asking,
deciding, repeating, recipes, arrays, text, loops over maths, and files.
Every starter already compiles — the only thing missing is the line you write.

## Built for AI agents

Roy is designed to be *generated* as much as written. What matters is not
the syntax — it is what happens to the mistakes a model makes when it writes
Python, C++ or JavaScript out of habit.

| what goes wrong elsewhere | what Roy does |
|---|---|
| `ModuleNotFoundError`, `npm 404`, lockfile drift | 297 builtins (records, lists, sets, tuples, structs, JSON, errors as values, files and folders, threads, channels and the network, generic arrays, https, sqlite, sockets, arenas, maths, text, random, time, regex, logging, database parameters, test helpers, native Android UI, password hashing, security headers, CSRF tokens and sessions, ChaCha20-Poly1305 encryption and a store, rate limiting in serve() and signed packages, run_command included) and 118 importable functions ship together, `import "file.roy"` splices a file; there is nothing to install and no build file |
| `a and b or c` silently means one reading, not the other | mixing `and`/`or` on one line is a **compile error**, and the hint shows both bracketings |
| `null` / `None` / `undefined` crashes | there is no null in your own code: every name is typed on first assignment, and "maybe missing" is a `bool found` you set yourself. JSON's `null` stays inside a value, where `kind_of(v)` says `null` |
| `if name:` — false for `""` in Python, **always true** for a C string | text and arrays are rejected as conditions: `if name is ""`, `if len(a) > 0` |
| `=` where `==` was meant (`if x = 5:`) | the error says "`=` assigns, it does not compare" |
| `class`, `try`, `lambda`, `async`, `printf`, `console.log`, `.length` | none of them are keywords here; each one gets a hint that says what to write instead |
| `xs.append(v)`, `json.loads(t)`, `d.get("k")`, `name.upper()` | a dot call is kept as one name and answered with the Roy way: `push(xs, v)`, `json_parse(t)`, `get(d, "k", spare)`, `upper(name)` — 31 of them, listed in `roy agents` |
| `{}` / `[]` literals from Python and JavaScript | the error says *a record is made with `dict()`, then filled: `d["name"] = "Ada"`* |
| muscle memory: `&&`, `||`, `!`, `true`, `else if`, trailing `;` | accepted as written, so the first attempt compiles; `roy fix` rewrites them to house style |
| `f"total {n}"` and `` `total ${n}` `` rejected as foreign syntax | both are **read as Roy text**: the `f` prefix is dropped and `${x}` behaves like `{x}`, so carried-over code just works |
| string building with `+`, `%s`, `.format()`, template sprawl | one rule: `"total {n}"` inside double quotes; `'...'` and `'''...'''` keep braces exactly as typed, `{{` `}}` `\{` write one real brace |
| a keyword stolen as a name (`def f(times: int)`) | the error names the word, says it is reserved, and offers a rename — `roy api` lists every reserved word |
| "syntax error on line 3" with no remedy | every diagnostic carries a `fix:` line, and one pass reports every bad line, not just the first |
| scraping human text off a terminal to learn what went wrong | `--json` on **every** command answers one object with the same keys, and `roy agent` streams it over JSON-lines: `check`, `run`, `test`, `fix`, `explain`, `lib`, `api`, `doctor` |
| exit codes that mean whatever the tool felt like | fixed: 0 worked, 1 the program needs a fix, 2 the command was wrong, 3 the program failed, 4 a check failed, 5 a file was missing |
| guessing which names the language has, or reading its docs | `roy api --json` answers with all 297 builtins, 118 library functions, types, keywords, operators, commands and exit codes — and `roy doctor` fails if that list drifts from the compiler |
| "line 12: invalid syntax" and no idea what line 12 said | every diagnostic carries `text`: the source line exactly as written |
| a generated infinite loop hanging the agent | `run` and `test` kill the program after a timeout you set (5s by default) |
| a build system, flags, environments | one file, `roy run file.roy`, and `roy doctor` proves the compiler + codegen work |

```bash
./roy prompt                       # a 189-line language card: paste it as a system prompt
./roy check app.roy                 # error: line 2: `and` and `or` mixed on one line
                                    #   fix: brackets choose the meaning: `(a and b) or c`
./roy check app.roy --json          # {"ok": false, "count": 3, "file": "app.roy",
                                    #  "line": 2, "text": "if a and b or c:",
                                    #  "message": ..., "hint": ..., "code": 1,
                                    #  "diagnostics": [{file, line, text, message, hint}, ...]}
./roy fix app.roy                   # 4 change(s): `&&` -> `and`, `else if` -> `elif`, ...
```

`roy fix` is the other half of accepting foreign syntax: a model can write
`if (x > 1 && !done) { ... };`, get a compile error only for the braces, and
let `roy fix` turn the operators and booleans into Roy without touching
strings or comments.

```roy
# before roy fix                     # after roy fix
if (x > 1 && !done) {                 if x > 1 and not done:
```

### One round trip, whole file

`roy check` no longer stops at the first mistake. The parser records a broken
line, skips the rest of it (and any block underneath), and keeps going, so a
file with four bad lines gives four repairs in one run:

```
$ roy check messy.roy
error: line 1: unexpected ]
line 2: unexpected NEWLINE
  fix: the line ends too early - something is missing at the end (a value,
       a bracket, or a word like `to`)
line 3: unexpected character '@'
  fix: outside text Roy has no $, @, {, } or backslash operators; a {value}
       fills in only inside double quotes
line 4: expected 'NAME', got ':'
4 problems to fix - one error per line, in file order
```

One error per line, because a broken line rarely has two independent causes.
Type errors work the same way across functions: each function body is checked
on its own, so a mistake in one never hides a mistake in the next.

### `roy agent`: the toolchain as a machine interface

Instead of scraping human text off a terminal, an agent (or any program) can
hold a session. One JSON object in, one JSON object out, per line:

```
$ roy agent
{"cmd":"check","source":"x = ]\nsay @\n"}
{"cmd":"check","ok":false,"error":"line 2: unexpected ]","diagnostics":[
  {"line":2,"message":"line 2: unexpected ]","hint":"..."},
  {"line":3,"message":"line 3: unexpected character '@'","hint":"..."}]}

{"cmd":"run","file":"app.roy","args":["Ada"],"stdin":"","timeout":5}
{"cmd":"run","ok":true,"exit":0,"stdout":"hello Ada\n","stderr":"","truncated":false}

{"cmd":"test","file":"tests/app.roy"}
{"cmd":"test","ok":false,"exit":1,"failures":["FAIL: greet name"]}
```

`check`, `run`, `build`, `emit`, `test`, `explain`, `fix`, `lib`, `prompt`,
`agents`, `doctor`, `version` and `help` are all there. `run` and `test` stop the program
after a timeout (5 seconds by default, 30 maximum) so a generated infinite loop
can't hang the session, and output is clipped at 20,000 characters with
`"truncated": true` so a runaway print loop cannot flood a context window.
`roy agent --capabilities` prints the protocol itself. The time limit is a
loop guard, not a sandbox: the program still has whatever file access the user
gave `roy`.

The language itself is deliberately regular: one calling convention
(`name(args)`), no operator overloading, no implicit conversions beyond
`+`-style text joining, one way to write a block, no truthiness for text, and
`roy doctor` re-checks those safety rules on every run.

`roy agents` prints the `AGENTS.md` for a project — the same rules in a file
an AI reads the moment it opens the folder — and `roy project myapp` writes it
into the scaffold next to `main.roy`, `lib/` and `tests/`. Anything already there
is left alone unless you add `--force`:

```bash
./roy agents                  # read it
./roy agents --write          # put AGENTS.md in this folder
./roy agents --out docs.md    # or anywhere else
```

## The library is Roy code, from scratch

`lib/` contains 73 functions written *in Roy*, compiled by the same pipeline —
no C additions, no bindings, no dependencies:

| module | contents |
|---|---|
| `lib/text.roy` | `trim`, `trim_start`, `trim_end`, `count_char`, `is_digit`, `is_space`, `capitalize`, `pad_left`, `pad_right`, `repeat_text`, `collapse_spaces`, `equals_ignore_case`, `starts_any` |
| `lib/num.roy` | `gcd`, `lcm`, `clamp`, `is_even`, `is_odd`, `is_prime`, `digit_sum`, `digit_count`, `power`, `reverse_int`, `max_of3`, `min_of3`, `collatz_steps` |
| `lib/sort.roy` | `bubble_sort`, `insertion_sort`, `sum_ints`, `max_ints`, `min_ints`, `reverse_ints`, `binary_search`, `is_sorted` |
| `lib/stats.roy` | `sum_all`, `mean`, `median`, `spread`, `stddev`, `count_above`, `count_below` |
| `lib/dates.roy` | `is_leap`, `days_in_month`, `days_in_year`, `day_of_year`, `day_of_week`, `day_name`, `is_weekend` |
| `lib/validate.roy` | `is_blank`, `only_digits`, `only_letters`, `is_username`, `looks_like_email`, `password_strength`, `is_strong_password` |
| `lib/collections.roy` | `copy_list`, `take`, `drop`, `first_item`, `last_item`, `count_item`, `unique_list`, `sorted_copy`, `reversed_copy`, `set_to_list_sorted`, `list_to_set`, `join_words`, `split_words` |
| `lib/tables.roy` | `column`, `sum_column`, `filter_by`, `headers`, `table_text` |

Every module is discoverable from the command line, so you never have to
remember what exists:

```bash
./roy lib              # 73 functions, eight modules, one line each
./roy lib stats        # every signature in stats.roy
./roy lib dates --source
```

A block of text typed over several lines is written between three quotes.
It is kept exactly as typed, which is how JSON, HTML and config fit into a
program without escaping anything:

```roy
plan = '''{"steps": ["boil", "pour"], "litres": 1.2}'''
say json_ok(plan), json_parse(plan)["steps"][1]
```

```roy
import "../lib/sort.roy"

a = ints(5)
a[0] = 3
a[1] = 1
a[2] = 4
a[3] = 5
a[4] = 2
insertion_sort(a, 5)
print(is_sorted(a, 5), binary_search(a, 5, 4))
```

`./roy test` proves them: `tests/stdlib.roy` checks text, num and sort, and
`tests/extra_lib.roy` checks stats, dates and validate. That is the point —
the standard library grows in the language, not in the compiler, and
`roy lib` reads its signatures straight from the source files.

## Records and JSON, with nothing to import

A **record** stores values under text keys. A **list** holds values in order.
Both are ordinary Roy types (`dict` and `val`), both compile straight into
the C value runtime, and JSON is just text that turns into them:

```roy
person = dict()
person["name"] = "Ada"
person["years"] = 36
print(person["name"], len(person), has(person, "city"))
print(get(person, "city", "unknown"))     # never stops on a missing key

xs = list()
push(xs, 1)
push(xs, "two")
push(xs, 3.5)
print(xs, len(xs))                        # a Roy list holds mixed values

data = json_parse(read_file("sales.json"))
print(data["rows"][0]["total"] * 2)       # nested lookups, no boilerplate
print(json_ok(read_file("maybe.json")))   # test the text first
print(json_text(person))                  # back to JSON, quoted and escaped
```

Walking a record is a loop over its keys, and walking a list, an array,
a set or text works the same way:

```roy
for key in person:
    print(key, "=", person[key])

for n in xs:
    print(n)
```

A **set** holds unique members of any type, in insertion order:

```roy
seen = set()
add(seen, "ada")
add(seen, "bo")
add(seen, "ada")
print(seen, len(seen))                    # ["ada", "bo"] 2
other = set()
add(other, "bo")
add(other, "cy")
print(union(seen, other))                 # ["ada", "bo", "cy"], sets combine with union, intersect, diff
```

A **tuple** holds values together in order and cannot be changed, and a
**struct** is a record with a name:

```roy
t = pair(1, "two")
print(first(t), second(t), kind_of(t))    # 1 two tuple
d = dict()
d["x"] = 3
d["y"] = 4
s = as_struct(d, "Point")
print(s, struct_name(s))                  # Point{"x":3,"y":4} Point
```

`match` reads a value and picks a case, in plain words too with `choose` and
`when`. Numbers are formatted in plain words, and a table is CSV text:

```roy
match day:
    case "Saturday", "Sunday":
        print("weekend")
    otherwise:
        print("a work day")

print(format(1234.5, "money"))            # $1,234.50
print(format(0.25, "percent"))            # 25%
rows = csv_parse("name,age\nAda,36")
print(csv_dicts(rows))                    # [{"name":"Ada","age":"36"}]
print(describe(t))                        # a tuple with 2 items: the number 1, the text "two"
```

A mistake stops a program, unless you catch it first. `attempt` runs a
recipe and gives back a record, so the program carries on, and `defer`
cleans up whether the recipe returns or an error unwinds it:

```roy
def try_it() -> val:
    return box(10 / 0)

r = attempt(try_it)
print(r["ok"], r["error"])                # false division by zero

def tidy():
    print("tidy ran")

def work() -> val:
    defer(tidy)
    return box(7)
```

`parse_int` and `parse_float` stop on bad text instead of giving 0, and
`is_number` tests first. `read_lines` reads a file as lines, `path_join`,
`path_base`, `path_dir`, `path_ext`, `list_dir`, `is_dir`, `make_dir`,
`rename_file` and `copy_file` work on paths and folders, and 1 means it
worked, for every file call. `copy` is a deep copy of a stored value, and
`memory_used` is the bytes asked for so far.

Two things can run at the same time. `spawn` runs a recipe on a thread,
`wait` waits for it, and a value travels through a channel, never by
sharing a name:

```roy
def sender(c: int):
    send(c, box(42))

ch = channel()
t = spawn(sender, ch)
print(as_int(recv(ch)))                 # 42
print(wait(t))                          # 1

f = async(add_up, 100)
print(as_int(await(f)))                 # 5050
```

`http_get` fetches a page and gives back a record with `status`, `body`
and `headers`, over `http://` and `https://`, and `serve` answers requests
on a port, with a recipe that takes a request record (`method`, `path`,
`body`) and gives back text or a response record (`status`, `type`, `body`,
`location`). `lib/web.roy` builds a web app on top of it, and `roy android`
wraps the app in a WebView, so one Roy program is a website, a web app
and an Android app.

Packages live in a local registry, so they work with no network and no
account. A package is a folder with a `roy.toml` and a `main.roy`:

```toml
[package]
name = "greet"
version = "0.1.0"
description = "say hello"
```

```bash
roy publish ./greet     # into ~/.roy/registry/
roy install greet       # into ./roy_packages/greet/
```

Then a program imports it by name:

```roy
import "pkg:greet"

print(greet("world"))    # hello, world
```

`roy doc main.roy` writes Markdown from every recipe, with the comment
above it. `roy debug main.roy` runs with a call stack on failure, and
`--trace` prints every line as it runs. `roy ci` runs the tests, the
doctor and the formatter, and exits 0 only when all three pass.

A loop can run in parallel, across threads, when each iteration writes
its own slot:

```roy
parallel for i in range(n):
    out[i] = a[i] * 2.0 + 1.0
```

A parallel for cannot break or return, and it only walks a range. Set the
thread count with `OMP_NUM_THREADS`. `roy bench` times every benchmark
at `-O2`, `-O3 -march=native`, `--lto` and `--pgo`, and writes the table
to `bench/RESULTS.md`. On this machine the wins over `-O2` are fib with
`--pgo`, loop with `--fast`, sieve and mapbench with `--lto`, and the
parallel parsum about 1.25x the serial one. `-O3` is not always faster
than `-O2`, so measure before choosing a level.

Arrays hold text and true/false too, not just numbers:

```roy
words = strs(3)
words[0] = "banana"
sort(words)
```

`http_get` works over https, with the certificate checked, and through a
proxy when one is set. A database is a file:

```roy
db = db_open("friends.db")
db_exec(db, "CREATE TABLE friends (name TEXT, age INT)")
rows = db_query(db, "SELECT name, age FROM friends ORDER BY age")
```

And a program can open a plain TCP socket with `socket_connect`, send with
`socket_send` and read with `socket_recv`. Packages install from git as
well as from the local registry: `roy install https://github.com/user/pkg.git`.
`roy ci --matrix` runs the suite at every build level. `roy gdb prog.roy 5`
and `roy lldb prog.roy 5` open the debugger and stop at Roy line 5, with
every variable visible as `b_<name>`.

An arena frees memory before the program ends:

```roy
arena_begin()
words = strs(1000)
for i in range(1000):
    words[i] = "some text"
arena_end()
```

Everything made inside the arena is freed at once, and `memory_used()`
drops back. A number made inside an arena is safe to keep, but text
made inside one must be used before it ends, never kept. Packages travel
over the web too: `roy registry add https://example.com/index.json`
records a remote registry, and `roy install <name>` reads it when the
local registry has no such package. `roy ci --github` writes a workflow
that runs the suite on Linux, macOS and Windows, at every build level.

What each helper answers:

| write | you get |
| --- | --- |
| `dict()` | an empty record |
| `d["key"] = v` | stores (a number key works on a list: `xs[0] = 5`) |
| `len(d)` | how many keys, or items, or characters |
| `has(d, "k")` / `get(d, "k", spare)` | yes-no / value-or-spare |
| `del_key(d, "k")` | True if the key was there |
| `keys(d)` / `key_at(d, i)` | the keys in order / one key by number |
| `list()` / `push(xs, v)` | an empty list / add an item |
| `same(a, b)` | deep equality: lists and records compare by contents |
| `kind_of(v)` | `int float str bool list dict set null` |
| `pop(xs)` / `insert(xs, i, v)` / `remove(xs, i)` / `clear(xs)` | take the last item / put one in / take one out / empty it |
| `slice(xs, lo, hi)` / `concat(a, b)` | a piece of a list / two lists joined |
| `index_of(xs, v)` / `contains_item(xs, v)` | first position, or -1 / yes or no |
| `sort(xs)` / `reverse(xs)` / `min_of(xs)` / `max_of(xs)` / `sum(xs)` | sort in place / turn around / smallest / biggest / total |
| `values(d)` / `items(d)` / `merge(d, other)` / `from_pairs(pairs)` / `to_pairs(d)` | values / [key, value] pairs / copy one record into another / pairs into a record / record into pairs |
| `set()` / `add(s, v)` / `discard(s, v)` / `union(a, b)` / `intersect(a, b)` / `diff(a, b)` / `to_list(s)` | an empty set / add / take out / either / both / one only / members as a list |
| `split(text, sep)` / `join(xs, sep)` / `box(x)` | text cut into a list / list joined into text / any value wrapped as a stored value |
| `map(xs, f)` / `filter(xs, f)` / `reduce(xs, f, start)` / `any(xs, f)` / `all(xs, f)` / `sort_by(xs, f)` | f is a function name or a lambda, for example `map(xs, double_it)` where `double_it(v: val) -> val` returns `box(as_int(v) * 2)`, or `map(xs, x => x * 2)` |
| `as_int(v)` `as_float(v)` `as_text(v)` `as_bool(v)` | read a value in a chosen shape |
| `json_parse(text)` / `json_ok(text)` / `json_text(value)` | JSON in, JSON tested, JSON out |

Values coming out of a record behave like numbers and text where you expect:
`d["n"] + 1`, `d["n"] > 5`, `"rows: " + d["n"]`, `d["a"] == 3`. Because a
value's exact shape is only known at run time, the compiler still refuses the
two mistakes that would be silent in C: `if d:` is an error (test
`has(d, "k")` or `len(d) > 0`), and text used in a sum stops the program with
`a value holding text cannot be used in a sum`.

JSON supports objects, arrays, whole and decimal numbers, text (with `\uXXXX`
and surrogate pairs), `true`, `false` and `null`, nested up to 64 levels.
Bad JSON stops with *that text is not valid JSON* and a `fix:` line, instead
of returning a half-parsed value.

## Text, links and web pages

`say` prints text, and `link:` is a value that renders as a hyperlink:

```roy
say "hello world"
say link:google.com                      # clickable, showing google.com
say link:google.com(button="Google")     # clickable, showing "Google"

set home to link:example.com(button="home")
say "back to", home
```

In a terminal each link is printed as an OSC 8 hyperlink (clickable in most
modern terminals: GNOME Terminal, iTerm2, Windows Terminal, VS Code). A
`link` is its own type, so it stays a link when stored in a variable.

To produce a real web page, use the `html` command:

```bash
./roy html examples/links.roy -o page.html
```

This compiles the program in HTML mode, runs it, and wraps the output in a
self-contained page where each link becomes `<a href="...">`. Text is
HTML-escaped for safety; link values are emitted as markup. If an address
has no scheme, `https://` is assumed for the `href`.

## Tests and REPL

```bash
./roy test            # every tests/*.roy
./roy test tests/math.roy
```

A test file uses `check(condition, "label")`; failures are counted and the
process exits non-zero, so it plugs into CI. The suite covers strings, math,
files, imports, randomness, all six pure-Roy `lib/` modules, the English
sentence forms, the one-line short forms and the beginner forms.

```bash
./roy repl
roy> 2 + 3
5
roy> let x = 10
roy> x * 2
20
```

The REPL replays the session, so state persists and any line valid in a file is
valid there; a bare expression is auto-printed.

## How it works

`roy.py` is a single file (~4,300 lines) in the classic stages:

1. **Lexer** — tokens, with `INDENT`/`DEDENT` from leading whitespace (the same
   trick CPython uses) and `link:` literal recognition.
2. **Parser** — recursive descent into a tuple-based AST, one AST for both
   surface syntaxes, recovering at statement boundaries so one pass reports
   every bad line instead of only the first.
3. **Code generator** — a static type pass seeds a variable table, then walks
   the AST emitting C99. `def` becomes `static` C functions, top-level code
   becomes `main`, arrays become `calloc`, strings become `char*`, and every
   identifier is mangled past C keywords.

Then `cc -O2 -std=c99` compiles the result. Read the output with
`./roy emit file.roy` — it is meant to be readable.

## Security, in words you already know

You know this from the browser: a page cannot read your files, JavaScript
cannot smash its own memory, and the runtime refuses `<script>` from a text
field. Roy borrows exactly that posture at its own scale — few rules, enforced
by the compiler and the small C runtime.

- **Arrays know their size.** Every array carries its length in a hidden word,
  so `a[10]` on five slots stops with `index 10 is outside array a (size 5,
  valid 0 to 4)` and exit code 1 — never silent corruption. `len(a)` returns
  the real size, and it keeps working inside functions and `lib/`.
- **Arithmetic is defined.** `1 / 0`, `x // 0` and `x % 0` stop with
  `division by zero` instead of a SIGFPE crash. Integers are 64-bit and wrap
  (`-fwrapv`), so overflow has one documented behaviour instead of undefined
  C behaviour.
- **No injection surface.** There is no `eval`, no shell call, no SQL, no
  `innerHTML`: text is bytes. Strings are bounded and copied into fresh
  buffers, every allocation is checked (out of memory is a message, not a
  crash), and size multiplications are overflow-checked.
- **Links are filtered.** `link:…` literals only become clickable for `http`,
  `https` and `mailto`. `javascript://`, `data://` and `file://` are treated as
  plain web addresses, and control characters are stripped, so a link cannot
  smuggle terminal escape codes.
- **Web output is escaped.** `roy html` escapes every piece of program output
  before it enters the page (and prompts too), so printing `<script>` shows
  text, not a script. Only the `<a>` tags Roy itself generates stay HTML.
- **Honest boundaries.** Roy does not sandbox the program: it runs with your
  permissions, so run code you trust. `random from` is a game random, not a
  cryptographic one. Passwords and keys do not belong in a `.roy` file.

`roy doctor` re-checks the guards and these runtime rules on every run, and
`tests/security.roy` keeps them honest.

## Known limits (a prototype, on purpose)

- Inside double quotes `{` means a value. Text that must keep its braces —
  JSON, CSS, a template — goes in single quotes, a `'''…'''` block, `{{`/`}}`
  or `\{`. A group that only closes past the end of its own text is left as
  written, so `"{" + name + "}"` still builds text.
- No classes yet — callbacks are passed by name, for example `map(xs, double_it)`, or written as a lambda, `map(xs, x => x * 2)`, which uses only its own parameters. Errors are values now, not exceptions: `attempt`/`fail`/`defer` shipped in 0.19, with `match`/`case`, tuples and structs in 0.18. Threads, channels and the network shipped in 0.20. Packages, docs, the debugger and CI shipped in 0.21, `parallel for`, LTO, PGO and `roy bench` shipped in 0.22, and generic arrays, https, sqlite, raw sockets, git installs, the CI matrix and GDB/LLDB integration shipped in 0.23, and arenas, remote registries and the cross-platform CI workflow shipped in 0.24, and the standard library filled in, with two real bugs fixed, in 0.25, and the web framework, the hybrid Android command and a val return fix shipped in 0.26, and images, video and audio on a Roy website shipped in 0.27, and Roy became standalone in 0.28, one binary that needs no Python and no C compiler, with TinyCC bundled, and a JavaScript target arrived in 0.29, so a Roy program runs in a browser too. The Android SDK arrived in 0.30, and the generated Android project builds to a signed APK with the command line tools, no Android Studio and no Gradle. The project targets Android 16 in 0.31, API 36 with AGP 8.11.1. A native Android UI target arrived in 0.32, so a Roy program builds a real app with real views and no WebView. Password hashing and security headers arrived in 0.33, so a Roy program stores passwords safely and sends the four security headers. CSRF tokens and sessions arrived in 0.34, so a Roy program protects its forms and keeps a user signed in. Encryption arrived in 0.35, so a Roy program encrypts text with ChaCha20-Poly1305, and the Power Down game ships as a native app. Rate limiting arrived in 0.36, so a Roy server refuses a client that asks too often, and packages are signed, so an install proves the package came from its author and was not changed. Literals arrived in 0.37, so a list is written ["Asha", "Ravi"] and a record {"name": "Asha", "age": 12}, and name[0] gives the first letter. A shell command runs in 0.38 with run_command(), which gives back its exit code, output and error text. See the roadmap in SPEC.md.
- Records and lists hold anything, so their contents are typed `val`, not
  checked at compile time. `has()`, `get()` and `kind_of()` are the discipline;
  a wrong use stops the program with a sentence rather than corrupting memory.
- A record looks keys up in order, so it is meant for tens of fields, not tens
  of thousands (a hash table is on the roadmap).
- Memory is never freed (fine for scripts and tools, not for a server that
  runs for a week).
- Expressions must fit on one line; no line continuations.
- Top-level variables are local to `main`, so functions cannot see them —
  pass arguments instead.
- `abs(x)` evaluates `x` up to three times; avoid it on side-effecting calls.
- `for` counts numbers (`range(...)`, `a..b`, `for each i from a to b`) and
  also walks a collection: `for x in xs:` over a list, an array, a record
  (its keys), a set or text.
- A variable keeps one type: `x = x / 2` wants `x` to be a float, so use
  `//` when you mean to shrink an integer in place.
- Safety checks cost a little: a bounds test per array access and a zero test
  per division (about 5% on the memory-heavy sieve benchmark, nothing on loops).
- Roy does not sandbox a running program — it has the file access you gave the
  shell.

The planned path to a full Python-level language — collections, closures,
exceptions, async, networking, a package registry and the rest of the
planned standard library — is specified phase by phase in
[SPEC.md §13](SPEC.md#13-roadmap).

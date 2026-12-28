# The Roy Language Specification

**Version 0.44** — reference for the `roy` toolchain.

> **Status, stated plainly.** Roy today implements the complete core of the
> language described below: the lexer, parser, static type checker, C99 code
> generator, module `import`, a REPL, a test runner, a formatter, **297
> built-in functions** — including records, lists, sets, tuples, structs, JSON, errors as values,
> files and folders, threads, channels and the network in the language,
> generic arrays, https, sqlite, raw sockets, arenas, maths, text, random, time, regex, logging, database parameters and test helpers —
> **638 library functions written in Roy itself**, a package manager with a
> local registry, git installs and remote registries, a doc generator, a
> debugger with a line trace and a call stack plus GDB and LLDB integration,
> a CI runner with a build matrix and a cross-platform workflow, and a
> `parallel for` loop on OpenMP.
> Text fills itself in (`"total {n}"`), a yes/no answer reads as `true` /
> `false`, and the shapes from Python and JavaScript (`f"..."`, `` `...${x}` ``)
> are read as Roy instead of being refused.
> It reports **every** problem in a file in one pass (up to 12, one per line),
> each with the exact source line it came from, answers another language's
> `xs.append(v)` with the Roy way, speaks a **JSON-lines agent protocol**
> (`roy agent`), answers **`--json` on every command** with fixed exit codes,
> describes its whole surface to a machine (`roy api`), and ships the
> **`AGENTS.md`** text an agent reads on opening the project (`roy agents`,
> written by `roy project`), so an AI model can compile, run, test and repair
> Roy code in one round trip.
> The standard-library and feature tables further down mark every item as
> ✅ implemented or ◻ planned, so this document is both a specification of
> what exists and the contract for what comes next.
>
> The central design claim — that the language can grow to several hundred
> library functions **without ever changing its core grammar** — is argued in
> [§9](#9-extending-the-language-without-touching-the-grammar).

---

## 1. Design goals

Roy is a small, statically typed, Python-flavoured language that compiles to
C99. It aims at:

1. **Python-length source.** Indentation blocks, no semicolons, no type
   annotations required on locals.
2. **C-class runtime.** Programs become plain C; loops, integers and doubles are
   exactly the machine operations a C++ compiler would emit.
3. **Two surface syntaxes, one semantics.** A Python-ish style and a
   sentence-like *Plain English* style parse to the same AST, so they mix
   freely and cost nothing at runtime.
4. **A growing library.** A flat, uniform calling convention (`name(args)`)
   that new modules plug into without grammar changes.

**Non-goals (for now):** garbage collection, a bytecode interpreter, dynamic
typing, and beating hand-tuned C++ on arbitrary code. Roy targets *parity*
with C++ and a large constant-factor win over interpreted Python.

---

## 2. Lexical structure

### 2.1 Source

Source is UTF-8 text, one statement per logical line. **`#` begins a comment**
to end of line. Blank lines and comment-only lines are ignored.

### 2.2 Indentation

Blocks are delimited by indentation, exactly as in Python. An increase in
leading whitespace opens a block (`INDENT`); a decrease closes one or more
(`DEDENT`). Indentation width must be consistent within a file; the formatter
normalises to **4 spaces**. Tabs are expanded to 4 spaces before lexing.

### 2.3 Identifiers

```
ident := (letter | "_") (letter | digit | "_")*
```

Identifiers that clash with C keywords or libc names (e.g. `double`, `int`,
`free`) are automatically mangled to `b_<name>` in generated C, so they are
legal Roy names.

### 2.4 Literals

| kind   | examples                    | notes                                  |
|--------|-----------------------------|----------------------------------------|
| int    | `0`, `42`, `-7`             | 64-bit signed (`int64_t`)              |
| float  | `3.14`, `0.5`               | IEEE-754 double                        |
| str    | `"hi"`, `'hi'`              | escapes `\n \t \r \0 \" \' \\`; double quotes also fill in `{value}` — [§2.6](#26-text-with-a-value-inside) |
| bool   | `True`, `False`, `true`, `false` | `bool` is an `int64_t` at the C level; it **reads back** as `true` / `false` |
| link   | `link:google.com`           | hyperlink value, see [§2.5](#25-link-literals) |
| array  | `ints(n)`, `floats(n)`      | allocated by the builtin, zero-filled  |
| record | `dict()`                    | text keys, any values — [§6.8](#68-records-lists-and-json-17) |
| list   | `list()`                    | grows with `push`, mixed values |
| block  | `'''text'''`, `"""text"""` | typed over several lines, kept as written |

Integer/float literals are non-negative in the grammar; prefix `-` is unary
minus.

**Text blocks.** Three quotes open a block of text and three quotes close it,
and the text may run across lines:

```roy
plan = '''{"steps": ["boil", "pour"], "litres": 1.2}'''
page = """<h1>Notes</h1>
<p>written inside a Roy program</p>"""
```

A block is a `str`, and its contents are kept as typed: a backslash stays a
backslash and no escape is processed, which is what JSON and HTML usually want.
The opening quote may sit on the same line as the text or the line below, and a
newline directly after the opening quotes or directly before the closing ones
is dropped, so the example above is one line of text. Line numbering is
preserved, so a mistake further down the file is still reported on its own
line. An unclosed block is `unterminated string`.

### 2.5 Link literals

```
link_lit := "link:" address ( "(" ( "button" | "label" | "text" ) "=" (word | str) ")" )?
```

`link:google.com` is a value of type `link`. Printing it produces:

- **terminal mode** — an OSC 8 hyperlink whose visible text is the address;
- **HTML mode** (`roy html`, or `--html`) — `<a href="...">address</a>`,
  with the label as inner text when given via `button=`/`label=`/`text=`.

If an address has no scheme, `https://` is assumed for the `href`. Only
`http://`, `https://` and `mailto:` are kept as given; any other scheme is
prefixed with `https://` so `javascript:`, `data:` and `file:` cannot become a
clickable target. Control characters are stripped from both address and label,
because in terminal mode the address is written inside an OSC 8 escape
sequence. A `link` is distinct from `str`: it stays a link through assignment
and concatenation, and text is HTML-escaped while links are emitted as markup.

### 2.6 Text with a value inside

A double-quoted text value writes any single expression between `{` and `}`
and Roy fills in the value at that point. The braces are resolved by the
lexer into ordinary concatenation — `"total is {n}"` *is* `"total is " + (n)` —
so there is no new node in the AST and no runtime format engine.

```roy
name = "Ada"
n = 3
say "hello {name}"              # hello Ada
say "double {n * 2}"            # double 6
say "sum {xs[0] + xs[1]}"       # an index, a call, a comparison: any one value
say "ready {n > 2}"             # ready true  - a bool prints as a word
```

The rules, in full:

| written            | means                        |
|--------------------|------------------------------|
| `"a {expr} b"`     | text with the value of `expr` |
| `'a {x} b'`        | exactly `a {x} b` — single quotes never fill in |
| `'''a {x} b'''`    | exactly as typed, across lines |
| `` `a ${x} b` ``   | text with the value, JavaScript style; a bare `{x}` inside backticks stays as typed |
| `f"a {x}"`         | the same as `"a {x}"` — the Python prefix is read and dropped |
| `"{{"` / `"}}"`    | one real brace |
| `"\{"` / `"\}"`    | one real brace |
| `"{" + name + "}"` | braces that only close past the end of the text are writing, not a value |

`expr` is checked where it is written: an unknown name, a bad call or two
expressions side by side is a compile error on that line, with the source line
quoted back. A text made of nothing but a value is still text — `"{n}"` is
`"3"`, never the number `3` — because an empty literal leads the concatenation.

`true` / `false` are the words everywhere: `say flag`, `to_text(flag)`,
`"{flag}"`, joins into text, and `json_text(record)` all print the same
spelling JSON uses, and `true` / `false` are accepted as `True` / `False` in
source.

---

## 3. Grammar

The grammar below is the **Python surface syntax**. The Plain-English surface is
a set of alternate productions shown in [§3.2](#32-plain-english-productions);
both compile to one AST. `NEWLINE`, `INDENT`, `DEDENT` are lexical tokens.

### 3.1 Core grammar (EBNF)

```ebnf
program    := { NEWLINE | stmt } EOF
block      := stmt NEWLINE                       (* one-line body after ':' *)
            | NEWLINE INDENT { stmt } DEDENT
stmt       := simple_stmt
            | if_stmt | while_stmt | for_stmt | def_stmt | import_stmt

simple_stmt:= expr_stmt | assign_stmt | show_stmt | give_stmt | pass_stmt
            | break_stmt | continue_stmt

assign_stmt:= ( "let" NAME ( "be" | "=" ) expr )
            | ( "set" NAME [ "[" expr "]" ] "to" expr )
            | ( lvalue "=" expr )                 (* lvalue = NAME | NAME[expr] *)
expr_stmt  := expr NEWLINE
show_stmt  := ( "show" | "say" ) [ expr { "," expr } ] NEWLINE
give_stmt  := ( "give" "back" expr | "return" expr ) NEWLINE
pass_stmt  := "pass" NEWLINE
break_stmt := ( "break" | "stop" ) NEWLINE
continue_stmt := ( "continue" | "skip" ) NEWLINE

if_stmt    := "if" expr ":" block
              { ( "elif" | "or" "if" ) expr ":" block }
              [ ( "else" | "otherwise" ) ":" block ]

while_stmt := "while" expr ":" block

for_stmt   := "for" NAME "in" "range" "(" expr [ "," expr [ "," expr ] ] ")" ":" block
            | "for" NAME "in" expr ".." expr [ "by" expr ] ":" block
            | "for" "each" NAME "from" expr "to" expr [ "by" expr ] ":" block

def_stmt   := "def" NAME "(" params ")" [ "->" type ] ":" block
            | NAME "(" params ")" [ "->" type ] ":" block     (* least-ceremony form *)

params     := [ param { ( "," | "and" ) param } ]
param      := NAME [ ( ":" | "as" ) type ]

import_stmt:= "import" STR NEWLINE

(* STR is a quoted text, or a '''text block''' written across lines: 2.4 *)

### 3.2 Plain English productions

These replace keywords only; the resulting AST is identical.

| Python surface        | Plain English surface                            |
|-----------------------|--------------------------------------------------|
| `x = e`, `let x be e` | `set x to e`, `let x be e`, `make x be e`        |
| `x = e` (change)      | `put e into x`                                   |
| `print(a, b)` / `show`| `say a, b` / `show a, b` / `show me a, b`        |
| `def f(a, b):`        | `define f with a and b:` / `define f taking a as decimal` |
| `return e`            | `give back e`                                    |
| `elif c:`             | `or if c:`                                       |
| `else:`               | `otherwise:`                                     |
| `for i in 1..n:`      | `for each i from 1 to n:` (inclusive; `by k` steps) |
| `if x < 2:`           | `if x is less than 2:`                           |
| `x == y`              | `x is y`, `x is equal to y`                      |
| `x != y`              | `x is not y`                                     |
| `a + b`, `a * b`      | `a plus b`, `a times b`                          |
| `a / b`, `a // b`     | `a divided by b`, `a over b`                     |
| `a % b`               | `a modulo b`                                     |
| `x = x + e`           | `add e to x`, `increase x by e`                  |
| `x = x - e`           | `subtract e from x`, `decrease x by e`           |
| `x = x * e`, `x = x // e` | `multiply x by e`, `divide x by e` (integer division) |
| `x > y`, `x < y`      | `is bigger than`, `is more than`, `is smaller than`, `is fewer than` |
| `break` / `continue`  | `stop` / `skip`                                  |
| `range(1, 10, 2)`     | `for each i from 1 to 10 by 2:`                  |
| types                 | `as number / integer / decimal / float / text / string / truth / boolean / numbers / decimals` |
| `ask_int("age? ")`    | `ask number "age? "`; `ask decimal "price? "` returns `float` |
| `contains(s, x)`      | `s contains x`; likewise `s starts with x`, `s ends with x` |
| an indented block     | a single statement on the header line: `if n < 2: return n` |
| `ask_bool("again? ")` | `ask yes or no "again? "` — true when the answer starts with y or 1 |
| `rand_int(1, 6)`     | `random from 1 to 6`, both ends included |
| `d[k] = v`           | `put v into d["name"]`, `set d["name"] to v` |
| `dict` / `val`       | `as record` / `as map`, `as value` / `as json` |
| `a and b`, `a or b`, `not a` | `a && b`, `a \|\| b`, `!a` — same AST |
| `True`, `False`       | `true`, `false` (lowercase is accepted too)      |
| `elif c:`             | `else if c:`                                     |
| nothing               | a trailing `;` is ignored                        |

Arithmetic/comparison words bind with the **same precedence** as their symbolic
counterparts. `repeat N times:` is sugar for a counted loop.

### 3.3 Expression precedence (tightest → loosest)

| level | operators                                                     |
|-------|---------------------------------------------------------------|
| 1     | primary: literals, `name`, `name(args)`, `name[expr]`, `(expr)`, paren-less call |
| 2     | unary `-`, `not`                                              |
| 3     | `* / // %` and words `times`, `divided by`, `over`, `modulo`  |
| 4     | `+ -` and words `plus`, `minus`                               |
| 5     | `== != < <= > >=` and `is …` comparisons                      |
| 6     | `and`                                                         |
| 7     | `or`                                                          |

Comparisons are non-associative in spirit; `a < b < c` parses left-to-right and
is discouraged.

### 3.4 Paren-less calls

At the end of an expression, a bare value following a name is a one-argument
call: `say fib 10` means `say(fib(10))`, and `greet "Ada"` means
`greet("Ada")`. This is purely a parser convenience; the AST is a normal call.

### 3.5 One-line bodies

Any construct that takes a `:` block also accepts a single statement on the
same line, which is equivalent to an indented block of one statement:

```roy
def twice(x: int) -> int: return x * 2
if age is less than 13: say "young"
otherwise: say "nice to meet you."
for i in 1..3: say i
while n > 0: decrease n by 1
```

The inline form ends at the newline; it cannot contain another `:` block with
an indented body.

---

## 4. Type system

Types are static and inferred; annotations are optional except on function
parameters (which default to `int`).

| Roy type | C type      | notes                                    |
|-----------|-------------|------------------------------------------|
| `int`     | `int64_t`   | 64-bit signed                            |
| `bool`    | `int64_t`   | 0 / 1                                    |
| `float`   | `double`    |                                          |
| `str`     | `char*`     | immutable, NUL-terminated                |
| `link`    | `char*`     | immutable; rendered specially            |
| `[int]`   | `int64_t*`  | `calloc`'d, length not stored            |
| `[float]` | `double*`   | `calloc`'d, length not stored            |
| `dict`    | `NV*`       | record: text keys, values of any type    |
| `val`     | `NV*`       | one stored value; shape known at run time |
| `void`    | `void`      | function with no `return`                |

### 4.1 Rules

- **Assignment fixes a variable's type** on first use. Re-assigning with a
  different type is an error; use an explicit conversion.
- **Arithmetic**: `int op int → int`; any `float` operand promotes the
  expression to `float`. `/` always yields `float` (true division); `//` is
  integer division; `%` is integer modulo.
- **Comparison** yields `bool`; `==`/`!=` on text compare contents
  (`strcmp`), not pointers.
- **`+` on text** concatenates, coercing the other operand with the same rules
  as `print`. `link + text` yields `link`.
- **Conditionals** (`if`, `while`) require `bool`/`int`, and a `dict`/`val` is
  refused: write `has(d, "k")`, `len(d) > 0` or `d["n"] > 0`.
- **Values.** Indexing a `dict` or `val` yields `val`; storing into one accepts
  any type. An operator on a `val` is resolved by the other operand:
  arithmetic reads the number out, `+` with text concatenates, `==`/`!=`
  compare contents deeply, `/` yields `float`. `as_int`, `as_float`, `as_text`
  and `as_bool` say which shape you want.
- **Function return types** are inferred by fixpoint over the call graph when
  not annotated, so recursion works without annotations.
- **Calls** are checked arity- and type-wise at compile time.

### 4.2 Conversions (implemented)

`to_int(x)`, `to_float(x)`, `to_text(x)` — from `str`/`int`/`float`/`bool`
and from a `val`.
`as_int(v)`, `as_float(v)`, `as_text(v)`, `as_bool(v)` — from a `val` (or
anything else), and `kind_of(v)` names the shape that is actually stored.
Reading a text value as a number in a sum stops the program rather than
turning it into `0`.

---

## 5. Statements

- **Assignment**: official style `set x to e`. Also accepted: `x = e`, `let x be e`, `make x be e`, `put e into x`. Array element:
  `a[i] = e`, `set a[i] to e`. Record key: `d["name"] = e`; list slot:
  `xs[i] = e`.
- **Output**: official style `say`. Also accepted: `print(e, …)` and `show`. Values are space-separated;
  `bool` prints `True`/`False`; floats print with `%g`.
- **Dialogue**: `ask "your name? "` prints the prompt without a newline,
  flushes stdout, and returns the next line of stdin as `str` (empty at EOF).
  `ask number "age? "` and `ask decimal "price? "` are sugar for `ask_int` /
  `ask_float`, which parse the line and return a number. All three compose like
  ordinary values, so `to_int(ask "age? ")` remains valid too.
- **Control flow**: `if/elif/else`, `while`, `for`, `break`/`stop`,
  `continue`/`skip`.
- **Functions**: `def` or bare `name(...):`; parameters optionally typed;
  last expression is **not** implicitly returned — use `return`/`give back`.
- **Promises**: `promise <test>` inside a recipe, where the test is any
  yes or no expression Roy already knows, plus `is empty` and
  `is not empty` for text and collections, as in `promise age >= 0` and
  `promise name is not empty`. The line is checked where it sits as the
  program runs, so a promise at the top of a recipe guards what comes in
  and one before `give back` guards what goes out. A broken promise stops
  the program with a plain sentence naming the recipe, the promise in the
  writer own words and the line, plus a `fix:` hint. `attempt()` catches
  it like any other Roy failure. A promise whose test is not a yes or no
  answer is a compile error with a fix line. `promise` is a reserved word.
- **Imports**: see [§7](#7-modules).

Top-level statements run inside generated `main`. A variable set at the
top of the file can be **read inside every recipe**. A recipe changes it
only with a clear line, `change score to score + 10`, and the new value
must keep the variable type. Setting the same name inside a recipe makes
that recipe own variable and leaves the top level one untouched, so the
change line is the only way the shared value moves. A spawned thread, a
future or a parallel loop that tries a change line stops at run time with
a plain sentence: send the value back through a channel and change it in
the main program. The C and JavaScript backends support this. The LLVM
backend refuses change lines plainly for now, and Android change lines
are refused plainly too.

---

## 6. Built-in functions (implemented, 297)

All are ordinary functions in the global namespace, using the uniform
`name(args)` call form. Status: ✅ = implemented in 0.3.

### 6.1 Core & I/O

| function | signature | status |
|---|---|---|
| `print` | `print(any, …)` — statement-level, variadic | ✅ |
| `show` / `say` | syntax for `print` | ✅ |
| `len` | `len(str) -> int` | ✅ |
| `ints` | `ints(int) -> [int]` | ✅ |
| `floats` | `floats(int) -> [float]` | ✅ |
| `ask` | `ask(str) -> str` — print a prompt, read one line | ✅ |
| `ask_int` | `ask_int(str) -> int` — prompt, then parse the line as an integer | ✅ |
| `ask_float` | `ask_float(str) -> float` — prompt, then parse as a real number | ✅ |
| `ask_bool` | `ask_bool(str) -> bool` — prompt; true for "y", "yes", "1" | ✅ |

### 6.2 Math

| function | signature |
|---|---|
| `sqrt`, `sin`, `cos`, `tan`, `exp`, `log`, `log10` | `(float) -> float` ✅ |
| `pow` | `(float, float) -> float` ✅ |
| `abs` | `(int) -> int`, `(float) -> float` ✅ |
| `min`, `max` | `(int, int) -> int`, `(float, float) -> float` ✅ |
| `round`, `floor`, `ceil` | `(float) -> int` ✅ |
| `sign` | `(int) -> int` ✅ |

### 6.3 Text

| function | signature |
|---|---|
| `upper`, `lower`, `strip` | `(str) -> str` ✅ |
| `contains`, `starts_with`, `ends_with` | `(str, str) -> bool` ✅ |
| `find` | `(str, str) -> int` ✅ |
| `replace` | `(str, str, str) -> str` ✅ |
| `str_repeat` | `(str, int) -> str` ✅ |
| `substr` | `(str, int, int) -> str` ✅ |
| `char_at` | `(str, int) -> str` ✅ |
| `to_text` | `(any) -> str` ✅ |
| `to_int`, `to_float` | `(str) -> int` / `-> float` ✅ |

### 6.4 Files & system

| function | signature |
|---|---|
| `read_file`, `env_var` | `(str) -> str` ✅ |
| `write_file` | `(str, str) -> int` ✅ |
| `file_exists` | `(str) -> bool` ✅ |
| `delete_file` | `(str) -> int` ✅ |
| `now` | `() -> float` (Unix seconds) ✅ |
| `sleep` | `(float) -> void` ✅ |
| `seed`, `rand_float` | `(int) -> void` / `() -> float` ✅ |
| `rand_int` | `(int, int) -> int` ✅ |
| `check` | `(bool, str) -> void` (test assertion) ✅ |
| `exit` | `(int) -> void` ✅ |
| `warn` | `(str) -> void` — one line to stderr ✅ |
| `arg_count`, `arg` | `() -> int`, `(int) -> str` — script arguments ✅ |
| `read_line`, `read_stdin` | `() -> str` — next line / all of stdin ✅ |
| `write_append` | `(str, str) -> int` — append text to a file ✅ |
| `file_size`, `line_count`, `line_at` | `(str) -> int`, `(str) -> int`, `(str, int) -> str` ✅ |

### 6.5 Pure-Roy library (`lib/`, 638 functions)

Written in Roy, compiled by the same pipeline, no compiler changes:

| module | functions |
|---|---|
| `lib/text.roy` | `trim`, `trim_start`, `trim_end`, `count_char`, `is_digit`, `is_space`, `capitalize`, `pad_left`, `pad_right`, `repeat_text`, `collapse_spaces`, `equals_ignore_case`, `starts_any` |
| `lib/num.roy` | `gcd`, `lcm`, `clamp`, `is_even`, `is_odd`, `is_prime`, `digit_sum`, `digit_count`, `power`, `reverse_int`, `max_of3`, `min_of3`, `collatz_steps` |
| `lib/sort.roy` | `bubble_sort`, `insertion_sort`, `sum_ints`, `max_ints`, `min_ints`, `reverse_ints`, `binary_search`, `is_sorted` |
| `lib/stats.roy` | `sum_all`, `mean`, `median`, `spread`, `stddev`, `count_above`, `count_below` |
| `lib/dates.roy` | `is_leap`, `days_in_month`, `days_in_year`, `day_of_year`, `day_of_week`, `day_name`, `is_weekend` |
| `lib/validate.roy` | `is_blank`, `only_digits`, `only_letters`, `is_username`, `looks_like_email`, `password_strength`, `is_strong_password` |
| `lib/collections.roy` | `copy_list`, `take`, `drop`, `first_item`, `last_item`, `count_item`, `unique_list`, `sorted_copy`, `reversed_copy`, `set_to_list_sorted`, `list_to_set`, `join_words`, `split_words` |
| `lib/tables.roy` | `column`, `sum_column`, `average_column`, `sort_table`, `count_by`, `filter_by`, `headers`, `table_text`, `read_table`, `write_table`, plus one table helper |
| `lib/charts.roy` | `make_bar_chart`, `make_line_chart`, `save_bar_chart`, `save_line_chart`, plus four chart helpers |
| `lib/draw.roy` | `new_drawing`, `draw_background`, `draw_circle`, `draw_rectangle`, `draw_line`, `draw_triangle`, `draw_text`, `make_drawing`, `save_drawing`, plus three drawing helpers |
| `lib/colour.roy` | `clean_hex`, `rgb_to_hex`, `mix_colours`, `lighten`, `darken`, `contrast_ratio`, `best_text_colour`, plus colour helpers |
| `lib/game.roy` | `roll_dice`, `roll_two_dice`, `coin_flip`, `new_deck`, `shuffled_deck`, `deal_card`, `card_value`, `new_scoreboard`, `add_points`, `score_of`, `winner`, `score_text`, `start_timer`, `seconds_since`, `time_left`, `time_up`, plus two card helpers |
| `lib/space.roy` | `planet_names`, `is_planet`, `planet_order`, `planet_gravity`, `planet_day_hours`, `planet_year_days`, `planet_distance_au`, `weight_on_planet_newtons`, `age_on_planet`, `planet_fact`, `planet_summary`, plus seven space helpers |
| `lib/india.roy` | `india_state_names`, `india_union_territory_names`, `capital_of`, `capital_note`, `state_for_capital`, `scheduled_languages`, `is_scheduled_language`, `india_language_note`, plus eleven India helpers |
| `lib/party.roy` | `party_days_until`, `party_countdown_text`, `festival_countdown_text`, `birthday_party_days_left`, `make_guest`, `coming_guest_count`, `guest_list_text`, `party_budget_message`, `party_invite_text`, `party_plan_text`, plus thirteen party helpers. Dates are given by the writer, moving festival dates are never guessed |

Array algorithms take the length explicitly, because `[int]` carries no length.
`tests/stdlib.roy` checks text, num and sort; `tests/extra_lib.roy` checks
stats, dates and validate. `roy lib` lists every module and extracts these
signatures from the `.roy` files themselves, so the listing cannot drift from
the code; `roy lib <name> [--source]` shows one module.### 6.8 Records, lists and JSON (17)

Nothing to import. `dict` and `val` are ordinary Roy types; the value runtime
is ~350 lines of C emitted into every program that uses it.

| function | signature |
|---|---|
| `dict()` | `() -> dict` — an empty record |
| `list()` | `() -> val` — an empty list |
| `push(xs, v)` | `(val, any) -> void` — add an item to a list |
| `pop(xs)` | `(val) -> val` — take the last item off a list |
| `insert(xs, i, v)` | `(val, int, any) -> void` — put a value into a list at a position |
| `remove(xs, i)` | `(val, int) -> val` — take the item at a position out of a list |
| `clear(xs)` | `(val\|set) -> void` — empty a list or a set |
| `slice(xs, lo, hi)` | `(val, int, int) -> val` — a new list, items lo up to, not including, hi |
| `concat(a, b)` | `(val, val) -> val` — one list with a then b |
| `index_of(xs, v)` | `(val, any) -> int` — first position of a value, or -1 |
| `contains_item(xs, v)` | `(val, any) -> bool` |
| `reverse(xs)` | `(val\|[int]\|[float]) -> void` — turn it around in place |
| `sort(xs)` | `(val\|[int]\|[float]) -> void` — sort in place, smallest first |
| `min_of(xs)`, `max_of(xs)` | `(val\|[int]\|[float]) -> val/int/float` |
| `sum(xs)` | `(val\|[int]\|[float]) -> float` — all the numbers added up |
| `values(d)`, `items(d)`, `to_pairs(d)` | `(dict) -> val` — values, or [key, value] pairs, in insertion order |
| `merge(d, other)` | `(dict, dict) -> void` — copy every key of other into d |
| `from_pairs(pairs)` | `(val) -> dict` — a record built from [key, value] pairs |
| `set()` | `() -> set` — an empty set, unique members only |
| `add(s, v)` | `(set, any) -> void` — put a value into a set |
| `discard(s, v)` | `(set, any) -> bool` — take a value out of a set |
| `union(a, b)`, `intersect(a, b)`, `diff(a, b)` | `(set, set) -> set` |
| `to_list(s)` | `(set) -> val` — the members as a list, in insertion order |
| `split(text, sep)` | `(str, str) -> val` — text cut into a list at every separator |
| `join(xs, sep)` | `(val, str) -> str` — list items joined into one text |
| `box(x)` | `(any) -> val` — any value wrapped as a stored value |
| `map(xs, f)`, `filter(xs, f)` | `(val\|[int], fn) -> val\|[int]` — f is a function name or a lambda |
| `reduce(xs, f, start)` | `(val\|[int], fn, any) -> val/int` |
| `any(xs, f)`, `all(xs, f)` | `(val\|[int], fn) -> bool` |
| `sort_by(xs, f)` | `(val\|[int], fn) -> void` — sort by the key f gives for each item |
| `has(d, key)` | `(dict\|val, str) -> bool` |
| `get(d, key, spare)` | `(dict\|val, str, any) -> val` — never stops on a missing key |
| `del_key(d, key)` | `(dict\|val, str) -> bool` |
| `keys(d)` | `(dict\|val) -> val` — the keys as a list, in insertion order |
| `key_at(d, i)` | `(dict\|val, int) -> str` — the i'th key |
| `same(a, b)` | `(any, any) -> bool` — deep equality, numbers included |
| `kind_of(v)` | `(any) -> str` — `int float str bool list dict set null` |
| `as_int`, `as_float`, `as_text`, `as_bool` | `(any) -> int/float/str/bool` |
| `json_parse(text)` | `(str) -> val` — stops with a fix line if the text is not JSON |
| `json_ok(text)` | `(str) -> bool` |
| `json_text(value)` | `(dict\|val) -> str` |

`len()` also accepts a record, a list and text; indexing works on all of them:
`d["k"]`, `xs[i]`, `data["rows"][0]["total"]`. `print` renders a record or list
as JSON and a scalar value as plain text (`nothing` for JSON `null`).

### 6.5 Pure-Roy library (`lib/`, 638 functions)

---

## 7. Modules

```
import "lib/greet.roy"
```

`import` splices the imported file's statements into the current program at
compile time, resolving the path relative to the importing file. Files are
de-duplicated within a compile, so diamond imports are safe. Public functions
are simply the imported file's top-level `def`s; there is no separate export
keyword. This is exactly how the planned standard library will be distributed:
**plain `.roy` files**, no new syntax.

---

## 8. Memory model

- **No garbage collector.** Strings and arrays are heap-allocated with
  `malloc`/`calloc` and never freed. This is fine for scripts and benchmarks
  and is a known limitation for long-running services.
- **Arrays** carry a hidden length word immediately before element 0. `ints(n)`
  and `floats(n)` allocate `n+1` words and return a pointer to element 0, so
  `len(a)` is exact and every access is bounds-checked (see §8.1). Passing an
  array to a function passes that interior pointer; the header travels with it.
- **Strings** are immutable `char*`; every operation that "modifies" one
  allocates a fresh string.
- **Values** (`int`, `bool`, `float`) are unboxed machine words; there is no
  object header, no tagging, no interpreter dispatch.

A future **arena + reference-counted string** design is specified in the
roadmap to add safe collections without giving up C-level loop performance.

### 8.1 The value runtime

A `dict`/`val` is one pointer to a tagged struct:

```c
struct Roy {
    int      kind;    /* nothing truth whole decimal text list record */
    int64_t  i;       /* bool / int64                          */
    double   f;       /* float                                 */
    char    *s;       /* text                                  */
    NV     **items;   /* list or record values                 */
    char   **keys;    /* record keys, parallel to items        */
    int64_t  n, cap;  /* count and capacity                    */
};
```

One pointer is all a Roy variable holds, so passing a record to a function or
returning one costs the same as passing an integer. Records keep insertion
order, and lookups scan that order — right for configuration rows, parsed
messages and small tables; a hash table is planned ([§10.4](#104-dict--12-planned)).
Nothing is ever freed, because Roy has no GC: a program that reads a hundred
JSON files in a loop would grow. That is the same trade the language already
makes for arrays, stated here so nobody has to discover it.

### 8.2 Runtime safety guarantees

| guarantee | behaviour |
|---|---|
| record / list item | `d["x"]` with no value stored stops with `nothing is stored under "x" in d` and offers `has()` or `get()`; `xs[i]` out of range says `d has no item 5 (3 items, valid 0 to 2)`; both exit 1 with a `fix:` line |
| JSON text | invalid JSON stops with `that text is not valid JSON` and a `fix:` line; nesting deeper than 64 levels stops too; nothing is half-parsed |
| value used as a number | text inside a sum stops with `a value holding text cannot be used in a sum` instead of becoming 0 |
| array index | checked on read and write; `index i is outside array a (size n, valid 0 to n-1)` on stderr, exit 1 |
| array size | `ints(n)` rejects `n < 0`, overflow and allocation failure with a sentence |
| `/`, `//`, `%` | divisor zero stops with `division by zero`, exit 1; `INT64_MIN / -1` is defined |
| integer overflow | wraps: code is compiled with `-fwrapv` (falling back to plain C99 if the compiler rejects the flag) |
| allocation | every `malloc`/`realloc`/`calloc` goes through a checked helper; failure prints `out of memory` |
| string sizes | size arithmetic for `html_escape` and `str_repeat` is overflow-checked before allocation |
| link output | only `http`, `https`, `mailto`; control characters stripped; HTML-escaped both sides |
| HTML output | all printed text and `ask` prompts are escaped; only generated `<a>` markup is raw |
| missing files | `read_file` / `line_at` / `file_size` return empty/zero, never crash |

The cost is one predictable branch per array access and per division: about 5%
on the sieve benchmark, within noise elsewhere. There is no sandbox: the
program runs with the invoking user's permissions, and `random from` is not a
cryptographic generator. Both are restated in §14.

---

## 9. Extending the language without touching the grammar

The requirement is a language that can host **150–250 (and eventually
thousands of) functions without its core syntax changing**. Roy's design makes
that true by construction:

1. **One calling convention.** Every callable — user function, builtin, future
   library function — is `name(args)`. Adding a function adds a name to an
   environment, never a production to the grammar.
2. **Libraries are source files.** `import "std/json.roy"` splices ordinary
   Roy code; the parser, type checker and code generator already handle it.
3. **Builtins are a name→codegen table.** A new primitive is a new entry in the
   generator's dispatch (`len`, `sqrt`, … are a flat list), not a new syntax
   rule. The 45 shipped builtins already exercise every category the target
   surface needs: scalar math, text, allocation, file I/O, time, randomness,
   and assertions.
4. **Uniform value-first argument order.** Methods are just functions with the
   receiver first (`len(s)`, `push(a, x)`, `split(s, sep)`), so collections and
   strings need no operator or dot-syntax extension.
5. **Namespacing without dots.** Modules group names by file and by a naming
   convention (`json_parse`, `path_join`, `dt_format`). Optional `import … as`
   aliasing and `use` re-export are planned as *library-level* features, still
   without dot expressions.
6. **The proof already ships.** Thirty eight `lib/*.roy` modules add 638 functions using
   only the builtins and no compiler change; the same pattern scales to the
   remaining surface. `roy prompt` hands a model the
   closed grammar; `roy check --json` closes the write-then-repair loop.

Therefore the growth path is additive: more `.roy` modules, more table entries,
more tests. The grammar in §3 is closed; the library in §10 is open.

---

## 10. Planned standard library (target surface, ~200 names)

Status: ✅ implemented · 🚧 partial / in progress · ◻ specified, not yet built.

### 10.1 `math` (extend the builtins) — 18 planned, 18 exist (0.25)

`cbrt` ✅ (0.25), `hypot` ✅ (0.25), `atan2` ✅ (0.25), `asin` ✅ (0.25), `acos` ✅ (0.25), `atan` ✅ (0.25),
`sinh`/`cosh`/`tanh` ✅ (0.25), `log2` ✅ (0.25), `trunc` ✅ (0.25), `clamp` ✅ (0.25), `gcd` ✅ (0.25),
`lcm` ✅ (0.25), `is_nan` ✅ (0.25), `is_inf` ✅ (0.25), `pi()` ✅ (0.25, a call, like `now()`), `e()` ✅ (0.25, a call).
`clamp`, `gcd` and `lcm` also existed as pure Roy functions in `lib/num.roy` before 0.25; the builtins win when both are in scope, and they agree on every tested value. The `lib/num.roy` versions take whole numbers only; the `clamp` builtin also takes decimals.

### 10.2 `strings` — 18 planned, 18 exist (0.25)

`split(s, sep) -> [str]` ✅ (0.17), `join(list, sep) -> str` ✅ (0.17), `trim_start` ✅ (0.25),
`trim_end` ✅ (0.25), `replace_all` ✅ (0.25), `index_of` ✅ (0.17 for lists, 0.25 for text), `last_index_of` ✅ (0.25), `pad_left` ✅ (0.25),
`pad_right` ✅ (0.25), `count_sub` ✅ (0.25), `is_digit` ✅ (0.25), `is_alpha` ✅ (0.25), `is_space` ✅ (0.25),
`to_upper_first` ✅ (0.25), `lines(s)` ✅ (0.25, a list, not `[str]`), `chars(s)` ✅ (0.25, a list, not `[str]`),
`format(value, pattern)` ✅ (0.18), `parse_int(s) -> int` ✅ (0.19, stops on bad text), `parse_float(s) -> float` ✅ (0.19), `is_number(s) -> bool` ✅ (0.19).
`replace` already replaced every match, so `replace_all` is the same call under a clearer name. `trim_start`, `trim_end`, `pad_left`, `pad_right` and `is_digit` also existed as pure Roy functions in `lib/text.roy` before 0.25; the builtins win when both are in scope, and they agree on every tested value. `index_of` on text finds the first match of the needle and gives back -1 when it is missing.

### 10.3 Lists (typed arrays + a growable mixed list; generic `[T]` planned) — 22 planned, 20 exist (0.17)

`push(xs, v)` ✅ (a `val` list made by `list()` or read from JSON),
`xs[i] = v` ✅, `pop(a)` ✅ (0.17), `insert(a, i, x)` ✅ (0.17), `remove(a, i)` ✅ (0.17),
`clear(a)` ✅ (0.17), `slice(a, lo, hi) -> [T]` ✅ (0.17), `concat(a, b) -> [T]` ✅ (0.17),
`index_of(a, x) -> int` ✅ (0.17), `contains_item(a, x) -> bool` ✅ (0.17), `sort(a)` ✅ (0.17),
`sort_by(a, f)` ✅ (0.17, f is a function name), `reverse(a)` ✅ (0.17), `min_of(a)` ✅ (0.17), `max_of(a)` ✅ (0.17), `sum(a)` ✅ (0.17),
`map(a, f) -> [T]` ✅ (0.17, f is a function name), `filter(a, f) -> [T]` ✅ (0.17), `reduce(a, f, init)` ✅ (0.17),
`any(a, f)` ✅ (0.17), `all(a, f)` ✅ (0.17), `zip(a, b)` ✅ (0.20), `enumerate(a)` ✅ (0.20).
`map`/`filter`/`reduce`/`any`/`all`/`sort_by` work on a `val` list and on `[int]`, `[float]`, `[str]` and `[bool]` (0.20 for `[float]`, 0.23 for `[str]` and `[bool]`). A callback is a defined function named in the call, for example `map(xs, double_it)` where `double_it(v: val) -> val` returns `box(...)`; lambdas work too (0.20), written `x => x * 2`, as a callback only, with no capture. A callback cannot be passed through a user-defined function: a recipe that takes a function name and hands it on to `map` stops with a sentence. So `group_by` (0.25) is a builtin, not a library function.

### 10.4 `dict` — 12 planned, 12 exist (0.17)

`dict()` ✅, store with `d[k] = v` ✅, `get(d, k, spare)` ✅, `has(d, k)` ✅,
`del_key(d, k)` ✅, `keys(d)` ✅, `key_at(d, i)` ✅, `len(d)` ✅ (this is
`size`), `values(d)` ✅ (0.17), `items(d)` ✅ (0.17),
`merge(d, other)` ✅ (0.17), `from_pairs(list)` ✅ (0.17), `to_pairs(d)` ✅ (0.17).
`values(d)` ✅ (0.17) and `items(d)` ✅ (0.17) also exist now; `to_pairs` is `items`.
Deep comparison exists already, as `same(a, b)` ✅

### 10.5 `set` — 8 planned, 8 exist (0.17)

`set()` ✅ (0.17), `add(s, x)` ✅ (0.17), `discard(s, x)` ✅ (0.17), `has(s, x)` ✅ (0.17),
`union(a, b)` ✅ (0.17), `intersect(a, b)` ✅ (0.17), `diff(a, b)` ✅ (0.17), `to_list(s)` ✅ (0.17).
A set is a new Roy type, `set`, with unique members of any type, in insertion order. It has no numbered slots: walk it with `for x in s:` or turn it into a list with `to_list(s)`. Membership is tested with `same()`, so a set is order-insensitive for `same()` too. A set prints like a list, for example `["ada", "bo"]`, and `kind_of(s)` says `set`.

### 10.5a `tuple` — 6 planned, 6 exist (0.18)

`pair(a, b) -> tuple` ✅ (0.18), `triple(a, b, c) -> tuple` ✅ (0.18),
`to_tuple(xs) -> tuple` ✅ (0.18), `first(t)` ✅ (0.18), `second(t)` ✅ (0.18),
`third(t)` ✅ (0.18), `to_list(t)` ✅ (0.18, shared with sets).
A tuple is a new Roy type, `tuple`: values together in order, that cannot be
changed. It reads by number (`t[0]`, `first(t)`), walks with `for x in t:`,
and `kind_of(t)` says `tuple`. A list helper that would change it stops with
a sentence; turn it into a list with `to_list(t)` first.

### 10.5b `struct` — 4 planned, 4 exist (0.18)

`struct("Name", pairs) -> struct` ✅ (0.18), `as_struct(d, "Name") -> struct` ✅ (0.18),
`struct_name(s) -> str` ✅ (0.18), `to_dict(s) -> dict` ✅ (0.18).
A struct is a new Roy type, `struct`: a record with a name. Every record
helper works on it (`s["x"]`, `keys(s)`, `values(s)`, `get`, `has`, `merge`),
and it prints with its name, for example `Point{"x":3,"y":4}`, while
`json_text(s)` writes a plain JSON object, so a struct round-trips as JSON.
Two structs are only the same when their names match as well as their fields.

### 10.5c `match` / `choose` — exists (0.18)

`match value:` ✅ (0.18), `choose value:` ✅ (0.18, the plain-words form),
`case value:` ✅ (0.18), `when value:` ✅ (0.18), `otherwise:` ✅ (0.18).
A case lists one or more values; `otherwise` catches everything else. The
value is read once, so a call in the match line runs once, not once per case.
Match works on numbers, text, true/false and stored values.

### 10.5d `format` and `describe` — exist (0.18)

`format(value, pattern) -> str` ✅ (0.18), `describe(v) -> str` ✅ (0.18).
`format` takes plain words: `"money"` ($1,234.56), `"rupees"` (₹12,34,567.89,
Indian groups), `"percent"` (0.25 becomes 25%), `"commas"` (1,234,567.89),
`"2 decimals"` / `"0 decimals"`, or a C pattern like `"%.2f"` for an AI that
already knows it. `describe` explains any value in plain words, for a person
reading it: `describe(pair(1, "two"))` is `a tuple with 2 items: the number 1,
the text "two"`.

### 10.5e Errors as values — exists (0.19)

`attempt(f)` ✅ (0.19), `fail("what went wrong")` ✅ (0.19),
`defer(clean_up)` ✅ (0.19), `copy(v)` ✅ (0.19), `memory_used()` ✅ (0.19).
There are no exception classes and no `try`/`catch`/`throw` words. Instead
`attempt(f)` runs a recipe that takes nothing and gives back a stored value,
and gives back a record: `ok` (true/false), `value` (the value, or nothing)
and `error` (the plain sentence, or empty text). Every runtime error goes
through the same channel, so a bad index, a missing key, bad JSON, division
by zero, a tuple change and a `fail()` are all catchable the same way.
`exit()` is a deliberate stop and is not caught. `defer(f)` runs a recipe
that takes nothing and gives nothing back, when the current recipe returns
or when an error unwinds it, last registered first. `copy(v)` is a deep copy
of a stored value. `memory_used()` is the bytes held right now, so a loop
that grows can be seen. `arena_begin()` ✅ (0.24) and `arena_end()` ✅ (0.24)
open and close a scratch arena: everything made inside it is freed at once
when it ends, and `memory_used()` drops back. A value made inside an arena
must not be kept after it ends, and Roy does not warn about that yet, so the kept value points at freed memory. An error that unwinds past an arena frees
it, so a recipe caught by `attempt()` never leaves an arena open.

### 10.5f Threads, channels, and the network — exists (0.20)

`spawn(f)` ✅ (0.20), `wait(t)` ✅ (0.20), `mutex()` ✅ (0.20), `lock(m)` ✅ (0.20),
`unlock(m)` ✅ (0.20), `channel()` ✅ (0.20), `send(ch, v)` ✅ (0.20),
`recv(ch)` ✅ (0.20), `async(f)` ✅ (0.20), `await(f)` ✅ (0.20),
`http_get(url)` ✅ (0.20), `http_post(url, body)` ✅ (0.20),
`serve(port, handler, n)` ✅ (0.20).
A thread runs a recipe that takes nothing, or one or two whole numbers, like
a channel or mutex number: `spawn(sender, ch)`. A value travels through a
channel, never by sharing a name, because the record and list runtime is not
locked. `async(f)` gives back a future number, and `await(f)` waits for the
value it made. A thread that fails stops the whole program unless it uses
`attempt()` inside the thread. HTTP is `http://` and `https://` (0.23), with
the certificate checked against the system roots, and through a proxy when
one is set. `serve` answers that many requests on a port, with a
recipe that takes the path as text and gives back the reply as text. Raw
sockets ✅ (0.23) and sqlite ✅ (0.23) are in §10.5i. `format(value, "date")`, `"time"` and
`"datetime"` ✅ (0.20) read a timestamp from `now()` as a date and time.

### 10.5g Packages, docs, the debugger, and CI — exists (0.21)

A package is a folder with a `roy.toml` manifest (`[package]` with a name,
a version and a description, and a `[dependencies]` table) and a `main.roy`.
`roy publish <folder>` copies it into the local registry, which lives in
`~/.roy/registry/<name>/<version>/` and needs no network and no account.
`roy install <name>` installs the latest published version from the
registry into `./roy_packages/<name>/`, and records it in the project's
`roy.toml`. `roy install <folder>` installs from a folder instead.
`roy update` re-installs every dependency at the latest published version.
`roy list` lists the packages in `./roy_packages/`. A program imports a
package by name: `import "pkg:greet"` reads `roy_packages/greet/main.roy`
from the project root. `roy project` writes a `roy.toml` for a new project.
`roy doc <file>` writes Markdown from every top-level recipe, with the
comment lines written just above it; `roy doc --project` writes `DOCS.md`
for the whole project; `roy doc --api` writes `API.md` from the builtin
table. `roy debug <file>` builds with the debugger on and runs the program:
a failure prints the Roy line and the call stack, and `roy debug --trace`
prints every line as it runs, to stderr. `roy ci` runs the test suite, the
doctor, and the formatter, and exits 0 only when all three pass. A remote
registry ✅ (0.24) is a web address serving an `index.json` that names
packages and the git address each lives at: `roy registry add <url>`
records it, `roy registry list` shows it, `roy registry remove <url>`
drops it, and `roy install <name>` reads the local registry first, then
each remote registry in turn. Publishing to a remote registry is the
registry owner's job: they add the package to the index. Packages in the
public registry are expected to be signed with `roy keys` and
`roy publish`; installing an unsigned package asks for a clear yes at
the terminal, and scripts pass `roy install --yes` or set
ROY_ALLOW_UNSIGNED=1 only when the source is trusted. GDB and LLDB
integration ✅ (0.23): `roy gdb prog.roy 5` and `roy lldb prog.roy 5`
open the debugger and stop at those Roy lines, and a Roy name is
`b_<name>` inside the debugger. The generated C carries `#line` directives
so a C debugger can map its lines back to Roy source. `roy ci --github`
✅ (0.24) writes the GitHub Actions workflow that runs the suite on Linux,
macOS and Windows, at every build level.

### 10.5h Performance — exists (0.22)

`parallel for i in range(n):` ✅ (0.22) splits the iterations across
threads, on OpenMP. Each iteration writes its own slot, so no two threads
share a value; a parallel for cannot `break` or `return`, and it only walks
a range, never a collection. The build links `-fopenmp` when the generated
C carries an OpenMP pragma. `roy run prog.roy --lto` ✅ (0.22) adds
link-time optimisation, and `roy run prog.roy --pgo` ✅ (0.22) builds once
to gather a profile, runs the program, then builds again with the profile.
`roy bench` ✅ (0.22) builds every benchmark in `bench/` at `-O2`, `-O3
-march=native`, `--lto` and `--pgo`, times each, checks every mode prints
the same result, and writes the table to `bench/RESULTS.md`. Measured on
this machine (best of 3 runs): fib wins with `--pgo`, loop wins with
`--fast`, sieve and mapbench win with `--lto`, and the parallel parsum is
about 1.25x the serial one. The parallel win is limited by how many cores
the machine has. `-O3 -march=native` is not always faster than `-O2`. A
`#pragma GCC ivdep` before a `for` loop was tested and gave no win, so it
was not shipped.

### 10.5i Generic arrays, https, sqlite, sockets — exists (0.23)

Generic arrays ✅ (0.23): `[str]` and `[bool]` are real array types, like
`[int]` and `[float]`. `strs(n)` and `bools(n)` make them, a slot reads and
writes with `a[i]`, and a wrong value in a slot is a compile error, not a
silent wrong answer. `len`, `sort`, `index_of`, `contains_item`, `reverse`,
`min_of`, `max_of`, `map`, `filter`, `reduce`, `any`, `all` and `sort_by`
all work over `[str]` and `[bool]`, and `for x in a:` walks them. A `[bool]`
is stored as whole numbers, 0 for false and 1 for true.

https ✅ (0.23): `http_get` and `http_post` now work over https as well as
http, on OpenSSL, with the server's certificate checked against the
system's trusted roots. When `https_proxy` or `http_proxy` is set, external
requests go through that proxy, https by a CONNECT tunnel and http with
the full address, while hosts in `no_proxy` are reached directly. A program
that never uses http links without OpenSSL, so the dependency is only
there when it is used.

sqlite ✅ (0.23): `db_open(path)` opens a sqlite database file and gives
back its number; `db_exec(db, sql)` runs a statement that changes the
database; `db_query(db, sql)` runs a SELECT and gives back a list of
records, one per row, with the column names as keys and whole numbers,
decimals, text or nothing as values; `db_close(db)` closes it. A bad
statement stops with a sentence that `attempt()` can catch. The library is
linked by path when a program uses a database.

Raw sockets ✅ (0.23): `socket_connect(host, port)` opens a plain TCP
socket and gives back its number; `socket_send(sock, text)` sends text;
`socket_recv(sock)` reads up to 4096 bytes, an empty string means the other
side closed; `socket_close(sock)` closes it. A reply can arrive in more
than one read, so a program that needs the whole reply reads in a loop.

Packages over git ✅ (0.23): `roy install <git address>` clones the
repository and installs the package from it, the same as installing from
a folder. An address is a `https://`, `http://`, `git@` or `file://` address,
or one ending in `.git`.

### 10.6 `random` — 8 planned, 8 exist (0.25)

`seed` ✅, `rand_int` ✅, `rand_float` ✅, `choice(list)` ✅ (0.25),
`shuffle(list)` ✅ (0.25), `sample(list, k)` ✅ (0.25), `rand_bool()` ✅ (0.25), `uuid()` ✅ (0.25).
`choice` takes a list only, not an array. `uuid` is version 4. All of them
run on the same xorshift generator as `rand_int`, seeded by `seed`.

### 10.7 `time` / `datetime` — 18 planned, 18 exist (0.25)

`now` ✅, `day_of_week` / `day_name` / `is_weekend` ✅ in `lib/dates.roy`,
`monotonic()` ✅ (0.25), `sleep` ✅, `time_parts(t)` ✅ (0.25), `format_time(t, fmt)` ✅ (0.25),
`parse_time(s, fmt)` ✅ (0.25), `year/month/day/hour/minute/second(t)` ✅ (0.25),
`add_seconds(t, n)` ✅ (0.25), `diff_seconds(a, b)` ✅ (0.25), `date_today()` ✅ (0.25),
`weekday(t)` ✅ (0.25), `iso(t)` ✅ (0.25), `from_iso(s)` ✅ (0.25), `days_in_month(y, m)` ✅ in `lib/dates.roy`,
`is_leap(y)` ✅ in `lib/dates.roy`.
`add_seconds` and `diff_seconds` return a decimal, so a timestamp with a
fraction keeps its fraction. `second(t)` also takes a timestamp now, not
only a tuple. `weekday` is 0 for Sunday through 6 for Saturday, the same
as `lib/dates.roy` `day_of_week`. `from_iso` reads `2026-11-28`, with a time
after a `T` or a space, and stops with a sentence on bad text.

### 10.8 `os` / `sys` / `pathlib` — 22 planned (21 exist)

`env_var` ✅, `read_file` ✅, `set_env(k, v)` ✅ (0.20), `args()` ✅ (0.25), `cwd()` ✅ (0.20),
`chdir(p)` ✅ (0.20), `list_dir(p)` ✅ (0.19), `mkdir(p)` ✅ (0.19, as `make_dir`),
`rmdir(p)` ✅ (0.20), `rename(a, b)` ✅ (0.19, as `rename_file`), `copy_file(a, b)` ✅ (0.19),
`delete_file` ✅, `write_file` ✅, `path_join(a, b)` ✅ (0.19),
`path_base(p)` ✅ (0.19), `path_dir(p)` ✅ (0.19), `path_ext(p)` ✅ (0.19),
`path_abs(p)` ✅ (0.20), `file_exists` ✅, `tmp_dir()` ✅ (0.20), `platform()` ✅ (0.20), `exit` ✅.
`read_lines(path)` ✅ (0.19), `write_lines(path, lines)` ✅ (0.19),
`append_lines(path, lines)` ✅ (0.19), `is_dir(path)` ✅ (0.19).
Every file call returns 1 when it worked and 0 when it did not, including
`write_file` and `delete_file`, which returned 0 on success before 0.19
against their own documentation; that was fixed in 0.19.

### 10.9 `json` — 5 planned, 4 exist (0.15)

`json_parse(text) -> val` ✅, `json_text(v) -> str` ✅ (this is
`json_stringify`), `json_ok(text) -> bool` ✅, paths as
`data["rows"][0]["total"]` ✅, `json_pretty(v)` ✅ (0.25, two-space indent), `json_set(v, path, x)` ◻
(write `data["rows"][0]["total"] = x` instead; this one stays unbuilt by
design, not by oversight).

### 10.10 `csv` — 8 planned, 8 exist (0.18)

`csv_read(path) -> [[str]]` ✅ (0.18), `csv_write(path, rows) -> int` ✅ (0.18, 1 means it worked),
`csv_parse(text) -> [[str]]` ✅ (0.18), `csv_parse_line(line) -> [str]` ✅ (0.18),
`csv_quote(field) -> str` ✅ (0.18), `csv_text(rows) -> str` ✅ (0.18),
`csv_dicts(rows) -> [dict]` ✅ (0.18, first row is headers),
`csv_from_dicts(dicts) -> [[str]]` ✅ (0.18, headers first).
A table is a list of rows, each a list of text; `csv_dicts` turns it into a list
of records, so a spreadsheet reads like named values. `lib/tables.roy` adds
`column`, `sum_column`, `filter_by`, `headers` and `table_text` on that shape.

### 10.11 `re` (regex) — 6 planned, 6 exist (0.25)

`re_match(p, s) -> bool` ✅ (0.25), `re_find(p, s) -> str` ✅ (0.25),
`re_find_all(p, s) -> [str]` ✅ (0.25), `re_replace(p, repl, s)` ✅ (0.25),
`re_split(p, s)` ✅ (0.25), `re_groups(p, s)` ✅ (0.25).
POSIX extended regex. `re_match` is a search, not an anchored match: a
pattern that appears anywhere in the text matches, so use `^` and `$` to
anchor it. `re_replace` reads `\1` through `\9` in the replacement from
the Roy string literally. A bad pattern stops with the regex error as a
sentence, which `attempt()` can catch.

### 10.12 `http` / `socket` / networking — 12 planned, 12 exist (0.27)

`http_get(url)` ✅ (0.20), `http_post(url, body)` ✅ (0.20), `http_status(url)` ✅ (0.25),
`url_encode(s)` ✅ (0.25), `url_decode(s)` ✅ (0.25), `http_headers(url)` ✅ (0.25),
`socket_connect(host, port)` ✅ (0.23), `socket_send(s, data)` ✅ (0.23),
`socket_recv(s)` ✅ (0.23), `socket_close(s)` ✅ (0.23), `resolve(host)` ✅ (0.25),
`serve(port, handler, n)` ✅ (0.20, reworked 0.26, binary files 0.27).
`http_get` and `http_post` give back a record with `status`, `body` and,
since 0.25, `headers`: the header names lowercased, the values trimmed.
`http_status` and `http_headers` send a HEAD request. `resolve` gives back
the first address, which may be IPv6. Raw sockets connect directly, with
no proxy. `serve` changed in 0.26: the handler now takes a request record
with `method`, `path` and `body`, and gives back text (a 200 page in HTML)
or a record with `status`, `type`, `body` and `location`; a count of 0 runs
until the program is stopped. The old handler shape, `(path: str) -> str`,
no longer compiles, and the three places that used it (the concurrency
suite, the network suite and the concurrency example) were updated. A
request body is read up to 64k; a longer body is cut off. `lib/web.roy`
builds on this: HTML helpers, routing, static files, forms and JSON.

### 10.13 Concurrency — 10 planned, 10 exist (0.20)

`spawn(fn)` ✅ (0.20), `wait(t)` ✅ (0.20), `mutex()` ✅ (0.20), `lock(m)` ✅ (0.20), `unlock(m)` ✅ (0.20),
`channel()` ✅ (0.20), `send(ch, v)` ✅ (0.20), `recv(ch)` ✅ (0.20), `async(fn)` ✅ (0.20), `await(t)` ✅ (0.20).
The shipped names are `spawn` and `wait`, not `thread` and `join`: `join`
is already the string builtin, and its C name collided. `spawn` takes a
recipe that takes nothing, or one or two whole numbers.

### 10.14 `sqlite` — 8 planned, 8 exist (0.25)

`db_open(path)` ✅ (0.23), `db_close(db)` ✅ (0.23), `db_exec(db, sql)` ✅ (0.23),
`db_query(db, sql) -> rows` ✅ (0.23), `db_param(db, sql, args)` ✅ (0.25), `db_begin(db)` ✅ (0.25),
`db_commit(db)` ✅ (0.25), `db_rollback(db)` ✅ (0.25).
`db_param` binds the items of a list to the `?` slots, in order: a whole
number or true/false binds as a whole number, a decimal as a decimal, text
as text, anything else as nothing. It gives back the rows for a SELECT and
1 for a statement that changes the database.

### 10.15 `logging` — 6 planned, 6 exist (0.25)

`log_debug(msg)` ✅ (0.25), `log_info(msg)` ✅ (0.25), `log_warn(msg)` ✅ (0.25), `log_error(msg)` ✅ (0.25),
`log_set_level(n)` ✅ (0.25), `log_to_file(path)` ✅ (0.25).
Levels are debug 0, info 1, warn 2, error 3, and the default level is 1,
so debug lines stay hidden until `log_set_level(0)`. A line writes to
stderr, or to the file set by `log_to_file`, as `[level] message`, with
the level named. `log_set_level` clamps its argument to 0..3.

### 10.16 `unittest` / assertions — 6 planned, 6 exist (0.25)

`check` ✅, `assert_eq(a, b, msg)` ✅ (0.25), `assert_true(x, msg)` ✅ (0.25),
`assert_throws(fn, msg)` ✅ (0.25), `test_summary()` ✅ (0.25), `run_tests()` (CLI) ✅.
`check` and the asserts all count towards the same totals, and the program
exits 1 when any of them fails. `assert_throws` takes a recipe that takes
nothing and gives back a value; it passes when the recipe stops.

### 10.17 `collections` / `itertools` / `functools` — 18 planned

`range_list(a, b)` ✅ (0.25, in `lib/collections.roy`), `repeat_list(x, n)` ✅ (0.25, in `lib/collections.roy`), `chunk(list, n)` ✅ (0.25, in `lib/collections.roy`),
`flatten(list)` ✅ (0.25, in `lib/collections.roy`, one level), `unique(list)` ✅ (0.17, as `unique_list` in `lib/collections.roy`), `group_by(list, f)` ✅ (0.25, a builtin, because a callback cannot pass through a user function),
`counter(list)` ✅ (0.25, in `lib/collections.roy`), `default_dict()` ◻, `deque()` ◻, `pair(a, b)` ✅ (0.18, a tuple),
`enumerate_list(l)` ✅ (0.25, in `lib/collections.roy`), `chain(a, b)` ✅ (0.25, in `lib/collections.roy`), `zip(a, b)` ✅ (0.20), `enumerate(xs)` ✅ (0.20), `lambda x => x * 2` ✅ (0.20, as a callback only, no capture), `take(l, n)` ✅ (0.17, in `lib/collections.roy`), `drop(l, n)` ✅ (0.17, in `lib/collections.roy`),
`cycle(l, n)` ✅ (0.25, in `lib/collections.roy`), `compose(f, g)` ◻, `partial(f, x)` ◻, `identity(x)` ◻.
`counter` keys its counts by the text of each item, so the number 1 and
the text "1" count as the same key. `compose`, `partial` and `identity`
need first-class functions, which Roy does not have; they stay unbuilt.
`default_dict` and `deque` are named types that were never built.

**Total specified surface: 935 implemented ✅ (297 builtins + 638 in `lib/`), 74 test suites, plus the Phase 5 ecosystem commands**
across 38 modules — past the "150–250 built-ins" target, and the rest grows
additively. The planned surface is listed in §10; its ✅ marks are kept in
sync with the shipped builtin table.

---

## 11. Feature checklist

Mapping of the requested general-purpose feature set to status.

| Area | Feature | Status |
|---|---|---|
| I/O | `print`/`say`/`show`, comma-separated values | ✅ |
| I/O | read line from stdin (`ask`) | ✅ |
| Variables | inferred, typed, immutable-type reassignment | ✅ |
| Data types | int, bool, float, str, link | ✅ |
| Values | `true` / `false` are read anywhere and printed everywhere | ✅ (0.16) |
| Data types | record (`dict`) and mixed list (`val`) holding any type | ✅ (0.15) |
| Data types | set, tuple, generic `[T]` | 🚧 (set ✅ 0.17; tuple ✅ 0.18; generic `[T]` ◻) |
| Collections | `[int]`, `[float]` with indexing & assignment | ✅ |
| Collections | `push(xs, v)`, `len`, indexing, `keys`/`key_at`, `same` | ✅ (0.15) |
| Collections | pop/insert/slice/map/filter | ✅ (0.17) |
| Collections | zip, enumerate, [float] callbacks | ✅ (0.20) |
| Control | `if/elif/else`, `while`, `for range`, `for x..y` | ✅ |
| Control | `match`/`case` pattern matching | ✅ (0.18, also `choose`/`when`) |
| Concurrency | threads, mutexes, channels, futures (`spawn`/`wait`, `async`/`await`) | ✅ (0.20) |
| Network | HTTP client and tiny server (`http_get`, `http_post`, `serve`) | ✅ (0.20, plain http only) |
| Ecosystem | package manifest, local registry, install/update | ✅ (0.21) |
| Ecosystem | doc generator (`roy doc`) | ✅ (0.21) |
| Ecosystem | debugger with line trace and call stack (`roy debug`) | ✅ (0.21) |
| Ecosystem | CI runner (`roy ci`) | ✅ (0.21) |
| Performance | `parallel for` on OpenMP | ✅ (0.22) |
| Performance | LTO and PGO build flags (`--lto`, `--pgo`) | ✅ (0.22) |
| Performance | benchmark command (`roy bench`) | ✅ (0.22) |
| Types | generic arrays `[str]` and `[bool]` | ✅ (0.23) |
| Network | https with certificate checks, proxy support | ✅ (0.23) |
| Storage | sqlite (`db_open`, `db_exec`, `db_query`, `db_close`) | ✅ (0.23) |
| Network | raw TCP sockets | ✅ (0.23) |
| Ecosystem | packages over git (`roy install <git address>`) | ✅ (0.23) |
| Ecosystem | CI build matrix (`roy ci --matrix`) | ✅ (0.23) |
| Debugging | GDB and LLDB integration (`roy gdb`, `roy lldb`) | ✅ (0.23) |
| Memory | arenas (`arena_begin`, `arena_end`) | ✅ (0.24) |
| Ecosystem | remote registries (`roy registry`, index.json) | ✅ (0.24) |
| Ecosystem | cross-platform CI (`roy ci --github`) | ✅ (0.24) |
| Errors | errors as values (`attempt`/`fail`/`defer`) | ✅ (0.19, no exception classes) |
| Files | line iteration, paths, folders (`read_lines`, `path_join`, `list_dir`) | ✅ (0.19) |
| Functions | typed/untyped params, inferred returns, recursion | ✅ |
| Functions | lambdas / first-class functions | 🚧 (callbacks by name ✅ 0.17, for example `map(xs, double_it)`; lambdas ✅ 0.20, as a callback only, no capture) |
| Functions | generators / `yield` | ◻ |
| Functions | `async`/`await` | ◻ |
| Operators | arithmetic, `//`, `%`, comparison, `and`/`or`/`not` | ✅ |
| Operators | bitwise `& | ^ << >> ~` | ◻ |
| Strings | 20+ text operations (see §6.3) | 🚧 (13 of ~30) |
| Strings | value written inside text: `"total {n}"` | ✅ (0.16) |
| Strings | split / join | ✅ (0.17) |
| Math | 15 functions + constants | 🚧 (15 of ~30) |
| Conversions | `to_int`/`to_float`/`to_text` | ✅ |
| Conversions | `as_int`/`as_float`/`as_text`/`as_bool`/`kind_of` on a stored value | ✅ (0.15) |
| Serialisation | JSON in and out (`json_parse`, `json_ok`, `json_text`), escapes, `\uXXXX`, surrogate pairs | ✅ (0.15) |
| Text | triple-quoted blocks kept exactly as typed | ✅ (0.15) |
| Text | Python `f"x {n}"` and JavaScript `` `x ${n}` `` are read as Roy text | ✅ (0.16) |
| Text | `{{`, `}}` and `\{` write one real brace; single quotes never fill in | ✅ (0.16) |
| Errors | try/catch exceptions | ◻ |
| OOP | classes, methods, inheritance | ◻ |
| Modules | `import "file.roy"`, de-dup, relative paths | ✅ |
| Modules | package registry / `roy install` | ◻ |
| Files | read/write/exists/delete | ✅ |
| Files | append, line iteration, binary | ◻ |
| Iterators | `for x in collection` | ✅ (0.17) |
| Functional | map/filter/reduce/compose | 🚧 (map/filter/reduce ✅ 0.17; compose ◻) |
| Memory | no GC, `calloc` arrays | ✅ (by design) |
| Memory | safe collections, arenas | ◻ |
| Concurrency | threads, async, channels | ◻ |
| Networking | http client/server, sockets | ◻ |
| Serialization | CSV, TOML, base64 | 🚧 (CSV ✅ 0.18; TOML, base64 ◻) |
| Testing | `check` + `roy test` runner | ✅ |
| System | env vars, time, sleep, exit | ✅ |
| Debugging | `roy debug` line trace and call stack, `roy gdb`, `roy lldb` | ✅ |
| REPL | `roy repl` (replay-based) | ✅ |
| Formatter | `roy fmt` normalises indentation, takes files or directories, and `--check` reports instead of writing | ✅ (0.16) |
| Syntax | one-line block bodies (`if x: say "y"`) | ✅ |
| Teaching | `roy learn` — 36-lesson course in three tracks, Start, Build and Expert | ✅ |
| Non-coders | `make` / `put … into` / `show me`, `roy explain` narration | ✅ |
| AI input | accepts `&&` `\|\|` `!` `true` `false` `else if` `;` from other languages | ✅ |
| AI repair | `roy fix` rewrites foreign syntax, leaving strings/comments alone | ✅ |
| AI guards | mixed `and`/`or`, text conditions, `=` in conditions, foreign keywords | ✅ |
| Learning | `roy learn`, `roy explain`, `roy practice` (10 self-checking exercises), `roy try` | ✅ |
| Safety | bounds-checked arrays with `len`, division-by-zero errors, checked allocation | ✅ |
| Web safety | scheme allow-list for links, escaped HTML output | ✅ |
| Zero extra material | course, hints and progress live inside the toolchain; no website, course or plugin | ✅ |
| Scripting | `roy file.roy`, `roy new`, shebang, args, stdin, append | ✅ |
| AI tooling | `roy prompt` card, repair hints, `--json` on every command, fixed exit codes | ✅ (0.16) |
| AI surface | `roy api` lists every builtin, type, word, module, command and exit code | ✅ (0.16) |
| AI round-trip | diagnostics carry the exact source line (`text`), so no file open is needed | ✅ (0.16) |
| AI convention | `roy agents` prints `AGENTS.md`, and `roy project` writes it | ✅ (0.15) |
| AI shapes | `xs.append(v)`, `json.loads(t)`, `d.get(k)`, `{}` and `[]` literals work as records and lists | ✅ (0.15) |
| Multi-error | statement-boundary recovery reports up to 12 problems per pass, one per line | ✅ |
| Agent channel | `roy agent` JSON-lines: check, run, test, fix, explain, lib, doctor | ✅ |
| Bounded runs | agent `run`/`test` kill after `timeout` (default 5s, max 30s) | ✅ |
| Self-check | `roy doctor` (python + cc + codegen) | ✅ |
| Library | 381 functions in `lib/`, written in Roy and listed by `roy lib` | ✅ (0.18) |
| Projects | `roy project name` scaffolds main, lib, tests, README and AGENTS.md that run as-is | ✅ |

### 6.6 Guards that remove silent bugs

These four rules exist because each one is a bug in a *different* language
that compiles happily there and then fails at 3 a.m. Here they are errors
whose hint contains the repair:

| rule | what it prevents |
|---|---|
| `and` and `or` on one line must be bracketed: `(a and b) or c` | Python's silent `and` > `or` precedence (`a and b or c`) |
| a text or array value is not a condition | `if name:` is always true for a C string; Python treats `""` as false |
| `=` inside a condition is rejected with a dedicated hint | `if x = 5:` typed instead of `==` |
| words such as `class`, `try`, `lambda`, `async`, `printf`, `console`, `null`, `.length` are unknown *and say so* | a model importing habits from Python/JS/C++ instead of reading the card |

`&&`, `||`, `!`, `true`, `false`, `else if` and a trailing `;` are accepted
outright (§3.2), so muscle memory compiles; `roy fix` (§12.6) rewrites them
into house style. `roy doctor` re-checks the guards on every run.

### 6.7 Built-in diagnostics

Every error carries a repair hint, and `roy check` reports errors without
invoking a C compiler — the loop an AI agent runs after every edit:

```
$ roy check app.roy
error: line 1: `times` is a word the language keeps for itself, so it
        cannot be a variable or function name
  fix: rename it (`times_count`, `times2` or a plain word); `roy api` lists
       every reserved word
line 4: unexpected character '{'
  fix: a record is made with dict(), then filled: d["name"] = "Ada" - { }
       only mean something inside double quotes: "id {n}"
2 problems to fix - one error per line, in file order
```

The parser recovers at statement boundaries: a broken line is recorded, its
rest (and any block under it) is skipped, and the pass continues. Up to
`MAX_ERRORS` (12) problems come back from **one** run, one per line, in file
order. The code generator does the same per function — every function has its
own variables, so a failure in one body never hides a mistake in another. In
`main`, reporting stops after a failed line that defines a name, because the
lines under it would only report knock-on problems.

```
$ roy check app.roy --json
{"ok": false, "file": "app.roy", "line": 1, "text": "def f(times: int):",
 "message": "line 1: `times` is a word the language keeps for itself...",
 "hint": "rename it (`times_count`, `times2` ...)", "count": 2,
 "diagnostics": [
   {"file": "app.roy", "line": 1, "text": "def f(times: int):",
    "message": "line 1: ...", "hint": "line 1: rename it ..."},
   {"file": "lib/helpers.roy", "line": 7, "text": "d["name"] = uppr(x)",
    "message": "line 7: unknown function 'uppr'", "hint": "did you mean 'upper'?"}],
 "note": "one error per line, in file order", "cmd": "check", "code": 1}
```

Errors found inside an imported module name that module, so a mistake in
`lib/helpers.roy` points at `lib/helpers.roy` and not at the file that imported
it.

`text` is that source line exactly as written, so the reader never has to open
the file to understand the mistake. Every `message` is prefixed with its line
number, in text mode and in JSON alike.

`roy prompt` prints a compact language card (grammar, types, builtins, and the
common-mistake rules) intended to be pasted into a model's system prompt.

---

## 12. Command-line interface

```
roy prog.roy [args…]                    run a script directly (like `python f.py`)
roy new    prog.roy                     create a script with a shebang, chmod +x
roy run    prog.roy [args…] [-o out]    compile and run
roy build  prog.roy -o app [--html]     compile to an executable
roy emit   prog.roy [--html]            print the generated C99
roy llvm   prog.roy [--json]            print the generated LLVM IR (see §12.8)
roy run    prog.roy --llvm              compile and run through the LLVM backend
roy build  prog.roy --llvm [-o app]     build through the LLVM backend
roy test   [dir|file.roy] --llvm        run a test suite through the LLVM backend
roy html   prog.roy -o page.html        run, wrap output in an HTML page
roy web    file.roy [--json]            build a website file into index.html,
                                        style.css and script.js; roy run serves it
roy check  [file.roy] [--json]          parse + typecheck only, no binary
roy api    [name|--json]               the whole shipped surface: builtins, types,
                                        keywords, commands, exit codes
roy explain file.roy                    read the program back in plain English
roy practice [n|reset]                 ten self-checking exercises, progress kept
roy try    'say "hi"'                  run one line with no file (reads stdin too)
roy lib    [name] [--source]           list the standard library, or read one module
roy project name                       starter project: main.roy, lib/, tests/, README, AGENTS.md
roy agents [--write|--out f --force]   the AGENTS.md an AI reads for this project
roy agent  ['{"cmd":…}']               JSON-lines channel for AI agents (--capabilities)
roy fix    file.roy [dir]…            rewrite foreign syntax into house Roy
roy prompt                             language card for AI agents
roy doctor                             verify python + cc + codegen
roy learn [n]                          ten beginner lessons
roy test   [dir|file.roy]               run a test suite (exit 4 on a failure)
roy fmt    file.roy [dir]… [--check]    normalise indentation/spacing, or report
roy repl                               interactive session
roy version                            print the version
roy help                               this help
roy install/update/debug               reserved (exit 3 — not available yet)
```

`roy` is a thin executable wrapper around `roy.py`; both work. Only Python 3
and a C compiler (`cc`, gcc or clang) are required. The LLVM backend (§12.8)
is optional: it needs clang plus the LLVM tools (`llvm-as`, `llvm-link`, `opt`,
`llc`, and `llvm-profdata` for `--pgo`) installed on the machine, and `roy doctor` reports them present or
missing in one row without failing the C toolchain when they are absent.

### 12.0 Machine mode: `--json` and fixed exit codes

Every command answers `--json` with **one JSON object** and the same keys, so a
program or an AI agent never has to scrape prose:

```json
{"ok": true, "cmd": "check", "file": "app.roy", "line": 12,
 "text": "say totl", "message": "…", "hint": "…", "code": 0}
```

- `ok` — did the command succeed.
- `cmd` — which command answered (the wrapper folds `roy prog.roy` into `run`).
- `file` / `line` / `text` — **where** the problem is, with the source line
  quoted back, so no file reading is needed to understand a diagnostic.
- `message` / `hint` — the problem and the repair, always a sentence.
- `code` — the process exit code, equal to the table below (present on a
  failure and on commands that report one number).
- Commands whose whole answer is prose (`explain`, `learn`, `prompt`) put
  that text in `text`; commands that report a list put it in `files`,
  `cases`, `checks`, `modules`, `rows` or `c`.
- Long text fields (`c`, `output`, `report`, `card`, `source`) are clipped to
  20 KB and carry a `truncated` flag; the real bytes are on disk.

| exit | meaning |
|------|---------|
| 0 | it worked |
| 1 | the program needs a fix (a Roy error) |
| 2 | the command was wrong (bad flag, unknown verb) |
| 3 | the program ran and reported failure |
| 4 | a check inside a test failed |
| 5 | a file or folder was missing |

`roy api` is the machine-readable description of the language itself:
`{"builtins": [...], "types": [...], "keywords": [...], "english_words": [...],
"operators": {...}, "foreign_names": {...}, "dot_calls": {...}, "library": [...],
"commands": [...], "exit_codes": {...}, "notes": [...]}` — 297 builtins, 144
library functions, every command, in one call. `roy api dict` answers for one
name. `roy doctor` checks that this list has not drifted from the compiler.

### 12.1 Test protocol

A test file calls `check(condition, "label")`. Failed checks print
`FAIL: label` and set a global failure count; `main` returns exit code 1 if any
failed. `roy test` builds and runs every `*.roy` in the target directory and
reports `N passed, M failed`.

### 12.2 Scripts

A `.roy` file is a program and a script. `roy file.roy` is equivalent to
`roy run file.roy`; values after the file name are passed to the program and
read with `arg_count()` / `arg(i)`, with `roy` itself never seeing them.
`roy new` writes a shebang and sets the executable bit, so `./file.roy`
works when the `roy` launcher is on `PATH`. The companion builtins are
`read_line` / `read_stdin` for input, and `write_append`, `line_count`,
`line_at`, `file_size` for files; `scripts/` contains four worked examples.

### 12.3 Plain-English narration (`roy explain`)

`roy explain file.roy` parses the file and prints what it will do as a
numbered-by-indentation English outline — no syntax tree, no jargon:

```
$ roy explain scripts/greet.roy
greet.roy, in plain English:

  remember argument 0 as name
  if name is "", then:
    change name to "world"
  say "hello," and name
  say "you gave" and how many arguments were given and "argument(s)"
```

It reuses the real parser, so it explains exactly the program that will run,
and it is the reading half of the beginner story: `make`/`put`/`show me` let
someone write a line, `roy explain` tells them what they wrote.

### 12.4 REPL

`roy repl` replays the whole session on each input line, compiles it, and prints
only the newly produced output — so state persists, and any line valid in a file
is valid in the REPL. A bare expression is auto-wrapped in `say (...)`.

---

### 12.5 `roy practice` and `roy try`

The toolchain is also the classroom, so a beginner depends on nothing else.
`roy try` compiles and runs a snippet straight from the command line (or from
standard input), inheriting the terminal so `ask` works:

```
$ roy try 'say "hi"'
hi
$ echo 'say 2 + 2' | roy try
4
```

`roy practice` keeps ten exercises in `roy-practice/`. Each is a file whose
starter already compiles; a task paragraph states the required output; the
file is built and run with the exercise's own stdin, and stdout is compared
with the expected text. Passing marks the exercise in `.progress` and writes
the next starter; failing prints expected vs actual plus exactly one hint and
the matching `roy learn N` lesson. `roy practice N` jumps to an exercise and
`roy practice reset` clears progress. The exercises cover printing, values,
input, branching, loops, functions, arrays, text, arithmetic and files — the
same surface the rest of this document specifies, so nothing in the course is
a special case in the implementation.

### 12.6 `roy fix`

`roy fix` is a line-based rewrite of the spellings other languages leave in a
model's hands: `&&` → `and`, `||` → `or`, `!` → `not`, `true`/`false` →
`True`/`False`, `else if` → `elif`, trailing `;` removed, `f"txt {x}"` →
`"txt {x}"`, and a `` `txt ${x}` `` template → `"txt {x}"`. Single-quoted and
`'''...'''` strings and comments are copied byte for byte, so a `'a && b'`
literal or a `# todo;` note is never touched. It rewrites only what it can rewrite mechanically — braces, classes or
`console.log` still fail `roy check`, with a hint saying what to write instead.
The command accepts files or a directory, and reports `already clean` when a
file is already Roy.

```
$ roy fix app.roy
app.roy: 4 change(s)
  2: removed a trailing `;`
  4: `&&` -> `and`
  5: `else if` -> `elif`
```

### 12.7 Agent protocol (`roy agent`)

`roy agent` is the same toolchain behind a machine interface: one JSON object
per line on stdin, one JSON object per line on stdout, flushed per reply. A
malformed line gets an error reply and the channel stays open.

```
$ roy agent
{"id":1,"cmd":"check","source":"x = ]\nsay @\n"}
{"id":1,"cmd":"check","ok":false,"error":"line 2: unexpected character ']'","line":2,
 "hint":"...","diagnostics":[{"file":null,"line":1,"text":"x = ]",
  "message":"...","hint":"..."},{"file":null,"line":2,"text":"say @",...}]}
```

`file` is `null` when the source was passed inline; it names the module when the
problem sits inside an imported file. `text` is that exact source line, so an
agent can see what was written without opening the file.

| command | payload | reply |
|---|---|---|
| `check` | `source` or `file`, `html` | `ok`, or `diagnostics[]` with `{file, line, text, message, hint}` |
| `api` | `name` for one entry | the whole surface: builtins, types, keywords, modules, commands, exit codes |
| `run` | `source`/`file`, `args`, `stdin`, `timeout`, `cwd` | `stdout`, `stderr`, `exit`, `truncated` |
| `dict`/JSON | any `cmd` | records and JSON need no extra command: `{"cmd":"run","source":"say json_parse(\"[1,2]\")[1]"}` |
| `build` | `source`/`file`, `out` | `path` |
| `emit` | `source`/`file` | `c`, `bytes` |
| `test` | `source`/`file` | `failures[]`, `exit` |
| `explain` | `source`/`file` | `text` (plain-English outline) |
| `fix` | `source`/`file` | `source` (normalised), `changes[]` |
| `lib` | `module`, `source` | `modules[]` or one module's `functions[]` |
| `prompt` | — | `card` (the language card) |
| `agents` | — | `file`, `markdown` (the AGENTS.md text) |
| `doctor` | — | `ok`, `checks[]` (`{check, state, detail}`) and `report` |
| `help` / `capabilities` | — | protocol version, command list, notes |

Replies always echo `id` and `cmd`, and always carry `ok`. `run` and `test`
kill the program after `timeout` seconds (default 5, maximum 30), which is what
makes it safe to execute generated code in a loop; it is a time limit, not a
sandbox — the program still has the file access the user gave `roy`.
Single-shot mode (`roy agent '{"cmd":"…"}'`) and `--capabilities` avoid
starting a stream at all.

---

### 12.8 The LLVM backend (0.38, opt-in)

The C backend is the default and is unchanged. The LLVM backend is a second
code generator that emits LLVM IR text directly from the same AST, after the
same checker, so a program the C pipeline accepts is accepted the same way
and a program it rejects is rejected with the same problems. The runtime is
the same C runtime helpers, compiled to bitcode with clang and linked in, so
strings, records, lists, JSON, `attempt`/`fail`/`defer` and the rest behave
the same way. The oracle is exact: the same program run under both backends
must print the same stdout, the same stderr and exit with the same code.

```bash
roy llvm prog.roy                 # print the .ll IR; needs no LLVM tools
roy llvm prog.roy --json          # the IR in the emit envelope (file, bytes, lines, code)
roy llvm prog.roy --debug         # print the IR with DWARF debug info (-g works too)
roy run  prog.roy --llvm          # build through LLVM and run
roy build prog.roy --llvm -o app  # build through LLVM; --fast maps to opt/llc -O3
roy build prog.roy --llvm --debug -o app  # debug build: -O0 with DWARF
roy debug prog.roy --llvm [--trace]  # run with a line trace and call stack, via LLVM
roy gdb prog.roy 5 [--llvm]       # open gdb, stop at Roy line 5 (DWARF, not #line)
roy lldb prog.roy 5 [--llvm]      # open lldb, stop at Roy line 5
roy test tests --llvm            # run the suite through LLVM
roy test tests --llvm --lto      # the suite through LLVM, with LTO or PGO
roy build prog.roy --llvm --lto --pgo -o app  # LTO and PGO work under --llvm too
roy bench --llvm                 # the benchmarks through the LLVM backend
roy doctor                       # the llvm row reports the tools, or MISSING
```

The pipeline is: user IR through `llvm-as`, the runtime C through
`clang -emit-llvm -c -D_XOPEN_SOURCE=700`, `llvm-link` to join them,
`opt` at the user's level, `llc -relocation-model=pic` (the default `llc`
output does not link under Ubuntu's PIE-default linker), then `cc` with the
same link extras as the C build. The runtime bitcode is cached under
`~/.roy/llvm/`, keyed by the runtime text. The `.ll` carries the host's
`target datalayout` and `target triple` from the installed tools, never a
hardcoded triple. `roy llvm` works on a machine with no LLVM tools at all,
because it only prints text; `build`/`run`/`test --llvm` refuse with a clear
sentence when a tool is missing, and refuse on a TinyCC-only machine the same
way. The self-hosted CLI keeps `--llvm` Python-only.

What it is not, in v1 (0.44):

- Debug info works under LLVM (0.38, stage 8): `roy llvm --debug` emits
  DWARF 4 (module flags, DICompileUnit, DISubprogram, DILocation on every
  instruction, DIVariable for locals), `roy debug --llvm [--trace]`
  prints the Roy line and the call stack, and `roy gdb` / `lldb` with
  `--llvm` stop at Roy lines and show variables. Limits, all honest:
  statement-level granularity only (expressions carry no line numbers);
  a Roy line that generates no instruction is not a valid breakpoint
  line, same as the C path; `str`, arrays, records and `val` show as
  real values under lldb with `--llvm` (LLDB pretty-printers in
  `roy/lldb_roy.py`, loaded automatically by `roy lldb ... --llvm`);
  under gdb they still show as pointers (a gdb printer is separate
  work); a debug build is `-O0`, and the
  binary is a little bigger (measured: 133,328 bytes vs 128,024 for
  `llvm_fib.roy`, the runtime dominates). Debugger-visible names are
  the plain Roy names (`print total`, `print n`), not the C backend's
  `b_<name>` form: locals are SSA temporaries in IR, and DWARF names
  them as written. A debug build goes through `llc -filetype=obj`
  instead of assembly, because GNU as 2.42 cannot assemble llc's DWARF
  assembly on this machine (it rejects `.file 1 "dir" "file"` for any
  file number but 0); the object file carries the same DWARF.
- `--lto` and `--pgo` work under `--llvm` (0.38, stage 8). LTO is
  accepted with no pipeline change, and that is honest, not a no-op
  flag: the pipeline already links the user module and the runtime
  module into one module before running `opt`, so the merged-module
  optimisation is link-time optimisation for this codebase (only two
  modules, already optimised together). `roy bench --llvm` measures
  it: `--llvm --lto` times within a few percent of plain `--llvm` on
  most benchmarks across runs (see bench/RESULTS_LLVM.md); single-run
  outliers occur and do not repeat on the same benchmark (mapbench
  +20% in one Phase C run, sieve +24% in another), which is measurement
  noise on a shared machine, not a repeatable regression. PGO wins
  on fib and loop (stage 9): after the `--as-needed` link fix
  removed the libssl/libcrypto startup tax, interleaved 15-run
  timing (Phase C, 30 Nov 2026) has PGO ahead of `-O2` on fib32
  (best 12.91 vs 13.23 ms, median 13.10 vs 13.38) and on fib38
  (best 205.25 vs 209.17 ms, median 208.27 vs 213.07), and on loop
  by about 6% (best 229.70 vs 245.29 ms, median 231.82 vs 247.48);
  sieve is a small noisy win and mapbench is flat. Before stage 9
  PGO lost on fib by up to +12% because every `--llvm --pgo`
  binary carried libssl/libcrypto as DT_NEEDED. PGO mirrors the C backend's
  two-stage shape, but through the clang driver, which owns the pass
  wiring: the driver instruments the linked module
  (`-fprofile-generate`), the training run writes
  `roy-<pid>.profraw` (run with `LLVM_PROFILE_FILE` set, so nothing
  lands in the current directory), `llvm-profdata merge` builds the
  profile, and the driver applies it (`-fprofile-use`) to the same
  linked module. The merged profile lives durably under
  `~/.roy/llvm/pgo/<sha256-of-source-and-opt-level>/roy.profdata`,
  with the raw `.profraw` files next to it for `llvm-profdata show`;
  the key makes staleness impossible by construction, and stage 8
  always regenerates (no reuse shortcut). `--lto --pgo` together
  work, as in the C backend. A non-zero training run raises the C
  backend's sentence ("the profiling run failed, so there is no
  profile to build with"). A training run with no arguments may not
  exercise the hot paths; that is the same limitation as the C
  backend, and no training inputs are invented. `llvm-profdata` is
  only required for `--pgo`; a plain `--llvm` build does not need it.
- A parallel `for` runs serially under LLVM, as it does under TinyCC.
  Observable behaviour is preserved for every legal program, because each
  iteration must write its own slot; wall-clock time is not.
- `cbrt` of a literal is folded to the correctly-rounded value (gcc folds it
  with MPFR at compile time; glibc's runtime `cbrt(27.0)` is
  `3.0000000000000004`), and so is `cbrt` of a constant-propagated
  variable (stage 8: `n = 27; cbrt(n) == 3` is true under LLVM too).
- The runtime bitcode is compiled at `-O0`, not `-O2`: clang 18 `-O2`
  miscompiles this runtime (`roy_lines("a\nb")` gave `["","",""]`,
  `describe("hi")` gave `nothing`), proved to be in clang's `-O2` IR
  generation rather than in `opt`. The linked module still goes through
  `opt` at the user's level, so the finished binary is optimised. The
  likely trigger is `roy_str_is_head`, which reads 16 bytes before a
  string to find its length header; that read is out of bounds for a plain
  C literal, and fixing it touches the shared runtime, so it is left as a
  known latent issue until a full re-run can prove a fix.
- Only LLVM 18 (18.1.3, Ubuntu 24.04) has been tested; 17 or 19 may or may
  not accept the same IR, and `doctor` reports the installed version.
- The standalone binary cannot carry the LLVM tools the way it carries
  TinyCC (they are far larger), so `--llvm` from `dist/nova` depends on
  the tools being installed on the user's machine.
- The pre-existing checker gap is still open: comparing an `int` to a
  `str` with `==` segfaults the generated C. Under LLVM it should fail IR
  verification instead, but that has not been verified.

## 13. Roadmap

Phases are ordered by dependency, not calendar time. Each phase has an exit
criterion.

**Phase 1 — Collections & closures (language).** ✅ done in 0.17, except lambdas.
Generic growable list with length header; `dict` and `set`; lambdas and
first-class functions; `for x in collection`. *Exit:* `map`/`filter`/`sort`
over lists work in pure Roy; the 58 builtins and grammar stay unchanged.
What shipped: list helpers (`pop`, `insert`, `remove`, `clear`, `slice`,
`concat`, `index_of`, `contains_item`, `reverse`, `min_of`, `max_of`, `sum`,
`sort`), dict helpers (`values`, `items`, `merge`, `from_pairs`, `to_pairs`),
a `set` type with `add`, `discard`, `union`, `intersect`, `diff`, `to_list`,
`split`/`join`, `box`, `for x in xs:` over a list, an array, a record (keys),
a set or text, and `map`/`filter`/`reduce`/`any`/`all`/`sort_by` with a
callback named in the call. What did not ship: lambdas and full first-class
functions. A callback must be a defined function, and a `val` callback must
return `box(...)` to hand back a stored value. That is the next step in
Phase 1, before Phase 2.

**Phase 2 — Structured values.** ✅ done in 0.18.
Tuple/struct, `match`/`case`, `format`, CSV. String interpolation shipped in 0.16 and
JSON in 0.15 (a JSON document round-trips in Roy today). *Exit:* the rest of
the formatting mini-language, plus CSV.
What shipped: a `tuple` type (`pair`, `triple`, `to_tuple`, `first`, `second`,
`third`, `to_list`), a `struct` type (`struct`, `as_struct`, `struct_name`,
`to_dict`), `match`/`case` with the plain-words form `choose`/`when` and
`otherwise`, `format` in plain words (`money`, `rupees`, `percent`, `commas`,
`N decimals`, plus C patterns), CSV (`csv_parse`, `csv_parse_line`,
`csv_text`, `csv_quote`, `csv_read`, `csv_write`, `csv_dicts`,
`csv_from_dicts`) and `describe`, plus `lib/tables.roy` (5 helpers) and a
13th lesson in `roy learn`. What did not ship: `zip`, `enumerate`, generic
`[T]`, `[float]` callbacks, and date formatting inside `format`.

**Phase 3 — Errors & resources.** ✅ done in 0.19, in Roy's own shape.
`try`/`catch`/`raise`, `defer`, arenas + reference-counted strings, file
append and line iteration, `pathlib`/`os`. *Exit:* no leaks in a 1M-iteration
string benchmark; parse errors recoverable.
What shipped: errors as values (`attempt`/`fail`, every runtime error
catchable through one channel), `defer` (runs on return and on error),
honest numbers (`parse_int`, `parse_float`, `is_number`), line iteration
(`read_lines`, `write_lines`, `append_lines`), paths and folders
(`path_join`, `path_base`, `path_dir`, `path_ext`, `list_dir`, `is_dir`,
`make_dir`, `rename_file`, `copy_file`), `copy` and `memory_used`, and one
fix: `write_file` and `delete_file` now return 1 when they worked, like
every other file call. What did not ship: arenas and reference-counted
strings (memory is still freed when the program ends, and `memory_used`
only reports it), `set_env`, `cwd`, `chdir`, `rmdir`, `path_abs`,
`tmp_dir`, `platform`, and a 1M-iteration leak benchmark.

**Phase 4 — Concurrency & I/O.** ✅ done in 0.20.
Threads with mutexes/channels, `async`/`await`, HTTP client + tiny server,
sockets, sqlite bindings. *Exit:* a concurrent echo server written in Roy.
What shipped: threads (`spawn`/`wait`, with one or two whole-number
arguments), mutexes, channels (a bounded queue of stored values), futures
(`async`/`await`), a plain-`http://` client (`http_get`/`http_post`, with a
10-second timeout, Content-Length and chunked bodies), and a tiny server
(`serve`, with a recipe that takes the path and gives back the reply).
What did not ship: raw sockets, sqlite, `https` (no TLS library is bundled),
and shared values between threads (a value travels through a channel).

**Phase 5 — Ecosystem.** ✅ done in 0.21.
`roy install`/`update` against a registry, `roy debug` (GDB/LLVM-backed
breakpoints on Roy source), doc generator, package manifest, CI test matrix,
and the rest of the planned standard-library functions behind `import`.
What shipped: a package manifest (`roy.toml`), a local registry in
`~/.roy/registry/` with `roy publish`, `roy install` (by name or by
folder), `roy update` and `roy list`, `import "pkg:name"` for installed
packages, a doc generator (`roy doc`, `roy doc --project`, `roy doc
--api`), a debugger (`roy debug`, with a line trace under `--trace` and a
call stack on failure, and `#line` directives in the generated C), and a CI
runner (`roy ci`: tests, doctor, format). What did not ship: a remote
registry, GDB or LLDB integration, and a CI test matrix across platforms.

**Phase 6 — Performance (optional).** ✅ done in 0.22.
`-O3 -march=native`, auto-vectorisation hints, OpenMP for `for`, LTO, and a
profile-guided build mode. *Exit:* documented wins over `-O2` on at least two
benchmarks. What shipped: `parallel for` on OpenMP, `--lto` and `--pgo`
build flags, and `roy bench` with a results table in `bench/RESULTS.md`.
Wins over `-O2`, measured on this machine: fib with `--pgo`, loop with
`--fast`, sieve and mapbench with `--lto`, and the parallel parsum about
1.25x the serial one. What did not ship: auto-vectorisation hints (a
`#pragma GCC ivdep` was tested on an array loop and gave no win, so it was
left out), and a profile-guided mode that takes program arguments (the
profiling run takes none).

---

### 10.5j Arenas, remote registries, cross-platform CI — exists (0.24)

Arenas ✅ (0.24): `arena_begin()` opens a scratch arena, and `arena_end()`
frees everything made since it opened, all at once. `memory_used()` now
reports the bytes held right now, so it drops back after an arena ends.
A number made inside an arena is safe to keep, because numbers are
values, not pointers. Text, lists, arrays and records made inside an
arena must be used before the arena ends, never kept: they point at
memory that is now freed. Opening an arena inside an arena stops with a
sentence, and so does closing one that was never opened. An error that
unwinds past an arena frees it too, so a program caught by `attempt()` is
never left with an arena it cannot close. Arenas are the memory story:
there is no per-string reference counting, because the arena frees
strings too, in bulk.

Remote registries ✅ (0.24): `roy registry add <url>` records a remote
registry, `roy registry list` shows them, `roy registry remove <url>`
drops one. A remote registry is a web address that serves an index.json
naming packages and the git address each one lives at. `roy install
<name>` reads the local registry first, then each remote registry in
turn, and installs the package it finds there by cloning it. Publishing
to a remote registry is the registry owner's job: they add the package
to the index. There is no central registry run by the Roy project; any
web address that serves an index is a registry.

Cross-platform CI ✅ (0.24): `roy ci --github` writes
`.github/workflows/roy-ci.yml`, a GitHub Actions workflow that runs the
test suite on Linux, macOS and Windows, at every build level, so the
matrix is three systems times four levels. The workflow uses the roy.py
vendored in the repo, in the project root or in a roy/ folder, and
is the C compiler on that system.

### 10.5k The standard library, filled in — exists (0.25)

The planned surface in §10 is now mostly built. Maths ✅ (0.25): `asin`,
`acos`, `atan`, `atan2`, `sinh`, `cosh`, `tanh`, `log2`, `trunc`, `cbrt`,
`hypot`, `clamp`, `gcd`, `lcm`, `is_nan`, `is_inf`, `pi()` and `e()`.
Text ✅ (0.25): `trim_start`, `trim_end`, `replace_all`, `last_index_of`,
`pad_left`, `pad_right`, `count_sub`, `is_digit`, `is_alpha`, `is_space`,
`to_upper_first`, `lines`, `chars`, and `index_of` on text. Random ✅
(0.25): `choice`, `shuffle`, `sample`, `rand_bool`, `uuid`. Time ✅
(0.25): `monotonic`, `time_parts`, `year`, `month`, `day`, `hour`,
`minute`, `weekday`, `add_seconds`, `diff_seconds`, `date_today`, `iso`,
`from_iso`, `format_time`, `parse_time`, and `args()`. JSON ✅ (0.25):
`json_pretty`. Web extras ✅ (0.25): `url_encode`, `url_decode`,
`resolve`, `http_status`, `http_headers`. Database ✅ (0.25): `db_param`,
`db_begin`, `db_commit`, `db_rollback`. Logging ✅ (0.25): `log_debug`,
`log_info`, `log_warn`, `log_error`, `log_set_level`, `log_to_file`.
Regex ✅ (0.25): `re_match`, `re_find`, `re_find_all`, `re_replace`,
`re_split`, `re_groups`. Test helpers ✅ (0.25): `assert_eq`,
`assert_true`, `assert_throws`, `test_summary`. Collections ✅ (0.25):
`range_list`, `repeat_list`, `chunk`, `flatten`, `counter`, `chain`,
`cycle`, `enumerate_list` in `lib/collections.roy`, and `group_by` as a
builtin.

Two real bugs were found and fixed in the same pass. Calling a builtin
with the wrong number of arguments used to crash the toolchain with a
raw Python traceback, because most builtins had no arg-count check; now
every fixed-arity builtin is checked and a wrong call answers with a
sentence and a fix hint. And a recipe that takes a `val` parameter used
to refuse a text or number argument, because `val` was checked as a
strict type; now `val` takes any value, and the argument is boxed into a
stored value when it is passed. The second bug is why `group_by` is a
builtin: a callback cannot pass through a user-defined function, so a
library `group_by` could never receive the key recipe.

### 10.5l Web apps and hybrid Android — exists (0.26)

Roy is now a hybrid language: one program is a website, a web app and an
Android app. `lib/web.roy` (18 functions) gives the web side: `html_escape`,
`page`, `content_type`, `ok`, `ok_type`, `not_found`, `redirect`, `json_out`,
`path_only`, `query_of`, `param_of`, `query_param`, `form_param`,
`static_file`, `file_response`, `img_tag`, `video_tag` and `audio_tag`. `static_file` serves any file from a folder, text or
binary, and refuses a path that climbs out of it with `..`. `examples/webapp.roy` is a notes app on a web
page backed by sqlite, with a form that posts, a JSON route and a static
stylesheet, and it was checked live with curl: 200 HTML, a 302 redirect
with a Location header, the note saved and listed, JSON, CSS and a 404.
`roy android <name> --url <url>` generates an Android Studio project
(11 files) whose WebView loads the Roy web app: a Kotlin MainActivity,
a manifest with the internet permission and cleartext traffic allowed,
Gradle files, a layout, strings and a theme, and a README with the build
steps. The generated XML parses and the Kotlin braces balance; the APK
itself needs Android Studio, which is not installed here. A bug found
while building this: a recipe that gives back `val` and returns text
handed the caller a raw `char*` where an `NV*` belonged, so it printed
`nothing`; the return codegen now boxes the value with `val_of`, and a
`-> val` recipe that returns text works.

### 10.5m Images, video and audio — exists (0.27)

A Roy website now works like a normal website. A response record may
carry a `file` key holding a path on disk, and `serve()` reads that file
as binary and sends it with its size and its type, so an image, a video
or an audio file arrives byte for byte. The type comes from the record,
and `content_type` now knows gif, webp, avif, bmp, ico, mp4, webm, mov,
mp3, wav, ogg and pdf, as well as the older html, css, js, json, png,
jpg, svg and txt. `file_response(path)` builds the record, and
`static_file(root, path)` now returns one instead of reading the file
as text, so a path that climbs out with `..` or a missing file still
answers 404, and a file that cannot be opened answers 404 too.
`img_tag(src, alt)`, `video_tag(src)` and `audio_tag(src)` write the
HTML tags for the media.
`tests/web.roy` serves a PNG and an MP4 and checks the status, the type
and the content length against the file size.

### 10.5x Run a shell command — exists (0.38)

run_command(cmd) runs a shell command and gives back a record with code, out and err. code is the exit code, or -1 when the command could not start or was killed by a signal. out is the captured standard output and err is the captured standard error. The command runs through the shell, so pipes, redirections and more than one command work, and the call waits until the command finishes. The output is captured through two temporary files, so a command that writes a lot to both streams cannot deadlock the way a pipe can. The file names carry the process id and a random suffix, so two threads running a command at once never share a file. The C code lives in RUN_CODE in roy.py, emitted only when the program calls run_command, scanned by _uses_run(). The JavaScript runtime runs the command with child_process spawnSync, and gives back code 1 with an err line when there is no Node.js, so the same program still runs in a browser. The Kotlin runtime runs it with ProcessBuilder and reads each stream on its own thread. The first C version appended the redirections to the raw command text, so a compound command only redirected its last part and the first part leaked to the program output; the fix passes the command to /bin/sh -c as one single quoted word, so the redirections cover the whole command. tests/scripting.roy covers echo, a failing command, split output and error, a quoted argument and a missing command, in C and in JavaScript, and the Kotlin runtime was checked by running it on the JVM. The Roy bootstrap port agrees: tables.roy and c_data.roy are regenerated from roy.py, checkgen.roy carries the same infer, call and gen cases, and the checkgen compare matches on the run_command programs.

### 10.5w List and dict literals, and text indexing — exists (0.37)

A list is now written with square brackets and a record with curly braces: friends = ["Asha", "Ravi"] makes a list with two items, person = {"name": "Asha", "age": 12} makes a record with two keys, [] is an empty list and {} is an empty record, and a trailing comma is fine. A record key must be text; a number as a key is a compile error with a fix line. The items are read back the same way as before, friends[0] and person["name"], and a list made this way still grows with push(). A name gives its letters by number: name[0] is the first letter, the same call as char_at(name, 0). The change is in the lexer, the parser, the checker and all three code generators: the lexer now reads { and } as operators, the parser builds ("list", elems) and ("dictlit", pairs) nodes, the checker gives a list the val type and a record the dict type, and the C generator builds them with two small helpers, roy_nv_list_of and roy_nv_dict_of, that box each item with the same val_of the box() builtin uses. The JavaScript and Kotlin generators already knew the ("list", ...) shape, so a list literal needed no new code there; a record literal is a plain object in JavaScript and a mutableMapOf in Kotlin, and the Kotlin runtime's Roy.at() learned text, so name[0] works there too. roy explain reads a literal back in plain words. Two things were deliberately left alone: text and back stay reserved words, because text is the Plain English word for the str type and back is part of give back, and a text value is still never a condition, so if name: stays an error and the fix line points at len(name) > 0. tests/literals.roy covers list, record, nested, mixed, trailing comma, empty and text indexing, in C and in JavaScript.

### 10.5v Rate limiting in serve(), and signed packages — exists (0.36)

A server can now refuse a client that asks too often. The request
record carries the client IP in an "ip" field, read from the
accepted socket in C and from the socket in JavaScript, with the
IPv4 mapped prefix stripped in JavaScript so both targets report
the same address. lib/web.roy adds three functions: client_ip(req)
reads the field, rate_limited(req, max_requests, window_seconds)
counts requests per IP in fixed windows, and too_many() answers
with a 429 page. The count lives in the store, so it works in C
and in JavaScript with no new builtin: the first max_requests in a
window pass, the next one is limited, another IP has its own
count, and a new window starts fresh. A 429 answer carries the
reason "Too Many Requests" in both targets. tests/ratelimit.roy
covers the counting, the window reset and a live server that
answers 200 three times and 429 after that; the serve part does
not run in JavaScript, where a server and its client deadlock.
One honest limit: old window keys stay in the store until the
server restarts, because the store has no way to list its keys.

Packages are now signed with Ed25519, in pure Python, so the
toolchain needs no new dependency. `roy keys` makes an author
key, a 32 byte seed in ~/.roy/keys/author.key, and prints the
public key; `roy publish` signs the package when a key exists
and writes signature.json into it: the manifest, the public key,
and the signature over the canonical manifest JSON. The manifest
is the sha256 of every file in the package, so a changed file
breaks the signature. `roy install` verifies before it copies
anything: the files must match the manifest, the signature must
verify under the public key, and the key must be the one recorded
for that package. Trust is on first use: the first install
records the key in ~/.roy/trusted_keys.json, and a changed key
refuses, because the package may be impersonated. `roy untrust`
forgets a key when the author really changed it, and `roy verify`
checks a package without installing it. An unsigned package still
installs, with a warning, so old packages keep working. A publish
from a machine with no key keeps a valid existing signature
instead of silently unsigning the package, and drops a stale one
from the published copy. The Ed25519 code was checked against the
RFC 8032 test vector and against Node's built-in Ed25519, both
directions, before it was embedded, and test_signing.py runs the
whole flow: keys, publish, verify, install, a tampered file, a
forged signature, a changed key, untrust, and an unsigned
package, 27 checks. Two sign errors in the first version were
caught by the checks, not by a user: the Edwards addition used
the wrong sign on one term, and the on-curve check used the
wrong sign on x squared, and both are recorded in the code.

### 10.5u Encryption, a store, and Power Down — exists (0.35)

Four new builtins give Roy real encryption: `chacha_key()` makes
a fresh random 256 bit key, as 64 hex characters; `chacha_encrypt(key, text)` encrypts text with ChaCha20-Poly1305 (RFC 8439, empty
additional data) and gives back one line,
`chacha20-poly1305$<24 hex nonce>$<hex ciphertext>$<32 hex tag>`,
with a fresh random nonce for every encryption; `chacha_decrypt(key, data)` gives the text back, or an empty string when the key is
wrong, the line is not shaped right, or the tag does not match, so
a wrong key and a tampered message look the same; and
`password_key(pw, salt)` draws a 256 bit key from a password and a
salt with PBKDF2, the same 100,000 rounds as `password_hash()`.
The C code is written here, with no extra library, and it was
checked against Node/OpenSSL vectors before it was embedded: the
ciphertext and the tag of a fixed line match exactly, and a
tampered byte is refused. The same four builtins work in
JavaScript, in plain JavaScript with BigInt for the Poly1305
arithmetic, and in a native Android app, in pure Kotlin, so they
work on every API level, not only on API 28 and newer, where the
platform ChaCha20 cipher arrived. A line encrypted in one target
decrypts in the other two, and `password_key()` gives the same key
in all three. tests/encrypt.roy covers the round trips, the
refusals, a fixed OpenSSL line and the cross target key.

Two more builtins give a program a place to keep state:
`store(key, value)` keeps a value under a name for the life of
the program and gives back 1, and `recall(key)` reads it back, or
nothing when nothing was stored. They exist because a button
handler cannot see a top level name, so a native app keeps its
state here. They work in all three targets: a static record in C,
a Map in JavaScript, and a map on the Roy object in Kotlin.
tests/store.roy covers text, numbers, true/false, a list, and an
overwrite.

lib/powerdown.roy is a new module with the Power Down game: a
daily 5 by 5 lamp puzzle, tap a lamp to flip it and its neighbours,
turn every lamp off to win. The board is one line of 25 characters,
"1" for a lamp that is on and "0" for one that is off. `pd_flip`
flips one lamp and its neighbours, `pd_solved` says whether the
board is all off, `pd_board_text` and `pd_share_grid` draw the
board with emoji, `pd_daily_seed` turns a date into YYYYMMDD, and
`pd_make_puzzle(seed, taps)` flips random lamps on an empty board,
so reversing those flips always solves it, and the par is the tap
count, which does not claim to be optimal. examples/powerdown_ui.roy
is the game as a native Android app: the board, a row and column
choice, a Flip button, a Restart button and a Practice button, with
the state in the store and the win screen showing the starting
grid, the moves, the par and the time. The daily puzzle is seeded
by the date in UTC, so it is the same board all day.

### 10.5t CSRF tokens and sessions — exists (0.34)

Five new builtins finish the login story the security turn started:
`csrf_token(secret, session)` mints a signed token for one form,
bound to one session; `csrf_check(token, secret, session, max_age)`
says whether the token is signed for that session and still fresh;
`session_new(secret, user)` mints a signed session token for a user;
`session_user(token, secret, max_age)` reads the user id out of a
session token, or an empty string when it is not valid; and
`session_valid(token, secret, max_age)` says whether a session
token is signed and fresh. A token is one line,
`v1$<seconds>$<subject>$<hmac>`, where the HMAC is HMAC-SHA256 of
the secret over `"<kind>:<subject>:<seconds>"`, and the kind is
"csrf" or "session", so a CSRF token can never be replayed as a
session token, and the other way round. The seconds come from the
wall clock, so a token goes stale after max_age seconds, a
timestamp in the future fails, and the check compares the MAC in
constant time. The subject inside a token is escaped, so the `$`
separator can never appear in it: `$` becomes %24 and `%` becomes
%25. Nothing is stored server side; the HMAC is the proof. The same
five builtins work in JavaScript, in plain JavaScript with no
library, and in a native Android app, from the Java standard
library, and a token minted by the C compiler is accepted by the
JavaScript runtime, because the format and the HMAC agree exactly.
serve() now puts the request headers on the request record, names
in lower case, and parses the Cookie header into a `cookies`
record, so a handler can read a session cookie; the JavaScript
server does the same from the Node request headers. lib/web.roy
gains `csrf_field(token)`, the hidden input a form carries,
`cookie_of(req, name)`, `set_cookie(name, value, max_age)`, which
builds a `Set-Cookie` header with `Path=/` and `HttpOnly`, and
`login_user(req, secret, max_age)`, which reads the user from the
session cookie. The CC Foundation Web start form is wired end to
end: a first visit sets a signed session cookie, the form carries a
CSRF token bound to it, and a POST with a missing or forged token
is refused with the form again, not with the enquiry saved.
tests/auth.roy covers the token shape, the round trips, the
refusals, a hand built stale token, a token from the future, the
kind separation, and the live form flow over HTTP on port 18093;
its serve part does not run in JavaScript, where a server and its
client cannot share one process.

### 10.5s Password hashing and security headers — exists (0.33)

Four new builtins cover the two pieces other languages get from a
library: `sha256(s)` gives the SHA-256 digest of text as 64 hex
characters, `hmac_sha256(key, msg)` gives the HMAC-SHA256 of a
message under a key, `password_hash(pw)` turns a password into a
salted PBKDF2 hash, and `password_check(pw, stored)` says whether a
password matches a stored hash. The hash is one line,
`pbkdf2-sha256$100000$<32 hex salt>$<64 hex key>`, with 100,000
rounds of PBKDF2-HMAC-SHA256 and a fresh 16 byte salt each time; the
stored line carries its own round count, so a future version can
raise it and old hashes still verify. The salt comes from
/dev/urandom when it can be read, and from the Roy random generator
otherwise. The check re-derives the key and compares it in constant
time, so a wrong password takes the same time as a right one. The C
code is SHA-256, HMAC and PBKDF2 written in Roy's own runtime, so
no extra library is needed, and it is verified against the standard
test vectors, the same ones Python hashlib gives. The same four
builtins work in JavaScript, in plain JavaScript with no library,
and in a native Android app, from the Java standard library, with
PBKDF2 built from Mac directly, so it works on every API level the
app runs on, not only API 26 and newer, where the PBKDF2 factory
arrived. A response record may now carry a `headers` record, and
serve() sends each entry as one header line; a key or a value
holding a carriage return or a line feed is skipped, so a header
can never smuggle in a second one. lib/web.roy gains
`security_headers()`, the four headers, X-Content-Type-Options
nosniff, X-Frame-Options DENY, Referrer-Policy
strict-origin-when-cross-origin, and Content-Security-Policy
`default-src 'self'; style-src 'self' 'unsafe-inline'; img-src
'self' data:`, and `secure(resp)`, which adds them to an answer.
The policy allows inline styles, because page() writes its styles
inline, but it allows no inline script and no outside source. The
CC Foundation Web site and the notes web app both answer with
secure() now, so every page they serve carries the four headers.
tests/crypto.roy covers the digests against the vectors, the
password round trip, the fresh salt, and the headers sent live over
HTTP on port 18094; its serve part does not run in JavaScript,
where a server and its client cannot share one process.

### 10.5r Native Android UI: real views, no WebView — exists (0.32)

A Roy program can now build a native Android app, not just wrap a
web app in a WebView. Twelve new builtins describe a screen:
`ui_screen`, `ui_text`, `ui_heading`, `ui_button`, `ui_input`,
`ui_choice`, `ui_value`, `ui_card`, `ui_image`, `ui_toast`,
`ui_open` and `ui_show`. On a computer the same calls print a text
preview of the screen, so `roy run` shows what the app will show.
On Android, `roy android <name> --ui app.roy` generates a project
whose MainActivity is Kotlin written from the Roy program, and the
ui_ calls become real Android views through a small runtime object:
TextView, Button, EditText, Spinner, a card layout and an ImageView,
with the CC teal palette. The generated dex holds no WebView at all.
Fields are kept by name, not by a variable, because a button handler
cannot see a top level name: a text field is opened with
`ui_input("name", "Full name")` and read later with
`ui_value("name")`. A button takes a zero argument recipe by name,
`ui_button("Send", send_it)`, and the Kotlin generator turns it
into a click listener that calls that recipe. Images come from a
folder given with `--assets`, or from beside the .roy file, and are
copied into res/drawable, so `ui_image("logo")` loads logo.jpg.
Anything the Kotlin target cannot do, files, sockets, sqlite, http,
threads, regex, is a clear compile error with the Roy wording,
never a missing method. The Kotlin runtime is embedded in roy.py
as KT_RUNTIME with the GenKt generator beside it, kept in sync from
roy/kotlin-runtime.kt and roy_kt_gen.py by sync_kt_runtime.py.

### 10.5q Android 16: target API 36 — exists (0.31)

A Roy Android project targets Android 16, API level 36. The
generated build file sets compileSdk 36 and targetSdk 36, with
minSdk 24, and AGP 8.11.1, whose maximum API level is 36. The
generated manifest carries a uses-sdk element that declares the
same minSdk and targetSdk, because aapt2 link only reads the
manifest, not the build file. Without the uses-sdk element the APK
has no targetSdkVersion at all and Android treats it as targeting
API 1, which Android 14 and newer refuse to install. The build
uses build-tools 36.0.0 and the android-36 platform, and the build
script takes the API level as its third argument, default 36, so
an API 34 build is still one argument away. Since 31 August 2026
the Play Store requires new submissions to target API 36 or later,
so this is also the Play Store floor.

### 10.5p Build the APK without Gradle — exists (0.30)

The Android SDK is installed, and the generated Android project
builds to a signed APK with the command line tools only, no Android
Studio and no Gradle. The build is: `aapt2 compile` the resources,
`aapt2 link` with the manifest and the platform android.jar, which
also writes R.java, then `kotlinc` the Kotlin sources and R.java
against android.jar, then `d8` the classes to classes.dex, then add
the dex to the apk, `zipalign` it, and sign it with `apksigner` and a
debug keystore. The generated manifest now carries the package
attribute, so `aapt2 link` accepts it. Gradle does not run in this
sandbox, because its daemon talks to its client over a loopback
socket and the sandbox intercepts loopback TCP from Java processes;
the command line tools need no socket, so they work. The build
script is `~/workspace/android-sdk/build_apk.sh`.

### 10.5o JavaScript: run Roy in a browser — exists (0.29)

`roy js <file>` writes a standalone JavaScript file that runs in
Node.js, and `roy js <file> --html` writes a web page that runs it
in a browser. The generated JavaScript carries the runtime with it,
so the file stands alone. Roy values map to plain JavaScript: int
and float are number, str is string, bool is true/false, nothing is
null, a list is an Array, a dict is a plain object, a set is a JS
Set, a tuple is an Array with a non-enumerable mark, and a struct is
an object with a __tag__ key. Most builtins work the same way in
JavaScript, including map, filter, any, all, JSON, CSV, files in
Node, regex, dates, random, and the web helpers. Two limits are
honest: a server and its client cannot run in the same JavaScript
process, so serve() plus http_get() needs two programs, not one; and
the database builtins run on an in-memory store, so a database lives
only while the program runs and is not saved to a file. The agent
protocol has a `js` command that gives back the generated JavaScript.

### 10.5n Standalone Roy: no Python, no C compiler — exists (0.28)

Roy ships as one binary that needs nothing else. The toolchain is
bundled into a single file with PyInstaller, so running `roy` needs no
Python on the machine, and a tiny C compiler called TinyCC rides along
in `bin/`, so building a program needs no `cc`, no gcc and no clang
either. `roy doctor` shows which compiler it found, and says TinyCC
when it is the bundled one. The compiler is picked in this order:
`ROY_CC`, then `cc`, `gcc`, `clang`, then `tcc` on the PATH, then the
bundled `bin/tcc`.

A TinyCC build is a plain build: no OpenMP, so a `parallel for` runs in
order, no LTO and no PGO, and threads share their state, because
TinyCC has no `__thread` support. The thread-local state in the
generated C goes through a `ROY_THREAD` macro, which a TinyCC build
defines as empty. The generated C also carries no header or helper a
plain program does not use: `<regex.h>` and the regex helpers are only
emitted when the program calls a `re_` builtin, and the https code is
only emitted when it calls `http_get` or `http_post`; otherwise stubs
that panic stand in, because they are never called. The old weak
OpenSSL declarations are gone, because TinyCC has no weak symbol
support. A program that uses regex needs a full C compiler, because
TinyCC cannot read the system regex header, and Roy says so in a
sentence instead of a C error. `ROY_CC` forces one compiler or the
other.

## 13b. After the roadmap (0.23)

The six phases are done. After them, the missing pieces were added: generic
arrays `[str]` and `[bool]`, https with certificate checks and proxy support,
sqlite, raw TCP sockets, packages over git, a CI build matrix, a
profile-guided build that takes the program's arguments, and GDB and LLDB
integration. A debug build is never optimised (`-O0`) and always carries
symbols (`-g`), so every variable is visible in the debugger. `roy gdb
prog.roy 5 12` and `roy lldb prog.roy 5` open the debugger and stop at those
Roy lines, because the generated C carries `#line` directives back to the
Roy source. A Roy name is `b_<name>` in the debugger. With `--batch` the
commands run without stopping, which is the form an agent drives. What is
still missing: real memory handling with arenas and reference-counted
strings, so memory is still only freed when the program ends, and a remote
registry (packages come from the local registry or a git address).

## 13c. After the missing pieces (0.24)

The three things left after 0.23 are done. Arenas give a program a way
to free memory before it ends, remote registries give packages a way to
travel over the web without a central server, and `roy ci --github`
gives the test suite a way to run on Linux, macOS and Windows. What is
still missing: per-string reference counting, which the arena makes
unnecessary, and a central registry run by the Roy project, which the
remote registry replaces with any web address that serves an index.

## 13d. After the audit (0.25)

The whole planned surface was read again, and what was still marked
unbuilt was built. The standard library is now complete in the areas
§10 lists: maths, text, random, time, json, web extras, database
parameters and transactions, logging, regex, test helpers and collection
helpers. Two real bugs were found in the audit and fixed: a wrong argument
count crashed the toolchain with a Python traceback, and a `val`
parameter refused text and numbers. What is still missing: first-class
functions, so `compose`, `partial` and `identity` cannot be written, and
a callback cannot pass through a user function; `default_dict` and
`deque` as named types; `json_set`, which stays unbuilt by design,
because assignment is the way; per-string reference counting, which
arenas make unnecessary; a central registry, which remote registries
replace; and a way to publish to a remote registry, which is the
registry owner's job.

## 13e. After the hybrid turn (0.26)

The language can now make a website, a web app and an Android app from
one program. The web side is `serve()` with a request record and a
response record, plus `lib/web.roy` on top of it; the Android side is
`roy android`, which generates a WebView shell around the running web
app. The `serve()` change is a breaking one: the old handler shape no
longer compiles, and the fix is to take a request record and give back
`val`. What is still missing: a JavaScript target, so a Roy program
cannot run in the browser itself, only on the server behind it; and an
APK built here, which needs the Android SDK. Binary file serving is
no longer missing: images, video and audio are served from 0.27.

## 13f. After the media turn (0.27)

A Roy website now shows images, plays video and audio, and serves
every file as binary, so it works like a normal website in a normal
language. The change is small and it lives in two places: the server
reads a `file` key from the response record and sends the file in
chunks with its size, and `lib/web.roy` builds that record and writes
the tags. Nothing else in the language changed: no new builtin, no new
type, and the old text answers still work exactly as before.

## 13q. After the run_command turn (0.38)

The turn was authorised by Shubham's "Do that too" after the stage 3 report offered run_command first or the JavaScript and Kotlin codegen next, so both are being built, run_command first. run_command(cmd) runs a shell command and gives back a record with code, out and err, in C, JavaScript and Kotlin. The C version captures through two temporary files and passes the command to /bin/sh -c as one single quoted word, after the first version appended the redirections to the raw text and a compound command leaked its first part to the program output. The full suite is 37 passed 0 failed, the JavaScript suites are 30 passed 0 failed, the Kotlin runtime was checked by running it on the JVM, the formatter is clean, the doctor is ready, and the checkgen compare is 126 passed 9 failed, the nine failures being the known zero byte gap files. A strict environment check then found run_command named the shell by its bare name, so with an empty PATH the shell itself was not found and every run_command check failed; the fix names /bin/sh by its full path, in C and in Kotlin, and the strict suite then passes 36 of 37 with only the known stdlib2 regex failure.

## 13r. After the website language turn (0.38)

The turn was authorised by Shubham's full website compiler brief of 30 Nov 2026: a deterministic English like website system inside Roy, no rewrite of the compiler, all existing syntax kept, and no AI needed to run a valid program. The design that landed is a website model built by the parser as it reads the lines, with a generator that writes index.html, style.css and script.js. The website lines are their own small language: create a website called X, add a homepage, add a X page, add a heading, add a paragraph, add a button, make the heading blue or italic, use a dark or modern dark design, make it responsive or make it work on mobile and desktop, when someone clicks the X button with open the Y page lines under it, and start the website. Only exact website forms are taken by the new parser branches, so add 5 to total, make x be 5 and open("file") fall through to the old rules untouched. The parser checks as it reads, so opening a page that was never added, clicking a button that was never added, styling a heading that does not exist, or starting without a page all fail at compile time with a sentence and a fix. Content goes on the page you are on, the last page added or the page named by `on the X page`; a page left empty is an error with a fix line. The output is one page per section in a single index.html, with script.js showing the right section when a button is clicked. roy web writes the three files into a folder named after the website, roy run writes them and serves the folder on localhost:18080, roy check validates the file, and roy explain reads it back in plain English. A website file never reaches the C, JavaScript, Kotlin or LLVM generators; those paths answer with a plain "build it with roy web" instead of crashing on a website node. The website tests live in tests/website/run.py with golden outputs for the two valid programs and eleven invalid programs that must each fail with the expected error; the full suite is 44 passed 0 failed. Two parser bugs were found and fixed on the way: use is a foreign word with no fix line in FOREIGN, so a line starting with use crashed the parser with a KeyError instead of an error, and the statement recovery skipped the next line whenever a website check raised after the newline was read, so the checks now run before the newline and the completeness checks only run on a file that parsed clean.

## 13p. After the literals turn (0.37)

The turn was authorised by Shubham's ask to make the language easier to write for a 12 year old child. Twelve programs a child would write were run through roy check first: four already worked, and eight failed. The failures were the list literal, the dict literal, the empty list, the text and back names, a text condition, text indexing, and an if else on one line. The literals and text indexing were built; the names stay reserved, because they are Plain English words with a meaning, and the text condition stays an error by rule 4, and the one line if else stays an error, because one statement per line is the shape of the language. The full suite is 37 passed 0 failed, the JavaScript suites are 30 passed 0 failed, the formatter is clean on all 88 files, the doctor is ready, and the CI matrix is all green. One CI matrix run failed while the JavaScript loop and the website server ran beside it, and passed clean on a rerun alone; the first run was contention, not a regression. The JavaScript loop must run node with stdin closed, or a suite that asks for input hangs instead of failing.

## 13o. After the rate limiting and signed packages turn (0.36)

The turn was authorised as "yeah add" to the question "rate
limiting in serve() next, or signed packages?", and both were
built, following the 0.35 precedent where "these things too"
meant both. Rate limiting exposed a real bug in sleep(): the C
version slept milliseconds while JavaScript and Kotlin slept
seconds, so sleep(2) waited 2 seconds in two targets and 2
milliseconds in the third. The doc says seconds, and every call
site means seconds, so the C version now takes seconds, fractional
seconds included. Signed packages exposed two sign errors in the
first Ed25519 code, both caught before the code entered roy.py:
the Edwards addition law for the a = -1 curve reads y3 = (y1 y2
+ x1 x2) / (1 - d x1 x2 y1 y2), and the on-curve check reads -x
squared + y squared = 1 + d x squared y squared, and the first
version had a minus in the first place and a plus in the second.
The base point times the group order is now the identity, the
RFC 8032 test vector matches exactly, and Node verifies the
Python signatures and the Python code verifies Node's. The
signing test also caught a real publish wart: a package published
from a machine with no key shipped a stale signature.json from
an earlier signing, so the publish now keeps a valid existing
signature and drops a stale one from the published copy. The
full suite is 36 passed 0 failed, the JavaScript suites are 29
passed 0 failed, the formatter is clean on all 85 files, the
doctor is ready, and the CI matrix is all green.

## 13n. After the encryption and Power Down turn (0.35)

The encryption turn was authorised as "add these things too",
both the encryption and the game, and it exposed one real bug on
the way in. The first ChaCha20-Poly1305 tags were wrong while the
ciphertext was right, because the Poly1305 input fed the ciphertext
and the length block as one stream: the length bytes mixed into
the ciphertext's padding block whenever the ciphertext was not a
multiple of 16 bytes. The ciphertext is now padded to a multiple
of 16 with zero bytes before the length block, and all seven
standalone checks pass, including a fixed Node/OpenSSL line. The
store was added because the game needs state a button handler can
reach, and the game was built on the store rather than on a new
widget, so the ui_ set did not grow. The Kotlin runtime was
checked by running it for real, not only by reading the dex:
the runtime compiles against the Android platform jar with
kotlinc and runs on the JVM with the Kotlin standard library on
the path, because the Roy object never touches an Android class
at run time, and it decrypts lines made by the C and JavaScript
targets. The Power Down APK is a native app, package
dev.powerdown, API 36, with no WebView in its dex.

## 13m. After the CSRF and sessions turn (0.34)

The login turn was authorised in one word, "Add", and it exposed
two real bugs on the way in. The first was a missing dependency:
a program using only the new auth builtins failed to compile,
because the auth C code calls the HMAC helper, and the crypto code
is only emitted when a program uses a crypto builtin; the crypto
code is now emitted when a program uses an auth builtin too. The
second was a silent wrong answer, not an error: a recipe declared
to give back text that returned a stored value handed the caller
the record pointer as text, because the return code only boxed
values going into a `val` return, never unboxed a `val` going out
to a plain type. The return now reads the value out, for text, a
number and true/false, and the cookie helper that found the bug is
the regression test. The test runner had its own trap: it ran each
test binary with the parent's stdin, so a suite run from a shell
whose stdin stayed open hung on a test that reads input; the
runner now runs every test binary with stdin closed, and the
matrix run that hung is green. The live check of the CC form
proved the whole flow: a first visit sets the session cookie, a
good POST redirects to the thanks page and the enquiry is saved,
and a POST with a forged token gets the form again with the
expired message. The Kotlin build of a small auth app proves the
new runtime functions compile into an APK, API 36, and the
regenerated CC native app carries them in its dex with no WebView.

## 13l. After the security turn (0.33)

The security question was answered with two builds, not a promise.
The C crypto code was written in a separate file first and checked
against Python hashlib before it was embedded, so the vectors were
already green when the builtins landed. The first check of a Roy
program using them failed to compile, because the crypto code
defined its own roy_hex_val, and the PRELUDE already had one for
url_decode; the crypto code now uses the existing one. The first
`roy js` run on a crypto program failed too, with "JavaScript
cannot do sha256() yet", because the BUILTIN_JS mapping had been
added only in roy.py, and the sync script re-embeds that map from
roy_js_gen.py, wiping the hand edit out; the maps live in the
working copies, roy_js_gen.py and roy_kt_gen.py, never only in
roy.py. The live header check caught nothing, because the headers
went out on the first curl: the home page of the CC site answers
with all four. The Kotlin build of a small crypto app proves the
new runtime functions compile into an APK, API 36, and the
regenerated CC native app carries them in its dex with no WebView.

## 13k. After the native UI turn (0.32)

The WebView app worked, but it was only a browser in a box, and on
a phone it showed a dead page until the server behind it was fixed.
The native turn adds a second Android target that needs no server
at all. The first Kotlin build failed on one line: an early return
inside an expression body function, which Kotlin forbids, so the
indexOf helper became a block body. The first check of the CC app
failed too, with "unknown function ui_value", because the infer()
return type table is a third registry beside BUILTINS and API, and
it had no ui_ entries; a bare ui_screen() statement had worked,
because Gen.call answers it directly, but an assignment needs
infer() to know the type. The JS generator had the same shape of
bug from 0.29: it wrote roy.RoyError, but inside roy.py there
is no global called roy, so an unsupported construct crashed with
a NameError instead of a clean error; both generators now use bare
names. And the JS sync script wiped the whole Kotlin block out of
roy.py once, because its range ran from BUILTIN_JS to class Gen:,
straight across the Kotlin block sitting between them; it now
stops at KT_RUNTIME. The native CC app builds to a signed APK, API
36, and its dex holds Button, TextView, EditText and Spinner, with
no WebView and no android/webkit anywhere.

## 13j. After the Android 16 turn (0.31)

The generated Android project now targets Android 16. The first
API 36 build looked right, compileSdk 36 and platform 16, but the
APK had no targetSdkVersion at all, because the manifest had no
uses-sdk element and aapt2 link only reads the manifest. That build
would have been refused on Android 14 and newer, so the manifest
template now declares minSdk 24 and targetSdk 36, and the rebuilt
APK declares both. The template also moved to AGP 8.11.1, the first
AGP line whose maximum API level is 36.

## 13i. After the Android SDK turn (0.30)

The Android SDK is installed in the workspace: JDK 17, the command
line tools, platform-tools, build-tools 34.0.0, platform android-34,
Gradle 8.2 and the Kotlin compiler 1.9.22. The CC Foundation Web
app built to a signed debug APK and verified with apksigner, so the
hybrid promise is now proven end to end: one Roy program is a
website, a web app and an installable Android app. Gradle itself is
still unusable in this sandbox for the loopback reason above, and a
release keystore is still the user's own job, the build signs with a
debug keystore.

## 13h. After the JavaScript turn (0.29)

Roy can now run in a browser. `roy js` writes JavaScript for any
Roy program, and `--html` writes a web page that runs it. The audit
that came with it caught two more callback bugs of the same kind as
the [float] one in 0.28: `all` over a [str] array said true when one
word was empty, because a str callback returns a pointer that is
always non-null, and `filter` over a [str] array kept every item for
the same reason. Both now take a bool callback only, and the [float]
filter helper takes an int64_t callback like any/all. Nothing in the
language changed: no new builtin, and every existing program builds
the same way it did before.

## 13g. After the independence turn (0.28)

Roy no longer depends on Python or on a C compiler to run. The
toolchain is one binary, and a tiny C compiler rides along in `bin/`,
so a Roy program builds on a machine with nothing else installed.
Three small changes made it possible: the regex code became
conditional, so a plain program never includes the system regex header
that TinyCC cannot read; the https code became stubs when the program
does not use it, so the weak OpenSSL declarations TinyCC cannot link
are gone; and the thread-local state became a macro that a TinyCC
build defines as empty. Making TinyCC work also caught a real bug:
`all` over a `[float]` array gave the wrong answer, because the helper
declared the callback as returning `double` while a bool callback
returns `int64_t`, so it read the wrong register. The helper now takes
an `int64_t` callback. Nothing in the language changed: no new
builtin, no new type, and every existing program builds the same way
it did before, with `cc` when one is present.

## 14. Compatibility & known limits (v0.44)

- Top-level variables are `main`-locals; functions cannot read them.
- Arrays carry a hidden length word; every index is bounds-checked.
- Records, lists, sets, tuples and structs exist (`dict`, `val`, `set`, `tuple`,
  `struct`, §6.8); generic arrays exist for `[int]`, `[float]`, `[str]` and
  `[bool]`, but not for other element types. No classes, generators or async
  yet. Errors are values now (`attempt`/`fail`/`defer`, §10.5e),
  not exception classes.
  Lambdas exist as callbacks only (0.20): `map(xs, x => x * 2)`. A lambda
  uses only its own parameters, cannot read a variable from outside it,
  and cannot be stored or printed. A callback cannot pass through a user
  function, so `group_by` is a builtin (0.25). A `val` callback returns
  `box(...)`.
- What a record holds is checked at run time, not compile time: `val` is one
  type that carries any value. The compiler still refuses `if d:` and refuses
  text used in a sum at run time rather than guessing.
- A record scans its keys in order, so it is for tens of fields, not tens of
  thousands. A set scans its members the same way. A hashed version is planned.
- `format` is for one number at a time; format each item in a list with a loop.
  A tuple cannot be changed: turn it into a list with `to_list(t)` first.
- `attempt` runs a recipe that takes nothing and gives back a stored value;
  a recipe that needs an argument is wrapped in a zero-argument recipe.
  `defer` runs at the end of the current recipe, not at the end of a block.
  Memory is freed when the program ends, and before that by an arena
  (0.24); `memory_used()` reports the bytes held right now.
- Threads share nothing: a value travels through a channel, never by sharing
  a name. A thread takes nothing, or one or two whole numbers. A thread that
  fails stops the whole program unless it uses `attempt()` inside the thread.
  HTTP is `http://` and `https://` (0.23), with the certificate checked.
  Raw sockets and sqlite exist (0.23). `print` of an array now shows its
  items, like `[1, 2, 3]`.
- The package registry is local, in `~/.roy/registry/`, and a remote
  registry is any web address serving an index (0.24). There is no version
  range in `roy.toml`, only one version per package. A package name cannot
  be a builtin name, because builtins win. The debugger is a line trace
  and a call stack, and `roy gdb` / `roy lldb` drive GDB and LLDB (0.23).
- A parallel for splits the iterations across threads, so each iteration
  must write its own slot; writing to a shared name from two iterations is
  a race, and the toolchain does not check for it. A parallel for cannot
  break or return, and it only walks a range. The profiling run for `--pgo`
  takes the program's own arguments. `-O3 -march=native` is not always faster than `-O2`;
  measure with `roy bench` before choosing a level.
- `serve()` changed in 0.26 and the old handler shape no longer compiles:
  the handler takes a request record (`method`, `path`, `body`) and gives
  back text or a response record (`status`, `type`, `body`, `location`,
  `file`),
  and a count of 0 runs until stopped. A request body is read up to 64k.
  `static_file` in `lib/web.roy` serves any file as binary, and a response
  record may carry a `file` key that `serve()` sends the same way. `roy android` generates an Android Studio
  project, but the APK itself needs Android Studio and the SDK, which are
  not installed here. `roy js` writes JavaScript that runs in Node and in
  the browser, with the limits in the JavaScript section above. Whole
  numbers there are JavaScript numbers, exact only up to about 9
  quadrillion, so very large whole number maths can lose accuracy in
  JavaScript where the C backend stops with a too big message.
- A `[str]` array stores pointers to text, and a `[bool]` array stores whole
  numbers, so a `[bool]` sorts false before true and `min_of`/`max_of` give
  a true/false answer. `sum()` is for numbers only. There is no `[T]` for
  other element types yet, and no way to grow an array after it is made;
  a list holds mixed values when the size changes.
- https needs OpenSSL on the machine that builds the program, and sqlite
  needs the sqlite3 library. Both are only linked when a program uses them.
  A debug build is `-O0 -g`, so it runs slower than a release build.
- A value made inside an arena must not be kept after the arena ends. A
  number is safe, because it is a value, but text, a list, an array or a
  record made inside an arena points at freed memory once `arena_end()`
  has run, and using it after that reads memory that belongs to nobody.
  The toolchain does not check for this, so the rule is the programmer's
  to keep, the same as the parallel for rule.
- A remote registry is only an index of names to git addresses, so
  installing from one still needs git and a way to reach the address it
  names. The Windows job in the generated workflow installs MinGW, which
  is the C compiler on that system.
- List and record literals work: `friends = ["Asha", "Ravi"]` and
  `person = {"name": "Asha"}`. There are no `value.method()` calls; that
  shape is answered by a diagnostic that names the Roy way.
- A `val` parameter takes any value: text, a number, true/false, a list or
  a record. Before 0.25 it refused anything but a stored value, which was
  a bug, not a rule.
- Expressions must fit on one line; text may span lines inside `'''` blocks.
- `abs(x)` may evaluate its argument up to three times; avoid side effects.
- `roy install`, `roy update` and `roy debug` are real commands. Install reads the public registry by default, and `roy search` lists its packages.
- The parser reports at most one problem per line and at most 12 per pass; a
  line whose failure changes what later lines mean stops the pass early, since
  reporting those too would only add knock-on noise.
- `roy fix` is textual: it rewrites operators, booleans, `else if`, `;`,
  `f"..."` and `` `...${x}` ``, not brace blocks or statements from other
  languages.
- Inside double quotes `{` starts a value. Text that must keep its braces —
  JSON, CSS, a template — goes in single quotes, a `'''` block, `{{`/`}}`, or
  `\{`. A group that only closes past the end of its own text is left as
  written, which is what keeps `"{" + name + "}"` working.
- `roy repl` has no `.exit` verb; Ctrl-D (or Ctrl-C) ends it.
- The LLVM backend (§12.8) is opt-in; the C backend stays the default.
  Since 0.38 stage 8, debug info works under LLVM (`roy debug`/`gdb`/
  `lldb` with `--llvm`, DWARF 4), `--lto` and `--pgo` work with `--llvm`,
  and `cbrt` of a constant-propagated variable matches C (`n = 27;
  cbrt(n) == 3` is true under LLVM too). What remains: a parallel `for`
  runs serially, only LLVM 18 has been tested, and the standalone binary
  cannot carry the LLVM tools.
  Comparing an `int` to a `str` with `==` stops with a plain error and a
  fix line in the C backend.
- Roy does not sandbox programs: they run with the user's file permissions.
  `random from` / `rand_int` are game randoms, not a CSPRNG.
- Bounds and division checks cost one branch each; the sieve benchmark is
  about 5% slower than the unchecked prototype, loops are unchanged.
- `--fast` (`-O3 -march=native`) is available but does not beat `-O2` on the
  scalar benchmarks; the performance claim remains parity with C++.
- Float printing uses `%g`; precise formatting lands with `format` in Phase 2.
- `json_text` writes the shortest digits that read back as the same double, so
  `0.1` stays `0.1` and `1e-7` stays `1e-07`; a value that is not finite (an
  overflow from `pow`) is written as `null`, because JSON has no infinity.
- A JSON `null` becomes the value `nothing`, which prints as `nothing` and
  compares equal to another `null`. It is not assignable to `int`, `float`,
  `str` or `bool`, so a missing field cannot pretend to be a zero.
- Text blocks are raw: no escapes are processed inside them. Use `\n` outside a
  block when you need control characters.

---

*Roy 0.44 — roy toolchain. This specification is versioned with the
implementation; §10's ✅ marks are kept in sync with the shipped builtin table,
and `roy api --json` is the same list in machine form. `roy doctor` fails if
the two ever drift apart.*

Website language growth (0.43 stage): photo and image lines with an optional saying alt text, link lines, list lines, card lines, gallery lines, and a contact form line that opens the visitor mail app addressed to a named mail address, with no server receiving it. Background, text and heading colours come from a safe named palette, and text can be centred, left or right. An unknown website line lists every line Roy can do on a website, and an unknown colour lists the palette. The rich portfolio in tests/website/rich.roy proves a photo, links, a list, colours, a card, a gallery and a contact form across three pages, with golden output. tests/backend_compare.py runs five programs on C, JavaScript and LLVM where tools are present and compares output, and checks every example file.


# Bootstrap notes: Nova written in Nova, stage 1

Goal: Nova builds Nova. The compiler today is one Python file
(`nova/nova.py`, 15,747 lines) plus the JS and Kotlin generators and the
three runtimes. Self hosting means rewriting that toolchain in Nova itself,
in stages, each stage verified against the Python toolchain.

## Stage 1: the lexer (DONE, 29 Nov 2026)

`bootstrap/lexer.nv` is a Nova port of `lex()` in nova.py, with
`fold_triple_strings`, `interp_end`, `interp_tokens` and
`check_logic_mix`. Tokens are records `{"kind", "val", "line"}` and
`lex_nova(src)` gives `{"toks", "problems"}`.

`bootstrap/lexdump.nv` prints one token per line so the output can be
diffed against the Python lexer. `../dump_tokens.py` prints the Python
side in the same format. `../test_lexer.sh` runs both over every `.nv`
file in `tests/`, `lib/`, `examples/` and `bootstrap/` (77 files).

Result: 76 of 77 files match token for token. The one remaining diff is
the `\0` escape value in `lexer.nv` itself (see the known gap below).

## What the lexer taught us about writing Nova

- Top level names are not visible inside recipes. Word lists and tables
  (KEYWORDS, OP2, OP1, ESC, F_PREFIX) must live inside the recipe that
  uses them.
- `get()` takes exactly 3 arguments. A 2 argument get is a check error.
  `get()` returns a val, so a value read out of a record must be unwrapped
  with `as_text`, `to_text` or `as_bool` before it is used as text or
  true/false. `not get(...)` on a val was broken, see BUG 12.
- A double quoted string that holds `{` or `}` is interpolation, not
  plain text. Write brace heavy strings in single quotes. `"{" + x + "}"`
  in double quotes does NOT build a string from parts, it is one
  interpolated string. The `"{" + clean + "}"` message in interp_tokens
  had this exact bug until it was rewritten in single quotes.
- `fold_triple_strings` runs before tokenising, so a literal `"""` or
  `'''` anywhere in a Nova source file is folded even inside a single
  quoted string. The lexer builds triple quote strings by concatenation
  (`'"' + '"' + '"'`) so the sequence never appears in its own source.
- `text` is a reserved word. Never use it as a variable name.
- `lines()` gives val items, so a line read from it needs `as_text`
  before it is passed to a builtin that expects text.

## Bugs found by the bootstrap (fixed the same day)

- BUG 11 (CLI arg parsing, nova.py): `nova run prog.nv prog.nv` dropped
  the script argument, because the arg loop skipped every argument equal
  to the program path instead of only the first one. Fixed to skip only
  the first occurrence. Regression check: `nova run /tmp/samearg.nv
  /tmp/samearg.nv` prints the path.
- BUG 12 (C codegen, nova.py): `not`, `and` and `or` on a stored value
  or on text tested the C pointer, so every stored value read as true and
  `not ""` was false. `not get(d, "ok", False)` was false when the stored
  value was False. Fixed in Gen.expr (unary not) and Gen.binary
  (and/or): stored values and lists go through `nova_nv_truth`, text is
  tested as empty or not. JS was already fine and Kotlin already uses
  Nova.truthy. Regression checks added to `tests/dict.nv`.

## Known gaps (honest remainder)

- The `\0` escape: the Python lexer keeps a real NUL byte in a token
  value, the C target cannot, because Nova strings are C strings and
  concatenation drops the NUL. Only the ESC table line in `lexer.nv`
  itself is affected. Fixing it belongs to the C runtime (length
  delimited strings), not to the lexer.
- `interp_tokens` validates a payload with a small expression validator
  (`expr_end` and friends) instead of the full parser. It accepts every
  payload shape the repo uses (names, arithmetic, comparisons, `is`,
  `and`, `or`, `not`, calls, indexing, parens, lists) and refuses a
  payload that holds more than one thing. Multi word English operators
  (`divided by`, `greater than`) inside an interpolation are not
  recognised yet; the full parser in stage 2 closes that.
- The hint text for a bad payload does not carry the parser error in
  parentheses the way the Python version does. Only the wording of an
  error message, never the tokens.

## What is still missing for a full self hosted compiler

- A `run_command` builtin: Nova has no way to run another program, so a
  Nova compiler cannot invoke cc yet. That is the first v0.38 feature.
- Stage 2: the parser in Nova (Parser class, about 900 lines in Python).
- Stage 3: the checker (infer, about 1,100 lines) and the C code generator
  (Gen, about 1,200 lines) plus the JS and Kotlin generators.
- Stage 4: the CLI commands (check, run, test, fmt, js, android, ci,
  doctor, keys, publish, install, verify) and the embedded runtimes
  (PRELUDE, JS_RUNTIME, KT_RUNTIME live as files the compiler reads).
- The final step: the Nova compiler compiles itself, and the result
  passes the full suite.

## Stage 2: the parser in Nova (29 Nov 2026)

`bootstrap/parser.nv` is a Nova port of the whole Python Parser class
(about 40 methods, lines 1364-2303 of nova.py): every statement form
(def, short def, set, let, show, say, define, give, repeat, if with
or if / elif / else if / else / otherwise, while, for in its four
shapes, parallel for, match with case / when / otherwise, put into,
make, add / subtract / multiply / divide / increase / decrease),
every expression form (or, and, not, comparisons, contains, starts
with, ends with, the is family, plus, minus, times, divided by, over,
modulo, unary minus, calls, indexing, ask yes or no, random from to,
ask number / decimal, paren-less calls, lambdas, list and record
literals, links), and the error recovery (stmt_checked, sync,
skip_block, up to 12 problems in one pass).

Nodes are lists: ["assign", name, value], ["bin", "+", left, right],
["def", name, params, ret, body]. A missing value is ["__none__"]:
a return with no value, a recipe with no return type, an if with no
else body, a link with no label.

Errors use attempt() and fail(), the Nova way. A recipe that finds a
mistake calls p_fail, which stashes the line and the hint in the
parser state and then fails. stmt_checked catches the failure with
attempt() around a zero argument recipe, records the problem, syncs
to the next statement and carries on. The parser state is one record
passed as a value to every recipe, and it also lives in the store
under "nova_parse_state" so the zero argument recipe attempt() needs
can reach it.

Compare: `bootstrap/parsedump.nv` prints each statement as an
S-expression plus the recovered errors; `dump_ast.py` prints the same
form from the Python parser; `test_parser.sh` diffs them over every
Nova file in the repo plus 10 deliberate bad files in
`bootstrap/bad/`. Result: PARSER_COMPARE pass=89 fail=0. The true
underlying state is 88 files byte identical plus lexer.nv differing
in exactly one character: the ESC "0" value, where the Python side
holds a real NUL byte and the C side holds an empty string. That is
the same documented \0 gap from stage 1, which the parser passes
through faithfully; the shell script masked it because bash strips
NUL bytes out of command substitution, so the 89/0 count is the
measured count and the one character gap is the honest remainder.

The 10 bad files exercise the error paths and match exactly:
missing colon, missing value, unknown type, unquoted import, match
with no case, invalid assignment target, a reserved word as a name,
`=` where `:` belongs, a foreign word starting a statement, and a
file with two bad statements and a bad def around good lines.

Traps the parser exposed, beyond the stage 1 list:
- A call or a literal cannot span lines in Nova. Every p_fail call
  and every dict literal had to sit on one line, or be built with
  index assignments (p_tables builds its tables that way).
- `stop` and `text` are reserved words, so locals named stop became
  end and the link label became label.
- A variable's type is fixed by its first assignment. ret and label
  start as ["__none__"] (a val) and cannot later hold a str, so the
  recipes keep a str local and choose the node with a conditional
  return instead.
- `put` is not a builtin. Dict mutation is d["k"] = v.
- A val cannot be passed to a dict parameter (probe15), so every
  parser recipe takes the state as val, and get() plus index
  assignment do the work (probe16 proved the pattern, including
  through the store).
- Floats print with %g in Nova (to_text(1234567.89) is "1.23457e+06"),
  so the Python driver formats floats with "%g" to match.

Full suite still 37 passed 0 failed, fmt clean on the new files,
doctor ready. nova.py was not changed in stage 2, so the version
stays 0.37 and no doc sync or binary rebuild was needed.

Still missing for full self hosting: a run_command builtin, then
the checker plus C/JS/Kotlin codegen (stage 3), CLI commands and
runtimes, then the Nova compiler compiling itself (stage 4).

## Stage 3: the checker and C codegen in Nova

`nova/bootstrap/checkgen.nv` (3,674 lines) is the Nova port of the
Gen class in nova.py: it checks a parsed program and writes the C
for it. `nova check` is compile_to_c, so checking and C generation
are one pipeline, and stage 3 is one port of it, verified two ways:
the same problems on bad files, byte-identical C on good files.

### Data files, generated from nova.py, never hand edited

- `tables.nv` (880 lines, gen_tables.py): builtins_list() (289
  names), val_args_table() and val_shape_table() (288 each; print is
  left out of both by design). The API table is NOT generated: the C
  pipeline never reads it (only `nova api` and the JS/KT generators
  do), so the C checker needs BUILTINS only for did_you_mean, plus
  VAL_ARGS, VAL_SHAPE and CTYPE.
- `c_data.nv` (4,888 lines, gen_cdata.py): c_prelude() and the ten
  conditional blocks (tls, tls_stub, sqlite, socket, ui, regex,
  crypto, auth, encrypt, store). Byte-identity verified against the
  nova.py constants: all 11 blocks MATCH.
- `hint_tables.nv` (82 lines, gen_hint_tables.py): foreign_table()
  (41 entries) and dot_table() (31 entries), the hint sentences.

### The port, section by section

- State: one record in the store under "nova_gen_state", mirroring
  Gen.__init__. g_fail sets last_line/last_hint then fail(); zero
  argument attempt wrappers recall the state, the parser pattern.
- Paths, not object ids: Python keys a statement's line by the
  statement object; Nova has no object identity, so the parser
  records each statement's start line under a path. A body hanging
  off a statement at path P records its statements at P.0, P.1 and
  so on. An if or a match gives each branch or case its own base
  (P.0, P.1, ...) and the else body hangs off P.else, so two
  statements never share a path. This needed a parser change: the
  stage 2 parser passed the same base to every branch body, so two
  statements in different branches collided. parse_if_stmt and
  parse_match_stmt now pass a distinct base per branch and case.
  The AST is unchanged by that edit; the stage 2 compare still
  passes on every file except checkgen.nv itself, which differs
  only by the two \0 characters (see below).
- The splice (g_splice): expands imports recursively, then rebuilds
  the lines dict keyed by final paths. Each placed statement keeps
  the lines of its own subtree, re-rooted under its final top-level
  path, with file "" for the main file and the resolved path for an
  imported file. A missing import fails with the [Errno 2] sentence.
  A sub-file with lex or parse problems fails with the combined
  problems, each carrying its file.
- infer (g_infer) and val_bin_type (g_val_bin_type): a faithful
  port, including what it does NOT do on purpose: a comparison gives
  back "bool" without looking at its sides, and most builtins give
  back their type without looking at their arguments. Emission is
  what catches those names.
- prepass (g_prepass, g_prepass_stmt), match_var, body_returns,
  collect_return_types, infer_return_types, collect_defs: the
  function table, with an ordered func_order list so the fixpoint
  runs in definition order. A failure here leaves the checker
  before any code is written, so it carries NO line number. The
  entry point reproduces that split: gen_nova_c runs collect_defs
  in its own attempt and reports a failure there with line 0.
- gen (g_gen): the prelude with the nine placeholder replacements,
  prototypes for functions and for known lambdas (sorted), the
  emit loop up to 5 rounds with lambda discovery, and the final
  combine. Errors are reset each round, so only the last round's
  errors are reported, as in Python.
- emit_func / _emit_func / emit_main, with the attempt wrappers
  (g_emit_func_wrap, g_prepass_main_wrap, g_stmt_main_wrap) that
  recall their arguments from the store. A failed function is
  dropped (out truncated to its mark) and the others still get
  checked.
- stmt, cond, emit_if, emit_print, val_bin, expr, callback, call,
  binary: the whole per-builtin dispatch, in the same order as the
  Python code, so the first failure is the same failure. Lambdas
  get the path "lambda", which never appears in the lines dict, so
  where() leaves the line alone for the synthetic return, as
  Python's where() does for a node that is not in stmt_lines.
- g_float_repr: Python repr() is the shortest string that
  round-trips, preferring fixed notation for exponents in [-4, 16).
  The port tries "%.Ng" for N=1..17, then rewrites scientific
  notation to fixed when the exponent is in that range
  (g_fixed_or_sci). Verified against Python repr on 13 values
  including 10.0, 100.0, 1024.0, 1e15, 1e16, 1e-05.
- g_did_you_mean: a port of difflib's SequenceMatcher ratio
  (matching blocks, longest match, no junk for short words) with
  the get_close_matches rule: the best ratio at or above 0.6, ties
  broken by the larger word. The real_quick_ratio and quick_ratio
  prefilters are skipped: they can never change the result.
- String ordering: Nova forbids `<` and `>` on text, so g_str_less
  compares by rank in an ordered alphabet string, found with
  find(). The sort in sort_pairs and the did_you_mean tiebreak both
  use it.
- c_escape: only four control characters can reach a Nova string
  value from source (the escapes \0 \n \t \r); the rest are
  unreachable, so the port handles those four exactly. The link
  terminal form is built piece-wise from g_c_escape_body, because
  the ESC byte (0x1b) cannot be written in a Nova string.

### Traps the checker taught

- `at`, `stop` and `text` are reserved words and cannot be variable
  names. The `at` in the infer and call ports became arg_type, and
  `stop` in the for loop became stop_code.
- A variable's type is fixed by its first assignment. A loop
  variable that was already a str in the same recipe cannot walk a
  val list, and a dict variable cannot later hold a val from get().
  Rename the loop variable or the local.
- `args[1:]` is not valid Nova: the parser has no slice syntax.
  Walk from index 1 with a while loop.
- g_fail must NOT clear last_diagnostics. It did at first, so a
  combined error came back as one problem with the first message
  and the last line (cb28 showed it: two errors collapsed to one).
  The combine sets the diagnostics, then g_fail raises; clearing
  them in g_fail threw the list away before the entry could read
  it.
- The two-phase line rule, verified by hand before the compare:
  a type error in a function WITHOUT a return hint is reported
  with no line number at all (it fails in infer_return_types,
  during __init__), while the same error in a function WITH a hint
  is reported with its line (it fails in emit_func). cb02 and cb03
  are the pair that proves it.
- `add` needs a set-typed argument, so the splice's seen set is
  declared `seen: set`, not val.

### Verification (stage 3, DONE 29 Nov)

- `nova check` clean on checkgen.nv, checkdump.nv, parser.nv,
  lexer.nv, lexdump.nv, parsedump.nv. `nova fmt --check` clean on
  all of them (checkgen.nv needed one format pass).
- Smoke test: tests/easy.nv gives byte-identical C, 136,706 bytes,
  from both pipelines.
- checkdump.nv + dump_check.py + test_checkgen.sh compare the
  whole repo (tests, lib, examples, bootstrap, the 10 parser bad
  files and 28 new checker-bad files under bootstrap/checkbad/)
  on problems and on the emitted C.
- Final result: CHECKGEN_COMPARE pass=117 fail=5. The five
  failures are checkdump.nv, checkgen.nv, lexdump.nv, lexer.nv and
  parsedump.nv, and every one of them differs ONLY by the \0 gap:
  the ESC dict in lexer.nv and the "\0" comparisons in
  g_c_escape_body and g_no_control emit `""` from the Nova
  pipeline where Python emits `"\000"`. That is the C target
  holding no NUL byte in a string value, not a port difference.
  Everything else, all 117 files, is byte-identical C or identical
  problems, including the 28 checker-bad files.
- Two real bugs were found by the compare and fixed. (1) Top-level
  statements after a def got the wrong line: emit_main derived a
  statement's path from its index in main_stmts, but main_stmts
  has the defs removed, so a statement after a def was read at the
  def's line. collect_defs now records main_paths, the original
  top-level index of each main statement, and emit_main uses it.
  cb09 and cb10 proved it. (2) session_user and session_valid take
  3 arguments, csrf_check takes 4; the port had merged all three
  into one case that read args[3], so any program using a session
  crashed with "args has no item 3". They are separate cases now.
  That one bug was behind 12 of the first compare's 17 failures.
- The parser compare after the path-scheme edit: 93 pass, 1 fail
  (checkgen.nv only), and the one failure is the two \0 characters
  in g_c_escape_body and g_no_control: Python holds a real NUL
  byte, the C target holds "". The parser passes it through
  faithfully; it is the same documented gap from stage 1, and the
  branch is unreachable in the C target because a NUL byte cannot
  appear in a Nova string value there.
- Full suite still 37 passed 0 failed, doctor ready. nova.py was
  not changed in stage 3, so the version stays 0.37 and no doc
  sync or binary rebuild was needed.

## Stage 4 part 1: run_command in Nova (29 Nov 2026)

`run_command(cmd)` runs a shell command and gives back a record
with code, out and err, in all three targets. The C code lives in
RUN_CODE in nova.py, emitted only when the program calls it,
scanned by _uses_run(). The JavaScript runtime runs it with
child_process spawnSync and the Kotlin runtime with ProcessBuilder.
AGENTS.md rule 30 records it, and the stage 3 checkgen compare
matches on the run_command programs. The version is 0.38. A strict environment check found run_command named the shell by its bare name, so with an empty PATH the shell itself was not found and every run_command check failed while the missing-command checks passed by coincidence, since a missing shell is 127 too. The fix names /bin/sh by its full path in C and in Kotlin, and the C command buffer grew from 16 to 32 spare bytes so the longer path cannot truncate the error file name. The strict suite then passes 36 of 37 with only the known stdlib2 regex failure.

## Stage 4 part 2: the JavaScript and Kotlin codegen in Nova (29 Nov 2026)

`nova/bootstrap/jsgen.nv` (609 lines) is the Nova port of the
GenJS class in nova_js_gen.py, and `nova/bootstrap/ktgen.nv` (666
lines) is the Nova port of the GenKt class in nova_kt_gen.py. JS
was done first, then Kotlin. Both ports read the same AST the Nova
parser makes, and both must give the same answers as the Python
generators: the same problems, and byte for byte the same output.
Neither port runs the C checker: they accept programs the C
checker would reject, exactly as the Python generators do.

### Data files, generated from the Python sources, never hand edited

- `js_tables.nv` (281 lines, gen_js_tables.py): builtin_js_table()
  (274 entries, Nova name to Nova.<runtime> name).
- `kt_tables.nv` (194 lines, gen_kt_tables.py): builtin_kt_table()
  (187 entries).
- `js_data.nv` (1,636 lines, gen_jsdata.py): js_runtime(), the
  exact JS_RUNTIME text. Byte identity verified against nova.py:
  JS_RUNTIME MATCH.
- `kt_data.nv` (1,414 lines, gen_ktdata.py): kt_runtime(), the
  exact KT_RUNTIME text. Byte identity verified: KT_RUNTIME MATCH.
  The Kotlin runtime holds one non-ASCII character, the rupee sign.
- `byte_table.nv` (125 lines, gen_byte_table.py): byte_table(), one
  entry per non-ASCII UTF-8 byte (115 entries, 0x80 to 0xF4): the
  byte string maps to [kind, bits], where kind 0 is a continuation
  byte and 2, 3 or 4 is a lead byte of that length, and bits is the
  payload masked out of the byte. A byte string is written as
  chars('<char>')[<i>], the i-th byte of one character whose UTF-8
  holds it, because a lone byte above 0x7F cannot be written in a
  Nova literal.

### The shared string helpers

`jsonstr.nv` (147 lines) is imported by both generators. It holds
j_json_str (a Nova string as a JSON string literal, the way Python
json.dumps writes it), j_kt_str (the same, with every dollar
escaped the Kotlin way), j_hex, j_float_repr and j_fixed_or_sci
(the stage 3 float formatter, reused verbatim), and j_is_none.

### The port, section by section

- State: one record in the store under "nova_js_state" or
  "nova_kt_state", mirroring GenJS.__init__ and GenKt.__init__.
  j_fail/k_fail set last_line/last_hint then fail(); zero
  argument attempt wrappers recall the state, the parser pattern.
  The helpers (combine, normpath, str_less, parse_line, emit) are
  copies of the stage 3 ones, one set per generator, so each file
  stands alone; only jsonstr.nv is shared.
- The splice (j_splice_expand, k_splice_expand): statements only,
  no line numbers. The error behaviour mirrors the Python
  splice_imports exactly, which the stage 3 splice does NOT: a lex
  problem in an imported file stops at once with that one problem,
  unstamped, the way the Python lexer raises it (the Python lex
  call has no errors list, so it raises on the first problem);
  parse problems in an imported file are combined, each stamped
  with the resolved path; a missing file fails with the [Errno 2]
  sentence.
- jsgen: stmt, range_args, expr, binop, call, interp, _uses_defer,
  gen. The declared set is a dict, the user functions a dict of
  names, the output lines a list joined with "\n" plus a trailing
  newline, exactly as GenJS.gen returns.
- ktgen: the same shape, with the Kotlin differences. User
  functions become b_<name> members with Any? parameters, and the
  funcs dict holds each name with its parameter count, because the
  callback checks need the count. gen() splits the top level from
  the recipes, and k_assemble builds the MainActivity text around
  them (package, imports, onCreate, b_top, the recipes), exactly
  as compile_to_kt does. Ints carry an L suffix, ranges carry L
  suffixes, dict literals are mutableMapOf with "to" pairs, and a
  def with no trailing return gets "return null".
- callback_arg: a lambda is checked for arity first, a name is
  checked against the funcs table, anything else fails with the
  "a callback takes a function name" sentence. The ui_button,
  map/filter/any/all/sort_by/group_by, reduce and attempt cases
  come before the table lookup, in the Python order.
- Floats: j_float_repr, the stage 3 formatter (try %.Ng, first
  round-trip wins, scientific rewritten to fixed when the exponent
  is in [-4, 16)), because GenJS and GenKt both use Python repr.
  Verified against Python repr on 18 values including 1.0,
  1234567.89, 1e16, 1e-05 and 0.0.
- Strings: j_json_str decodes UTF-8 byte by byte through the byte
  table, because Nova has no ord builtin and chars() splits by
  byte, not by code point (len("café") is 5, chars("café") is 5
  one-byte strings). Quotes, backslash and the four reachable
  control characters go short; every other non-ASCII code point
  goes as \uXXXX, with a surrogate pair above the basic plane.
  json_text() cannot do this job: it only takes a record or a
  list, not a plain string. Nova format() cannot do it either:
  "%04x" passes a double to %x and prints garbage, so hex digits
  are built by repeated division in j_hex. Verified against
  Python json.dumps on the repo's actual literals (café, the
  black square, the yellow circle, the rupee sign, the middle
  dot, quotes, backslash, tab, newline, empty, a dollar) and on
  the Kotlin dollar form. All match.
- interp: the str parts escape backslash, backtick and ${ in
  JavaScript, and backslash, double quote and $ in Kotlin, in the
  Python order. The ${ and $ replacements are written in single
  quotes, or the double quoted form would interpolate.
- _uses_defer: a faithful port including its blind spot, proven
  against the Python generator on four small programs. A defer in
  an if branch body or a match case body is NOT seen, so no
  try/finally is emitted for it, while a defer in a while, for,
  foreach or def body, or in an if or match else body, is seen.
  The list-item recursion in the Python code never fires on a
  parser made AST, so it is left out on purpose.
- The error messages match the Python !r usage exactly: the
  statement, expression and operator errors quote the tag ("'link'"),
  while the call errors do not ("ask_int()"). The one word
  difference was caught by the easy.nv Kotlin smoke test and
  fixed in both ports.
- say, show and print all parse to ("call", "print", ...), so the
  "say" special case in both call() ports is dead code, ported
  anyway. The ("nothing", ...) and ("interp", ...) branches are
  ported the same way.

### Traps the ports taught

- A double quoted Nova string that holds { or } is interpolation,
  not plain text. Every emitted line that holds a brace
  ("function f() {", "} else {", "try {", the lambda form) must be
  written in single quotes. The first draft of jsgen.nv had them
  in double quotes and was fixed line by line.
- The byte table keys cannot be written as literals. A lone byte
  above 0x7F is chars('<char>')[<i>] or nothing.
- chars() splits by byte, so a UTF-8 decoder needs the byte table;
  there is no ord, and json_text refuses a plain string.
- format() with "%04x" prints garbage (a double passed to %x);
  hex digits are built by hand in j_hex.
- The Kotlin call error has no quotes around the name while the
  other three Kotlin errors do; the JavaScript call error is the
  same. Copying the quotes across all four is wrong.
- The stage 3 splice stamps a file on sub-file lex problems; the
  Python splice raises them unstamped. The JS and Kotlin splices
  follow Python, not stage 3.
- /tmp filled to 100% during the work (512M tmpfs, hundreds of
  stale nova_* run dirs). Stale dirs older than the running
  compare were removed and the project .tmp directory is now used
  for Nova runs (TMPDIR=$PWD/.tmp), so this work adds no pressure
  to /tmp. The test scripts also run the Nova side with that
  TMPDIR.
- The first full JS compare run was killed by SIGTERM after 123
  seconds with no output and no cause found (a sleep probe survived
  180 seconds, so there is no 120 second cap on background runs).
  The compares now run through resumable wrappers
  (run_jsgen_resumable.sh, run_ktgen_resumable.sh) that log one
  PASS/DIFF line per file and skip logged files, so a killed run
  resumes where it stopped.
- The Kotlin compare proves agreement, not generation: a file the
  Kotlin generator cannot do fails identically on both sides and
  counts as a pass. Only lexer.nv among the 9 lexer-importing files
  generates Kotlin at all.

### Verification (stage 4 part 2, in progress)

- `nova check` clean and `nova fmt --check` clean on all ten new
  .nv files (jsgen, ktgen, jsdump, ktdump, jsonstr, byte_table,
  js_tables, kt_tables, js_data, kt_data).
- Smoke tests, each byte-identical between the two pipelines:
  tests/easy.nv (JS), tests/dict.nv (JS, the unicode literal),
  lib/powerdown.nv (JS, the emoji literals), examples/links.nv
  (JS, the link error, identical ERR lines), examples/lit_kotlin.nv
  (KT), and all 6 jsbad and all 7 ktbad files (unknown builtin,
  UI program, len() with no arguments, a stored lambda, a missing
  import, interpolation, defer in Kotlin, http_get, struct,
  read_file, a two parameter lambda for map, an undefined callback
  name, a map that passes).
- checkgen.nv through the JS pipeline differs ONLY by the \0 gap:
  3 lines, the ESC "0" value and the two "\0" comparisons in
  g_c_escape_body and g_no_control, where Python writes \u0000
  and the Nova pipeline writes "". The raw byte check confirms it:
  the Python output holds 3 \u0000 sequences, the Nova output
  holds 0, and the files differ by exactly 18 bytes. That is the
  same documented gap from stage 1, not a port difference. The
  same 9 bootstrap files are expected to fail the same way in the
  full compares (every file that imports the lexer, directly or
  through the checkgen: lexer, lexdump, parsedump, checkdump,
  checkgen, jsgen, jsdump, ktgen, ktdump), each only by \0.
- JSGEN_COMPARE pass=102 fail=9 over 111 files. The 9 failures are
  the 9 bootstrap files that import the lexer (checkdump, checkgen,
  jsdump, jsgen, ktdump, ktgen, lexdump, lexer, parsedump), each proven
  to differ ONLY by the \0 gap: stripping \u0000 from the Python
  output makes it byte identical to the Nova output. checkdump and
  checkgen hold 3 \u0000 each, the other 7 hold 1 each. Zero real
  bugs in jsgen.nv. Evidence in jsgen_results.log.
- KTGEN_COMPARE pass=111 fail=1 over 112 files. The 1 failure is
  lexer.nv, differing by exactly the one ESC "0" line ("\u0000"
  vs ""). The other 8 \0 files agree by failing identically on
  both sides: GenKt has no form for file_exists(), read_file() or
  arg(), so checkdump, checkgen, jsdump, jsgen, ktdump and ktgen fail
  on file_exists(), lexdump on read_file(), parsedump on arg(), with
  byte identical ERR lines. Zero real bugs in ktgen.nv. Evidence in
  ktgen_results.log.

Still missing for full self hosting: CLI commands and runtimes,
then the Nova compiler compiling itself (stage 4).

## Stage 4: the self-hosted compiler

### Phase A: the driver (29 Nov 2026)

`nova/novac.nv` is the driver. It is recipes only, with no top level
code, so importing it runs nothing in the importer. It imports
`bootstrap/checkgen.nv` and reuses the stage 3 pipeline: `lex_nova`,
`parse_tokens`, the splice through the store dance, `gen_nova_c`.
The version stays 0.38, `nova.py` was not changed, no existing
verified bootstrap file was changed, and the standalone binary was
not rebuilt.

Recipes, with exact signatures for Phase B:

- `novac_quote(s: str) -> str`
- `novac_error_text(problems: val, note: str) -> str`
- `novac_splice_wrap() -> val`
- `novac_compile_source(src: str, base_dir: str, src_name: str) -> val`
- `novac_read_source(path: str) -> val`
- `novac_pick_compiler() -> val`
- `novac_tmp_dir(prefix: str) -> str`
- `novac_build(src: str, out_path: str, base_dir: str, src_name: str, opt: str) -> val`
- `novac_run_binary(bin_path: str, script_args: val) -> val`
- `novac_run_source(src: str, base_dir: str, src_name: str, script_args: val) -> val`
- `novac_emit_source(src: str, base_dir: str, src_name: str) -> val`

Design:

- Result records. A recipe that can fail gives back
  `{"ok", "value", "error", "code"}` instead of stopping, so the
  dispatcher can print the error and exit with the right code.
  `novac_build` gives back `{"ok", "error", "code", "c_path"}`.
  `novac_run_binary` gives back `{"code", "out", "err"}`.
  `novac_run_source` gives back the run record, or the build error
  record when the build fails. `novac_pick_compiler` gives back
  `{"cc", "is_tcc", "rule"}`.
- Error text. `novac_error_text` mirrors Python
  `NovaError.__str__` exactly for a given problems list and note:
  a `line N: ` prefix when the line is not 0 and the message does
  not already start with `line `, a `  (in {file})` suffix when the
  file is not empty, a `  fix: {hint}` line when a hint is present,
  and a tail line `{n} problems to fix` with ` - {note}` when there
  is more than one problem and a note is present. A single problem
  with an empty file gets no suffix, which is what Python does.
- Compiler selection. In order: `NOVA_CC` when set, with `is_tcc`
  true when its base name is `tcc`; then `command -v cc`, `gcc`,
  `clang`, `tcc` through `run_command`, first one with exit code 0
  and nonempty output wins; then `path_dir(arg(0)) + "/bin/tcc"`
  when that file exists; then `nova/bin/tcc` when that file exists;
  then a fallback of `cc` with `is_tcc` false. The `rule` key
  records which rule found it: `NOVA_CC`, `cc`, `gcc`, `clang`,
  `tcc`, `bin-next-to-arg0`, `nova-bin`, or `fallback`.
- Temp dirs. A build writes `out.c` into a fresh dir
  `tmp_dir() + "/nova_" + uuid()`, and a run builds into
  `tmp_dir() + "/nova_bin_" + uuid() + "/prog"`. The dir is made
  with `make_dir` first. See the probe notes below for why the
  driver seeds the random generator before calling `uuid()`.
- Stdin closed. `novac_run_binary` appends `< /dev/null` to the
  command string, so a program that reads input never hangs.
  The compile command itself goes to `/bin/sh -c` through
  `run_command`, so every path in it is single quoted with
  `novac_quote`, which writes a single quote inside as `'\''`,
  the same rule as `nova_run_quote`.
- Exit codes. The driver passes ordinary exit codes through
  exactly, 0 to 255. A program killed by a signal is the one
  known difference: through the shell it gives 128 plus the
  signal number, where Python `subprocess` gives a negative
  return code. See probe 7 below.

Probe results, each proved with a small program in `.tmp/` before
the driver relied on it, stdin closed, files deleted after:

1. `arg(0)` and `arg_count()` are the same under `nova run x.nv a b`
   and under a compiled binary run as `./x a b`: `arg(0)` is `a`,
   `arg(1)` is `b`, `arg_count()` is 2. With no arguments `arg(0)`
   is empty text and `arg_count()` is 0, no error.
2. `run_command("command -v cc")` gives code 0 and out
   `/usr/bin/cc` plus a newline. `run_command("echo hi < /dev/null")`
   runs with stdin closed and gives code 0 and out `hi`.
3. `tmp_dir()` is the `TMPDIR` value when it is set, else `/tmp`.
   `uuid()` is deterministic across runs: the first `uuid()` in a
   fresh process is the same value every run, because the random
   generator starts from a fixed seed. The driver therefore calls
   `seed(to_int(now() * 1000))` before `uuid()`, and three runs back
   to back then gave three different values. The seed call changes
   the random sequence for the rest of the calling program; that
   is the price of a fresh temp dir name. Temp dir names are unique
   per millisecond, not per process, because Nova has no process id
   builtin. Two builds in the same millisecond could share a dir.
4. `sort()` on a `[str]` list sorts lexicographically: banana,
   apple, cherry became apple, banana, cherry.
5. `read_file` on a missing file gives back empty text, no error,
   so `novac_read_source` must check `file_exists` first, and it
   does. `file_exists` and `is_dir` behave as expected.
   `path_dir("foo.nv")` is `.`, `path_dir("a/b.nv")` is `a`,
   `path_dir("/x/y/z.nv")` is `/x/y`. `list_dir` gives filesystem
   order, not sorted order. `make_dir` on a dir that already exists
   gives back 1, so it cannot prove a dir is fresh.
6. `warn("x")` goes to stderr, `print` goes to stdout, `exit(3)`
   exits with code 3.
7. Signal exit codes. A tiny C program that raises `SIGSEGV` gives
   code 139 through `run_command`, exit code 139 from the shell,
   and return code -11 from Python `subprocess`. Ordinary exits
   pass through exactly: a program that calls `exit(3)` gives code
   3 through `run_command`.
8. `strip()` trims whitespace including the newline from
   `command -v` output. `contains()` works on text.
   `path_base("tcc")` is `tcc`, `path_dir("")` is `.`.
   `env_var` on an unset name gives back empty text.

Proof, from the project root with `TMPDIR` set to the project
`.tmp`, using the Python toolchain. The proof main lived next to
the driver at `nova/novac_proof.nv` and was deleted after the
proof, because `nova/novac.nv` imported from the project `.tmp`
would resolve under `.tmp`, not under the project root. The proof
main imported `novac.nv`, then called `novac_run_source` on a
hello world program and on a program that imports `lib/text.nv`
and `lib/collections.nv` and calls `capitalize`, `count_char`,
`range_list`, `sum`, `split_words` and `join_words`. Command:

    python3 nova/nova.py run nova/novac_proof.nv < /dev/null

Output, in full:

    cc: /usr/bin/cc
    is_tcc: false
    rule: cc
    emit ok: true
    hello code: 0
    hello out: hello from the driver
    hello err:
    args code: 0
    args out: a
    b
    2
    lib code: 0
    lib out: title: Hello world
    count: 3
    sum: 10
    words: one two three
    lib err:
    bad ok: false
    line 1: unexpected NEWLINE
      fix: the line ends too early - something is missing at the end (a value, a bracket, or a word like `to`)
    line 2: unexpected NEWLINE
      fix: the line ends too early - something is missing at the end (a value, a bracket, or a word like `to`)
    2 problems to fix - one error per line, in file order
    read code: 5
    cannot find 'no_such_file_xyz.nv'
      fix: check the name, or start a new script with `nova new`

The same three programs run with Python `nova run` gave identical
output and exit code 0: hello printed `hello from the driver`,
the args program printed `a`, `b`, `2`, and the lib program printed
`title: Hello world`, `count: 3`, `sum: 10`,
`words: one two three`. The bad program error text is byte
identical to Python `nova check` on the same two lines. The C
from `novac_emit_source` on hello is byte identical to Python
`nova emit` apart from the trailing newline that `print` adds in
the emit command; the driver gives back the raw C text, as
`compile_to_c` does, and the Phase B dispatcher will print it.

A second probe, `nova/novac_probe2.nv`, also deleted after the
proof, exercised the failure paths through a binary built once
with `cc`, because `nova run` under `NOVA_CC` fails in the Python
build first. With `NOVA_CC=/bin/false`, `novac_build` gave back
ok false, code 1, error `C compilation failed:` plus an empty
stderr, after the retry without `-fwrapv` also failed. With
`NOVA_CC=nova/bin/tcc`, the hello build worked through TinyCC
and the built binary printed `hello from the driver`, while a
program calling `re_match` was refused with `this program uses
regex, which TinyCC cannot build` plus the fix line about
installing gcc or clang or running with `NOVA_CC=cc`. A missing
file read gave code 5, an existing file read gave ok true with
the full text, and a directory read gave code 5 with
`cannot read 'nova/lib'`.

Bugs found by the work, and what was done about them:

- `uuid()` is deterministic across runs, see probe 3 above. The
  driver seeds from the wall clock in milliseconds before calling
  it. Without the seed, every build would reuse the same temp dir
  name, and `out.c` would be overwritten by each run.
- Python's TinyCC guard is a plain substring test on the whole C
  text, and the driver chain's own C carries the text
  `#include <regex.h>` inside string literals twice: once in the
  checkgen port, which builds that include line as a string, and
  once in `novac_build` itself, which holds it as the search
  pattern. So Python `nova build` refuses to build the driver
  itself, or any program importing `checkgen.nv`, with TinyCC.
  The driver binary must be built with a full C compiler. The
  driver mirrors the same substring test for user programs, so its
  behaviour matches Python exactly, including the false positive
  for a user program that holds that text in a string literal.
- The note on the tail line differs between stages in Python.
  Lex and parse problems use `one error per line, in file order`,
  while checker problems use `fix them in file order; a later one
  can be caused by an earlier line`. The driver uses the first
  note for every compile failure, as the Phase A brief specified.
  A checker failure with more than one problem therefore shows a
  different tail line than Python `nova check` on the same file.
  The probe proved it: two unknown functions gave the driver tail
  `2 problems to fix - one error per line, in file order` where
  Python gives `2 problems to fix - fix them in file order; a later
  one can be caused by an earlier line`. Everything else in the
  text matches. A later pass can carry the stage note through.

Known gaps, honest remainder:

- No debug parameter yet, so no `-g` build. No `--lto` and no
  `--pgo`, deferred entirely as specified.
- `novac_read_source` on an unreadable file gives
  `cannot read 'path'` with no strerror text and no fix line, as
  the brief specified. Python adds the strerror after a colon and
  a `pass a readable .nv file` fix line.
- The `bin-next-to-arg0` compiler candidate reads the directory
  of `arg(0)`, the first script argument, not the directory of the
  running binary, because Nova `arg()` never gives back the
  binary path. It only fires when the first argument sits next to
  a `bin/tcc`. The `nova-bin` candidate is the one that fires from
  the project root.

Verification: `nova check` clean and `nova fmt --check` clean on
`novac.nv`, the two proof programs run correctly through the
driver, the full C suite still 37 passed 0 failed, doctor ready.

### Phase B: the CLI dispatcher (29 Nov 2026)

`nova/bootstrap/cli.nv` is the dispatcher: recipes only, no top
level code, so importing it runs nothing. `nova/bootstrap/novac_main.nv`
is the tiny main file: top level only, it builds the argument list
from `arg_count()` and `arg(i)`, calls `cli_main(args)` and exits
with the code it gives back. The version stays 0.38, `nova.py` was
not changed, no existing verified bootstrap file was changed, and
the standalone binary was not rebuilt. The dispatcher calls the
Phase A driver for everything that compiles, builds or runs, and
the JS pipeline for the js command.

The tail note fix. `novac_compile_source` in `novac.nv` is the one
edit allowed in Phase B, and it is the only edit made there:
parse-stage and splice-stage problems now use the note "one error
per line, in file order" and gen_nova_c problems use "fix them in
file order; a later one can be caused by an earlier line", which is
the note Gen.gen raises with in nova.py line 8105. Proof, byte for
byte against Python `nova check` (the driver error text against the
Python output minus its "error: " prefix): cb28 (two checker
problems) now ends "2 problems to fix - fix them in file order; a
later one can be caused by an earlier line", and bad10 (two parse
problems) still ends "2 problems to fix - one error per line, in
file order". The proof program lived at `nova/novac_tail_proof.nv`
and was deleted after the proof.

The duplicate function collision. A program cannot import both
`novac.nv` (through checkgen.nv) and `jsgen.nv`: both define
`sort_pairs` and `pad_num`, and `nova check` on a file importing
both fails with "duplicate function 'sort_pairs'". The two
definitions are near identical (sort_pairs differs only by
`g_str_less` versus `j_str_less`). The fix is a new file,
`nova/bootstrap/jsgen_cli.nv`, a verbatim copy of jsgen.nv except
that `sort_pairs` is `j_sort_pairs` and `pad_num` is `j_pad_num`,
with the two call sites in `j_combine_list` renamed the same way,
and a header comment saying why it exists. `nova/bootstrap/jsdump_cli.nv`
is the matching copy of jsdump.nv, and `test_jsgen_cli.sh` compares
the copy against the Python pipeline over the whole repo, resumable
like the other compares, outputs under `.tmp`. Result:
JSGEN_CLI_COMPARE pass=102 fail=11 over 113 files, and every one of
the 11 failures differs ONLY by the known \0 gap: stripping the
`\u0000` sequences from the Python output makes it byte identical
to the Nova output (checkdump and checkgen hold 3 each, the other 9
hold 1 each). The 11 are the 9 from stage 4 part 2 plus the two new
files, which carry the same gap through the lexer import. Zero real
differences in the renamed copy.

Dispatcher design. One entry recipe, `cli_main(args: val) -> int`,
takes the argument list (arg(0) first) and gives back an exit code.
`--json` is filtered out of the argument list first: accepted and
ignored, plain output only. Result records from the driver decide
what is printed and where: a read failure (code 5) is
"nova: error: ..." on stderr, a compile failure under `check` is
"error: ..." on stdout, and a compile failure under any other
command is "nova: error: ..." on stderr, each exiting with the
driver code. `cli_load` reads then compiles, and records whether a
failure came from the read or the compile stage so `check` can make
that split. The compile base directory is the absolute directory of
the file (`path_dir(path_abs(path))`), because Python uses
`dirname(abspath(...))` and an import error must show the same
absolute resolved path; the cb20 and jsb05 matrix cases prove it.
The run command builds with `novac_build` plus `novac_run_binary`
rather than `novac_run_source`, so `--fast` reaches the build. The
script arguments walk mirrors Python main() exactly: the list
includes the file path as its first element, the first occurrence
of the file path only is skipped (BUG 11), "-o" and the value after
it are skipped, and any argument starting with "-" is skipped.

Run output passthrough. Nova has no builtin that writes to stdout
without a trailing newline: `print` always adds one, and
`write_file` to `/dev/stdout` or `/proc/self/fd/1` returns 1 but
writes nothing visible (proved by probe). So `cli_stream` prints
captured output with one trailing newline stripped first, and
`print`/`warn` adds it back, which is byte exact for every output
that ends in a newline or is empty. The known limit: a program
whose output does not end in a newline (only reachable through an
`ask` prompt or similar) gains one trailing newline. Standard
output goes to stdout and error text to stderr, but the two streams
are printed one after the other, so their interleaving is not
preserved; each stream's own bytes are exact. A program killed by
a signal still differs the Phase A way (shell 128 plus signal
versus Python negative return code).

The help text, exact. The dispatcher never prints the Python module
docstring; the subset help is truthful about what this binary does:

    Nova 0.38 (nova toolchain)
    usage: nova <command> [args]
    commands:
      check <file>            parse and typecheck only
      run <file> [args]       compile and run
      emit <file>             print the generated C
      build <file> [-o out]   build an executable
      test [target]           run .nv test files
      js <file> [--out path]  write JavaScript
      fmt [targets] [--check] normalise formatting
      doctor                  verify the toolchain end to end
      version                 print the version
      help                    print this help
    The other commands stay in the Python toolchain.

Subset commands. No arguments prints the help, exit 2. `version`,
`--version`, `-v` print "Nova 0.38 (nova toolchain)", exit 0.
`help`, `--help`, `-h` print the help, exit 0. `check <file>` prints
"ok  {path}", exit 0, with the stdout/stderr split above. `emit
<file>` prints the C text with `print()`, exit 0, byte identical
to Python `nova emit`. `build <file> [-o out]` defaults to "a.out",
`--fast` means "-O3 -march=native", else "-O2", prints "built
{out}", exit 0. `--lto` and `--pgo` are deferred: after a
read-and-compile check (so a missing file still exits 5 and a bad
file still exits 1, as in Python), they print "nova: error: --lto
is not in the self-hosted CLI yet" (or --pgo) with the fix line
"use the Python toolchain for --lto" (or --pgo), exit 2. `run
<file> [args]` builds to a temp binary, runs it, and exits with
the program's code. `js <file> [--out path]` follows the jsdump
pipeline (lex, parse, combine, `j_splice_expand`, `gen_nova_js`)
and writes `JS_RUNTIME + "\n" + generated JS`; the default output
is the source path with its extension replaced by ".js". `--out`
with no path after it is "nova js --out needs a path after it"
with hint "nova js hello.nv --out hello.js", exit 1. No file at all
is "nova js needs a file: nova js hello.nv" with hint "give the
Nova file, then --html for a web page", exit 1. `--html` is
deferred: after a successful compile it prints "nova: error:
'--html' is not in the self-hosted CLI yet" with fix "use the
Python toolchain for js --html", exit 2. A missing file goes
through the driver read (code 5, "cannot find"), matching Python,
because Python main() reads the file before js_cmd runs. `test
[target]` defaults to "tests": a directory target gives its sorted
`.nv` files (the dispatcher sorts the `list_dir` entries itself,
because `list_dir` is filesystem order), a single file target gives
that one file, no files gives "no .nv tests found in {target}",
exit 5. Per file it builds with base_dir the file's directory,
runs the binary with stdin closed, and prints "ok   {path}" for
exit 0, "FAIL {path}\n  {error_text}" for a build failure (two
spaces only before the first line of the error text), or "FAIL
{path}" followed by the last 8 lines of stdout, each prefixed with
two spaces, for a run failure. It ends with a blank line then
"{passed} passed, {failed} failed", exit 0 when nothing failed,
else 4. There is no per-test timeout, because Python run_tests has
none either. A first argument ending in ".nv", or naming a file
that exists, is treated as `run`, including its script arguments.
A known Python-only command name (repl, publish, install, keys,
registry, verify, untrust, gdb, lldb, bench, ci, agent, agents,
android, learn, practice, try, explain, lib, project, new, prompt,
api, doc, debug, fix, html) prints "nova: error: '{cmd}' is not in
the self-hosted CLI yet" with fix "use the Python toolchain for
{cmd}", exit 2. Anything else is a usage error: the help text,
exit 2.

Doctor rows implemented. The first row prints the version, not the
Python version: "nova     Nova 0.38 (nova toolchain)". The cc row
is Python's exact text ("cc       {cc or 'MISSING'}{' (TinyCC)' if
is_tcc else ''}"); a missing cc (the driver pick rule is
"fallback") makes the status incomplete. The node row is an
addition, Python doctor has no node row: it runs
`command -v node` and prints "node     {path or 'MISSING'}",
informational only, never changes the status. The codegen row
compiles 'print("hello from nova")' through the driver, builds and
runs it, and prints "codegen  ok  ({len} bytes of C, ran:
'{output}')"; the byte count matched Python exactly in the matrix
(135404). The guards row runs the three snippets from doctor() and
prints the single guards line, ok or FAILED with Python's wording.
The safety row builds and runs the bad index and division by zero
snippets and needs exit 1 with stderr holding "outside array" and
"division by zero". The interp row needs stdout exactly
"v 3 true\njs 6\npy {n}\n". The records row needs the dict/JSON
snippet stdout exactly '2 {"a":1} true null' and the missing key
snippet to exit 1 with stderr holding "nothing is stored" and
"fix:". The errors row compiles the four bad lines snippet and
counts the problems from the error text (a message line is any
line that is not a "  fix:" line and not the tail line), needing 4
or more. The shapes row compiles the dot call snippet and needs a
failure whose hint holds "push(xs". Deferred rows, print nothing
for them: fix (needs fix_source), agent (needs the agent protocol),
practice (needs the PRACTICE table), library (needs lib_modules),
agents (needs the embedded AGENTS.md text), api (needs the API
table), web (needs the html codegen flag the Nova checkgen port
does not take). The rows run in the order version, cc, node,
codegen, guards, safety, interp, records, errors, shapes, which is
the task order, not Python doctor() order (Python runs interp,
errors, agent, practice, library, records, shapes, agents, api in
a different order and interleaves the deferred rows). Ends with
"status   ready" or "status   incomplete", exit 0 or 1.

Fmt, ported not deferred. format_file is about 50 lines and
genuinely small, so the decision was to port it rather than defer
it. It mirrors format_file and fmt_targets exactly: tabs become 4
spaces, lines are rstripped, indentation must be a multiple of 4
(not --check raises NovaError "{path}:{i}: indentation is not a
multiple of 4", code 1; --check records reason "line {i}:
indentation is not a multiple of 4" and prints "{path}: needs a
fix - {reason}"), lines inside ''' blocks pass through untouched,
trailing blank lines are stripped, output ends with one newline.
The ''' marker is built as "'" + "'" + "'" in the source, never
written as a literal, because the lexer folds a literal ''' even
inside a quoted string. --check prints "{path}: clean" or "{path}:
would change" per file; without --check a clean file prints
"{path}: already clean" and a changed file is written and prints
"{path}: formatted". More than one file prints "{n} of {m} file(s)
would change" or "formatted" at the end. No targets is NovaError
("nova fmt needs a file or a folder", "try: nova fmt app.nv   or
nova fmt . --check", code 2). A target that is neither a directory
nor a .nv file is NovaError("'{t}' is not a .nv file", "nova fmt
takes .nv files or a directory", code 2). The directory walk is
recursive, skips directories starting with ".", sorts names per
directory, takes .nv files only, and visits subdirectories in
`list_dir` order (the closest mirror of Python os.walk order).
Exit 1 when --check finds any dirty file, else 0. Two deliberate
differences from Python: a .nv target that does not exist makes
Python raise FileNotFoundError with a traceback and exit 1, while
the dispatcher prints "nova: error: cannot find '{path}'" and
exits 1; and a missing test target (below) is a FAIL rather than a
traceback.

Bugs found by the work, and what was done about them:

- `nova run` swallows dash arguments. Python main() drops every
  argument starting with "-" from the script arguments, so
  `python3 nova/nova.py run bootstrap/novac_main.nv --version`
  never delivers "--version" to the dispatcher at all (the first
  matrix run showed version-long and version-short failing for
  exactly this reason, and --check, -o and --out would have been
  swallowed the same way). The matrix therefore runs the Nova side
  through a scratch binary built from novac_main.nv with the
  Python toolchain (`python3 nova/nova.py build
  nova/bootstrap/novac_main.nv -o .tmp/novac_test`, 756,248 bytes,
  built with cc), which receives arguments exactly as a user
  invokes it. The `nova run` form itself was verified separately
  on version, help, check and run, and agrees with the binary on
  cases with no dash arguments. This is a Python CLI limitation,
  not a dispatcher bug, and Phase C will ship the binary, so the
  limitation goes away with it.
- `write_file` to `/dev/stdout` or `/proc/self/fd/1` returns 1 but
  writes nothing visible. The run passthrough uses the
  strip-one-newline trick instead (see above).
- The duplicate `sort_pairs` / `pad_num` definitions across
  checkgen.nv and jsgen.nv (see above) block any program from
  importing both generators; the renamed copy is the fix.
- Memory: the self hosted pipeline retains about 200MB per file
  compiled in one process, and never gives it back. Measured with
  an RSS series on the scratch binary: one `check` of tests/easy.nv
  peaks near 227MB, one `check` of bootstrap/checkgen.nv (168KB
  source) peaks near 1.36GB, and `test` on five small files grows
  monotonically from 271MB to 1.30GB, about 200MB per file. The
  full suite in one process (`test tests`, 37 compiles) is killed
  by the OOM killer twice (exit 137) on this box, which allows
  about 6GB per cell. The Python toolchain runs the same suite
  fine. The mechanism is not yet identified (the per-compile state
  is rebuilt every time and the old state is overwritten in the
  store, so whether the C runtime never frees it or the allocator
  retains it needs a C level look in Phase C). The dispatcher
  itself is correct on every file: the suite was verified one
  process per file instead (test_cli_suite_singles.sh, 37 of 37
  matching Python), and small suites pass in one process
  (test-testdir, 3 files, and the 5 file series run).

Verification: `nova check` clean and `nova fmt --check` clean on
cli.nv, novac_main.nv, novac.nv, jsgen_cli.nv and jsdump_cli.nv.
The command matrix (`test_cli_matrix.sh`, resumable, scratch
output under `.tmp/climatrix`, fixtures in
`nova/bootstrap/climatrix/`) runs 63 cases twice, Python versus
the scratch binary, stdin closed, stdout, stderr and exit code
compared: 45 PASS, 17 XDIFF (all recorded differences, listed
below), 1 DIFF. The DIFF is `test tests`: the Python side prints
"37 passed, 0 failed", exit 0, while the binary side is OOM-killed
(exit 137, empty output, because stdout is block buffered when
redirected and the buffer is lost on SIGKILL). The full C suite
still passes under Python from inside nova/ (37 passed, 0 failed),
and the per-file singles run matches Python on all 37 files.
Doctor is ready on both sides (the Nova doctor prints its subset
rows and "status   ready", exit 0). The XDIFF cases, each a
recorded difference rather than a bug: version --json (Python
prints JSON, the dispatcher ignores --json); help, --help, -h and
no arguments (Python prints the full module docstring, the
dispatcher prints the subset help); check with no file (Python
prints usage, exit 2; the dispatcher prints the subset help, exit
2); check on a directory (Python adds ": Is a directory" after
"cannot read", the driver does not, a Phase A known gap); build
--lto (Python builds with LTO, the dispatcher refuses, exit 2);
js with no file and js --html with no file (Python prints usage or
cannot-find, the dispatcher prints the needs-file error, exit 1);
js --html on a good file (Python writes the page, the dispatcher
refuses, exit 2); test on a missing target (Python raises
FileNotFoundError with a traceback, exit 1; the dispatcher reports
it as a FAIL and prints "0 passed, 1 failed", exit 4); doctor
(subset rows in task order, the "nova" first row and the extra
node row, against Python's full rows in Python order); fmt on a
missing .nv file (Python traceback, exit 1; the dispatcher prints
a clean missing file error, exit 1); an unknown word (Python
rewrites it to `run` and reports cannot-find, exit 5; the
dispatcher prints the help, exit 2); the Python-only commands fix
and api (Python runs them, the dispatcher refuses, exit 2).
Everything else in the matrix matches byte for byte, including
check with one problem, two parse problems, two checker problems
(the tail note fix), the missing import absolute path, emit,
build, build -o, build --fast, run with arguments, run with a
failing program (exit code passthrough), run with an argument
equal to the program path (BUG 11), js, js --out, js on a missing
file, js --out with no path, the js gen error, the js missing
import, test on a single file, test on the three file test
directory (pass, run failure with last 8 lines, build failure),
test on an empty directory, and every fmt case.

Still missing: nothing after stage 4. The loop is closed below.

### Phase C: the memory fix and the self host loop (29 Nov 2026)

The version stays 0.38, `nova.py` was not changed, no existing
verified bootstrap file was changed, and the standalone binary was
not rebuilt. The only Nova edit is in `nova/bootstrap/cli.nv`:
the `test` command and the `doctor` command now do their
per-file and per-snippet work in a child novac process. The
`novac.nv` driver was not changed at all.

#### The memory diagnosis, measured

The C runtime never frees memory outside an arena: `nova_alloc`
only adds to `nova_bytes`, and nothing frees a block except
`arena_end()` or an error unwinding past an arena. The pipeline
leaks every intermediate string it makes, and the C generator is
the worst of it, because it builds the C text by repeated
concatenation of a growing string and keeps every intermediate.

Measured with `memory_used()` in a probe program
(`nova/mem_probe.nv`, deleted after use) that runs the pipeline
stage by stage on `tests/easy.nv` (756 bytes of source, 136,707
bytes of C) and on `bootstrap/checkgen.nv` (168,468 bytes of
source, 1,007,447 bytes of C):

    easy.nv:     base 871, after lex 262,403, after parse 840,253,
                 after splice 1,019,896, after gen 258,449,883
    easy again:  after a second compile 517,310,376,
                 after a third 776,033,766
    checkgen.nv: base 776,202,450, after lex 834,180,644,
                 after parse 952,356,209, after splice 1,286,129,672,
                 after gen 1,740,483,280

So one compile of the tiny easy.nv retains about 259MB, every
compile adds the same again, and the gen stage alone accounts for
about 257MB of it. The lex, parse and splice stages together
retain about 1MB on easy.nv and about 510MB on checkgen.nv.

RSS peaks on the scratch binary, measured with a sampler that
reads `/proc/<pid>/status` and `getrusage`, confirm the same
picture: one `check` of easy.nv peaks near 250MB, one `check`
of checkgen.nv peaks near 1.34GB, `doctor` peaked at 2.47GB
(about 12 small compiles in one process), and the full suite in
one process was killed by the OOM killer twice (exit 137) on
this 6GB box. The Python toolchain runs the same suite fine,
because it frees as it goes.

#### The fix chosen: subprocess per file, not an arena

Two fixes were considered. An arena around each compile would
free the AST and the C text between files, but the lifetime
puzzle is real and unsolved in the general case: the C text has
to be written to its file before `arena_end()`, the result
record has to be built afterwards from strings made before the
arena opened, and on failure the error text is arena allocated,
so it has to be written to a file inside the arena and read back
after, or the driver has to return the error file path instead
of the text. Worse, a failure that unwinds past the arena
through `attempt()` frees the arena already, so the driver
cannot tell after the fact whether the arena is still open, and
calling `arena_end()` on an abandoned arena panics. The splice
failure path goes through `attempt()` exactly that way, and its
diagnostics live in the gen state, which the unwind frees too.
An arena would also not lower the peak of any single compile,
only the accumulation between compiles.

The fix taken is a subprocess per file, which matches the
already verified singles approach (`test_cli_suite_singles.sh`,
37 of 37 one process per file). Each child exits and the
operating system reclaims everything; the parent keeps only the
small result strings. It adds no new failure mode beyond a
missing self path, and it has an in-process fallback for that
case. The cost is one process spawn per file, which the suite
already paid in the singles harness.

How the parent finds itself: `readlink /proc/self/exe` does
NOT work through `run_command`, because `run_command` runs the
command in a shell, so `self` is the readlink process itself
(it answers `/usr/bin/readlink`). `run_command` also spawns
two shells, so `$PPID` in the command is the outer shell (it
answers `/usr/bin/dash`). The parent therefore reads the
grandparent: `readlink
/proc/$(awk '/^PPid:/ {print $2}' /proc/$PPID/status)/exe`.
Proved with a probe: under the scratch binary it answers the
running binary's own path, and under `nova run` it answers the
temp binary running the program, which is a novac binary too.
Linux only for now; when the lookup fails the parent works in
process, as before. `cli_self_path()` holds the lookup, with a
comment saying why the obvious form is wrong.

What changed in `cli.nv`:

- `cli_self_path()` and `cli_child(self_path, cmd_args)`,
  which runs the child with stdin closed and gives back the
  `run_command` record.
- `cli_test_one(path)`: the old per-file work, build plus run,
  now as a recipe that gives back `{"ok", "lines"}` instead of
  printing. `cli_test_child(self_path, path)` runs the child as
  `test <file> --child`, strips the child's summary line
  (`N passed, M failed`) and the blank line before it, and
  gives back the same shape. The `--child` flag is internal:
  it tells the child to do its one file in process, so there
  is no recursion (a child that spawned a grandchild for the
  same file would never stop). When the self path is empty the
  parent uses `cli_test_one` directly.
- `cli_doc_check`, `cli_doc_emit` and `cli_doc_run`: the
  doctor's snippet compiles and runs go through child `check`,
  `emit` and `run` commands on snippet files written once into
  a fresh temp dir. Each gives back the same record shape the
  old in-process calls gave (`novac_compile_source` for check
  and emit, `novac_run_source` for run, including the `{"ok",
  "error"}` build failure shape `cli_doc_run` returns when the
  child's stderr starts with `nova: error: `), so the row
  logic in `cli_doctor` is unchanged. The old `cli_run_snippet`
  is gone. The `codegen` row still reports the same byte count
  (135,404): the emit child's output is the C text plus the one
  newline `print` adds, so one trailing newline is stripped.

Measured effect of the fix:

- `test tests` in one invocation: 37 passed, 0 failed, in 58
  seconds, largest child RSS 293MB (was OOM-killed, exit 137).
- `doctor` in one invocation: status ready, largest child RSS
  254MB (was 2.47GB peak in one process). The parent process
  itself stays near its baseline in both cases.
- A single compile is unchanged, as expected: `check` of
  checkgen.nv still peaks near 1.34GB in its one process, and
  is inside the box.

Verification after the fix: `nova check` clean and `nova fmt
--check` clean on `cli.nv`. The command matrix
(`test_cli_matrix.sh`, fresh log): 46 PASS, 1 DIFF, 16 XDIFF.
The `test tests` case flipped from DIFF to PASS, which is the
required flip. The 1 DIFF is now `doctor`, which is the recorded
subset-rows difference from Phase B (the Nova doctor prints its
subset rows in task order with the extra node row, Python prints
its full rows in Python order); the script marks doctor PASS, so
the recorded difference surfaces as DIFF instead of XDIFF. The
Nova doctor output itself is unchanged and correct. The singles
(`test_cli_suite_singles.sh`): 37 PASS, 0 DIFF.

#### Generation 1: built by the Python toolchain

From the project root, with `TMPDIR` set to the project `.tmp`:

    TMPDIR=$PWD/.tmp python3 nova/nova.py build nova/bootstrap/novac_main.nv -o novac

Output: `built novac`. The binary is 760,568 bytes, byte
identical (same sha256) to the scratch binary `.tmp/novac_test`
built the same way in Phase B. The Python build peaked at
233MB RSS. `./novac version` prints `Nova 0.38 (nova
toolchain)`. `./novac doctor` ends with `status   ready`,
largest child RSS 254MB.

#### Generation 2: built by generation 1

From the project root, with the same `TMPDIR`:

    TMPDIR=$PWD/.tmp ./novac build nova/bootstrap/novac_main.nv -o novac2

Output: `built novac2`. The build peaked at 1.68GB RSS in the
gen1 process (one compile of the whole driver, imports
included) and took 38 seconds. The binary is 760,568 bytes,
the same size as gen1, but NOT byte identical: 137,438 bytes
differ. That difference is fully explained, and it is the
known `\0` gap, not a port difference. The generated C from
gen1 differs from the Python generated C in exactly 3 lines,
12 bytes in total, all three the `\0` gap: the ESC `"0"`
value (`"\000"` from Python, `""` from the Nova pipeline) and
the two `"\0"` comparisons in `g_c_escape_body` and
`g_no_control`. Compiling those two C files with the identical
`cc -O2 -std=c99 -fwrapv` command gives two binaries whose
per-function sizes are identical except for one: `b_lex_nova`
is 0x3cbe bytes in the Python-C build and 0x3c9e in the
Nova-C build, 32 bytes smaller, because gcc generates
slightly different code for the dict built with the empty
string. The 30 functions after it therefore sit 0x20 bytes
earlier, and a same-offset byte comparison of the two binaries
looks unrelated across that range, which is all the 137,438
differing bytes are. The gen1 and gen2 binaries are
functionally identical: every check below was run under both.

#### The full suite and doctor under generation 2

From inside `nova/`, with `TMPDIR` set to the project `.tmp`:

    ./novac2 test tests

Result: 37 passed, 0 failed, in 63 seconds, largest child RSS
293MB. `./novac2 doctor` ends with `status   ready`, largest
child RSS 254MB.

#### The three compares under generation 2

Self-host variants of the compare scripts
(`test_checkgen_selfhost.sh`, `test_jsgen_selfhost.sh`,
`test_ktgen_selfhost.sh`) invoke the Nova side as `./novac2 run
bootstrap/checkdump.nv` (and the js/kt equivalents) instead of
`python3 nova/nova.py run ...`, keeping the Python dump side
unchanged. They are resumable like the other compares (one
PASS/DIFF line per file in `checkgen_selfhost_results.log`,
`jsgen_selfhost_results.log` and `ktgen_selfhost_results.log`,
logged files skipped) and use `.tmp` for scratch output, never
`/tmp`. The checkgen run was killed once by SIGTERM after about
17 minutes with 41 files logged, and resumed where it stopped,
as designed. Final counts under gen2:

- CHECKGEN_COMPARE pass=126 fail=13 over 139 files. The
  recorded count was 126 passed 9 failed over 135 files; the 4
  extra files are the ones added since that count (cli.nv,
  jsgen_cli.nv, jsdump_cli.nv, novac_main.nv), and all 13
  failures differ ONLY by the `\0` gap: the 9 recorded ones
  hold 1 `\000` each in the Python C except checkdump and
  checkgen which hold 3, and the 4 new ones hold 3 each
  (cli.nv, novac_main.nv) or 1 each (jsgen_cli.nv,
  jsdump_cli.nv). Proved by replacing the standalone `"\000"`
  literal with `""` in the Python C, which makes all 13
  byte-identical to the gen2 output. (A first attempt that
  stripped every `\000` substring also stripped the one inside
  the identical `"\\000"` emit line and falsely left 4 files
  differing; the standalone-literal replacement is the right
  proof.)
- JSGEN_COMPARE pass=102 fail=13 over 115 files. The recorded
  count was 102 passed 9 failed over 111 files; the same 4 new
  files are the extra 4, and all 13 failures differ ONLY by
  the `\0` gap: stripping `\u0000` from the Python JS makes
  all 13 byte-identical (3 occurrences each in checkdump,
  checkgen, cli.nv and novac_main.nv, 1 in each of the other 9).
- KTGEN_COMPARE pass=115 fail=1 over 116 files. The recorded
  count was 111 passed 1 failed over 112 files; the 4 new
  files all pass, and the 1 failure is lexer.nv, differing by
  exactly one `\u0000`, which stripped makes it byte-identical.

Zero real differences in any of the three compares under gen2.

#### Gen1 and gen2 agreement

Fifteen cases run under both `./novac` and `./novac2` from the
project root, stdout, stderr and exit code compared, with
separate scratch dirs for the cases that write files:
version, --version, help, no arguments, check on easy.nv,
check on cb28 (two checker problems), emit on easy.nv, run on
hello.nv, run on args.nv with arguments, run on fail.nv, js on
hello.nv with --out, test on a single file, test on the three
file test directory, doctor, fmt --check on a clean file. All
15 agree byte for byte, and the written files in the two
scratch dirs are identical. (A first attempt at this check
failed the run and doctor cases under both binaries alike,
because the harness set TMPDIR to a nonexistent `.tmp/.tmp`
path; with a correct absolute TMPDIR every case agrees.)

## What remains after stage 4

Superseded by stage 5 below; this section is the record of
what was open at the end of stage 4.

- The `\0` gap is still open, as it has been since stage 1:
  the C target cannot hold a NUL byte in a string value, so
  the Nova pipeline writes `""` where Python writes `"\000"`
  in the ESC table and in the two `\0` comparisons. It is the
  only known difference between the self-hosted compiler and
  the Python toolchain, and it shows up as 13 checkgen files,
  13 JS files and 1 Kotlin file differing only by it. Fixing
  it belongs to the C runtime (length delimited strings), not
  to the compiler.
- A single compile of a big file still peaks high: `check` of
  checkgen.nv peaks near 1.34GB and building gen2 peaked at
  1.68GB. The subprocess fix removes accumulation between
  files, not the peak of one compile. The gen stage's repeated
  concatenation of a growing C text is where most of that peak
  comes from; a future pass could build the C text in a list
  and join once, which would cut both the peak and the time.
- The child process lookup is Linux only (`/proc` plus awk).
  On another system `cli_self_path()` gives back empty text
  and `test` and `doctor` fall back to working in process,
  with the old memory growth.
- The CLI subset is unchanged from Phase B: `--lto`, `--pgo`,
  `js --html` and the Python-only commands are still refused
  or deferred, and the doctor still prints its subset rows.
- The `test tests` matrix case now passes, and the only
  matrix DIFF left is `doctor`, which is the recorded
  subset-rows difference surfacing as DIFF because the script
  marks it PASS instead of XDIFF.

## Stage 5: the full self-hosted CLI (29 Nov 2026)

Stage 5 wires the whole command surface into the self-hosted CLI:
Phase A ports the native android --ui path, Phase B ports the
remaining commands, the integration turn wires both into cli.nv
with real --json mode and merges the two matrices into one. The
version stays 0.38, nova.py was not changed, novac.nv and
novac_main.nv were not changed, the standalone binary was not
rebuilt, and the three notes files stage5-notes-phaseA.md,
stage5-notes-phaseB.md and stage5-notes-phaseC-design.md stay in
the project root as the working record. The two scratch mains
(novac_android_main.nv and novac_phaseb_main.nv) were deleted at
integration time, as both workers directed.

### Phase A: the native android --ui path

Scope decision, from the size of the Python implementation
(android_cmd plus 11 template constants): Phase A covers only
the native --ui path, MainActivity text only, generated through
the proven ktgen.nv port. The other 10 project text files stay
Python only, and binary asset copying is the hard blocker for
the full port: Nova has no binary file read or write, read_file
gives back text and the C target drops NUL bytes, so copying a
.jpg or .png through Nova would corrupt it. The --url WebView
form was deferred in this phase with the same deferred error
shape cli.nv uses for other Python only commands.

Entry recipe: `android_cmd(args: val) -> int` in
nova/bootstrap/android.nv, recipes only, imports ktgen.nv only,
takes the arguments after the word android, name first, exactly
as Python android_cmd takes argv[2:]. Argument parsing and
validation mirror Python exactly, in the same order, so a bad
name, package, option or folder errors the same way before
anything is written. It writes only MainActivity.kt, at the same
relative path Python uses, and prints an honest count of 1 file.

Proof, from the project root with TMPDIR set to the project
.tmp, scratch binary built once with the Python toolchain from
novac_android_main.nv (178,280 bytes, main deleted at
integration): MainActivity byte identical, `cmp` clean, on
three programs, a small ui program, examples/ccfweb_ui.nv with
--assets and --package dev.ccfoundation.web (4,214 bytes), and
examples/powerdown_ui.nv, which imports lib/powerdown.nv so the
splice runs (9,501 bytes). All three generated MainActivities
compile with kotlinc, JDK 17, platform android-36, exit 0 and
zero errors. A Kotlin runtime probe on the JVM prints the
expected values and KOTLIN_RUN_OK, exit 0. The error matrix
(.tmp/android_probe/matrix.sh, scratch, deleted after the run):
20 cases, 19 PASS, 0 DIFF, 1 XDIFF, the good --url case, the
recorded deferred difference (Python writes the 11 file WebView
project, exit 0, the Nova side refuses with exit 2 and writes
nothing). Final checks: `nova check` clean and `nova fmt
--check` clean on android.nv and novac_android_main.nv, full C
suite 37 passed 0 failed from inside nova/, doctor ready.

Bugs found and fixed: none in the port itself. The first matrix
run showed 19 DIFFs with Python exit 127, a harness bug (the
script quoted "$PY" so the whole string was one command name),
fixed in the harness. The url_good case first showed nv exit 1,
a harness ordering artifact (both sides shared one --out dir,
so Python wrote it first and the Nova side correctly refused
the nonempty folder); the case now uses a separate out dir per
side.

Known gaps, with byte level proof: the \0 gap, same as stages
1 to 4, through the android path (a ui program with
ui_text("a\0b") gives a Python MainActivity of 399 bytes
holding 1 \u0000 escape and a Nova MainActivity of 393 bytes
holding 0; stripping \u0000 from the Python output makes it
byte identical). Non-ASCII app names: Python accepts "café"
(Unicode isalpha) and writes the project, exit 0; the Nova
side refuses it, exit 1, because Nova is_alpha is ASCII only,
recorded not fixed, since a correct fix needs a Unicode aware
letter check in Nova. android_repr mirrors cli_repr (escapes
backslash and newline only), so a name holding a quote is
quoted slightly differently from Python repr, only reachable
in an error message. A --out path that exists as a plain file,
not a folder: Python raises a traceback from listdir, the Nova
side skips the nonempty check (is_dir is false) and fails
later at the write, untested edge, recorded. The success print
differs from Python by design: "wrote 1 file into {out}/"
plus the MainActivity only line, where Python prints "wrote 11
files into {out}/" plus the build_apk.sh line.

### Phase B: the remaining commands

Twelve new files, all check clean: gen_phaseb.py,
nova/bootstrap/phaseb_data.nv (generated data),
nova/bootstrap/phaseb_api.nv, nova/bootstrap/cmd_json.nv
(custom JSON writer matching Python json.dumps separators),
cmd_fix.nv, cmd_misc.nv, cmd_text.nv, cmd_libapi.nv,
cmd_proj.nv, cmd_explain.nv, cmd_pkg.nv, cmd_agent.nv, the
scratch main novac_phaseb_main.nv (deleted at integration),
test_cli_matrix_b.sh with log .tmp/climatrix_b_results.log.
Matrix: 156 cases, 140 PASS, 0 DIFF, 16 XDIFF, all documented
below. Fixtures live under nova/bootstrap/climatrix/.

Per-command status. Group 1, all ported with matrix proof:
fix, lib, api, prompt, agents, explain, new, project, doc,
debug, learn, practice, try. Group 2, packages: publish,
install, list, registry, untrust, verify (unsigned only) and
update (bonus, not in the task list) are ported; keys is
deferred, key creation needs Ed25519 public key derivation,
and Ed25519 needs arbitrary precision integers while Nova int
is int64; signed publish, signed install and signed verify are
deferred for the same reason. Unsigned publish and install are
ported in full, including folder, local registry, git URL and
remote registry install. Group 3: the agent protocol command
is ported; repl is deferred, it is interactive, its prompts
have no trailing newline which Nova print cannot produce, and
it recompiles the whole session per line. ci is ported (its
doctor section uses the subset doctor rows, so ci and ci
--matrix are XDIFF). bench is ported (only its shape and exit
code can be compared because the times vary, XDIFF). gdb and
lldb are ported (both are absent in this VM, so the missing
debugger path matches byte for byte; batch runs that set
breakpoints are a known gap because debug codegen has no
injection point). Android: the --url path is ported in full
(11 files, templates with __NAME__, __PACKAGE__, __PKG_PATH__,
__THEME__, __URL__ replaced in Python order); the --ui path
was refused with exit 2 on the assumption Phase A covers the
native path. html is ported as a normal build plus
g_html_escape applied to the captured stdout before wrapping
in the page; a printed link becomes escaped text instead of an
anchor, but the html-link case passed in this run.

JSON mode: --json across the subset and the new commands,
matching Python's envelope shape exactly. A custom writer,
phaseb_json, is used for --json and agent output, because Nova
json_text writes compact separators while Python json.dumps
writes ", " and ": ". json_pretty does match Python
json.dumps with indent 2, so it is used for rewriting
trusted_keys.json in untrust. Envelope: ok, cmd, then data
keys in insertion order. print-only commands write the
captured text exactly in plain mode and wrap it in the
envelope (ok, cmd, code, text, truncated) in JSON mode.
Matched shapes: check, emit (the code key holds the clipped C
text), build, run (panic scan for the "nova: runtime error: "
prefix, separate 20000 clipping of stdout and stderr), test,
fmt, fix, lib, api, doctor, html, try (re-dispatched as run
with a temp try.nv path, normalised in the matrix). Agent
replies are {"id", "cmd", ...body}; on error the body is ok
false, error, line, hint, diagnostics, plus note when set.

Deferred flags: --lto is ported on build and run (opt plus
" -flto"). --pgo is ported as a two stage build: compile with
-fprofile-generate, run the profiling binary by its absolute
path, rebuild with -fprofile-use and -fprofile-correction.
js --html is ported (page built exactly as Python js_cmd
builds it).

Bugs found in Python, not in the port. (1) build --pgo with a
bare relative out name crashes with an uncaught
FileNotFoundError traceback, because subprocess runs [out_path]
and a bare name is looked up on PATH instead of in the working
directory. Affects build-pgo, build-lto-pgo and run-pgo (all
XDIFF in Phase B). The port runs the profiling binary by its
absolute path and completes the build; build-pgo-slash (out
./pgo_out) passes, proving the PGO port works when Python does
not crash. (2) agent with an unknown command crashes with
TypeError: 'NoneType' object is not iterable at agent_answer
line 15444, exit 1, no JSON reply. The port returns the clean
error object (XDIFF agent-unknown). (3) explain on a program
calling del_key crashes with IndexError at nova.py line 11958,
because the del_key template has two braces and is formatted
with one argument. The port implements it sensibly with both
arguments (XDIFF explain-delkey).

Bugs found in the port and fixed. (1) path_abs panics on a
missing path. It broke new, project, publish-missing, install
and agent-build. Fixed with a lexical phaseb_abs that
normalises . and .. and never panics. (2)
phaseb_make_page searched for "{title}" inside a double quoted
string, which interpolates the variable instead of matching
literally. It broke html. Fixed with single quotes, plus
phaseb_unbrace to collapse {{ to { and }} to } in the template
parts only, never in the body. (3) make_dir is single level
only. It broke publish, install-folder and project (project
never created the top directory at all). Fixed with
phaseb_make_dirs, used in phaseb_copy_tree and
phaseb_cmd_project. (4) Agent emit, js and run read the clip
result key "cut", but phaseb_agent_clip returns "truncated".
The truncated flag was always false. Fixed at all three call
sites. (5) Agent diagnostics carried file "input.nv" for
inline source; Python gives null. Fixed with a file_out
parameter on phaseb_problem_item; the agent passes the request
file, or null when the source is inline. (6) doc --json error
carried file "--json"; Python gives null because CLI_FILE is
the first non dash argument. Fixed to pass the named argument
(empty means null). (7) The PGO second stage recompiled fresh
C from a new temp dir, so GCC reported coverage mismatch
("source locations have changed"). Fixed with
phaseb_build_c_path: both stages compile the same c_path. (8)
new wrote a shebang pointing at a nonexistent nova/nova.py
under the scratch working directory. Fixed with a walk up from
the binary location looking for nova/nova.py or nova.py. (9)
The matrix norm regex missed dashes in temp dir names
(nova_try_ followed by a UUID). Fixed the character class.
(10) The matrix agent-build case compared absolute paths
across different workdirs. Fixed with agent_norm_case, which
normalises the py and nv sides to SIDE.

The 16 Phase B expected differences: explain-delkey (Python
crash, bug 3 above), debug-trace (no trace output without
debug codegen), keys (Ed25519), agent-doctor (subset doctor
rows), agent-unknown (Python crash, bug 2 above),
agent-bad-json (Nova json_parse message differs from CPython),
repl (deferred), ci and ci-matrix (subset doctor rows), bench
(times vary), android-ui (Phase A covers the native path),
publish-signed and verify-signed (Ed25519), build-pgo,
build-lto-pgo and run-pgo (Python crash, bug 1 above). Note:
debug-bad and html-link were marked XDIFF in the Phase B
script but PASSED, so they are logged PASS. Final checks:
nova check clean on all 12 touched files, nova fmt --check
clean on all 12. Full C suite from inside nova/: 37 passed, 0
failed. Doctor: ready, all rows ok. Version stays 0.38.
nova.py untouched. cli.nv, novac.nv and test_cli_matrix.sh
untouched in Phase B. The signed package fixture for
verify-signed is built by the matrix script setup from a fixed
seed ("11" repeated 32 times) and lives under
.tmp/climatrix_b. The real home ~/.nova/registry/hello 0.1.0
and 0.1.1 files are dated 28 Nov and predate this work
(earlier session probes); the Phase B run wrote only to
scratch homes.

### Integration (29 Nov 2026)

What changed in cli.nv. It now imports android.nv and all
Phase B modules (cmd_json, cmd_fix, cmd_text, cmd_libapi,
cmd_proj, cmd_explain, cmd_pkg, cmd_agent, cmd_misc). There
are no duplicate recipe names across the imported files: the
ktgen helpers are k_ prefixed, the checkgen helpers are plain
sort_pairs and pad_num, the JS copy is the renamed jsgen_cli
variant, and every Phase B recipe is phaseb_ prefixed. The
help text lists every ported command and names only what is
still Python only. cli_is_python_only now lists only keys and
repl as command names; the flag level deferrals (signed
publish, install and verify when a key or a signature is
present, debug --trace, html link anchors, gdb/lldb batch
breakpoints) are refused or degraded inside their own
handlers, and a comment above the recipe says so.
cli_refuse_lto is gone: build and run delegate to
phaseb_build and phaseb_run, which carry --lto and --pgo, and
js delegates to phaseb_js, which carries --html. The old
cli_build, cli_run, cli_js, cli_js_compile, cli_js_default_out,
cli_load and cli_script_args are gone, replaced by the Phase B
implementations (phaseb_script_args is identical to the old
cli_script_args). The one edit to a Phase B file is
phaseb_help_text in cmd_misc.nv, updated to the same new help
rows so `nova build` with no file does not print the stale
subset help; no other Phase B module was touched.

Android reconciliation. cli_android routes to android_cmd
when --ui appears in the arguments and to phaseb_android
otherwise, so the --url form goes to the Phase B
implementation and the --ui form to Phase A, and the deferred
--url behaviour is gone: the integrated android command does
both forms. The two implementations agree on the error paths
(name, package, both flags, neither flag, bad url, unknown
option, nonempty out folder), so routing on the --ui flag
alone is enough. The custom android-ui matrix case checks the
reconciliation directly: both sides exit 0, both stderrs
match, and the MainActivity.kt files are byte identical; it
is logged XDIFF only for the file count and the success print
(Python writes 11 files, the integrated CLI writes 1).

JSON mode, real now. cli_main keeps the raw argument list
and computes has_json separately, because some Phase B
handlers take arguments raw (`nova new --json` treats --json
as the name, while `nova try --json` drops it from the line).
check and emit use phaseb_compile, which gives back the
problems list and the note, so the JSON error shape matches
Python compile_error (ok false, file, line, text, message,
hint, count and diagnostics and note when there is more than
one problem, cmd, stage compile, code), and the success
shapes match too (check: message "no errors"; emit: envelope
with file, bytes, lines, code holding the clipped C text,
truncated). A missing file in JSON mode gives the
top-level-handler shape (no stage key) with the message and
hint split out of the driver error text. test in JSON mode
runs one file per child process, the same subprocess per file
rule as plain test: the parent sends the hidden command
__test_one_json to a child, the child answers with one case
record (file, ok, stage, exit, output, and stderr on a run
failure, or diagnostics on a compile failure), and the parent
builds the envelope (target, passed, failed, cases, summary,
output as the clipped join of failing outputs, truncated,
code). The __phaseb_test_one hidden command is wired in too,
because phaseb_ci runs its tests through phaseb_test_run,
which spawns children with it. fmt in JSON mode returns rows
(file, clean, written, reason only on a --check bad indent)
from a new cli_fmt_row recipe and emits the Python envelope
(ok, check, files, count, changed, code); a bad indent
without --check, no targets, or a non .nv target give the
top-level-handler error shape with CLI_FILE as the file. The
doctor was refactored so the rows are collected into a report
string by cli_doctor_report and printed once by cli_doctor,
which keeps the plain output byte identical to generation 1
(verified by diff against ./novac doctor) and lets JSON mode
emit the Python envelope (code, status, checks from
phaseb_doctor_rows, version, report). version --json emits
the envelope with version, protocol 1 and toolchain "nova".
build, run, html and try JSON come from the Phase B handlers
unchanged. js has no JSON mode in Python either, so it stays
plain.

A fourth Python bug, found by the integration work. `nova
test <target> --json` crashes with KeyError('output') whenever
a case fails at compile time: run_tests joins c["output"]
for every failing case, but a compile failure case has no
"output" key, so the whole command dies with a traceback and
exit 1 instead of answering. The port returns a clean envelope
instead, with the compile case carrying diagnostics and no
output key. The matrix cases test-json-testdir and
test-json-badfile are XDIFF for exactly this difference.

The integrated matrix. test_cli_matrix.sh now runs one
script against one binary built from novac_main.nv: the stage
4 cases, the Phase B cases (156) with their harness helpers
(norm_case, home_case, agent_case, agent_norm_case,
copy_fixtures, pair_dirs, the multi-step cases), and 17 new
JSON cases plus the custom android-ui case. test_cli_matrix_b.sh
stays as the Phase B record. The log was reset for the fresh
run, because the resumable script skips logged cases and the
binary changed. Final counts: 232 distinct cases, 202 PASS, 0
DIFF, 30 XDIFF. The 30 expected differences: the 12 old subset
ones (help, help-long, help-short, no-args, check-dir,
check-no-file, js-no-file, js-html-only, test-missing, doctor,
fmt-missing-file, unknown-word); 14 from Phase B
(explain-delkey, debug-trace, build-pgo, build-lto-pgo, keys,
agent-doctor, agent-unknown, agent-bad-json, repl, ci,
ci-matrix, bench, publish-signed, verify-signed); and 4 new
ones (test-json-testdir and test-json-badfile for the Python
KeyError above, doctor-json for the subset doctor rows and
report, android-ui for the 1 file versus 11 files scope).
Flips from the earlier runs, all in the passing direction:
version-json, build-lto, js-html, debug-bad and html-link now
PASS, and run-pgo now PASS. The run-pgo flip needs a note: in
the Phase B run the Nova side failed that case with a GCC
coverage mismatch ("source locations have changed"), the same
c_path fix from Phase B bug 7 already in place; the old Phase
B binary passed the same case on a rerun, and the integrated
binary passed it 5 times in a row, so the Phase B failure
looks like a one-off flake rather than a systematic
difference, and the script keeps its want as XDIFF so a
future flake logs XDIFF, never DIFF.

Integration bugs found and fixed: none in the Phase A or
Phase B modules. No Phase A or Phase B case that passed
before broke in integration; the first full integrated run
went green at 202 PASS, 0 DIFF, 30 XDIFF. The only fixes
during integration were in the new wiring and in the merged
harness itself (a duplicated def line left by an edit, the
doctor refactor script matching the wrong indent, the merged
script keeping a climatrix_b base path and duplicate helper
definitions, and the android-ui case pointing at the wrong
out directory). The integrated scratch binary is 1,268,624
bytes, larger than the 760,568 byte generation 1 and 2
binaries because it now carries the whole command surface.

Verification after integration: `nova check` clean and `nova
fmt --check` clean on cli.nv and cmd_misc.nv, the only two
.nv files touched. Full C suite from inside nova/: 37 passed,
0 failed, under the Python toolchain and under the integrated
binary. Doctor on the integrated binary: status ready, exit 0,
output byte identical to generation 1. The integrated binary
was built with the Python toolchain (cc) from novac_main.nv
into .tmp/novac_test; generation 1 and generation 2 were not
rebuilt, so the shipped self-hosted compiler is still the
stage 4 one and does not yet carry the stage 5 commands.

### Phase C design

The design for closing the last gap is in
stage5-notes-phaseC-design.md in the project root; this is a
short pointer plus the decision, the order and the success
condition, and the notes file is the authority.

The gap: Python holds a real NUL byte in a Nova string value
and the C target cannot, because Nova strings in C are plain
C strings, so every length, copy, compare and search stops at
the first NUL byte. It is the only known difference between
the self-hosted compiler and the Python toolchain, and it
shows up as 13 checkgen files, 13 JS files and 1 Kotlin file
differing only by it (the ESC "0" value in lexer.nv and the
two "\0" comparisons in g_c_escape_body and g_no_control in
checkgen.nv). The chain is circular: the lexer itself must
create the NUL token value, so fixing only the codegen cannot
fix it; the runtime representation itself must change.

The storage decision: keep a Nova string as a `char *` in
generated C, keep CTYPE unchanged, and put the length in a
header immediately before the bytes, in the same style the
runtime already uses for arrays (nova_iarr and nova_sarr store
the array length in the int64 word before the returned
pointer). The header holds a size_t length and a uint32 magic
word, the pointer returned points at the first byte, the bytes
are always followed by one zero byte so the pointer is still a
valid C string for the common case, and allocation is the
header plus n bytes plus one terminator, with padding so the
byte pointer stays suitably aligned. A struct type was
considered and rejected: it would change CTYPE, every
function signature, every callback signature and every Gen
emission, tripling the port work across checkgen.nv, jsgen.nv
and ktgen.nv, while the header shape keeps every existing
signature unchanged and changes only the helpers and a few
Gen emissions (literal emission, text equality, len on text,
not on text, foreach over text, print). The cost is that the
compiler cannot catch a raw C string passed where a Nova
string is expected, and the magic word plus the invariant
(every Nova string value is header allocated, never a raw C
literal, never a raw pointer into a stack buffer, never a
pointer returned by a C library call, unless wrapped through
the constructor first) is the mitigation. At each boundary
the rule is one of two shapes: preserve, where the interface
takes an explicit length (fwrite, send, sqlite bind with a
length, a hash over a length), or truncate at the boundary,
where the interface takes only a NUL terminated pointer (a
file path, a regex pattern, a shell command, an OS argument),
recorded as a deliberate documented limit, not a silent bug.

Rollout order, from the design: step 0 baseline (suite 37
passed 0 failed, doctor ready, compares 126 passed 13 failed,
102 passed 13 failed, 115 passed 1 failed under generation 2);
step 1 PRELUDE core only (nova_str_len, nova_str_new,
nova_str_from_c, nova_str_dup, nova_cdup, nova_str_cstr,
nova_str_cmp, nova_str_eq, nova_str_find, nova_sb_put_n, fix
nova_sb_char), proved with a probe program through the Python
toolchain; step 2 PRELUDE string operations in groups (value
layer, text builtins, files and input, JSON, CSV, format,
describe, print and warn), suite green after each group; step
3 conditional blocks one at a time (STORE, RUN, UI, SOCKET,
SQLITE, REGEX, CRYPTO, AUTH, ENCRYPT, TLS); step 4 checker
and codegen in nova.py (c_escape to the constructor form,
Gen.binary text equality to nova_str_cmp, Gen.call len on str
to nova_str_len, Gen unary not on text to a nova_str_len test,
Gen foreach over str to nova_str_len, Gen.emit_print to the
length aware form), proved with `nova emit` on a program
holding "\0" and a hand review of every changed line in the
easy.nv C diff; step 5 regenerate c_data.nv with gen_cdata.py
and verify byte identity of all 12 blocks, never hand editing
it; step 6 bootstrap ports (j_json_str gets the explicit NUL
branch writing \u0000, g_c_escape gets the constructor form
with len(s)), proved by checkdump.nv on lexer.nv and
checkgen.nv going byte identical between the two pipelines;
step 7 rebuild generation 1; step 8 rebuild generation 2 and
run the 15 case agreement check under both; step 9 re-run the
three compares under generation 2 with fresh logs; step 10
full suite and doctor under generation 2, then the CLI matrix
and the per-file singles if the matrix shows any new
difference. The full suite must stay green after every step,
or the step stops.

Success condition, exact: CHECKGEN_COMPARE pass equals the
total file count and fail equals 0, with the 13 files that
failed before now passing and no file that passed before now
failing; JSGEN_COMPARE pass equals the total file count and
fail equals 0, with the 13 files that failed before now
passing; KTGEN_COMPARE pass equals the total file count and
fail equals 0, with lexer.nv now passing. If new files were
added since those counts were recorded, the success condition
is 0 failures over whatever total the scripts report at that
time, not a hard coded 139, 115 or 116. In addition, the full
C suite is 37 passed 0 failed under Python and under
generation 2, doctor is ready under both, and the generated C
for checkgen.nv holds "\000" in the 3 lines from section 1.2
of the design, in the new constructor form, with no other
difference between the Python and Nova C for that file.

## What remains after stage 5

- Phase C, the zero byte gap, as designed above: the only
  known difference between the self-hosted compiler and the
  Python toolchain, and the only thing left before the three
  compares go fully green.
- The deferred commands and flags: keys and the signed
  package flow (Ed25519 needs arbitrary precision integers,
  Nova int is int64), repl (interactive, prompts have no
  trailing newline), debug --trace and gdb/lldb batch
  breakpoints (no debug codegen injection point, gen_nova_c
  always sets html and debug False), html link anchors
  (gen_nova_c always sets html False). Agent doctor and ci
  doctor sections report the subset doctor rows until the
  full doctor is ported.
- A single compile of a big file still peaks high: `check`
  of checkgen.nv peaks near 1.34GB and building generation 2
  peaked at 1.68GB. The subprocess fix removes accumulation
  between files, not the peak of one compile.
- The child process lookup is Linux only (`/proc` plus awk).
  On another system `cli_self_path()` gives back empty text
  and `test` and `doctor` fall back to working in process,
  with the old memory growth.
- Generation 1 and generation 2 were not rebuilt in stage 5,
  so the shipped self-hosted compiler does not yet carry the
  stage 5 commands; rebuilding them is the next release step
  after Phase C, or sooner if the coordinator says so.
- The integrated matrix is green at 202 PASS, 0 DIFF, 30
  XDIFF, and the only matrix DIFF risk left is a flaky PGO
  run, which the script keeps as XDIFF.

## Stage 5 Phase C: the zero byte gap is closed (29 Nov 2026)

A Nova string is now a `char *` with a length header immediately before
the bytes: a `size_t` length and a `uint32_t` magic word `NOVS`, 16 bytes
in all, then the bytes, then one zero byte. Every string literal is
emitted as `nova_str_new("...", <utf8 byte length>)`. Length, truth,
equality, ordering, search, split, join, case, trim, pad, JSON, file
read and write, print and warn all go through length aware helpers.
The generated C for `checkgen.nv` holds `"\000"` in the 3 known lines in
the new constructor form, and checkdump proves the Nova pipeline C is
byte identical to the Python pipeline C for `lexer.nv` and `checkgen.nv`.
JavaScript and Kotlin targets do not change.

Decisions: header is length plus magic; `nova_dup` is the Nova copy
with `nova_cdup` for plain C; `emit_print` is a braced block with one
temp variable and `fwrite`; regex, SQLite, shell and OS paths truncate
silently at a NUL byte; an auth subject holding a NUL byte is escaped
as `%00`; `len` is the UTF-8 byte length, proved with `"café"`; the
NovaAttempt message buffer stays a plain 1024 byte buffer. Two
deliberate deviations from the Phase C design are recorded in
`stage5-notes-phaseC.md`: the length helpers fall back to `strlen` /
`strcmp` behaviour for plain C strings instead of panicking on a
missing magic word, because PRELUDE shares `char *` for Nova strings
and plain C strings; and `checkgen.nv` changed in eight Gen places, not
only `g_c_escape`, because the Nova port reproduced the old Python
behaviour in each of them. A link literal also needed the constructor
form, which the first full compare caught on `nova/examples/links.nv`.

Proof, all with fresh logs under generation 2: CHECKGEN_COMPARE 151
passed, 0 failed; JSGEN_COMPARE 127 passed, 0 failed; KTGEN_COMPARE
128 passed, 0 failed; JSGEN_CLI_COMPARE 127 passed, 0 failed. The 13
files that failed under generation 2 before this phase now pass. Full
suite 37 passed, 0 failed under Python and under generation 2; strict
suite (empty PATH, bundled TinyCC) 36 passed, 1 failed, only the known
stdlib2 regex failure; doctor ready under both; CLI matrix 202 PASS,
0 DIFF, 30 expected differences; the 15 case agreement check under
generation 1 and generation 2 agrees byte for byte. New NUL byte tests
live in `nova/tests/strings.nv`. Version stays 0.38.

Still open: `dist/nova` was NOT rebuilt in this phase and is stale, so
it needs a release rebuild; generation 1 and generation 2 were rebuilt
for verification (both 1,847,776 bytes). A single step `nova build` of
generation 2 is killed by the Linux out of memory killer on this
machine, so generation 2 was built by emitting the C first and then
compiling it with cc using the same flags `build()` uses. The strict
suite under generation 2 with an empty PATH was out of memory killed
the same way; the 36 of 37 figure is the Python toolchain run.

## Stage 6: keys and signed packages (29 Nov 2026)

Phase A is scope and design only, written down here. No implementation
in this phase. The version stays 0.38, nova.py is not changed, dist/nova
is not rebuilt, and no existing verified bootstrap file is changed.
Phase B is the implementation, Phase C is the cross verification; both
are planned below. Phase B builtins are done, see the Phase B record
at the end of this section; the cmd_pkg.nv CLI port from B4 was kept
in Phase C by the parent brief for this run, so it is not done.

The starting point: the unsigned package commands are ported in
nova/bootstrap/cmd_pkg.nv (414 lines), and five refusal points are the
whole signed surface still missing. phaseb_cmd_keys (line 128) refuses
with "not in the self-hosted CLI yet". phaseb_cmd_publish refuses when
a signing key is present (line 148) and when the package carries a
signature.json (line 150). phaseb_install_from_json refuses signed
packages (line 207). phaseb_cmd_verify refuses signed packages
(line 367). Everything else in the package flow (publish unsigned,
install unsigned, list, registry, untrust, update, the remote registry
fetch, the git clone install path) is already ported and stays as it
is. cli.nv lists "keys" in cli_is_python_only and its help text says
keys and signed packages stay in the Python toolchain; both change in
Phase B, leaving repl as the only refused command name there.

The Python implementation being ported is in nova.py lines 13252 to
13620 (Ed25519 and the signing flow) and lines 13804 onward
(publish_cmd and install_cmd). Constants: ED_Q = 2^255 - 19,
ED_L = 2^252 + 27742317777372353535851937790883648493,
ED_D = -121665 * inv(121666) mod q, ED_I = 2^((q-1)/4) mod q. The
curve is -x^2 + y^2 = 1 + d x^2 y^2, so a = -1, and the addition law
reads y3 = (y1 y2 + x1 x2) / (1 - d x1 x2 y1 y2): the plus sign is the
a = -1 form, a minus takes the result off the curve. ed_H is SHA-512.
The author key is a 32 byte seed as hex plus a newline in
~/.nova/keys/author.key, chmod 0600 on creation. The fingerprint is
the first 12 hex chars of sha256 of the public key bytes. The manifest
is sha256 of every file sorted, skipping signature.json at any depth
and the nova_packages, __pycache__ and .git dirs at every depth.
sign_package adds name and version to the manifest, signs the
canonical JSON (sort_keys, separators comma colon) of the manifest,
and writes signature.json {manifest, public_key hex, signature hex}.
verify_package returns "unsigned" with a warning when there is no
signature.json, else checks the manifest files match, the name
matches, and ed_checkvalid, then trust on first use through
~/.nova/trusted_keys.json. keys_cmd creates or shows the key and
prints only the fingerprint and public key, never the seed.
verify_cmd checks without installing. untrust_cmd forgets a trusted
key. publish_cmd signs, copies the folder into
~/.nova/registry/<name>/<version>, and drops a stale signature.json
from the published copy when the fingerprint is None. install_cmd
verifies before it copies anything. test_signing.py at the project
root runs the whole flow, 27 checks, including the RFC 8032 test
vector and a check against Node's built-in Ed25519, both directions.

### Decision 1: big integers, option (c), builtins backed by C, JS and Kotlin helpers

Three approaches were weighed. The decision is (c): Ed25519 as
builtins backed by runtime helpers, the house pattern of AGENTS.md
rules 25 to 28 (sha256, hmac, chacha, csrf all live as C helpers in
nova.py, emitted only when used, with matching JavaScript and Kotlin
runtimes). The reasons, and why the other two lose:

(a) Pure Nova limb arithmetic on int64, in .nv files. Possible in
principle: 26 bit limbs fit int64 (a 26 bit times 26 bit product is
52 bits), and the Poly1305 code in ENCRYPT_CODE already uses 26 bit
limbs in C, so the shape is proven. Rejected, for three measured
reasons. First, the JavaScript target: Nova ints are JS doubles
there, exact only up to 2^53, and a schoolbook column sums ten
products each near 2^52, reaching near 2^55, where only even values
are representable, so odd intermediate sums round; the code would
have to carry after every single multiply-add, or drop to 13 bit
limbs at four times the multiply count, a constraint the C and
Kotlin targets do not have, so one Nova source would carry
target-specific arithmetic pain in plain sight. Second, speed,
measured by probe (below): 2,000 schoolbook 10 by 10 limb
multiplies, 200,000 multiply-adds with list indexing, took 0.033
seconds through the Python toolchain, about 6 million limb
operations a second in C. A faithful port of the Python ed_add
does two modular inversions per add, each inversion by Fermat is
about 380 field multiplications, so one scalar multiplication is
on the order of 300,000 field multiplications, roughly 60 million
limb operations, roughly ten seconds in C per scalar
multiplication, with signing and verification each needing one or
two of them, and far slower in JavaScript. A fast pure Nova port
would need extended coordinates (one inversion at the end instead
of two per add), which is no longer a faithful port of the Python
reference but a fresh implementation, with fresh bug risk. Third,
size and risk: thousands of lines of fresh limb code in Nova, plus
SHA-512 in pure Nova on top (see Decision 2), every fix re-proved
in three targets. Rejected.

(b) A bignum type in the language itself. Rejected for stage 6.
It is the biggest blast radius of the three: the checker (infer,
value types, a new CTYPE), the C, JavaScript and Kotlin codegens,
the builtin and API tables, literal syntax, and the question of
what operations the type supports, and it still needs SHA-512 and
the field code itself on top. A general bignum type is a real
feature users could want, but it is a language change for one
signing feature, and it would need its own design. Not ruled out
forever, but not the vehicle for signing.

(c) Chosen. New builtins, one thin Nova-level surface, with the
arithmetic where it is native in each target. C uses 26 bit limbs
in uint64_t, TinyCC safe, no __int128, the Poly1305 precedent.
JavaScript uses BigInt, native and exact (Node 10.4 and up, all
modern browsers; proved present in this VM, Node v24.22.1, where
BigInt, crypto SHA-512 and crypto Ed25519 all work). Kotlin uses
java.math.BigInteger. All three share the same hex text interface
and the same test vectors, so one proof covers every target. The
C code lives in a new ED25519_CODE constant in nova.py, emitted
only when a new _uses_ed25519() scan finds one of the new builtins
in the program, exactly like CRYPTO_CODE, AUTH_CODE and
ENCRYPT_CODE. The JavaScript runtime gains the same functions in
plain JavaScript with BigInt, the Kotlin runtime the same in
BigInteger, and the BUILTIN_JS and BUILTIN_KT maps in
nova_js_gen.py and nova_kt_gen.py gain the entries, never only in
nova.py, or the next sync wipes them out (rule 25). The C helper
must compile under TinyCC, because the strict suite builds with
the bundled TinyCC, so no __int128 and no C11-only features.
Point equality at the end of verification uses a diff accumulator
over the coordinates, the password_check shape, never an early
exit on the first differing byte.

### Decision 2: SHA-512, a new public builtin plus an internal helper

There is no sha512 builtin in Nova today, only sha256, in all
three targets. Python ed_H uses hashlib.sha512. The decision is
to add a public builtin `sha512(s) -> str`, 128 hex characters,
and to have the Ed25519 helpers call the SHA-512 code directly
inside their own runtime, not through the Nova-level builtin.
The Nova side of signing never hashes anything itself: it passes
the plain message text to ed25519_sign, and the helper does the
two SHA-512 passes the algorithm needs (one over the seed for the
clamp and the nonce, one over R plus public key plus message).
sha512 is public anyway, for three reasons: it is the missing
primitive users will ask for once signing exists; the Phase B
proof checks intermediate hashes against Python hashlib.sha512;
and it matches the sha256 precedent of exposing the digest.
Implementation per target: C gets a new FIPS 180-4 SHA-512
(uint64_t state, 80 rounds), written next to the existing SHA-256
code and added to CRYPTO_CODE, with _uses_crypto extended to
include sha512, so a program that calls sha512 alone gets the
code; ED25519_CODE calls nova_sha512 from CRYPTO_CODE, and
_uses_ed25519() also triggers CRYPTO_CODE emission, the same
dependency shape as AUTH_CODE calling the HMAC helper from
CRYPTO_CODE. JavaScript gets a BigInt-based SHA-512 (the simpler
exact route; the hi/lo 32 bit pair shape is the fallback if
BigInt proves awkward in the browser path, and the choice must be
proved against vectors either way, not assumed). Kotlin uses
MessageDigest.getInstance("SHA-512"). The signed message is the
canonical manifest JSON text, ASCII, so UTF-8 handling is pinned
by the sha512 proof on a non-ASCII message (for example "café")
as well as on empty and long messages.

### Decision 3: the new builtin surface, exact names

All crypto values cross the Nova boundary as hex text, never as
raw bytes, so no binary data crosses into Nova strings and the
length-delimited string header from stage 5 Phase C is not
involved. Helpers accept upper or lower case hex (Python
bytes.fromhex accepts both) and emit lower case only. A malformed
input gives back "" for a text result and false for verify, never
a panic, so the Nova CLI layer can map "" to the exact Python
error sentence. The surface:

- `sha512(s: str) -> str`, the SHA-512 digest as 128 hex chars.
- `sha256_file(path: str) -> str`, the SHA-256 digest of a file's
  raw bytes as 64 hex chars, "" when the file cannot be read. This
  exists because the manifest hashes raw file bytes and Nova
  read_file gives back text; for .nv and .toml text files the two
  agree, but for a binary file in a package they may not, and the
  manifest must match Python byte for byte. It hashes in the
  runtime, in C, JavaScript and Kotlin, so no binary content ever
  passes through a Nova string.
- `ed25519_new_seed() -> str`, 64 hex chars of fresh operating
  system entropy, "" when operating system entropy is
  unavailable. Never the seeded generator. See Decision 4.
- `ed25519_publickey(seed_hex: str) -> str`, the 32 byte public
  key as 64 hex chars, "" when the seed is not 64 hex chars.
- `ed25519_sign(seed_hex: str, message: str) -> str`, the 64 byte
  signature as 128 hex chars, "" on a bad seed. Signing is
  deterministic: the same seed and message always give the same
  signature, which is what makes the byte equality proof possible.
- `ed25519_verify(public_hex: str, message: str, signature_hex: str) -> bool`,
  false on any malformed input (wrong lengths, non-hex, S at or
  above L, a non-curve point) and on a bad signature, true only
  when the equation holds.
- `ed25519_fingerprint(public_hex: str) -> str`, the first 12 hex
  chars of sha256 of the public key bytes, "" on a bad input. This
  narrow helper exists because Nova has no hex-to-bytes builtin
  and sha256 takes text; the fingerprint must hash the raw bytes,
  not the hex text. A general hex decode builtin was considered
  and rejected as a wider surface for one use.

Each new builtin needs the full registry, or the checker refuses
it: the BUILTINS list, the API table entry (security group, like
sha256), the infer() return type table (rule 24), the VAL_ARGS
arg counts, the Gen call case in nova.py, and the ports in
checkgen.nv (g_call cases), jsgen.nv and jsgen_cli.nv (the
BUILTIN_JS map) and ktgen.nv (the BUILTIN_KT map). tables.nv is
regenerated with gen_tables.py and c_data.nv with gen_cdata.py,
never hand edited. `nova api` must list the new names. The
expected C helper shape is extended coordinates for the scalar
multiplication (one inversion at the end), not the Python
reference double-and-add with an inversion per add; Phase B must
measure sign and verify time on a real package and record it,
with the target well under a second per operation (Python does
about a tenth of a second per check).

### Decision 4: entropy, a new builtin, not run_command

Nova's random generator starts from a fixed seed (stage 4 probe
3: the first uuid() in a fresh process is the same value every
run, and the driver seeds from the wall clock before calling it).
Key generation must use real entropy, never that generator.
Two routes were weighed. Reading /dev/urandom through
run_command was probed and works on this machine:
run_command("od -An -tx1 -N 32 /dev/urandom") gives code 0 and
two calls give different bytes. Rejected anyway: it shells out
to od, needs its hex output parsed (leading spaces, newlines),
depends on /bin/sh and od being present, leaves the seed in
shell captured output handling, and has no clean failure signal
when /dev/urandom is missing. Chosen: ed25519_new_seed(),
backed by operating system entropy in each runtime. C reads
/dev/urandom with the same fopen and fread shape as
nova_random_bytes, but strict: a short read or a missing file
gives back "" instead of falling back to the seeded generator,
so the new builtin must not share nova_random_bytes as written,
it needs a strict variant. JavaScript uses
crypto.getRandomValues when present, else "" (no Math.random,
no seeded fallback). Kotlin uses java.security.SecureRandom.
The existing chacha_key and password_hash fallback to the seeded
generator stays as it is for those builtins; changing it is out
of scope for stage 6, but the new builtin must not inherit it.
Proof: two `nova keys` runs in a row give different fingerprints
and different public keys; the same generation is never
reproducible across runs; the seed is never printed, logged or
written to any file except author.key, proved by grepping the
proof output and the test logs for the seed hex before calling
the stage done; a run with HOME pointed at a scratch dir proves
the file holds 64 hex chars plus a newline and mode 0600. The
no-fallback path itself is proved by code review of the strict
helper plus a manual run; hiding /dev/urandom is not
automatable in the suite, and that limit is recorded, not
hidden. On a system with no /dev/urandom (Windows has none) the
C helper gives back "" and the CLI refuses with a clear error;
it never silently falls back. The driver seeding the random
generator from the wall clock for uuid() (stage 4) is exactly
the generator that must never feed keys, and this design says
so plainly.

### Decision 5: the `keys` command, exactly as Python has it

phaseb_cmd_keys in cmd_pkg.nv is replaced with a real port of
keys_cmd in nova.py, and "keys" comes out of cli_is_python_only
in cli.nv and out of the help text line that says keys stay in
the Python toolchain. Extra arguments are ignored, as Python
ignores them (keys_cmd takes args and never reads them). When
~/.nova/keys/author.key exists: load it (read the file, strip
whitespace), derive the public key with ed25519_publickey, and
when that gives back "" the key is damaged, so refuse with
"the author key is damaged" and the fix line "delete
~/.nova/keys/author.key and run `nova keys`", exit 1, matching
load_author_key in Python. When it loads, print "author key
{fp}" and "public key: {pk}", where fp is
ed25519_fingerprint(pk). When no key exists: call
ed25519_new_seed(), refuse with a clear error when it gives back
"" (operating system entropy unavailable, exit 2 with a fix line
pointing at the Python toolchain only if that is the honest
answer for the machine, else a plain error), make the keys dir
with phaseb_make_dirs, write the seed hex plus a newline with
write_file, then set mode 0600. There is no chmod builtin in
Nova, so the mode is set with run_command("chmod 600 " +
phaseb_shell_quote(path)), the same shape cmd_text.nv already
uses for chmod 755, and the mode is verified from the shell
harness with ls, not from Nova. Only chmod on creation, never
"fix" the mode of an existing key file, matching Python, which
only chmods on creation. Then derive the public key and print
"made an author key {fp}", "public key: {pk}", and "keep
~/.nova/keys/author.key private; it signs your packages". The
seed is never printed, never put in an error message, and never
passed to any logging call. In JSON mode, Python main does not
wrap keys in print_only, so success output stays plain text even
with --json, while errors go through the standard NovaError
path; the existing phaseb_cli_error json_mode plumbing already
matches that error shape, and the Phase B matrix must confirm it
per command rather than assume it.

### Decision 6: signed publish, install and verify, exact scope

New Nova recipes in cmd_pkg.nv, all mirroring the Python
functions by name: phaseb_package_manifest(dir),
phaseb_manifest_json, phaseb_sign_package, phaseb_verify_package,
phaseb_existing_signature_fp. The manifest walk is recursive,
relative paths joined with "/", sorted, skipping any file named
signature.json at any depth and pruning the nova_packages,
__pycache__ and .git dirs at every depth, with sha256_file per
file. The canonical JSON writer is a new phaseb_json_canonical
in cmd_json.nv: keys sorted recursively, separators comma and
colon with no spaces, matching Python json.dumps with sort_keys
and separators (",", ":"). phaseb_json cannot do this job: it
writes ", " and ": " and follows insertion order. The manifest
record holds "files" (relative path to hex digest), "name" and
"version"; name and version are added to the manifest before
signing, exactly as Python does.

Publish, replacing the refusals at lines 148 and 150, in
Python publish_cmd order: abspath, is a folder, read the
manifest, refuse when the destination already exists, then
sign. With a key present: sign_package writes signature.json
into the source folder (this mutates the user's package folder,
the same as Python, so a later publish without a key can keep
it), then copy the tree, then print "published {name} {version}
to the local registry, signed with key {fp}". With no key:
existing_signature_fp checks the signature already in the
folder (manifest name matches, files match, signature verifies
over the canonical JSON); when it holds, keep it and print the
signed line with its fingerprint (Python prints "signed with
key" for a kept signature too, proved by test_signing.py);
when it does not hold, copy the tree and remove a stale
signature.json from the destination copy, then print
"published {name} {version} to the local registry (unsigned;
run `nova keys` to make a signing key)". The copy skips
nova_packages, __pycache__ and .git, as phaseb_copy_tree
already does.

Install, replacing the refusal at line 207: verify before
copying anything, on every entry path. phaseb_install_from_json
is the funnel for the folder path, the local registry path and
the remote git path, so one verify call inside it covers all
three, matching Python, which verifies on each of its paths
before copying. phaseb_verify_package(src, name, record=True):
no signature.json gives the warning line "warning: {name} has
no signature; installing unsigned" and installs unsigned;
a signed package whose files do not match the manifest refuses
with "{name} fails its signature check: the files do not match
the manifest" and the fix "the package was changed after it was
signed; do not install it", exit 1; a manifest naming another
package refuses with "... the manifest names another package",
same fix; a bad signature refuses with "... the signature is
not valid", same fix; a changed author key refuses with "...
the author key changed" and the fix "the package may be
impersonated; run `nova untrust {name}` only when you are sure
the author changed keys, then install again", exit 1. On first
install of a signed package it prints "first install of {name}:
trusting author key {fp}" and writes ~/.nova/trusted_keys.json
before the copy; a second install with the same key prints no
trust line. After a successful verify, copy the tree, record the
dependency in the project's nova.toml, and print "installed
{name} {version}", or "installed {name} {version} from a remote
registry" on the remote path. trusted_keys.json is written with
json_pretty, and the keys must be inserted sorted on write,
because Python save_trusted_keys writes sort_keys=True with
indent 2; the matrix compares stdout, stderr and exit code, not
the file bytes, but cross-toolchain compatibility wants the same
file shape, so Phase B sorts on write rather than leaving it.

Verify, replacing the refusal at line 367:
phaseb_verify_package(src, name, record=False). Unsigned prints
both the warning line and "{name} has no signature", exit 0, as
the current port already does. Signed and checking out prints
"{name} is signed with key {fp} and checks out", exit 0. When
the key is not trusted yet it prints "key {fp} is not trusted
yet; installing will trust it" and writes nothing, the
record=False path; the wording says "installing" even though
verify does not install, and the port mirrors Python exactly
instead of rewording it. A changed key refuses with the same
author-key-changed error as install. The target resolution
(folder path versus latest registry version) stays as the
current port has it.

Untrust, list, registry and update are unchanged. update
re-installs through install, so signed dependencies flow
through the new verify automatically. The help text in cli.nv
drops keys and signed packages from the Python-only line, and
the command rows for publish and verify drop "(unsigned)".
AGENTS.md rule 28 is updated in Phase B to say the self-hosted
CLI signs too, and phaseb_data.nv is regenerated with
gen_phaseb.py after that edit, never hand edited. JSON mode for
publish, install and verify follows Decision 5: Python main does
not wrap these commands in print_only, so success output stays
plain text even with --json, and errors go through the standard
NovaError path.

### Phase B proof plan (implementation order)

B0. Builtins first, in nova.py, patch style like
patch_run_command.py: BUILTINS, API, infer, VAL_ARGS, the Gen
call cases, _uses_ed25519, ED25519_CODE plus the SHA-512 addition
to CRYPTO_CODE, the BUILTIN_JS and BUILTIN_KT maps, the JS
runtime (BigInt) and the Kotlin runtime (BigInteger and
MessageDigest), the sync scripts run, `nova api` lists the new
names, `nova check` clean on every touched file. Nothing in
cmd_pkg.nv changes until the builtins prove out on their own.

B1. RFC 8032 vectors first, as Nova tests in a new
nova/tests/signing.nv: the TEST 1 vector (seed
9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60,
public key
d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a,
empty message signature
e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e065224901555fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b,
verify true, tampered message false). The base point times the
group order is the identity check from test_signing.py stays
Python-only: no scalarmult builtin is exposed, so the Nova
tests do not carry it. test_signing.py keeps running unchanged
against nova.py (it imports nova.ed_* directly) and must stay
green at 27 checks.

B2. Byte equality with Python for the same key and message:
a probe script takes a fixed seed (the "11" repeated 32 times
seed the Phase B matrix fixture already uses, plus the RFC
seed) and a set of messages (empty, short, 1KB, a canonical
manifest JSON sample, a non-ASCII message), and compares
ed25519_publickey, ed25519_sign and ed25519_verify output
between `python3 nova/nova.py run` and the self-hosted binary
in C, then the same through `nova js` output run under node,
and through the Kotlin runtime on the JVM where possible, the
same pattern as the stage 4 Kotlin runtime probe. sha512 byte
equality on the same messages, and sha256_file equality on a
text fixture and a binary fixture (a small .png), complete
this step. Two seeds generated fresh must differ, and the
proof output is grepped for the seed hex.

B3. nova/tests/ cases: the signing.nv checks from B1 plus
wrong-length seed gives "", bad hex gives "", a forged
signature verifies false, two fresh seeds differ (public keys
differ), the fingerprint of the RFC key equals Python
key_fingerprint, sha512 of "abc" equals the known digest
ddaf35a193617abacc417349ae20413112e6fa4e89a97ea20a9eeee64b55d39a2192992a274fc1a836ba3c23a3feebbd454d4423643ce80e2a9ac94fa54ca49f. The full
suite must stay green with the new file added, and doctor
ready. Tests run with stdin closed; no test prints a seed.

B4. The cmd_pkg.nv port (manifest, canonical JSON, sign,
verify, trust, keys with the chmod 0600 step), then the CLI
matrix extension, in scratch HOMEs so the real ~/.nova is
untouched, the same discipline as Phase B: keys-new,
keys-show, keys-damaged, publish-signed, publish-nokey-keeps-
signature, publish-nokey-stale-drops, install-signed-first-
trust, install-signed-second, install-tampered,
install-forged, install-changed-key, install-after-untrust,
verify-signed, verify-unsigned, verify-not-trusted-yet. The
old publish-signed and verify-signed XDIFF cases flip to PASS.

B5. The strict suite (empty PATH, bundled TinyCC) must pass
with the new C code in it, and the new builtins must be
exercised under TinyCC, not only under cc.

### Phase C proof plan (cross verification)

C1. Both directions between the self-hosted CLI and Python,
over the same fixture package in scratch HOMEs: sign with
Python, verify and install with the self-hosted binary; sign
with the self-hosted binary, verify and install with Python.
A package signed by one side must install under the other
with the same trust behaviour, including first-install trust
and changed-key refusal.

C2. Node cross check both directions, extending the pattern
already in test_signing.py Part B: signatures made by the
self-hosted binary verify under Node's built-in Ed25519, and
signatures made by Node verify under the self-hosted binary.

C3. Matrix extension: the Phase B matrix cases plus the
cross-direction cases from C1 and C2. The keys,
publish-signed and verify-signed entries come off the
expected-differences list when they pass. Final counts are
recorded fresh from the run; no total is hard coded here.

C4. Regeneration and the full loop: tables.nv and c_data.nv
regenerated from nova.py, the three compares under generation
2 at 0 failures (checkgen, jsgen, ktgen, plus the jsgen_cli
compare), the full suite and doctor under Python and under
generation 2, the CLI matrix green, and generation 1 and
generation 2 rebuilt, or explicitly deferred by the
coordinator with the reason recorded (stage 5 left them
unrebuilt, so this needs a decision, not silence).

### Traps and blockers for Phase B

- No chmod builtin exists in Nova. The 0600 step uses
  run_command("chmod 600 " + phaseb_shell_quote(path)), the
  cmd_text.nv precedent, verified from the shell harness.
- phaseb_json cannot write canonical JSON (it uses ", " and
  ": " and insertion order). A canonical writer is a required
  Phase B item, not a detail to discover mid-matrix.
- read_file gives text, so the manifest must hash with
  sha256_file, never with sha256 over read_file output, or a
  binary file in a package breaks the signature against
  Python.
- trusted_keys.json key order on write must be sorted, to
  match Python save_trusted_keys.
- The new Gen call cases must be ported to checkgen.nv,
  jsgen.nv, jsgen_cli.nv and ktgen.nv, and tables.nv and
  c_data.nv regenerated, or the three compares go red.
- The CLI matrix cases for keys, publish and install must run
  with HOME pointed at a scratch dir per side, or they write
  into the real ~/.nova.
- Never print, log or write the seed anywhere except
  author.key. Grep the proof output for the seed hex before
  calling the stage done.
- Signing is deterministic; only key generation is random.
  That is what makes the byte equality proof possible, and it
  is also why the entropy decision matters this much: a
  predictable seed gives a predictable signature, and a leaked
  seed signs anything.
- Performance: the C helper must use extended coordinates
  (one inversion at the end), not the Python reference
  double-and-add with an inversion per add. Measure sign and
  verify time on a real package in Phase B and record it.
- Windows has no /dev/urandom. The C helper fails cleanly
  there ("") and the CLI refuses; never silently fall back.
- The child process lookup stays Linux only, as in stage 4
  Phase C; nothing in stage 6 changes that.
- Open version question for the coordinator: run_command
  bumped the version to 0.38 when it landed as a user-visible
  builtin, while stage 6 is instructed to stay at 0.38. The
  new builtins are user-visible, so the version call needs an
  explicit answer before Phase B, not a quiet drift.

### Phase B record (implementation, 29 Nov 2026)

Builtins landed, the CLI port did not. The seven builtins are live
in all three targets: sha512, sha256_file, ed25519_new_seed,
ed25519_publickey, ed25519_sign, ed25519_verify,
ed25519_fingerprint. Total surface is now 297 builtins plus 118 in
lib/, 415 in all. The version stays 0.38, dist/nova was not rebuilt.

What changed. patch_stage6.py at the project root did every
nova.py edit by anchored patch (BUILTINS, API, VAL_ARGS,
VAL_SHAPE, infer() bool and str groups, the Gen call cases,
_uses_crypto gains sha512, new _uses_ed25519(), SHA-512 plus
streaming SHA-256 appended to CRYPTO_CODE, new ED25519_CODE,
/*__ED25519__*/ in PRELUDE, emit wiring, CRYPTO emission
condition gains _uses_ed25519, "290 builtins" to "297 builtins").
sha512_c.c (SHA-512 streaming, streaming SHA-256 reusing
nova_sha256_block, sha512 and sha256_file wrappers) and
ed25519_c.c (518 lines, 10 limbs of 26 bits in uint64_t, no
__int128, extended coordinates, one inversion at the end) are
the C sources the patch pulls in. js_ed25519.js and
kt_ed25519.kt are the JavaScript (BigInt) and Kotlin
(BigInteger) fragments, landed in nova/js-runtime.js and
nova/kotlin-runtime.kt through the sync scripts, with the
BUILTIN_JS and BUILTIN_KT maps in nova_js_gen.py and
nova_kt_gen.py. checkgen.nv gained the infer cases, the
g_call cases, the CRYPTO condition and the ED25519 prelude
block; jsgen.nv, jsgen_cli.nv and ktgen.nv needed no hand
patch, they read builtin_js_table() and builtin_kt_table()
from the regenerated js_tables.nv and kt_tables.nv.
tables.nv, c_data.nv (13th block c_ed25519), js_tables.nv,
kt_tables.nv, js_data.nv, kt_data.nv and phaseb_api.nv /
phaseb_data.nv were all regenerated. New files:
nova/bootstrap/ed25519.nv (thin wrappers: new keypair, sign a
message, verify a message, fingerprint) and
nova/tests/signing.nv (RFC 8032 TEST 1 and TEST 2 byte for
byte, key generation, signing, verification, bad signature,
tampered message, wrong public key, wrong-length seed, bad hex,
fingerprint, sha512 vectors, sha256_file on a fixture and on a
missing file). A test that needs a real key generates it with
ed25519_new_seed at test time; no real private key is written
in any test file, log, or this record.

Two patch bugs, found and fixed in this run. First, the
CRYPTO_CODE anchor: the constants run CRYPTO_CODE,
ENCRYPT_CODE, AUTH_CODE in that order, so anchoring on the
AUTH_CODE boundary put the SHA-512 block at the end of
ENCRYPT_CODE instead of CRYPTO_CODE. The import check caught
it (CRYPTO_CODE had no nova_sha512_hex); the block was moved
to the true end of CRYPTO_CODE, anchored on its last line
(return diff == 0;), and ENCRYPT_CODE was verified byte
identical to the pre-patch backup. patch_stage6.py was fixed
to match. Second, the README count: "290 builtins" occurs
twice there, not three times; the third is "(290, plus 118".
Both fixes are in the patch script, so a re-run is clean.

Two prototype bugs, found and fixed before the patch. The
exponent byte arrays for q-2 and (q+3)/8 had 31 entries, not
32 (the last byte zero); fixed by building them with
memset(0xff) plus explicit first and last bytes. mod_l_mul
only scanned bits 252..0, but the clamped scalar is 254 bits,
above L; fixed by reducing both inputs mod L first via
mod_l_from_bytes.

One bug found in this run, pre-existing, out of scope, NOT
fixed here. Comparing an int to a string with == segfaults
the generated C: print(1 == "x") exits 245 under the Python
toolchain and 139 (segfault) under the rebuilt generation 2
binary. The pre-stage-6 backup nova.py does the same (exit
245), so stage 6 did not introduce it; no equality codegen
was touched in this phase. It surfaced only because a timing
baseline probe compared an int to a string. Equality between
same-type values is unaffected. Fixing it belongs to a later
phase, not this one.

Proof, in order. RFC 8032 TEST 1 and TEST 2 pass byte for
byte through Nova in C, JavaScript and Kotlin: public key,
signature, verify true. TEST 3's message bytes af 82 are not
valid UTF-8 text, so no Nova string holds them; TEST 3 is
proven at the runtime level only (C and JavaScript raw-bytes
paths, Kotlin prototype), and the Kotlin check of the shipped
runtime signs the 4-byte UTF-8 form of those two characters
against Python. Python cross-check: 4 fresh seeds times 6
messages (empty, "r", "hello nova", 1000 a's, "café", the fox
sentence) times public key plus signature, plus 4 sha512
values and sha256_file on a text and a binary fixture, 54
lines in all, 0 mismatches in C and 0 in JavaScript; the
shipped Kotlin runtime compiled verbatim against the Android
SDK android.jar stubs and run on the JVM gave 62 cases, 0
fails, covering the same cross-check plus the RFC vectors,
bad inputs, fingerprint, seed difference and tamper rejection.
The integrated Kotlin target is Android-first (the generated
program is a MainActivity and the runtime imports android.*
classes), so the JVM run compiles the runtime against the
stub android.jar and calls Nova.ed25519* directly; no Android
framework runs. Entropy: two keypairs in one run differ, the
public keys differ across runs, the seeds differ across runs,
and the seed hex occurs 0 times in the stdout and stderr of
both runs; the scratch key file landed at mode 0600 and was
deleted after. The run_command chmod probe: good path code 0
and mode 600, wrong path code 1 with chmod's "No such file or
directory" and no panic. Timings through the rebuilt
generation 2 binary (cc -O2, best of 3, loop overhead 0.005
seconds for 1000 iterations): 1000 signs 1.848 seconds, so
about 1.85 ms a sign; 1000 signs plus 1000 verifies 4.238
seconds, so about 2.4 ms a verify. The prototype measured
about 1.68 ms a sign and 2.09 ms a verify under cc, and about
4.77 ms a sign and 6.08 ms a verify under the bundled TinyCC.

Verification, all under the rebuilt generation 2 unless
noted. Full suite 38 passed, 0 failed under Python and under
generation 2 (37 plus the new signing.nv). Strict suite
(empty PATH, bundled TinyCC) under Python: 37 passed, 1
failed, only the known tests/stdlib2.nv regex failure, which
fails because a program using regex needs a full C compiler;
signing.nv passes under TinyCC, so the new C code builds
there. The strict run under generation 2 was not attempted;
it was out of memory killed on this machine in stage 5.
Compares from fresh logs, hoisted drivers recompiled with
the rebuilt generation 2 (equivalence to the official
`novac2 run` path proved byte identical on tests/easy.nv):
CHECKGEN_COMPARE 153 passed, 0 failed; JSGEN_COMPARE 129
passed, 0 failed; KTGEN_COMPARE 130 passed, 0 failed;
JSGEN_CLI_COMPARE 129 passed, 0 failed. CLI matrix from a
fresh log: 202 PASS, 0 DIFF, 30 expected differences,
exactly the stage 5 baseline. test_signing.py still green at
27 passed, 0 failed. `nova check` clean on every touched
and regenerated .nv file under Python and under generation 2;
`nova fmt --check` clean on the four hand-written files.
Doctor ready under Python and under generation 2.

Rebuilds. Generation 1: TMPDIR=$PWD/.tmp python3
nova/nova.py build nova/bootstrap/novac_main.nv -o novac,
1,929,728 bytes (was 1,847,776). Generation 2: split emit
plus cc, because only about 800 MB was free and the stage 5
single-step build peaked at 1.68 GB; the single step was not
retried this run. Emit 2,710,867 bytes of C, then cc -O2
-std=c99 -fwrapv with the flags build() uses, 1,929,736
bytes. Both print Nova 0.38 and doctor ready. The 8 byte
size difference between the two binaries is link ordering,
not a code difference. The old generation 2 binary was built
from pre-stage-6 nova.py and did not know the new builtins,
which is why the rebuild was required before the compares.

Scope note, read before Phase C. The cmd_pkg.nv port (B4:
manifest, canonical JSON, sign, verify, trust, keys with the
chmod 0600 step) and the matrix extension were NOT done in
this run. The parent brief for this phase keeps the CLI port
in Phase C, so cli.nv still lists "keys" in
cli_is_python_only, the help text still says keys stay in the
Python toolchain, cmd_pkg.nv is untouched, and the
publish-signed and verify-signed matrix cases stay on the
expected-differences list. Phase C still has to do: the
cmd_pkg.nv port, the C1 cross-direction proof, the C2 Node
cross check, and the C3 matrix extension. The version
question from the traps list is still open with the
coordinator: the new builtins are user-visible and the
version stayed at 0.38 for this phase.

### Phase C record (the CLI port and cross verification, 29 Nov 2026)

The cmd_pkg.nv port is done. `nova keys` creates or shows the
author key (seed from ed25519_new_seed, file at mode 0600 through
run_command chmod, three printed lines on creation, fingerprint
and public key on show, damaged key refused with the exact Python
sentence). Signed publish signs when a key exists, keeps a valid
existing signature when no key exists, and drops a stale one from
the published copy. Signed install and verify check the signature
before copying anything on all three install entry paths (folder,
registry name, git address all funnel through
phaseb_install_from_json), with trust on first use, the exact
Python refusal sentences for a tampered file, a forged signature,
a changed key and a manifest naming another package, and the
unsigned warning preserved. The manifest walks recursively with
sha256_file per file, skipping signature.json and the
nova_packages, __pycache__ and .git dirs at every depth. The
signed payload uses a new phaseb_json_canonical in cmd_json.nv
(sort_keys, separators comma colon), because phaseb_json writes
spaced separators in insertion order. trusted_keys.json is
written with json_pretty from a dict built in sorted key order,
matching Python save_trusted_keys byte for byte, and
phaseb_cmd_untrust now writes through the same sorted helper.
signature.json is written with json_pretty from dicts built in
sorted key order (manifest, public_key, signature; files, name,
version; files sorted), matching Python json.dump indent 2
sort_keys byte for byte. cli.nv lists only "repl" in
cli_is_python_only, the help text in cli.nv and cmd_misc.nv drops
keys and signed packages from the Python-only line and drops
"(unsigned)" from the publish and verify rows, and AGENTS.md rule
28 now says the self-hosted CLI signs too. The version stays
0.38, dist/nova was not rebuilt.

Files changed: nova/bootstrap/cmd_pkg.nv (helpers
phaseb_manifest_collect, phaseb_package_manifest,
phaseb_files_equal, phaseb_sig_parse_try,
phaseb_load_author_key, phaseb_existing_signature_fp,
phaseb_save_trusted_keys, phaseb_sign_package,
phaseb_verify_package; the keys, publish, install and verify
commands; untrust writes through the sorted helper;
phaseb_verify_unsigned removed), nova/bootstrap/cmd_json.nv
(phaseb_json_canonical), nova/bootstrap/cli.nv (python-only list
and help text), nova/bootstrap/cmd_misc.nv (help text),
nova/AGENTS.md (rule 28), test_cli_matrix.sh (17 signing cases,
see below), two new fixtures
nova/bootstrap/climatrix/author.key (the public "11" test seed,
already in the matrix script) and author_bad.key ("abcd").

Proof, in order. C1 cross verification both ways on the same
binary package (binpkg 0.2.0: main.nv, lib/helper.nv, a 1024 byte
PNG and a 777 byte blob with zero and non-UTF-8 bytes): Python
signs, the self-hosted CLI installs (first-install trust) and
verifies; the self-hosted CLI signs the same folder with the same
seed and the signature.json is byte identical to Python's;
Python installs (first-install trust) and verifies the
self-hosted signed copy; install and verify outputs agree across
directions; a flipped byte in the binary blob is refused
identically by both; trusted_keys.json is byte identical both
ways. C2 Node cross check with Node v24.22.1: Node verifies the
self-hosted signature over the canonical payload, and Node's own
signature of the same payload is byte identical to Nova's; a
package signed by Node with a fresh key verifies and installs
under the self-hosted CLI (not-trusted line, then first-install
trust). C3 matrix from a fresh log: 219 PASS, 0 DIFF, 27 XDIFF.
The 27 are exactly the stage 5 baseline of 30 minus keys,
publish-signed and verify-signed, which flipped to PASS; the 15
new signing cases all pass (keys-new, keys-show, keys-damaged,
publish-nokey-keeps-signature, publish-nokey-stale-drops,
publish-damaged-key, install-signed-folder,
install-signed-registry, install-signed-second, install-tampered,
install-forged, install-changed-key, install-unsigned,
verify-signed-trusted, untrust-reinstall). keys-new normalises
the random fingerprint and public key before comparing, checks
the key file is mode 0600 with 64 hex chars plus a newline, and
greps the outputs for the seed to prove it was never printed.

Verification, all fresh under the rebuilt generation 2 unless
noted. Full suite 38 passed, 0 failed under Python and under
generation 2 (per file, one process each, outputs agreeing).
Strict suite (empty PATH, bundled TinyCC) under Python: 37
passed, 1 failed, only the known stdlib2 regex failure. The
strict run under generation 2 was not attempted; it was out of
memory killed on this machine in stage 5. Compares from fresh
logs, hoisted drivers recompiled with the rebuilt generation 2
(equivalence to the official per-file path proved on
tests/easy.nv and lexer.nv): CHECKGEN_COMPARE 153 passed, 0
failed; JSGEN_COMPARE 129 passed, 0 failed; KTGEN_COMPARE 130
passed, 0 failed; JSGEN_CLI_COMPARE 129 passed, 0 failed.
test_signing.py still green at 27 passed, 0 failed. `nova
check` and `nova fmt --check` clean on every touched .nv file
under Python and under generation 2. Doctor ready under Python
and under generation 2. The rebuilt generation 1 and generation
2 binaries themselves agree with Python on keys, publish,
verify and install with the fixed seed, outputs and dirs.
Rebuilds: generation 1 is 1,964,456 bytes (was 1,929,728),
generation 2 is 1,964,464 bytes (was 1,929,736), both Nova 0.38,
built by split emit plus cc because the single-step build is
out of memory killed on this machine; the 8 byte difference
between the two is link ordering, as in Phase B.

Bugs found in this run. One harness bug, fixed: the keys-new
norm sed used BRE interval syntax `\{64\}` while verdict runs
sed -E, where the interval is `{64}`, so the fingerprint and
public key were never normalised and the case logged DIFF; the
norm now uses ERE syntax and the case passes. No bug was found
in the signing code itself: every refusal and every byte
compared matched Python on the first full pass.

Deliberate departures from Python, all where Python raises an
unhandled exception that Nova cannot reproduce byte for byte.
A key file holding non-hex text: Python tracebacks with
ValueError from bytes.fromhex; Nova refuses with "the author
key is damaged" and the exact fix line. A signature.json that
is not valid JSON, or that lacks the manifest: Python tracebacks
with JSONDecodeError or KeyError; Nova refuses with "the
signature is not valid" and the Python fix line. A chmod 600
that fails on key creation: Python raises OSError from os.chmod;
Nova refuses with a clear error naming the key file. The
entropy-unavailable refusal has no Python equivalent (os.urandom
does not fail on Linux); Nova refuses with exit 2 and a fix line
pointing at the Python toolchain. Two gaps stay open. The
canonical writer shares the phaseb_json escaping gap: non-ASCII
bytes in a file name or a package name are written raw where
Python json.dumps writes \uXXXX, so a package with a non-ASCII
name or path would sign differently across toolchains; ASCII
packages, which the matrix and the proofs cover, are byte
identical. The embedded AGENTS_MD constant in nova.py still
carries the older rule 28 text ("in pure Python") and
phaseb_data.nv still embeds it, because nova.py was not changed
in this phase; only the nova/AGENTS.md file was updated, the
same split Phase B left for the builtin list, and a nova.py edit
plus a gen_phaseb.py regen is needed to close it. The int to
string == segfault from the Phase B record was not encountered
in this phase and was not touched.

## Stage 7: the LLVM backend (29 Nov 2026)

Phase A is scope and design only, written down here. No implementation
in this phase. The version stays 0.38, `nova.py` was not changed,
`dist/nova` was not rebuilt, nothing was pushed to GitHub, and no
existing verified bootstrap file was changed. The full working record
is `stage7-notes-phaseA.md` in the project root; this section is the
design, and the notes file is the authority on the probe outputs.
Phase B is the implementation, Phase C is the verification; both are
planned below.

The starting point: Nova generates C and builds it with
`cc`/`gcc`/`clang`/TinyCC. No clang or LLVM tool was installed in
this VM. The only LLVM mention in the project is `SPEC.md` line 1418
("GDB/LLVM-backed breakpoints", meaning LLDB). `nova.py` itself
contains zero occurrences of the word "llvm". Shubham chose "Build
Nova on LLVM". Working copy measured this run: `nova.py` is 15,997
lines, `Gen` is 2,862 lines, `Gen.call` carries 247 builtin name
cases over 1,518 lines, `PRELUDE` is about 4,069 lines. Baseline
from inside `nova/`: the full suite is 38 passed, 0 failed.

### The LLVM route that worked

No fallback was needed. `apt` worked on the first try:

    sudo apt-get update -qq
    sudo DEBIAN_FRONTEND=noninteractive apt-get install -y clang llvm

`sudo` works passwordless in this VM. `apt-get update` warned once
(`noble-security/InRelease` fetch failed through the proxy,
`198.19.0.1:3128`), then used the cached indexes; the install
exited 0. Installed: `clang-18 1:18.1.3-1ubuntu1`, `llvm-18
1:18.1.3-1ubuntu1`, `llvm-18-dev`, `llvm-18-runtime`,
`llvm-18-linker-tools`, `libclang-cpp18`, `libclang-rt-18-dev`.
Host is Ubuntu 24.04.5 LTS (noble), x86_64. Verified:

    $ clang --version
    Ubuntu clang version 18.1.3 (1ubuntu1), Target: x86_64-pc-linux-gnu
    $ llvm-config --version
    18.1.3
    $ llc / llvm-as / lli / opt / llvm-link --version
    Ubuntu LLVM version 18.1.3, Optimized build, Default target:
    x86_64-pc-linux-gnu, Host CPU: znver4

All in `/usr/bin`. `llvmlite` is NOT installed
(`ModuleNotFoundError`); it was not needed and not installed.

Proof the toolchain works, not just that the packages installed
(probes ran in `~/workspace/nova-project/.tmp/llvm-probe2`, removed
after the run):

1. C to IR to native: `hello.c` through `clang -S -emit-llvm`,
   `llc`, `clang`, prints "hello from llvm".
2. Hand-written IR text through `llvm-as` and `lli`: a 10-line `.ll`
   file prints "hello from lli". The first draft had a wrong array
   size (`[17 x i8]` for a 16 byte constant); `llvm-as` rejected it
   with "constant expression type mismatch", which is the strict
   validation the design relies on. Fixed to `[16 x i8]`, it passed.
3. Hand-written IR text to native: `llc` with default flags then
   `clang` to link FAILED (finding 2 below); `llc
   -relocation-model=pic` then `clang` links and runs.
4. Generated Nova C to IR and back: `nova emit` on a fib program
   (141,171 bytes of C) through `clang -emit-llvm -c
   -D_XOPEN_SOURCE=700`, then `lli` prints 55, exit 0; `opt -O2`,
   `llc -O2 -relocation-model=pic`, `clang` link, run prints 55.
   The whole generated C, PRELUDE included, compiles to LLVM IR
   cleanly and runs under `lli`.
5. The full runtime to IR: a kitchen-sink program using `sha256`,
   `chacha_key`, `csrf_token`, `store`/`recall`, `run_command`,
   `ed25519_new_seed`/`ed25519_publickey`/`ed25519_fingerprint`,
   `re_match` and `json_text` passes `nova check`, emits 206,587
   bytes of C (every conditional block on), and `clang -emit-llvm -c
   -D_XOPEN_SOURCE=700` turns it into a 49,816 byte `.bc` with 89
   defined symbols. No conditional block fails the IR compile.

### Finding 1: `NOVA_CC=clang` is broken today, for every program

`clang -O2 -std=c99 -fwrapv` (the exact flags `build()` uses) fails
on the generated C:

    fib.c:3019:10: error: call to undeclared function 'realpath';
    ISO C99 and later do not support implicit function declarations

`NOVA_CC=clang python3 nova.py run fib.nv` and the same on
`hello.nv` both fail with that error. The mechanism, proved with a
minimal probe: `PRELUDE` defines `_POSIX_C_SOURCE 200809L`, which
suppresses glibc's `_DEFAULT_SOURCE`, which hides `realpath` (guarded
by `__USE_MISC` / `__USE_XOPEN_EXTENDED` in glibc's `stdlib.h`). GCC
13 accepts the call with a warning; Clang 18 makes it an error by
default, under every `-std` tried (`c99`, `gnu99`, `c11`, `gnu11`,
`c17`, `gnu17` all fail, GCC `c99`/`gnu99` both pass). `clang -O2
-std=c99 -fwrapv -D_XOPEN_SOURCE=700 fib.c` builds and runs, prints
55. This is a pre-existing bug in the Python toolchain's clang path,
not something Stage 7 introduces: `build()` picks `cc` first, so
nobody hits it until they force `NOVA_CC=clang`. Phase B must pass
`-D_XOPEN_SOURCE=700` when it compiles the runtime bitcode with
clang. Whether to fix `PRELUDE` itself is a separate decision (it
would change the C build for everyone and needs a full suite
re-run), so the flag stays in the LLVM path only for now.

### Finding 2: `llc` output is non-PIE by default and will not link

`llc hello2.ll -o hello2.s` then `clang hello2.s -o hello2_native`
fails:

    /usr/bin/ld: relocation R_X86_64_32 against `.rodata.str1.1' can
    not be used when making a PIE object; recompile with -fPIE

Ubuntu's `clang` links PIE by default. `llc -relocation-model=pic`
fixes it. Phase B must pass `-relocation-model=pic` to every `llc`
call; the default `llc` flags are not usable on this system.

### Finding 3: clang drops unused static helpers, and that decides the link design

`fib.bc` (from the 141,171 byte generated C) holds only 7 function
definitions: exactly the transitive closure reachable from `main`.
The rest of PRELUDE is `static` and unreferenced by this program, so
clang does not emit it. That is fine when one clang invocation
compiles the whole program, and it is the trap for the split design:
a runtime compiled alone has no `main` to reach its helpers from.

Proved with a runtime/user split. `runtime.c` is `fib.c` cut just
before `int main(` (140,916 bytes, PRELUDE plus the TLS stub, no
`main`). `clang -emit-llvm -c -D_XOPEN_SOURCE=700 runtime.c -o
runtime.bc` gives a 5,924 byte module with 5 defined symbols; it
does NOT contain `nova_str_new` or `nova_print_nova`. A hand-written
`user.ll` that declares those two helpers external, defines `main`,
calls `nova_str_new("hello llvm", 10)` then `nova_print_nova`, goes
through `llvm-as` and `llvm-link runtime.bc user.bc` cleanly
(`llvm-link` does not error on undefined symbols; it just merges),
then fails at the real link:

    JIT session error: Symbols not found: [ nova_str_new, nova_print_nova ]
    /usr/bin/ld: undefined reference to `nova_str_new'
    /usr/bin/ld: undefined reference to `nova_print_nova'

The fix, also proved: strip `static` at column 0 from the runtime
copy only (`sed 's/^static //'`; function-local statics are
indented, so they are untouched, and there are 0 column-0 `static`
lines left after). Recompiled, `nova_str_new` and `nova_print_nova`
are `T` (global) symbols in the bitcode, `llvm-link` plus `llc
-relocation-model=pic` plus `clang` link gives a binary that prints
"hello llvm" (no trailing newline, which is what `nova_print_nova`
does), exit 0, and `lli` on the linked bitcode prints the same. That
is the whole link design in miniature, and it works.

### Decision: (a) emit LLVM IR text, runtime as clang-built bitcode

Chosen: (a) emit LLVM IR text directly from the Nova AST, analogous
to how the toolchain already emits C text, with the existing C
runtime helpers compiled to LLVM bitcode via clang and linked in, so
strings, records, lists, JSON and the rest keep working without
rewriting the runtime in IR.

Reasons, with evidence:

- The runtime already compiles to IR. The whole generated C, PRELUDE
  plus every conditional block, goes through `clang -emit-llvm` and
  runs under `lli`. No runtime rewrite is needed; the one mechanical
  transform (strip column-0 `static`) is proved to close the link.
- No new Python dependency, so Nova stays independent. The house
  rule is one standalone binary that needs nothing else; `llvmlite`
  would add a large binary wheel, a pip install step, and a
  dependency the self-hosted Nova compiler could never use, because
  there is no Python there. IR text is just text: the self-hosted
  compiler can later emit it the same way checkgen.nv emits C text
  today, which is the whole point of stages 3 to 5.
- The semantics already live in the runtime helpers. Division by
  zero, bounds checks, string length, JSON, attempt/defer, the
  `int64` callback convention: all of it is C code that clang turns
  into IR unchanged. The IR generator only has to call the helpers,
  exactly as the C generator does, so the two backends cannot drift
  apart on behaviour. A hand-written IR runtime would be a second
  implementation of 4,000 lines to keep in sync.
- The failure mode is loud. `llvm-as` rejects malformed IR with a
  line and a reason (proved by the `[17 x i8]` typo above), so a
  GenLLVM bug surfaces as a build error, never as a silently wrong
  binary. The C backend's known int-to-string `==` segfault (stage 6
  record, still open) is the contrast: under LLVM the same checker
  gap would produce IR that fails verification instead of a segfault,
  because the types would not line up.

Rejected: (b) `llvmlite`. It is not installed, the apt route worked
so no fallback was needed, and it loses on the two points above: a
new binary dependency in `nova.py`, and no path to the self-hosted
compiler. It also buys nothing the text route lacks: `llvm-as`
validates the IR, `opt` optimises it, `llc` lowers it. If Phase B
finds a concrete case where IR text cannot express something (none
is known today), this decision is revisited with that case named,
not on preference.

### Architecture (what Phase B builds)

#### The generator: GenLLVM

A new `GenLLVM` class in `nova.py`, next to `GenJS` (line 6813),
`GenKt` (line 7240) and `Gen` (line 7614), following the same house
pattern as the other two: the working copy lives at the project root
as `nova_llvm_gen.py`, and a `sync_llvm_gen.py` copies the class into
`nova.py` between markers, the way `sync_js_runtime.py` copies
`GenJS` between `class GenJS:` and `class Gen:` (and
`sync_kt_runtime.py` stops at `class Gen:` so the two syncs do not
wipe each other out; the LLVM sync must respect the same
boundaries). A patch script in the `patch_stage6.py` style is the
alternative if the sync proves awkward; Phase B picks one and
records it.

`GenLLVM` reuses the checker. The pipeline is `lex`, `parse`,
`splice_imports`, then the `Gen.__init__` machinery (`collect_defs`,
`infer`, `prepass`, the function table, the 5-round emit loop with
lambda discovery) with a different emitter behind it. The checker
problems must be identical to the C pipeline's: same messages, same
lines, same `fix:` hints, because `nova check` stays the C pipeline
and `nova llvm` must never disagree with it about whether a program
is valid. Phase B decides the exact sharing (subclass `Gen` and
override the emit methods, or a sibling class that imports the check
pieces); the requirement is the identical diagnostics, proved by
running the `bootstrap/checkbad/` files and the 10 parser bad files
through both.

A new `compile_to_llvm(src, base_dir=".", src_name="main.nv")`
mirrors `compile_to_c` (line 10476): same front end,
`GenLLVM(...).gen()` returns the `.ll` text. `compile_to_c` itself
is untouched.

#### The runtime bitcode

For each program, Phase B builds the runtime from the SAME text the
C generator would emit for that program: `PRELUDE` with the 11
placeholder slots filled by the same `_uses_*` scans (`_uses_http`
picks `TLS_CODE` or `TLS_STUB`; `_uses_db`, `_uses_sock`,
`_uses_ui`, `_uses_regex`, `_uses_crypto`/`_uses_auth`/`_uses_encrypt`/`_uses_ed25519`,
`_uses_store`, `_uses_run`, `_uses_ed25519` fill the rest; lines
8181-8204). That keeps the "no helper a plain program does not use"
rule (AGENTS.md rule 20) true for the LLVM backend too, and it keeps
the two backends in lockstep.

Steps, in order:

1. Write `runtime.c`: the PRELUDE-plus-blocks text, cut before the
   `main` the C generator would append (the runtime has no `main`;
   `main` comes from the user IR).
2. Strip column-0 `static` from that copy (`sed 's/^static //'`,
   proved above). Indented function-local statics survive. Phase B
   must audit every conditional block for column-0 `static` lines
   that are NOT function or global definitions, and for
   function-local statics that happen to sit at column 0 (none are
   known; the audit is a Phase B checklist item, not an assumption).
   The TLS stub functions are already non-static, which is why they
   survived in `fib.bc`.
3. `clang -emit-llvm -c -D_XOPEN_SOURCE=700 -O2 runtime.c -o
   runtime.bc` (finding 1: the flag is mandatory under clang 18).
   `-O0` for a debug build, mirroring `build()`. `NOVA_THREAD` stays
   `__thread`: LLVM has thread-local storage, so the TinyCC
   `-DNOVA_THREAD=` workaround does not apply here.
4. Cache it. The bitcode depends only on which conditional blocks are
   in use, so cache under `~/.nova/llvm/` (or the project `.tmp` for
   the self-hosted path) keyed by the block set; a plain hello must
   not recompile 140KB of runtime every run. Phase B measures the
   uncached cost first and records it; if it is small the cache can
   wait, but the keying must be designed in from the start.
5. If `clang` is not on the machine, `nova build --llvm` refuses
   with a clear sentence (same shape as the TinyCC regex refusal),
   exit 1. The C backend stays the default, so a machine without
   LLVM loses nothing.

#### The link pipeline

    nova source ──compile_to_llvm──> user.ll ──llvm-as──> user.bc
    runtime.c ──clang -emit-llvm──> runtime.bc
    llvm-link user.bc runtime.bc ──> combined.bc
    opt -O2 combined.bc ──> combined.opt.bc        (or -O0 for debug)
    llc -O2 -relocation-model=pic ──> combined.s   (finding 2: pic is mandatory)
    cc combined.s -o prog -lm -lpthread [same extras as build()]

The link extras mirror `build()` exactly: `-lssl -lcrypto` when
`nova_tls_wrap` is in the program, the sqlite3 library search (the
`/usr/lib/.../libsqlite3.so.0` candidates, else `-lsqlite3`) when
`sqlite3_open` is in it. The final link driver is `cc` from the same
`_compiler()` pick, except TinyCC: `tcc` cannot assemble and link
`llc` output, so when only TinyCC is present `--llvm` refuses with
a clear sentence, the same way the strict suite refuses regex today.
`nova run --llvm` builds to a `nova_bin_` temp dir and runs the
binary, same as `run` does now, stdin closed in the test runner.

`opt` runs on the LINKED module, not on the user module alone, so
cross-module inlining is available to it, the way `-O2` inlines
across the whole C file today. `-O2` in `opt` and `llc` is the parity
target for `build()` `-O2`; `--fast` maps to `opt -O3` / `llc -O3`
(no `-march=native` equivalent is promised in v1; record the gap).

The `.ll` text must carry `target datalayout` and `target triple`
for the host. Phase B derives them from `llvm-config --host-target`
(or `clang -print-target-triple`) at build time, never hardcodes
`x86_64-pc-linux-gnu`; hardcoding would silently break the first
build on another machine. The datalayout string clang emits for
`hello.c` is
`e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128`;
GenLLVM writes whatever the host tools report.

### How each Nova feature maps to IR

The rule throughout: the IR generator calls the runtime helpers the
way the C generator does, and never re-implements their semantics.
Where the C generator pokes a struct field directly, the IR side
needs an accessor or a declared layout; those spots are named
below, not glossed over.

#### Types

From `CTYPE` (line 2317): `int` is `i64`; `bool` is `i64` (0/1, not
`i1`, because C stores true/false as `int64_t` and tests them as
`!= 0`); `float` is `double`; `str` and `link` are opaque `ptr`
(a `char*` with the NOVS header, length via `nova_str_len` at
runtime, never read by the IR itself); `[int]`/`[bool]` are `ptr`
to `i64` with the length in slot `[-1]`; `[float]` is `ptr` to
`double`, `[str]` is `ptr` to `ptr`, same length slot; `dict`,
`val`, `set`, `tuple`, `struct` are opaque `ptr` to an `NV`; `void`
is `void`.

#### Locals: alloca per variable, let `opt` do SSA

Every Nova local gets an `alloca` in the entry block, typed by its
inferred type; uses are `load`/`store`, and `opt -O2` (`mem2reg`)
promotes the slots to SSA registers. This is the standard
first-backend approach and exactly what `clang -O0` does with C
locals. Hand-built SSA with `phi` nodes for every `if`/`while`
merge is rejected for v1: it is where a first IR backend usually
goes wrong, and it buys nothing `mem2reg` does not give back.
Function parameters arrive as SSA values and are stored into their
slots once, on entry.

#### Literals

- `int` N: `i64 N` (C emits `2LL`; same value).
- `float` x: `double <repr>`, where `<repr>` is the same shortest
  round-trip formatting the stage 3 port had to reproduce
  (`g_float_repr`: try `%.Ng` for N=1..17, first round-trip wins,
  scientific rewritten to fixed when the exponent is in [-4, 16)).
  A wrong literal breaks the `1e16` / `1e-05` cases the stage 3 and 4
  compares caught; GenLLVM reuses the formatter, it does not invent
  one.
- `bool`: `i64 0` / `i64 1`.
- `str` literal: a private global constant byte array holding the
  exact UTF-8 bytes (length N, NUL bytes included), plus a call to
  `nova_str_new(ptr, i64 N)` at the point of evaluation, exactly as
  `c_escape` emits `nova_str_new("...", <utf8 byte length>)` in C
  (line 6468). The string header (16 bytes: `size_t` length plus
  `uint32` magic `NOVS`, stage 5 Phase C) is built by `nova_str_new`
  at runtime; the IR generator never constructs or reads the header
  itself. `link` literals are the same constructor form (stage 5
  Phase C needed it for links too).
- List literal `["Asha", "Ravi"]`: `nova_nv_list_of` with a stack
  array of boxed items, as C emits it (line 8780). Record literal
  `{"name": "Asha", "age": 12}`: `nova_nv_dict_of` with key and value
  arrays (line 8795). Boxing uses the same `val_of` rules as C.

#### Operators

- `+ - *` on ints: plain `add` / `sub` / `mul` i64, with NO `nsw` /
  `nuw` flags. Plain IR arithmetic wraps on overflow by definition,
  which is exactly the `-fwrapv` semantics the C build relies on;
  adding `nsw` would reintroduce the undefined behaviour `-fwrapv`
  was bought to remove.
- `/` `//` `%`: NEVER raw `sdiv` / `srem`. The C backend calls
  `nova_divf` / `nova_divi` / `nova_mod`, which panic with
  "division by zero" and exit 1. IR `sdiv` by zero is undefined
  behaviour, so the helpers are mandatory, not a shortcut. Same for
  the `val` forms (`val_bin`, line 8671).
- Comparisons on numbers: `icmp` / `fcmp`. Text `==` / `!=`:
  `nova_str_cmp` compared against 0 (length aware). Text `<` / `>`
  do not exist: Nova forbids them at check time.
- `and` / `or` / `not`: `i64` boolean ops with short-circuit
  branches; coercion is `nova_nv_truth` for a stored value,
  `nova_str_len != 0` for text, `!= 0` for numbers (BUG 12 fix,
  stage 1). Text is never a condition; the checker refuses
  `if name:` before GenLLVM ever sees it.
- String `+`: `nova_cat`. Indexing: arrays through `nova_ip` /
  `nova_fp` / `nova_sp` (bounds-checked); text through
  `nova_char_at`; lists/records through `nova_nv_at` /
  `nova_nv_key` / `nova_nv_put` / `nova_nv_setat`; `name[0]` is the
  first letter. Slot assignment follows `Gen.stmt` `setindex`
  exactly, including the `set` and `tuple` refusals.

#### Control flow

- `if` / `elif` / `else`: conditional branches to labelled blocks
  plus a merge block. `match` lowers to the same `if` chain C uses
  (`Gen.stmt` builds `==` / `or` conditions from the case values).
- `while`: header, body, back edge. `for i in range(...)`: the same
  counted loop C emits, range arguments evaluated once. `foreach`:
  one loop shape per collection kind, mirroring `Gen.stmt` exactly:
  arrays read the length from slot `[-1]` (a `getelementptr i64,
  ptr, i64 -1` plus a `load i64`); records/structs/tuples/sets walk
  `_xs->n` and `_xs->items` (see the `NV` note below); text walks
  `nova_str_len` with `nova_char_at`; anything else walks
  `nova_nv_at`.
- `break` / `continue` / `return`: branches to the loop exit /
  header, and a return block. `return` with `defer` active follows
  the C shape: evaluate into `_defer_ret`, `nova_defer_run_to`,
  then return. `pass` is an empty block.

#### Functions

- `def f(a: int, b: str) -> str:` becomes `define ptr @b_f
  (i64 %b_a, ptr %b_b)`, with the `b_` mangling from `mangle()`
  (line 8177: `"b_" + name`). Prototypes are emitted first so
  functions can call each other in any order, and the 5-round emit
  loop with lambda discovery is mirrored: a lambda becomes a
  generated function the same way C does it.
- A missing trailing return in a `void` recipe emits the
  `nova_defer_run_to` plus `return` tail C emits; a `val` return
  boxes a plain value with `val_of` first, and a `str`/`int`/`bool`
  return from a recipe declared `val` unboxes with `nova_nv_text` /
  `nova_nv_whole` / `nova_nv_real` / `nova_nv_truth` (Gen.unbox, line
  8345; AGENTS.md rule 26).
- `main`: `define i32 @main(i32 %argc, ptr %argv)` that sets the
  `nova_argc` / `nova_argv` globals (`argc > 1 ? argc - 1 : 0`,
  `argv + 1`), runs the top-level statements, and returns
  `nova_failures > 0 ? 1 : 0` (the test-failure exit rule, read off
  the C `main`). Those globals are `static` in PRELUDE, so after the
  strip they are global symbols the user IR declares external and
  the runtime bitcode defines.

#### Lists, records, sets, tuples, structs, JSON

All five are the same `NV` box in C (`struct Nova`: `int kind`,
`int64_t i`, `double f`, `char *s`, `NV **items`, `char **keys`,
`char *tag`, `int64_t n, cap`; line 3090). The IR generator treats
`NV` as opaque: every operation goes through a `nova_nv_*` helper
(`nova_nv_new`, `nova_nv_int`, `nova_nv_num`, `nova_nv_bool`,
`nova_nv_txt`, `nova_nv_txt_n`, `nova_nv_list`, `nova_nv_dict`,
`nova_nv_push`, `nova_nv_put`, `nova_nv_find`, `nova_nv_at`,
`nova_nv_key`, `nova_nv_get`, `nova_nv_setat`, `nova_nv_list_of`,
`nova_nv_dict_of`, `nova_nv_truth`, `nova_nv_real`,
`nova_nv_whole`, `nova_nv_text`, `nova_nv_same`, `nova_nv_copy`).

Two spots where the C generator does NOT go through a helper, and
Phase B must resolve them one way or the other:

1. `foreach` over a record/struct/tuple/set reads `_xs->n` and
   `_xs->items[_i]` (and `nova_nv_keyname` for record keys). In IR
   that needs either the full `%struct.Nova` layout declared with
   exact field offsets for the target triple, or small new accessor
   helpers in PRELUDE (a `nova_nv_len` and a `nova_nv_item` next to
   the existing `nova_nv_keyname`). The accessor route is
   recommended: it is a few lines, it cannot drift from the C
   layout, and it keeps IR opaque. The layout route is the fallback
   if PRELUDE must stay untouched; it must then be verified against
   clang's datalayout for the target, not assumed.
2. `nova_nv_new` / field writes inside helpers are C-side only; IR
   never writes an `NV` field.

JSON, CSV, `format`, `describe`, `copy`, `kind_of`, `same`,
`as_int` / `as_float` / `as_text` / `as_bool`, `box`, `split`,
`join`, `sort`, `reverse`, `min_of`, `max_of`, `sum`, `index_of`,
`keys`, `values`, `items`, `merge`, `from_pairs`, `to_pairs`,
`map`, `filter`, `reduce`, `any`, `all`, `sort_by`, `group_by`,
`zip`, `enumerate`, `pair` / `first` / `second` / `third`,
`struct` / `as_struct` / `struct_name` / `to_dict`: all runtime
calls, no IR-side logic. The 247 `Gen.call` cases are the checklist
for Phase B: every case gets an IR form, and the ones that are pure
runtime calls (the majority) are one line each.

Callbacks (`map`, `filter`, `any`, `all`, `sort_by`, `group_by`,
`reduce`, `attempt`, `ui_button`, `defer`): a function name or a
lambda becomes a function pointer, passed as an opaque `ptr`
(LLVM opaque pointers make this painless). The rule 20 convention
carries over unchanged: a callback for `any` / `all` / `filter`
returns `i64`, because the C helper takes an `int64_t` callback and
a `double` or `char*` return reads the wrong register or is always
truthy. GenLLVM must emit callback functions with the same return
types the C generator does.

#### Errors as values: attempt, fail, defer

The hard code lives in C and stays in C:

- `fail("...")` is `(nova_panic(msg), 0)`: one runtime call.
- `attempt(f)` is `nova_attempt(fn)`: one runtime call returning an
  `NV*` record with `ok`, `value`, `error`. The `setjmp` /
  `longjmp` lives inside `nova_attempt` (line 3948): it pushes the
  attempt, records the defer mark, `setjmp`s the attempt buffer,
  calls `f()`, and builds the record on either path. IR never
  touches `setjmp`: no `@llvm.eh.sjlj.setjmp`, no EH preparation,
  no landing pads. The 16-deep nesting limit is runtime behaviour,
  unchanged.
- `defer(f)` is `nova_defer_push(fn)`: one runtime call, pushing the
  function pointer onto the 64-slot `nova_defers` table. Functions
  with a defer get the `_defer_mark` / `nova_defer_run_to` shape
  from `Gen._emit_func` and `Gen.stmt` `return`.
- A missing key, a bad index or invalid JSON panics through the same
  `nova_throw` path, so the sentence plus `fix:` line on stderr and
  exit 1 are identical in both backends by construction.
- `nova_throw` prints `nova: runtime error: <msg>` plus the call
  stack when `nova_call_depth > 0`, then `exit(1)`. The call stack
  needs `nova_call_push` / `nova_call_pop` calls around user
  functions in debug builds; GenLLVM emits the same calls. `--trace`
  is the same: `nova_trace(line, func)` is a plain runtime call, so
  GenLLVM can emit it exactly like C does (the `#line` directive has
  no IR equivalent in v1, but `nova_trace` does not need it).

#### print, input, files, args, environment

`emit_print` (line 8628) dispatches on the STATIC type of each
argument, and GenLLVM does the same dispatch, with the same runtime
calls: no args prints a newline; `str` / `link` go through `fwrite`
with `nova_str_len`; `val` through `nova_nv_text` first; `float`
through `printf("%g")`; `bool` through a `true`/`false` select;
`int` through `printf("%lld")`; arrays through `nova_iarr_text` /
`nova_farr_text` / `nova_sarr_text` / `nova_barr_text`. Arguments
are separated by one space, the line ends with `\n`. With `--html`,
text goes through `nova_html_escape` first, as in C. `ask` /
`read_line` / `read_stdin`, file calls, `arg(n)` / `arg_count()`,
`now()`, time parts, `seed`, `rand_int`, `uuid`, `memory_used()`
(the `nova_bytes` global, declared external in the `.ll`): all
runtime calls or global loads, unchanged.

#### Threads, server, sockets, database, http, parallel for

All runtime calls; the IR generator has no thread or socket code.
`spawn` / `wait` / `async` / `await` / `channel` / `send` / `recv` /
`mutex` / `lock` / `unlock` are `pthread` based helpers in PRELUDE.
The thread-local state (`NOVA_THREAD` globals) is the one place IR
must be careful: the runtime bitcode defines them as `thread_local`
globals (clang lowers `__thread` that way), and any user-IR
declaration of the same globals must also be `thread_local` with a
matching TLS model, or the link fails. In practice the user IR
should not declare them at all: it reaches them only through helper
calls. `serve` / `http_get` / `http_post`, `db_*`, `socket_*` are
runtime calls; the TLS stub versus `TLS_CODE` choice comes from the
same `_uses_http` scan. `parallel for`: v1 runs the loop IN ORDER,
serially. Precedent: AGENTS.md rule 20, a TinyCC build does exactly
this ("no OpenMP, so a parallel for runs in order"). It preserves
observable behaviour for every legal program, because rule 9
requires each iteration to write its own slot. Real OpenMP in IR
(`@__kmpc_fork_call` and friends, linking `libomp`) is Phase C work,
proved against `tests/parallel.nv`, not assumed. `ui_*` builtins are
runtime calls that print the text preview on a computer, same as C.
The Kotlin/Android path is untouched.

### The new commands

C stays the default. `--llvm` is a build flag parsed the same way
`--lto` / `--pgo` / `--fast` are (`"--llvm" in argv`, line 15832),
and it flows through the same `script_args` walk.

- `nova llvm <file>` emits `.ll` IR text. Mirrors `nova emit`:
  prints the IR to stdout, exit 0; `--json` wraps it in the emit
  envelope (`file`, `bytes`, `lines`, `code` holding the clipped IR
  text, `truncated`). A missing file exits 5, a bad program exits 1
  with the same compile error text as `nova check`. No compiler is
  invoked, no binary is built, so it works on a machine with no LLVM
  tools at all.
- `nova build <file> --llvm` compiles the IR with the LLVM tools
  and writes the binary (default `a.out`, `-o` as usual), prints
  `built {out}`, exit 0. `--fast` maps to `opt -O3` / `llc -O3`.
  `--lto` and `--pgo` with `--llvm` are refused in v1 with a clear
  sentence (LLVM has its own LTO story through `llvm-link` plus
  `opt`, and PGO through `llvm-profdata`; wiring them is Phase C,
  not v1). A missing LLVM tool refuses with a clear sentence, exit 1.
- `nova run <file> --llvm` builds through the LLVM pipeline into a
  `nova_bin_` temp dir and runs the binary with the script arguments,
  passing the exit code through exactly, as `run` does now. `--json`
  mode wraps stdout/stderr/exit the same way.
- `nova check` is unchanged (C pipeline). `nova test` runs the C
  backend by default; Phase B adds the `--llvm` flag through
  `run_tests` (line 15084) so the suite can run under LLVM, or a
  separate matrix script does the same comparison from outside.
  Either way the oracle is the same: identical stdout, stderr and
  exit code per test file.
- `nova doctor` gains LLVM rows: `clang`, `llvm-as`, `llc`,
  `llvm-link`, `opt`, and a runtime-bitcode probe (compile the
  PRELUDE to bitcode and run a hello through it). A machine without
  the tools reports them `MISSING` and the status stays `ready` for
  the C toolchain: LLVM is an optional backend, not a requirement.
- The self-hosted CLI (`cli.nv`) does NOT get `--llvm` in Phase B.
  It builds C through `novac_build` / checkgen.nv; an LLVM port to
  Nova would be a second Gen port on the jsgen/ktgen scale. Phase C
  decides: port GenLLVM to Nova, or keep `--llvm` Python-only in the
  self-hosted binary with the standard "not in the self-hosted CLI
  yet" refusal (the stage 6 keys precedent). The matrix records
  whichever it is as XDIFF, never as a silent difference.

### Verification plan for Phase B and C

The oracle for everything: the same program run under the C backend
and under the LLVM backend must print the same stdout, the same
stderr, and exit with the same code. No other oracle is accepted.

#### Phase B order (small programs first, then widen)

B0. Scaffolding: `GenLLVM` skeleton, `compile_to_llvm`,
`nova llvm` printing IR for a hello program, `llvm-as` accepting
it. No behaviour yet, just the pipe.
B1. Hello, ints, print: `say "hello nova"`, arithmetic, `fib(10)`
   = 55, `fizz` (the `tests/easy.nv` shape). Compare stdout/stderr/
   exit against C.
B2. Control flow and functions: `if`/`elif`/`else`, `while`, `for`
   in all three `range` shapes, `foreach` over each collection kind,
   recursion, a `guess` game program (input from a fixed stdin, so
   the run is deterministic).
B3. Strings: literals, concat, interpolation (`"hello {name}"`,
   single quotes, `{{`/`}}`, `f"..."` and backtick forms),
   `name[0]`, `len`, `split`/`join`, and the NUL byte program from
   stage 5 Phase C: a literal holding `"\0"` must round-trip
   through the IR byte array plus `nova_str_new` and print the same
   bytes as C. `café` (UTF-8 byte length vs character length) is in
   this group.
B4. Lists, records, sets, tuples, structs, JSON: the `recs.nv`
   shape from this phase (`person["name"]`, `len(friends)`,
   `push`, `join`), `json_parse` nested access, `json_text`,
   `json_pretty`, `dict`/`list` literals with trailing commas,
   `get` with a fallback, `del_key`, `keys`/`values`/`items`.
B5. Errors as values: `attempt`/`fail`/`defer` (the `att.nv` shape
   from this phase: `attempt(boom)` gives `false kaboom`,
   `defer(cleanup)` prints `cleaned up` before the return lands,
   division by zero prints `nova: runtime error: division by zero`
   on stderr and exits 1), bad index, missing key, invalid JSON.
B6. Files, args, environment, time, random: `read_lines` /
   `write_lines`, `arg(0)` / `arg_count()`, `cwd` / `tmp_dir`,
   `now()` formatting, seeded random (same seed, same sequence, in
   both backends because the generator is runtime code).
B7. Builtin sweep by group (text, maths, list, record, set, tuple,
   struct, file, path, time, random, regex, crypto, auth, encrypt,
   store, run, socket, db, http, ui, threads, serve). Each group is
   proved by the existing `tests/*.nv` files that cover it, run
   under both backends and diffed. The 247 `Gen.call` cases are the
   checklist; a case with no covering test gets one added to
   `tests/` before it counts as done (AGENTS.md definition of done).
B8. The full suite under LLVM: every `tests/*.nv` file (38 files)
   under both backends, stdout/stderr/exit compared. Then the
   `examples/` programs the same way. Then `nova doctor` ready under
   both, and the CLI matrix extended with `--llvm` cases
   (`llvm`, `build --llvm`, `run --llvm`, `run --llvm` with args,
   `run --llvm` on a failing program, `build --llvm` with no LLVM
   tools present, `llvm --json`).
B9. Optimisation parity spot checks: the same programs at `-O0`
   and `-O2` (LLVM) versus `-O0` and `-O2` (C), watching for
   optimiser-introduced differences, especially around overflow
   (plain `add`, no `nsw`) and division (helpers, never raw `sdiv`).

#### Phase C (cross verification)

C1. The three compares under the LLVM backend: a `llvmgen` compare
   in the style of `test_checkgen.sh`, running the repo's `.nv`
   files through `nova llvm` on the Python side and through the
   self-hosted side if Phase C ports it, or through two independent
   runs of the same pipeline, diffing the `.ll` bytes. Byte-identical
   IR is the goal; where it is not (timestamps, temp paths), the
   difference must be named and normalised in the harness, never
   ignored.
C2. The CLI matrix green with the `--llvm` cases in it, and the
   per-file singles run under LLVM agreeing with Python on all 38
   files.
C3. `dist/nova` rebuild decision: the standalone binary does not
   carry clang, so a `--llvm` build from the binary needs the LLVM
   tools on the user's machine. The release note must say so
   plainly; silently bundling nothing and failing at runtime is not
   acceptable. Whether to bundle the LLVM tools (they are far larger
   than the bundled TinyCC) is a coordinator decision, recorded
   here as open.
C4. `nova build --llvm --lto` / `--pgo` if the coordinator wants
   them: LLVM LTO is `llvm-link` plus `opt` with the LTO pipeline,
   PGO is `llvm-profdata` plus `-fprofile-generate`/`-use` through
   clang on the runtime side and `-profile-generate` on the IR side.
   Neither is in v1.

Success condition, exact: every `tests/*.nv` file prints the same
stdout, the same stderr and exits with the same code under the C
backend and under the LLVM backend; the CLI matrix has 0 DIFF with
the `--llvm` cases included (expected differences recorded as XDIFF
only where this design names them: `pfor` serial in v1, `--lto` /
`--pgo` refused with `--llvm`, `--llvm` in the self-hosted CLI if
Phase C keeps it Python-only); `nova check` clean and `nova fmt
--check` clean on every touched `.nv` file; the full C suite still
38 passed, 0 failed under Python; doctor ready.

### Named risks and likely gaps

1. The `realpath` / clang 18 break (finding 1). The runtime bitcode
   compile MUST pass `-D_XOPEN_SOURCE=700`. If Phase B forgets it,
   every `--llvm` build fails the same way `NOVA_CC=clang` fails
   today. The PRELUDE fix is a separate decision, not part of the
   LLVM flag.
2. The `static` strip (finding 3). It is mechanical, but it must be
   audited per conditional block: a column-0 `static` that is not a
   function or global, or a function-local `static` at column 0,
   would be miscompiled silently. The audit is a Phase B checklist
   item with the `grep -c "^static "` count recorded before and
   after (0 after, for the runtime copy).
3. The `llc` PIC trap (finding 2). Default `llc` output does not
   link on Ubuntu. `-relocation-model=pic` on every `llc` call, no
   exceptions.
4. `%struct.Nova` layout. The C generator pokes `_xs->n` and
   `_xs->items` directly in `foreach`. IR must use accessor helpers
   or a verified declared layout. Guessing the layout is not
   allowed; Phase B proves it with a size/offset probe or does not
   use it.
5. Thread-local globals. Any `.ll` declaration of a `NOVA_THREAD`
   global must be `thread_local` with a matching TLS model, or the
   link fails. Prefer not declaring them at all.
6. Callbacks and the `i64` return convention (rule 20). A callback
   that returns `double` or `ptr` where the runtime helper expects
   `i64` reads the wrong register. GenLLVM must emit the same
   callback signatures C does.
7. Float literal formatting. Reuse the stage 3 shortest-round-trip
   formatter; a naive `str(float)` breaks `1e16` and `1e-05`. The
   stage 3/4 compares caught exactly this.
8. Optimiser assumptions. No `nsw`/`nuw` on integer arithmetic (that
   would reintroduce the UB `-fwrapv` removes); no raw `sdiv`/`srem`
   (division by zero is UB in IR, and Nova's answer is a sentence,
   not a trap). If `opt` ever deletes a check Nova depends on, the
   B9 parity checks catch it, and the fix is in the IR flags, not in
   the program.
9. `parallel for` is serial in v1. Observable behaviour is preserved
   for legal programs, but wall-clock time is not, and a program
   that (incorrectly) shares a name across iterations will behave
   differently under serial execution than under OpenMP. That
   program is already a race under C; record it, do not chase it.
10. Debug info is a v1 gap. No `!dbg` metadata, no DWARF from `llc`
    in v1, so `nova debug` / `nova gdb` / `nova lldb` stay C-only.
    `nova_call_push` / `nova_call_pop` / `nova_trace` still work
    because they are plain runtime calls. The SPEC.md line 1418
    phrase ("GDB/LLVM-backed") becomes literally true only when
    debug info lands, in Phase C or later; v1 must not claim it.
11. Toolchain availability. `--llvm` needs clang plus the LLVM tools
    installed. On a machine without them, on macOS/Windows, or with
    only TinyCC, it refuses cleanly. The C backend is the default,
    so this never breaks an existing user. `doctor` reports the
    tools as `MISSING` rather than failing.
12. `dist/nova` cannot carry the LLVM tools the way it carries
    TinyCC (they are far larger), so `--llvm` from the standalone
    binary depends on the user's machine. See C3: coordinator
    decision, release note must state it.
13. The int-to-string `==` segfault (stage 6 record, still open).
    Under LLVM the same checker gap produces IR that fails
    verification instead of a segfault, because the operand types do
    not line up. That is a better failure, but the checker bug itself
    is still open and still belongs to a later phase.
14. `opt`/`llc` versions. The design pins LLVM 18 (what is
    installed here). A machine with LLVM 17 or 19 may accept the
    same IR (the text format is stable across nearby versions) or
    may not; Phase B records the minimum version it actually tests
    against, and `doctor` reports the installed version so a
    mismatch is diagnosable.
15. Build time and caching. The runtime bitcode is rebuilt per
    program unless the cache lands. Measure it in Phase B before
    deciding the cache can wait.
16. Memory. The self-hosted compiler already peaks near 1.34GB on a
    single compile of `checkgen.nv`; GenLLVM adds another generator
    to the same process in the Python toolchain, and the subprocess
    per file rule (stage 4 Phase C) still applies wherever the LLVM
    pipeline runs in the self-hosted CLI.

### Open decisions for the coordinator

- Version: the new commands are user-visible, and `run_command`
  bumped the version to 0.38 when it landed, while stage 6 was
  instructed to stay at 0.38 and left the version call open. Stage 7
  Phase A stays at 0.38 as briefed; the version call (0.38 vs 0.39)
  needs an explicit answer before Phase B, not a quiet drift.
- Self-hosted CLI: port GenLLVM to Nova in Phase C, or keep
  `--llvm` Python-only with the standard refusal. The recommendation
  is Python-only in v1, port later if the coordinator wants it.
- `PRELUDE` `realpath` fix: flag in the LLVM path only (this
  design), or fix the define in `PRELUDE` for every backend
  (needs a full suite re-run).
- `dist/nova` and the LLVM tools: refuse without them, or bundle
  them. See C3.
- `--lto` / `--pgo` under `--llvm`: refused in v1; Phase C if wanted.

## Phase B results (29 Nov 2026, appended; earlier sections untouched)

`GenLLVM` is implemented in the Python toolchain and wired in:
`nova llvm <file>` emits `.ll`, `nova build <file> --llvm` and
`nova run <file> --llvm` build and run it, `nova test --llvm` runs
the suite through it, and `nova doctor` reports an `llvm` row
(LLVM 18.1.3 here). The C backend is the default and is unchanged.
Full record: `~/workspace/nova-project/stage7-notes-phaseB.md`.

Verified: small programs 8/8 match (hello, fib, fizz, records,
division by zero, attempt/fail/defer, NUL string, guess with stdin);
full suite under LLVM **43 match, 0 differ** (38 original files plus
5 new `tests/llvm_*.nv`); full C suite under Python **43 passed,
0 failed** (the baseline 37/1 was the `concurrency.nv` https flake,
which passed on re-run); examples 25 match with 4 harness artefacts
(3 servers verified serving HTTP 200 under LLVM alone, 1 prints
wall-clock times); `fib` identical at `-O0` / `-O2` / `-O3`.

Deviations from the Phase A design: the runtime bitcode is compiled
at `-O0`, not `-O2`, because clang 18 `-O2` miscompiles this runtime
(`nova_lines("a\nb")` gave `["","",""]`, `describe("hi")` gave
`nothing`; proved to be in clang's `-O2` IR generation, not in `opt`,
and the likely trigger is `nova_str_is_head` reading 16 bytes before
a string, which is out of bounds for a plain C literal); the `static
inline` strip is two-step; `cbrt` of a numeric literal is folded at
codegen time to the correctly-rounded value (gcc folds it with MPFR,
glibc's runtime `cbrt(27.0)` is `3.0000000000000004`); `to_list()`
uses `nova_nv_set_to_list` for sets and tuples, as C does. Other
bugs fixed on the way: `@stdout` must be loaded before use (glibc
`invalid stdio handle`), string constants need a trailing NUL
(`%lldout of memory`, `division by zeroGET`), user functions were
defined twice across the link (runtime C is cut at the first user
prototype), callback values carried a doubled `ptr` type,
short-circuit PHI nodes named the wrong predecessor, `min_of` /
`max_of` / `sort` rejected `[bool]`, `add_seconds` / `diff_seconds`
have no runtime helper (plain arithmetic), `foreach` over a set
panicked in `nova_nv_at` (convert to a list first), and `as_int` /
`as_float` on a `val` used the panicking `nova_nv_as_i` /
`nova_nv_as_f` instead of the converting `nova_nv_whole` /
`nova_nv_real`. The pre-existing clang `realpath` bug is confirmed
(`call to undeclared function 'realpath'`); the LLVM path passes
`-D_XOPEN_SOURCE=700`, the C path is untouched.

Remaining gaps for Phase C: G1 `cbrt` of a constant-propagated
variable (`n = 27; cbrt(n) == 3` is true under C, false under LLVM;
needs constant propagation in `GenLLVM`); G2 no `!dbg`/DWARF
(debug/gdb/lldb stay C-only); G3 `--lto`/`--pgo` refused with
`--llvm`; G4 parallel `for` is serial under LLVM; G5 self-hosted CLI
keeps `--llvm` Python-only; G6 `dist/nova` cannot carry the LLVM
tools (coordinator decision); G7 the int-to-string `==` checker gap
still open; G8 `nova_str_is_head` reads before the string (latent
UB, shared runtime, needs a full re-run to fix); G9 LLVM 18 only
tested; G10 no new builtin, so no `nova api` entry was needed.
Version stays 0.38; `dist/nova` was not rebuilt; nothing was pushed.

## Phase C results (30 Nov 2026, appended; earlier sections untouched)

Doctor wiring, docs, and a full fresh re-verification. Full record:
`~/workspace/nova-project/stage7-notes-phaseC.md`.

Doctor: the `llvm` row was already there from Phase B and already
kept status `ready` without the tools, in prose. Phase C verified
both cases, prose and JSON, with the tools present and with them
hidden from PATH: present gives `llvm ok (..., LLVM 18.1.3; ...)` and
a JSON row `state ok`; absent gives one `llvm MISSING (...)` sentence
and status `ready`, exit 0. One real bug found on the way: `nova
doctor --json` called a missing LLVM a failure, because
`doctor_rows()` mapped every `MISSING` line to `state "failed"` while
`ok` was true and `status` was `ready`. Fixed in `nova.py` via
`patch_stage7_phaseC.py` (backup `nova/nova.py.bak0.38-stage7-phaseC`):
a `llvm` MISSING row is now `state "info"`, detail unchanged; a
missing `cc` still reads failed.

API: Phase B added no builtin, and Phase C verified it rather than
trusting it (`BUILTINS` and `API` are both 297 with zero gaps), and
the new `llvm` command is listed by `nova api commands` (44 commands).
A second real bug found by the fresh CLI matrix run: Phase B added
`llvm` to `COMMANDS` but never re-ran `gen_phaseb.py`, so the
self-hosted CLI's generated `phaseb_api.nv` still listed 43 commands
and the matrix showed 3 DIFFs (`api`, `api-json`, `agent-api`), each
differing by exactly the one word `llvm`. Fixed by re-running
`gen_phaseb.py`: the diff was exactly one added line
(`push(out, 'llvm')`), `phaseb_data.nv` byte-identical, `nova check`
and `nova fmt --check` clean on both files.

Docs (working copy only): `SPEC.md` gains the `llvm` command table
entries, a new §12.8 describing the backend honestly (commands,
pipeline, C stays default, the named v1 gaps), and §14 LLVM bullets;
`README.md` gains the Quick start lines and an LLVM paragraph. No
claim is made for debug info, LTO/PGO, parallel for, or `dist/nova`
carrying the tools, and nothing claims the C backend changed.

Verified, fresh runs: full C suite under Python **43 passed, 0
failed**; full suite under generation 2 (`novac2`, the stage-6 build,
not rebuilt here) **43 passed, 0 failed**; full suite under LLVM
**43 passed, 0 failed**; self-host compares **checkgen 158/0, jsgen
134/0, ktgen 135/0** (the 153/129/130 in the old logs had never
covered the 5 new `llvm_*.nv` tests; all 5 now pass in each, and the
counts stayed 0 failures after the `phaseb_api.nv` regeneration);
CLI matrix **219 PASS, 0 DIFF, 27 XDIFF** over 246 cases, exactly the
stage-6 baseline counts with a byte-identical XDIFF set; examples
**25 match, 4 differ**, the same 4 harness artefacts as Phase B (3
servers holding their ports, 1 wall-clock time). Spot checks
re-run: `nova llvm` prints IR accepted by `llvm-as`, fib 55 under
both backends and under `--fast`, division by zero identical stderr
and exit 1, the clang `-O2` miscompile case (`lines("a\nb")`,
`describe("hi")`) correct under LLVM, `--lto`/`--pgo` refused with
`--llvm`, G1 re-proved still open (`n = 27; cbrt(n) == 3` true under
C, false under LLVM).

Environment note: the VM restarted mid-phase and came back replaced
— clang and the LLVM tools were gone, `/tmp` was wiped, and the first
LLVM suite run after the restart failed 43/43 with the clean
"needs clang" refusal. Reinstall (`apt-get install -y clang llvm`,
after an index update and after another apt process released its
lock) restored clang/LLVM 18.1.3, the same versions as Phases A and
B. The LLVM toolchain is a machine-level install, not part of the
workspace; that is recorded as new gap G11. A second new gap, G12:
generated bootstrap data can go stale when `nova.py` gains a
command — the matrix is the tripwire, and a regeneration step
belongs in the checklist for any future `COMMANDS` change.

Remaining gaps: G1 `cbrt` of a constant-propagated variable (still
open, re-proved); G2 no `!dbg`/DWARF; G3 `--lto`/`--pgo` refused;
G4 parallel `for` serial; G5 self-hosted CLI keeps `--llvm`
Python-only; G6 `dist/nova` cannot carry the LLVM tools; G7 the
int-to-string `==` checker gap (still open, still unverified under
LLVM); G8 `nova_str_is_head` latent UB (still open); G9 LLVM 18
only tested. G10 is CLOSED this phase: no new builtin (verified),
the `llvm` command is in `nova api commands`, and the doctor LLVM
row is wired in prose and JSON without failing when the tools are
absent. Version stays 0.38; `dist/nova` was not rebuilt; nothing
was pushed.

## Rename: Nova becomes Roy

30 Nov 2026, Shubham's decision: the language Nova becomes Roy, and
the file extension .nv becomes .roy (Roy with .roy). The old Roy is a
2011 language by Brian McKenna, archived on GitHub since 2017 and
frozen read only, so the name is free in practice. Version stays
0.38; nothing is bumped for the rename, and nothing is pushed to
GitHub until the renamed tree is verified. The earlier stage sections
above are history and stay as written: they describe Nova at the
time. From here on, the language is Roy, the compiler is roy.py,
the command is `roy`, and programs end in .roy.

## Stage 8: the LLVM gaps close (30 Nov 2026)

Phase A is investigation and fix designs only, in
`stage8-notes-phaseA.md`. Phase B1 fixes Gap 1 (`cbrt` of a variable),
B2 fixes Gap 2 (debug info), B3 fixes Gap 3 (`--lto`/`--pgo`); their
working records are `stage8-notes-phaseB1.md`, `stage8-notes-phaseB2.md`
and `stage8-notes-phaseB3.md`. Phase C is the independent
re-verification below; its full record is
`~/workspace/nova-project/stage8-notes-phaseC.md`. Version stays 0.38,
`dist/` was not rebuilt, nothing was pushed to GitHub, and
`~/workspace/roy-launch` was untouched. All Phase C commands ran from
`~/workspace/nova-project/roy/` with `TMPDIR=~/workspace/nova-project/.tmp`.

### What stage 8 changed

- **B1, Gap 1 — `cbrt` of a constant-tracked variable folds.**
  `GenLLVM` gained a per-function constant map (`ll_consts`): a local
  assigned a literal `int`/`float` (including a negated literal, so
  `m = -27` counts) is recorded, and the `cbrt` call site folds it
  through the existing correctly-rounded `_cbrt_const` (never
  `math.cbrt`, which returns libm's `3.0000000000000004` for 27).
  Branches merge by intersection, loops evict every name assigned in
  the body, parameters never enter the map, and a use before the
  assignment finds nothing. The fold is only inside the `cbrt` branch:
  `expr("name")` still emits a load and no other builtin is extended.
  New test `roy/tests/llvm_cbrt.roy` (70 lines, positive and negative
  cases, passes under both backends). Deliberate behaviour change:
  a constant non-cube `cbrt` now differs from libm by 1-2 ulp, matching
  gcc `-O2` (`cbrt(2)` is `1.2599210498948732`, not `...734`).
- **B2, Gap 2 — DWARF 4 debug info under `--llvm`.** `GenLLVM` emits
  module flags, `DICompileUnit` (producer `Roy 0.38 (roy toolchain)`),
  one `DIFile` per source file, `DISubprogram` per function,
  `DILocation` on every instruction (statement-level only, column 0)
  and `DIVariable` for locals, active only with `--debug` (without it
  the IR is byte-identical). `roy debug/--trace`, `roy gdb`/`lldb`
  and `roy llvm/build/run --debug` all take `--llvm`; `roy debug
  --llvm --trace` prints the same 44,142 `line N in <func>` lines as
  the C path. Debug builds go through `llc -filetype=obj`, because
  GNU as 2.42 cannot assemble llc's DWARF assembly (it rejects
  `.file 1 "dir" "file"`). Debugger-visible names are the plain Roy
  names (`print total`), not the C backend's `b_<name>` form. gdb 15.1
  and lldb-18 18.1.3 were installed in this phase (`apt install -y gdb
  lldb-18`); before that neither debugger existed in the VM.
- **B3, Gap 3 — `--lto` and `--pgo` under `--llvm`.** The `lto or pgo`
  guard in `build_llvm` is gone. LTO is accepted with no pipeline
  change: the pipeline already links the user module and the runtime
  module into one module before `opt`, so merged-module optimisation
  is link-time optimisation for this codebase. PGO goes through the
  clang driver for both steps (generate, `llvm-profdata merge`, use);
  the Phase A design's `opt -passes=pgo-instr-gen` gen step was
  proved wrong in B3 (llc aborts on `llvm.instrprof.increment`, and
  profiles gathered by standalone `opt` are discarded by the driver's
  use step with a hash mismatch). Profiles live durably under
  `~/.roy/llvm/pgo/<sha256-of-source-and-opt-level>/roy.profdata`
  with the raw `.profraw` files next to it; stage 8 always
  regenerates, no reuse shortcut. `llvm-profdata` is PGO-only: a
  plain `--llvm` build does not need it, and `doctor` says so.
  `roy test --llvm` now forwards `--lto`/`--pgo`, and `roy bench
  --llvm` exists, writing `bench/RESULTS_LLVM.md` so the C results
  are not clobbered.

### Phase C verification (fresh runs, 30 Nov 2026)

- Full suites, all **44 passed, 0 failed**: C under Python (32.3s),
  generation 2 `royc2` (43.2s; the stage-6 build, predates stage 8, so
  this covers the C backend only — `--llvm` is Python-only by design,
  G5), `--llvm` (51.0s), `--llvm --lto` (50.4s), `--llvm --pgo`
  (98.3s).
- Self-host compares, hoisted drivers freshly compiled once with
  `royc2` (56.5s for all three) by a reconstructed script
  (`.tmp/phasec/compare_hoisted_roy.sh`; the stage-7 script still
  points at pre-rename `nova/*.nv` paths): **checkgen 159/0, jsgen
  135/0, ktgen 136/0** — the stage-7 counts (158/134/135) plus the new
  `llvm_cbrt.roy`, which passes in each. The stage-7 logs at the repo
  root were not overwritten; the fresh logs are
  `.tmp/phasec/*_selfhost_phaseC.log`.
- CLI matrix: **217 PASS, 2 DIFF, 27 XDIFF** over 246 cases (4m9s),
  against the stage-7 baseline of 219/0/27. The XDIFF set is
  byte-identical to stage 7. The 2 DIFFs are `gdb-no-debugger` and
  `lldb-no-debugger`, and they are an environment change, not a
  regression: those cases were written when no debugger was installed,
  so both sides printed the identical "not installed" error; B2
  installed gdb 15.1 and lldb-18, so now both sides genuinely launch
  the debugger and run the program (exit 0 both, `hello from the
  matrix` in the lldb case) and the outputs differ only by the random
  `roy_dbg_*` temp-dir names and PIDs, which the harness does not
  normalise — plus one real one-byte difference in the gdb case, a
  trailing newline the self-hosted CLI adds via `phaseb_print_exact`
  (it strips a trailing newline then `print` adds one back) where the
  Python path passes gdb's exact bytes through. The case names are now
  stale and the harness needs a norm rule for the temp paths and PIDs;
  the self-hosted print path was left alone (shared helper, out of
  scope for a one-byte interactive-output difference).
- Examples: **25 match, 4 differ, 0 timeout-both** (1m17s), the same
  shape as stage 7 (3 servers holding their ports, 1 wall-clock time;
  `novasite.roy` is now `roysite.roy` after the rename). The three
  leftover listeners were killed by exact PID; ports 18080-18082
  confirmed free.
- Doctor: status `ready`, llvm row `ok (clang, llvm-as, llvm-link,
  opt, llc present, LLVM 18.1.3; ...)`, prose and `--json` alike
  (llvm check `state ok`). With only `llvm-profdata` hidden from PATH
  (a symlink farm, verified genuinely hidden this time), doctor still
  says `ok` and `ready` with the note `llvm-profdata missing, --pgo
  unavailable`, and `--llvm --pgo` fails with the standard sentence
  (`the LLVM backend needs llvm-profdata, which is not installed`,
  exit 1) while plain `--llvm` still builds and runs.
- `cbrt`: the failing program prints `true / 3 / true / true` under
  both backends; IR has 0 `call double @cbrt` for the folded program
  and the call present for a recipe parameter; `tests/llvm_cbrt.roy`
  passes under both backends.
- Debug: `roy llvm fib.roy --debug` has 16 `!DI` markers (0 without,
  byte-identical non-debug IR, deterministic across runs);
  `llvm-dwarfdump` shows the compile unit (producer `Roy 0.38 (roy
  toolchain)`), subprogram `b_fib` (linkage name) at decl line 1,
  `DW_TAG_variable` entries for `total`, `i`, `n`, and the `.roy` line
  table; `roy debug fib.roy --llvm` prints `55 / 0 1 6765`, with
  `--trace` 44,142 lines, the C count; a divzero program prints the
  same error and call stack under both backends, exit 1. Real sessions
  re-run in this phase: gdb breaks at `dbg_vars.roy:8`, `print total`
  is 12, `print i` is 6, `info locals` agrees, stepping from line 2
  lands on line 3; lldb breaks at line 8, `frame variable total` is
  12, `frame variable i` is 6; an opaque `str` shows as a pointer in
  gdb, as designed. Debug binary 133,328 bytes vs 128,024 without
  debug, the B2 measurement reproduced exactly.
- LTO/PGO: `roy build fib.roy --llvm --lto`, `--pgo` and `--lto
  --pgo` all print `built` and the binaries print `55 / 0 1 6765`;
  the profile exists at `~/.roy/llvm/pgo/35b53612423b0d94/` with
  `b_fib` block counts [22068, 11033] and `main` [1, 0] (via
  `llvm-profdata show --all-functions --counts`; bare `show` prints
  only the summary). The regression probes print `["a","b"]` and `the
  text "hi"` under `--llvm`, `--lto`, `--pgo` and both. `pgo_args`
  reach the training run. A failing training run prints the C
  backend's sentence under both backends, exit 1. No `.profraw`
  leaked into the working directory.
- Bench (`roy bench --llvm`, three Phase C runs, ~25s each): LTO is
  within a few percent of plain `--llvm` on most benchmarks across
  runs, with single-run outliers that do not repeat on the same
  benchmark (mapbench +20% in run 1, sieve +24% in run 3) — measurement
  noise on this shared 1.5-CPU machine, not a repeatable regression.
  **PGO wins nowhere on these benchmarks**: slower than `-O2` on fib
  (+6.5% to +10%) and mapbench (+1.8% to +7.9%) in all five runs so
  far (B3's two plus Phase C's three), slower on sieve in two of three
  Phase C runs (up to +11.9%), and within noise on loop. No PGO
  win is claimed anywhere. `bench/RESULTS.md` (C) untouched;
  `bench/RESULTS_LLVM.md` now holds the third Phase C run's numbers.
- Rename intact: 0 `.nv` files outside `.tmp/` (528 remain under
  `.tmp/`, excluded scratch copies per the rename inventory's scope);
  no `nova` in the CLI help or version string; README's only `nova`
  is the intentional `Roy was formerly called Nova.`; version still
  0.38; `roy check` clean on every file touched; `roy api` still 297
  builtins / 118 library functions, 44 commands including `llvm`;
  `roy ci` passes tests (44/0) and doctor (`ready`) and reports the
  same 4 pre-existing intentionally-dirty format fixtures B3 named
  (`bootstrap/bad/bad02.roy`, `bootstrap/bad/bad10.roy`,
  `bootstrap/climatrix/badindent.roy`, `bootstrap/climatrix/dirty.roy`),
  exit 1 from the format gate only.
- Sync verified, not trusted: the `GENLLVM` block in `roy.py`
  matches `roy_llvm_gen.py` after the `# SYNC FROM HERE` cut, and the
  text outside the block differs from the pre-B3 backup only at the
  six documented B3 patch sites (help, `bench_cmd`, doctor,
  `run_tests` forwarding, `test` dispatch, `bench` dispatch).

### Bugs found in Phase C

None in the stage 8 implementation itself: every B1/B2/B3 claim
re-ran and held, except for two wording corrections below, which are
doc fixes, not code fixes. Two pre-existing issues surfaced through
verification and are recorded, not fixed here:

1. **The CLI matrix's `gdb-no-debugger` / `lldb-no-debugger` cases
   are stale** (see the matrix result above): written for a machine
   with no debugger installed, now both sides launch a real debugger
   and differ by temp paths, PIDs, and one trailing newline from the
   self-hosted `phaseb_print_exact`. Follow-up: rename the cases and
   add a norm rule for `roy_dbg_*` paths and PIDs; leave the shared
   print helper alone unless the one-byte difference matters.
2. **The `debugger_cmd` docstring and help text still say a Roy name
   is `b_<name>` in the debugger** (`roy.py:17969-17976`, the long help
   text at `roy.py:15203`, and the `roy gdb` help line). That is true
   for the C path and wrong under `--llvm`, where the name is the plain
   Roy name. Doc nit, left as-is because it is in `roy.py` source and
   Phase C does not edit source for non-blocking nits.

### Corrections made in Phase C (docs only)

- `roy/SPEC.md` §14: the "Known v1 gaps" bullet still said debug is
  C-only, `--lto`/`--pgo` are refused, and `cbrt` does not match C.
  Rewritten to the stage 8 reality (debug/LTO/PGO/cbrt work; what
  remains is parallel `for` serial, LLVM 18 only, no tools in the
  standalone binary).
- `roy/README.md`: the LLVM paragraph carried the same three stale
  v1 claims. Rewritten the same way, and the tools sentence now notes
  `llvm-profdata` for `--pgo`.
- `roy/SPEC.md` §12.8: the LTO sentence claimed `--llvm --lto`
  "times within noise of plain `--llvm` on every benchmark". Softened
  to "within a few percent on most benchmarks across runs" with the
  two one-off outliers named, and added the measured PGO sentence
  (wins nowhere on these benchmarks). The `dist/nova` mention in
  §12.8 is intentional per the rename inventory (the stale binary
  stays) and was left alone.

### Honest remaining gaps (G1-G3 closed this stage)

- **G1 CLOSED** (B1, re-verified this phase). **G2 CLOSED** (B2,
  re-verified this phase, real gdb and lldb sessions). **G3 CLOSED**
  (B3, re-verified this phase).
- **G4 — Parallel `for` is serial under LLVM.** Still open, as
  designed. Now documented in SPEC §14 as the remaining LLVM gap.
- **G5 — Self-hosted CLI keeps `--llvm` Python-only.** Still open,
  as designed. The `cbrt` fix, the DWARF emitter and the PGO driver
  flow are all Python-only and do not change the porting picture;
  `_cbrt_const` needs a Roy-native correctly-rounded cube root if
  `GenLLVM` is ever ported.
- **G6 — `dist/nova` cannot carry the LLVM tools.** Still open
  (coordinator decision). The toolchain is a machine-level install;
  a VM replacement loses it and it must be reinstalled.
- **G7 — Pre-existing checker gap.** Comparing an `int` to a `str`
  with `==` segfaults the generated C. Still open, still unverified
  under LLVM.
- **G8 — `roy_str_is_head` reads 16 bytes before any string.**
  Still open (latent UB, shared runtime). The `-O0` runtime
  workaround still holds; re-verified via the `lines`/`describe`
  probes under `--llvm`, `--lto`, `--pgo` and both.
- **G9 — LLVM 18 only tested.** Still open; this phase re-verified
  against clang/LLVM 18.1.3, gdb 15.1, lldb-18 18.1.3.
- **Follow-up, not started:** `sqrt`/`sin`/etc. have the same shape
  of gap `cbrt` had (gcc folds them, LLVM does not); the constant map
  built in B1 is the reusable half, each builtin needs its own
  correctly-rounded fold and verification. A PGO rebuild shortcut
  reusing an existing keyed profile is flagged, not built (stage 8
  always regenerates, matching C). The hardcoded bench note ("LTO and
  PGO win on some and not on others") overstates PGO for the LLVM
  table, where PGO has won nowhere in five runs; it is shared with
  the C table, so changing it needs a backend-aware note in
  `bench_cmd`, not a doc edit. Bare `llvm-profdata show` prints only
  the profile summary; per-function counts need `--all-functions
  --counts`, which B3's note did not spell out.

## Stage 9: lldb pretty-printers, and PGO actually faster (30 Nov 2026)

Phase A is investigation and fix designs only, in
`stage9-notes-phaseA.md`. Phase B1 ships the lldb pretty-printers,
B2 makes `--llvm --pgo` faster starting with fib; their working
records are `stage9-notes-phaseB1.md` and `stage9-notes-phaseB2.md`.
Phase C is the independent re-verification below; its full record is
`~/workspace/nova-project/stage9-notes-phaseC.md`. Version stays 0.38,
`dist/` was not rebuilt, nothing was pushed to GitHub, and
`~/workspace/roy-launch` was untouched. All Phase C commands ran from
`~/workspace/nova-project/roy/` with `TMPDIR=../.tmp`, LLVM/clang
18.1.3, gdb 15.1, lldb-18 18.1.3. Note: `/usr/bin/time` and `bc` are
not installed in this VM, so Phase C suite wall times are derived
from log-file mtimes, not from `time`.

### What stage 9 changed

- **B1 — lldb pretty-printers.** `_ll_dbg_type`
  (`roy_llvm_gen.py`) no longer erases every non-scalar Roy type to
  an anonymous `DIBasicType "ptr"`: each Roy type now gets a complete
  named empty struct tag (`RoyStr`, `RoyIntArray`, `RoyFloatArray`,
  `RoyStrArray`, `RoyBoolArray`, `RoyRecord` for dict, `RoyVal`,
  plus `RoySet`/`RoyTuple`/`RoyStruct`), wrapped in a pointer type,
  with the whole dependency closure listed in the `DICompileUnit`'s
  `retainedTypes` (patched in `gen()` after the kept pass, not
  predicted in `ll_reset`). New `roy/lldb_roy.py` registers a summary
  and synthetic children per type, so `frame variable` under
  `roy lldb ... --llvm` shows `name "Roy"`, `nums [10, 20, 30]
  (len 3)`, `person {name = "Asha", age = 12}`, `v 42`, and `-P 1`
  expands children. `debugger_cmd` auto-loads it with
  `command script import` as the first line of `cmds.txt`, guarded
  by an `isfile` check (a failed import aborts the rest of the
  script); when the file is missing it prints a note to stderr and
  the session still breaks and runs. `roy.spec` gains
  `('roy/lldb_roy.py', '.')`. The `b_<name>` doc nit is fixed in
  Python `roy.py` (debugger docstring, `AI_CARD`, `LEARN`,
  `AGENTS_MD`), `roy/README.md` and `roy/SPEC.md` §12.8: the C
  backend uses `b_<name>`, `--llvm` uses the plain Roy name.
  Non-debug IR is byte-identical to before the change.
- **B2 — PGO startup-tax fix.** `_llvm_build_pgo` adds
  `-Wl,--as-needed` to both clang driver invocations (gen and use
  steps), before the libraries it governs, and `build_llvm`
  tightens the TLS link-extra check from `"roy_tls_wrap" in c_text`
  (true for every program: the panic stub is always emitted) to
  `"SSL_CTX" in c_text` (present only in the real TLS code, 4
  times; 0 times in stub-only text). The plain `--llvm` path is
  untouched and its binaries are byte-identical. The C backend's
  identical-looking `"roy_tls_wrap" in c` check is untouched, by
  design (gcc already drops the unused libs).

### Phase C verification (all re-run fresh)

- Full suite **44 passed, 0 failed** in all five configurations:
  C Python (~47s), generation 2 `royc2` (~63s), `--llvm` (~66s),
  `--llvm --lto` (~67s), `--llvm --pgo` (~130s). Logs
  `.tmp/phase9c/suite_{c,gen2,llvm,llvm_lto,llvm_pgo}.log`.
- Self-host compares at 0 failures: checkgen 159/0 (405s), jsgen
  135/0 (151s), ktgen 136/0 (147s); drivers freshly compiled with
  `royc2` this phase (55/64/74s). The six `llvm_*.roy` tests are
  PASS in all three.
- CLI matrix: **206 PASS, 13 DIFF, 27 XDIFF** (246 cases; stage 8
  was 217/2/27). The XDIFF set is byte-identical to stage 8's.
  The 2 known DIFFs are `gdb-no-debugger` / `lldb-no-debugger`
  (real debuggers now installed; temp paths, PIDs, one trailing
  newline). The 11 new DIFFs are one root cause, a stage 9
  regression: B1's `b_<name>` doc fix was made in Python `roy.py`
  only and never ported to the self-hosted Roy side, so
  `roy/bootstrap/phaseb_data.roy` still carries the old wording
  at lines 181 (LEARN/prompt), 521 (AGENTS_MD) and 1682
  (debugger docstring text), and Python vs self-hosted output
  differs by exactly that line on `prompt`, `prompt-json`,
  `agents`, `agents-json`, `agents-out`, `agents-out-exists`,
  `agents-out-force`, `project`, `project-json`, `agent-prompt`
  (agent `{"cmd":"prompt"}`) and `agent-agents` (agent
  `{"cmd":"agents"}`). Fix: apply the same wording to those
  three sites in `phaseb_data.roy` and re-run the matrix.
- Examples: 25 match, 4 differ, 0 timeout-both, same shape as
  stage 8: `ccfweb.roy`, `roysite.roy`, `webapp.roy` (servers;
  the C run timed out as a still-running server and its `prog`
  grandchild kept the port bound, so the LLVM run failed to
  bind) and `concurrency.roy` (wall-clock times). Leftover
  listeners were killed by exact PID; ports 18080-18082 free.
- Doctor: `status ready`, LLVM row `ok` in prose and JSON
  (`llvm-profdata` present, LLVM 18.1.3). `roy check` clean on
  every file touched by stage 9. GENLLVM block in `roy.py`
  matches `roy_llvm_gen.py` after the sync cut (re-running
  `sync_llvm_gen.py` changes nothing, md5 unchanged).
- lldb (real sessions, auto-load, no manual import): `dbg_all.roy`
  line 12 shows `name "Roy"`, `nums [10, 20, 30] (len 3)`,
  `fs [1.5, 2.5] (len 2)`, `words list (len 2)`, `person {name =
  "Asha", age = 12}`, `v 42`; `-P 1` expands children.
  `dbg_arrays.roy` line 7 shows `ws ["Asha", "Ravi"] (len 2)`,
  `bs [true, false] (len 2)`. `dbg_kinds.roy` line 7 shows `s set`,
  `t tuple`, `d {x = 3}`, `pt struct Point`. `FindTypes` finds
  each named type (1 each in `dbg_all.roy`; in `dbg_arrays.roy`
  `RoyStr` is 1 even though no `str` variable exists, proving
  the `retainedTypes` closure). Missing-printer case: note on
  stderr, session still breaks and runs, values opaque named
  pointers; printer restored. Plain `lldb-18` with a manual
  `command script import` shows the same summaries. gdb still
  works: breakpoint, `print name` is `(struct RoyStr *)`,
  `ptype` shows the named empty struct, `info locals` lists
  all six variables, program prints `Roy 10 1.5 Ravi 12`.
- PGO readelf: all four bench `--llvm --pgo` binaries need
  `libc.so.6` only (no libssl/libcrypto), same as the o2
  binaries. A real https program under `--llvm --pgo` still
  needs `libssl.so.3` and prints `200`; a sqlite program still
  needs `libsqlite3.so.0` and prints `storage ok`. `--llvm
  --lto --pgo` builds, needs libc only, prints `55` / `0 1 6765`.
  PGO binary sizes unchanged by the fix (fib 128864 vs o2
  128024, the +840 clang-driver `.got.plt` artifact).
- PGO bench, interleaved 15-run timing (every run reported in
  the Phase C notes, not just the best): fib32 PGO best 12.91
  vs o2 13.23 ms, median 13.10 vs 13.38; fib38 (alternating
  order) PGO best 205.25 vs 209.17 ms, median 208.27 vs 213.07;
  loop PGO best 229.70 vs 245.29 ms, median 231.82 vs 247.48
  (about -6%); sieve PGO best 50.45 vs 51.01, median 53.54 vs
  56.59 (small, noisy win); mapbench flat (best 451.30 vs
  454.02, median 478.60 vs 482.75, within noise). The trivial
  program's PGO tax is gone (median 1.92 vs o2 2.05 ms; pre-fix
  PGO doubled it). `roy bench --llvm` best-of-3 (3 runs) agrees
  in direction but is too noisy at 13 ms to settle fib on its
  own (fib PGO best in 1 of 3 runs, tied in 1, worst in 1).
  SPEC §12.8's "PGO wins nowhere" sentence was therefore wrong
  and was rewritten in Phase C to these measured numbers; the
  README carries no such sentence, so it needed no change. The
  LLVM-vs-C baseline gap stands (fib38 LLVM PGO ~205 ms vs C o2
  ~129 ms): PGO no longer loses on fib, it does not close the
  codegen gap.

### Honest remaining gaps (stage 9)

- **CLI matrix regression (new in stage 9, § above).** The
  `b_<name>` doc fix was not ported to `phaseb_data.roy`
  (lines 181, 521, 1682); 11 matrix cases DIFF until it is.
- **gdb pretty-printer (still open).** gdb shows named pointers
  (`(struct RoyStr *) 0x...`), not values. Needs its own Python
  printer and the same guarded auto-load in `debugger_cmd`'s
  gdb branch.
- **PyInstaller onefile bundle lookup unproven.** `roy.spec`
  lists the printer, but `dist/` was not rebuilt, so the
  `_MEIPASS` lookup is unverified in the shipped binary.
- **`frame variable ws[0]` indexing (still open).** Phase C
  re-probed: it now shows `(RoyStrArray) ws[0] = {}` instead of
  Phase A's "failed to use pointer as array", but still not the
  element value `"Asha"`. Summary plus `-P 1` children remain
  the working view.
- **val holding a set/tuple/struct shows kind only.** No
  children expand for kinds 7/8/9 by design; records and lists
  do expand.
- **mapbench flat, sieve noisy.** No PGO win is claimed on
  either; mapbench bests tie and sieve swings 47-81 ms on both
  binaries.
- **Backup collision (recorded, not repaired).** The surviving
  `*.bak0.38-stage9` pair is post-B2 (has `-Wl,--as-needed` x4
  and the `SSL_CTX` check in both files) and pre-B1 (no DWARF
  `RoyStr` names in `roy_llvm_gen.py.bak`); its md5s match B1's
  record (`6fba823f…` / `5483fece…`), not B2's pre-edit pair
  (`697d888a…` / `2e8618cdd…`), which B1 overwrote. The last
  pre-stage-9 reference is the `*.bak0.38-stage8-phaseB3` pair
  (`7b0f09aa…` / `34fb1cc5…`). No backup was deleted. Future
  concurrent phases need distinct backup names.
- Earlier gaps carry over unchanged: G4 parallel `for` serial
  under LLVM, G5 self-hosted CLI keeps `--llvm` Python-only,
  G6 `dist/nova` cannot carry the LLVM tools, G7 int/str `==`
  segfault, G8 `roy_str_is_head` 16-byte pre-read, G9 LLVM 18
  only tested. The hardcoded bench note in `roy.py` ("LTO and
  PGO win on some and not on others", line ~18681) is shared
  with the C table, so it was left alone; it now understates
  the LLVM table slightly, since PGO does win on fib and loop.

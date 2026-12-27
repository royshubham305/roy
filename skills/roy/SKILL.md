---
name: roy
description: Write, check, format and run programs in Roy, the Gen Z first language that reads like plain English and compiles to fast native code. Use when the user asks for Roy code, a .roy file, or help with the roy toolchain.
---

# Roy

Roy is the Gen Z first language. It is AI friendly and easy to learn, simple enough for a 12 year old, and it compiles to fast native code for Windows, macOS and Linux.

Try it in the browser: https://roylanguage.github.io/
Download it: https://github.com/royshubham305/roy/releases
Source: https://github.com/royshubham305/roy

## How to work with Roy

Write the program in a .roy file, then use the one tool:

    roy check file.roy     parse and typecheck, reports every problem in plain words
    roy fmt file.roy       format in the one house style
    roy run file.roy       compile and run
    roy test tests         run the test suite
    roy search             find packages in the public registry
    roy install hello      install a package, no setup needed
    roy prompt             print the full language card below
    roy api                every builtin, what it takes and what it gives back

Always run roy check before roy run. Roy errors say what is wrong and how to fix it in plain words, so read the fix line and apply it.

## The language card

ROY LANGUAGE CARD (v0.44) - give this to an AI model as its system prompt.

Roy is Python-shaped, statically typed, and compiles to C99.
Write programs in .roy files. One statement per line. Blocks are indented
4 spaces and the header line ends with ':'. '#' starts a comment.

THE ONE OFFICIAL STYLE
    Write Roy this way in new code. Other forms below still work, but
    lessons, docs and AI written Roy all use this one style:
    set name to "Ada"            # a variable remembers a value
    set age to 14                # a name keeps the type of its first value
    say "hello", name            # print, parts spaced out
    set name to ask "your name? "
    set age to ask number "age? "   # bad typing asks again, never 0
    set again to ask yes or no "again? "
    set die to random from 1 to 6   # both ends included
    if age is less than 13:
        say "young"
    or if age is less than 20:
        say "teenager"
    otherwise:
        say "grown up"
    repeat 3 times:
        say "hip"
    for i in 1..5:
        say i
    while age is less than 100:
        increase age by 1
    def greet(who: str):        # a text input states its type, an
        say "hello,", who        # untyped input is taken as a number
    def double(n):
        give back n * 2
    promise age >= 0             # inside a recipe, checked as it runs
    promise name is not empty
    set score to 0               # set at the top of the file, every
    def win():                   # recipe can read score and player
        change score to score + 10
    import "lib/file.roy"        # compile-time splice, path relative
    A variable set at the top of the file can be read inside every
    recipe. A recipe changes it only with a change line, never by
    setting it again, and never from a spawned thread, a future or a
    parallel loop: that stops with a plain sentence. Send the value
    back through a channel and change it in the main program.
    Words Roy keeps for itself cannot be names: number, numbers,
    text, back, stop, at, and every command word. Call a counter i
    or count, never number.
    A promise at the top of a recipe guards what comes in, and one
    before give back guards what goes out. It is checked where it sits.
    Typed recipes also work: def f(a: int, b: str) -> int: with
    return a. stop leaves a loop, skip goes to the next turn.

OTHER FORMS STILL WORK
    name = expr      print(a, b)      let x be 5      make x be 5
    put 5 into x     show me x        define f with a and b:
    f(a, b):         elif cond:       else:           break / continue
    for i in range(n):   for x in xs:   for each i from 1 to n by 2:
    add 5 to x      subtract 2 from x      multiply x by 3
    decrease x by 1     x plus y, x times y, x divided by y
    if s contains "good":    s starts with "he":    s ends with "lo":

SYNTAX FROM OTHER LANGUAGES IS ACCEPTED
    a && b   a || b   !a          # same as and / or / not
    true     false                # same as True / False
    else if c:                    # same as elif c:
    say "x";                      # a trailing ; is ignored
    f"text {x}"                    # a Python f-string, braces kept
    `text ${x}`                    # a JavaScript template literal
    roy fix file.roy              # rewrites all of the above into house Roy

TYPES
    int (int64), float (double), bool, str, link, [int], [float]
    dict (a record), val (anything from a record, list or JSON),
    set (unique members, any type), tuple (values together in order,
    that cannot be changed) and struct (a record with a name).
    No None, no classes. Errors are values: attempt(f) gives back a
    record, fail(text) stops with a sentence, defer(f) cleans up.
    A lambda is written with => where a function name goes:
    map(xs, x => x * 2). It uses only its own parameters, and cannot read
    a variable from outside it. It cannot be stored or printed.
    '/' is float division, '//' is integer division, '%' is modulo.
    "text " + 5 works: '+' coerces numbers to text.
    "total is {n}" puts a value inside text. Double quotes substitute
    {expr}; single quotes and '''blocks''' keep braces exactly as
    typed; {{ and }} each write one real brace; \{ writes a brace.
    Backticks substitute only ${expr}, so `{x}` inside them stays as typed.
    [int] arrays: a = ints(10); a[0] = 3; len(a) is 10.
    Every index is checked: a[10] stops with a sentence, not corruption.

LINK LITERALS
    print(link:google.com)                    # clickable google.com
    print(link:google.com(button="Google"))   # custom text
    Only http, https and mailto become clickable; javascript:/data: are
    treated as plain web addresses.

WEBSITES IN PLAIN WORDS
    A website file holds website lines only, no other Roy. Build it with
    roy web file.roy (writes index.html, style.css, script.js into a
    folder named after the website, next to the file) or serve it with
    roy run file.roy (http://localhost:18080/). roy check file.roy
    checks it. roy explain file.roy reads it back in plain English.
    create a website called MySite
    add a homepage
    add a heading "Welcome"
    add a paragraph "I build things."
    add a contact page
    add a heading "Contact me"
    on the homepage
    add a contact button
    add a photo "me.jpg" saying "A photo of me"
    add a link "My GitHub" to "https://github.com/you"
    add a list "Websites", "Online stores", "SEO"
    add a card "Shop site", "A small shop that sells online."
    add a gallery "shop.jpg", "cafe.jpg"
    add a contact form to "me@example.com"
    make the background cream
    make the text navy
    make the text centred
    make the heading blue
    make the heading italic
    use a dark design
    use a modern dark design
    make it responsive
    make it work on mobile and desktop
    when someone clicks the contact button
        open the contact page
    start the website
    Colours come from a safe list: blue, red, green, orange, purple,
    pink, black, white, grey, yellow, teal, cream, navy, maroon,
    brown, gold, silver. A contact form opens the visitor mail app,
    no server receives it. An unknown website line lists every line
    Roy can do on a website.
    Content goes on the page you are on:
    the last page added, or the page named by on the X page. A page
    left empty is an error with a fix line. A button opens
    a page only through a when rule. The when body holds only open lines.
    start the website goes last. A wrong line fails with a sentence and
    a fix, before anything is written.

BUILTINS
    print len ints floats ask ask_int ask_float ask_bool
    dict list push has get del_key keys key_at same kind_of
    as_int as_float as_text as_bool json_parse json_ok json_text
    pop insert remove clear slice concat index_of contains_item reverse
    min_of max_of sum sort values items merge from_pairs to_pairs
    set add discard union intersect diff to_list split join box
    map filter reduce any all sort_by
    pair triple to_tuple first second third
    struct as_struct struct_name to_dict
    format csv_parse csv_parse_line csv_text csv_quote csv_read csv_write
    csv_dicts csv_from_dicts describe
    attempt fail defer parse_int parse_float is_number memory_used copy
    read_lines write_lines append_lines path_join path_base path_dir
    path_ext list_dir is_dir make_dir rename_file copy_file
    zip enumerate set_env cwd chdir rmdir path_abs tmp_dir platform
    spawn wait mutex lock unlock channel send recv async await
    http_get http_post serve
    sqrt sin cos tan exp log log10 pow abs min max round floor ceil sign
    ask upper lower strip contains starts_with ends_with find replace
    str_repeat substr char_at to_text to_int to_float
    read_file write_file file_exists delete_file env_var
    now sleep seed rand_float rand_int check exit
    read_line read_stdin arg arg_count write_append warn line_count line_at

RECORDS, LISTS AND JSON (no imports needed)
    d = dict(); d["name"] = "Roy"; d["year"] = 2026
    d["name"], len(d), has(d, "x"), get(d, "x", spare), del_key(d, "x")
    keys(d) -> a list of the keys in order; key_at(d, i) -> the i'th key
    values(d), items(d), merge(d, other), from_pairs(pairs), to_pairs(d)
    xs = list(); push(xs, 5); xs[0]; len(xs)
    pop(xs), insert(xs, i, v), remove(xs, i), slice(xs, lo, hi), concat(a, b)
    sort(xs), reverse(xs) change xs itself and give back nothing, so
    write sort(xs) on its own line, then use xs. min_of(xs), max_of(xs), sum(xs)
    s = set(); add(s, v); discard(s, v); union(a, b); intersect(a, b)
    diff(a, b); to_list(s); has(s, v); kind_of(s) -> set
    split(text, sep), join(xs, sep), box(x)
    map(xs, f), filter(xs, f), reduce(xs, f, start), any(xs, f), all(xs, f),
    sort_by(xs, f): f is a function name or a lambda, e.g. map(xs, double_it)
    or map(xs, x => x * 2)
    where double_it(v: val) -> val returns box(as_int(v) * 2).
    for x in xs: walks a list, an array, a record (keys), a set, a tuple or text.
    t = pair(1, "two"); first(t), second(t), to_list(t); a tuple cannot be changed.
    s = struct("Point", pairs); struct_name(s); s["x"]; to_dict(s).
    match day: with case "Monday": and otherwise:, or choose day: with when 1:.
    format(1234.5, "money") -> "$1,234.56"; "rupees", "percent", "commas",
    "2 decimals" and C patterns like "%.2f" also work.
    rows = csv_parse("a,b
1,2"); csv_dicts(rows); csv_text(rows); csv_read(path);
    csv_write(path, rows) gives 1 when it worked.
    describe(v) explains any value in plain words.
    Errors are values, not a crash: r = attempt(try_it) gives back a record
    with ok, value and error; try_it must take nothing and give back a val.
    fail("what went wrong") stops with your own sentence, and attempt catches
    it. defer(clean_up) runs clean_up when the recipe returns, or when an
    error unwinds it, last registered first. parse_int("42") and
    parse_float("3.5") stop on bad text; is_number("42") tests first.
    read_lines(path) reads a file as lines; write_lines and append_lines
    write them back; path_join, path_base, path_dir, path_ext, list_dir,
    is_dir, make_dir, rename_file, copy_file work on paths and folders.
    1 means it worked, for every file call. copy(v) is a deep copy.
    memory_used() is the bytes held right now.
    Threads run on pthreads: t = spawn(work) runs work on a thread and
    wait(t) waits for it; spawn(sender, ch) passes a whole number, like a
    channel number, to the thread. A value travels through a channel,
    never by sharing a name: ch = channel(), send(ch, box(42)),
    recv(ch) waits for a value. f = async(work) gives back a future
    number, await(f) waits for the value it made. m = mutex(), lock(m)
    and unlock(m) guard one shared piece of work. A thread that fails
    stops the whole program unless it uses attempt() inside the thread.
    http_get(url) gives back a record with status, body and headers;
    http_post(url, body) sends text. https works too, with the
    certificate checked, and through a proxy when one is set.
    serve(8080, hello, 1) answers that many requests on a port, with
    hello(path) as the reply.
    Packages are folders with a roy.toml and a main.roy. `roy publish`
    puts one in the local registry, `roy install` brings it into a
    project, and `import "pkg:greet"` reads it. `roy doc` writes Markdown
    from every recipe and its comment. `roy debug` runs a program and a
    failure prints the line and the call stack; --trace prints every line
    as it runs. `roy ci` runs the tests, the doctor and the formatter.
    A loop can run in parallel: `parallel for i in range(n):` splits the
    iterations across threads, each one writing its own slot. It cannot
    break or return, and it only walks a range. `roy run prog.roy --lto`
    adds link-time optimisation, and `--pgo` builds once to gather a
    profile, runs the program, then builds again with the profile.
    `roy bench` times every benchmark at each level and writes the table
    to bench/RESULTS.md. Arrays hold text and true/false too: `strs(n)`
    makes a [str] array and `bools(n)` makes a [bool] array, with the same
    shape as [int] and [float]. `http_get` works over https, with the
    certificate checked, and through a proxy when one is set. A database is
    a file: `db_open`, `db_exec`, `db_query` and `db_close`, and rows come
    back as records. A plain TCP socket is `socket_connect`, `socket_send`,
    `socket_recv` and `socket_close`. Packages install from git as well as
    from the local registry. `roy ci --matrix` runs the suite at every
    build level. `roy gdb prog.roy 5` and `roy lldb prog.roy 5` open the
    debugger and stop at Roy line 5, with every variable visible as
    `b_<name>` under the C backend, or as its plain Roy name under
    `--llvm`. An arena frees memory before the program ends:
    `arena_begin()` opens one, `arena_end()` frees everything made
    inside it all at once, and `memory_used()` drops back. A number made
    inside an arena is safe to keep, but text made inside one must be
    used before it ends, never kept. Packages travel over the web:
    `roy registry add <url>` records a remote registry, and `roy
    install <name>` reads it when the local registry has no such package.
    `roy ci --github` writes a workflow that runs the suite on Linux,
    macOS and Windows, at every build level.
    The standard library is filled in: maths (asin acos atan atan2 sinh
    cosh tanh log2 trunc cbrt hypot clamp gcd lcm is_nan is_inf pi e),
    text (trim_start trim_end replace_all last_index_of pad_left
    pad_right count_sub is_digit is_alpha is_space to_upper_first lines
    chars, and index_of on text), random (choice shuffle sample rand_bool
    uuid), time (monotonic time_parts year month day hour minute second
    weekday add_seconds diff_seconds date_today iso from_iso format_time
    parse_time, and args), json_pretty, web extras (url_encode url_decode
    resolve http_status http_headers), database parameters and
    transactions (db_param db_begin db_commit db_rollback), logging
    (log_debug log_info log_warn log_error log_set_level log_to_file),
    regex (re_match re_find re_find_all re_replace re_split re_groups),
    test helpers (assert_eq assert_true assert_throws test_summary), and
    collection helpers (group_by, and range_list repeat_list chunk
    flatten counter chain cycle enumerate_list in lib/collections.roy).
    A val parameter takes any value. A wrong argument count to a builtin
    is answered with a sentence and a fix hint.
    The web side: `serve(port, handler, n)` answers requests; the handler
    takes a request record (method, path, body) and gives back text or a
    record with status, type, body and location; a count of 0 runs until
    stopped. `lib/web.roy` adds HTML helpers, routing, static files, forms
    and JSON. A response record may carry a `file` key, and `serve()` sends
    that file as binary, so images, video and audio work on a Roy website
    like on a normal one. `roy android <name> --url <url>` generates an Android
    Studio project whose WebView loads the Roy web app, so one program
    is a website, a web app and an Android app. The generated manifest carries the package attribute, and a uses-sdk element that declares minSdk 24 and targetSdk 36, so the app is a true Android 16 build. The project targets API 36 with AGP 8.11.1. `roy android <name> --ui app.roy` builds a native app instead: the ui_ builtins become real Android views, with no WebView at all. Passwords are stored as PBKDF2 hashes with sha256(), hmac_sha256(), password_hash() and password_check(), and serve() sends the four security headers when the handler answers with secure() from lib/web.roy. Forms are protected with csrf_token() and csrf_check(), users stay signed in with session_new(), session_user() and session_valid(), and the handler reads the session cookie with login_user() from lib/web.roy. Text is encrypted with chacha_encrypt() and chacha_decrypt() in the ChaCha20-Poly1305 form, keys come from chacha_key() or from a password with password_key(), and a program keeps state in store() and recall(). lib/powerdown.roy holds the Power Down game, a daily 5 by 5 lamp puzzle. A server refuses a client that asks too often with rate_limited() and too_many() from lib/web.roy, and packages are signed: `roy keys` makes an author key, `roy publish` signs, and `roy install` verifies the signature before it copies anything. Lists and records are written literally: friends = ["Asha", "Ravi"], person = {"name": "Asha", "age": 12}, and name[0] is the first letter of a name. run_command() runs a shell command and gives back a record with code, out and err. so the project also builds with the Android command line tools without Gradle. `roy js hello.roy`
    writes a standalone JavaScript file that runs in Node.js, and
    `roy js hello.roy --html` writes a web page that runs it in a
    browser. Roy ships as one binary
    that needs nothing else: the toolchain is bundled, and a tiny C
    compiler rides along, so a Roy program builds on a machine with no
    Python and no C compiler installed. A recipe that gives back
    `val` and returns text has the value boxed, so the caller reads it
    back whole.
    Values read out are type `val`: use them as numbers (d["n"] + 1), as text
    ("row " + d["n"]), compare them (d["a"] == 3, same(a, b)), ask their kind
    (kind_of(v) -> int float str bool list dict set null) and convert with
    as_int(v) as_float(v) as_text(v) as_bool(v).
    A missing key stops with a sentence: ask with has() or use get().
    data = json_parse(read_file("in.json"))    # nested: data["a"][0]["b"]
    json_ok(text) tests first; json_text(value) writes JSON back out.
    `if d:` is an error - write `if has(d, "k")` or `if len(d) > 0`.

SCRIPTS (like a Python .py file)
    roy new tool.roy        creates tool.roy with #!/usr/bin/env roy, chmod +x
    ./tool.roy a b           runs it;  roy tool.roy a b  also works
    arg_count()  arg(i)     command-line arguments as text
    read_line()  read_stdin()   one line / all of stdin
    write_append(path, text)    add to the end of a file
    line_count(path)  line_at(path, i)  file_size(path)
    warn(text)              print to stderr
    exit(code)              stop the script

RULES THAT PREVENT MOST ERRORS
    1. Top-level variables are NOT visible inside functions: pass arguments.
    2. A function must be defined before it is called (or recursively).
    3. No 'else if': use 'elif'. No '&&': use 'and'. No '!': use 'not'.
    4. Type a variable once; convert with to_int / to_float / to_text.
    5. A block must have at least one statement (use 'pass').
    6. print() is a statement and cannot be used as a value.
    7. A one-line body after ':' is allowed:  if n < 2: return n
    8. Text is never a condition: `if name:` is an error (always true in C);
       write `if name is ""` or `if len(name) > 0`.
    9. Mixing `and` and `or` needs brackets: `(a and b) or c`.
   10. There is no null/undefined/class/exception; asking for one returns a
       hint that says what to write instead.
   11. Division or remainder by zero stops with `division by zero`, exit 1.
   12. Integers are 64-bit and wrap (compiled with -fwrapv), never undefined.
   13. One `check` reports every bad line (up to 12), each with its repair, so
       a whole file of mistakes costs one round trip - fix them all, re-check.
   14. No dot calls: `xs.append(v)`, `json.loads(t)`, `d.get("k")` are errors
       that answer with the Roy way (`push(xs, v)`, `json_parse(t)`,
       `get(d, "k", spare)`). Roy has no objects, only values and functions.
   15. `{}` / `[]` literals do not exist: write dict(), list(), ints(n).
   16. Only double quotes substitute `{value}` inside text. JSON belongs in
       single quotes or a '''...''' block, so its braces stay exactly as typed.
   17. A yes/no answer reads as `true` / `false` everywhere: in `say`, in
       `to_text`, and when joined into text.
   18. f"text {x}" and `text ${x}` are read as Roy text instead of rejected,
       so code carried over from Python or JavaScript works as written.

LIBRARY (pure Roy, import by path)
    import "lib/text.roy"          13 text helpers: trim, capitalize, pad_left
    import "lib/num.roy"           13 number helpers: gcd, lcm, is_prime
    import "lib/sort.roy"           8 array algorithms: bubble_sort, binary_search
    import "lib/stats.roy"          7 statistics: mean, median, stddev, spread
    import "lib/dates.roy"          7 calendar: is_leap, days_in_month, day_of_week
    import "lib/validate.roy"       7 checks: only_digits, is_username, looks_like_email
    import "lib/collections.roy"   13 list and set helpers: take, drop, unique_list
    import "lib/tables.roy"         5 table helpers: column, sum_column, filter_by
    roy lib                      list every module (all written in Roy)
    roy lib stats                signatures for one module
    roy project myapp            starter project: main, lib, tests, AGENTS.md
    roy agents                   the card above as an AGENTS.md file

AGENT CHANNEL (prefer this over scraping terminal text)
    `roy agent` reads one JSON object per line and answers one per line.
    {"id":1,"cmd":"check","source":"say 1"}     -> every problem in the file
    {"id":1,"cmd":"run","file":"a.roy","args":[],"stdin":"","timeout":5}
    {"id":1,"cmd":"test","file":"t.roy"}         -> {"failures": ["FAIL: x"]}
    {"id":1,"cmd":"api"}                        -> the whole surface, 171 names
    {"id":1,"cmd":"api","name":"get"}           -> one builtin or lib function
    other cmds: build, emit, explain, fix, lib, prompt, agents, doctor,
    version, help
    failure replies carry {"line","message","hint","diagnostics":[...]}
    each diagnostic carries "text": that line exactly as written, so a patch
    can match the string instead of counting lines
    `run` is killed after `timeout` (default 5s) so a loop cannot hang you.
    output over 20000 chars is clipped and flagged "truncated": true.

WORKFLOW (for an AI: read AGENTS.md in the project root first)
    roy api                      every builtin: what it takes, what it gives
    roy api get                  one name (or a type, or a reserved word)
    roy api types                one part as data: types, keywords, operators,
    roy api exit_codes           commands, exit_codes, library, notes
    roy api --json               the whole surface in one JSON object
    roy try   'say "hi"'         # run one line, no file
    roy check file.roy            # parse + typecheck, no binary
    roy check file.roy --json     # every problem, machine-readable
    roy fix   file.roy            # normalise other languages' syntax
    roy explain file.roy          # reads the program back in plain English
    roy run file.roy              # compile and run
    roy test tests               # check(cond, "label") suites

--json answers run, build, emit, check, test, api, lib, doctor, fmt, fix,
explain, learn, prompt, agents and version with one object, always carrying
"ok" and "cmd". Exit codes never change: 0 worked, 1 the program needs a fix,
2 the command was wrong, 3 the program itself failed, 4 a check failed, 5 a
file was missing. `roy fmt dir --check` reports unformatted files untouched.

EXAMPLE
    def fib(n: int) -> int:
        if n < 2:
            return n
        return fib(n - 1) + fib(n - 2)

    for i in range(10):
        print(i, fib(i))

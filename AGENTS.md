# Notes for AI agents

This project may use **Roy**, a small statically typed language that reads
like English and compiles to C99. If a file ends in `.roy`, write Roy - not
Python, not JavaScript.

## The toolchain

Everything is one file: `roy.py` (lexer, parser, type inference, C codegen,
CLI). roy.py is the official source. The bootstrap copy is paused, new
features land in roy.py first and mirroring waits. Split plan: SPLIT_PLAN.md. The `roy` wrapper runs it. No packages, no build system. It ships as
one standalone binary that needs nothing else: the toolchain is bundled with
PyInstaller, so running `roy` needs no Python, and a tiny C compiler
(TinyCC) rides along in `bin/`, so building a program needs no `cc`, no gcc
and no clang either. When a full compiler is present it is used first;
otherwise the bundled TinyCC builds it. `ROY_CC` forces one.

    roy run file.roy          compile and run
    roy check file.roy        parse + typecheck only, reports every problem
    roy check file.roy --json diagnostics as JSON
    roy api                  every builtin: what it takes, what it gives back
    roy api get              one name - a builtin, a lib function, a type or a
                              reserved word; `roy api keywords` lists a whole
                              section (types, operators, commands, exit_codes)
    roy api --json           the whole surface as one JSON object
    roy test tests           run every tests/*.roy suite (check(...) calls)
    roy emit file.roy         print the generated C
    roy js file.roy           write JavaScript for the program (Node.js)
    roy js file.roy --html    write a web page that runs it in a browser
    roy explain file.roy      read the program back in plain English
    roy prompt               the whole language card in one screen
    roy agents               this file
    roy agent                JSON-lines protocol, one object in / one out

## Shape of a Roy program

    set name to expr              one statement per line, blocks indent 4
    say a, b                      commas print side by side
    One official style for new code: say, set x to v, def f():,
    give back. Other forms (print, x = v, make, put) still work.
    A variable set at the top of the file is readable in every
    recipe; change it there only with: change score to score + 10.
    Never change a top level variable from a thread.
    if cond: body on one line     or a block after ':'
    while cond:
    for i in range(n):            also range(a, b), range(a, b, step), 1..n
    def f(a: int, b: str) -> str:
        return a + b
    import "lib/text.roy"          compile-time splice, path relative to the file

Types: `int` (int64), `float` (double), `bool`, `str`, `link`, `[int]`,
`[float]`, `dict` (a record), `val` (anything read out of a record, list or
JSON), `set` (unique members, any type), `tuple` (values together in order,
that cannot be changed), `struct` (a record with a name). A name keeps the type of its first value; convert with `to_int`,
`to_float`, `to_text`.

    say "hello {name}"          double quotes put a value inside text
    say 'a {"json": 1}'         single quotes keep braces exactly as typed
    say "{{ and }}"             {{ and }} each write one real brace
    say f"a {n}"                a Python f-string means the same text
    say `a ${n}`                a JS template literal means the same text
    say ready                   a bool reads as true / false everywhere

Anything can sit between the braces - a name, a call, a sum, a comparison:
`say "{len(xs)} items, {total / count}"`. Inside backticks only `${value}`
fills in, so `` `a {b} c` `` keeps its braces, exactly as in JavaScript.

## Records, lists and JSON (built in, no import)

    d = dict()
    d["name"] = "Roy"            text key on a record
    d["name"], len(d), has(d, "x")
    get(d, "x", spare)            never stops when the key is missing
    del_key(d, "x")               keys(d), key_at(d, i) to walk it
    xs = list(); push(xs, 5)      lists grow and hold mixed values
    friends = ["Asha", "Ravi"]    the same list, written literally
    person = {"name": "Asha"}     the same record, written literally
    name[0]                       the first letter of a name
    pop(xs), insert(xs, i, v), remove(xs, i), slice(xs, lo, hi), concat(a, b)
    sort(xs), reverse(xs), min_of(xs), max_of(xs), sum(xs), index_of(xs, v)
    values(d), items(d), merge(d, other), from_pairs(pairs), to_pairs(d)
    s = set(); add(s, v)          sets hold unique members, any type
    union(a, b), intersect(a, b), diff(a, b), to_list(s), has(s, v)
    split(text, sep), join(xs, sep), box(x)
    for x in xs:                  walk a list, an array, a record (keys),
                                  a set or text
    map(xs, f), filter(xs, f)     f is a function name or a lambda:
                                  map(xs, x => x * 2) works too
                                  def double_it(v: val) -> val:
                                      return box(as_int(v) * 2)
                                  then map(xs, double_it). reduce, any, all
                                  and sort_by work the same way.
    t = pair(1, "two")          first(t), second(t), to_list(t); a tuple
                                  cannot be changed, use to_list(t) first
    s = struct("Point", pairs)  struct_name(s), s["x"], to_dict(s); or name
                                  a record with as_struct(d, "Point")
    match day:                  case "Monday":, case "Saturday", "Sunday":,
                                  otherwise:; choose / when read the same way
    format(1234.5, "money")     "money", "rupees", "percent", "commas",
                                  "2 decimals", or a C pattern like "%.2f"
    rows = csv_parse(text)      csv_dicts(rows), csv_text(rows), csv_read,
                                  csv_write(path, rows); describe(v) explains
                                  any value in plain words
    r = attempt(try_it)         ok, value, error in a record; try_it takes
                                  nothing and gives back a val
    fail("what went wrong")     stops with that sentence; attempt catches it
    defer(clean_up)             runs when the recipe returns, or when an
                                  error unwinds it, last registered first
    parse_int("42"), is_number("42"), copy(v), memory_used()
    read_lines(path)            write_lines, append_lines; path_join,
                                  path_base, path_dir, path_ext, list_dir,
                                  is_dir, make_dir, rename_file, copy_file;
                                  1 means it worked, for every file call
    zip(xs, ys), enumerate(xs)  pairs of items; enumerate counts from 0
    set_env(k, v), cwd(), chdir(p), rmdir(p), path_abs(p), tmp_dir(),
                                  platform() -> linux, mac or windows
    run_command(cmd)              run a shell command, and read back
                                  its exit code, output and error text
    format(ts, "date")          "date", "time" and "datetime" read a
                                  timestamp from now()
    t = spawn(work)             wait(t); spawn(sender, ch) passes a whole
                                  number, like a channel number
    ch = channel()              send(ch, box(42)); recv(ch) waits
    f = async(work)             await(f) waits for the value it made
    m = mutex()                 lock(m), unlock(m)
    serve(port, hello, n)       hello takes a request record (method,
                                  path, body) and gives back text or a
                                  record with status, type, body, location;
                                  a count of 0 runs until stopped
    roy android <name> --url <url> generate an Android Studio project
                                  whose WebView loads the Roy web app;
                                  --package and --out set the package
                                  and the folder
    roy android <name> --ui app.roy
                                  generate a native Android app instead:
                                  the ui_ builtins become real Android
                                  views, no WebView; --assets holds the
                                  images ui_image() uses
    html_escape page content_type ok ok_type not_found redirect json_out
                                  path_only query_of param_of query_param
                                  form_param static_file file_response
                                  img_tag video_tag audio_tag: the web set,
                                  in lib/web.roy; static_file serves any
                                  file as binary
    sha256 hmac_sha256 password_hash password_check: digests and
                                  password hashing, in the C, JavaScript
                                  and Kotlin targets; security_headers
                                  secure: the four security headers for
                                  serve(), in lib/web.roy
    csrf_token csrf_check session_new session_user session_valid:
                                  signed CSRF and session tokens, in the
                                  C, JavaScript and Kotlin targets;
                                  csrf_field cookie_of set_cookie
                                  login_user: the form and cookie helpers
                                  for them, in lib/web.roy
    chacha_key chacha_encrypt chacha_decrypt password_key:
                                  ChaCha20-Poly1305 encryption, in the
                                  C, JavaScript and Kotlin targets; a key
                                  from a password, in all three
    store recall:                 a value kept under a name for the life
                                  of the program, in the C, JavaScript
                                  and Kotlin targets; recall gives
                                  nothing when nothing was stored
    client_ip rate_limited too_many: the client IP from the request
                                  record, a per IP count in fixed
                                  windows, and the 429 answer, in
                                  lib/web.roy; the count lives in the
                                  store, so no new builtin was needed
    roy keys verify untrust:     make or show the author signing key,
                                  check a package signature without
                                  installing it, forget a trusted key
    map(xs, x => x * 2)         a lambda is a callback only, it uses only
                                  its own parameters, no capture
    import "pkg:greet"          a package in roy_packages/greet/; publish
                                  it with `roy publish`, install it with
                                  `roy install`, list with `roy list`;
                                  publish signs when a key exists, and
                                  install verifies the signature first
    roy doc main.roy            Markdown from every recipe and its comment
    roy debug main.roy          a failure prints the line and call stack;
                                  --trace prints every line as it runs
    roy ci                     tests, doctor and format in one command
    parallel for i in range(n): split the loop across threads; each
                                  iteration writes its own slot, no break
                                  or return, range only
    roy bench                  time every benchmark at each level
    roy run prog.roy --lto      link-time optimisation
    roy run prog.roy --pgo      profile-guided build, two stages
    words = strs(n)             a [str] array; bools(n) makes [bool]
    http_get(url)               https too, with the certificate checked;
                                  through a proxy when one is set
    db = db_open("f.db")        db_exec, db_query, db_close; rows are records
    s = socket_connect(h, p)    socket_send, socket_recv, socket_close
    roy install <git address>  clone a package and install it
    roy ci --matrix            the suite at every build level
    roy gdb prog.roy 5          gdb, stop at Roy line 5; a name is b_<name> (C) or plain (--llvm)
    roy lldb prog.roy 5         lldb, stop at Roy line 5
    arena_begin()               open a scratch arena; arena_end() frees all
                                  of it at once; memory_used() drops back
    roy registry add <url>     a remote registry; roy install reads it
                                  when the local registry has no such package
    roy ci --github            write the workflow that runs the suite on
                                  Linux, macOS and Windows, at every level
    asin acos atan atan2 sinh cosh tanh log2 trunc cbrt hypot clamp gcd lcm
                                  is_nan is_inf pi e: the rest of the maths
    trim_start trim_end replace_all last_index_of pad_left pad_right
                                  count_sub is_digit is_alpha is_space
                                  to_upper_first lines chars: the rest of
                                  the text set; index_of works on text too
    choice shuffle sample rand_bool uuid: the random set, on the same
                                  generator as rand_int, seeded by seed
    monotonic time_parts year month day hour minute second weekday
                                  add_seconds diff_seconds date_today iso
                                  from_iso format_time parse_time args:
                                  time and the program arguments
    json_pretty(v)              JSON with two-space indent
    url_encode url_decode resolve http_status http_headers: web extras;
                                  http_get and http_post also carry headers
    db_param db_begin db_commit db_rollback: bound parameters and
                                  transactions on top of db_open/db_exec
    log_debug log_info log_warn log_error log_set_level log_to_file:
                                  logging, level 1 by default, so debug
                                  stays hidden until log_set_level(0)
    re_match re_find re_find_all re_replace re_split re_groups: POSIX
                                  regex; re_match is a search, anchor it
    assert_eq assert_true assert_throws test_summary: the test helpers;
                                  they count with check and exit 1 on fail
    group_by(xs, f)             items sorted into buckets by the key
                                  recipe; a builtin, because a callback
                                  cannot pass through a user function
    range_list repeat_list chunk flatten counter chain cycle
                                  enumerate_list: in lib/collections.roy
    a[0] = 3                      on a record or a list, [n] stores
    json_parse(text)              nested: data["a"][0]["b"]
    json_ok(text), json_text(value)
    kind_of(v), same(a, b), as_int(v), as_float(v), as_text(v), as_bool(v)

A missing key, a bad index or invalid JSON stops the program with a sentence
and a `fix:` line - that is intended, not a crash to work around. To carry on
instead, run it with attempt(f) and read the record it gives back.

## Rules that keep a program compiling

1. A top-level name is readable inside a recipe. Change it only with change score to score + 10. Pass other values as arguments.
2. Define a function before you call it.
3. `and` / `or` / `not`, not `&&` / `||` / `!` (they are accepted, but `roy fix`
   rewrites them to the house style). `else if` is written `elif`.
4. Text is never a condition. `if name:` is an error; write `if len(name) > 0`.
   A record is never a condition either: write `if has(d, "k")` or `if len(d) > 0`.
5. Mixing `and` and `or` on one line needs brackets.
6. Lists and records are written literally: `friends = ["Asha", "Ravi"]`, `person = {"name": "Asha", "age": 12}`. `[]` is an empty list and `{}` is an empty record, and a trailing comma is fine. A record key must be text. `dict()`, `list()` and `ints(n)` still work.
7. No dot calls. `xs.append(v)`, `json.loads(t)`, `d.get("k")`, `name.upper()`
   are errors that answer with the Roy way.
8. A package is a folder with a `roy.toml` and a `main.roy`. The registry
   is local, in `~/.roy/registry/`, so it works with no network and no
   account. `roy install <name>` takes the latest published version, and
   records it in the project's `roy.toml`. A package name cannot be a
   builtin name, because builtins win.
9. A parallel for splits the iterations across threads, so each
   iteration must write its own slot. Writing to a shared name from two
   iterations is a race, and the toolchain does not check for it. A
   parallel for cannot break or return, and it only walks a range.
10. A `[str]` array holds text and a `[bool]` array holds true/false, with
    the same shape as `[int]` and `[float]`. A wrong value in a slot is a
    compile error. `sum()` is for numbers only, and an array cannot grow
    after it is made; a list holds mixed values when the size changes.
    A socket reply can arrive in more than one read, so read in a loop
    until the whole reply is here or the socket closes. A debug build is
    `-O0 -g`, so it runs slower than a release build.
11. No classes, `null`, `None`. There are no exception classes either:
   errors are values, `attempt(f)` gives back a record, `fail(text)` stops
   with a sentence, `defer(f)` cleans up. Threads exist now (`spawn`,
   `async`, `channel`), but they share nothing: a value travels through a
   channel, never by sharing a name. A lambda is written with `=>` where a
   function name goes, `map(xs, x => x * 2)`, and uses only its own
   parameters; it cannot be stored or printed.
12. `/` is float division, `//` is whole, `%` is remainder; dividing by zero
    stops the program instead of producing garbage.
13. Arrays know their length and every index is checked.
14. Only double quotes substitute `{value}`. Put JSON text in single quotes or
    a `'''...'''` block so its braces stay as written.
15. A `bool` prints as `true` / `false`, the same words the language accepts
    and the same words JSON uses.
16. `f"text {x}"` and `` `text ${x}` `` are read as Roy text, not rejected, so
    code carried from Python or JavaScript works. `f` in front of a quote is
    only ever a prefix - it is never a variable name.
17. A value made inside an arena must not be kept after the arena ends. A
    number is safe, because it is a value, but text, a list, an array or a
    record made inside an arena points at freed memory once `arena_end()`
    has run. Use the value before the arena ends, or make it outside the
    arena. An error that unwinds past an arena frees it, so a recipe
    caught by `attempt()` never leaves an arena open.
18. A `val` parameter takes any value: text, a number, true/false, a list
    or a record. The toolchain boxes the argument into a stored value
    when it is passed. A wrong number of arguments to any builtin is
    answered with a sentence and a fix hint, never a traceback.
19. A recipe that gives back `val` and returns text, a number or true/false
    has the value boxed into a stored value, so the caller reads it back
    whole. The handler for `serve()` takes one request record and gives
    back `val`, so it can answer with plain text or a response record.
    `static_file` serves any file as binary, and refuses a path with `..`
    in it. A response record may carry a `file` key, and `serve()` sends
    that file as binary too, with its size and its type. `roy android`
    writes files only; the APK is built with the Android command line
    tools, which are installed here, and the build script is in rule 22.
    The bundled TinyCC keeps its headers in bin/lib/tcc/include, one
    level deeper than a system install, so build() passes -B for it,
    or it cannot find stddef.h.
20. The generated C carries no header or helper a plain program does not
    use. `<regex.h>` and the regex helpers are only emitted when the
    program calls a `re_` builtin, and the https code is only emitted when
    it calls `http_get` or `http_post`; otherwise stubs that panic stand
    in, because they are never called. The thread-local state goes through
    a `ROY_THREAD` macro, which a TinyCC build defines as empty, because
    TinyCC has no `__thread`. A TinyCC build is a plain build: no OpenMP,
    so a `parallel for` runs in order, no LTO and no PGO, and threads share
    their state. A program that uses regex needs a full C compiler, and
    Roy says so in a sentence instead of a C error. A callback for `any`,
    `all` or `filter` over a `[float]` or `[str]` array returns a bool,
    and the C helper takes an `int64_t` callback, because a `double` or
    `char*` return reads the wrong register or is always truthy, and gave
    the wrong answer. A str callback that returns the text itself is a
    compile error, not a silent wrong answer.
21. Roy also writes JavaScript. `roy js file.roy` writes a standalone
    `.js` file that runs in Node.js, and `roy js file.roy --html` writes
    a web page that runs it in a browser. The JavaScript runtime is
    embedded in `roy.py` as `JS_RUNTIME`, and the generator is the
    `GenJS` class next to the C `Gen` class. Keep `roy/js-runtime.js`
    and `roy_js_gen.py` as the working copies, and run
    `sync_js_runtime.py` after editing either one so the embedded copy
    matches. A server and its client cannot run in the same JavaScript
    process, so `serve()` plus `http_get()` does not work in one
    program; the database builtins run on an in-memory store and are
    not saved to a file. A callback for `any`, `all` or `filter` in
    JavaScript takes a bool, like the C version.
22. The generated Android manifest carries the package attribute, so
    the project builds with the Android command line tools as well as
    with Gradle. The build script is `~/workspace/android-sdk/
    build_apk.sh`: aapt2 compile and link, kotlinc, d8, zipalign,
    apksigner with a debug keystore. Gradle does not run in this
    sandbox, because its daemon talks to its client over a loopback
    socket and the sandbox intercepts loopback TCP from Java
    processes; the command line tools need no socket, so they work.
23. The generated Android project targets Android 16, API 36:
    compileSdk 36 and targetSdk 36 in the build file, AGP 8.11.1,
    and the manifest carries a uses-sdk element that declares
    minSdk 24 and targetSdk 36, because aapt2 link only reads the
    manifest, not the build file. Without the uses-sdk element the
    APK has no targetSdkVersion and Android treats it as API 1.
    The build script takes the API level as its third argument,
    default 36, and uses build-tools 36.0.0 and the android-36
    platform for it.
24. Roy also builds native Android apps. Twelve ui_ builtins
    describe a screen: ui_screen, ui_text, ui_heading, ui_button,
    ui_input, ui_choice, ui_value, ui_card, ui_image, ui_toast,
    ui_open and ui_show. On a computer they print a text preview of
    the screen, so `roy run` shows what the app will show; on
    Android the same calls build real views through RoyUI, and the
    generated dex holds no WebView at all. Fields are kept by name,
    because a button handler cannot see a top level name: open one
    with ui_input("name", "Full name") and read it with
    ui_value("name"). A button takes a zero argument recipe by name.
    The Kotlin runtime is embedded in `roy.py` as `KT_RUNTIME`,
    and the generator is the `GenKt` class next to the C `Gen`
    class. Keep `roy/kotlin-runtime.kt` and `roy_kt_gen.py` as
    the working copies, and run `sync_kt_runtime.py` after editing
    either one so the embedded copy matches. The two sync scripts
    must not cross: sync_js_runtime.py stops at `KT_RUNTIME`, and
    sync_kt_runtime.py stops at `class Gen:`, or one wipes the
    other block out of roy.py. The infer() return type table is a
    third registry beside BUILTINS and API, so a new builtin needs
    an entry there too, or an assignment of its result fails with
    "unknown function". A name first assigned inside an if block
    is not visible after it in Kotlin, so declare shared names
    before the if, as in JavaScript.
25. Passwords are never stored as text. sha256() gives a SHA-256
    digest, hmac_sha256() gives an HMAC, password_hash() gives a
    salted PBKDF2 hash in one line, pbkdf2-sha256$100000$<salt>$<key>,
    and password_check() re-derives and compares in constant time. The C code lives in CRYPTO_CODE in roy.py, emitted only
    when the program calls one of the four builtins, scanned by
    _uses_crypto(), because the generated C carries no helper a
    plain program does not use. The salt comes from /dev/urandom
    when it can be read, and from the Roy random generator
    otherwise. A response record may carry a `headers` record, and
    serve() sends each entry as one header line, through
    roy_serve_emit_headers(), which skips any key or value holding
    a carriage return or a line feed. lib/web.roy gives
    security_headers(), the four headers, nosniff, DENY for frames,
    the referrer policy and the content policy, and secure() adds
    them to an answer; the content policy allows inline styles,
    because page() writes its styles inline, but it allows no inline
    script and no outside source. The JavaScript runtime has the
    same four functions in plain JavaScript, and the Kotlin runtime
    builds them from the Java standard library, with PBKDF2 built
    from Mac directly, so it works on every API level, not only API
    26 and newer, where the PBKDF2 factory arrived. The BUILTIN_JS
    and BUILTIN_KT maps live in roy_js_gen.py and roy_kt_gen.py,
    so a new mapping goes there, never only in roy.py, or the next
    sync wipes it out. A new C helper must not share a name with one
    already in the PRELUDE: roy_hex_val already existed for
    url_decode, so the crypto code uses it instead of defining its
    own.
26. A form is protected with a signed token, and a user stays
    signed in with a signed token. csrf_token(secret, session)
    mints a token for one form, bound to one session;
    csrf_check(token, secret, session, max_age) says whether it is
    signed for that session and still fresh; session_new(secret,
    user) mints a session token for a user; session_user(token,
    secret, max_age) reads the user id out of one, or an empty
    string when it is not valid; session_valid(token, secret,
    max_age) says whether it is signed and fresh. A token is one
    line, v1$<seconds>$<subject>$<hmac>, where the HMAC is
    HMAC-SHA256 of the secret over "<kind>:<subject>:<seconds>",
    and the kind is "csrf" or "session", so one kind can never be
    replayed as the other. The seconds come from the wall clock,
    so a token goes stale after max_age seconds, a timestamp in
    the future fails, and the check compares the MAC in constant
    time. The subject inside a token is escaped, so the `$`
    separator can never appear in it. Nothing is stored server
    side; the HMAC is the proof. The C code lives in AUTH_CODE in
    roy.py, emitted only when the program calls one of the five
    builtins, scanned by _uses_auth(); the crypto code is emitted
    then too, because the auth code calls the HMAC helper. serve()
    puts the request headers on the request record, names in lower
    case, and parses the Cookie header into a `cookies` record, so
    a handler can read a session cookie; the JavaScript server
    does the same. lib/web.roy gives csrf_field(), the hidden input
    a form carries, cookie_of(), set_cookie(), which builds a
    `Set-Cookie` header with `Path=/` and `HttpOnly`, and
    login_user(), which reads the user from the session cookie.
    A recipe declared to give back text, a number or true/false
    that returns a stored value reads the value out on the return
    (Gen.unbox, with roy_nv_text, roy_nv_whole, roy_nv_real and
    roy_nv_truth), or the caller reads the record pointer as text
    and gets garbage; the checker already refuses a stored value
    as a call argument. The test runner runs every test binary
    with stdin closed, so a suite never hangs on a test that reads
    input; the REPL does the same.
27. A program can encrypt text and keep state. chacha_key() makes
    a fresh random 256 bit key, as 64 hex characters; chacha_encrypt(key, text) gives one line,
    chacha20-poly1305$<24 hex nonce>$<hex ciphertext>$<32 hex tag>,
    with a fresh random nonce for every encryption; chacha_decrypt(key, data) gives the text back, or an empty
    string when the key is wrong, the line is not shaped right, or
    the tag does not match, so a wrong key and a tampered message
    look the same; password_key(pw, salt) draws a 256 bit key from
    a password and a salt with PBKDF2, the same 100,000 rounds as
    password_hash(). The C code lives in ENCRYPT_CODE in roy.py,
    emitted only when the program calls one of the four builtins,
    scanned by _uses_encrypt(); the crypto code is emitted then
    too, because the encrypt code calls the hex and PBKDF2 helpers,
    the same dependency trap as AUTH_CODE. The Poly1305 input must
    be the ciphertext padded to a multiple of 16 with zero bytes,
    then the length block; feeding the ciphertext and the length
    block as one stream gives a right ciphertext with a wrong tag
    whenever the length is not a multiple of 16, and the standalone
    vectors caught it before the code was embedded. store(key,
    value) keeps a value under a name for the life of the program
    and gives back 1; recall(key) reads it back, or nothing when
    nothing was stored, and never hands back a null pointer in C.
    A store exists because a button handler cannot see a top level
    name, so a native app keeps its state there. lib/powerdown.roy
    holds the Power Down game: a board is one line of 25
    characters, "1" for a lamp that is on and "0" for one that is
    off, pd_flip flips one lamp and its neighbours, pd_solved
    says whether the board is all off, pd_make_puzzle(seed, taps)
    flips random lamps on an empty board so reversing those flips
    always solves it, and the par is the tap count, which does not
    claim to be optimal. The Kotlin runtime can be checked by
    running it for real: compile the runtime against the Android
    platform jar with kotlinc and run it on the JVM with the Kotlin
    standard library on the path, because the Roy object never
    touches an Android class at run time; remember that a tilde
    does not expand after a colon in a classpath, so use absolute
    paths. The -B rule is not build() only: every place that
    compiles C with the bundled tcc must pass it, and doctor()
    failed in a clean env until it got the same flag, because its
    own compile path never went through build().

28. A server can refuse a client that asks too often, and a package
    can prove it came from its author. The request record carries
    the client IP in an "ip" field, read from the accepted socket
    in C and from the socket in JavaScript, with the IPv4 mapped
    prefix stripped in JavaScript so both targets report the same
    address, and a 429 answer carries the reason "Too Many
    Requests" in both. lib/web.roy holds the limiting: client_ip()
    reads the field, rate_limited(req, max, window) counts
    requests per IP in fixed windows, the first max pass and the
    next one is limited, another IP has its own count, and a new
    window starts fresh, and too_many() answers with the 429 page.
    The count lives in the store, so no new builtin was needed,
    and old window keys stay in the store until the server
    restarts, because the store has no way to list its keys.
    Packages are signed with Ed25519 in pure Python, in roy.py,
    so the toolchain needs no new dependency: `roy keys` makes
    an author key, a 32 byte seed in ~/.roy/keys/author.key,
    `roy publish` signs when a key exists and writes
    signature.json, the manifest plus the public key plus the
    signature over the canonical manifest JSON, and `roy install`
    verifies before it copies anything. The manifest is the sha256
    of every file, so a changed file breaks the signature. Trust
    is on first use: the first install records the key in
    ~/.roy/trusted_keys.json, and a changed key refuses, because
    the package may be impersonated; `roy untrust` forgets a key
    when the author really changed it, and `roy verify` checks
    without installing. An unsigned package still installs, with
    a warning. A publish from a machine with no key keeps a valid
    existing signature instead of silently unsigning the package,
    and drops a stale one from the published copy. The Ed25519
    code was checked against the RFC 8032 test vector and against
    Node's built-in Ed25519, both directions, before it was
    embedded, and test_signing.py runs the whole flow, 27 checks.
    The curve is -x squared + y squared = 1 + d x squared y
    squared, so a = -1, and the addition law reads y3 = (y1 y2 +
    x1 x2) / (1 - d x1 x2 y1 y2): the plus sign is the a = -1
    form, a minus takes the result off the curve, and the on-curve
    check carries the minus on x squared, or it rejects every
    real point. sleep() takes seconds in all three targets: the C
    version slept milliseconds until 0.36, while JavaScript and
    Kotlin already slept seconds, and the doc says seconds.

29. A list and a record are written literally: friends = ["Asha",
    "Ravi"], person = {"name": "Asha", "age": 12}. The lexer reads
    { and } as operators, the parser builds ("list", elems) and
    ("dictlit", pairs) nodes in primary(), a trailing comma is fine,
    a record key must be text, and the checker gives a list the val
    type and a record the dict type. The C generator builds them
    with roy_nv_list_of and roy_nv_dict_of, two small helpers that
    box each item with the same val_of the box() builtin uses. The
    JavaScript and Kotlin generators already knew the ("list", ...)
    shape, so a list literal needed no new code there; a record
    literal is a plain object in JavaScript and a mutableMapOf in
    Kotlin, and the Kotlin runtime's Roy.at() learned text, so
    name[0] works there too. A name gives its letters by number in
    all three targets: name[0] is the first letter, the same call
    as char_at(name, 0). roy explain reads a literal back in plain
    words. Two things were deliberately left alone: text and back
    stay reserved words, because text is the Plain English word for
    the str type and back is part of give back, and a text value is
    still never a condition, so if name: stays an error and the fix
    line points at len(name) > 0. The manual JavaScript loop must
    run node with stdin closed, or a suite that asks for input
    hangs: node /tmp/jstest.js < /dev/null.

30. A program can run a shell command. run_command(cmd) runs the command
    through the shell and gives back a record with code, out and err:
    code is the exit code, or -1 when the command could not start or was
    killed by a signal, out is the captured standard output and err is
    the captured standard error. The command runs through the shell, so
    pipes, redirections and more than one command work, and the call
    waits until the command finishes. The C code lives in RUN_CODE in
    roy.py, emitted only when the program calls run_command, scanned
    by _uses_run(); the output is captured through two temporary files,
    so a command that writes a lot to both streams cannot deadlock the
    way a pipe can, and the file names carry the process id and a random
    suffix, so two threads running a command at once never share a file.
    The command is passed to /bin/sh -c as one single quoted word, with a
    single quote inside written as '\''; appending the redirections to
    the raw text only redirects the last part of a compound command, and
    the first part leaks to the program output. The JavaScript runtime
    runs it with child_process spawnSync, and gives back code 1 with an
    err line when there is no Node.js, so the same program still runs in
    a browser. The Kotlin runtime runs it with ProcessBuilder and reads
    each stream on its own thread. The shell is named by its full path, /bin/sh, so it is found even
    when PATH is empty; a bare name failed the strict suite, where
    every run_command check failed and only the missing-command
    checks passed, by coincidence, since a missing shell is 127
    too. The bootstrap port agrees:
    tables.roy and c_data.roy are regenerated from roy.py, checkgen.roy
    carries the same infer, call and gen cases, and the checkgen compare
    matches on the run_command programs.

31. A recipe can promise what must be true: `promise age >= 0` or
    `promise name is not empty` inside a recipe, checked where the line
    sits as the program runs. A broken promise stops the program with a
    plain sentence naming the recipe, the promise in the writer own
    words and the line, plus a fix line, and attempt() catches it. The
    parser builds ("promise", expr, text, line), `is empty` and
    `is not empty` become a len() test, and every generator emits the
    same sentence from promise_message() in roy.py: C through
    roy_panic, JavaScript through Roy.promise in js-runtime.js (which
    prints plainly and exits in Node, and throws inside attempt),
    Kotlin through Roy.fail, LLVM through a synthetic fail() call.
    The GenJS and GenKt changes live in roy_js_gen.py and
    roy_kt_gen.py in the project root too, or the sync scripts wipe
    them. The bootstrap compiler does not know promise yet.

## How to work here

- Make one change, then `roy check <file>`. It reports up to 12 problems at
  once, each with a `fix:` line, in file order. Fix them all, then check again.
- Add `--json` to almost any command (run, build, emit, check, test, api, lib,
  doctor, fmt, fix, explain, learn, prompt, agents, version) to get one object
  instead of prose. Every diagnostic names its file and carries `text`, the
  line exactly as written, so a patch can match that string instead of
  counting lines. Exit codes are fixed: 0 worked, 1 the program needs a fix,
  2 the command was wrong, 3 the program itself failed, 4 a check failed,
  5 a file was missing.
- Unsure a name exists? `roy api get` says what it takes and gives back;
  `roy api` lists all 297 builtins and the 669 library functions.
- Prefer the machine channel when running many rounds:

      printf '%s\n' '{"id":1,"cmd":"check","file":"main.roy"}' | roy agent

  Commands: check, run, build, emit, test, explain, fix, lib, api, prompt,
  doctor, version, help. Every reply is one JSON line with `ok`, and on failure
  `line`, `message`, `hint` and a `diagnostics` list. `run` honours
  `timeout` (default 5s) and clips output at 20000 chars with `truncated`.
- Tests are Roy too: `check(condition, "label")` inside `tests/*.roy`, run with
  `roy test tests`. A failing label is printed as `FAIL: label`.
- Pure-Roy helpers live in `lib/*.roy` (text, num, sort, stats, dates, powerdown,
  validate, collections, tables, charts, draw, game, money, school, story, health, home, sport, travel, music, weather, calendar, puzzle, place, science, space, cook, garden, pet, space, india, study, party, clock, safe, kind, data, files, maths, web). `roy lib` lists them and `roy lib stats` shows one module's
  signatures. Add to `lib/` rather than reaching for C.
- Never commit the generated `.c` or the binary; `roy emit` regenerates them.

## Definition of done

`roy check` is clean on every file you touched, `roy test tests` passes, and
any new builtin or library function has at least one `check(...)` in `tests/`.

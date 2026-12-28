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

ROY LANGUAGE CARD (v0.45) - give this to an AI model as its system prompt.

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
    for i in 1..5:               # 1, 2, 3, 4, 5, both ends included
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
    half of x, double x, square of x, 50% of x, first of xs, last of xs,
    count of xs, remove 2 from xs, xs is empty, age is between 12 and 15
    if s contains "good":    s starts with "he":    s ends with "lo":

SYNTAX FROM OTHER LANGUAGES IS ACCEPTED
    a && b   a || b   !a          # same as and / or / not
    true     false                # same as True / False
    else if c:                    # same as elif c:
    say "x";                      # a trailing ; is ignored
    f"text {x}"                    # a Python f-string, braces kept
    `text ${x}`                    # a JavaScript template literal
    append(xs, v)  input("name? ")  # the same as push(xs, v) and ask
    2 in [1, 2, 3]  "ell" in "hello"  7 mod 3
    // a note on its own line      # // between numbers is whole division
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
    add title "My Site"          # title, text and subheading also work
    add text "Words here."
    add a subheading "About me"
    add a video "clip.mp4"
    add a line
    add my email "me@example.com"
    add a footer "Made by Asha"
    add a page called about
    on contact page              # the word the may be left out
    make background pink
    make the heading big
    make the text big
    make the buttons green
    centre the text
    use a light design
    use a colourful design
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
    Build long text with pieces and join(pieces, ""), plus in a loop copies the whole story each time. join takes text pieces, convert numbers first with to_text(as_int(x)) or format(x, "%.1f") for 1 decimal.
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
    rows = csv_parse("a,b\n1,2"); csv_dicts(rows); csv_text(rows); csv_read(path);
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
    arg_count()  arg(i)     command-line arguments as text; after --, flags belong to the program
    read_line()  read_stdin()   one line / all of stdin
    write_append(path, text)    add to the end of a file
    line_count(path)  line_at(path, i)  file_size(path)
    warn(text)              print to stderr
    exit(code)              stop the script

RULES THAT PREVENT MOST ERRORS
    1. A top-level variable is readable inside a recipe. Change it only with change score to score + 10. Pass other values as arguments.
    2. A function must be defined before it is called (or recursively).
    3. No 'else if': use 'elif'. No '&&': use 'and'. No '!': use 'not'.
    4. Type a variable once; convert with to_int / to_float / to_text.
       A whole number fits where a decimal is expected: square_area(5)
       and half(5) work, no need to write 5.0.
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
   15. Lists and records are written literally: friends = ["Asha", "Ravi"],
       person = {"name": "Asha", "age": 12}. [] is an empty list and {}
       is an empty record, and a trailing comma is fine. dict(), list()
       and ints(n) still work.
   16. Only double quotes substitute `{value}` inside text. JSON belongs in
       single quotes or a '''...''' block, so its braces stay exactly as typed.
   17. A yes/no answer reads as `true` / `false` everywhere: in `say`, in
       `to_text`, and when joined into text.
   18. f"text {x}" and `text ${x}` are read as Roy text instead of rejected,
       so code carried over from Python or JavaScript works as written.
   19. To update a name inside a loop, set it again there: set total to 0
       before the loop, then set total to total + i inside it. Writing
       add i to total inside the loop means the same thing.

LIBRARY (pure Roy, import by path)
    import "lib/text.roy"          13 text helpers: trim, capitalize, pad_left
    import "lib/num.roy"           13 number helpers: gcd, lcm, is_prime
    import "lib/sort.roy"           8 array algorithms: bubble_sort, binary_search
    import "lib/stats.roy"          7 statistics: mean, median, stddev, spread
    import "lib/dates.roy"          7 calendar: is_leap, days_in_month, day_of_week
    import "lib/validate.roy"       7 checks: only_digits, is_username, looks_like_email
    import "lib/collections.roy"   21 list and set helpers: take, drop, unique_list
    import "lib/tables.roy"         11 table helpers for CSV records
    import "lib/charts.roy"         8 chart helpers, SVG pictures
    import "lib/draw.roy"           12 drawing helpers, SVG pictures
    import "lib/game.roy"           18 game helpers: dice, cards, scores, timer
    import "lib/money.roy"          16 money and unit helpers: rupees, paise, tax, split bill
    import "lib/school.roy"         17 school and quiz helpers: marks, grade, attendance, timetable
    import "lib/story.roy"          16 story helpers: word count, reading time, title, slug, plural, feeling
    import "lib/health.roy"         16 health and habit helpers: water, sleep, steps, streaks, kind words only
    import "lib/home.roy"           15 family and home helpers: chores, shopping, budget, reminders
    import "lib/sport.roy"          21 cricket helpers: runs, wickets, overs, run rate, chase
    import "lib/travel.roy"         16 travel helpers: distance, time, speed, fuel cost, packing
    import "lib/music.roy"          22 music helpers: notes, scales, chords, tempo, song parts, plain text only
    import "lib/weather.roy"        19 weather helpers: temperature, rain chance, wind, India seasons, no live data
    import "lib/calendar.roy"       23 calendar helpers: leap year, weekday, countdown, fixed festivals
    import "lib/puzzle.roy"         18 puzzle helpers: secret codes, scramble, anagrams, patterns
    import "lib/place.roy"          20 place helpers: distance, direction, compass, nearby
    import "lib/science.roy"        18 science helpers: speed, density, gravity, weight, light
    import "lib/colour.roy"         29 colour helpers: hex, rgb, mix, lighten, contrast, best text colour
    import "lib/shape.roy"          20 shape helpers: area, perimeter, circle, triangle, angles
    import "lib/cook.roy"           18 cooking helpers: recipe scale, cups, grams, oven
    import "lib/garden.roy"         18 garden helpers: watering, sunlight, seed spacing, growth
    import "lib/pet.roy"            18 pet helpers: feeding, age, walks, kind care, no vet claims
    import "lib/space.roy"          18 space helpers: planets, gravity, spin, year, distance, age
    import "lib/india.roy"          19 India helpers: states, capitals, languages, quiz
    import "lib/study.roy"          18 study helpers: revision plan, pomodoro, flashcards
    import "lib/party.roy"          23 party helpers: festival and birthday countdown, guests, budget
    import "lib/clock.roy"          20 clock helpers: 12 and 24 hour text, add minutes, durations
    import "lib/safe.roy"           20 safety helpers: password guide, phishing warning words, no storage
    import "lib/kind.roy"           18 kindness helpers: gratitude, mood words, breathing, kind acts, no therapy claim
    import "lib/data.roy"           14 data helpers: group count, sum by, average by, top items, word count
    import "lib/files.roy"          8 plain file helpers: lines, save, add line, folder names, backup name, no delete
    import "lib/maths.roy"          9 school maths helpers: factors, primes, fraction, percent change, ratio shares
    Data rows are a list of records: group_count(rows, "team")
    gives a record of counts, sum_by(rows, "team", "score") and
    average_by(rows, "team", "score") give records by group,
    top_items(rows, "score", 3) gives the biggest rows first,
    unique_values(items) keeps each value once, word_frequency
    ("cat dog cat") counts words ignoring big letters,
    safe_divide(10.0, 0.0) gives 0.0, most_common(items) gives
    the most frequent value as text. Missing keys and non number
    cells are skipped, empty input gives empty answers.
    Plain files: lines_of_file(path) gives lines or an empty
    list, save_lines(path, lines) and add_line_to_file(path,
    line) give 1 when it worked, file_is_there(path) is true
    only for a real file, names_in_folder(path) gives sorted
    names, count_lines_in_file(path) counts lines,
    backup_name_for("notes.txt") gives notes_backup.txt and
    copies nothing, copy_file_to(source, destination) refuses
    to write over an existing file. There is no delete helper.
    School maths: factors_of(12) gives the factors smallest
    first, prime_list(20) gives primes up to 20,
    greatest_common_factor(12, 18) gives 6,
    least_common_multiple(4, 6) gives 12, simple_fraction(6, 9)
    gives 2/3 as text, percent_change(50.0, 75.0) gives 50.0,
    ratio_shares(100, [1, 3]) gives whole shares adding back
    to 100, next_prime(10) gives 11.
    Games: roll_dice(6) gives 1 to 6, coin_flip() gives heads or
    tails, deck = shuffled_deck(), card = deal_card(deck) takes one
    card away, card_value(card) gives 1 to 13, board =
    new_scoreboard(), add_points(board, "Asha", 10), winner(board)
    gives the top name, tie, or empty, start = start_timer(),
    time_left(start, 60.0) and time_up(start, 60.0). seed(42)
    first for the same random answers every run.
    Money is whole paise: price = rupees_to_paise(499.0),
    price_after_discount(price, 20.0), price_with_tax(price, 18.0),
    money_text(price) gives ₹499.00, split_bill(price, 3) gives
    back a list of paise shares, so money_text(as_int(shares[0]))
    prints the first share.
    School: marks = [72, 85, 64], total_marks(marks) gives 221.0,
    marks_percentage(marks, 100.0) gives 73.66, grade_for(73.66)
    gives B, best_subject(subjects, marks) and
    subject_to_practice(subjects, marks) name subjects,
    attendance_percent(45, 50) gives 90.0, timetable_text(subjects,
    9, 0, 40, 5) lists period start times, next_subject(subjects, 1)
    gives the second subject. Quiz: make_question(question, answer)
    keeps one question, check_answer(given, answer) ignores case and
    end spaces, quiz_score(given, correct) counts right answers,
    quiz_message(score, total) gives kind words.
    Study: revision_plan_text(subjects, 6) lists one subject a day,
    topics_per_day(10, 3) gives 4, pomodoro_plan_text(2, 25, 5) lists
    focus rounds with rests, pomodoro_rounds(60, 25, 5) gives 2,
    card = make_flashcard(front, answer), flashcard_answer_right(card,
    given) ignores case and end spaces, mark_flashcard_known(card, true),
    flashcards_left(cards) counts cards not known yet,
    next_card = next_flashcard(cards) gives back one card record,
    so print flashcard_front(next_card) for its question and
    flashcard_back(next_card) for its answer, never the card itself,
    exam_countdown_text(days) and study_streak_text(days) give kind
    words, confidence_message(known, total) encourages in plain words.
    Party dates are given by you, moving festival dates are never
    guessed: party_days_until(today_year, today_month, today_day,
    event_year, event_month, event_day) counts days,
    festival_countdown_text(name, today_year, today_month, today_day,
    festival_year, festival_month, festival_day) says the date was
    given by you, birthday_party_days_left(today_year, today_month,
    today_day, birth_month, birth_day) counts to the next birthday,
    age_turning_on_birthday(birth_year, party_year) gives the new
    age, guests = [make_guest("Asha", "coming")],
    coming_guest_count(guests) and waiting_guest_count(guests)
    count them, guest_names_text(guests, "coming") names guests with
    that status, guest_list_text(guests) lists every guest,
    party_budget_left(budget_rupees, costs_list) and
    party_budget_message(budget_rupees, costs_list) take costs as a
    list like [200, 300], party_cost_per_guest(total_rupees,
    guest_total), cakes_needed(guest_total, slices_per_cake),
    party_invite_text(host_name, event_name, date_words, place) and
    party_plan_text(event_name, days_left, guests, budget_rupees,
    costs_list) plan the day in plain words.
    Home: chores = [make_chore("water the plants", "Asha")],
    finish_chore(chores[0]) marks it done, chores_left(chores)
    counts what remains, next_chore(chores) names the next job
    and person, shopping_total([120, 45]) gives 165,
    shopping_list_text(items) numbers the list,
    chores_message(chores) counts chores left in plain words,
    budget_message(1000, 465) gives rupees left in plain words,
    saving_goal_message(saved, goal) says rupees to reach goal,
    reminder_text("buy milk", "Saturday") and
    birthday_message("Asha", 9) give gentle reminder words.
    Sport: game = new_match("India", "Australia", 20), then
    add_ball(game, 4, false) adds a legal ball with 4 runs and no
    wicket, add_runs(game, 1) adds a wide with no ball,
    match_score_text(game) reads India 4/0 in 0.1 overs. The word
    match is reserved, so call the record game. run_rate(runs,
    balls), required_run_rate(target, runs, balls_left),
    chase_message(target, runs, wickets, balls_left),
    batting_average(runs, times_out), strike_rate(runs, balls),
    bowling_average(runs_given, wickets) and economy_rate(runs,
    balls) give plain numbers, target_from_score(186) gives 187,
    runs_needed(target, runs) and match_winner(team_a, score_a,
    team_b, score_b) finish a chase. overs_text(111) gives 18.3.
    Travel: trip_time_hours(120.0, 60.0) gives 2.0,
    trip_time_text(2.5) gives 2 hours 30 minutes,
    distance_text(0.5) gives 500 metres, speed_message(45.0)
    gives city driving speed, fuel_needed_litres(200.0, 20.0)
    gives 10.0, fuel_cost_paise(distance, km_per_litre,
    price_paise_per_litre) and cost_per_person_paise(total,
    people) keep money in whole paise, trip_cost_text(distance,
    km_per_litre, price_paise_per_litre, people) joins fuel and
    share in words, packing_list(days, rainy)
    gives a list, packing_text(items) numbers it. Checklist:
    bag = [make_packing_item("ticket")], pack_item(bag[0]),
    packing_left(bag) and packing_message(bag).
    Music is plain text and does not play sound: notes_text(
    major_scale("C")) gives C D E F G A B C, minor_scale("A"),
    chord_text("C", "major") gives C major: C E G, transpose_note(
    "C", 4) gives E, beat_seconds(90), bar_seconds(90, 4),
    song_seconds(8, 90, 4), tempo_word(90) gives steady,
    count_in_text(4) gives 1 2 3 4, rhythm_text("x-x") gives
    clap, rest, clap, song = make_song("Morning Song", 90,
    ["verse", "chorus"]), song_summary(song) reads the plan,
    song_structure_text(parts) joins parts with then,
    practice_minutes(minutes_each_day, days) and
    practice_text(minutes_each_day, days) count practice.
    Calendar dates are year, month, day: is_leap_year(2024) gives
    true, month_days(2024, 2) gives 29, valid_date(2026, 2, 29)
    gives false, weekday_name(2026, 12, 28) gives Monday,
    date_text(2026, 12, 28) gives Monday, 28 December 2026,
    days_until_date(2026, 12, 28, 2027, 1, 26) gives 29,
    countdown_text(29, "Republic Day") gives 29 days until
    Republic Day, date_after_days gives back a list of year,
    month, day so read it with as_int(later[0]), age_on_date and
    birthday_days_left count birthdays,
    date_after_days_text(year, month, day, days) gives the later
    date in words, festival_on_date(month, day) names a fixed
    festival or gives empty text, and
    next_festival_text cover fixed dates only and never guess
    moving festivals like Diwali or Eid, month_calendar_text
    gives a plain month page.
    Weather explains numbers you give, it never fetches live
    weather: celsius_to_fahrenheit(35.0) gives 95.0,
    temperature_message(35.0) gives hot, drink water,
    rain_message(80.0) gives rain is very likely,
    umbrella_message(80.0) gives take an umbrella,
    wind_message(12.0) gives a light breeze,
    india_season(7) gives monsoon, india_season_message(7)
    says usually, weather_summary(35.0, 80.0, 12.0) joins
    temperature, rain and wind in plain words,
    celsius_to_kelvin(0.0) gives 273.15, clothes_message(celsius,
    rain_chance) adds umbrella words, average_temperature(list),
    hottest_temperature(list), coldest_temperature(list),
    rainy_days(chances) and dry_days(chances) summarise lists.
    Tables: rows = csv_dicts(csv_parse("name,age\nAsha,12\nRavi,14"))
    Write \n inside one line of text for a new line, never a real
    line break inside quotes. column(rows, "age") gives a list,
    sum_column(rows, "age") and average_column(rows, "age") give
    decimals, sort_table(rows, "age") gives back a new sorted list,
    count_by(rows, "city") gives a record of counts, filter_by(rows,
    "city", box("Patna")) keeps matching rows, read_table(path) and
    write_table(path, rows) read and write CSV files.
    Charts take values first, title second: make_bar_chart([72, 85],
    "Marks") and make_line_chart(values, title) give back SVG text,
    save_bar_chart(values, title, path) and save_line_chart(values,
    title, path) save it and give back 1.
    Drawing: pic = new_drawing(400, 300); draw_background(pic,
    "cream"); draw_circle(pic, 200, 110, 55, "gold");
    draw_rectangle(pic, 150, 190, 100, 60, "teal");
    draw_triangle(pic, 140, 190, 260, 190, 200, 140, "maroon");
    draw_line(pic, 40, 280, 360, 280, "green");
    draw_text(pic, 200, 40, "My house", "navy");
    save_drawing(pic, "house.svg") gives back 1, make_drawing(pic)
    gives back the SVG text. Shape numbers may be whole or decimal.
    Colours are plain names like gold, teal, navy, cream, maroon.
    Puzzle: caesar_encode("hello", 3) gives khoor,
    caesar_decode("khoor", 3) gives hello back, rot13_text(words)
    shifts by 13, scramble_word("planet") mixes letters, call
    seed(42) first for the same scramble, scramble_hint("planet")
    gives p _ _ _ _ _, is_anagram("listen", "silent") gives true,
    anagram_text(first, second) says it in words,
    is_palindrome("racecar") gives true, missing_number([1, 2, 4])
    gives 3, number_pattern(3, 4, 5) gives 3, 7, 11, 15, 19,
    square_numbers(5), triangle_numbers(5) and
    fibonacci_numbers(7) give lists, pattern_text([3, 7, 11])
    gives add 4 each time.
    Story: word_count(story) counts words, sentence_count(story)
    counts sentences, reading_time_text(story) gives about 1 minute
    to read, title_case("the brave girl") gives The Brave Girl,
    slug_text("My First Story!") gives my-first-story,
    plural_word("city") gives cities, count_text(3, "story") gives
    3 stories, sentiment_text(story) gives mostly happy, mostly sad
    or mixed or calm from simple happy and sad word lists.
    Health counts and encourages, never medical advice:
    bmi(weight_kg, height_m) gives a decimal number,
    bmi_text(70.0, 1.75) gives BMI 22.9 with kind words,
    glasses_left(done, goal) and water_message(done, goal) count
    water, sleep_hours(bed_hour, wake_hour) counts hours across
    midnight, sleep_message(sleep_hours(22, 6)) gives kind words,
    steps_to_km(steps) gives about kilometres, steps_message(steps),
    active_minutes_total(minutes_list), habit_streak(days) counts
    true days from the end, habit_message(streak),
    break_message(screen_minutes), breathing_text(rounds),
    fruit_message(count), walk_message(minutes) and
    day_summary(steps, glasses, sleep) give plain kind text.
    Place uses numbers you give, never live maps: home =
    make_place("Home", 22.72, 75.86), school = make_place("School",
    22.73, 75.87), distance_km(home, school) gives about 1.5,
    direction_text(home, school) says School is 1.5 km to the
    north east, compass_direction(90.0) gives east,
    nearby_places(home, places, 2.0) gives a list,
    nearby_text(home, places, 2.0) lists them in words,
    place_text(home) gives Home at 22.72, 75.86,
    nearest_place(home, places) gives one place record, read its name with nearest["name"], and
    journey_minutes(home, school, 5.0) gives walking minutes.
    Science uses careful constants: kmh_to_ms(36.0) gives 10.0,
    speed_ms(100.0, 10.0) gives 10.0, density_kg_per_m3(1000.0, 1.0)
    gives 1000.0, gravity_of("earth") gives 9.80665, moon and mars
    give rounded school values 1.62 and 3.71, weight_newtons(10.0)
    gives about 98.1, weight_on_moon_newtons(10.0) gives 16.2,
    light_travel_seconds(299792.458) gives 1.0,
    force_newtons(mass, acceleration) and
    kinetic_energy_joules(mass, speed) give plain numbers, and
    science_fact("sun") gives a plain careful fact.
    Space uses rounded school values, not live measurements:
    planet_names() gives the eight planets in order, is_planet("Pluto") gives false,
    planet_gravity("Mars") gives 3.7, planet_day_hours("Jupiter")
    gives 9.9 for one full spin, planet_year_days("Mars") gives
    687.0, planet_distance_au("Earth") gives 1.0,
    weight_on_planet_newtons(10.0, "Mars") gives 37.0,
    age_on_planet(12.0, "Mars") gives about 6.4,
    planet_summary("Mars") and planet_fact("Saturn") give plain
    careful words. Day hours means one spin, a solar day can differ.
    India uses careful school facts, not live data:
    india_state_names() gives 28 states, india_state_count() gives 28, india_union_territory_names()
    gives 8 union territories, india_union_territory_count() gives 8, capital_of("Bihar") gives Patna,
    capital_of("Keralam") gives Thiruvananthapuram, Kerala is accepted
    as the old name, capital_of("Jammu and Kashmir") names Srinagar in
    summer and Jammu in winter, capital_note(place) explains seasonal
    and shared capitals, state_for_capital("Patna") gives Bihar,
    scheduled_languages() gives 22 languages, scheduled_language_count() gives 22, is_scheduled_language(
    "Maithili") gives true, india_language_note() says India has no
    national language and Hindi and English are used for Union work.
    Colour: name_to_hex("red") gives #dc2626, rgb_text("#ff0000")
    gives rgb(255, 0, 0), is_colour("navy") gives true,
    mix_colours(first, second, percent) mixes two hex colours,
    invert_colour(hex), lighten(hex, percent) and darken(hex,
    percent) change brightness, best_text_colour(background)
    gives the readable text hex, contrast_word(first, second)
    gives words like very easy to read, palette_text(hex_list)
    joins hex colours with commas, complementary_colour(hex)
    gives the opposite colour, is_dark_colour(hex) and
    is_light_colour(hex) give true or false.
    Shape: square_area(5) gives 25.0, rectangle_area(4, 3)
    gives 12.0, rectangle_perimeter(4, 3) gives 14.0,
    triangle_area(10, 4) gives 20.0, circle_area(1) gives
    about 3.14, circle_circumference(1) gives about 6.28,
    hypotenuse(3, 4) gives 5.0, is_right_triangle(3, 4, 5)
    gives true, can_make_triangle(1, 2, 10) gives false,
    triangle_kind(5, 5, 5) gives equilateral, angle_kind(90)
    gives right, third_angle(50, 60) gives 70.0,
    cube_volume(3) gives 27.0, shape_fact("triangle") gives a
    plain fact, area_text(12) gives 12.00 square units. Sizes
    may be whole numbers or decimals, 5 and 5.0 both work.
    Cooking: scale_amount(200, 4, 6) gives 300.0 grams for
    6 people instead of 4, flour_cups_to_grams(2) gives 240.0,
    sugar_cups_to_grams, rice_cups_to_grams and
    butter_cups_to_grams use level cup guides, cups_to_ml(2)
    gives 480.0, tablespoons_to_ml and teaspoons_to_ml convert
    spoons, oven_fahrenheit(180) gives 356.0, oven_celsius
    converts back, gas_mark(180) gives gas mark 4,
    cook_minutes_text(90) gives 1 hour 30 minutes,
    ingredient_text("milk", 1.5, "cups") gives 1.5 cups milk,
    dough_water_percent(350, 500) gives 70.0.
    Garden explains numbers you give, it does not know your plant,
    soil or weather: needs_water(3, 3) gives true,
    watering_message(3, 3) says check the soil, sunlight_message(8.0)
    gives lots of direct sunlight, seed_count_for_row(100.0, 20.0)
    gives 6 seeds counting both ends, plants_in_bed(100.0, 60.0,
    20.0) gives 24, growth_per_day(10.0, 25.0, 5) gives 3.0,
    rain_water_litres(2.0, 10.0) gives 20.0, harvest_message(40, 60)
    gives about 20 days of waiting left, and garden_summary(name,
    days_since_water, water_every_days, sunlight_hours) joins the
    watering and sunlight words. Always check the real plant too.
    Pet care explains a plan you give, it is not a vet:
    pet_summary("Moti", "dog", 30, 1, 2) reads Moti the dog is
    2 years and 6 months old, 1 planned meal is left today,
    feeding_message(done, planned), food_message(grams_left,
    grams_each_day), water_bowl_message(hours_since_fresh),
    walk_message(minutes_done, minutes_goal), grooming_message(
    days_since, every_days), vet_reminder_message(days_since,
    remind_after_days) only reminds, animal_fact("dog") gives a
    plain fact, care_score_message(done, total) counts care
    tasks. If a pet looks unwell, ask a vet or a grown up.
    Safe online: password_score(password) gives a plain guide
    from 0 to 5, password_words(password) and
    password_advice(password) explain it, is_common_password(
    password) catches common choices, passphrase_is_long(words)
    checks four or more words, looks_like_phishing(message) and
    phishing_words_found(message) name warning words,
    message_safety_message(message) and link_safety_message(
    link_text) give careful plain words, otp_safety_message(),
    sharing_safety_message(thing), stranger_message_advice()
    and privacy_checklist_text() teach safe habits. These
    helpers never store or send a password and cannot prove a
    message or link is safe.
    Clock: clock_text_12(15, 30) gives 3:30 pm,
    clock_text_24(9, 5) gives 09:05, valid_clock(hour, minute)
    checks a time, add_minutes_text(23, 45, 30) gives 12:15 am,
    minutes_left_until(9, 0, 9, 45) gives 45,
    duration_minutes_text(135) gives 2 hours 15 minutes,
    duration_seconds_text(61) gives 1 minute 1 second,
    hours_to_minutes(1.5) gives 90, minutes_to_hours(90) gives
    1.5, clock_part_of_day(18) gives evening and
    clock_summary(15, 30) gives 3:30 pm in the afternoon.
    roy lib                      list every module (all written in Roy)
    roy lib stats                signatures for one module
    roy project myapp            starter project: main, lib, tests, AGENTS.md
    roy agents                   the card above as an AGENTS.md file

AGENT CHANNEL (prefer this over scraping terminal text)
    `roy agent` reads one JSON object per line and answers one per line.
    {"id":1,"cmd":"check","source":"say 1"}     -> every problem in the file
    {"id":1,"cmd":"run","file":"a.roy","args":[],"stdin":"","timeout":5}
    {"id":1,"cmd":"test","file":"t.roy"}         -> {"failures": ["FAIL: x"]}
    {"id":1,"cmd":"api"}                        -> the whole surface, 966 names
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


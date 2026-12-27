<div align="center">

<img src="logo.png" alt="Roy logo" width="200">

# Roy

**Roy is the Gen Z first language. It is AI friendly and easy to learn.**

[![GitHub stars](https://img.shields.io/github/stars/royshubham305/roy?style=flat-square&logo=github)](https://github.com/royshubham305/roy/stargazers)
[![Latest release](https://img.shields.io/github/v/release/royshubham305/roy?style=flat-square)](https://github.com/royshubham305/roy/releases/tag/v0.44)
[![MIT license](https://img.shields.io/badge/license-MIT-f4c430?style=flat-square)](LICENSE)
[![Windows, macOS and Linux](https://img.shields.io/badge/Windows%20%7C%20macOS%20%7C%20Linux-4493F8?style=flat-square)](https://github.com/royshubham305/roy/releases/tag/v0.44)

**[Try Roy in your browser](https://roylanguage.github.io/) · [Download Roy 0.44](https://github.com/royshubham305/roy/releases/tag/v0.44) · [Language reference](SPEC.md) · [Examples](examples/)**

[Quick start](#quick-start) · [What you can build](#what-you-can-build) · [How Roy works](#how-roy-works) · [What Roy cannot do](#what-roy-cannot-do) · [FAQ](#faq) · [Documentation](#documentation)

`roy run hello.roy`

</div>

Roy reads like plain English and runs close to C++ on three small benchmarks, see BENCHMARKS.md. You write short lines. Roy checks them, turns them into C, and runs the result. One statement per line. Plain words. When you make a mistake, Roy tells you what went wrong and how to fix it, on the next line.

Roy is free and open source under the MIT license. A 12 year old can read it.

## Quick start

### Install on Windows

Download `roy-0.44-setup.exe` from the [v0.44 release](https://github.com/royshubham305/roy/releases/tag/v0.44) and run it. Windows SmartScreen will say Windows protected your PC. Click More info, then Run anyway. The installer is not signed yet.

Then check it works:

```bash
roy --version
```

### Install on macOS

Download `roy-0.44-macos-arm64` from the [v0.44 release](https://github.com/royshubham305/roy/releases/tag/v0.44). It is for Apple Silicon Macs, the M1 and newer. Make it runnable and put it where your shell finds it:

```bash
chmod +x roy-0.44-macos-arm64
sudo mv roy-0.44-macos-arm64 /usr/local/bin/roy
roy --version
```

The binary is not signed yet, so macOS may refuse the first run. Right click the file and choose Open once, or clear the quarantine mark with `xattr -d com.apple.quarantine /usr/local/bin/roy`. Roy builds your programs with the C compiler that ships with the Xcode command line tools, so install those once with `xcode-select --install` if you have not already. On an Intel Mac, run Roy from source below instead.

### Install on Linux

Download `roy-0.44-linux-x86_64` from the [v0.44 release](https://github.com/royshubham305/roy/releases/tag/v0.44), make it runnable, and put it where your shell finds it:

```bash
chmod +x roy-0.44-linux-x86_64
sudo mv roy-0.44-linux-x86_64 /usr/local/bin/roy
roy --version
```

### Install from source

If you would rather run from source, clone the repo and run `roy.py` with Python 3.12. No other install is needed.

```bash
git clone https://github.com/royshubham305/roy.git
cd roy
python3 roy.py --version
```

### Your first program

Save this as `hello.roy`:

```roy
say "hello, world"
```

Run it:

```bash
roy run hello.roy
```

It prints `hello, world`.

### Learn Roy

Roy teaches itself. `roy learn` is 36 short lessons in three tracks, Start, Build and Expert, and `roy practice` is 10 exercises that check themselves. New here, take the Start track: `roy learn start`.

```bash
roy learn
roy practice
```

You can also try one line with no file:

```bash
roy try 'say "hi"'
```

### One tool for everything

The roy command does every job, so there is nothing else to set up.

```bash
roy fmt app.roy      # make the formatting clean and even
roy search           # find packages other people shared
roy install hello    # install one into your project
roy test tests       # run the tests
```

`roy fmt` gives every Roy program the same clean shape, whoever wrote it. Packages come from the public registry at [github.com/roylanguage/registry](https://github.com/roylanguage/registry), and installing one needs no account and no setup.

### Promises, in plain English

A recipe can promise what must be true. The promise is checked as the program runs, and a broken promise stops it with a plain sentence, never a crash.

```roy
def greet(name: str) -> str:
    promise name is not empty
    return "hello " + name

def set_age(age: int) -> int:
    promise age >= 0
    return age
```

Call `greet("")` and Roy stops and says a promise broke in recipe greet, with the line and a fix hint. A promise at the top of a recipe guards what comes in, and one before `give back` guards what goes out.

### One official style, and variables recipes can see

New Roy is written one way everywhere, in lessons, docs and AI written code: `say` to print, `set x to 5` to remember, `def name():` for a recipe and `give back` for its answer. Older forms like `print(...)`, `x = 5`, `make x be 5` and `put 5 into x` still work, they are just not the style taught.

A variable set at the top of the file can be read inside every recipe. A recipe changes it only with a clear change line, so nothing changes by accident:

```roy
set score to 0

def win():
    change score to score + 10

win()
say score
```

A spawned thread, a future or a parallel loop cannot change a top level variable. That stops with a plain sentence. Send the value back through a channel and change it in the main program.

### For AI tools

Roy ships an agent skill at [skills/roy/SKILL.md](skills/roy/SKILL.md). Point your AI coding tool at it and it learns the whole language, the commands and the house style in one step. The same card prints any time with `roy prompt`.

## What you can build

### A website, in plain words

Roy has a website language built in. You describe the site in plain English, and Roy writes the HTML, CSS and JavaScript for you.

Save this as `MyPortfolio.roy`:

```roy
create a website called MyPortfolio
add a homepage
add a heading "Welcome to my portfolio"
add a photo "me.jpg" saying "A photo of me"
add a paragraph "I build software and applications"
add a link "My GitHub" to "https://github.com/royshubham305"
add a list "Websites", "Online stores", "SEO"
make the background cream
make the text navy
make the text centred
add a work page
add a heading "My work"
add a card "Shop site", "A small shop that sells online."
add a gallery "shop.jpg", "cafe.jpg"
add a contact page
add a heading "Contact me"
add a paragraph "Write to me about your project."
add a contact form to "me@example.com"
on the homepage
add a contact button
when someone clicks the contact button
    open the contact page
use a modern dark design
make it work on mobile and desktop
start the website
```

Build it with `roy web`, or serve it with `roy run`:

```bash
roy web MyPortfolio.roy
roy run MyPortfolio.roy
```

A contact form opens the visitor mail app with the message ready to send, Roy has no server receiving it, so put your real mail address in that line. `roy web` writes `index.html`, `style.css` and `script.js` into a folder named after the website. `roy run` serves the site at `http://localhost:18080`. The full example is in [tests/website/portfolio.roy](tests/website/portfolio.roy).

### A guessing game

```roy
say "I picked a number from 1 to 100."

set secret to random from 1 to 100
set playing to True
while playing:
    set guess to ask number "your guess? "
    if guess is less than secret: say "bigger!"
    or if guess is bigger than secret: say "smaller!"
    otherwise:
        say "you got it!"
        set playing to False
```

The full game is in [examples/guess.roy](examples/guess.roy).

### And more

* Websites and web apps, in plain words or in code.
* Android apps, through the Kotlin backend.
* Tools and automation, with files, commands and databases.
* Small games, like the guessing game above.
* Anything that fits in a few hundred lines and runs fast.

Roy has 297 builtins and 118 library functions. `roy api` lists them all, and `roy lib` lists the standard library.

## How Roy works

You write lines in plain words. Roy reads them, checks the types, and if something is wrong it stops with a plain sentence and a fix. Then it turns the program into C and runs it.

The C backend is the default. Roy ships with its own tiny C compiler, TinyCC, so it works on a machine with no C compiler and no Python. If a full C compiler is there, Roy uses that first.

Roy can also write JavaScript, Kotlin for Android, and LLVM IR. `roy js` writes a standalone `.js` file. `roy llvm` prints the generated LLVM IR. The same checker runs for every backend, so the same program gives the same result.

Roy is fast. Same algorithm, same output, best of 3 runs on Linux x86-64:

```
fib, recursive fib(32):  Roy 7.7 ms,  C++ 7.8 ms,   Python 514 ms,   67 times faster than Python
loop, 30M iterations:    Roy 233 ms,  C++ 234 ms,   Python 6966 ms,  30 times faster than Python
sieve, primes to 3M:     Roy 50 ms,   C++ 49 ms,    Python 789 ms,   16 times faster than Python
```

Roy finishes next to C++ every time. Full method, the programs, and how to run them yourself are in [BENCHMARKS.md](BENCHMARKS.md).

## What Roy cannot do

Roy is honest about its limits. It cannot do these things yet:

* iPhone apps. Android only.
* 3D game engines.
* Classes. Use records and structs instead.
* Big data in memory. Roy has no garbage collector, so big records get slow. Use a database for big data.
* Async code, generators, or lambdas that read variables from outside.
* The Windows installer has no https, no regex, and no LLVM out of the box.

If you need one of these, Roy is the wrong tool for that job. That is fine. Use the right tool.

## FAQ

<details>
<summary><strong>Can a 12 year old learn Roy?</strong></summary>

Yes. That is the point. Roy reads like plain English, and `roy learn` is 36 short lessons in three tracks that start from zero.

</details>

<details>
<summary><strong>Do I need Python or a C compiler?</strong></summary>

No. The installer and the standalone binary carry everything. The C backend ships with TinyCC, a tiny C compiler, so Roy works on a machine with no C compiler and no Python.

</details>

<details>
<summary><strong>Can I build a website in Roy?</strong></summary>

Yes. Write the site in plain words and run `roy web` to build it, or `roy run` to serve it. See [What you can build](#what-you-can-build) for a full example.

</details>

<details>
<summary><strong>Can I build an iPhone app?</strong></summary>

No. Roy builds Android apps through Kotlin. It does not build iPhone apps.

</details>

<details>
<summary><strong>What happens when I make a mistake?</strong></summary>

Roy stops with a plain sentence that says what went wrong, and a fix on the next line. It does not dump a stack trace.

</details>

<details>
<summary><strong>How do I ask an AI about Roy?</strong></summary>

Run `roy prompt`. It prints a language card you can paste to an AI as its instructions. Roy is built to be read by people and by AIs together.

</details>

<details>
<summary><strong>Where do I report a bug?</strong></summary>

Open an issue on GitHub. Say what you ran, what you expected, and what Roy printed.

</details>

## Editor support

Roy has its own editor support in the editors folder. The VS Code extension gives .roy files colours and snippets for hello, a guessing game, a recipe, a website, a list, a promise and a score game. Install it from the roy-language.vsix file: in VS Code open Extensions, click the three dots menu, choose Install from VSIX, and pick the file. Publishing on the VS Code Marketplace needs a publisher account, so the file install is the way for now. Sublime Text support sits beside it in editors/sublime.

GitHub does not colour .roy files yet. That needs GitHub Linguist to accept Roy, which asks for real usage in public repos first, so it comes later as Roy grows.

## Documentation

* [SPEC.md](SPEC.md): the full language reference. Grammar, types, memory model, builtin index, feature checklist, roadmap.
* `roy learn`: 36 short lessons in three tracks, from zero.
* `roy practice`: 10 exercises that check themselves.
* `roy prompt`: the language card for AI agents.
* `roy api`: every builtin, type, word, command and exit code.
* `roy explain file.roy`: reads a program back in plain English.

## Contributing

roy.py is the official source of Roy, one file holding the lexer, parser, checker, backends and commands. The bootstrap copy is paused for now, new features land in roy.py first. The split plan is in SPLIT_PLAN.md. Security notes are in SECURITY.md and release checksums in CHECKSUMS.md.

Roy is a young language and it needs people who use it. Open an issue to report a bug or suggest a feature, or send a pull request to improve the code or the docs.

## License

[MIT](LICENSE). Copyright 2026 Shubham Yadav.

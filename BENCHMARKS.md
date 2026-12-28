# Roy benchmarks

Roy compiles to C. On plain number work it sits close to C++. On list,
record and text building work it is slower today, and this page says so
with numbers instead of hiding it.

## Results, 28 Dec 2026

Best of 3 runs on Linux x86-64, process start included. Roy used its
default C backend at -O2. C++ used g++ 13.3 at -O2. Every program
prints the same result in both languages, and the runner stops if any
output differs.

Rust sources sit beside the Roy and C++ sources in the bench folder.
This machine has no rustc, so no Rust number is claimed here. Run the
runner on a machine with rustc and the Rust column appears.

```
bench           roy        c++   roy/c++
fib          30.8ms      5.1ms     6.04x
loop        147.9ms    150.2ms     0.98x
sieve        33.4ms     35.6ms     0.94x
text         19.7ms      2.5ms     7.93x
record       28.0ms      8.3ms     3.36x
sort         29.6ms     18.8ms     1.57x
```

## Reading the numbers honestly

* loop and sieve are close to C++, within about a tenth. A Roy loop
  becomes a C loop, and a typed array is a plain C array.
* fib is slower because every recursive recipe counts its call depth,
  so runaway recursion stops with a plain sentence instead of a crash,
  and whole number maths checks for overflow instead of wrapping.
  That safety is a deliberate trade, and it costs real time here.
* text builds 50,000 pieces with a list and join, the way Roy teaches.
  It is still slower than C++ string append, because every piece is a
  boxed list value. It used to be 70ms here. Profiling showed most of
  that was the string registry hash clustering on neighbouring
  addresses, plus malloc per small string. A spread hash, a small
  string pool and a one pass join brought it to about 20ms. Building
  with plus in a loop is still worse, because each plus copies the
  whole story. Use join for long text.
* record stores and reads back 20,000 keys. The hash index keeps it
  fast in absolute terms, and the same string fixes above brought it
  from about 91ms to about 28ms here. Key text creation and boxed
  values still cost more than C++ unordered_map with plain integers.
* sort sorts a 200,000 item list. It used to compare every pair, which
  did not finish this size in two minutes, then qsort at about 100ms.
  A list of whole numbers now sorts by radix, four counting passes
  with no comparisons, about 30ms here, close to C++ std::sort.
  Other lists keep the general qsort path.

## The programs

Each bench is the same work written in Roy, C++ and Rust. Sources live
in the bench folder, for example fib.roy, fib.cpp and fib.rs.

* fib: recursive Fibonacci, fib(32). Function calls and safety checks.
* loop: 30 million iterations of a small integer sum. A tight loop.
* sieve: sieve of Eratosthenes up to 3 million. Arrays and memory.
* text: build a 50,000 letter story. Roy joins pieces, C++ appends.
* record: store and read back 20,000 record keys.
* sort: sort 200,000 generated whole numbers in a list.

## How to run them yourself

From a clone of this repo:

```
python3 bench/run.py
```

The runner builds the Roy and C++ versions, builds Rust too when rustc
is present, checks every output matches, and prints the table. Add
`--fast` to build Roy and C++ with -O3 and native tuning.

Numbers move with the machine and its load, so run it on yours and
compare the shape, not the exact milliseconds.

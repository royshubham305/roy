# Roy benchmarks

Roy compiles to C. On plain number work it sits close to C++. On list,
record and text building work it is slower today, and this page says so
with numbers instead of hiding it.

## Results, 29 Dec 2026

Best of 3 runs on Linux x86-64, process start included. Roy used its
default C backend at -O2. C++ used g++ 13.3 at -O2. Every program
prints the same result in both languages, and the runner stops if any
output differs.

Rust sources sit beside the Roy and C++ sources in the bench folder.
This machine has no rustc, so no Rust number is claimed here. Run the
runner on a machine with rustc and the Rust column appears.

```
bench           roy        c++   roy/c++
fib          29.8ms      6.3ms     4.71x
loop        151.3ms    148.1ms     1.02x
sieve        36.7ms     34.8ms     1.06x
text         11.8ms      2.4ms     4.85x
record       21.1ms      7.8ms     2.72x
sort         29.7ms      19.3ms     1.53x
```

## Reading the numbers honestly

* loop and sieve are close to C++, within about a tenth. A Roy loop
  becomes a C loop, and a typed array is a plain C array.
* fib          29.8ms      6.3ms     4.71x
loop        151.3ms    148.1ms     1.02x
sieve        36.7ms     34.8ms     1.06x
text         11.8ms      2.4ms     4.85x
record       21.1ms      7.8ms     2.72x
sort         29.7ms      19.3ms     1.53x
```
python3 bench/run.py
```

The runner builds the Roy and C++ versions, builds Rust too when rustc
is present, checks every output matches, and prints the table. Add
`--fast` to build Roy and C++ with -O3 and native tuning.

Numbers move with the machine and its load, so run it on yours and
compare the shape, not the exact milliseconds.

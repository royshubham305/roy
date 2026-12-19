# Roy benchmarks

Roy compiles to C, so it runs at C speed. Here is the proof, measured
against C++ and Python on the same programs.

## Results

Best of 3 runs on Linux x86-64. Every program prints the same result in
all three languages, and the runner stops if any output differs.

```
bench              roy       c++    python   faster than python
fib               7.7ms     7.8ms   514.4ms   66.8 times
loop            232.8ms   234.3ms  6965.5ms   29.9 times
sieve            50.1ms    49.0ms   788.6ms   15.8 times
```

Roy and C++ finish within a hair of each other on every bench. Python
takes 16 to 67 times longer on the same work.

## The programs

Each bench is the same algorithm written three ways. The sources live in
the `bench` folder, as `fib.roy`, `fib.cpp` and `fib.py`, and the same
for `loop` and `sieve`.

* fib: recursive Fibonacci, fib(32). It stresses function calls.
* loop: 30 million iterations of a small integer sum. It stresses a
  tight loop.
* sieve: the sieve of Eratosthenes up to 3 million. It stresses arrays
  and memory writes.

## How to run them yourself

From a clone of this repo:

```
python3 bench/run.py
```

The runner builds the Roy and C++ versions, runs all three languages,
checks that every output matches, and prints the table. Roy is built
with its default C backend. C++ is built with g++ at -O2. Python is
3.12. Add `--fast` to build Roy and C++ with -O3 and native tuning.

Numbers move with the machine and its load, so run it on yours and
compare the shape, not the exact milliseconds. The shape is steady:
Roy sits next to C++ and far ahead of Python.

## Why Roy is fast

Roy is statically typed and compiles to C99, then to a native binary.
There is no interpreter in the loop and no garbage collector pausing the
program. A Roy loop becomes a C loop, so it runs like one.

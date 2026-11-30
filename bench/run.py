#!/usr/bin/env python3
"""Run each benchmark in Roy, C++ and Python; verify identical output; time them."""
import os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "out")
os.makedirs(OUT, exist_ok=True)

BENCH = ["fib", "loop", "sieve"]
RUNS = 3
FAST = "--fast" in sys.argv          # build Roy with -O3 -march=native


def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def build_all():
    for name in BENCH:
        extra = ["--fast"] if FAST else []
        b = sh([sys.executable, os.path.join(ROOT, "roy.py"), "build",
                os.path.join(HERE, name + ".roy"),
                "-o", os.path.join(OUT, name + "_roy")] + extra)
        if b.returncode:
            print(b.stderr)
            sys.exit(1)
        cflags = ["-O3", "-march=native"] if FAST else ["-O2"]
        c = sh(["g++"] + cflags + ["-std=c++17",
                os.path.join(HERE, name + ".cpp"),
                "-o", os.path.join(OUT, name + "_cpp")])
        if c.returncode:
            print(c.stderr)
            sys.exit(1)


def timed(cmd, runs=RUNS):
    best = float("inf")
    out = None
    for _ in range(runs):
        t0 = time.perf_counter()
        p = sh(cmd)
        dt = time.perf_counter() - t0
        if p.returncode:
            print(p.stderr)
            sys.exit(1)
        out = p.stdout
        best = min(best, dt)
    return best, out


def main():
    build_all()
    print(f"{'bench':<7} {'roy':>9} {'c++':>9} {'python':>9}   {'python/roy':>12}")
    print("-" * 54)
    for name in BENCH:
        tb, ob = timed([os.path.join(OUT, name + "_roy")])
        tc, oc = timed([os.path.join(OUT, name + "_cpp")])
        tp, op = timed([sys.executable, os.path.join(HERE, name + ".py")], runs=2)
        if not (ob == oc == op):
            print(f"{name}: OUTPUT MISMATCH\n roy={ob!r}\n cpp ={oc!r}\n py  ={op!r}")
            sys.exit(1)
        print(f"{name:<7} {tb*1000:>8.1f}ms {tc*1000:>8.1f}ms {tp*1000:>8.1f}ms   "
              f"{tp/tb:>11.1f}x")
    print("\n(all three print the same result; times are best of {} runs)".format(RUNS))


if __name__ == "__main__":
    main()

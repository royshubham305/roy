#!/usr/bin/env python3
"""Run benchmarks in Roy and C++, plus Rust when rustc is present.

Every program must print the same result. Times are best of 3 runs and
include process start. Rust is skipped plainly when rustc is missing.
"""
import os, shutil, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "out")
os.makedirs(OUT, exist_ok=True)
BENCH = ["fib", "loop", "sieve", "text", "record", "sort"]
RUNS = 3
FAST = "--fast" in sys.argv

def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)

def build_all():
    rust = shutil.which("rustc")
    for name in BENCH:
        extra = ["--fast"] if FAST else []
        b = sh([sys.executable, os.path.join(ROOT, "roy.py"), "build",
                os.path.join(HERE, name + ".roy"),
                "-o", os.path.join(OUT, name + "_roy")] + extra)
        if b.returncode:
            print(b.stderr); sys.exit(1)
        cflags = ["-O3", "-march=native"] if FAST else ["-O2"]
        c = sh(["g++"] + cflags + ["-std=c++17", os.path.join(HERE, name + ".cpp"),
                "-o", os.path.join(OUT, name + "_cpp")])
        if c.returncode:
            print(c.stderr); sys.exit(1)
        if rust:
            r = sh([rust, "-O", os.path.join(HERE, name + ".rs"),
                    "-o", os.path.join(OUT, name + "_rust")])
            if r.returncode:
                print(r.stderr); sys.exit(1)
    return rust

def timed(cmd):
    best = float("inf"); out = None
    for _ in range(RUNS):
        t0 = time.perf_counter(); p = sh(cmd); dt = time.perf_counter() - t0
        if p.returncode:
            print(p.stderr); sys.exit(1)
        out = p.stdout; best = min(best, dt)
    return best, out

def main():
    rust = build_all()
    if rust:
        print(f"{'bench':<8} {'roy':>10} {'c++':>10} {'rust':>10} {'roy/c++':>9}")
    else:
        print("rustc not found, Rust column skipped, no Rust number claimed")
        print(f"{'bench':<8} {'roy':>10} {'c++':>10} {'roy/c++':>9}")
    for name in BENCH:
        tb, ob = timed([os.path.join(OUT, name + "_roy")])
        tc, oc = timed([os.path.join(OUT, name + "_cpp")])
        outputs = [ob, oc]; tr = None
        if rust:
            tr, orr = timed([os.path.join(OUT, name + "_rust")])
            outputs.append(orr)
        if len(set(outputs)) != 1:
            print(f"{name}: OUTPUT MISMATCH {outputs!r}"); sys.exit(1)
        if rust:
            print(f"{name:<8} {tb*1000:>8.1f}ms {tc*1000:>8.1f}ms {tr*1000:>8.1f}ms {tb/tc:>8.2f}x")
        else:
            print(f"{name:<8} {tb*1000:>8.1f}ms {tc*1000:>8.1f}ms {tb/tc:>8.2f}x")
    print("\n(all programs print the same result; best of 3 runs, process start included)")

if __name__ == "__main__":
    main()

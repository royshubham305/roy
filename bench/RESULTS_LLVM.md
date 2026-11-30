# Benchmark results (LLVM backend)

Best of 3 runs, on this machine. Every mode prints the same result for a benchmark, or the run stops.

| bench | o2 | fast | lto | pgo | best |
|---|---|---|---|---|---|
| fib | 13.7ms | 14.1ms | 13.5ms | 13.3ms | pgo (13.3ms) |
| loop | 246.9ms | 245.9ms | 245.1ms | 231.1ms | pgo (231.1ms) |
| sieve | 54.2ms | 50.7ms | 47.9ms | 51.0ms | lto (47.9ms) |
| mapbench | 446.0ms | 451.9ms | 447.9ms | 457.9ms | o2 (446.0ms) |

| parsum serial | 574.8ms | | | | |
| parsum parallel | 540.3ms | | | | 1.06x faster |

Notes: `-O3 -march=native` (--fast) is not always faster than -O2 on these benchmarks. LTO and PGO win on some and not on others. The parallel win is limited by how many cores this machine has; on a machine with more cores it is larger.

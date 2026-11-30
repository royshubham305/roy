# Benchmark results (LLVM backend)

Best of 3 runs, on this machine. Every mode prints the same result for a benchmark, or the run stops.

| bench | o2 | fast | lto | pgo | best |
|---|---|---|---|---|---|
| fib | 10.7ms | 10.7ms | 11.1ms | 11.5ms | o2 (10.7ms) |
| loop | 225.0ms | 226.0ms | 225.3ms | 226.6ms | o2 (225.0ms) |
| sieve | 26.7ms | 27.9ms | 33.2ms | 28.6ms | o2 (26.7ms) |
| mapbench | 219.0ms | 230.1ms | 222.1ms | 236.3ms | o2 (219.0ms) |

| parsum serial | 236.2ms | | | | |
| parsum parallel | 233.8ms | | | | 1.01x faster |

Notes: `-O3 -march=native` (--fast) is not always faster than -O2 on these benchmarks. LTO and PGO win on some and not on others. The parallel win is limited by how many cores this machine has; on a machine with more cores it is larger.

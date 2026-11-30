# Benchmark results

Best of 3 runs, on this machine. Every mode prints the same result for a benchmark, or the run stops.

| bench | o2 | fast | lto | pgo | best |
|---|---|---|---|---|---|
| fib | 14.4ms | 14.1ms | 14.3ms | 9.3ms | pgo (9.3ms) |
| loop | 311.7ms | 315.9ms | 317.9ms | 314.8ms | o2 (311.7ms) |
| sieve | 68.8ms | 68.9ms | 70.1ms | 70.0ms | o2 (68.8ms) |
| mapbench | 400.8ms | 334.5ms | 341.7ms | 324.1ms | pgo (324.1ms) |

| parsum serial | 461.2ms | | | | |
| parsum parallel | 391.2ms | | | | 1.18x faster |

Notes: `-O3 -march=native` (--fast) is not always faster than -O2 on these benchmarks. LTO and PGO win on some and not on others. The parallel win is limited by how many cores this machine has; on a machine with more cores it is larger.

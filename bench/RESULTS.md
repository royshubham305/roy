# Benchmark results

Best of 3 runs, on this machine. Every mode prints the same result for a benchmark, or the run stops.

| bench | o2 | fast | lto | pgo | best |
|---|---|---|---|---|---|
| fib | 22.8ms | 14.4ms | 14.6ms | 9.9ms | pgo (9.9ms) |
| loop | 445.4ms | 461.4ms | 437.7ms | 488.2ms | lto (437.7ms) |
| sieve | 95.1ms | 101.7ms | 100.8ms | 98.1ms | o2 (95.1ms) |
| mapbench | 521.5ms | 479.6ms | 493.5ms | 514.5ms | fast (479.6ms) |

| parsum serial | 664.3ms | | | | |
| parsum parallel | 697.4ms | | | | 0.95x faster |

Notes: `-O3 -march=native` (--fast) is not always faster than -O2 on these benchmarks. LTO and PGO win on some and not on others. The parallel win is limited by how many cores this machine has; on a machine with more cores it is larger.

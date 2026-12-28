# Benchmark results

Best of 3 runs, on this machine. Every mode prints the same result for a benchmark, or the run stops.

| bench | o2 | fast | lto | pgo | best |
|---|---|---|---|---|---|
| fib | 10.9ms | 9.0ms | 8.8ms | 6.3ms | pgo (6.3ms) |
| loop | 229.2ms | 229.2ms | 229.1ms | 229.6ms | lto (229.1ms) |
| sieve | 48.9ms | 46.6ms | 46.0ms | 46.7ms | lto (46.0ms) |
| mapbench | 398.4ms | 387.0ms | 381.5ms | 382.2ms | lto (381.5ms) |

| parsum serial | 520.3ms | | | | |
| parsum parallel | 422.6ms | | | | 1.23x faster |

Notes: `-O3 -march=native` (--fast) is not always faster than -O2 on these benchmarks. LTO and PGO win on some and not on others. The parallel win is limited by how many cores this machine has; on a machine with more cores it is larger.

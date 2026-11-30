# Benchmark results

Best of 3 runs, on this machine. Every mode prints the same result for a benchmark, or the run stops.

| bench | o2 | fast | lto | pgo | best |
|---|---|---|---|---|---|
| fib | 6.1ms | 6.5ms | 6.3ms | 4.4ms | pgo (4.4ms) |
| loop | 227.5ms | 228.0ms | 227.2ms | 228.9ms | lto (227.2ms) |
| sieve | 27.2ms | 26.1ms | 26.7ms | 26.8ms | fast (26.1ms) |
| mapbench | 242.4ms | 204.1ms | 225.7ms | 216.1ms | fast (204.1ms) |

| parsum serial | 234.0ms | | | | |
| parsum parallel | 155.9ms | | | | 1.50x faster |

Notes: `-O3 -march=native` (--fast) is not always faster than -O2 on these benchmarks. LTO and PGO win on some and not on others. The parallel win is limited by how many cores this machine has; on a machine with more cores it is larger.

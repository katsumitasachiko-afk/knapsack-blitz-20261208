# Local verification

All checks passed on CPython **3.13.18**, Linux x86-64, pinned to one logical CPU.
The complete numerical record, raw timings and output digests are in
`verification.json`. These are measurements of generated local inputs, not
official make.fun scores; neither the competition's public input pack nor its
sealed hidden inputs were available.

Reproduce with a Python 3.13 interpreter:

```sh
python3.13 -B test_solver.py
python3.13 -B benchmark_variants.py
```

The first command regenerates its fixtures, computes independent answers,
compares outputs, times fresh processes, and rewrites `verification.json`.
The second prints the algorithm comparisons alone. They need only the Python
standard library. Locally, CPython 3.13.18 was installed as an isolated test tool
using uv; the solver needs no install step or uv at runtime.

## Correctness

| Check | Passed |
| --- | ---: |
| Brute force against the dispatcher / MITM, N <= 20 | 901 cases |
| Packed capacity DP against independent list DP | 890 cases |
| Packed value DP against independent minimum-weight list DP | 400 cases |
| Pareto frontier against independent list DP | 100 cases |
| Exact per-weight truncation against list DP | 100 cases |
| Permutation, weight scaling, and adding an unusable item | 300 checks |
| Safety dispatch deliberately outside all four input promises | 1 case |

The brute-force oracle visits feasible subsets without value-based pruning;
one N=20 all-fit case forces all `2**20` subsets. Another 300 cases use weights
up to `10**12`, values up to `10**9`, and an exact-fit subset. Lane tests include
powers-of-two boundaries to expose carry/borrow mistakes. The example
`0 / 11` was reconstructed as `N=0,W=0` followed by `(3,5),(4,6),W=7` and passed.
This is a reconstruction from the rule's correction, not a fetched kit example.

Larger capacity and value workloads use textbook DP oracles independent of the
packed representation. Larger MITM workloads use a separate oracle that builds
subsets by least-significant-bit indices and joins two sorted lists with two
pointers, rather than the solver's packed-key binary search. Adversarial MITM
answers also follow directly from powers of two or item-count bounds.

## Algorithm comparisons

One warm-up, then seven measurements; CPU time in milliseconds, median shown.
Each invocation checks its answer. Timings include mask construction and other
per-call setup. All compared implementations agree.

| Capacity workload | Packed SWAR | List DP | `array('q')` DP |
| --- | ---: | ---: | ---: |
| N=200, W=10000, exactly 2,000,000 cells | 25.837 | 212.827 | 372.572 |
| N=150, W=8000, correlated values | 7.986 | 94.407 | 127.974 |
| N=100, W=650 | 0.881 | 4.271 | 7.557 |
| N=20000, W=60, ungrouped | 24.851 | 45.931 | 83.628 |
| N=31, W=64516, 1,999,996 cells | 27.487 | 213.515 | 386.898 |

For N=20000 and W=60, exact per-weight truncation followed by packed DP took
**4.457 ms**, including grouping and sorting. Keep only the best `W // weight`
items of each equal weight: a feasible subset cannot use more, and any discarded
item can be replaced by an unused retained item of equal weight and greater or
equal value. Grouping is selected when `n > 4 * W` on the capacity path.

| Value workload | Packed min-weight DP | List min-weight DP |
| --- | ---: | ---: |
| N=500, sum(value)=4000, exactly 2,000,000 cells | 37.439 | 95.704 |
| N=500, values 1–4, large weights | 12.426 | 30.291 |

| MITM item count | Packed keys | Original tuples |
| --- | ---: | ---: |
| 12 | 0.038 | 0.040 |
| 20 | 0.573 | 0.731 |
| 26 | 5.097 | 9.316 |
| 30 | 23.183 | 47.255 |

The selected implementation therefore uses SWAR for both dense DP paths,
grouping in the many-item/small-capacity regime, and packed keys for MITM.

## Whole-process workloads

Every row below passed six fresh runs with hash seeds 0–5. The first is a
warm-up; the remaining five timings include interpreter startup, parsing, file
I/O and chmod. CPU is child user+system time, with no null-entry correction.
The ten public descriptions of hidden batch shapes were used to create the
first ten corresponding workloads; their actual inputs remain sealed.

| Generated workload | Cases | Items | Median CPU ms | Median wall ms |
| --- | ---: | ---: | ---: | ---: |
| 16 edge cases | 16 | 32 | 27.376 | 29.984 |
| 1500 random small cases | 1500 | 9471 | 39.782 | 42.478 |
| Three all-fit cases | 3 | 45000 | 54.223 | 57.201 |
| N=20000, only 250 usable, W=4000 | 1 | 20000 | 48.383 | 51.249 |
| 40 mixed cases | 40 | 3451 | 51.790 | 54.567 |
| MITM N=26/28/30 | 3 | 84 | 84.058 | 86.981 |
| Correlated N=150, W=8000 | 1 | 150 | 37.358 | 40.035 |
| N=20000, W=60 | 1 | 20000 | 45.781 | 48.531 |
| 20 practice-shaped capacity cases | 20 | 1998 | 43.917 | 46.613 |
| Two N=500 value cases | 2 | 1000 | 53.322 | 56.037 |
| Adversarial MITM N=30, three cases | 3 | 90 | 85.735 | 88.432 |
| Value bound exactly 2,000,000 | 1 | 500 | 67.857 | 70.620 |
| Capacity bound exactly 2,000,000 | 1 | 200 | 59.613 | 62.723 |
| Capacity bound 1,999,996, wide dimension | 1 | 31 | 60.572 | 63.250 |
| Maximum N, W, total test items, and zero values | 4 | 60000 | 49.298 | 52.022 |
| T=2000 empty cases | 2000 | 0 | 29.283 | 31.948 |

The largest observed wall time among these measured runs was **98.844 ms**.
Every local run stayed within the corresponding 1.0–1.6 second rule cap.
Those margins do not establish a platform time or placement: the sandbox's
hardware, CPython build, scheduling and clock differ from this environment.

N=30 with W=`10**18` necessarily fits every item, because each weight is at most
`10**12`. That requested edge is tested as an all-fit case; N=30 with about half
the total weight exercises MITM separately. Capacity-bound stress fixtures have
total weight above W so they actually reach packed DP.

## File contract and determinism

Fresh process tests run with cwd `/`, `-P -s`, a read-only `main.py`, read-only
input, a 1 GiB address-space limit, one CPU affinity, fd 0 actually closed, and
UID/GID 65534 when launched as root. This checks the relevant file contract
locally; it is not a recreation of gVisor, network isolation or no-swap limits.

- All 16 batches produced exactly their independent expected bytes on six runs
  each: **96 matching process runs**, with SHA-256 recorded per output file.
- Every output file had mode **0644**. File-mode runs emitted no stdout/stderr.
- One process read all three `.in` files, ignored an unrelated `.txt`, and wrote
  precisely the three matching `.out` files.
- Relative env paths resolved against the script directory with cwd `/`.
- With no `.in` file, stdin fallback returned `0\n11\n`; absent input with a
  closed stdin exited successfully.

Source tested: `main.py` SHA-256
`178c042b1aa6aeb0f82025b163718e9540fc14d902b0747550f684e3cc3bb014`.

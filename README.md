# knapsack-blitz-20261208

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/katsumitasachiko-afk/knapsack-blitz-20261208/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/katsumitasachiko-afk/knapsack-blitz-20261208/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in Python 3.13, using only the standard library.
It chooses an algorithm per case from the competition's four guaranteed bounds:
an all-fit sum, meet-in-the-middle, capacity DP, or minimum-weight value DP.
Both dense DP paths pack guarded fields into Python integers and update many
states in parallel. A Pareto frontier supplies an exact safety path.

## Run it

The program reads every `*.in` file from `MAKEFUN_INPUT_DIR` (default `/input`)
and writes the corresponding `*.out` file to `MAKEFUN_OUTPUT_DIR` (default
`/output`). Each answer is a decimal integer on its own line. Output files are
readable with mode 0644.

```sh
MAKEFUN_INPUT_DIR=/input MAKEFUN_OUTPUT_DIR=/output python3.13 -P -s /absolute/path/to/main.py
```

It works with cwd `/` and closed stdin. Relative environment paths resolve
against `main.py`'s directory. If the output directory already exists, its own
permissions are preserved. For a local input/output directory pair, use:

```sh
MAKEFUN_INPUT_DIR=local-input MAKEFUN_OUTPUT_DIR=local-output python3.13 main.py
```

When no `.in` files exist, a local stdin fallback is also available:

```sh
MAKEFUN_INPUT_DIR=/nonexistent python3.13 main.py < sample.in
```

The grader uses files; stdin is closed and stdout is not read there.

## Input and output

The first line is `T`. Each case starts with `N W`, followed by N lines of
`weight value`. Items are available once each; the answer is the largest total
value whose total weight is at most W.

```text
2
0 0
2 7
3 5
4 6
```

```text
0
11
```

This reconstructs the corrected 0/11 example described in the rules. In the
second case both items fit exactly and their values sum to 11.

## Algorithms and correctness

- Drop items heavier than W and items of value zero; return the value sum when
  all remaining items fit.
- For at most 30 remaining items, enumerate two halves. Each pair of weight and
  value is encoded in an integer, sorted by weight, pruned to prefix value
  maxima, and joined with binary search, including exact-capacity fits.
- When `n * W <= 2_000_000`, use capacity DP with packed maximum-value lanes.
  For many items and small W, first keep only the best `W // weight` values at
  each equal weight, an exact reduction.
- Otherwise, when `n * sum(value) <= 2_000_000`, use packed minimum-weight lanes
  over exact values. A finite infinity larger than every subset weight handles
  unreachable values.
- Outside those promised regimes, use an exact nondominated weight/value
  frontier. Its size can be exponential, so performance outside the official
  input promises is not bounded by the competition's DP limits.

Guard bits prevent arithmetic from crossing lane boundaries. Each update reads
the state before that item, so an item is never reused. The implementation uses
integer arithmetic throughout and has no runtime network or random dependency.

## Verification

`test_solver.py` generates independent fixtures and oracles. It passed 901
brute-force cases, 890 capacity lane cases, 400 value lane cases, plus grouping,
Pareto and metamorphic checks. Six fresh processes for each of 16 larger batches
produced identical expected bytes, with cwd `/`, closed stdin and a 1 GiB memory
limit. Local process tests used CPython 3.13.18 and one CPU affinity.

At exactly two million capacity cells, packed DP took a local median 25.84 ms
versus 212.83 ms for list DP; at N=30 packed MITM took 23.18 ms versus 47.25 ms
for tuple MITM. These measurements do not establish an official score or rank.

```sh
python3.13 -B test_solver.py
```

Read [RESEARCH.md](RESEARCH.md) for the rules and leaderboard research written
before implementation, [TESTS.md](TESTS.md) for methodology and timings, and
[verification.json](verification.json) for the detailed measured results.

---

<sub>Built for [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards</sub>

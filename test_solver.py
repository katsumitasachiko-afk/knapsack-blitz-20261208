"""Independent correctness checks, generated workloads, and file-harness timing.

Run with Python 3.13. Fixtures are generated from seeds, never official inputs.
The report and temporary fixtures are local verification artifacts.
"""

import hashlib
import json
import os
from pathlib import Path
import platform
import random
import resource
import statistics
import subprocess
import sys
import tempfile
import time

import main
from benchmark_variants import capacity_list, value_list, comparisons


BASE = Path(__file__).resolve().parent
SEED = 20261208


def brute_force(items, capacity):
    """Visit every feasible subset, with no value-based pruning or DP."""
    answer = 0
    stack = [(0, 0, 0)]
    count = len(items)
    while stack:
        index, weight, value = stack.pop()
        if index == count:
            if value > answer:
                answer = value
            continue
        stack.append((index + 1, weight, value))
        item_weight, item_value = items[index]
        if weight + item_weight <= capacity:
            stack.append((index + 1, weight + item_weight, value + item_value))
    return answer


def frontier_oracle(items, capacity):
    """Dictionary-based exact oracle, including equal-weight deduplication."""
    states = {0: 0}
    for weight, value in items:
        candidates = states.copy()
        for old_weight, old_value in states.items():
            new_weight = old_weight + weight
            new_value = old_value + value
            if new_weight <= capacity and new_value > candidates.get(new_weight, -1):
                candidates[new_weight] = new_value
        states = {}
        best = -1
        for weight in sorted(candidates):
            value = candidates[weight]
            if value > best:
                states[weight] = value
                best = value
    return max(states.values())


def subset_join_oracle(items, capacity):
    """Independent MITM: bit-index enumeration and a two-pointer sorted join."""
    halves = []
    split = len(items) // 2
    for half in (items[:split], items[split:]):
        size = 1 << len(half)
        weights = [0] * size
        values = [0] * size
        for mask in range(1, size):
            lowest = mask & -mask
            previous = mask ^ lowest
            weight, value = half[lowest.bit_length() - 1]
            weights[mask] = weights[previous] + weight
            values[mask] = values[previous] + value
        halves.append(sorted(zip(weights, values)))
    right = halves[1]
    index = 0
    best_right = -1
    answer = 0
    for weight, value in reversed(halves[0]):
        while index < len(right) and right[index][0] + weight <= capacity:
            if right[index][1] > best_right:
                best_right = right[index][1]
            index += 1
        if best_right >= 0 and value + best_right > answer:
            answer = value + best_right
    return answer


def encode(cases):
    lines = [str(len(cases))]
    for items, capacity in cases:
        lines.append(f"{len(items)} {capacity}")
        lines.extend(f"{weight} {value}" for weight, value in items)
    return ("\n".join(lines) + "\n").encode("ascii")


def check_promises(cases):
    assert 1 <= len(cases) <= 2000
    assert sum(len(items) for items, _ in cases) <= 60000
    for items, capacity in cases:
        assert len(items) <= 20000 and 0 <= capacity <= 10**18
        assert all(1 <= w <= 10**12 and 0 <= v <= 10**9 for w, v in items)
        usable = [(w, v) for w, v in items if w <= capacity]
        count = len(usable)
        assert (count * capacity <= main.LIMIT
                or count * sum(v for _, v in usable) <= main.LIMIT
                or count <= 30
                or sum(w for w, _ in usable) <= capacity)


def correctness():
    rng = random.Random(SEED + 1)
    counts = {"brute_force_cases": 0, "capacity_lane_cases": 0,
              "value_lane_cases": 0, "pareto_cases": 0,
              "grouping_cases": 0, "metamorphic_checks": 0}
    # The first input here reconstructs the rules' corrected example 0 / 11.
    sample = b"2\n0 0\n2 7\n3 5\n4 6\n"
    assert main.solve(sample) == b"0\n11\n"
    for index in range(600):
        count = rng.randrange(21)
        capacity = rng.randrange(81)
        items = [(rng.randrange(1, 41), rng.randrange(101)) for _ in range(count)]
        expected = brute_force(items, capacity)
        assert main.solve_case(items, capacity) == expected, (items, capacity)
        counts["brute_force_cases"] += 1
        if index < 100:
            shuffled = items.copy()
            rng.shuffle(shuffled)
            assert main.solve_case(shuffled, capacity) == expected
            scaled = [(w * 10**9, v) for w, v in items]
            assert main.solve_case(scaled, capacity * 10**9) == expected
            assert main.solve_case(items + [(capacity + 1, 10**9)], capacity) == expected
            counts["metamorphic_checks"] += 3
    # Force all 2**20 subsets to be visited in a separate brute-force case.
    items = [(rng.randrange(1, 20), rng.randrange(101)) for _ in range(20)]
    capacity = sum(w for w, _ in items)
    assert main.solve_case(items, capacity) == brute_force(items, capacity)
    counts["brute_force_cases"] += 1
    for _ in range(600):
        capacity = rng.randrange(1, 151)
        items = [(rng.randrange(1, capacity + 1), rng.randrange(1, 10**9 + 1))
                 for _ in range(rng.randrange(1, 81))]
        total = sum(v for _, v in items)
        expected = capacity_list(items, capacity)
        assert main.capacity_packed(items, capacity, total) == expected
        counts["capacity_lane_cases"] += 1
        if counts["capacity_lane_cases"] <= 100:
            assert main.pareto(items, capacity) == expected
            counts["pareto_cases"] += 1
    for _ in range(400):
        items = [(rng.randrange(1, 10**12 + 1), rng.randrange(1, 9))
                 for _ in range(rng.randrange(2, 81))]
        total_weight = sum(w for w, _ in items)
        capacity = rng.randrange(total_weight)
        total = sum(v for _, v in items)
        expected = value_list(items, capacity, total, total_weight)
        assert main.value_packed(items, capacity, total, total_weight) == expected
        counts["value_lane_cases"] += 1
    for _ in range(100):
        capacity = rng.randrange(1, 61)
        items = [(rng.randrange(1, capacity + 1), rng.randrange(1, 10**9 + 1))
                 for _ in range(rng.randrange(250, 501))]
        expected = capacity_list(items, capacity)
        assert main.solve_case(items, capacity) == expected
        assert main.capacity_grouped(items, capacity, sum(v for _, v in items)) == expected
        counts["grouping_cases"] += 1
    for _ in range(300):
        items = [(rng.randrange(1, 10**12 + 1), rng.randrange(1, 10**9 + 1))
                 for _ in range(rng.randrange(2, 21))]
        capacity = sum(w for w, _ in items[::2])  # An exact-fit subset exists.
        expected = brute_force(items, capacity)
        assert main.meet_in_middle(items, capacity) == expected
        assert subset_join_oracle(items, capacity) == expected
        counts["brute_force_cases"] += 1
    # Powers of two put lane values on carry/borrow boundaries.
    for power in range(1, 30):
        items = [(1, (1 << power) - 1), (2, 1), (3, 1), (4, 10**9)]
        for capacity in range(1, 11):
            usable = [(w, v) for w, v in items if w <= capacity]
            total = sum(v for _, v in usable)
            assert main.capacity_packed(usable, capacity, total) == brute_force(items, capacity)
            counts["capacity_lane_cases"] += 1
    # Deliberately outside all four input promises: exercise the safety dispatch.
    assert main.solve_case([(10**12, 10**9)] * 31, 15 * 10**12) == 15 * 10**9
    counts["outside_promise_fallback_cases"] = 1
    return counts


def workloads():
    rng = random.Random(SEED + 2)
    batches = {}

    def add(name, cases, answers, cap):
        check_promises(cases)
        batches[name] = {"cases": cases, "answers": answers, "cap_seconds": cap}

    edges = [([], 0), ([], 9), ([(1, 8)], 0), ([(8, 6), (9, 7)], 7),
             ([(7, 11)], 7), ([(1, 0), (2, 0)], 2), ([(2, 3)] * 4, 4),
             ([(3, 5), (4, 6)], 7), ([(2, 3), (3, 4)], 4),
             ([(2, 3), (3, 4), (4, 5)], 6),
             ([(10**12, 10**9)] * 3, 10**18),
             ([(10**12, 10**9)] * 3, 2 * 10**12),
             ([(1, 10**9), (1, 10**9)], 1),
             ([(9, 0), (2, 8), (2, 8)], 4),
             ([(2, 2), (3, 3), (3, 3)], 5), ([(1, 0)], 0)]
    add("edges_16", edges, [brute_force(a, w) for a, w in edges], 1)
    cases = [([(rng.randrange(1, 41), rng.randrange(101))
               for _ in range(rng.randrange(1, 13))], rng.randrange(61))
             for _ in range(1500)]
    add("small_random_1500", cases, [brute_force(a, w) for a, w in cases], 1.5)
    first = [(rng.randrange(1, 10**12 + 1), rng.randrange(10**9 + 1))
             for _ in range(15000)]
    second = [(rng.randrange(1, 10**12 + 1), rng.randrange(10**9 + 1))
              for _ in range(15000)]
    third = [(rng.randrange(1, 10**7), rng.randrange(10**9 + 1))
             for _ in range(10000)]
    third += [(rng.randrange(9 * 10**11 + 1, 10**12 + 1), rng.randrange(10**9 + 1))
              for _ in range(5000)]
    cases = [(first, sum(w for w, _ in first)), (second, 10**18), (third, 9 * 10**11)]
    add("all_fit_45000_items", cases,
        [sum(v for weight, v in a if weight <= w) for a, w in cases], 1.5)
    sparse = [(rng.randrange(1, 4001), rng.randrange(1, 10**9 + 1)) for _ in range(250)]
    sparse += [(rng.randrange(4001, 10**12 + 1), rng.randrange(10**9 + 1))
               for _ in range(19750)]
    rng.shuffle(sparse)
    add("sparse_usable_20000", [(sparse, 4000)],
        [capacity_list([(w, v) for w, v in sparse if w <= 4000], 4000)], 1.5)
    cases, answers = [], []
    for _ in range(10):
        w = rng.randrange(200, 501)
        a = [(rng.randrange(1, w + 1), rng.randrange(1, 10**9 + 1))
             for _ in range(rng.randrange(40, 81))]
        cases.append((a, w))
        answers.append(capacity_list(a, w))
    for _ in range(10):
        a = [(rng.randrange(10**8, 10**12 + 1), rng.randrange(11))
             for _ in range(rng.randrange(40, 81))]
        w = sum(weight for weight, _ in a) // 3
        cases.append((a, w))
        answers.append(value_list(a, w, sum(v for _, v in a), sum(x for x, _ in a)))
    for _ in range(10):
        a = [(rng.randrange(10**11, 10**12 + 1), rng.randrange(10**8, 10**9 + 1))
             for _ in range(rng.randrange(12, 27))]
        w = sum(weight for weight, _ in a) // 2
        cases.append((a, w))
        answers.append(subset_join_oracle(a, w))
    for _ in range(10):
        a = [(rng.randrange(1, 10**12 + 1), rng.randrange(10**9 + 1))
             for _ in range(rng.randrange(50, 301))]
        cases.append((a, 10**18))
        answers.append(sum(v for _, v in a))
    add("mixed_40", cases, answers, 1.5)
    cases, answers = [], []
    for count in (26, 28, 30):
        a = [(rng.randrange(10**11, 10**12 + 1), rng.randrange(10**8, 10**9 + 1))
             for _ in range(count)]
        if count == 30:
            a = [(w, min(10**9, w // 1000 + rng.randrange(-1000, 1001))) for w, _ in a]
        w = sum(weight for weight, _ in a) * rng.randrange(40, 61) // 100
        cases.append((a, w))
        answers.append(subset_join_oracle(a, w))
    add("mitm_26_28_30", cases, answers, 1.6)
    cases = [([(1 << i, 1 << i) for i in range(30)], (1 << 29) + 12345),
             ([(10**12, 10**9)] * 30, 15 * 10**12),
             ([(10**12 - i, 1) for i in range(30)], 15 * 10**12 - 200)]
    add("mitm_adversarial_30", cases, [cases[0][1], 15 * 10**9, 15], 1.6)
    a = [(rng.randrange(1, 4001), 0) for _ in range(150)]
    a = [(w, w + 800 + rng.randrange(-5, 6)) for w, _ in a]
    add("capacity_correlated_150", [(a, 8000)], [capacity_list(a, 8000)], 1.6)
    a = [(rng.randrange(1, 61), rng.randrange(1, 10**9 + 1)) for _ in range(20000)]
    add("capacity_20000_W60", [(a, 60)], [capacity_list(a, 60)], 1.6)
    cases = []
    for _ in range(20):
        w = rng.randrange(500, 801)
        a = [(rng.randrange(1, w // 2 + 1), rng.randrange(1, 10**6 + 1))
             for _ in range(rng.randrange(80, 121))]
        cases.append((a, w))
    add("practice_20", cases, [capacity_list(a, w) for a, w in cases], 1.6)
    cases = []
    for _ in range(2):
        a = [(rng.randrange(10**9, 10**12 + 1), rng.randrange(1, 5)) for _ in range(500)]
        cases.append((a, sum(w for w, _ in a) * 3 // 10))
    add("value_500_twice", cases,
        [value_list(a, w, sum(v for _, v in a), sum(x for x, _ in a)) for a, w in cases], 1.6)
    a = [(rng.randrange(1, 10**12 + 1), 7 if i % 2 else 9) for i in range(500)]
    w = sum(x for x, _ in a) * 3 // 10
    add("bound_value_exactly_2m", [(a, w)],
        [value_list(a, w, 4000, sum(x for x, _ in a))], 1.6)
    a = [(rng.randrange(1, 301), rng.randrange(1, 10**9 + 1)) for _ in range(200)]
    add("bound_capacity_exactly_2m", [(a, 10000)], [capacity_list(a, 10000)], 1.6)
    a = [(rng.randrange(1, 6001), rng.randrange(1, 10**9 + 1)) for _ in range(31)]
    add("bound_capacity_wide_nearly_2m", [(a, 64516)], [capacity_list(a, 64516)], 1.6)
    cases = [([(10**12, 10**9)] * 30, 10**18),
             ([(10**12, 10**9)] * 20000, 10**18),
             ([(1, 0)] * 20000, 0), ([(1, 0)] * 19970, 10**18)]
    add("max_sizes_zero_values", cases, [30 * 10**9, 20000 * 10**9, 0, 0], 1.6)
    add("T2000_empty", [([], i) for i in range(2000)], [0] * 2000, 1.5)
    return batches


def child_setup():
    resource.setrlimit(resource.RLIMIT_AS, (1024 * 1024 * 1024, 1024 * 1024 * 1024))
    os.close(0)
    if os.geteuid() == 0:
        os.setgid(65534)
        os.setuid(65534)


def execute(input_dir, output_dir, script, hash_seed="0", relative=False):
    env = os.environ.copy()
    env.update(MAKEFUN_INPUT_DIR=str(input_dir), MAKEFUN_OUTPUT_DIR=str(output_dir),
               MAKEFUN_BOT_DIR=str(script.parent), PYTHONHASHSEED=hash_seed)
    if relative:
        env["MAKEFUN_INPUT_DIR"] = str(input_dir.relative_to(script.parent))
        env["MAKEFUN_OUTPUT_DIR"] = str(output_dir.relative_to(script.parent))
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    started = time.perf_counter_ns()
    result = subprocess.run([sys.executable, "-B", "-P", "-s", str(script)],
                            cwd="/", env=env, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, timeout=10, preexec_fn=child_setup)
    wall = (time.perf_counter_ns() - started) / 1_000_000
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = ((after.ru_utime + after.ru_stime) - (before.ru_utime + before.ru_stime)) * 1000
    assert result.returncode == 0, result.stderr.decode()
    assert result.stdout == b"" and result.stderr == b"", result
    return {"wall_ms": wall, "child_cpu_ms": cpu}


def file_tests(batches):
    results = {}
    with tempfile.TemporaryDirectory(prefix="knapsack-local-", dir="/tmp/opencode") as folder:
        root = Path(folder)
        root.chmod(0o755)
        script = root / "main.py"
        script.write_bytes((BASE / "main.py").read_bytes())
        script.chmod(0o444)
        for name, batch in batches.items():
            group = root / name
            group.mkdir(mode=0o755)
            input_dir = group / "input"
            input_dir.mkdir(mode=0o755)
            input_file = input_dir / (name + ".in")
            input_file.write_bytes(encode(batch["cases"]))
            input_file.chmod(0o444)
            expected = ("\n".join(map(str, batch["answers"])) + "\n").encode("ascii")
            assert main.solve(input_file.read_bytes()) == expected, name
            digests, timings, modes = [], [], []
            for run in range(6):
                output_dir = group / f"output{run}"
                output_dir.mkdir()
                output_dir.chmod(0o777)
                timing = execute(input_dir, output_dir, script, str(run), relative=(run == 5))
                output_file = output_dir / (name + ".out")
                actual = output_file.read_bytes()
                assert actual == expected, name
                modes.append(oct(output_file.stat().st_mode & 0o777))
                assert modes[-1] == "0o644"
                digests.append(hashlib.sha256(actual).hexdigest())
                if run:
                    timings.append(timing)
            assert len(set(digests)) == 1
            results[name] = {"cases": len(batch["cases"]),
                             "items": sum(len(a) for a, _ in batch["cases"]),
                             "input_bytes": input_file.stat().st_size,
                             "sha256_output": digests[0], "identical_runs": 6,
                             "output_mode": "0644", "cap_seconds": batch["cap_seconds"],
                             "timings": timings,
                             "median_wall_ms": statistics.median(t["wall_ms"] for t in timings),
                             "median_child_cpu_ms": statistics.median(t["child_cpu_ms"] for t in timings)}
            assert max(t["wall_ms"] for t in timings) < batch["cap_seconds"] * 1000
            print(f"PASS {name}: {results[name]['median_child_cpu_ms']:.3f} ms CPU, "
                  f"{results[name]['median_wall_ms']:.3f} ms wall", flush=True)
        # A single invocation must read every *.in, ignore unrelated files,
        # and preserve case ordering inside each independently named output.
        input_dir = root / "multiple_input"
        output_dir = root / "multiple_output"
        input_dir.mkdir(mode=0o755)
        output_dir.mkdir()
        output_dir.chmod(0o777)
        for name in ("edges_16", "T2000_empty", "practice_20"):
            (input_dir / (name + ".in")).write_bytes(encode(batches[name]["cases"]))
        (input_dir / "ignore.txt").write_text("not an input", encoding="ascii")
        execute(input_dir, output_dir, script)
        assert {p.name for p in output_dir.iterdir()} == {
            "edges_16.out", "T2000_empty.out", "practice_20.out"}
        for path in output_dir.iterdir():
            assert hashlib.sha256(path.read_bytes()).hexdigest() == results[path.stem]["sha256_output"]
        # EOF stdin and actually closed stdin both succeed without an input file.
        empty = root / "empty"
        empty.mkdir(mode=0o755)
        result = subprocess.run([sys.executable, "-B", str(script)],
                                input=b"2\n0 0\n2 7\n3 5\n4 6\n", cwd="/",
                                env=dict(os.environ, MAKEFUN_INPUT_DIR=str(empty)),
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=5)
        assert result.returncode == 0 and result.stdout == b"0\n11\n" and not result.stderr
        execute(empty, output_dir, script)
    return results


def run():
    # Fixture directories must be traversable by the grader's separate UID.
    os.umask(0o022)
    if hasattr(os, "sched_getaffinity"):
        cpu = min(os.sched_getaffinity(0))
        os.sched_setaffinity(0, {cpu})
    print("Independent correctness checks...", flush=True)
    checks = correctness()
    print("PASS correctness", checks, flush=True)
    print("Building independent synthetic workload answers...", flush=True)
    batches = workloads()
    print("File harness tests: cwd /, fd 0 closed, unprivileged where available...", flush=True)
    files = file_tests(batches)
    print("Comparing SWAR, list and array variants...", flush=True)
    variants = comparisons()
    report = {"status": "passed", "seed": SEED,
              "python": sys.version, "python_executable": sys.executable,
              "platform": platform.platform(), "one_cpu_affinity": sorted(os.sched_getaffinity(0)),
              "unprivileged_uid": 65534 if os.geteuid() == 0 else os.geteuid(),
              "main_sha256": hashlib.sha256((BASE / "main.py").read_bytes()).hexdigest(),
              "correctness": checks, "public_example_reconstructed": {"answers": [0, 11], "passed": True},
              "file_harness": {"cwd": "/", "stdin_fd": "closed", "runs_per_batch": 6,
                               "all_bytes_identical": True, "all_output_modes": "0644",
                               "multi_file": "passed", "relative_env_paths": "passed",
                               "stdin_fallback": "passed", "empty_closed_stdin": "passed"},
              "workloads": files, "variants": variants,
              "limitations": ["Synthetic inputs only; no official public kit or hidden input was available.",
                              "Local CPU times include no platform null-entry correction and predict no rank.",
                              "The installed CPython 3.13 build is not the platform pinned image."]}
    (BASE / "verification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("PASS: verification.json written", flush=True)


if __name__ == "__main__":
    run()

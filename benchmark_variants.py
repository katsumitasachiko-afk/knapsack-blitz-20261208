"""Local reference implementations and reproducible algorithm comparisons."""

from array import array
from bisect import bisect_right
from statistics import median
from time import process_time_ns
import json
import random

from main import capacity_packed, capacity_grouped, value_packed, meet_in_middle


def meet_in_middle_tuple(items, capacity):
    """Original tuple representation, retained as a measured baseline."""
    split = len(items) // 2
    right = [(0, 0)]
    for weight, value in items[split:]:
        right += [(old_weight + weight, old_value + value)
                  for old_weight, old_value in right
                  if old_weight + weight <= capacity]
    right.sort()
    weights = []
    values = []
    best = -1
    for weight, value in right:
        if value > best:
            weights.append(weight)
            values.append(value)
            best = value
    left = [(0, 0)]
    for weight, value in items[:split]:
        left += [(old_weight + weight, old_value + value)
                 for old_weight, old_value in left
                 if old_weight + weight <= capacity]
    answer = 0
    search = bisect_right
    for weight, value in left:
        candidate = value + values[search(weights, capacity - weight) - 1]
        if candidate > answer:
            answer = candidate
    return answer


def capacity_list(items, capacity, total_value=None):
    dp = [0] * (capacity + 1)
    for weight, value in items:
        for room in range(capacity, weight - 1, -1):
            candidate = dp[room - weight] + value
            if candidate > dp[room]:
                dp[room] = candidate
    return dp[capacity]


def capacity_array(items, capacity, total_value=None):
    dp = array("q", [0]) * (capacity + 1)
    for weight, value in items:
        for room in range(capacity, weight - 1, -1):
            candidate = dp[room - weight] + value
            if candidate > dp[room]:
                dp[room] = candidate
    return dp[capacity]


def value_list(items, capacity, total_value, total_weight):
    infinity = total_weight + 1
    dp = [0] + [infinity] * total_value
    reached = 0
    for weight, value in items:
        reached += value
        for score in range(reached, value - 1, -1):
            candidate = dp[score - value] + weight
            if candidate < dp[score]:
                dp[score] = candidate
    return next(score for score in range(total_value, -1, -1)
                if dp[score] <= capacity)


def measure(function, arguments, repeats=7):
    expected = function(*arguments)
    timings = []
    for _ in range(repeats):
        start = process_time_ns()
        answer = function(*arguments)
        elapsed = process_time_ns() - start
        assert answer == expected
        timings.append(elapsed / 1_000_000)
    return {"answer": expected, "cpu_ms": timings, "median_cpu_ms": median(timings)}


def fixtures():
    rng = random.Random(20261208)
    cap = {}
    for name, count, capacity, max_weight in (
        ("capacity_2m", 200, 10_000, 300),
        ("capacity_correlated", 150, 8_000, 4_000),
        ("practice_single", 100, 650, 325),
        ("many_items_tiny_capacity", 20_000, 60, 60),
        ("capacity_wide", 31, 64_516, 6_000),
    ):
        items = [(rng.randint(1, max_weight), rng.randint(1, 10**9))
                 for _ in range(count)]
        if name == "capacity_correlated":
            items = [(weight, weight + 800 + rng.randint(-5, 5))
                     for weight, _ in items]
        cap[name] = (items, capacity, sum(value for _, value in items))
    val = {}
    items = [(rng.randint(10**9, 10**12), 8) for _ in range(500)]
    val["value_2m"] = (items, sum(w for w, _ in items) * 3 // 10,
                       4_000, sum(w for w, _ in items))
    items = [(rng.randint(10**9, 10**12), rng.randint(1, 4)) for _ in range(500)]
    val["value_hidden_shape"] = (items, sum(w for w, _ in items) * 3 // 10,
                                 sum(v for _, v in items), sum(w for w, _ in items))
    return cap, val


def comparisons():
    cap, val = fixtures()
    results = {"capacity": {}, "value": {}, "mitm": {}}
    for name, arguments in cap.items():
        functions = [capacity_packed, capacity_list, capacity_array]
        if name == "many_items_tiny_capacity":
            functions.append(capacity_grouped)
        rows = {function.__name__: measure(function, arguments)
                for function in functions}
        assert len({row["answer"] for row in rows.values()}) == 1
        results["capacity"][name] = rows
    for name, arguments in val.items():
        rows = {function.__name__: measure(function, arguments)
                for function in (value_packed, value_list)}
        assert len({row["answer"] for row in rows.values()}) == 1
        results["value"][name] = rows
    rng = random.Random(20261211)
    for count in (12, 20, 26, 30):
        items = [(rng.randrange(10**11, 10**12 + 1), rng.randrange(10**8, 10**9 + 1))
                 for _ in range(count)]
        arguments = (items, sum(w for w, _ in items) // 2)
        rows = {function.__name__: measure(function, arguments)
                for function in (meet_in_middle, meet_in_middle_tuple)}
        assert len({row["answer"] for row in rows.values()}) == 1
        results["mitm"][f"N{count}"] = rows
    return results


if __name__ == "__main__":
    print(json.dumps(comparisons(), indent=2))

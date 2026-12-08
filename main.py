"""Exact 0/1 knapsack, using guarded integer lanes for dense dynamic programs."""

import os
import sys
from bisect import bisect_left


LIMIT = 2_000_000


def capacity_packed(items, capacity, total_value):
    """Lane c holds the best value with weight at most c."""
    payload = total_value.bit_length()
    width = payload + 1
    full = (1 << ((capacity + 1) * width)) - 1
    repeat = full // ((1 << width) - 1)
    guards = repeat << payload
    state = 0
    for weight, value in items:
        # All payloads are below 2**payload, even after adding this item.
        # The guard makes each subtraction independent of adjacent lanes.
        candidate = ((state + value * repeat) << (weight * width)) & full
        better = ((candidate | guards) - state) & guards
        select = better - (better >> payload)
        state ^= (state ^ candidate) & select
    return state >> (capacity * width)


def value_packed(items, capacity, total_value, total_weight):
    """Lane v holds the minimum weight for exact value v; infinity is finite."""
    infinity = total_weight + 1
    payload = (2 * infinity).bit_length()
    width = payload + 1
    bits = (total_value + 1) * width
    full = (1 << bits) - 1
    repeat = full // ((1 << width) - 1)
    guards = repeat << payload
    state = infinity * (repeat - 1)
    for weight, value in items:
        shift = value * width
        low_lanes = repeat >> (bits - shift)
        candidate = (((state + weight * repeat) << shift)
                     | (infinity * low_lanes)) & full
        better = ((state | guards) - candidate) & guards
        select = better - (better >> payload)
        state ^= (state ^ candidate) & select
    feasible = ((guards | (capacity * repeat)) - state) & guards
    return (feasible.bit_length() - 1) // width


def meet_in_middle(items, capacity):
    """Pack (weight, value) keys, sort, prune, then binary-search each join."""
    # All subset values, including the final join, fit in these low bits.
    width = sum(v for _, v in items).bit_length()
    mask = (1 << width) - 1
    cutoff = (capacity + 1) << width
    split = len(items) // 2
    right = [0]
    for weight, value in items[split:]:
        item = (weight << width) | value
        right += [new for old in right if (new := old + item) < cutoff]
    right.sort()
    frontier = []
    best = -1
    for key in right:
        value = key & mask
        if value > best:
            frontier.append(key)
            best = value
    left = [0]
    for weight, value in items[:split]:
        item = (weight << width) | value
        left += [new for old in left if (new := old + item) < cutoff]
    answer = 0
    weight_mask = ~mask
    search = bisect_left
    for key in left:
        # The threshold is strictly above every key with weight <= room.
        partner = frontier[search(frontier, cutoff - (key & weight_mask)) - 1]
        candidate = (key + partner) & mask
        if candidate > answer:
            answer = candidate
    return answer


def pareto(items, capacity):
    """Exact safety path; keep only weight/value pairs no other state beats."""
    frontier = [(0, 0)]
    for weight, value in items:
        merged = frontier + [(old_weight + weight, old_value + value)
                             for old_weight, old_value in frontier
                             if old_weight + weight <= capacity]
        merged.sort()
        frontier = []
        best = -1
        for new_weight, new_value in merged:
            if new_value > best:
                frontier.append((new_weight, new_value))
                best = new_value
    return frontier[-1][1]


def capacity_grouped(items, capacity, total_value):
    """At weight w, a feasible subset uses at most capacity // w items."""
    groups = {}
    for weight, value in items:
        if weight in groups:
            groups[weight].append(value)
        else:
            groups[weight] = [value]
    reduced = []
    for weight, values in groups.items():
        values.sort(reverse=True)
        reduced.extend((weight, value) for value in values[:capacity // weight])
    return capacity_packed(reduced, capacity, sum(v for _, v in reduced))


def dispatch(usable, capacity, total_weight, total_value):
    if total_weight <= capacity:
        return total_value
    count = len(usable)
    if count <= 30:
        return meet_in_middle(usable, capacity)
    if count * capacity <= LIMIT:
        if count > 4 * capacity:
            return capacity_grouped(usable, capacity, total_value)
        return capacity_packed(usable, capacity, total_value)
    if count * total_value <= LIMIT:
        return value_packed(usable, capacity, total_value, total_weight)
    return pareto(usable, capacity)


def solve_case(items, capacity):
    if not items or capacity == 0:
        return 0
    usable = []
    total_weight = 0
    total_value = 0
    for weight, value in items:
        if weight <= capacity and value:
            usable.append((weight, value))
            total_weight += weight
            total_value += value
    return dispatch(usable, capacity, total_weight, total_value)


def solve(data):
    numbers = iter(map(int, data.split()))
    tests = next(numbers, 0)
    answers = []
    take = numbers.__next__
    for _ in range(tests):
        count = take()
        capacity = take()
        usable = []
        total_weight = 0
        total_value = 0
        for _ in range(count):
            weight = take()
            value = take()
            if weight <= capacity and value:
                usable.append((weight, value))
                total_weight += weight
                total_value += value
        answers.append(str(dispatch(usable, capacity, total_weight, total_value)))
    return ("\n".join(answers) + ("\n" if answers else "")).encode("ascii")


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if not os.path.isabs(input_dir):
        input_dir = os.path.join(script_dir, input_dir)
    if not os.path.isabs(output_dir):
        output_dir = os.path.join(script_dir, output_dir)
    try:
        with os.scandir(input_dir) as entries:
            names = sorted(entry.name for entry in entries
                           if entry.name.endswith(".in") and entry.is_file())
    except FileNotFoundError:
        names = []
    if names:
        if not os.path.isdir(output_dir):
            os.makedirs(output_dir, mode=0o755, exist_ok=True)
            os.chmod(output_dir, 0o755)
        for name in names:
            with open(os.path.join(input_dir, name), "rb") as source:
                answer = solve(source.read())
            target = os.path.join(output_dir, name[:-3] + ".out")
            with open(target, "wb") as output:
                output.write(answer)
            os.chmod(target, 0o644)
    else:
        try:
            data = sys.stdin.buffer.read()
        except (OSError, ValueError, AttributeError):
            return
        if data:
            sys.stdout.buffer.write(solve(data))


if __name__ == "__main__":
    main()

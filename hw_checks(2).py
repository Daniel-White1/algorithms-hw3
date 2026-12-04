"""Provided test checks for CSCI 3212 Homework 3.

No third-party packages are required for the checks themselves.

Usage:
    python3 hw_checks.py [optional_directory_to_test]

The checks verify behaviour, not implementation details: any correct answer is
accepted, and the algorithms are compared against independent reference
implementations rather than against fixed expected outputs.
"""

import math
import os
import random
import sys
from typing import List, Tuple


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def run_checks(cases: List[Tuple[str, "callable"]]) -> int:
    """Run (name, zero-arg callable) pairs; return process exit status.

    NotImplementedError -> [TODO]; any other exception -> [FAIL].
    """
    failed = 0
    passed = 0

    for name, test in cases:
        try:
            test()
            passed += 1
            print(f"[PASS] {name}")
        except NotImplementedError as error:
            failed += 1
            print(f"[TODO] {name}: {error}")
        except Exception as error:
            failed += 1
            print(f"[FAIL] {name}: {type(error).__name__}: {error}")

    total = len(cases)
    print(f"\n{passed}/{total} checks passed")
    return 1 if failed else 0


# --- Dynamic import helpers with [TODO] reporting ---

def import_maxflow():
    try:
        import maxflow
    except ImportError as error:
        raise NotImplementedError(f"Create maxflow.py: {error}")
    for name in ("max_flow", "min_cut"):
        if not hasattr(maxflow, name):
            raise NotImplementedError(f"Create maxflow.py with {name}")
    return maxflow


def import_dp_sequences():
    try:
        import dp_sequences
    except ImportError as error:
        raise NotImplementedError(f"Create dp_sequences.py: {error}")
    if not hasattr(dp_sequences, "lcs"):
        raise NotImplementedError("Create dp_sequences.py with lcs")
    return dp_sequences


def import_experiment():
    try:
        import experiment
    except ImportError as error:
        raise NotImplementedError(f"Create experiment.py: {error}")
    for name in ("run_experiment", "plot_results"):
        if not hasattr(experiment, name):
            raise NotImplementedError(f"Create experiment.py with {name}")
    return experiment


# --- Independent reference implementations ---

def brute_force_min_cut(n, edges, source, sink):
    """Smallest capacity of a set S with source in S and sink outside it."""
    others = [v for v in range(n) if v not in (source, sink)]
    best = math.inf
    for mask in range(1 << len(others)):
        side = {source}
        for i, vertex in enumerate(others):
            if mask >> i & 1:
                side.add(vertex)
        capacity = 0
        for u, v, w in edges:
            if u in side and v not in side:
                capacity += w
        if capacity < best:
            best = capacity
    return best


def cut_capacity(n, edges, side):
    side = set(side)
    capacity = 0
    for u, v, w in edges:
        if u in side and v not in side:
            capacity += w
    return capacity


def reference_lcs_length(a, b):
    rows = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            if a[i - 1] == b[j - 1]:
                rows[i][j] = rows[i - 1][j - 1] + 1
            else:
                rows[i][j] = max(rows[i - 1][j], rows[i][j - 1])
    return rows[-1][-1]


def is_subsequence(short: str, long: str) -> bool:
    position = 0
    for character in long:
        if position < len(short) and short[position] == character:
            position += 1
    return position == len(short)


# --- Check: max flow ---

KNOWN_NETWORK = [(0, 1, 7), (0, 2, 6), (1, 2, 2), (1, 3, 4),
                 (2, 3, 3), (2, 4, 5), (3, 4, 8)]


def check_max_flow():
    module = import_maxflow()
    graph = list(KNOWN_NETWORK)
    require(module.max_flow(5, graph, 0, 4) == 12,
            "Maximum flow is wrong on the worked example")
    require(graph == KNOWN_NETWORK, "Input edges were modified")
    require(module.max_flow(2, [(0, 1, 4)], 0, 1) == 4, "Single edge is wrong")
    require(module.max_flow(3, [(0, 1, 5)], 0, 2) == 0,
            "Unreachable sink should give flow 0")
    require(module.max_flow(4, [(0, 1, 3), (1, 2, 1), (2, 3, 6)], 0, 3) == 1,
            "Bottleneck edge inside the path is wrong")

    rng = random.Random(3212)
    for _ in range(20):
        n = rng.randint(3, 6)
        case = []
        for _ in range(rng.randint(0, 2 * n)):
            u = rng.randrange(n)
            v = rng.randrange(n)
            if u != v:
                case.append((u, v, rng.randint(0, 9)))
        expected = brute_force_min_cut(n, case, 0, n - 1)
        got = module.max_flow(n, list(case), 0, n - 1)
        require(got == expected,
                "Maximum flow is wrong on a random small network")


# --- Check: min cut ---

def check_min_cut():
    module = import_maxflow()
    graph = list(KNOWN_NETWORK)
    side = module.min_cut(5, graph, 0, 4)
    require(side == sorted(side), "Reachable vertices are not sorted")
    require(0 in side, "The source is not in the cut's source side")
    require(4 not in side, "The sink is in the cut's source side")
    require(cut_capacity(5, graph, side) == 12,
            "Cut capacity is not the maximum flow")

    rng = random.Random(3212)
    for _ in range(15):
        n = rng.randint(3, 6)
        case = []
        for _ in range(rng.randint(0, 2 * n)):
            u = rng.randrange(n)
            v = rng.randrange(n)
            if u != v:
                case.append((u, v, rng.randint(0, 9)))
        best = brute_force_min_cut(n, case, 0, n - 1)
        side = module.min_cut(n, list(case), 0, n - 1)
        require(isinstance(side, list) and side == sorted(side),
                "Reachable vertices are not sorted")
        require(0 in side and n - 1 not in side,
                "The source side must contain the source and not the sink")
        require(cut_capacity(n, case, side) == best,
                "The cut is not a minimum cut")


# --- Check: bipartite matching ---

def brute_force_max_matching(left, right, edges):
    """Largest number of edges no two of which share an endpoint (small inputs)."""
    adjacency = [[v for (u, v) in edges if u == a] for a in range(left)]

    def search(a, used, count):
        if a == left:
            return count
        best = search(a + 1, used, count)          # leave a unmatched
        for v in adjacency[a]:
            if v not in used:
                best = max(best, search(a + 1, used | {v}, count + 1))
        return best

    return search(0, frozenset(), 0)


def check_matching():
    try:
        import matching
    except ImportError as error:
        raise NotImplementedError(f"Create matching.py: {error}")
    for name in ("max_matching", "matching"):
        if not hasattr(matching, name):
            raise NotImplementedError(f"Create matching.py with {name}")

    example = (3, 2, [(0, 0), (1, 0), (1, 1), (2, 1)])
    left, right, edges = example
    require(matching.max_matching(left, right, list(edges)) == 2,
            "Maximum matching size is wrong on the example")
    chosen = matching.matching(left, right, list(edges))
    require(isinstance(chosen, dict), "matching did not return a dict")
    require(len(chosen) == 2, "matching returned the wrong number of pairs")
    for u, v in chosen.items():
        require(u in range(left) and v in range(right),
                "matching pairs a vertex that does not exist")
        require((u, v) in edges, "matching uses an edge that does not exist")
    require(len(set(chosen.values())) == len(chosen),
            "two left vertices share a right vertex")

    require(matching.max_matching(3, 3, []) == 0, "Empty graph is wrong")
    require(matching.max_matching(3, 3, [(0, 0), (0, 1), (1, 0), (1, 1), (2, 2)]) == 3,
            "Perfect matching is wrong")

    # Duplicate edges are one connection, and either side may be empty.
    require(matching.max_matching(2, 2, [(0, 0), (0, 0), (0, 1), (1, 0)]) == 2,
            "Duplicate edges are not handled correctly")
    for left, right in ((0, 3), (3, 0)):
        require(matching.max_matching(left, right, []) == 0,
                "An empty side gives a nonzero matching")
        require(matching.matching(left, right, []) == {},
                "An empty side gives a nonempty matching")

    rng = random.Random(3212)
    for _ in range(20):
        left = rng.randint(1, 5)
        right = rng.randint(1, 5)
        case = []
        for u in range(left):
            for v in range(right):
                if rng.random() < 0.5:
                    case.append((u, v))
        if case and rng.random() < 0.5:
            case.append(case[0])                 # a duplicate edge
        expected = brute_force_max_matching(left, right, case)
        got = matching.max_matching(left, right, list(case))
        require(got == expected,
                "Maximum matching size is wrong on a random bipartite graph")

        chosen = matching.matching(left, right, list(case))
        require(len(chosen) == expected,
                "matching did not return a maximum matching")
        require(len(set(chosen.values())) == len(chosen),
                "two left vertices share a right vertex")
        for u, v in chosen.items():
            require((u, v) in case, "matching uses an edge that does not exist")


# --- Check: LCS ---

def check_lcs():
    module = import_dp_sequences()
    for a, b in (("ABAC", "BACA"), ("ABCBDAB", "BDCABA"),
                 ("", "ABC"), ("ABC", ""), ("AAAA", "AAAA"),
                 ("xyz", "abc")):
        got = module.lcs(a, b)
        expected = reference_lcs_length(a, b)
        require(isinstance(got, str), "LCS did not return a string")
        require(len(got) == expected, "Returned string is not a longest one")
        require(is_subsequence(got, a), "Returned string is not a subsequence of a")
        require(is_subsequence(got, b), "Returned string is not a subsequence of b")

    rng = random.Random(3212)
    for _ in range(20):
        a = "".join(rng.choice("abc") for _ in range(rng.randint(0, 9)))
        b = "".join(rng.choice("abc") for _ in range(rng.randint(0, 9)))
        got = module.lcs(a, b)
        expected = reference_lcs_length(a, b)
        require(len(got) == expected, "Returned string is not a longest one")
        require(is_subsequence(got, a) and is_subsequence(got, b),
                "Returned string is not a subsequence of both inputs")


# --- Check: experiment ---

def check_experiment():
    module = import_experiment()
    result = module.run_experiment([12, 16], 1)
    require(isinstance(result, dict), "run_experiment did not return a dict")
    for key in ("ns", "sparse_times", "dense_times"):
        require(key in result, f"run_experiment result has no {key!r} key")
    require(len(result["ns"]) == len(result["sparse_times"]) == len(result["dense_times"]),
            "Result lists have different lengths")
    require(all(t >= 0 for t in result["sparse_times"] + result["dense_times"]),
            "A time is negative")

    target = os.path.join(os.getcwd(), "_hw3_check_plot.png")
    try:
        module.plot_results(result, target)
        require(os.path.exists(target), "plot_results did not save a file")
    finally:
        if os.path.exists(target):
            os.remove(target)


def main() -> int:
    directory = os.path.dirname(os.path.abspath(sys.argv[0])) or "."
    for argument in sys.argv[1:]:
        if not argument.startswith("-"):
            directory = argument
    if directory not in sys.path:
        sys.path.insert(0, directory)

    cases = [
        ("max_flow: value matches a brute-force min cut", check_max_flow),
        ("min_cut: source side and cut capacity", check_min_cut),
        ("matching: size and a valid maximum matching", check_matching),
        ("lcs: length and a valid subsequence", check_lcs),
        ("experiment: generators, timing, and plot_results", check_experiment),
    ]
    return run_checks(cases)


if __name__ == "__main__":
    sys.exit(main())

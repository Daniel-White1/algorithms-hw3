---
layout: default
title: Homework 3
nav_order: 12
permalink: /hw_3/
---

# CSCI 3212 Homework 3: Network Flow and Dynamic Programming

**Due Date:** Wednesday, December 9, 2026 @ 23:59  
**Topics Covered:** maximum flow with residual graphs and augmenting paths (Edmonds-Karp), the max-flow min-cut theorem, and the longest common subsequence recurrence.

> **Note:** Credit will not be given just for answers - show all your work: your reasoning, the steps you took, and how you reached your answer.

**Keep it short.** Part I answers are tables, traces, and short computations: fill in the table, state the result, and give at most one sentence where a problem asks for one. No essays.

---

## Part I: Pen-and-paper exercises (submit as PDF)

### Problem 1: Edmonds-Karp Max Flow

**Figure 1.** A flow network with vertices `s, a, b, c, t` and capacities: `s -> a (7)`, `s -> b (6)`, `a -> b (2)`, `a -> c (4)`, `b -> c (3)`, `b -> t (5)`, `c -> t (8)`. All flows start at `0`.

1. **Augmenting paths.** Run Edmonds-Karp from `s` to `t`, choosing a shortest (fewest-edges) augmenting path and, among equals, visiting neighbours in the order `a, b, c, t`. For each augmentation, give the path, its bottleneck, and the residual capacity of each edge in Figure 1 after the augmentation (a table with one column per augmentation is fine).
2. **Max flow.** Give the maximum flow value.
3. **Min cut.** Give the set of vertices reachable from `s` in the final residual graph, the edges crossing from that set to its complement, and the cut capacity. Confirm that it equals your answer to part 2.

---

### Problem 2: Longest Common Subsequence

**Figure 2.** Two strings: `X = "ABAC"` and `Y = "BACA"`.

1. **The table.** Fill in `lcs[i][j]` for `i = 0, ..., 4` and `j = 0, ..., 4`, the length of the LCS of the first `i` characters of `X` and the first `j` characters of `Y`, and give the length of the LCS of `X` and `Y`.
2. **One LCS.** Reconstruct one longest common subsequence and write it down.
3. **Cost.** Give the running time and space in terms of `|X|` and `|Y|`, and one sentence on the order in which the table is filled.

---

## Part II: Programming

Four files are required:

| File | Contents |
|---|---|
| `maxflow.py` | Edmonds-Karp max flow and a minimum cut from the final residual graph |
| `matching.py` | bipartite matching reduced to max flow |
| `dp_sequences.py` | longest common subsequence |
| `experiment.py` | one timing experiment and its plot |

Standard library only, plus `matplotlib` for `experiment.py`. All files must run cleanly under Python 3.8+.

---

### Part II (a): Network Flow (`maxflow.py`)

#### Required File and Signatures

| File | Function | Returns / Signature |
|---|---|---|
| `maxflow.py` | `max_flow(n, edges, source, sink)` | `int`: the value of a maximum `source -> sink` flow |
| `maxflow.py` | `min_cut(n, edges, source, sink)` | `List[int]`: one minimum cut's source side, sorted |

#### Behavior Specification

- `edges` is a list of `(u, v, w)` triples, directed, with integer capacities `w >= 0`; `0 <= u, v < n`. Several edges for the same `(u, v)` add their capacities.
- Use Edmonds-Karp: every augmentation follows a shortest path (by number of edges) in the residual graph, found with breadth-first search.
- Every `min_cut` vertex set must contain `source`, must not contain `sink`, and the capacity of the edges leaving the set must equal `max_flow(n, edges, source, sink)`. Any minimum cut is accepted; the vertices of the set must be sorted.
- `max_flow` must not modify `edges`. If `sink` is unreachable the flow is `0`.

#### Worked Example

```python
graph = [(0, 1, 7), (0, 2, 6), (1, 2, 2), (1, 3, 4), (2, 3, 3), (2, 4, 5), (3, 4, 8)]
assert max_flow(5, graph, 0, 4) == 12
assert min_cut(5, graph, 0, 4) == [0, 1]
assert max_flow(3, [(0, 1, 5)], 0, 2) == 0
```

#### Your Own Tests

Under `if __name__ == "__main__":` in `maxflow.py`, include at least: one network with a single path checked by hand; one where the bottleneck is not an edge out of the source; one where several augmenting paths are needed; and one whose sink is unreachable.

---

### Part II (b): Sequences (`dp_sequences.py`)

#### Required File and Signatures

| File | Function | Returns / Signature |
|---|---|---|
| `dp_sequences.py` | `lcs(a, b)` | `str`: one longest common subsequence of `a` and `b` |

#### Behavior Specification

- `lcs` returns any longest common subsequence (the checks verify the length and that it is a subsequence of both strings). Empty input gives `""`.
- Use the DP table and reconstruct the subsequence from it, not recursion over all subsequences.

#### Worked Example

```python
assert lcs("ABAC", "BACA") == "BAC"
assert lcs("", "ABC") == ""
```

#### Your Own Tests

Under `if __name__ == "__main__":` in `dp_sequences.py`, include at least: one case checked by hand, one with no common characters, and one with repeated characters.

---

### Part II (c): Bipartite Matching (`matching.py`)

A matching in a bipartite graph pairs left vertices with right vertices so that every vertex appears at most once. Reduce it to a max flow problem on a network with a source on the left and a sink on the right, and reuse `max_flow`.

#### Required File and Signatures

| File | Function | Returns / Signature |
|---|---|---|
| `matching.py` | `max_matching(left, right, edges)` | `int`: the size of a maximum matching |
| `matching.py` | `matching(left, right, edges)` | `dict`: one maximum matching, `{left vertex: right vertex}` |

#### Behavior Specification

- `left` and `right` are the numbers of left and right vertices; left vertices are `0, ..., left-1`, right vertices are `0, ..., right-1`.
- `edges` is a list of `(u, v)` pairs with `u` on the left and `v` on the right. Duplicate edges may appear; they still represent a single connection.
- Build the network: `source -> u` for every left vertex, `u -> v` for every edge, `v -> sink` for every right vertex, all with capacity 1. The maximum flow of that network is the maximum matching size.
- `matching` returns a dict containing only the matched left vertices; every key maps along an edge that appears in `edges`, and no right vertex is used twice. Its size must equal `max_matching(left, right, edges)` on the same input.
- Empty input (no edges, or no vertices on one side) gives size `0` and an empty dict.

#### Worked Example

```python
assert max_matching(3, 2, [(0, 0), (1, 0), (1, 1), (2, 1)]) == 2
assert max_matching(2, 2, [(0, 0), (0, 1), (1, 0)]) == 2
assert max_matching(3, 3, [(0, 0), (0, 1), (1, 0), (1, 1), (2, 2)]) == 3
assert len(matching(3, 2, [(0, 0), (1, 0), (1, 1), (2, 1)])) == 2
```

#### Your Own Tests

Under `if __name__ == "__main__":` in `matching.py`, include at least: a graph with a single edge; a graph where matching left vertices greedily in order leaves a smaller matching than the optimum (the second worked example is one); one with isolated vertices; and one with no edges.

---

### Part II (d): Experiment (`experiment.py`)

Measure how the running time of Edmonds-Karp grows with the number of vertices, on sparse and on dense random graphs.

- `run_experiment(ns, trials)` returns `dict` with keys `"ns"`, `"sparse_times"`, `"dense_times"`: lists of equal length, times in seconds, best of `trials` runs.
- `plot_results(results, path)` saves a PNG with both curves and returns the path.
- Under `if __name__ == "__main__":`, run `ns = [80, 120, 160, 200, 240]`, `trials = 5`, print a table, and save `flow_scaling.png`.

#### Behavior Specification

- Sparse graphs have about `4n` edges and dense graphs about `n * n // 10` edges, both with random unit-capacity-ish capacities in `[1, 20]`, from a fixed seed; both are directed, with parallel edges allowed.
- Use the same graph-shape seed for both densities, so the curves differ only in the number of edges.

#### Your Own Tests

Under `if __name__ == "__main__":`, assert that both your `max_flow` and a brute-force cut check agree on a few small graphs.

---

## Submission

Submit a single `.zip` file containing:

1. Your Part I answers as one PDF named `answers.pdf`: the tables and traces, plus one short paragraph (3-5 sentences) interpreting the plot: which curve grows and why.
2. `maxflow.py`, `matching.py`, `dp_sequences.py`, and `experiment.py`, each with short docstrings.
3. `flow_scaling.png`, the plot from `experiment.py`.

Code will be evaluated on correctness, adherence to the specified interfaces, respect for the conventions above, and documentation. Your own tests under `if __name__ == "__main__":` are graded as part of the submission.

`hw_checks.py` helps with testing, not debugging - it tells you a check failed, not why. Run it with `python3 hw_checks.py` from the folder that contains your files.

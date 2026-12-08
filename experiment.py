import random
import time
import matplotlib.pyplot as plt

from maxflow import max_flow


#generate a reproducible directed random graph.
def generate_graph(n, edge_count, seed):
    if n < 2:
        raise ValueError("n must be at least 2")

    rng = random.Random(seed)
    edges = []

    for _ in range(edge_count):
        u = rng.randrange(n)
        v = rng.randrange(n)

        #avoid self-loops
        while v == u:
            v = rng.randrange(n)

        capacity = rng.randint(1, 20)
        edges.append((u, v, capacity))

    return edges


#measure best Edmonds-Karp times on sparse and dense graphs
def run_experiment(ns, trials):
    if trials <= 0:
        raise ValueError("trials must be positive")

    sparse_times = []
    dense_times = []

    for n in ns:
        sparse_edges = 4 * n
        dense_edges = n * n // 10

        #use the same seed for both densities at this n
        #the sparse graph is a prefix of the dense graph's
        #generated edge sequence.
        seed = 12345 + n

        sparse_graph = generate_graph(n, sparse_edges, seed)
        dense_graph = generate_graph(n, dense_edges, seed)

        #neasure the best (shortest) sparse graph runtime
        best_sparse = float("inf")

        for _ in range(trials):
            start = time.perf_counter()
            max_flow(n, sparse_graph, 0, n - 1)
            elapsed = time.perf_counter() - start

            best_sparse = min(best_sparse, elapsed)

        sparse_times.append(best_sparse)

        #neasure the best (shortest) dense graph runtime
        best_dense = float("inf")

        for _ in range(trials):
            start = time.perf_counter()
            max_flow(n, dense_graph, 0, n - 1)
            elapsed = time.perf_counter() - start

            best_dense = min(best_dense, elapsed)

        dense_times.append(best_dense)

    return {
        "ns": list(ns),
        "sparse_times": sparse_times,
        "dense_times": dense_times
    }


#plot sparse and dense runtimes and save the figure as a PNG
def plot_results(results, path):
    plt.figure(figsize=(8, 5))

    plt.plot(
        results["ns"],
        results["sparse_times"],
        marker="o",
        label="Sparse graphs"
    )

    plt.plot(
        results["ns"],
        results["dense_times"],
        marker="o",
        label="Dense graphs"
    )

    plt.xlabel("Number of vertices")
    plt.ylabel("Running time (seconds)")
    plt.title("Edmonds-Karp Running Time")
    plt.legend()
    plt.grid(True)

    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()

    return path


#calculate the minimum cut capacity by checking all subsets
def brute_force_min_cut(n, edges, source, sink):
    best = float("inf")

    #subset is represented by a bit mask
    for mask in range(1 << n):
        if not (mask & (1 << source)):
            continue

        if mask & (1 << sink):
            continue

        cut_capacity = 0

        for u, v, capacity in edges:
            u_inside = bool(mask & (1 << u))
            v_inside = bool(mask & (1 << v))

            if u_inside and not v_inside:
                cut_capacity += capacity

        best = min(best, cut_capacity)

    return best


if __name__ == "__main__":

    #small graph tests: compare max flow with brute-force min cut
    graph1 = [
        (0, 1, 5),
        (1, 2, 3)
    ]
    assert max_flow(3, graph1, 0, 2) == 3
    assert max_flow(3, graph1, 0, 2) == brute_force_min_cut(
        3, graph1, 0, 2
    )

    graph2 = [
        (0, 1, 4),
        (0, 2, 3),
        (1, 2, 2),
        (1, 3, 3),
        (2, 3, 5)
    ]
    assert max_flow(4, graph2, 0, 3) == brute_force_min_cut(
        4, graph2, 0, 3
    )

    graph3 = [
        (0, 1, 2),
        (0, 1, 3),
        (1, 2, 4),
        (0, 2, 1)
    ]
    assert max_flow(3, graph3, 0, 2) == brute_force_min_cut(
        3, graph3, 0, 2
    )

    print("all max-flow and min-cut tests passed")

    #run the experiment
    ns = [80, 120, 160, 200, 240]
    trials = 5

    results = run_experiment(ns, trials)
    #save the graph as a PNG
    filename = plot_results(results, "flow_scaling.png")

    print(f"\nPlot saved as {filename}")

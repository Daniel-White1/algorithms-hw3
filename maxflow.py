from collections import deque

#builds the residual capacity and adjacency lists
def _build_residual(n, edges):
    residual = [[0] * n for _ in range(n)]
    neighbors = [set() for _ in range(n)]

    for u, v, capacity in edges:
        if capacity < 0:
            raise ValueError("Capacities must be nonnegative")

        #add capacities for parallel edges
        residual[u][v] += capacity

        #include both directions for residual edges
        neighbors[u].add(v)
        neighbors[v].add(u)

    adjacency = [sorted(row) for row in neighbors]
    return residual, adjacency


#returns the maximum flow and the final residual graph
def _edmonds_karp(n, edges, source, sink):
    if n <= 0:
        raise ValueError("n must be positive")

    if not (0 <= source < n and 0 <= sink < n):
        raise ValueError("Invalid source or sink")

    if source == sink:
        raise ValueError("Source and sink must be different")

    residual, adjacency = _build_residual(n, edges)
    total_flow = 0

    while True:
        #BFS to find a shortest augmenting path
        parent = [None] * n
        parent[source] = source

        queue = deque([source])

        while queue and parent[sink] is None:
            u = queue.popleft()

            for v in adjacency[u]:
                if parent[v] is None and residual[u][v] > 0:
                    parent[v] = u
                    queue.append(v)

                    if v == sink:
                        break

        #no more augmenting paths
        if parent[sink] is None:
            break

        #find the bottleneck capacity
        bottleneck = float("inf")
        v = sink

        while v != source:
            u = parent[v]
            bottleneck = min(bottleneck, residual[u][v])
            v = u

        # Update forward and backward residual capacities.
        v = sink

        while v != source:
            u = parent[v]

            residual[u][v] -= bottleneck
            residual[v][u] += bottleneck

            v = u

        total_flow += bottleneck

    return total_flow, residual, adjacency

#returns the maximum flow from source to sink
def max_flow(n, edges, source, sink):
    value, _, _ = _edmonds_karp(n, edges, source, sink)
    return value

#returns the sorted source side of a minimum cut
def min_cut(n, edges, source, sink):
    _, residual, adjacency = _edmonds_karp(n, edges, source, sink)
    #find all vertices reachable from source in the final residual graph
    visited = [False] * n
    visited[source] = True

    queue = deque([source])

    while queue:
        u = queue.popleft()

        for v in adjacency[u]:
            if not visited[v] and residual[u][v] > 0:
                visited[v] = True
                queue.append(v)

    #return sorted list
    return [v for v in range(n) if visited[v]]


if __name__ == "__main__":

    #test for a single path
    #bottleneck = min(5, 3) = 3
    graph1 = [
        (0, 1, 5),
        (1, 2, 3)
    ]
    assert max_flow(3, graph1, 0, 2) == 3
    assert min_cut(3, graph1, 0, 2) == [0, 1]

    #test bottleneck is not an edge out of the source
    #bottleneck = min(10, 2) = 2
    graph2 = [
        (0, 1, 10),
        (1, 2, 2)
    ]
    assert max_flow(3, graph2, 0, 2) == 2

    #test several augmenting paths are needed
    graph3 = [
        (0, 1, 7),
        (0, 2, 6),
        (1, 2, 2),
        (1, 3, 4),
        (2, 3, 3),
        (2, 4, 5),
        (3, 4, 8)
    ]
    assert max_flow(5, graph3, 0, 4) == 12
    assert min_cut(5, graph3, 0, 4) == [0, 1]

    #test that sink is unreachable
    graph4 = [
        (0, 1, 5)
    ]
    assert max_flow(3, graph4, 0, 2) == 0
    assert min_cut(3, graph4, 0, 2) == [0, 1]

    #test that parallel edges have additive capacities
    graph5 = [
        (0, 1, 2),
        (0, 1, 3),
        (1, 2, 4)
    ]
    original = graph5[:]

    assert max_flow(3, graph5, 0, 2) == 4
    assert graph5 == original

    print("all maxflow.py tests passed")

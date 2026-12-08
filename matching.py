from collections import deque


#return parents along a fewest-edge path, or none
def bfs_path(residual, source, sink):
    parent = [None] * len(residual)
    parent[source] = source
    queue = deque([source])

    while queue:
        u = queue.popleft()

        for v in range(len(residual)):
            if parent[v] is None and residual[u][v] > 0:
                parent[v] = u

                if v == sink:
                    return parent

                queue.append(v)

    return None

#return maximum flow and the flow matrix
def edmonds_karp(capacity, source, sink):

    n = len(capacity)
    residual = [row[:] for row in capacity]

    total = 0
    parent = bfs_path(residual, source, sink)

    while parent is not None:
        bottleneck = float("inf")
        v = sink

        while v != source:
            u = parent[v]
            bottleneck = min(bottleneck, residual[u][v])
            v = u

        #update residual capacities along the path
        v = sink

        while v != source:
            u = parent[v]
            residual[u][v] -= bottleneck
            residual[v][u] += bottleneck
            v = u

        total += bottleneck
        parent = bfs_path(residual, source, sink)

    #convert residual capacities into the flow matrix
    flow = [[0] * n for _ in range(n)]

    for u in range(n):
        for v in range(n):
            flow[u][v] = max(0, capacity[u][v] - residual[u][v])

    return total, flow


#build the flow network for a bipartite graph
def _build_network(left, right, edges):
    source = 0
    sink = left + right + 1
    n = sink + 1

    capacity = [[0] * n for _ in range(n)]

    #source -> left vertices
    for u in range(left):
        capacity[source][u + 1] = 1

    #right vertices -> sink.
    for v in range(right):
        capacity[left + v + 1][sink] = 1

    #left vertices -> right vertices
    #duplicate edges are ignored because capacity is set to 1
    for u, v in set(edges):
        capacity[u + 1][left + v + 1] = 1

    return capacity, source, sink

#returns the total of maximum bipartite matching
def max_matching(left, right, edges):
    capacity, source, sink = _build_network(left, right, edges)

    total, _ = edmonds_karp(capacity, source, sink)

    return total

#return one maximum matching as a dictionary
def matching(left, right, edges):
    capacity, source, sink = _build_network(left, right, edges)

    _, flow = edmonds_karp(capacity, source, sink)

    result = {}

    #extract left-to-right edges carrying one unit of flow.
    for u in range(left):
        for v in range(right):
            left_node = u + 1
            right_node = left + v + 1

            if flow[left_node][right_node] == 1:
                result[u] = v

    return result


if __name__ == "__main__":

    #test graph with a single edge
    graph1 = [(0, 0)]
    assert max_matching(1, 1, graph1) == 1
    assert matching(1, 1, graph1) == {0: 0}

    #test greedy matching can give a smaller result
    graph2 = [(0, 0), (0, 1), (1, 0)]
    assert max_matching(2, 2, graph2) == 2
    assert len(matching(2, 2, graph2)) == 2

    #check for isolated vertices.
    graph3 = [(0, 0), (2, 2)]
    assert max_matching(4, 4, graph3) == 2
    assert len(matching(4, 4, graph3)) == 2

    #check for no edges
    graph4 = []
    assert max_matching(3, 3, graph4) == 0
    assert matching(3, 3, graph4) == {}

    #testing a worked example
    graph5 = [(0, 0), (1, 0), (1, 1), (2, 1)]
    assert max_matching(3, 2, graph5) == 2
    assert len(matching(3, 2, graph5)) == 2

    #testing another worked example
    graph6 = [(0, 0), (0, 1), (1, 0)]
    assert max_matching(2, 2, graph6) == 2

    #test for perfect matching
    graph7 = [
        (0, 0), (0, 1),
        (1, 0), (1, 1),
        (2, 2)
    ]
    assert max_matching(3, 3, graph7) == 3

    #test for duplicate edges count as one connection
    graph8 = [(0, 0), (0, 0), (0, 0)]
    assert max_matching(1, 1, graph8) == 1
    assert matching(1, 1, graph8) == {0: 0}

    print("all tests passed")

"""Array-based single-source shortest path (Dijkstra) algorithm.

Time complexity: O(V^2 + E) = O(V^2) on simple directed graphs.
Auxiliary space: O(V) for distance, parent, and visited arrays.
"""

from __future__ import annotations

from src.graph import DirectedGraph


def dijkstra_array(
    graph: DirectedGraph,
    source: int,
) -> tuple[list[float], list[int | None]]:
    """Compute shortest paths from source using linear scan over distance array.

    Note: Correctness requires all edge weights to be non-negative.
    Returns (dist, parent) where dist[v] is inf if v is unreachable.
    """
    n = graph.V
    if not (0 <= source < n):
        raise IndexError(f"Source vertex {source} out of range [0, {n - 1}].")

    inf = float("inf")
    dist: list[float] = [inf] * n
    parent: list[int | None] = [None] * n
    visited: list[bool] = [False] * n
    adj = graph.adj

    dist[source] = 0

    for _ in range(n):
        u = -1
        min_dist = inf
        for v in range(n):
            if not visited[v] and dist[v] < min_dist:
                min_dist = dist[v]
                u = v

        if u == -1:
            break

        visited[u] = True
        for v, weight in adj[u]:
            if not visited[v]:
                candidate = min_dist + weight
                if candidate < dist[v]:
                    dist[v] = candidate
                    parent[v] = u

    return dist, parent

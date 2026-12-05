"""Bellman-Ford single-source shortest path algorithm with negative-cycle detection.

Time complexity: O(V * E).
Auxiliary space: O(V) for distance and parent arrays.
"""

from __future__ import annotations

from src.graph import DirectedGraph


def bellman_ford(
    graph: DirectedGraph,
    source: int,
) -> tuple[list[float], list[int | None], bool]:
    """Compute shortest paths from source and detect reachable negative cycles.

    Supports negative edge weights. Performs V - 1 full relaxation passes
    over the adjacency list, followed by a V-th pass to detect any negative-weight
    cycle reachable from source.

    Returns (dist, parent, has_negative_cycle).
    """
    n = graph.V
    if not (0 <= source < n):
        raise IndexError(f"Source vertex {source} out of range [0, {n - 1}].")

    inf = float("inf")
    dist: list[float] = [inf] * n
    parent: list[int | None] = [None] * n
    adj = graph.adj

    dist[source] = 0

    for _ in range(n - 1):
        for u in range(n):
            du = dist[u]
            if du == inf:
                continue
            for v, weight in adj[u]:
                candidate = du + weight
                if candidate < dist[v]:
                    dist[v] = candidate
                    parent[v] = u

    has_negative_cycle = False
    for u in range(n):
        du = dist[u]
        if du == inf:
            continue
        for v, weight in adj[u]:
            if du + weight < dist[v]:
                has_negative_cycle = True
                break
        if has_negative_cycle:
            break

    return dist, parent, has_negative_cycle

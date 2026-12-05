"""Binary Min-Heap-based single-source shortest path (Dijkstra) algorithm.

Uses the custom MinHeap implementation from src/min_heap.py (no heapq).
Time complexity: O((V + E) log V).
Auxiliary space: O(V) for distance, parent, visited arrays and heap structures.
"""

from __future__ import annotations

from src.graph import DirectedGraph
from src.min_heap import MinHeap


def dijkstra_heap(
    graph: DirectedGraph,
    source: int,
) -> tuple[list[float], list[int | None]]:
    """Compute shortest paths from source using our custom Binary Min-Heap.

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
    heap: MinHeap[int] = MinHeap()
    heap.insert(source, 0)

    while not heap.is_empty():
        u, min_dist = heap.extract_min()
        visited[u] = True

        for v, weight in adj[u]:
            if not visited[v]:
                candidate = min_dist + weight
                if candidate < dist[v]:
                    dist[v] = candidate
                    parent[v] = u
                    if v in heap:
                        heap.decrease_key(v, candidate)
                    else:
                        heap.insert(v, candidate)

    return dist, parent

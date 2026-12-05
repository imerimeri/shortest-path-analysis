"""Weighted directed graph representation and random graph generator.

Implemented from scratch using an adjacency list without external graph libraries.
"""

from __future__ import annotations

import random
from typing import Iterable


class DirectedGraph:
    """Weighted directed graph backed by an adjacency list.

    Vertices are indexed from ``0`` to ``num_vertices - 1``. Each adjacency
    entry stores ``(target_vertex, weight)``.
    """

    def __init__(
        self,
        num_vertices: int,
        labels: list[str] | None = None,
    ) -> None:
        if num_vertices <= 0:
            raise ValueError("num_vertices must be a positive integer.")
        if labels is not None and len(labels) != num_vertices:
            raise ValueError("labels length must match num_vertices.")

        self._num_vertices: int = num_vertices
        self._adj: list[list[tuple[int, int | float]]] = [[] for _ in range(num_vertices)]
        self._num_edges: int = 0
        self._labels: list[str] | None = list(labels) if labels is not None else None

    @property
    def V(self) -> int:
        """Return the number of vertices."""
        return self._num_vertices

    @property
    def E(self) -> int:
        """Return the number of directed edges."""
        return self._num_edges

    @property
    def adj(self) -> list[list[tuple[int, int | float]]]:
        """Return the raw adjacency list for direct algorithm iteration."""
        return self._adj

    def get_label(self, vertex: int) -> str:
        """Return the human-readable label for a vertex, or its string index."""
        self._validate_vertex(vertex)
        if self._labels is not None:
            return self._labels[vertex]
        return str(vertex)

    def _validate_vertex(self, vertex: int) -> None:
        if not (0 <= vertex < self._num_vertices):
            raise IndexError(
                f"Vertex index {vertex} out of range [0, {self._num_vertices - 1}]."
            )

    def add_edge(self, u: int, v: int, weight: int | float) -> None:
        """Add a directed weighted edge u -> v."""
        self._validate_vertex(u)
        self._validate_vertex(v)
        self._adj[u].append((v, weight))
        self._num_edges += 1

    def neighbors(self, u: int) -> list[tuple[int, int | float]]:
        """Return list of (v, weight) outgoing edges from vertex u."""
        self._validate_vertex(u)
        return self._adj[u]

    def out_degree(self, u: int) -> int:
        """Return out-degree of vertex u."""
        self._validate_vertex(u)
        return len(self._adj[u])

    def iter_edges(self) -> Iterable[tuple[int, int, int | float]]:
        """Yield all directed edges as (u, v, weight) tuples."""
        for u, neighbor_list in enumerate(self._adj):
            for v, weight in neighbor_list:
                yield (u, v, weight)


def reconstruct_path(
    parent: list[int | None],
    source: int,
    target: int,
) -> list[int]:
    """Reconstruct shortest path from source to target using parent pointers.

    Returns an empty list if target is unreachable from source.
    """
    if source == target:
        return [source]
    if parent[target] is None:
        return []

    path: list[int] = []
    current: int | None = target
    visited_guard = len(parent)

    while current is not None and visited_guard > 0:
        path.append(current)
        if current == source:
            path.reverse()
            return path
        current = parent[current]
        visited_guard -= 1

    return []


def generate_random_graph(
    num_vertices: int,
    graph_type: str = "sparse",
    min_weight: int = 1,
    max_weight: int = 100,
    seed: int | None = None,
    ensure_connected: bool = True,
) -> DirectedGraph:
    """Generate a random weighted directed graph with non-negative integer weights.

    Parameters
    ----------
    num_vertices:
        Number of vertices V.
    graph_type:
        ``"sparse"`` for E ≈ 4V, or ``"dense"`` for E ≈ V^2 / 4.
    min_weight, max_weight:
        Inclusive bounds for random integer edge weights (must be >= 0).
    seed:
        Optional random seed for reproducibility.
    ensure_connected:
        If True and target E >= V - 1, constructs a random spanning tree rooted
        at vertex 0 first so all vertices are reachable from source 0.
    """
    if num_vertices <= 0:
        raise ValueError("num_vertices must be positive.")
    if min_weight < 0 or max_weight < min_weight:
        raise ValueError("Weights must satisfy 0 <= min_weight <= max_weight.")

    max_possible_edges = num_vertices * (num_vertices - 1)
    if graph_type == "sparse":
        target_edges = min(4 * num_vertices, max_possible_edges)
    elif graph_type == "dense":
        target_edges = min((num_vertices * num_vertices) // 4, max_possible_edges)
    else:
        raise ValueError(f"Unknown graph_type '{graph_type}'. Expected 'sparse' or 'dense'.")

    rng = random.Random(seed)
    graph = DirectedGraph(num_vertices)
    if target_edges == 0:
        return graph

    seen_targets: list[set[int]] = [set() for _ in range(num_vertices)]

    # Build a random spanning arborescence rooted at 0 so vertex 0 reaches all nodes.
    if ensure_connected and target_edges >= num_vertices - 1 and num_vertices > 1:
        remaining = list(range(1, num_vertices))
        rng.shuffle(remaining)
        reached = [0]
        for v in remaining:
            u = reached[rng.randrange(len(reached))]
            w = rng.randint(min_weight, max_weight)
            graph.add_edge(u, v, w)
            seen_targets[u].add(v)
            reached.append(v)

    # Add remaining unique edges without self-loops or parallel edges.
    edges_left = target_edges - graph.E
    while edges_left > 0:
        u = rng.randrange(num_vertices)
        v = rng.randrange(num_vertices)
        if u != v and v not in seen_targets[u]:
            seen_targets[u].add(v)
            graph.add_edge(u, v, rng.randint(min_weight, max_weight))
            edges_left -= 1

    return graph

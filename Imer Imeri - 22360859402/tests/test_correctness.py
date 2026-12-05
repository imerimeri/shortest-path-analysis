"""Automated correctness tests for shortest-path algorithms and MinHeap.

Uses NetworkX exclusively inside tests/ as an independent oracle to verify
results on >= 50 random graphs, plus edge cases and a <= 5-node negative-weight
counterexample showing where Dijkstra fails and Bellman-Ford succeeds.
"""

from __future__ import annotations

import os
import sys
import unittest

import networkx as nx

# Allow running both via `python3 tests/test_correctness.py` and `python3 -m unittest`
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.bellman_ford import bellman_ford
from src.dijkstra_array import dijkstra_array
from src.dijkstra_heap import dijkstra_heap
from src.graph import DirectedGraph, generate_random_graph, reconstruct_path
from src.min_heap import MinHeap


def to_networkx(graph: DirectedGraph) -> nx.DiGraph:
    """Convert DirectedGraph to a NetworkX DiGraph for oracle verification."""
    nx_g = nx.DiGraph()
    nx_g.add_nodes_from(range(graph.V))
    for u, v, w in graph.iter_edges():
        # Keep minimum weight if parallel edges exist in manual test cases
        if nx_g.has_edge(u, v):
            if w < nx_g[u][v]["weight"]:
                nx_g[u][v]["weight"] = w
        else:
            nx_g.add_edge(u, v, weight=w)
    return nx_g


def path_cost(graph: DirectedGraph, path: list[int]) -> float:
    """Sum minimum edge weights along a vertex sequence."""
    total = 0.0
    for i in range(len(path) - 1):
        u, v = path[i], path[i + 1]
        weights = [w for nbr, w in graph.neighbors(u) if nbr == v]
        if not weights:
            raise AssertionError(f"Invalid edge {u} -> {v} in reconstructed path.")
        total += min(weights)
    return total


class TestMinHeap(unittest.TestCase):
    """Unit tests for the from-scratch Binary Min-Heap."""

    def test_insert_and_extract_order(self) -> None:
        heap: MinHeap[str] = MinHeap()
        pairs = [("d", 40), ("a", 10), ("c", 30), ("b", 20), ("e", 5)]
        for item, key in pairs:
            heap.insert(item, key)

        extracted = []
        while not heap.is_empty():
            extracted.append(heap.extract_min())

        self.assertEqual(
            extracted,
            [("e", 5), ("a", 10), ("b", 20), ("c", 30), ("d", 40)],
        )

    def test_decrease_key(self) -> None:
        heap: MinHeap[int] = MinHeap()
        for i in range(1, 10):
            heap.insert(i, i * 10)

        heap.decrease_key(8, 5)
        heap.decrease_key(5, 12)
        self.assertEqual(heap.peek(), (8, 5))
        self.assertEqual(heap.extract_min(), (8, 5))
        self.assertEqual(heap.extract_min(), (1, 10))
        self.assertEqual(heap.extract_min(), (5, 12))

    def test_empty_errors(self) -> None:
        heap: MinHeap[int] = MinHeap()
        with self.assertRaises(IndexError):
            heap.extract_min()
        with self.assertRaises(IndexError):
            heap.peek()


class TestShortestPathsCorrectness(unittest.TestCase):
    """Correctness verification across >= 50 random graphs and negative weights."""

    def test_sixty_random_graphs_match_all_algorithms_and_oracle(self) -> None:
        """Verify all 3 algorithms produce identical distances on 60 random graphs."""
        configs = []
        sizes = [10, 20, 35, 50, 75, 100]
        # 30 sparse + 30 dense = 60 random graphs
        for idx in range(30):
            n = sizes[idx % len(sizes)]
            ensure_conn = idx % 5 != 0  # include disconnected cases too
            configs.append((n, "sparse", 1000 + idx, ensure_conn))
            configs.append((n, "dense", 2000 + idx, ensure_conn))

        self.assertGreaterEqual(len(configs), 50)

        for n, gtype, seed, ensure_conn in configs:
            graph = generate_random_graph(
                num_vertices=n,
                graph_type=gtype,
                min_weight=1,
                max_weight=100,
                seed=seed,
                ensure_connected=ensure_conn,
            )
            source = 0
            dist_arr, parent_arr = dijkstra_array(graph, source)
            dist_heap, parent_heap = dijkstra_heap(graph, source)
            dist_bf, parent_bf, has_neg_cycle = bellman_ford(graph, source)

            self.assertFalse(has_neg_cycle)
            self.assertEqual(
                dist_arr,
                dist_heap,
                f"Array vs Heap mismatch (V={n}, type={gtype}, seed={seed})",
            )
            self.assertEqual(
                dist_arr,
                dist_bf,
                f"Array vs Bellman-Ford mismatch (V={n}, type={gtype}, seed={seed})",
            )

            # Cross-check against NetworkX oracle
            nx_graph = to_networkx(graph)
            nx_dists = nx.single_source_dijkstra_path_length(nx_graph, source)
            for v in range(n):
                expected = nx_dists.get(v, float("inf"))
                self.assertEqual(dist_arr[v], expected)
                if expected != float("inf"):
                    for parent in (parent_arr, parent_heap, parent_bf):
                        p = reconstruct_path(parent, source, v)
                        self.assertTrue(p and p[0] == source and p[-1] == v)
                        self.assertEqual(path_cost(graph, p), expected)

    def test_edge_cases(self) -> None:
        """Test single-vertex graph, zero weights, and disconnected nodes."""
        g1 = DirectedGraph(1)
        self.assertEqual(dijkstra_array(g1, 0)[0], [0])
        self.assertEqual(dijkstra_heap(g1, 0)[0], [0])
        self.assertEqual(bellman_ford(g1, 0), ([0], [None], False))

        g_disc = DirectedGraph(4)
        g_disc.add_edge(0, 1, 0)
        g_disc.add_edge(2, 3, 5)
        inf = float("inf")
        self.assertEqual(dijkstra_array(g_disc, 0)[0], [0, 0, inf, inf])
        self.assertEqual(dijkstra_heap(g_disc, 0)[0], [0, 0, inf, inf])
        self.assertEqual(bellman_ford(g_disc, 0)[0], [0, 0, inf, inf])

    def test_negative_weight_counterexample_at_most_5_nodes(self) -> None:
        """Demonstrate Dijkstra fails while Bellman-Ford succeeds on a <= 5-node graph.

        Graph (4 nodes: 0, 1, 2, 3):
          0 -> 1 (weight 4)
          0 -> 2 (weight 5)
          2 -> 1 (weight -3)
          1 -> 3 (weight 2)

        True shortest path from 0 to 1 is 0 -> 2 -> 1 with cost 5 + (-3) = 2,
        and from 0 to 3 is 0 -> 2 -> 1 -> 3 with cost 4.
        Dijkstra greedily settles node 1 first at distance 4 and never updates it
        when node 2 is popped later, returning wrong distances 4 (to 1) and 6 (to 3).
        """
        g = DirectedGraph(4)
        g.add_edge(0, 1, 4)
        g.add_edge(0, 2, 5)
        g.add_edge(2, 1, -3)
        g.add_edge(1, 3, 2)

        dist_arr, _ = dijkstra_array(g, 0)
        dist_heap, _ = dijkstra_heap(g, 0)
        dist_bf, parent_bf, has_neg_cycle = bellman_ford(g, 0)

        nx_g = to_networkx(g)
        nx_bf = nx.single_source_bellman_ford_path_length(nx_g, 0)

        self.assertFalse(has_neg_cycle)
        self.assertEqual(dist_bf, [0, 2, 5, 4])
        for v in range(4):
            self.assertEqual(dist_bf[v], nx_bf[v])

        # Verify both Dijkstra variants return the greedy-flawed distances
        self.assertEqual(dist_arr, [0, 4, 5, 6])
        self.assertEqual(dist_heap, [0, 4, 5, 6])
        self.assertNotEqual(dist_arr[1], dist_bf[1])
        self.assertNotEqual(dist_heap[1], dist_bf[1])
        self.assertEqual(reconstruct_path(parent_bf, 0, 3), [0, 2, 1, 3])

    def test_negative_cycle_detection_at_most_5_nodes(self) -> None:
        """Verify Bellman-Ford detects a reachable negative-weight cycle (4 nodes)."""
        g = DirectedGraph(4)
        g.add_edge(0, 1, 2)
        g.add_edge(1, 2, 3)
        g.add_edge(2, 3, -4)
        g.add_edge(3, 1, -1)  # cycle 1 -> 2 -> 3 -> 1 has total weight -2

        _, _, has_neg_cycle = bellman_ford(g, 0)
        self.assertTrue(has_neg_cycle)


if __name__ == "__main__":
    unittest.main(verbosity=2)

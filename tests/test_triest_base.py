import random
import statistics
import unittest

from unittest.mock import patch

from src.exact_count import count_local_triangles, count_triangles
from src.triest_base import TriestBase
from tests.graphs import adjacency, complete_graph, random_graph


K4 = [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]


class TriestBaseTest(unittest.TestCase):
    def test_rejects_memory_smaller_than_six(self):
        with self.assertRaises(ValueError):
            TriestBase(size=5)

    def test_exact_while_stream_fits_in_memory(self):
        triest = TriestBase(size=10)

        for edge in complete_graph(5):
            triest.process(edge)

        self.assertEqual(triest.estimate(), 10)
        for node in range(1, 6):
            self.assertEqual(triest.local_estimate(node), 6)

    def test_node_without_triangles_has_zero_local_estimate(self):
        triest = TriestBase(size=6)

        for edge in [(1, 2), (2, 3)]:
            triest.process(edge)

        self.assertEqual(triest.local_estimate(1), 0)
        self.assertEqual(triest.local_triangles, {})

    def test_rejected_edge_only_increases_xi(self):
        triest = TriestBase(size=6)
        for edge in K4:
            triest.process(edge)

        with patch("src.reservoir.randint", return_value=7):
            triest.process((5, 6))

        self.assertEqual(triest.sample_triangles, 4)
        self.assertAlmostEqual(triest.estimate(), 4 * 1.75)

    def test_evicted_edge_removes_its_triangles(self):
        triest = TriestBase(size=6)
        for edge in K4:
            triest.process(edge)

        with patch("src.reservoir.randint", return_value=1):
            triest.process((5, 6))

        self.assertNotIn((1, 2), triest.reservoir.items)
        self.assertEqual(triest.sample_triangles, 2)
        self.assertEqual(triest.local_triangles, {1: 1, 2: 1, 3: 2, 4: 2})
        self.assertAlmostEqual(triest.estimate(), 2 * 1.75)
        self.assertAlmostEqual(triest.local_estimate(3), 2 * 1.75)

    def test_counters_match_sample_at_every_step(self):
        random.seed(7)
        triest = TriestBase(size=15)

        for edge in random_graph(25, 0.3, seed=3):
            triest.process(edge)

            sample = triest.reservoir.items
            self.assertEqual(triest.sample_triangles, count_triangles(sample))
            self.assertEqual(triest.local_triangles, count_local_triangles(sample))
            self.assertEqual(triest.neighbors, adjacency(sample))

    def test_estimate_is_unbiased(self):
        edges = random_graph(40, 0.3, seed=11)
        exact = count_triangles(edges)
        random.seed(2024)

        estimates = []
        for _ in range(1500):
            triest = TriestBase(size=60)
            for edge in edges:
                triest.process(edge)
            estimates.append(triest.estimate())

        mean = statistics.fmean(estimates)
        standard_error = statistics.stdev(estimates) / len(estimates) ** 0.5
        self.assertLess(abs(mean - exact), 4 * standard_error)

import random
import statistics
import unittest

from unittest.mock import patch

from src.triest_base import TriestBase
from tests.graphs import adjacency, complete_graph, local_triangles, random_graph, triangles


K4 = [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]


class TriestBaseTest(unittest.TestCase):
    def test_third_edge_completes_one_triangle(self):
        triest = TriestBase(size=3)

        triest.process(("A", "B"))
        self.assertEqual(triest.sample_triangles, 0)

        triest.process(("B", "C"))
        self.assertEqual(triest.sample_triangles, 0)

        triest.process(("A", "C"))
        self.assertEqual(triest.sample_triangles, 1)

    def test_evicting_edge_breaks_sampled_triangle(self):
        triest = TriestBase(size=3)
        for edge in [("A", "B"), ("B", "C"), ("A", "C")]:
            triest.process(edge)

        self.assertEqual(triest.sample_triangles, 1)

        with patch("src.reservoir.randint", return_value=3):
            triest.process(("C", "D"))

        self.assertEqual(triest.sample_triangles, 0)


    def test_estimate_scales_retained_triangle(self):
        triest = TriestBase(size=3)
        for edge in [("A", "B"), ("B", "C"), ("A", "C")]:
            triest.process(edge)

        self.assertEqual(triest.estimate(), 1)

        with patch("src.reservoir.randint", return_value=4):
            triest.process(("C", "D"))

        self.assertEqual(triest.reservoir.seen, 4)
        self.assertEqual(triest.sample_triangles, 1)
        self.assertEqual(triest.estimate(), 4)

    def test_rejects_reservoir_smaller_than_three(self):
        with self.assertRaises(ValueError):
            TriestBase(size=2)

    def test_exact_while_stream_fits_in_memory(self):
        triest = TriestBase(size=10)

        for edge in complete_graph(5):
            triest.process(edge)

        self.assertEqual(triest.estimate(), 10)
        for node in range(1, 6):
            self.assertEqual(triest.local_estimate(node), 6)

    def test_evicted_edge_removes_its_local_triangles(self):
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
            self.assertEqual(triest.sample_triangles, triangles(sample))
            self.assertEqual(triest.local_triangles, local_triangles(sample))
            self.assertEqual(triest.neighbors, adjacency(sample))

    def test_estimate_is_unbiased(self):
        edges = random_graph(40, 0.3, seed=11)
        random.seed(2024)

        estimates = []
        for _ in range(1500):
            triest = TriestBase(size=60)
            for edge in edges:
                triest.process(edge)
            estimates.append(triest.estimate())

        mean = statistics.fmean(estimates)
        standard_error = statistics.stdev(estimates) / len(estimates) ** 0.5
        self.assertLess(abs(mean - triangles(edges)), 4 * standard_error)

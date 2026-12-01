import random
import statistics
import unittest

from unittest.mock import patch

from src.exact_count import count_triangles
from src.triest_base import TriestBase
from src.triest_impr import TriestImpr
from tests.graphs import adjacency, complete_graph, random_graph


K4 = [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]
STAR = [(1, 2), (1, 3), (1, 4), (1, 5), (1, 6), (1, 7)]


class TriestImprTest(unittest.TestCase):
    def test_rejects_memory_smaller_than_six(self):
        with self.assertRaises(ValueError):
            TriestImpr(size=5)

    def test_exact_while_stream_fits_in_memory(self):
        triest = TriestImpr(size=10)

        for edge in complete_graph(5):
            triest.process(edge)

        self.assertEqual(triest.estimate(), 10)
        for node in range(1, 6):
            self.assertEqual(triest.local_estimate(node), 6)

    def test_rejected_edge_is_still_counted_with_eta_weight(self):
        triest = TriestImpr(size=6)
        for edge in STAR:
            triest.process(edge)

        with patch("src.reservoir.randint", return_value=100):
            triest.process((8, 9))
            triest.process((2, 3))

        self.assertNotIn((2, 3), triest.reservoir.items)
        self.assertAlmostEqual(triest.estimate(), 1.4)
        for node in (1, 2, 3):
            self.assertAlmostEqual(triest.local_estimate(node), 1.4)
        self.assertEqual(triest.local_estimate(4), 0)

    def test_eviction_never_decrements_counters(self):
        triest = TriestImpr(size=6)
        for edge in K4:
            triest.process(edge)

        with patch("src.reservoir.randint", return_value=1):
            triest.process((5, 6))

        self.assertNotIn((1, 2), triest.reservoir.items)
        self.assertNotIn(2, triest.neighbors[1])
        self.assertEqual(triest.estimate(), 4)
        self.assertEqual(triest.local_estimate(1), 3)

    def test_counts_before_sampling_decision(self):
        triest = TriestImpr(size=6)
        for edge in K4:
            triest.process(edge)

        with patch("src.reservoir.randint", return_value=4):
            triest.process((1, 5))
        with patch("src.reservoir.randint", return_value=100):
            triest.process((4, 5))

        self.assertAlmostEqual(triest.estimate(), 4 + 1.4)

    def test_sample_graph_matches_reservoir_and_estimate_never_drops(self):
        random.seed(5)
        triest = TriestImpr(size=15)
        previous = 0

        for edge in random_graph(25, 0.3, seed=3):
            triest.process(edge)

            self.assertEqual(triest.neighbors, adjacency(triest.reservoir.items))
            self.assertGreaterEqual(triest.estimate(), previous)
            previous = triest.estimate()

    def test_estimate_is_unbiased(self):
        edges = random_graph(40, 0.3, seed=11)
        exact = count_triangles(edges)
        random.seed(2024)

        estimates = []
        for _ in range(1500):
            triest = TriestImpr(size=60)
            for edge in edges:
                triest.process(edge)
            estimates.append(triest.estimate())

        mean = statistics.fmean(estimates)
        standard_error = statistics.stdev(estimates) / len(estimates) ** 0.5
        self.assertLess(abs(mean - exact), 4 * standard_error)

    def test_has_lower_variance_than_base(self):
        edges = random_graph(40, 0.3, seed=11)

        def spread(algorithm):
            random.seed(99)
            estimates = []
            for _ in range(500):
                triest = algorithm(size=60)
                for edge in edges:
                    triest.process(edge)
                estimates.append(triest.estimate())
            return statistics.variance(estimates)

        self.assertLess(spread(TriestImpr), spread(TriestBase))

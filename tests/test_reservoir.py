import random
import unittest

from unittest.mock import patch

from src.reservoir import Reservoir, reservoir_sample


class ReservoirTest(unittest.TestCase):
    def test_first_edge_fills_empty_slot(self):
        reservoir = Reservoir(size=3)

        result = reservoir.offer(("A", "B"))

        self.assertEqual(result, (True, None))
        self.assertEqual(reservoir.items, [("A", "B")])

    def test_first_three_edges_fill_reservoir(self):
        reservoir = Reservoir(size=3)
        edges = [("A", "B"), ("B", "C"), ("A", "C")]

        for edge in edges:
            result = reservoir.offer(edge)
            self.assertEqual(result, (True, None))

        self.assertEqual(reservoir.items, edges)
        self.assertEqual(reservoir.seen, 3)

    def test_fourth_edge_replaces_second_slot(self):
        reservoir = Reservoir(size=3)
        for edge in [("A", "B"), ("B", "C"), ("A", "C")]:
            reservoir.offer(edge)

        with patch("src.reservoir.randint", return_value=2):
            result = reservoir.offer(("C", "D"))

        self.assertEqual(result, (True, ("B", "C")))
        self.assertEqual(reservoir.items, [("A", "B"), ("C", "D"), ("A", "C")])
        self.assertEqual(reservoir.seen, 4)


    def test_fourth_edge_is_skipped(self):
        reservoir = Reservoir(size=3)
        edges = [("A", "B"), ("B", "C"), ("A", "C")]

        for edge in edges:
            reservoir.offer(edge)

        with patch("src.reservoir.randint", return_value=4):
            result = reservoir.offer(("C", "D"))

        self.assertEqual(result, (False, None))
        self.assertEqual(reservoir.items, edges)
        self.assertEqual(reservoir.seen, 4)

    def test_never_holds_more_than_size_items(self):
        reservoir = Reservoir(size=5)

        for item in range(100):
            reservoir.offer(item)

        self.assertEqual(len(reservoir.items), 5)
        self.assertEqual(len(set(reservoir.items)), 5)
        self.assertEqual(reservoir.seen, 100)

    def test_every_item_is_kept_with_probability_size_over_seen(self):
        random.seed(1)
        size, stream_length, trials = 5, 20, 20000
        kept = [0] * stream_length

        for _ in range(trials):
            for item in reservoir_sample(range(stream_length), size):
                kept[item] += 1

        p = size / stream_length
        tolerance = 4 * (p * (1 - p) / trials) ** 0.5
        for count in kept:
            self.assertAlmostEqual(count / trials, p, delta=tolerance)
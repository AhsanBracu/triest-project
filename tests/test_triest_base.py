import unittest

from unittest.mock import patch

from src.triest_base import TriestBase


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
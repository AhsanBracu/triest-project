import random
import unittest

from src.exact_count import count_local_triangles, count_triangles
from tests.graphs import complete_graph


class ExactCountTest(unittest.TestCase):
    def test_empty_graph_has_no_triangles(self):
        self.assertEqual(count_triangles([]), 0)

    def test_single_triangle(self):
        self.assertEqual(count_triangles([(1, 2), (2, 3), (1, 3)]), 1)

    def test_square_without_diagonal_has_no_triangles(self):
        edges = [(1, 2), (2, 3), (3, 4), (1, 4)]

        self.assertEqual(count_triangles(edges), 0)

    def test_square_with_diagonal_has_two_triangles(self):
        edges = [(1, 2), (2, 3), (3, 4), (1, 4), (1, 3)]

        self.assertEqual(count_triangles(edges), 2)

    def test_complete_graphs_have_n_choose_3_triangles(self):
        self.assertEqual(count_triangles(complete_graph(4)), 4)
        self.assertEqual(count_triangles(complete_graph(5)), 10)
        self.assertEqual(count_triangles(complete_graph(8)), 56)

    def test_count_does_not_depend_on_edge_order(self):
        edges = complete_graph(7)
        random.Random(1).shuffle(edges)

        self.assertEqual(count_triangles(edges), 35)

    def test_local_counts_of_square_with_diagonal(self):
        edges = [(1, 2), (2, 3), (3, 4), (1, 4), (1, 3)]

        self.assertEqual(count_local_triangles(edges), {1: 2, 2: 1, 3: 2, 4: 1})

    def test_local_counts_sum_to_three_times_global(self):
        edges = complete_graph(6)

        local = count_local_triangles(edges)

        self.assertEqual(local, {node: 10 for node in range(1, 7)})
        self.assertEqual(sum(local.values()), 3 * count_triangles(edges))

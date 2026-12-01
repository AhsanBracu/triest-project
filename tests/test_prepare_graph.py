import unittest

from src.prepare_graph import undirected_edges


class PrepareGraphTest(unittest.TestCase):
    def test_drops_self_loops(self):
        edges = [(0, 0), (0, 1), (2, 2)]

        self.assertEqual(list(undirected_edges(edges)), [(0, 1)])

    def test_reciprocal_edges_become_one_undirected_edge(self):
        edges = [(1, 2), (2, 1)]

        self.assertEqual(list(undirected_edges(edges)), [(1, 2)])

    def test_repeated_edges_are_kept_once(self):
        edges = [(1, 2), (3, 4), (1, 2)]

        self.assertEqual(list(undirected_edges(edges)), [(1, 2), (3, 4)])

    def test_edges_are_normalized_smaller_node_first(self):
        edges = [(5, 3), (9, 1)]

        self.assertEqual(list(undirected_edges(edges)), [(3, 5), (1, 9)])

    def test_keeps_stream_order_of_first_occurrence(self):
        edges = [(4, 5), (2, 1), (5, 4), (3, 0), (1, 2)]

        self.assertEqual(list(undirected_edges(edges)), [(4, 5), (1, 2), (0, 3)])

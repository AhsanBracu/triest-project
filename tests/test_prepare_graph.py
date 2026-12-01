import gzip
import os
import tempfile
import unittest

from src.edge_stream import read_raw_edges
from src.exact_count import count_exact_triangles
from src.prepare_graph import prepare_graph, unique_undirected_edges
from tests.graphs import complete_graph, write_edges


SNAP_TEXT = """# Directed graph: example.txt
# FromNodeId\tToNodeId
0\t1
1\t0

2\t2
2\t1
0\t2
"""


class ReadRawEdgesTest(unittest.TestCase):
    def test_reads_gzip_and_skips_comments_and_blank_lines(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "graph.txt.gz")
            with gzip.open(path, "wt") as output:
                output.write(SNAP_TEXT)

            edges = list(read_raw_edges(path))

        self.assertEqual(edges, [(0, 1), (1, 0), (2, 2), (2, 1), (0, 2)])


class UniqueUndirectedEdgesTest(unittest.TestCase):
    def test_drops_self_loops(self):
        self.assertEqual(list(unique_undirected_edges([(0, 0), (0, 1), (2, 2)])), [(0, 1)])

    def test_reciprocal_edges_become_one_undirected_edge(self):
        self.assertEqual(list(unique_undirected_edges([(1, 2), (2, 1)])), [(1, 2)])

    def test_repeated_edges_are_kept_once(self):
        self.assertEqual(list(unique_undirected_edges([(1, 2), (3, 4), (1, 2)])), [(1, 2), (3, 4)])

    def test_keeps_order_of_first_occurrence(self):
        edges = [(4, 5), (2, 1), (5, 4), (3, 0), (1, 2)]

        self.assertEqual(list(unique_undirected_edges(edges)), [(4, 5), (1, 2), (0, 3)])


class PrepareAndCountTest(unittest.TestCase):
    def test_prepare_graph_writes_clean_edges_and_counts_one_triangle(self):
        with tempfile.TemporaryDirectory() as directory:
            raw = os.path.join(directory, "graph.txt.gz")
            prepared = os.path.join(directory, "graph.txt")
            with gzip.open(raw, "wt") as output:
                output.write(SNAP_TEXT)

            count = prepare_graph(raw, prepared)
            with open(prepared) as source:
                lines = source.read().splitlines()
            triangles = count_exact_triangles(prepared)

        self.assertEqual(count, 3)
        self.assertEqual(lines, ["0 1", "1 2", "0 2"])
        self.assertEqual(triangles, 1)

    def test_exact_count_of_complete_graphs(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "graph.txt")
            for n, expected in [(4, 4), (5, 10), (8, 56)]:
                write_edges(path, complete_graph(n))
                self.assertEqual(count_exact_triangles(path), expected)

    def test_exact_count_of_square_with_and_without_diagonal(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "graph.txt")
            square = [(1, 2), (2, 3), (3, 4), (1, 4)]

            write_edges(path, square)
            self.assertEqual(count_exact_triangles(path), 0)

            write_edges(path, square + [(1, 3)])
            self.assertEqual(count_exact_triangles(path), 2)

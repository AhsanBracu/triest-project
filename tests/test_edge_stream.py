import gzip
import os
import tempfile
import unittest

from src.edge_stream import read_edges


SNAP_TEXT = """# Directed graph: example.txt
# FromNodeId\tToNodeId
0\t1
1\t2

% konect style comment
2\t0
3 4 1.5
"""


class EdgeStreamTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.directory.cleanup()

    def write(self, name, text, compress=False):
        path = os.path.join(self.directory.name, name)
        opener = gzip.open if compress else open
        with opener(path, "wt") as output:
            output.write(text)
        return path

    def test_reads_plain_text_and_skips_comments_and_blank_lines(self):
        path = self.write("graph.txt", SNAP_TEXT)

        edges = list(read_edges(path))

        self.assertEqual(edges, [(0, 1), (1, 2), (2, 0), (3, 4)])

    def test_reads_gzip_file(self):
        path = self.write("graph.txt.gz", SNAP_TEXT, compress=True)

        edges = list(read_edges(path))

        self.assertEqual(edges, [(0, 1), (1, 2), (2, 0), (3, 4)])

    def test_node_ids_are_integers(self):
        path = self.write("graph.txt", "10\t2\n")

        (u, v), = read_edges(path)

        self.assertIsInstance(u, int)
        self.assertIsInstance(v, int)

    def test_is_lazy_stream(self):
        path = self.write("graph.txt", SNAP_TEXT)

        stream = read_edges(path)

        self.assertEqual(next(stream), (0, 1))

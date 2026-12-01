import os
import random
import unittest

from src.exact_count import count_triangles
from src.prepare_graph import load_graph_stream
from src.triest_impr import TriestImpr


DATASET = "data/raw/web-NotreDame.txt.gz"
SNAP_TRIANGLES = 8910005
UNDIRECTED_EDGES = 1090108


@unittest.skipUnless(os.environ.get("RUN_DATASET_TESTS") and os.path.exists(DATASET),
                     "slow: set RUN_DATASET_TESTS=1 (make test-dataset) with the dataset downloaded")
class NotreDameTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.edges = load_graph_stream(DATASET)

    def test_stream_has_expected_number_of_undirected_edges(self):
        self.assertEqual(len(self.edges), UNDIRECTED_EDGES)

    def test_exact_count_matches_snap(self):
        self.assertEqual(count_triangles(self.edges), SNAP_TRIANGLES)

    def test_triest_impr_is_within_ten_percent(self):
        random.seed(42)
        triest = TriestImpr(size=100000)

        for edge in self.edges:
            triest.process(edge)

        error = abs(triest.estimate() - SNAP_TRIANGLES) / SNAP_TRIANGLES
        self.assertLess(error, 0.10)

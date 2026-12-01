import os
import random
import tempfile
import unittest

from src.exact_count import count_exact_triangles
from src.prepare_graph import prepare_graph
from src.run_experiment import run_experiment


RAW = "data/raw/web-NotreDame.txt.gz"
SNAP_TRIANGLES = 8910005
UNDIRECTED_EDGES = 1090108


@unittest.skipUnless(os.environ.get("RUN_DATASET_TESTS") and os.path.exists(RAW),
                     "slow: set RUN_DATASET_TESTS=1 (make test-dataset) with the dataset downloaded")
class NotreDameTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        cls.prepared = os.path.join(cls.directory.name, "web-NotreDame.txt")
        cls.edges = prepare_graph(RAW, cls.prepared)

    @classmethod
    def tearDownClass(cls):
        cls.directory.cleanup()

    def test_prepared_graph_has_expected_number_of_edges(self):
        self.assertEqual(self.edges, UNDIRECTED_EDGES)

    def test_exact_count_matches_snap(self):
        self.assertEqual(count_exact_triangles(self.prepared), SNAP_TRIANGLES)

    def test_base_reproduces_known_seeded_run(self):
        random.seed(50)
        triest = run_experiment(self.prepared, size=100_000, algorithm="base")

        self.assertEqual(round(triest.estimate()), 8893259)

    def test_impr_is_within_ten_percent(self):
        random.seed(42)
        triest = run_experiment(self.prepared, size=100_000, algorithm="impr")

        error = abs(triest.estimate() - SNAP_TRIANGLES) / SNAP_TRIANGLES
        self.assertLess(error, 0.10)

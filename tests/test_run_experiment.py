import os
import random
import tempfile
import unittest

from src.run_experiment import run_experiment
from tests.graphs import complete_graph, random_graph, write_edges


class RunExperimentTest(unittest.TestCase):
    def test_both_algorithms_exact_when_reservoir_holds_whole_graph(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "graph.txt")
            write_edges(path, complete_graph(8))

            for algorithm in ("base", "impr"):
                triest = run_experiment(path, size=28, algorithm=algorithm)
                self.assertEqual(triest.estimate(), 56)

    def test_default_algorithm_is_base(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "graph.txt")
            write_edges(path, complete_graph(4))

            triest = run_experiment(path, size=6)

        self.assertEqual(type(triest).__name__, "TriestBase")

    def test_same_seed_gives_same_estimate(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "graph.txt")
            write_edges(path, random_graph(30, 0.3, seed=1))

            for algorithm in ("base", "impr"):
                random.seed(3)
                first = run_experiment(path, size=20, algorithm=algorithm).estimate()
                random.seed(3)
                second = run_experiment(path, size=20, algorithm=algorithm).estimate()
                self.assertEqual(first, second)

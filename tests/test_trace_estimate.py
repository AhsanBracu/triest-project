import tempfile
import unittest
from pathlib import Path
from random import seed

from src.run_experiment import run_experiment
from src.trace_estimate import checkpoints, trace_algorithm, trace_exact
from tests.graphs import random_graph, triangles, write_edges


class TestTraceEstimate(unittest.TestCase):
    def test_checkpoints_end_at_the_last_edge(self):
        self.assertEqual(checkpoints(10, 3), {4, 8, 10})
        self.assertEqual(checkpoints(9, 3), {3, 6, 9})

    def test_exact_trace_counts_each_prefix(self):
        edges = random_graph(30, 0.3, seed=4)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "g.txt"
            write_edges(path, edges)
            trace = trace_exact(path, {10, 50, len(edges)})

        for t, count in trace.items():
            self.assertEqual(count, triangles(edges[:t]))

    def test_last_point_matches_a_full_run(self):
        edges = random_graph(40, 0.3, seed=5)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "g.txt"
            write_edges(path, edges)
            for algorithm in ("base", "impr"):
                trace = trace_algorithm(path, algorithm, 30, 7, {len(edges)})
                seed(7)
                full = run_experiment(path, size=30, algorithm=algorithm)
                self.assertEqual(trace[len(edges)], full.estimate())


if __name__ == "__main__":
    unittest.main()

import contextlib
import csv
import io
import os
import tempfile
import unittest

from src.run_experiment import relative_error, run_triest
from src.run_experiment import main
from tests.graphs import complete_graph, random_graph


class RunExperimentTest(unittest.TestCase):
    def test_same_seed_gives_same_estimate(self):
        edges = random_graph(30, 0.3, seed=1)

        for algorithm in ("base", "impr"):
            first, _ = run_triest(algorithm, edges, size=20, seed=3)
            second, _ = run_triest(algorithm, edges, size=20, seed=3)
            self.assertEqual(first, second)

    def test_both_algorithms_exact_when_memory_holds_whole_graph(self):
        edges = complete_graph(8)

        for algorithm in ("base", "impr"):
            estimate, seconds = run_triest(algorithm, edges, size=len(edges), seed=0)
            self.assertEqual(estimate, 56)
            self.assertGreaterEqual(seconds, 0)

    def test_relative_error(self):
        self.assertAlmostEqual(relative_error(90, 100), 0.1)
        self.assertAlmostEqual(relative_error(110, 100), 0.1)
        self.assertEqual(relative_error(0, 0), 0)

    def test_main_writes_one_csv_row_per_run(self):
        with tempfile.TemporaryDirectory() as directory:
            dataset = os.path.join(directory, "graph.txt")
            with open(dataset, "w") as output:
                output.write("# test graph\n")
                for u, v in complete_graph(6):
                    output.write(f"{u}\t{v}\n{v}\t{u}\n")
                output.write("1\t1\n")
            results = os.path.join(directory, "out", "results.csv")

            with contextlib.redirect_stdout(io.StringIO()):
                code = main(["--dataset", dataset, "--memory", "6", "15",
                             "--runs", "2", "--output", results])

            with open(results) as source:
                rows = list(csv.DictReader(source))

        self.assertEqual(code, 0)
        self.assertEqual(len(rows), 2 * 2 * 2)
        self.assertEqual({row["exact"] for row in rows}, {"20"})
        exact_rows = [row for row in rows if row["M"] == "15"]
        self.assertTrue(all(row["estimate"] == "20" for row in exact_rows))

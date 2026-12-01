import argparse
import csv
import os
import random
import time

from .exact_count import count_triangles
from .prepare_graph import load_graph_stream
from .triest_base import TriestBase
from .triest_impr import TriestImpr


ALGORITHMS = {"base": TriestBase, "impr": TriestImpr}


def run_triest(algorithm, edges, size, seed):
    random.seed(seed)
    counter = ALGORITHMS[algorithm](size)

    start = time.perf_counter()
    for edge in edges:
        counter.process(edge)

    return counter.estimate(), time.perf_counter() - start


def relative_error(estimate, exact):
    return abs(estimate - exact) / exact if exact else float(estimate != 0)


def parse_args(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", default="data/raw/web-NotreDame.txt.gz")
    parser.add_argument("--algorithms", nargs="+", choices=ALGORITHMS, default=["base", "impr"])
    parser.add_argument("--memory", nargs="+", type=int, default=[10000, 50000, 100000])
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", default="results/results.csv")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)

    start = time.perf_counter()
    edges = load_graph_stream(args.dataset)
    print(f"edges: {len(edges)} ({time.perf_counter() - start:.2f}s)")

    start = time.perf_counter()
    exact = count_triangles(edges)
    print(f"exact triangles: {exact} ({time.perf_counter() - start:.2f}s)")

    rows = []
    for algorithm in args.algorithms:
        for size in args.memory:
            for run in range(args.runs):
                estimate, seconds = run_triest(algorithm, edges, size, args.seed + run)
                error = 100 * relative_error(estimate, exact)
                rows.append([algorithm, size, run, round(estimate), exact, round(error, 3), round(seconds, 3)])
                print(f"{algorithm} M={size} run={run}: {estimate:.0f} ({error:.2f}% error, {seconds:.2f}s)")

    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    with open(args.output, "w", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["algorithm", "M", "run", "estimate", "exact", "error_percent", "seconds"])
        writer.writerows(rows)

    return 0


if __name__ == "__main__":
    main()

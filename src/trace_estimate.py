import argparse
import csv
from collections import defaultdict
from pathlib import Path
from random import seed

from .evaluate_dataset import DATASETS
from .run_experiment import ALGORITHMS


def checkpoints(edge_count, points):
    step = -(-edge_count // points)
    return set(range(step, edge_count, step)) | {edge_count}


def read_edges(path):
    with open(path, encoding="utf-8") as file:
        for line in file:
            u, v = map(int, line.split())
            yield u, v


# Exact triangle count of every checkpoint prefix of the stream.
def trace_exact(path, marks):
    neighbors = defaultdict(set)
    triangles = 0
    trace = {}

    for t, (u, v) in enumerate(read_edges(path), start=1):
        triangles += len(neighbors[u] & neighbors[v])
        neighbors[u].add(v)
        neighbors[v].add(u)
        if t in marks:
            trace[t] = triangles

    return trace


# Estimate at every checkpoint; one pass per algorithm so each run matches evaluate_dataset.
def trace_algorithm(path, algorithm, size, run_seed, marks):
    seed(run_seed)
    triest = ALGORITHMS[algorithm](size=size)
    trace = {}

    for t, edge in enumerate(read_edges(path), start=1):
        triest.process(edge)
        if t in marks:
            trace[t] = triest.estimate()

    return trace


def trace_estimate(dataset, size=100_000, run_seed=50, points=40):
    prepared_path = Path("data/prepared") / f"{dataset}.txt"
    results_path = Path("results") / f"trace-{dataset}.csv"

    with open(prepared_path, encoding="utf-8") as file:
        edge_count = sum(1 for _ in file)
    marks = checkpoints(edge_count, points)

    exact = trace_exact(prepared_path, marks)
    estimates = {name: trace_algorithm(prepared_path, name, size, run_seed, marks) for name in ALGORITHMS}

    with results_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["edges", "exact", *ALGORITHMS])
        for t in sorted(marks):
            writer.writerow([t, exact[t], *(round(estimates[name][t]) for name in ALGORITHMS)])

    print(f"Saved trace to {results_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset", choices=DATASETS)
    parser.add_argument("--size", type=int, default=100_000, help="reservoir size M (default: 100000)")
    parser.add_argument("--seed", type=int, default=50, help="random seed (default: 50)")
    parser.add_argument("--points", type=int, default=40, help="checkpoints along the stream (default: 40)")
    args = parser.parse_args()

    trace_estimate(args.dataset, args.size, args.seed, args.points)

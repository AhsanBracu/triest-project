import argparse
import csv
from pathlib import Path
from random import seed
from time import perf_counter

from .exact_count import count_exact_triangles
from .prepare_graph import prepare_graph
from .run_experiment import run_experiment


def evaluate_dataset(dataset):
    raw_path = Path("data/raw") / f"{dataset}.txt.gz"
    prepared_path = Path("data/prepared") / f"{dataset}.txt"
    results_path = Path("results") / f"{dataset}.csv"

    prepared_path.parent.mkdir(parents=True, exist_ok=True)
    results_path.parent.mkdir(parents=True, exist_ok=True)

    start = perf_counter()
    edge_count = prepare_graph(raw_path, prepared_path)
    preparation_seconds = perf_counter() - start
    print(f"Prepared edges: {edge_count:,} | Time: {preparation_seconds:.3f} s")

    start = perf_counter()
    exact = count_exact_triangles(prepared_path)
    exact_count_seconds = perf_counter() - start
    print(f"Exact triangles: {exact:,} | Time: {exact_count_seconds:.3f} s")

    with results_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([
            "reservoir_size", "seed", "edges_processed", "sample_triangles",
            "estimated_triangles", "exact_triangles", "relative_error_pct",
            "elapsed_seconds", "preparation_seconds", "exact_count_seconds",
        ])

        for size in (50_000, 100_000):
            for run_seed in (1, 2, 50):
                seed(run_seed)

                start = perf_counter()
                triest = run_experiment(prepared_path, size=size)
                estimate = triest.estimate()
                elapsed_seconds = perf_counter() - start

                error_pct = abs(estimate - exact) / exact * 100

                writer.writerow([
                    size, run_seed, triest.reservoir.seen, triest.sample_triangles,
                    estimate, exact, error_pct,
                    round(elapsed_seconds, 3),
                    round(preparation_seconds, 3),
                    round(exact_count_seconds, 3),
                ])

                print(
                    f"Size {size:,} | Seed {run_seed} | "
                    f"Estimate {estimate:,.0f} | Error {error_pct:.2f}% | "
                    f"Time {elapsed_seconds:.3f} s"
                )

    print(f"Saved results to {results_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset", choices=["web-NotreDame", "web-BerkStan"])
    args = parser.parse_args()
    evaluate_dataset(args.dataset)
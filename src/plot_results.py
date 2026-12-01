import csv
import os
import random
import statistics
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

from .prepare_graph import load_graph_stream
from .triest_base import TriestBase
from .triest_impr import TriestImpr


DATASETS = ["web-NotreDame", "web-Stanford", "web-Google", "web-BerkStan"]
STYLE = {"base": ("TRIEST-BASE", "tab:orange", "s"), "impr": ("TRIEST-IMPR", "tab:blue", "o")}


def load_results(results_dir):
    results = {}
    for dataset in DATASETS:
        with open(os.path.join(results_dir, f"{dataset}.csv")) as source:
            results[dataset] = list(csv.DictReader(source))
    return results


def summarize(rows, algorithm):
    sizes = sorted({int(row["M"]) for row in rows})
    summary = []
    for size in sizes:
        group = [row for row in rows if row["algorithm"] == algorithm and int(row["M"]) == size]
        estimates = [float(row["estimate"]) for row in group]
        summary.append({
            "M": size,
            "mean": statistics.fmean(estimates),
            "min": min(estimates),
            "max": max(estimates),
            "mape": statistics.fmean(float(row["error_percent"]) for row in group),
            "seconds": statistics.fmean(float(row["seconds"]) for row in group),
        })
    return summary


def grid(title):
    figure, axes = plt.subplots(2, 2, figsize=(10, 7), constrained_layout=True)
    figure.suptitle(title)
    return figure, axes.flat


def plot_error(results, path):
    figure, axes = grid("Mean absolute percentage error over 10 runs")
    for ax, dataset in zip(axes, DATASETS):
        for algorithm, (label, color, marker) in STYLE.items():
            summary = summarize(results[dataset], algorithm)
            ax.plot([s["M"] for s in summary], [s["mape"] for s in summary],
                    marker=marker, color=color, label=label)
        ax.set(title=dataset, xlabel="memory M (edges)", ylabel="MAPE (%)", xscale="log", yscale="log")
        ax.yaxis.set_major_formatter(FuncFormatter(lambda y, _: f"{y:g}"))
        ax.yaxis.set_minor_formatter(FuncFormatter(lambda y, _: f"{y:g}" if str(y)[0] in "25" else ""))
        ax.grid(True, which="both", alpha=0.3)
        ax.legend()
    figure.savefig(path)


def plot_spread(results, path):
    figure, axes = grid("Estimates over 10 runs: mean with min-max range")
    for ax, dataset in zip(axes, DATASETS):
        exact = float(results[dataset][0]["exact"])
        for shift, (algorithm, (label, color, marker)) in zip((0.93, 1.07), STYLE.items()):
            summary = summarize(results[dataset], algorithm)
            x = [s["M"] * shift for s in summary]
            mean = [s["mean"] / 1e6 for s in summary]
            low = [(s["mean"] - s["min"]) / 1e6 for s in summary]
            high = [(s["max"] - s["mean"]) / 1e6 for s in summary]
            ax.errorbar(x, mean, yerr=[low, high], fmt=marker, color=color, capsize=3, label=label)
        ax.axhline(exact / 1e6, color="black", linestyle="--", label="exact")
        ax.set(title=dataset, xlabel="memory M (edges)", ylabel="triangles (millions)", xscale="log")
        ax.set_ylim(0, 2.2 * exact / 1e6)
        ax.grid(True, alpha=0.3)
        ax.legend()
    figure.savefig(path)


def plot_time(results, path):
    figure, axes = grid("Mean time to process the whole stream (one run)")
    for ax, dataset in zip(axes, DATASETS):
        for algorithm, (label, color, marker) in STYLE.items():
            summary = summarize(results[dataset], algorithm)
            ax.plot([s["M"] for s in summary], [s["seconds"] for s in summary],
                    marker=marker, color=color, label=label)
        ax.set(title=dataset, xlabel="memory M (edges)", ylabel="seconds", xscale="log")
        ax.set_ylim(bottom=0)
        ax.grid(True, alpha=0.3)
        ax.legend()
    figure.savefig(path)


def trace(edges, size, seed, points=200):
    step = max(1, len(edges) // points)
    random.seed(seed)
    base, impr = TriestBase(size), TriestImpr(size)
    neighbors, exact = {}, 0
    series = {"t": [], "exact": [], "base": [], "impr": []}

    for t, (u, v) in enumerate(edges, start=1):
        neighbors_of_u = neighbors.setdefault(u, set())
        neighbors_of_v = neighbors.setdefault(v, set())
        exact += len(neighbors_of_u & neighbors_of_v)
        neighbors_of_u.add(v)
        neighbors_of_v.add(u)

        base.process((u, v))
        impr.process((u, v))

        if t % step == 0 or t == len(edges):
            series["t"].append(t)
            series["exact"].append(exact)
            series["base"].append(base.estimate())
            series["impr"].append(impr.estimate())

    return series


def plot_over_time(data_dir, path, datasets=("web-NotreDame", "web-BerkStan"), size=50000, seed=42):
    figure, axes = plt.subplots(1, len(datasets), figsize=(10, 3.8), constrained_layout=True)
    figure.suptitle(f"Estimate while the stream is processed (M = {size}, seed {seed})")
    for ax, dataset in zip(axes, datasets):
        series = trace(load_graph_stream(os.path.join(data_dir, f"{dataset}.txt.gz")), size, seed)
        t = [x / 1e6 for x in series["t"]]
        ax.plot(t, [y / 1e6 for y in series["exact"]], color="black", linestyle="--", label="exact")
        for algorithm, (label, color, _) in STYLE.items():
            ax.plot(t, [y / 1e6 for y in series[algorithm]], color=color, label=label, linewidth=1)
        ax.set(title=dataset, xlabel="edges processed (millions)", ylabel="triangles (millions)")
        ax.grid(True, alpha=0.3)
        ax.legend()
    figure.savefig(path)


def main(results_dir="results", data_dir="data/raw", output_dir="report/figures"):
    os.makedirs(output_dir, exist_ok=True)
    results = load_results(results_dir)

    plot_error(results, os.path.join(output_dir, "error_vs_memory.pdf"))
    plot_spread(results, os.path.join(output_dir, "estimate_spread.pdf"))
    plot_time(results, os.path.join(output_dir, "time_vs_memory.pdf"))
    plot_over_time(data_dir, os.path.join(output_dir, "estimate_over_time.pdf"))


if __name__ == "__main__":
    main(*sys.argv[1:])

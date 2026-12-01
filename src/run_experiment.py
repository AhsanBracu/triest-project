from .triest_base import TriestBase
from .triest_impr import TriestImpr
from random import seed

ALGORITHMS = {"base": TriestBase, "impr": TriestImpr}


# Streams a prepared edge file through one estimator, edge by edge.
def run_experiment(path, size, algorithm="base"):
    triest = ALGORITHMS[algorithm](size=size)

    with open(path, encoding="utf-8") as file:
        for line in file:
            u, v = map(int, line.split())
            triest.process((u, v))

    return triest


if __name__ == "__main__":
    seed(50)
    triest = run_experiment("data/prepared/web-NotreDame.txt", size=100_000)

    print(f"Edges processed: {triest.reservoir.seen:,}")
    print(f"Edges in sample: {len(triest.reservoir.items):,}")
    print(f"Triangles in sample: {triest.sample_triangles:,}")
    print(f"Estimated triangles in full graph: {triest.estimate():,.0f}")

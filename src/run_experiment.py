from .triest_base import TriestBase
from random import seed

def run_experiment(path, size):
    triest = TriestBase(size=size)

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
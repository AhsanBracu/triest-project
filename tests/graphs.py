import random
from itertools import combinations


def complete_graph(n):
    return list(combinations(range(1, n + 1), 2))


def random_graph(n, p, seed):
    rng = random.Random(seed)
    edges = [edge for edge in combinations(range(n), 2) if rng.random() < p]
    rng.shuffle(edges)
    return edges


def adjacency(edges):
    neighbors = {}
    for u, v in edges:
        neighbors.setdefault(u, set()).add(v)
        neighbors.setdefault(v, set()).add(u)
    return neighbors

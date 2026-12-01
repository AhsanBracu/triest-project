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


def local_triangles(edges):
    neighbors = {}
    local = {}
    for u, v in edges:
        common = neighbors.setdefault(u, set()) & neighbors.setdefault(v, set())
        for node in common:
            local[node] = local.get(node, 0) + 1
        if common:
            local[u] = local.get(u, 0) + len(common)
            local[v] = local.get(v, 0) + len(common)
        neighbors[u].add(v)
        neighbors[v].add(u)
    return local


def triangles(edges):
    return sum(local_triangles(edges).values()) // 3


def write_edges(path, edges):
    with open(path, "w", encoding="utf-8") as output:
        for u, v in edges:
            output.write(f"{u} {v}\n")

from collections import defaultdict


# Ground truth: each new edge closes one triangle per common neighbour.
def count_exact_triangles(path):
    neighbors = defaultdict(set)
    triangles = 0

    with open(path, encoding="utf-8") as file:
        for line in file:
            u, v = map(int, line.split())

            triangles += len(neighbors[u] & neighbors[v])

            neighbors[u].add(v)
            neighbors[v].add(u)

    return triangles


if __name__ == "__main__":
    total = count_exact_triangles("data/prepared/web-NotreDame.txt")
    print(f"Exact triangles: {total:,}")
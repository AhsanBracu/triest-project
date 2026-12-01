def count_triangles(edges):
    return sum(count_local_triangles(edges).values()) // 3


def count_local_triangles(edges):
    neighbors = {}
    local = {}

    for u, v in edges:
        neighbors_of_u = neighbors.setdefault(u, set())
        neighbors_of_v = neighbors.setdefault(v, set())

        common_neighbors = neighbors_of_u & neighbors_of_v
        for c in common_neighbors:
            local[c] = local.get(c, 0) + 1
        if common_neighbors:
            local[u] = local.get(u, 0) + len(common_neighbors)
            local[v] = local.get(v, 0) + len(common_neighbors)

        neighbors_of_u.add(v)
        neighbors_of_v.add(u)

    return local

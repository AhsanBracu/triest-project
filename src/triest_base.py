from .reservoir import Reservoir


class TriestBase:
    def __init__(self, size):
        self.reservoir = Reservoir(size)
        self.neighbors = {}
        self.sample_triangles = 0

    def process(self, edge):
        accepted, evicted = self.reservoir.offer(edge)

        if not accepted:
            return

        if evicted is not None:
            self._remove_sampled_edge(evicted)

        self._add_sampled_edge(edge)

    def _add_sampled_edge(self, edge):
        u, v = edge
        neighbors_of_u = self.neighbors.setdefault(u, set())
        neighbors_of_v = self.neighbors.setdefault(v, set())

        common_neighbors = neighbors_of_u & neighbors_of_v
        self.sample_triangles += len(common_neighbors)

        neighbors_of_u.add(v)
        neighbors_of_v.add(u)

    def _remove_sampled_edge(self, edge):
        u, v = edge
        neighbors_of_u = self.neighbors[u]
        neighbors_of_v = self.neighbors[v]

        common_neighbors = neighbors_of_u & neighbors_of_v
        self.sample_triangles -= len(common_neighbors)

        neighbors_of_u.remove(v)
        neighbors_of_v.remove(u)

        if not neighbors_of_u:
            del self.neighbors[u]
        if not neighbors_of_v:
            del self.neighbors[v]


    def estimate(self):
        seen = self.reservoir.seen
        size = self.reservoir.size

        if seen <= size:
            return self.sample_triangles

        scale = (seen * (seen - 1) * (seen - 2)) / (
            size * (size - 1) * (size - 2)
        )
        return self.sample_triangles * scale
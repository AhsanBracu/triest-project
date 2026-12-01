from .reservoir import Reservoir


class TriestBase:
    def __init__(self, size):
        if size < 6:
            raise ValueError("TRIEST needs M >= 6")

        self.reservoir = Reservoir(size)
        self.neighbors = {}
        self.sample_triangles = 0
        self.local_triangles = {}

    def process(self, edge):
        accepted, evicted = self.reservoir.offer(edge)

        if not accepted:
            return

        if evicted is not None:
            self._remove_sampled_edge(evicted)

        self._add_sampled_edge(edge)

    def estimate(self):
        return self._xi() * self.sample_triangles

    def local_estimate(self, node):
        return self._xi() * self.local_triangles.get(node, 0)

    def _xi(self):
        t, m = self.reservoir.seen, self.reservoir.size
        return max(1.0, t * (t - 1) * (t - 2) / (m * (m - 1) * (m - 2)))

    def _add_sampled_edge(self, edge):
        u, v = edge
        neighbors_of_u = self.neighbors.setdefault(u, set())
        neighbors_of_v = self.neighbors.setdefault(v, set())

        self._update_counters(u, v, neighbors_of_u & neighbors_of_v, 1)

        neighbors_of_u.add(v)
        neighbors_of_v.add(u)

    def _remove_sampled_edge(self, edge):
        u, v = edge
        neighbors_of_u = self.neighbors[u]
        neighbors_of_v = self.neighbors[v]

        self._update_counters(u, v, neighbors_of_u & neighbors_of_v, -1)

        neighbors_of_u.remove(v)
        neighbors_of_v.remove(u)

        if not neighbors_of_u:
            del self.neighbors[u]
        if not neighbors_of_v:
            del self.neighbors[v]

    def _update_counters(self, u, v, common_neighbors, sign):
        self.sample_triangles += sign * len(common_neighbors)

        for node in common_neighbors:
            self._add_local(node, sign)
        if common_neighbors:
            self._add_local(u, sign * len(common_neighbors))
            self._add_local(v, sign * len(common_neighbors))

    def _add_local(self, node, amount):
        value = self.local_triangles.get(node, 0) + amount
        if value:
            self.local_triangles[node] = value
        else:
            del self.local_triangles[node]

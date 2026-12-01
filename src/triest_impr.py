from .reservoir import Reservoir


# TRIEST-IMPR (Section 4.2): counts every edge before sampling, weights by eta(t),
# and never decrements on eviction.
class TriestImpr:
    def __init__(self, size):
        if size < 3:
            raise ValueError("TRIEST needs a reservoir of at least 3 edges")

        self.reservoir = Reservoir(size)
        self.neighbors = {}
        self.weighted_triangles = 0.0
        self.local_triangles = {}

    def process(self, edge):
        self._count_triangles(*edge)

        accepted, evicted = self.reservoir.offer(edge)

        if not accepted:
            return

        if evicted is not None:
            self._remove_sampled_edge(evicted)

        self._add_sampled_edge(edge)

    def _count_triangles(self, u, v):
        common_neighbors = self.neighbors.get(u, set()) & self.neighbors.get(v, set())
        if not common_neighbors:
            return

        weight = self._weight()
        self.weighted_triangles += weight * len(common_neighbors)

        for node in common_neighbors:
            self._add_local(node, weight)
        self._add_local(u, weight * len(common_neighbors))
        self._add_local(v, weight * len(common_neighbors))

    def _weight(self):
        # counted before offer(), so the current edge is not in seen yet
        t = self.reservoir.seen + 1
        size = self.reservoir.size
        return max(1.0, (t - 1) * (t - 2) / (size * (size - 1)))

    def _add_local(self, node, amount):
        self.local_triangles[node] = self.local_triangles.get(node, 0.0) + amount

    def _add_sampled_edge(self, edge):
        u, v = edge
        self.neighbors.setdefault(u, set()).add(v)
        self.neighbors.setdefault(v, set()).add(u)

    def _remove_sampled_edge(self, edge):
        u, v = edge
        self.neighbors[u].remove(v)
        self.neighbors[v].remove(u)

        if not self.neighbors[u]:
            del self.neighbors[u]
        if not self.neighbors[v]:
            del self.neighbors[v]

    def estimate(self):
        return self.weighted_triangles

    def local_estimate(self, node):
        return self.local_triangles.get(node, 0.0)

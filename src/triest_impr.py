from .reservoir import Reservoir


class TriestImpr:
    def __init__(self, size):
        if size < 6:
            raise ValueError("TRIEST needs M >= 6")

        self.reservoir = Reservoir(size)
        self.neighbors = {}
        self.weighted_triangles = 0.0
        self.local_triangles = {}

    def process(self, edge):
        self._update_counters(*edge)

        accepted, evicted = self.reservoir.offer(edge)

        if not accepted:
            return

        if evicted is not None:
            self._unlink(evicted)

        self._link(edge)

    def estimate(self):
        return self.weighted_triangles

    def local_estimate(self, node):
        return self.local_triangles.get(node, 0.0)

    def _eta(self):
        # counted before offer(), so the current edge is not in seen yet
        t, m = self.reservoir.seen + 1, self.reservoir.size
        return max(1.0, (t - 1) * (t - 2) / (m * (m - 1)))

    def _update_counters(self, u, v):
        common_neighbors = self.neighbors.get(u, set()) & self.neighbors.get(v, set())
        if not common_neighbors:
            return

        weight = self._eta()
        self.weighted_triangles += weight * len(common_neighbors)

        for node in common_neighbors:
            self._add_local(node, weight)
        self._add_local(u, weight * len(common_neighbors))
        self._add_local(v, weight * len(common_neighbors))

    def _add_local(self, node, amount):
        self.local_triangles[node] = self.local_triangles.get(node, 0.0) + amount

    def _link(self, edge):
        u, v = edge
        self.neighbors.setdefault(u, set()).add(v)
        self.neighbors.setdefault(v, set()).add(u)

    def _unlink(self, edge):
        u, v = edge
        self.neighbors[u].remove(v)
        self.neighbors[v].remove(u)

        if not self.neighbors[u]:
            del self.neighbors[u]
        if not self.neighbors[v]:
            del self.neighbors[v]

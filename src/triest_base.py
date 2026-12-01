from .reservoir import Reservoir


# TRIEST-BASE (Algorithm 1): the counters follow the triangles inside the sample.
class TriestBase:
    def __init__(self, size):
        if size < 3:
            raise ValueError("TRIEST needs a reservoir of at least 3 edges")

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

    def _add_sampled_edge(self, edge):
        u, v = edge
        neighbors_of_u = self.neighbors.setdefault(u, set())
        neighbors_of_v = self.neighbors.setdefault(v, set())

        common_neighbors = neighbors_of_u & neighbors_of_v
        self.sample_triangles += len(common_neighbors)
        self._update_local(u, v, common_neighbors, 1)

        neighbors_of_u.add(v)
        neighbors_of_v.add(u)

    def _remove_sampled_edge(self, edge):
        u, v = edge
        neighbors_of_u = self.neighbors[u]
        neighbors_of_v = self.neighbors[v]

        # the evicted edge takes its sampled triangles with it
        common_neighbors = neighbors_of_u & neighbors_of_v
        self.sample_triangles -= len(common_neighbors)
        self._update_local(u, v, common_neighbors, -1)

        neighbors_of_u.remove(v)
        neighbors_of_v.remove(u)

        if not neighbors_of_u:
            del self.neighbors[u]
        if not neighbors_of_v:
            del self.neighbors[v]

    def _update_local(self, u, v, common_neighbors, sign):
        for node in common_neighbors:
            self._add_local(node, sign)
        if common_neighbors:
            self._add_local(u, sign * len(common_neighbors))
            self._add_local(v, sign * len(common_neighbors))

    # local counters are dropped at 0 to keep memory O(M)
    def _add_local(self, node, amount):
        value = self.local_triangles.get(node, 0) + amount
        if value:
            self.local_triangles[node] = value
        else:
            del self.local_triangles[node]

    # xi(t): one over the chance that a triangle survives in the sample
    def _scale(self):
        seen = self.reservoir.seen
        size = self.reservoir.size

        if seen <= size:
            return 1

        return (seen * (seen - 1) * (seen - 2)) / (
            size * (size - 1) * (size - 2)
        )

    def estimate(self):
        return self.sample_triangles * self._scale()

    def local_estimate(self, node):
        return self.local_triangles.get(node, 0) * self._scale()

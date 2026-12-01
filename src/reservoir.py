from random import randint


# Fixed-size uniform sample of a stream (reservoir sampling, Lecture 4).
class Reservoir:
    def __init__(self, size):
        self.size = size
        self.seen = 0
        self.items = []

    # Returns (accepted, evicted item or None).
    def offer(self, edge):
        self.seen += 1

        if len(self.items) < self.size:
            self.items.append(edge)
            return True, None

        # keep the t-th item with probability M/t, in a uniformly random slot
        slot = randint(1, self.seen)
        if slot > self.size:
            return False, None

        old_edge = self.items[slot - 1]
        self.items[slot - 1] = edge
        return True, old_edge

def reservoir_sample(stream, size):
    reservoir = Reservoir(size)

    for item in stream:
        reservoir.offer(item)

    return reservoir.items
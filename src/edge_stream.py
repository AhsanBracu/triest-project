import gzip


def read_edges(path):
    opener = gzip.open if path.endswith(".gz") else open

    with opener(path, "rt") as lines:
        for line in lines:
            if not line.strip() or line.startswith(("#", "%")):
                continue

            u, v = line.split()[:2]
            yield int(u), int(v)

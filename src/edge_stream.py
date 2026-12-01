import gzip


# Yields (source, target) pairs from a gzipped SNAP edge list.
def read_raw_edges(path):
    with gzip.open(path, "rt", encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if not line or line.startswith("#"):
                continue

            source, target = line.split()
            yield int(source), int(target)
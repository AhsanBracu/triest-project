import gzip


def read_raw_edges(path):
    with gzip.open(path, "rt", encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if not line or line.startswith("#"):
                continue

            source, target = line.split()
            yield int(source), int(target)
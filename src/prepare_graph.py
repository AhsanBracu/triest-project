from .edge_stream import read_raw_edges

# Drops self-loops and repeats; (u, v) and (v, u) become one undirected edge.
def unique_undirected_edges(raw_edges):
    seen_edges = set()

    for source, target in raw_edges:
        if source == target:
            continue

        edge = (min(source, target), max(source, target))

        if edge in seen_edges:
            continue

        seen_edges.add(edge)
        yield edge

# Writes the cleaned stream, one edge per line, and returns the edge count.
def prepare_graph(raw_path, output_path):
    raw_edges = read_raw_edges(raw_path)
    count = 0

    with open(output_path, "w", encoding="utf-8") as output:
        for u, v in unique_undirected_edges(raw_edges):
            output.write(f"{u} {v}\n")
            count += 1

    return count

if __name__ == "__main__":
    # count = prepare_graph(
    #     "data/raw/web-NotreDame.txt.gz",
    #     "data/prepared/web-NotreDame.txt",
    # )
    count = prepare_graph(
        "data/raw/web-BerkStan.txt.gz",
        "data/prepared/web-BerkStan.txt",
    )
    print(f"Saved {count:,} unique undirected edges.")
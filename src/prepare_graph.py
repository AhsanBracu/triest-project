from .edge_stream import read_edges


def undirected_edges(edges):
    seen = set()

    for u, v in edges:
        if u == v:
            continue

        edge = (u, v) if u < v else (v, u)
        if edge not in seen:
            seen.add(edge)
            yield edge


def load_graph_stream(path):
    return list(undirected_edges(read_edges(path)))

from collections import Counter, deque
from dataclasses import dataclass
from itertools import product

Cell = tuple[int, int]

ANCHORS: dict[str, Cell] = {"1": (47, 30), "2": (29, 59), "3": (56, 35)}
TARGET = "2026"


@dataclass
class Graph:
    edges: set[tuple[str, str]]

    @classmethod
    def read(cls, path: str = "input.txt") -> "Graph":
        with open(path) as file:
            edges = {
                (u, v)
                for line in file.read().strip().split()
                for u, connections in [line.split("-")]
                for v in connections.split(",")
            }
        return cls(edges | {(v, u) for u, v in edges})

    @property
    def nodes(self) -> set[str]:
        return {u for u, _ in self.edges}

    def degrees(self) -> Counter[str]:
        return Counter(u for u, _ in self.edges)

    def distances_from(self, start: str) -> dict[str, int]:
        neighbours: dict[str, set[str]] = {}
        for u, v in self.edges:
            neighbours.setdefault(u, set()).add(v)

        dist = {start: 0}
        queue = deque([start])
        while queue:
            u = queue.popleft()
            for v in neighbours.get(u, ()):
                if v not in dist:
                    dist[v] = dist[u] + 1
                    queue.append(v)
        return dist

    def locate(
        self,
        known: dict[str, Cell],
        target: str,
        cells: list[Cell],
    ) -> Cell:
        dist = self.distances_from(target)
        candidates = [cell for cell in cells if fits(cell, dist, known)]
        if len(candidates) != 1:
            raise ValueError(f"expected 1 candidate, got {candidates}")
        return candidates[0]


def fits(cell: Cell, dist: dict[str, int], known: dict[str, Cell]) -> bool:
    x, y = cell
    return all(
        abs(x - kx) + abs(y - ky) == dist[name] for name, (kx, ky) in known.items()
    )


def part1() -> str:
    graph = Graph.read()
    while len(graph.nodes) > 9:
        degrees = graph.degrees()
        graph = Graph(
            {(u, v) for u, v in graph.edges if degrees[u] == 4 and degrees[v] == 4}
        )
    for node, d in graph.degrees().items():
        if d == 4:
            return node
    raise AssertionError("Square should have center.")


def fit_grid(
    origin: Cell,
    size: int,
    corner_dists: dict[str, dict[str, int]],
    anchors: dict[str, Cell],
) -> tuple[dict[str, Cell], list[Cell]] | None:
    ox, oy = origin
    m = size - 1
    corners = [(ox, oy), (ox + m, oy), (ox, oy + m), (ox + m, oy + m)]
    matches = {
        node: [cell for cell in corners if fits(cell, dist, anchors)]
        for node, dist in corner_dists.items()
    }
    if not all(len(cells) == 1 for cells in matches.values()):
        return None
    placed = {node: cells[0] for node, cells in matches.items()}
    if len(set(placed.values())) != 4:
        return None
    window = [(x, y) for x in range(ox, ox + size) for y in range(oy, oy + size)]
    return placed, window


def part2() -> Cell:
    graph = Graph.read()
    degrees = graph.degrees()
    size = int(len(degrees) ** (1 / 2))
    m = size - 1

    corner_dists = {
        node: graph.distances_from(node) for node, d in degrees.items() if d == 2
    }

    xs, ys = zip(*ANCHORS.values())
    origins = product(range(max(xs) - m, min(xs) + 1), range(max(ys) - m, min(ys) + 1))

    fit = next(
        (
            f
            for origin in origins
            if (f := fit_grid(origin, size, corner_dists, ANCHORS))
        ),
        None,
    )
    if fit is None:
        raise AssertionError("no consistent grid origin")
    placed, window = fit
    return graph.locate(placed, TARGET, window)


if __name__ == "__main__":
    print(part1())
    print(part2())

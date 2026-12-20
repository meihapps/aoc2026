from fractions import Fraction
import re
from collections import defaultdict
from dataclasses import dataclass
from typing import override

# can't clash with a real location, as those only match \w+
ORIGIN = "<origin>"


@dataclass
class Value:
    loc: str
    pos: tuple[int, int]


@dataclass
class Translation:
    loc: str
    origin: str
    dx: int
    dy: int


@dataclass
class Between:
    loc: str
    a: str
    b: str


class Rules:
    def __init__(self):
        with open("input.txt") as file:
            rules = [convert(line) for line in file.read().strip().splitlines()]

        # loc -> [(other, dx, dy)], meaning loc = other + (dx, dy)
        self.translations: defaultdict[str, list[tuple[str, int, int]]] = defaultdict(
            list
        )
        self.betweens: list[Between] = []

        for r in rules:
            if isinstance(r, Value):
                self.link(r.loc, ORIGIN, *r.pos)
            elif isinstance(r, Translation):
                self.link(r.loc, r.origin, r.dx, r.dy)
            else:
                self.betweens.append(r)

    @override
    def __str__(self) -> str:
        return f"{self.translations=}\n{self.betweens=}"

    def link(self, loc: str, other: str, dx: int, dy: int):
        """Record that loc = other + (dx, dy), in both directions."""
        self.translations[loc].append((other, dx, dy))
        self.translations[other].append((loc, -dx, -dy))

    def find_groups(self) -> dict[str, tuple[str, int, int]]:
        """Walk the translations, giving loc -> (root, x offset, y offset)."""
        # ORIGIN goes first so that it is always the root of its own group
        starts = [ORIGIN, *self.translations]
        for r in self.betweens:
            starts.extend((r.loc, r.a, r.b))

        places: dict[str, tuple[str, int, int]] = {}
        for root in starts:
            if root in places:
                continue
            places[root] = (root, 0, 0)
            stack = [root]
            while stack:
                node = stack.pop()
                _, x, y = places[node]
                for other, dx, dy in self.translations.get(node, []):
                    if other not in places:
                        places[other] = (root, x - dx, y - dy)
                        stack.append(other)
        return places

    def convert_betweens(self, places: dict[str, tuple[str, int, int]]) -> bool:
        """Turn betweens into translations. Returns whether any were converted."""
        remaining: list[Between] = []
        # (root, root) -> (midpoint, sum of endpoint offsets)
        midpoints: dict[tuple[str, str], tuple[str, int, int]] = {}

        for r in self.betweens:
            root_m, mx, my = places[r.loc]
            root_a, ax, ay = places[r.a]
            root_b, bx, by = places[r.b]
            key = (min(root_a, root_b), max(root_a, root_b))
            sx, sy = ax + bx, ay + by

            if root_a == root_b:
                # both endpoints share a group: m = a + (b - a) / 2
                self.link(r.loc, r.a, (bx - ax) // 2, (by - ay) // 2)
            elif root_m == root_a:
                # midpoint and a share a group: b = m + (m - a)
                self.link(r.b, r.loc, mx - ax, my - ay)
            elif root_m == root_b:
                # midpoint and b share a group: a = m + (m - b)
                self.link(r.a, r.loc, mx - bx, my - by)
            elif key in midpoints:
                # another between spans the same two groups, so the roots cancel
                first, fx, fy = midpoints[key]
                self.link(r.loc, first, (sx - fx) // 2, (sy - fy) // 2)
            else:
                midpoints[key] = (r.loc, sx, sy)
                remaining.append(r)

        changed = len(remaining) < len(self.betweens)
        self.betweens = remaining
        return changed

    def solve(self, loc: str) -> tuple[int, int]:
        while True:
            places = self.find_groups()
            root, x, y = places[loc]
            if root == ORIGIN:
                return x, y
            if not self.convert_betweens(places):
                roots = self.solve_roots(places)
                if root not in roots:
                    raise ValueError(f"the rules don't determine {loc}")
                rx, ry = roots[root]
                px, py = rx + x, ry + y
                if px.denominator != 1 or py.denominator != 1:
                    raise ValueError(f"{loc} is not at an integer point: {px},{py}")
                return int(px), int(py)

    def solve_roots(
        self, places: dict[str, tuple[str, int, int]]
    ) -> dict[str, tuple[Fraction, Fraction]]:
        """Solve the leftover betweens together, giving root -> position."""
        # root -> (coefs, x, y), meaning root = sum(coef * other root) + (x, y)
        solved: dict[str, tuple[dict[str, Fraction], Fraction, Fraction]] = {}

        for r in self.betweens:
            root_m, mx, my = places[r.loc]
            root_a, ax, ay = places[r.a]
            root_b, bx, by = places[r.b]

            # 2m - a - b = 0, with the origin dropping out as it is at 0,0
            coefs: defaultdict[str, Fraction] = defaultdict(Fraction)
            for root, n in ((root_m, 2), (root_a, -1), (root_b, -1)):
                if root != ORIGIN:
                    coefs[root] += n
            cx, cy = Fraction(2 * mx - ax - bx), Fraction(2 * my - ay - by)

            # substitute in everything we already have an expression for
            for root in list(coefs):
                if root in solved:
                    n = coefs.pop(root)
                    sub, sx, sy = solved[root]
                    for k, v in sub.items():
                        coefs[k] += n * v
                    cx += n * sx
                    cy += n * sy

            left = {k: v for k, v in coefs.items() if v}
            if not left:
                if cx or cy:
                    raise ValueError(f"contradiction at {r}")
                continue  # this between told us nothing new

            # rearrange to make one of the roots the subject
            pivot = next(iter(left))
            n = left.pop(pivot)
            expr = {k: -v / n for k, v in left.items()}
            ex, ey = -cx / n, -cy / n

            # substitute the new expression into the earlier ones
            for root, (sub, sx, sy) in solved.items():
                if pivot in sub:
                    n = sub.pop(pivot)
                    for k, v in expr.items():
                        sub[k] = sub.get(k, Fraction(0)) + n * v
                    sub = {k: v for k, v in sub.items() if v}
                    solved[root] = (sub, sx + n * ex, sy + n * ey)
            solved[pivot] = (expr, ex, ey)

        return {root: (x, y) for root, (sub, x, y) in solved.items() if not sub}


def convert(cmd: str) -> Value | Translation | Between:
    if m := re.fullmatch(r"(\w+) is at (\d+),(\d+)", cmd):
        loc, x, y = m.groups()
        return Value(loc, (int(x), int(y)))
    if m := re.fullmatch(r"(\w+) is ([+-]\d+),([+-]\d+) from (\w+)", cmd):
        loc, dx, dy, origin = m.groups()
        return Translation(loc, origin, int(dx), int(dy))
    if m := re.fullmatch(r"(\w+) is between (\w+) and (\w+)", cmd):
        return Between(*m.groups())
    raise ValueError(f"unknown command: {cmd!r}")


def part1():
    rules = Rules()
    print(rules.solve("SHOVEL"))


def part2():
    rules = Rules()
    print(rules.solve("X"))


if __name__ == "__main__":
    part1()
    part2()

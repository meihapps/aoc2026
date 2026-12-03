def read_input() -> set[tuple[int, int]]:
    with open("input.txt") as file:
        return {
            (i, j)
            for i, row in enumerate(file.read().strip().split())
            for j, value in enumerate(row)
            if value == "#"
        }


def part1() -> int:
    inputs = read_input()
    return sum(
        [
            (x1 + abs(y1 - y2), y1) in inputs and (x2 + abs(y1 - y2), y2) in inputs
            for i1, (x1, y1) in enumerate(inputs)
            for i2, (x2, y2) in enumerate(inputs)
            if i1 < i2 and x1 == x2
        ]
    )


def part2() -> int:
    inputs = read_input()
    return (
        sum(
            [
                (x1 - dy, y1 + dx) in inputs and (x2 - dy, y2 + dx) in inputs
                for i1, (x1, y1) in enumerate(inputs)
                for i2, (x2, y2) in enumerate(inputs)
                for dx, dy in [(x2 - x1, y2 - y1)]
                if i1 != i2
            ]
        )
        // 4
    )


if __name__ == "__main__":
    print(part1())
    print(part2())

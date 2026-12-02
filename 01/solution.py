from collections import Counter
from functools import reduce
from operator import mul


def read_input() -> list[int]:
    with open("input.txt") as file:
        return [int(line) for line in file.read().strip().split()]


def part1() -> int:
    return reduce(
        mul, [item for item, _count in Counter(read_input()).most_common(3)], 1
    )


def part2() -> int:
    return reduce(
        mul, [item for item, _count in Counter(read_input()).most_common()[-3:]], 1
    )


if __name__ == "__main__":
    print(part1())
    print(part2())

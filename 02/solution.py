from functools import reduce


value_mapping = {char: i for i, char in enumerate("roygbv")}
value_rank: dict[int, int] = {num: i for i, num in enumerate([0, 5, 4, 3, 2, 1])}


def read_input() -> list[int]:
    with open("input.txt") as file:
        return [0] + [value_mapping[i] for i in file.read().strip()]


def part1() -> int:
    instructions = read_input()
    return sum([((5 + b - a) % 6) + 1 for a, b in zip(instructions, instructions[1:])])


def part2() -> int:
    instructions = sorted(read_input(), key=lambda x: value_rank[x])
    return sum([((5 + b - a) % 6) + 1 for a, b in zip(instructions, instructions[1:])])


if __name__ == "__main__":
    print(part1())
    print(part2())

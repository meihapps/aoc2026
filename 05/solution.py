import re
from typing import Callable


def read_input() -> list[str]:
    with open("input.txt") as file:
        return re.findall(r"\[(\/\d|\*\d|bksp|\d|\d->\d|oct)\]", file.read())


def convert(cmd: str) -> Callable[[str], str]:
    match cmd:
        case "bksp":
            return lambda n: "0" if len(n) == 1 else n[:-1]
        case "oct":
            return lambda n: oct(int(n))[2:]
        case str() if m := re.fullmatch(r"(\d+)->(\d+)", cmd):
            old, new = m.groups()
            return lambda n: str(n).replace(old, new)
        case str() if m := re.fullmatch(r"\*(\d+)", cmd):
            k = m.group(1)
            return lambda n: str(int(n) * int(k))
        case str() if m := re.fullmatch(r"\/(\d+)", cmd):
            k = m.group(1)
            return lambda n: str(int(n) // int(k))
        case str() if cmd.isdigit():
            return lambda n: cmd if n == "0" else n + cmd
        case _:
            raise AssertionError("command does not exist")


def recursive_step1(commands: list[Callable[[str], str]], remaining: int):
    if remaining == 1:
        for command in commands:
            yield command("0")
        return
    for result in set(recursive_step1(commands, remaining - 1)):
        for command in commands:
            yield command(result)


def recursive_step2(commands: list[Callable[[str], str]]) -> set[str]:
    visited: set[str] = set()
    stack = ["0"]

    while stack:
        node = stack.pop()
        if node not in visited:
            visited.add(node)
            stack.extend(
                filter(lambda x: len(x) < 5, [command(node) for command in commands])
            )

    return visited


def part1() -> int:
    return sum(map(int, set(recursive_step1([convert(i) for i in read_input()], 3))))


def part2() -> int:
    return sum(map(int, set(recursive_step2([convert(i) for i in read_input()]))))


if __name__ == "__main__":
    print(part1())
    print(part2())

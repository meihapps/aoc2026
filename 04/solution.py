def read_input1() -> list[list[str]]:
    with open("input.txt") as file:
        return [list(line) for line in file.read().strip().split()]


def read_input2() -> list[str]:
    with open("input.txt") as file:
        return list(file.read().strip().replace("\n", ""))


def distribute(l: list[str], n: int) -> list[int]:
    return [len(set(l[i::n]) - {"?"}) for i in range(n)]


def smallest_period(barcode: list[str]) -> int:
    for n in range(1, len(barcode) + 1):
        if all(d <= 1 for d in distribute(barcode, n)):
            return n

    raise AssertionError("`n = len(barcode)` should always result in a valid output")


def part1() -> int:
    return sum([smallest_period(bc) for bc in read_input1()])


def part2() -> int:
    return smallest_period(read_input2())


if __name__ == "__main__":
    print(part1())
    print(part2())

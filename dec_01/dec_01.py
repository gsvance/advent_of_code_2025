from pathlib import Path
import sys
from typing import Final


def parse_rotations(document: str) -> list[int]:
    rotations = []
    for line in document.strip().split('\n'):
        integer_string = line.strip().replace('R', '+').replace('L', '-')
        rotations.append(int(integer_string))
    return rotations


DIAL_MIN: Final[int] = 0
DIAL_MAX: Final[int] = 99


def rotate_dial(position: int, rotation: int) -> int:
    position += rotation
    position -= DIAL_MIN
    position %= DIAL_MAX - DIAL_MIN + 1
    position += DIAL_MIN
    return position


DIAL_START: Final[int] = 50


def part_1(file: Path) -> None:
    rotations = parse_rotations(file.read_text(encoding='ascii'))
    dial_position = DIAL_START
    num_zeros = 0
    for rotation in rotations:
        dial_position = rotate_dial(dial_position, rotation)
        if dial_position == 0:
            num_zeros += 1
    print('part 1:', num_zeros)


def sign(x: int) -> int:
    if x == 0:
        return 0
    return +1 if x > 0 else -1


def rotate_dial_slowly(position: int, rotation: int) -> tuple[int, int]:
    step = sign(rotation)
    extra_zeros = 0

    for i in range(abs(rotation)):

        if position == 0 and i > 0:
            extra_zeros += 1

        position += step
        if position == DIAL_MIN - 1:
            position = DIAL_MAX
        elif position == DIAL_MAX + 1:
            position = DIAL_MIN

    return position, extra_zeros


def part_2(file: Path) -> None:
    rotations = parse_rotations(file.read_text(encoding='ascii'))
    dial_position = DIAL_START
    num_zeros = 0
    for rotation in rotations:
        dial_position, extra_zeros = rotate_dial_slowly(
            dial_position, rotation
        )
        num_zeros += extra_zeros
        if dial_position == 0:
            num_zeros += 1
    print('part 2:', num_zeros)


if __name__ == '__main__':
    _, arg_1 = sys.argv
    part_1(Path(arg_1))
    part_2(Path(arg_1))

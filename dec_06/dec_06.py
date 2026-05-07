from dataclasses import dataclass
import functools
import operator
from pathlib import Path
import sys
from typing import Callable, Final


OPERATOR_SYMBOLS: Final[frozenset[str]] = frozenset({'+', '*'})

OPERATOR_FUNCTIONS: Final[dict[str, Callable[[int, int], int]]] = {
    '+': operator.add, '*': operator.mul,
}
assert frozenset(OPERATOR_FUNCTIONS.keys()) == OPERATOR_SYMBOLS

OPERATOR_IDENTITIES: Final[dict[str, int]] = {'+': 0, '*': 1}
assert frozenset(OPERATOR_IDENTITIES.keys()) == OPERATOR_SYMBOLS


@dataclass(eq=False, frozen=True, match_args=False, slots=True)
class Problem:
    numbers: tuple[int, ...]
    operator_symbol: str

    def __post_init__(self) -> None:
        assert len(self.numbers) > 0
        assert self.operator_symbol in OPERATOR_SYMBOLS

    def solution(self) -> int:
        return functools.reduce(
            OPERATOR_FUNCTIONS[self.operator_symbol],
            self.numbers,
            OPERATOR_IDENTITIES[self.operator_symbol],
        )


def dimensions(array: list[list[str]]) -> tuple[int, int]:
    n_rows = len(array)

    row_lengths = {len(row) for row in array}
    assert len(row_lengths) == 1
    n_cols = row_lengths.pop()

    return n_rows, n_cols


def rotate_ccw(array: list[list[str]]) -> list[list[str]]:
    n_rows, n_cols = dimensions(array)

    new_array: list[list[str]] = []
    for c in reversed(range(n_cols)):
        new_row: list[str] = []
        for r in range(n_rows):
            new_row.append(array[r][c])
        new_array.append(new_row)

    assert dimensions(new_array) == (n_cols, n_rows)
    return new_array


def parse_problems(worksheet_string: str) -> list[Problem]:
    rows: list[list[str]] = []
    for line in worksheet_string.strip().split('\n'):
        rows.append(line.strip().split())

    columns = rotate_ccw(rows)

    problems: list[Problem] = []
    for column in columns:
        *number_strings, operator_symbol = column
        numbers = tuple(map(int, number_strings))
        problem = Problem(numbers, operator_symbol)
        problems.append(problem)

    return problems


def part_1(file: Path) -> None:
    problems = parse_problems(file.read_text(encoding='ascii'))
    grand_total = sum(problem.solution() for problem in problems)
    print('part 1:', grand_total)


def parse_problems_2(worksheet_string: str) -> list[Problem]:
    char_rows: list[list[str]] = []
    for line in worksheet_string.strip('\n').split('\n'):
        char_rows.append(list(line.strip('\n')))

    char_columns = rotate_ccw(char_rows)
    rotated_lines = [''.join(column).strip() for column in char_columns]
    rotated_worksheet_string = '\n'.join(rotated_lines)

    problems: list[Problem] = []
    for problem_string in rotated_worksheet_string.strip().split('\n\n'):

        number_strings: list[str] = []
        operator_symbol: str | None = None

        for line in problem_string.split('\n'):
            trimmed_line = line.strip()
            if trimmed_line[-1] in OPERATOR_SYMBOLS:
                assert operator_symbol is None
                operator_symbol = trimmed_line[-1]
                number_strings.append(trimmed_line[:-1].strip())
            else:
                number_strings.append(trimmed_line)

        numbers = tuple(map(int, number_strings))
        assert operator_symbol is not None
        problem = Problem(numbers, operator_symbol)
        problems.append(problem)

    return problems


def part_2(file: Path) -> None:
    problems = parse_problems_2(file.read_text(encoding='ascii'))
    grand_total = sum(problem.solution() for problem in problems)
    print('part 2:', grand_total)


if __name__ == '__main__':
    _, arg_1 = sys.argv
    part_1(Path(arg_1))
    part_2(Path(arg_1))

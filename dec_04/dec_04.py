from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Final, Self


@dataclass(frozen=True, match_args=False, slots=True)
class RowCol:
    r: int
    c: int

    def __add__(self, other: Self) -> Self:
        r_sum, c_sum = self.r + other.r, self.c + other.c
        return self.__class__(r=r_sum, c=c_sum)


ADJACENCIES: Final[frozenset[RowCol]] = frozenset({
    RowCol(r=0, c=+1),  # Horizontally
    RowCol(r=+1, c=+1),  # Diagonally
    RowCol(r=+1, c=0),  # Vertically
    RowCol(r=+1, c=-1),  # Back-diagonally
})


PAPER_ROLL: Final[str] = '@'
EMPTY_SPACE: Final[str] = '.'

ACCESS_LIMIT: Final[int] = 4


class Grid:

    @classmethod
    def parse(cls, grid_string: str) -> Self:
        rows: list[list[str]] = []
        for line in grid_string.strip().split('\n'):
            rows.append(list(line.strip()))
        return cls(rows)

    def __init__(self, grid_rows: list[list[str]]) -> None:
        self.grid_rows: list[list[str]] = grid_rows
        row_lengths = set(len(row) for row in self.grid_rows)
        assert len(row_lengths) == 1

    @property
    def r_range(self) -> range:
        return range(len(self.grid_rows))

    @property
    def c_range(self) -> range:
        return range(len(self.grid_rows[0]))

    def get(self, row_col: RowCol) -> str | None:
        if row_col.r not in self.r_range or row_col.c not in self.c_range:
            return None
        return self.grid_rows[row_col.r][row_col.c]

    def find_accessible_paper_rolls(self) -> set[RowCol]:
        adjacent_count: dict[RowCol, int] = {}

        for r in self.r_range:
            for c in self.c_range:
                row_col = RowCol(r=r, c=c)
                if self.get(row_col) != PAPER_ROLL:
                    continue
                adjacent_count[row_col] = adjacent_count.get(row_col, 0)
                for adjacency in ADJACENCIES:
                    if self.get(row_col + adjacency) == PAPER_ROLL:
                        adjacent_count[row_col] += 1
                        adjacent_count[row_col + adjacency] = (
                            adjacent_count.get(row_col + adjacency, 0) + 1
                        )

        return {
            row_col for row_col, count in adjacent_count.items()
            if count < ACCESS_LIMIT
        }

    def remove_paper_rolls(self, paper_rolls: set[RowCol]) -> None:
        for row_col in paper_rolls:
            assert self.get(row_col) == PAPER_ROLL
            self.grid_rows[row_col.r][row_col.c] = EMPTY_SPACE


def part_1(file: Path) -> None:
    grid = Grid.parse(file.read_text(encoding='ascii'))
    accessible_paper_rolls = grid.find_accessible_paper_rolls()
    print('part 1:', len(accessible_paper_rolls))


def part_2(file: Path) -> None:
    grid = Grid.parse(file.read_text(encoding='ascii'))
    total_paper_rolls_removed = 0
    accessible_paper_rolls = grid.find_accessible_paper_rolls()
    while len(accessible_paper_rolls) > 0:
        grid.remove_paper_rolls(accessible_paper_rolls)
        total_paper_rolls_removed += len(accessible_paper_rolls)
        accessible_paper_rolls = grid.find_accessible_paper_rolls()
    print('part 2:', total_paper_rolls_removed)


if __name__ == '__main__':
    _, arg_1 = sys.argv
    part_1(Path(arg_1))
    part_2(Path(arg_1))

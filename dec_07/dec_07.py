from collections import deque
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Final, Self


@dataclass(init=False, repr=False, frozen=True, match_args=False, slots=True)
class Tile:
    code_point: int

    def __init__(self, character: str) -> None:
        object.__setattr__(self, 'code_point', ord(character))

    def __str__(self) -> str:
        return chr(self.code_point)

    def __repr__(self) -> str:
        return f'{self.__class__.__name__}({str(self)!r})'


ENTER: Final[Tile] = Tile('S')
SPACE: Final[Tile] = Tile('.')
SPLITTER: Final[Tile] = Tile('^')
BEAM: Final[Tile] = Tile('|')


@dataclass(frozen=True, match_args=False, kw_only=True, slots=True)
class Point:
    r: int
    c: int

    def __add__(self, other: Self) -> Self:
        return self.__class__(r=self.r + other.r, c=self.c + other.c)


UP: Final[Point] = Point(r=-1, c=0)
DOWN: Final[Point] = Point(r=+1, c=0)
LEFT: Final[Point] = Point(r=0, c=-1)
RIGHT: Final[Point] = Point(r=0, c=+1)


class TachyonManifold:

    def __init__(self, rows: list[list[Tile]]) -> None:
        assert len(rows) > 0
        row_lengths = {len(row) for row in rows}
        assert len(row_lengths) == 1
        assert row_lengths.pop() > 0
        self.rows: list[list[Tile]] = rows

    @classmethod
    def parse(cls, diagram: str) -> Self:
        rows: list[list[Tile]] = []
        for line in diagram.strip().split('\n'):
            row: list[Tile] = []
            for ch in line.strip():
                tile = Tile(ch)
                assert tile in (ENTER, SPACE, SPLITTER)
                row.append(tile)
            rows.append(row)
        return cls(rows)

    def __str__(self) -> str:
        lines: list[str] = []
        for row in self.rows:
            line = ''.join(str(tile) for tile in row)
            lines.append(line)
        return '\n'.join(lines)

    @property
    def n_rows(self) -> int:
        return len(self.rows)

    @property
    def n_cols(self) -> int:
        return len(self.rows[0])

    def get(self, point: Point) -> Tile | None:
        if not 0 <= point.r < self.n_rows:
            return None
        if not 0 <= point.c < self.n_cols:
            return None
        return self.rows[point.r][point.c]

    def update(self, point: Point, tile: Tile) -> None:
        assert 0 <= point.r < self.n_rows
        assert 0 <= point.c < self.n_cols
        self.rows[point.r][point.c] = tile

    def iter_points(self) -> Iterator[Point]:
        for r in range(self.n_rows):
            for c in range(self.n_cols):
                yield Point(r=r, c=c)

    def find_enter_point(self) -> Point:
        enter_point: Point | None = None
        for point in self.iter_points():
            if self.get(point) == ENTER:
                assert enter_point is None
                enter_point = point
        assert enter_point is not None
        return enter_point

    def simulate_beams(self) -> None:
        enter_point = self.find_enter_point()
        active_beams: deque[Point] = deque()
        active_beams.append(enter_point)

        while len(active_beams) > 0:
            beam_point = active_beams.popleft()
            beam_tile = self.get(beam_point)

            if beam_tile is None or beam_tile == BEAM:
                pass  # Off the manifold or there's already a beam here

            elif beam_tile == SPLITTER:
                active_beams.append(beam_point + LEFT)
                active_beams.append(beam_point + RIGHT)

            elif beam_tile == SPACE:
                self.update(beam_point, BEAM)
                active_beams.append(beam_point + DOWN)

            elif beam_tile == ENTER:
                # Same as empty space, but don't overwrite the ENTER tile
                active_beams.append(beam_point + DOWN)

            else:
                raise RuntimeError(f'unknown tile: {beam_tile!r}')

    def count_splits(self) -> int:
        split_count = 0
        for point in self.iter_points():
            if self.get(point) != SPLITTER:
                continue
            if self.get(point + UP) != BEAM:
                continue
            assert self.get(point + LEFT) == BEAM
            assert self.get(point + RIGHT) == BEAM
            split_count += 1
        return split_count


def part_1(file: Path) -> None:
    diagram = file.read_text(encoding='ascii')
    manifold = TachyonManifold.parse(diagram)
    manifold.simulate_beams()
    number_of_splits = manifold.count_splits()
    # print(manifold)
    print('part 1:', number_of_splits)


class QuantumTachyonManifold(TachyonManifold):

    def __init__(self, rows: list[list[Tile]]) -> None:
        super().__init__(rows)
        self.particle_memo: dict[Point, int] = {}

    def simulate_particle(self, particle_point: Point) -> int:
        try:
            return self.particle_memo[particle_point]
        except KeyError:
            pass

        particle_tile = self.get(particle_point)

        if particle_tile is None:
            completed_timelines = 1
        elif particle_tile == SPLITTER:
            left_timelines = self.simulate_particle(particle_point + LEFT)
            right_timelines = self.simulate_particle(particle_point + RIGHT)
            completed_timelines = left_timelines + right_timelines
        elif particle_tile in (SPACE, ENTER):
            completed_timelines = self.simulate_particle(particle_point + DOWN)
        else:
            raise RuntimeError(f'unknown tile: {particle_tile!r}')

        self.particle_memo[particle_point] = completed_timelines
        return completed_timelines

    def simulate_timelines(self) -> int:
        enter_point = self.find_enter_point()
        completed_timelines = self.simulate_particle(enter_point)
        return completed_timelines


def part_2(file: Path) -> None:
    diagram = file.read_text(encoding='ascii')
    manifold = QuantumTachyonManifold.parse(diagram)
    number_of_timelines = manifold.simulate_timelines()
    print('part 2:', number_of_timelines)


if __name__ == '__main__':
    _, arg_1 = sys.argv
    part_1(Path(arg_1))
    part_2(Path(arg_1))

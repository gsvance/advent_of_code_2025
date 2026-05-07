from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Final, Self


def sign(x: int) -> int:
    if x == 0:
        return 0
    return +1 if x > 0 else -1


@dataclass(repr=False, frozen=True, match_args=False, slots=True)
class Vector:
    x: int
    y: int

    def __repr__(self) -> str:
        return f'{self.__class__.__name__}({self.x}, {self.y})'

    def __str__(self) -> str:
        return f'<{self.x}, {self.y}>'

    def __add__(self, other: Self) -> Self:
        return self.__class__(self.x + other.x, self.y + other.y)

    def __neg__(self) -> Self:
        return self.__class__(-self.x, -self.y)

    def __sub__(self, other: Self) -> Self:
        return self + -other

    def length(self) -> int:
        if self.x == 0:
            return abs(self.y)
        if self.y == 0:
            return abs(self.x)
        raise ValueError(f'called {self!r}.length()')

    def unit(self) -> Self:
        if self.x == 0:
            return self.__class__(0, sign(self.y))
        if self.y == 0:
            return self.__class__(sign(self.x), 0)
        raise ValueError(f'called {self!r}.unit()')

    def rotate_left(self) -> Self:
        return self.__class__(x=self.y, y=-self.x)

    def rotate_right(self) -> Self:
        return self.__class__(x=-self.y, y=self.x)


@dataclass(init=False, repr=False, frozen=True, match_args=False, slots=True)
class Tile:
    position: Vector

    @classmethod
    def parse(cls, coordinates_string: str) -> Self:
        x_string, y_string = coordinates_string.strip().split(',')
        return cls(int(x_string), int(y_string))

    def __init__(self, v_or_x: Vector | int, y: int | None = None, /) -> None:
        if isinstance(v_or_x, Vector):
            if y is not None:
                raise TypeError('y must be None when v_or_x is a Vector')
            object.__setattr__(self, 'position', v_or_x)
        else:
            if y is None:
                raise TypeError('y must be an int when v_or_x is an int')
            object.__setattr__(self, 'position', Vector(v_or_x, y))

    @property
    def x(self) -> int:
        return self.position.x

    @property
    def y(self) -> int:
        return self.position.y

    def __repr__(self) -> str:
        return f'{self.__class__.__name__}({self.x}, {self.y})'


def parse_red_tiles(red_tiles_string: str) -> list[Tile]:
    coordinates_strings = red_tiles_string.strip().split('\n')
    return list(map(Tile.parse, coordinates_strings))


@dataclass(init=False, frozen=True, match_args=False, slots=True)
class Rectangle:
    x_min: int
    x_max: int
    y_min: int
    y_max: int

    def __init__(self, corner_1: Tile, corner_2: Tile) -> None:
        object.__setattr__(self, 'x_min', min(corner_1.x, corner_2.x))
        object.__setattr__(self, 'x_max', max(corner_1.x, corner_2.x))
        object.__setattr__(self, 'y_min', min(corner_1.y, corner_2.y))
        object.__setattr__(self, 'y_max', max(corner_1.y, corner_2.y))

    @property
    def width(self) -> int:
        return self.x_max - self.x_min + 1

    @property
    def height(self) -> int:
        return self.y_max - self.y_min + 1

    @property
    def area(self) -> int:
        return self.width * self.height


def generate_rectangles(red_tiles: list[Tile]) -> set[Rectangle]:
    rectangles: set[Rectangle] = set()
    for i in range(len(red_tiles) - 1):
        for j in range(i + 1, len(red_tiles)):
            new_rectangle = Rectangle(red_tiles[i], red_tiles[j])
            rectangles.add(new_rectangle)
    return rectangles


def part_1(file: Path) -> None:
    red_tiles = parse_red_tiles(file.read_text(encoding='ascii'))
    rectangles = generate_rectangles(red_tiles)
    largest_rectangle = max(rectangles, key=lambda r: r.area)
    print('part 1:', largest_rectangle.area)


UP: Final[Vector] = Vector(x=0, y=-1)
LEFT: Final[Vector] = UP.rotate_left()
RIGHT: Final[Vector] = UP.rotate_right()
DOWN: Final[Vector] = RIGHT.rotate_right()


def build_rng_border_sets(
    red_tiles: list[Tile],
) -> tuple[set[Tile], set[Tile]]:
    red_set = set(red_tiles)
    assert len(red_set) == len(red_tiles)
    for red_tile in red_tiles:
        assert Tile(red_tile.position + UP) not in red_set
        assert Tile(red_tile.position + LEFT) not in red_set
        assert Tile(red_tile.position + RIGHT) not in red_set
        assert Tile(red_tile.position + DOWN) not in red_set

    green_set: set[Tile] = set()
    for i, red_tile_1 in enumerate(red_tiles):
        red_tile_2 = red_tiles[(i + 1) % len(red_tiles)]
        diff = red_tile_2.position - red_tile_1.position
        assert diff.length() >= 2
        step = diff.unit()
        green_tile = Tile(red_tile_1.position + step)
        while green_tile.position != red_tile_2.position:
            assert green_tile not in green_set
            green_set.add(green_tile)
            green_tile = Tile(green_tile.position + step)

    assert len(red_set.intersection(green_set)) == 0
    return red_set, green_set


def find_x_intersections(
    red_border: set[Tile], green_border: set[Tile],
) -> dict[int, set[int]]:
    leftmost_red_tile = min(red_border, key=lambda rt: rt.x)
    start_point = leftmost_red_tile.position + LEFT
    start_heading = UP

    x_intersections: dict[int, set[int]] = {}
    my_point = start_point
    my_heading = start_heading
    begin = True

    while (my_point, my_heading) != (start_point, start_heading) or begin:
        begin = False

        ahead_tile = Tile(my_point + my_heading)
        right_tile = Tile(my_point + my_heading.rotate_right())
        diagonal_tile = Tile(right_tile.position + my_heading)

        border_ahead = ahead_tile in green_border or ahead_tile in red_border
        border_right = right_tile in green_border or right_tile in red_border
        border_diagonal = (
            diagonal_tile in green_border or diagonal_tile in red_border
        )

        if my_heading in (UP, DOWN) and border_right:
            try:
                x_intersections[right_tile.y].add(right_tile.x)
            except KeyError:
                x_intersections[right_tile.y] = set([right_tile.x])

        if border_ahead:
            my_heading = my_heading.rotate_left()
        elif not border_right and not border_diagonal:
            my_heading = my_heading.rotate_right()
        else:
            my_point = my_point + my_heading

    return x_intersections


@dataclass(frozen=True, match_args=False, slots=True)
class RowInterval:
    x_min: int
    x_max: int

    def __post_init__(self) -> None:
        assert self.x_min <= self.x_max


def construct_row_intervals(
    x_intersections: dict[int, set[int]],
) -> dict[int, list[RowInterval]]:
    row_intervals: dict[int, list[RowInterval]] = {}

    for y, xs in x_intersections.items():
        sorted_xs = sorted(xs)
        assert len(sorted_xs) % 2 == 0
        row_intervals[y] = []
        for i in range(0, len(sorted_xs), 2):
            row_interval = RowInterval(sorted_xs[i], sorted_xs[i + 1])
            row_intervals[y].append(row_interval)

    return row_intervals


def generate_rng_row_intervals(
    red_tiles: list[Tile],
) -> dict[int, list[RowInterval]]:
    red_border, green_border = build_rng_border_sets(red_tiles)
    x_intersections = find_x_intersections(red_border, green_border)
    row_intervals = construct_row_intervals(x_intersections)
    return row_intervals


def rectangle_contained(
    row_intervals: dict[int, list[RowInterval]], rectangle: Rectangle,
) -> bool:
    for y in range(rectangle.y_min, rectangle.y_max + 1):
        contained = False
        for row_interval in row_intervals[y]:
            if (
                row_interval.x_min <= rectangle.x_min
                and rectangle.x_max <= row_interval.x_max
            ):
                contained = True
                break
        if not contained:
            return False
    return True


def part_2(file: Path) -> None:
    red_tiles = parse_red_tiles(file.read_text(encoding='ascii'))
    rng_row_intervals = generate_rng_row_intervals(red_tiles)
    rectangles = sorted(generate_rectangles(red_tiles), key=lambda r: r.area)
    largest_rng_rectangle: Rectangle | None = None
    while len(rectangles) > 0:
        next_largest_rectangle = rectangles.pop()
        if rectangle_contained(rng_row_intervals, next_largest_rectangle):
            largest_rng_rectangle = next_largest_rectangle
            break
    assert largest_rng_rectangle is not None
    print('part 2:', largest_rng_rectangle.area)


if __name__ == '__main__':
    _, arg_1 = sys.argv
    part_1(Path(arg_1))
    part_2(Path(arg_1))

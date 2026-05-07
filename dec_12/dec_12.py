from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Final, NamedTuple, Self, TypeAlias

import numpy as np
import numpy.typing as npt
import scipy.optimize as spo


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

    def rotate_ccw(self) -> Self:
        return self.__class__(self.y, -self.x)

    def reflect_x(self) -> Self:
        return self.__class__(-self.x, self.y)


PART_OF_SHAPE: Final[str] = '#'
NOT_PART_OF_SHAPE: Final[str] = '.'

SHAPE_X_MIN: Final[int] = 0
SHAPE_X_MAX: Final[int] = 2
SHAPE_Y_MIN: Final[int] = 0
SHAPE_Y_MAX: Final[int] = 2

SHAPE_WIDTH: Final[int] = SHAPE_X_MAX - SHAPE_X_MIN + 1
SHAPE_HEIGHT: Final[int] = SHAPE_Y_MAX - SHAPE_Y_MIN + 1


@dataclass(init=False, repr=False, frozen=True, match_args=False, slots=True)
class Shape:
    points: frozenset[Vector]

    @classmethod
    def parse(cls, shape_string: str) -> Self:
        points: list[Vector] = []
        for y, line in enumerate(shape_string.strip().split('\n')):
            for x, char in enumerate(line.strip()):
                if char == PART_OF_SHAPE:
                    points.append(Vector(x, y))
                elif char != NOT_PART_OF_SHAPE:
                    raise ValueError(f'illegal shape char: {char!r}')
        return cls(points)

    def __init__(self, points: Iterable[Vector]) -> None:
        points_list = list(points)
        x_zero = min(point.x for point in points_list)
        y_zero = min(point.y for point in points_list)
        zero_point = Vector(x_zero, y_zero)
        points_set = frozenset(point - zero_point for point in points_list)

        assert len(points_set) == len(points_list)
        assert min(point.x for point in points_set) == SHAPE_X_MIN
        assert max(point.x for point in points_set) == SHAPE_X_MAX
        assert min(point.y for point in points_set) == SHAPE_Y_MIN
        assert max(point.y for point in points_set) == SHAPE_Y_MAX

        object.__setattr__(self, 'points', points_set)

    def __repr__(self) -> str:
        sorted_points = sorted(self.points, key=lambda p: (p.y, p.x))
        return f'{self.__class__.__name__}({sorted_points!r})'

    def __str__(self) -> str:
        lines: list[str] = []
        for y in range(SHAPE_Y_MIN, SHAPE_Y_MAX + 1):
            chars: list[str] = []
            for x in range(SHAPE_X_MIN, SHAPE_X_MAX + 1):
                if Vector(x, y) in self.points:
                    chars.append(PART_OF_SHAPE)
                else:
                    chars.append(NOT_PART_OF_SHAPE)
            lines.append(''.join(chars))
        return '\n'.join(lines)

    def rotate_ccw(self) -> Self:
        rotated_points = [point.rotate_ccw() for point in self.points]
        return self.__class__(rotated_points)

    def reflect_x(self) -> Self:
        flipped_points = [point.reflect_x() for point in self.points]
        return self.__class__(flipped_points)

    @property
    def area(self) -> int:
        return len(self.points)


def parse_shapes(shapes_string: str) -> list[Shape]:
    shapes: list[Shape] = []
    for section in shapes_string.strip().split('\n\n'):
        index_string, shape_string = section.split('\n', maxsplit=1)
        index = int(index_string.removesuffix(':'))
        shape = Shape.parse(shape_string)
        assert index == len(shapes)
        shapes.append(shape)
    return shapes


@dataclass(frozen=True, match_args=False, slots=True)
class Region:
    size: tuple[int, int]
    counts: tuple[int, ...]

    @classmethod
    def parse(cls, region_string: str) -> Self:
        size_string, counts_string = region_string.strip().split(': ')
        size = tuple(map(int, size_string.strip().split('x')))
        assert len(size) == 2
        counts = tuple(map(int, counts_string.strip().split()))
        return cls(size, counts)

    def __post_init__(self) -> None:
        assert all(s > 0 for s in self.size)
        assert all(p >= 0 for p in self.counts)


def parse_regions(regions_string: str) -> list[Region]:
    return list(map(Region.parse, regions_string.strip().split('\n')))


def parse_shapes_and_regions(
    situation_summary: str,
) -> tuple[list[Shape], list[Region]]:
    shapes_string, regions_string = situation_summary.rsplit('\n\n', 1)
    shapes = parse_shapes(shapes_string)
    regions = parse_regions(regions_string)
    for region in regions:
        assert len(region.counts) == len(shapes)
    return shapes, regions


@dataclass(init=False, repr=False, frozen=True, match_args=False, slots=True)
class Present:
    orientations: frozenset[Shape]

    def __init__(self, shape: Shape) -> None:
        orientations: list[Shape] = []
        orientations.append(shape)
        orientations.append(orientations[-1].rotate_ccw())
        orientations.append(orientations[-1].rotate_ccw())
        orientations.append(orientations[-1].rotate_ccw())
        orientations.append(shape.reflect_x())
        orientations.append(orientations[-1].rotate_ccw())
        orientations.append(orientations[-1].rotate_ccw())
        orientations.append(orientations[-1].rotate_ccw())
        object.__setattr__(self, 'orientations', frozenset(orientations))

    @property
    def area(self) -> int:
        return next(iter(self.orientations)).area


def no_packing_required(region: Region) -> bool:
    width, height = region.size
    width_in_shapes = width // SHAPE_WIDTH
    height_in_shapes = height // SHAPE_HEIGHT
    num_shapes_without_packing = width_in_shapes * height_in_shapes
    return num_shapes_without_packing >= sum(region.counts)


def region_far_too_small(region: Region, presents: list[Present]) -> bool:
    width, height = region.size
    if width < SHAPE_WIDTH or height < SHAPE_HEIGHT:
        return True
    region_area = width * height
    presents_area = 0
    for present, count in zip(presents, region.counts, strict=True):
        presents_area += present.area * count
    return region_area < presents_area


class PresentChoice(NamedTuple):
    present_index: int
    top_left_corner: Vector
    orientation: Shape


U8: Final[TypeAlias] = np.uint8
I32: Final[TypeAlias] = np.int32
F64: Final[TypeAlias] = np.float64


def figure_it_out_the_hard_way(
    region: Region, presents: list[Present],
) -> bool:
    # Define a few simple variables to start out
    region_width, region_height = region.size
    region_area = region_width * region_height

    # Construct sets for the optimization problem
    present_choices: list[PresentChoice] = []
    for index, present in enumerate(presents):
        for y in range(region_height - SHAPE_HEIGHT + 1):
            for x in range(region_width - SHAPE_WIDTH + 1):
                for orientation in present.orientations:
                    present_choices.append(PresentChoice(
                        present_index=index,
                        top_left_corner=Vector(x, y),
                        orientation=orientation,
                    ))

    # Construct params for the optimization problem
    present_data: list[npt.NDArray[U8]] = []
    for present_choice in present_choices:
        present_array = np.zeros((region_height, region_width), dtype=U8)
        for relative_point in present_choice.orientation.points:
            absolute_point = present_choice.top_left_corner + relative_point
            present_array[absolute_point.y, absolute_point.x] = 1
        present_data.append(present_array.flatten())

    # Define the objective function to be "minimized" (maximized * -1)
    coefficients: list[int] = []
    for present_choice in present_choices:
        coefficients.append(present_choice.orientation.area * -1)

    # Declare all decision variables to be binary integers
    integrality = [1] * len(present_choices)
    bounds = spo.Bounds(lb=0, ub=1)

    # Declare constraint to not exceed desired present counts
    counts_matrix = np.zeros((len(presents), len(present_choices)), dtype=U8)
    for i_pc, present_choice in enumerate(present_choices):
        counts_matrix[present_choice.present_index, i_pc] = 1
    counts_constraint = spo.LinearConstraint(
        counts_matrix,
        lb=[0] * len(presents), ub=region.counts,  # type: ignore
    )

    # Declare constraint to forbid overlapping presents
    overlap_matrix = np.empty((region_area, len(present_choices)), dtype=U8)
    for i_pd, present_array in enumerate(present_data):
        overlap_matrix[:, i_pd] = present_array
    overlap_constraint = spo.LinearConstraint(
        overlap_matrix, lb=0, ub=1,
    )

    # Call the solver to see how well it can do
    result = spo.milp(
        np.array(coefficients, dtype=F64),
        integrality=np.array(integrality, dtype=I32),
        bounds=bounds,
        constraints=[counts_constraint, overlap_constraint],
    )
    assert result.status == 0, result.message
    maxed_area = round(float(result.fun) * -1)

    # Determine whether all the presents were fit into the region
    expected_area = 0
    for present, count in zip(presents, region.counts, strict=True):
        expected_area += present.area * count
    assert 0 <= maxed_area <= expected_area
    return maxed_area == expected_area


def region_can_fit_presents(region: Region, presents: list[Present]) -> bool:
    if no_packing_required(region):
        return True
    if region_far_too_small(region, presents):
        return False
    return figure_it_out_the_hard_way(region, presents)


def part_1(file: Path) -> None:
    situation_summary = file.read_text(encoding='ascii')
    shapes, regions = parse_shapes_and_regions(situation_summary)
    presents = [Present(shape) for shape in shapes]
    num_regions_that_can_fit_presents = 0
    for region in regions:
        if region_can_fit_presents(region, presents):
            num_regions_that_can_fit_presents += 1
    print('part 1:', num_regions_that_can_fit_presents)


def part_2(_file: Path) -> None:
    # file.read_text(encoding='ascii')
    print('part 2:', '*')


if __name__ == '__main__':
    _, arg_1 = sys.argv
    part_1(Path(arg_1))
    part_2(Path(arg_1))

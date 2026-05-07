from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Self


class DisjointRangesError(Exception):
    pass


@dataclass(order=True, frozen=True, match_args=False, slots=True)
class Range:
    low: int
    high: int

    @classmethod
    def parse(cls, range_string: str) -> Self:
        low_string, high_string = range_string.strip().split('-')
        return cls(int(low_string), int(high_string))

    def __post_init__(self) -> None:
        assert self.low <= self.high

    def __contains__(self, i: int) -> bool:
        return self.low <= i <= self.high

    def is_below(self, i: int) -> bool:
        return self.high < i

    def is_above(self, i: int) -> bool:
        return self.low > i

    def merge(self, other: Self) -> Self:
        if self.is_below(other.low - 1) or self.is_above(other.high + 1):
            raise DisjointRangesError
        new_low = min(self.low, other.low)
        new_high = max(self.high, other.high)
        return self.__class__(new_low, new_high)

    def __len__(self) -> int:
        return self.high - self.low + 1


@dataclass(eq=False, match_args=False, slots=True)
class RangeSet:
    ranges: list[Range]

    @classmethod
    def parse(cls, ranges_string: str) -> Self:
        ranges: list[Range] = []
        for range_string in ranges_string.strip().split('\n'):
            ranges.append(Range.parse(range_string))
        return cls(ranges)

    def __post_init__(self) -> None:
        keep_consolidating = True
        while keep_consolidating:
            num_ranges = len(self.ranges)
            self._consolidate()
            keep_consolidating = len(self.ranges) < num_ranges

    def _consolidate(self) -> None:
        self.ranges.sort()
        new_ranges: list[Range] = []
        i = 0
        while i < len(self.ranges):
            if i == len(self.ranges) - 1:
                new_ranges.append(self.ranges[i])
                i += 1
                continue
            try:
                new_ranges.append(self.ranges[i].merge(self.ranges[i + 1]))
                i += 2
            except DisjointRangesError:
                new_ranges.append(self.ranges[i])
                i += 1
        self.ranges = new_ranges

    def __contains__(self, i: int) -> bool:
        small_index = 0
        big_index = len(self.ranges) - 1
        while small_index <= big_index:
            middle_index = (small_index + big_index) // 2
            if self.ranges[middle_index].is_below(i):
                small_index = middle_index + 1
            elif self.ranges[middle_index].is_above(i):
                big_index = middle_index - 1
            else:
                assert i in self.ranges[middle_index]
                return True
        return False

    def __len__(self) -> int:
        return sum(len(range_) for range_ in self.ranges)


def parse_database(database: str) -> tuple[RangeSet, list[int]]:
    ranges_string, ids_string = database.strip().split('\n\n')
    fresh_ingredient_id_ranges = RangeSet.parse(ranges_string)
    available_ingredient_ids = list(map(int, ids_string.strip().split('\n')))
    return fresh_ingredient_id_ranges, available_ingredient_ids


def part_1(file: Path) -> None:
    fresh_ingredient_id_ranges, available_ingredient_ids = parse_database(
        file.read_text(encoding='ascii')
    )
    fresh_ingredient_ids = [
        ingredient_id for ingredient_id in available_ingredient_ids
        if ingredient_id in fresh_ingredient_id_ranges
    ]
    print('part 1:', len(fresh_ingredient_ids))


def part_2(file: Path) -> None:
    fresh_ingredient_id_ranges, _ = parse_database(
        file.read_text(encoding='ascii')
    )
    print('part 2:', len(fresh_ingredient_id_ranges))


if __name__ == '__main__':
    _, arg_1 = sys.argv
    part_1(Path(arg_1))
    part_2(Path(arg_1))

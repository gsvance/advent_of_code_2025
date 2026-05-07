from pathlib import Path
import sys


def parse_id_ranges(ranges_string: str) -> list[range]:
    id_ranges: list[range] = []
    for range_string in ranges_string.strip().split(','):
        lower, upper = range_string.strip().split('-')
        this_range = range(int(lower), int(upper) + 1)
        id_ranges.append(this_range)
    return id_ranges


def is_invalid(product_id: int) -> bool:
    id_string = str(product_id)
    num_digits = len(id_string)
    if num_digits % 2 == 1:
        return False
    halfway = num_digits // 2
    left_half = id_string[:halfway]
    right_half = id_string[halfway:]
    return left_half == right_half


def part_1(file: Path) -> None:
    id_ranges = parse_id_ranges(file.read_text(encoding='ascii'))
    invalid_ids_sum = 0
    for id_range in id_ranges:
        for product_id in id_range:
            if is_invalid(product_id):
                invalid_ids_sum += product_id
    print('part 1:', invalid_ids_sum)


def break_into_parts(string: str, num_parts: int) -> list[str] | None:
    length = len(string)
    if num_parts > length or length % num_parts != 0:
        return None
    part_length = length // num_parts
    parts: list[str] = []
    for i in range(num_parts):
        part_start = part_length * i
        part_stop = part_start + part_length
        parts.append(string[part_start:part_stop])
    return parts


def is_invalid_2(product_id: int) -> bool:
    id_string = str(product_id)
    for num_parts in range(2, len(id_string) + 1):
        parts = break_into_parts(id_string, num_parts)
        if parts is None:
            continue
        if len(set(parts)) == 1:
            return True
    return False


def part_2(file: Path) -> None:
    id_ranges = parse_id_ranges(file.read_text(encoding='ascii'))
    invalid_ids_sum = 0
    for id_range in id_ranges:
        for product_id in id_range:
            if is_invalid_2(product_id):
                invalid_ids_sum += product_id
    print('part 2:', invalid_ids_sum)


if __name__ == '__main__':
    _, arg_1 = sys.argv
    part_1(Path(arg_1))
    part_2(Path(arg_1))

from pathlib import Path
import sys


def parse_battery_banks(joltage_ratings: str) -> list[str]:
    return list(map(str.strip, joltage_ratings.strip().split('\n')))


def leftmost_index_of_max_digit(digits: str) -> int:
    assert len(digits) > 0
    max_digit_index, max_digit_value = 0, int(digits[0])
    for digit_index, digit in enumerate(digits[1:], start=1):
        digit_value = int(digit)
        if digit_value > max_digit_value:
            max_digit_index, max_digit_value = digit_index, digit_value
    return max_digit_index


def largest_possible_joltage(battery_bank: str, turned_on: int) -> int:
    assert 0 < turned_on <= len(battery_bank)

    if turned_on == 1:
        max_digit_index = leftmost_index_of_max_digit(battery_bank)
        return int(battery_bank[max_digit_index])

    options_for_first_digit = battery_bank[:-(turned_on-1)]
    max_digit_index = leftmost_index_of_max_digit(options_for_first_digit)
    first_digit = int(options_for_first_digit[max_digit_index])

    options_for_remaining_digits = battery_bank[(max_digit_index+1):]
    remaining_digits = largest_possible_joltage(
        options_for_remaining_digits, turned_on - 1,
    )
    return int(f'{first_digit}{remaining_digits}')


def part_1(file: Path) -> None:
    battery_banks = parse_battery_banks(file.read_text(encoding='ascii'))
    total_output_joltage = sum(
        largest_possible_joltage(bank, 2) for bank in battery_banks
    )
    print('part 1:', total_output_joltage)


def part_2(file: Path) -> None:
    battery_banks = parse_battery_banks(file.read_text(encoding='ascii'))
    new_total_output_joltage = sum(
        largest_possible_joltage(bank, 12) for bank in battery_banks
    )
    print('part 2:', new_total_output_joltage)


if __name__ == '__main__':
    _, arg_1 = sys.argv
    part_1(Path(arg_1))
    part_2(Path(arg_1))

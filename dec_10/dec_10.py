from collections.abc import Iterable, Iterator, Hashable
from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Final, Generic, Self, TypeAlias, TypeVar

import numpy as np
import scipy.optimize as spo


BIT_FROM_LIGHT: Final[dict[str, int]] = {'.': 0x0, '#': 0x1}
LIGHT_FROM_BIT: Final[dict[int, str]] = {
    bit: light for (light, bit) in BIT_FROM_LIGHT.items()
}


@dataclass(repr=False, frozen=True, match_args=False, slots=True)
class Lights:
    bits: int
    number: int

    @classmethod
    def parse(cls, lights_string: str) -> Self:
        bits, number = 0x0, 0
        for light in lights_string.strip().strip(']['):
            bits <<= 1
            bits |= BIT_FROM_LIGHT[light]
            number += 1
        return cls(bits, number)

    def __post_init__(self) -> None:
        assert self.number > 0
        assert 0x0 <= self.bits < (0x1 << self.number)

    def __repr__(self) -> str:
        lights: list[str] = []
        for index in range(self.number):
            mask = 0x1 << (self.number - (index + 1))
            bit = int(bool(self.bits & mask != 0))
            lights.append(LIGHT_FROM_BIT[bit])
        return '[' + ''.join(lights) + ']'

    def toggle(self, index: int) -> Self:
        assert 0 <= index < self.number
        mask = 0x1 << (self.number - (index + 1))
        new_bits = self.bits ^ mask
        return self.__class__(new_bits, self.number)


@dataclass(init=False, repr=False, frozen=True, match_args=False, slots=True)
class Button:
    indices: frozenset[int]

    @classmethod
    def parse(cls, button_string: str) -> Self:
        index_strings = button_string.strip().strip(')(').split(',')
        return cls(map(int, index_strings))

    def __init__(self, indices: Iterable[int]) -> None:
        indices_tuple = tuple(indices)
        assert len(indices_tuple) > 0
        indices_set = frozenset(indices_tuple)
        assert len(indices_set) == len(indices_tuple)
        object.__setattr__(self, 'indices', indices_set)

    def __repr__(self) -> str:
        tuple_repr = repr(tuple(sorted(self.indices)))
        if len(self.indices) == 1:
            return tuple_repr.replace(' ', '').replace(',', '')
        return tuple_repr.replace(' ', '')


@dataclass(init=False, repr=False, frozen=True, match_args=False, slots=True)
class Joltages:
    values: tuple[int, ...]

    @classmethod
    def parse(cls, joltages_string: str) -> Self:
        value_strings = joltages_string.strip().strip('}{').split(',')
        return cls(map(int, value_strings))

    def __init__(self, values: Iterable[int]) -> None:
        values_tuple = tuple(values)
        assert all(value >= 0 for value in values_tuple)
        object.__setattr__(self, 'values', values_tuple)

    def __repr__(self) -> str:
        tuple_repr = repr(self.values)
        return tuple_repr.replace(' ', '').replace('(', '{').replace(')', '}')


@dataclass(init=False, repr=False, frozen=True, match_args=False, slots=True)
class Machine:
    lights: Lights
    buttons: frozenset[Button]
    joltages: Joltages

    @classmethod
    def parse(cls, machine_line: str) -> Self:
        parts = machine_line.strip().split()
        assert len(parts) >= 3

        lights_string = parts[0]
        lights = Lights.parse(lights_string)

        button_strings = parts[1:-1]
        buttons = map(Button.parse, button_strings)

        joltages_string = parts[-1]
        joltages = Joltages.parse(joltages_string)

        return cls(lights, buttons, joltages)

    def __init__(
        self, lights: Lights, buttons: Iterable[Button], joltages: Joltages,
    ) -> None:
        unique_buttons: set[Button] = set()
        for button in buttons:
            assert button not in unique_buttons
            unique_buttons.add(button)

        for button in unique_buttons:
            for index in button.indices:
                assert 0 <= index < lights.number

        assert len(joltages.values) == lights.number

        object.__setattr__(self, 'lights', lights)
        object.__setattr__(self, 'buttons', unique_buttons)
        object.__setattr__(self, 'joltages', joltages)

    def __repr__(self) -> str:
        buttons_repr = ''.join(repr(button) for button in self.buttons)
        repr_parts = [
            f'{self.__class__.__name__}(',
            f'lights={self.lights!r}, ',
            f'buttons={buttons_repr}, ',
            f'joltages={self.joltages!r})',
        ]
        return ''.join(repr_parts)


def parse_machines(manual_remains: str) -> list[Machine]:
    machine_strings = manual_remains.strip().split('\n')
    return list(map(Machine.parse, machine_strings))


def lights_after_button_press(lights: Lights, button: Button) -> Lights:
    for index in button.indices:
        lights = lights.toggle(index)
    return lights


Node = TypeVar('Node', bound=Hashable)

HUGE: Final[int] = 2**63 - 1


class Graph(Generic[Node]):

    def __init__(self) -> None:
        self.adjacent: dict[Node, dict[Node, int]] = {}

    def add_node(self, node: Node) -> None:
        assert node not in self.adjacent
        self.adjacent[node] = {}

    def add_edge(self, node_1: Node, node_2: Node, length: int = 1) -> None:
        assert node_1 in self.adjacent
        assert node_2 in self.adjacent
        assert node_2 not in self.adjacent[node_1]
        self.adjacent[node_1][node_2] = length

    def iter_nodes(self) -> Iterator[Node]:
        return iter(self.adjacent.keys())

    def iter_neighbors(self, node: Node) -> Iterator[tuple[Node, int]]:
        return iter(self.adjacent[node].items())

    def find_shortest_path_length(self, start: Node, end: Node) -> int:
        frontier: set[Node] = {start}
        distance: dict[Node, int] = {start: 0}

        while len(frontier) > 0:
            current = min(frontier, key=lambda node: distance[node])
            frontier.remove(current)

            for neighbor, edge_length in self.iter_neighbors(current):
                new_distance = distance[current] + edge_length
                if new_distance < distance.get(neighbor, HUGE):
                    frontier.add(neighbor)
                    distance[neighbor] = new_distance

        return distance[end]


def fewest_button_presses_required(machine: Machine) -> int:
    graph: Graph[Lights] = Graph()

    for i in range(2 ** machine.lights.number):
        node = Lights(i, machine.lights.number)
        graph.add_node(node)

    for node_1 in graph.iter_nodes():
        for button in machine.buttons:
            node_2 = lights_after_button_press(node_1, button)
            graph.add_edge(node_1, node_2)

    start = Lights(0x0, machine.lights.number)
    end = machine.lights
    return graph.find_shortest_path_length(start, end)


def part_1(file: Path) -> None:
    machines = parse_machines(file.read_text(encoding='ascii'))
    total_button_presses = 0
    for machine in machines:
        total_button_presses += fewest_button_presses_required(machine)
    print('part 1:', total_button_presses)


F64: TypeAlias = np.float64
I32: TypeAlias = np.int32


def fewest_button_presses_required_2(machine: Machine) -> int:
    num_buttons = len(machine.buttons)
    num_joltages = len(machine.joltages.values)

    coefficients = np.ones(num_buttons, dtype=F64)
    integrality = np.ones(num_buttons, dtype=I32)

    max_joltage = max(machine.joltages.values)
    bounds = spo.Bounds(
        lb=np.zeros(num_buttons, dtype=F64),  # type: ignore
        ub=np.full(num_buttons, max_joltage, dtype=F64),  # type: ignore
    )

    matrix = np.zeros((num_joltages, num_buttons), dtype=F64)
    for b, button in enumerate(machine.buttons):
        for index in button.indices:
            matrix[index, b] = 1.0
    joltage_goals = np.array(machine.joltages.values, dtype=F64)
    constraint = spo.LinearConstraint(
        matrix, lb=joltage_goals, ub=joltage_goals  # type: ignore
    )

    result = spo.milp(
        coefficients,
        integrality=integrality,
        bounds=bounds,
        constraints=[constraint],
    )
    assert result.success, result.message
    return round(result.fun)


def part_2(file: Path) -> None:
    machines = parse_machines(file.read_text(encoding='ascii'))
    total_button_presses = 0
    for machine in machines:
        total_button_presses += fewest_button_presses_required_2(machine)
    print('part 2:', total_button_presses)


if __name__ == '__main__':
    _, arg_1 = sys.argv
    part_1(Path(arg_1))
    part_2(Path(arg_1))

from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Final, Self


@dataclass(frozen=True, match_args=False, slots=True)
class JunctionBox:
    x: int
    y: int
    z: int

    @classmethod
    def parse(cls, coordinates_string: str) -> Self:
        x_string, y_string, z_string = coordinates_string.strip().split(',')
        return cls(int(x_string), int(y_string), int(z_string))

    def squared_distance(self, other: Self) -> int:
        delta_x = other.x - self.x
        delta_y = other.y - self.y
        delta_z = other.z - self.z
        return delta_x**2 + delta_y**2 + delta_z**2


def parse_junction_boxes(junction_boxes_string: str) -> list[JunctionBox]:
    coordinates_strings = junction_boxes_string.strip().split('\n')
    return list(map(JunctionBox.parse, coordinates_strings))


@dataclass(init=False, repr=False, frozen=True, match_args=False, slots=True)
class Connection:
    box_pair: frozenset[JunctionBox]

    def __init__(self, box_1: JunctionBox, box_2: JunctionBox) -> None:
        box_pair = frozenset((box_1, box_2))
        assert len(box_pair) == 2
        object.__setattr__(self, 'box_pair', box_pair)

    def __iter__(self) -> Iterator[JunctionBox]:
        return iter(self.box_pair)

    def __repr__(self) -> str:
        box_1, box_2 = self
        return f'{self.__class__.__name__}({box_1!r}, {box_2!r})'

    def squared_length(self) -> int:
        box_1, box_2 = self
        return box_1.squared_distance(box_2)


class Circuit:

    def __init__(self) -> None:
        self.adjacent: dict[JunctionBox, set[JunctionBox]] = {}

    def add_junction_box(self, box: JunctionBox) -> None:
        if box not in self.adjacent:
            self.adjacent[box] = set()

    def add_connection(self, conn: Connection) -> None:
        box_1, box_2 = conn
        self.adjacent[box_1].add(box_2)
        self.adjacent[box_2].add(box_1)

    def iter_junction_boxes(self) -> Iterator[JunctionBox]:
        return iter(self.adjacent.keys())

    def iter_connections(self) -> Iterator[Connection]:
        conns: set[Connection] = set()
        for box_1, boxes in self.adjacent.items():
            for box_2 in boxes:
                conn = Connection(box_1, box_2)
                conns.add(conn)
        return iter(conns)

    def size(self) -> int:
        return len(self.adjacent)


def create_initial_circuits(
    junction_boxes: list[JunctionBox],
) -> dict[JunctionBox, Circuit]:
    circuits: dict[JunctionBox, Circuit] = {}
    for junction_box in junction_boxes:
        new_circuit = Circuit()
        new_circuit.add_junction_box(junction_box)
        circuits[junction_box] = new_circuit
    return circuits


def iter_shortest_connections(
    junction_boxes: list[JunctionBox], limit: int | None = None,
) -> Iterator[Connection]:
    all_conns: set[Connection] = set()
    for i, box_i in enumerate(junction_boxes[:-1]):
        for box_j in junction_boxes[i+1:]:
            new_conn = Connection(box_i, box_j)
            all_conns.add(new_conn)

    sorted_conns = sorted(all_conns, key=Connection.squared_length)
    if limit is not None and len(sorted_conns) > limit:
        sorted_conns = sorted_conns[:limit]
    yield from sorted_conns


def add_new_connection(
    circuits: dict[JunctionBox, Circuit], conn: Connection,
) -> None:
    box_1, box_2 = conn
    circuit_1, circuit_2 = circuits[box_1], circuits[box_2]

    if circuit_1 is circuit_2:
        circuit_1.add_connection(conn)
        return

    for box_from_circuit_2 in circuit_2.iter_junction_boxes():
        circuit_1.add_junction_box(box_from_circuit_2)
    for conn_from_circuit_2 in circuit_2.iter_connections():
        circuit_1.add_connection(conn_from_circuit_2)

    circuit_1.add_connection(conn)

    for box_from_circuit_2 in circuit_2.iter_junction_boxes():
        circuits[box_from_circuit_2] = circuit_1


def find_largest_circuits(
    circuits: dict[JunctionBox, Circuit], num_largest: int,
) -> list[Circuit]:
    unique_circuits: dict[int, Circuit] = {}
    for circuit in circuits.values():
        unique_circuits[id(circuit)] = circuit

    sorted_circuits = sorted(unique_circuits.values(), key=Circuit.size)
    assert len(sorted_circuits) >= num_largest
    return sorted_circuits[-num_largest:]


NUM_SHORTEST_CONNECTIONS: Final[dict[str, int]] = {
    'example_1': 10,
    'input': 1_000,
}
NUM_LARGEST_CIRCUITS: Final[int] = 3


def product(iterable: Iterable[int]) -> int:
    p = 1
    for i in iterable:
        p *= i
    return p


def part_1(file: Path) -> None:
    junction_boxes = parse_junction_boxes(file.read_text(encoding='ascii'))
    circuits = create_initial_circuits(junction_boxes)
    shortest_connections_generator = iter_shortest_connections(
        junction_boxes, limit=NUM_SHORTEST_CONNECTIONS[file.stem]
    )
    for shortest_connection in shortest_connections_generator:
        add_new_connection(circuits, shortest_connection)
    largest_circuits = find_largest_circuits(circuits, NUM_LARGEST_CIRCUITS)
    sizes_product = product(circuit.size() for circuit in largest_circuits)
    print('part 1:', sizes_product)


def count_unique_circuits(circuits: dict[JunctionBox, Circuit]) -> int:
    unique_ids: set[int] = set()
    for circuit in circuits.values():
        unique_ids.add(id(circuit))
    return len(unique_ids)


def part_2(file: Path) -> None:
    junction_boxes = parse_junction_boxes(file.read_text(encoding='ascii'))
    circuits = create_initial_circuits(junction_boxes)
    shortest_connections_generator = iter_shortest_connections(junction_boxes)
    last_connection: Connection | None = None
    while count_unique_circuits(circuits) > 1:
        shortest_connection = next(shortest_connections_generator)
        add_new_connection(circuits, shortest_connection)
        last_connection = shortest_connection
    assert last_connection is not None
    xs_product = product(junction_box.x for junction_box in last_connection)
    print('part 2:', xs_product)


if __name__ == '__main__':
    _, arg_1 = sys.argv
    part_1(Path(arg_1))
    part_2(Path(arg_1))

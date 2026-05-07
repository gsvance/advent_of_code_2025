from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Final, Self


@dataclass(frozen=True, match_args=False, slots=True)
class Device:
    name: str
    outputs: tuple[str, ...]

    @classmethod
    def parse(cls, device_string: str) -> Self:
        name_string, *output_strings = device_string.strip().split()
        name = name_string.removesuffix(':')
        outputs = tuple(output_strings)
        return cls(name, outputs)

    def __post_init__(self) -> None:
        assert len(self.name) == 3
        assert self.name.strip().lower() == self.name
        for output in self.outputs:
            assert len(output) == 3
            assert output.strip().lower() == output


def parse_devices(devices_string: str) -> list[Device]:
    return list(map(Device.parse, devices_string.strip().split('\n')))


class RouteCounterNetwork:

    def __init__(self, devices: list[Device]) -> None:
        self.adjacent: dict[str, set[str]] = {}
        self.route_count: dict[str, int] = {}

        for device in devices:
            for device_output in device.outputs:
                self.add_edge(device.name, device_output)

    def add_node(self, name: str) -> None:
        if name not in self.adjacent:
            self.adjacent[name] = set()

    def add_edge(self, from_name: str, to_name: str) -> None:
        self.add_node(from_name)
        self.add_node(to_name)
        self.adjacent[from_name].add(to_name)

    def count_routes_to(self, to_name: str) -> None:
        self.route_count.clear()
        self.route_count[to_name] = 1
        while len(self.route_count) < len(self.adjacent):
            counted = set(self.route_count.keys())
            uncounted = set(self.adjacent.keys()) - counted
            for name in uncounted:
                outputs = self.adjacent[name]
                if not outputs <= counted:
                    continue
                self.route_count[name] = sum(
                    self.route_count[output] for output in outputs
                )


YOU: Final[str] = 'you'
OUT: Final[str] = 'out'


def part_1(file: Path) -> None:
    if file.stem == 'example_2':
        print('part 1:', '---')
        return

    devices = parse_devices(file.read_text(encoding='ascii'))
    network = RouteCounterNetwork(devices)
    network.count_routes_to(OUT)

    print('part 1:', network.route_count[YOU])


SVR: Final[str] = 'svr'
DAC: Final[str] = 'dac'
FFT: Final[str] = 'fft'


def part_2(file: Path) -> None:
    if file.stem == 'example_1':
        print('part 2:', '---')
        return

    devices = parse_devices(file.read_text(encoding='ascii'))
    network = RouteCounterNetwork(devices)

    network.count_routes_to(DAC)
    svr_to_dac = network.route_count[SVR]
    network.count_routes_to(FFT)
    dac_to_fft = network.route_count[DAC]
    network.count_routes_to(OUT)
    fft_to_out = network.route_count[FFT]
    num_routes_svr_dac_fft_out = svr_to_dac * dac_to_fft * fft_to_out

    network.count_routes_to(FFT)
    svr_to_fft = network.route_count[SVR]
    network.count_routes_to(DAC)
    fft_to_dac = network.route_count[FFT]
    network.count_routes_to(OUT)
    dac_to_out = network.route_count[DAC]
    num_routes_svr_fft_dac_out = svr_to_fft * fft_to_dac * dac_to_out

    print('part 2:', num_routes_svr_dac_fft_out + num_routes_svr_fft_dac_out)


if __name__ == '__main__':
    _, arg_1 = sys.argv
    part_1(Path(arg_1))
    part_2(Path(arg_1))

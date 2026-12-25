"""Integer operator implementation library derived from SkyEgg CSV data."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class SchedAttr:
    name: str
    latency: int
    minimum_cycle: float
    incoming_delay: tuple[float, ...]
    outgoing_delay: float


@dataclass(frozen=True)
class Lib:
    name: str
    sched_attr: tuple[SchedAttr, ...]

    def attrs(self) -> tuple[SchedAttr, ...]:
        return self.sched_attr


@dataclass(frozen=True)
class Implementation:
    impl: str
    function: str
    lib: Lib
    attr_id: int

    @property
    def attr(self) -> SchedAttr:
        return self.lib.attrs()[self.attr_id]


OPCODE_TO_LUT = {
    "arith.addi": "add", "arith.subi": "sub", "arith.muli": "mul",
    "arith.shrsi": "dshr", "arith.shrui": "dshr",
}


def _number(row: dict[str, str], key: str) -> float:
    value = row.get(key, "").strip()
    return float(value) if value else 0.0


class OperatorLibrary:

    def __init__(self, target_clock: float, resource_dir: str | Path | None = None):
        self.target_clock = float(target_clock)
        self.resource_dir = Path(resource_dir) if resource_dir else (
            Path(__file__).resolve().parents[3] / "skyegg-profile" / "xilinx" / "out"
        )
        self.lut_rows = self._load_luts()
        self.dsp_profiles = self._load_dsp_profiles()
        self.dsp_latency = self._select_dsp_latency()
        self._implementations: dict[tuple[str, str, int], Implementation] = {}

    def _dsp_chain_delay(self, attr: SchedAttr) -> float:
        """Back-to-back DSP-to-DSP critical path delay for one DSP profile."""
        incoming = max(attr.incoming_delay, default=0.0)
        if attr.latency == 0:
            return 2.0 * incoming
        return max(attr.outgoing_delay + incoming, attr.minimum_cycle)

    def _select_dsp_latency(self) -> int:
        """Following conventional HLS, select DSP latency before scheduling."""
        if self.target_clock <= 0:
            raise ValueError("target clock must be positive")
        budget = self.target_clock * 0.95
        for latency in range(5):
            profiles = (self.dsp_profiles[(False, latency)],
                        self.dsp_profiles[(True, latency)])
            if all(self._allowed(profile)
                   and self._dsp_chain_delay(profile) <= budget
                   for profile in profiles):
                return latency
        raise ValueError(
            f"no common DSP latency up to 4 satisfies {self.target_clock} ns"
        )

    def _allowed(self, attr: SchedAttr) -> bool:
        values = (*attr.incoming_delay, attr.outgoing_delay, attr.minimum_cycle)
        requirement = max(values, default=0.0)
        return requirement <= self.target_clock * 0.95 and (
            attr.latency != 0 or requirement + 0.65 <= self.target_clock
        )

    def _filter(self, attrs: list[SchedAttr]) -> tuple[SchedAttr, ...]:
        # This is the target-clock filtering/ordering used by SkyEgg LibManager.
        queue: list[SchedAttr] = []
        for attr in attrs:
            if not self._allowed(attr):
                continue
            chaining = max(attr.incoming_delay, default=0.0) + (
                attr.latency * self.target_clock + attr.outgoing_delay
            )
            while queue:
                last = queue.pop()
                last_chaining = max(last.incoming_delay, default=0.0) + (
                    last.latency * self.target_clock + last.outgoing_delay
                )
                if chaining > last_chaining:
                    queue.append(last)
                    break
            queue.append(attr)
        return tuple(queue)

    def _load_luts(self) -> dict[tuple[str, str], SchedAttr]:
        path = self.resource_dir / "lut_timing.csv"
        if not path.exists():
            raise FileNotFoundError(f"SkyEgg LUT timing data is missing: {path}")
        rows: dict[tuple[str, str], SchedAttr] = {}
        with path.open(newline="") as stream:
            for row in csv.DictReader(stream):
                delays = tuple(
                    float(value) for value in (
                        row["A_to_P_max_delay_ns"], row["B_to_P_max_delay_ns"]
                    ) if value.strip()
                )
                operation, widths = row["operation"], row["widths"]
                rows[(operation, widths)] = SchedAttr(
                    f"lut_{operation}_{widths}", 0, 0.0, delays, 0.0
                )
        return rows

    def _load_dsp_profiles(self) -> dict[tuple[bool, int], SchedAttr]:
        path = self.resource_dir / "dsp_timing.csv"
        if not path.exists():
            raise FileNotFoundError(f"SkyEgg DSP timing data is missing: {path}")
        candidates: dict[tuple[bool, int], list[tuple[float, str, SchedAttr]]] = {}
        with path.open(newline="") as stream:
            for row in csv.DictReader(stream):
                preadder = row["has_preadder"].lower() == "true"
                tiers = row["tiers"]
                latency = 0 if tiers == "0" else len(tiers.split("_"))
                if latency > 4:
                    continue
                if latency == 0:
                    incoming = tuple(_number(row, f"direct_path_{port}_to_P_delay_ns")
                                     for port in "ABCD")
                    outgoing = minimum = 0.0
                    score = max(incoming)
                else:
                    incoming = tuple(_number(row, f"input_timing_{port}_delay_ns")
                                     for port in "ABCD")
                    outgoing = _number(row, "output_timing_delay_ns")
                    minimum = _number(row, "min_cycle_timing_delay_ns")
                    score = max(*incoming, outgoing, minimum)
                attr = SchedAttr(row["config_name"], latency, minimum,
                                 incoming, outgoing)
                candidates.setdefault((preadder, latency), []).append(
                    (score, row["config_name"], attr)
                )
        profiles = {key: min(values, key=lambda item: (item[0], item[1]))[2]
                    for key, values in candidates.items()}
        expected = {(pre, latency) for pre in (False, True) for latency in range(5)}
        missing = expected - profiles.keys()
        if missing:
            raise ValueError(f"DSP timing data lacks required profiles: {sorted(missing)}")
        return profiles

    def _register(self, impl: str, function: str, name: str,
                  attrs: list[SchedAttr]) -> tuple[Implementation, ...]:
        filtered = self._filter(attrs)
        if not filtered:
            return ()
        lib = Lib(name, filtered)
        result: list[Implementation] = []
        for attr_id in range(len(filtered)):
            attr = filtered[attr_id]
            implementation = Implementation(impl, function, lib, attr_id)
            self._implementations[(impl, function, attr.latency)] = implementation
            result.append(implementation)
        return tuple(result)

    def lut(self, opcode: str, operand_types: tuple[str, ...], result_type: str,
            predicate: str | None = None) -> tuple[Implementation, ...]:
        width = result_type.removeprefix("i")
        if opcode == "arith.extui":
            source_width = operand_types[0].removeprefix("i")
            attr = SchedAttr(f"extu_{source_width}_{width}", 0, 0.0, (0.15,), 0.0)
            return self._register("lutop", "extui", f"ExtU_{source_width}_{width}", [attr])
        operation = OPCODE_TO_LUT.get(opcode)
        if opcode == "arith.cmpi":
            operation = predicate
        if operation is None:
            return ()
        operand_width = operand_types[0].removeprefix("i")
        widths = f"{operand_width}_{operand_width}"
        attr = self.lut_rows.get((operation, widths))
        if attr is None:
            return ()
        function = {"add": "(a+b)", "sub": "(a-b)", "mul": "(a*b)",
                    "dshr": "(a>>b)"}.get(operation, f"{operation}(a,b)")
        return self._register("lutop", function, f"LUT_{operation}_{widths}", [attr])

    def divider(self, operand_types: tuple[str, ...]) -> tuple[Implementation, ...]:
        path = self.resource_dir / "div_int.csv"
        if not path.exists():
            raise FileNotFoundError(f"integer division requires SkyEgg data: {path}")
        width = operand_types[0].removeprefix("i")
        attrs: list[SchedAttr] = []
        with path.open(newline="") as stream:
            for row in csv.DictReader(stream):
                latency = int(row["latency"])
                if latency == 0:
                    incoming = tuple(_number(row, f"direct_path_{port}_to_P_delay_ns")
                                     for port in "AB")
                    outgoing = 0.0
                else:
                    incoming = tuple(_number(row, f"input_timing_{port}_delay_ns")
                                     for port in "AB")
                    outgoing = _number(row, "output_timing_delay_ns")
                attrs.append(SchedAttr(row["config_name"], latency,
                                       _number(row, "min_cycle_timing_delay_ns"),
                                       incoming, outgoing))
        legal = sorted(self._filter(attrs), key=lambda attr: attr.latency)
        if not legal:
            raise ValueError(
                f"no divider profile satisfies {self.target_clock} ns"
            )
        return self._register(
            "divider", "(a/b)", f"Div_IP_{width}", [legal[0]]
        )

    def dsp(self, function: str, lib_name: str, ports: tuple[int, ...],
            preadder: bool = False) -> tuple[Implementation, ...]:
        profile = self.dsp_profiles[(preadder, self.dsp_latency)]
        attr = SchedAttr(
            profile.name,
            profile.latency,
            profile.minimum_cycle,
            tuple(profile.incoming_delay[index] for index in ports),
            profile.outgoing_delay,
        )
        return self._register("dsp48e2", function, lib_name, [attr])

    def lookup(self, impl: str, function: str, latency: int) -> Implementation:
        return self._implementations[(impl, function, latency)]

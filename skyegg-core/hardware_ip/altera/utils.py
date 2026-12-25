from dataclasses import dataclass
from typing import List

from ..common.base import HWIP


@dataclass
class ExtUIP(HWIP):
    """Extension/passthrough IP — pure wire, platform-agnostic."""

    def get_latency(self) -> int:
        return 0

    def get_ip_name(self) -> str:
        return "extu_passthrough"

    def gen_tcl(self) -> str:
        return ""

    def gen_verilog(self, instance_name: str = "uut",
                    inputs: List[str] | None = None,
                    outputs: List[str] | None = None,
                    clock_signal: str = "clk") -> str:
        inputs = inputs or ["input_signal"]
        outputs = outputs or ["output_signal"]
        return f'assign {outputs[0]} = {inputs[0]};'

    @classmethod
    def from_sched_attr_name(cls, lib_name: str, sched_attr_name: str, module_name: str) -> 'ExtUIP':
        return cls()

    def __str__(self) -> str:
        return "ExtUIP(passthrough)"

    def __repr__(self) -> str:
        return self.__str__()

from dataclasses import dataclass
from typing import List

from ..common.base import HWIP


@dataclass
class ExtUIP(HWIP):
    """Extension/passthrough IP that performs simple signal extension or direct assignment."""

    def get_latency(self) -> int:
        """Get the latency (number of pipeline stages) of this IP."""
        return 0

    def get_ip_name(self) -> str:
        """Generate an IP instance name."""
        return "extu_passthrough"

    def gen_tcl(self) -> str:
        """Generate TCL script for IP creation."""
        return ""

    def gen_verilog(self, instance_name: str = "uut",
                    inputs: List[str] | None = None,
                    outputs: List[str] | None = None,
                    clock_signal: str = "clk") -> str:
        """Generate Verilog instantiation code."""
        inputs = inputs or ["input_signal"]
        outputs = outputs or ["output_signal"]
        return f'assign {outputs[0]} = {inputs[0]};'

    @classmethod
    def from_sched_attr_name(cls, lib_name: str, sched_attr_name: str, module_name: str) -> 'ExtUIP':
        """Create ExtUIP instance (parameters unused as this is a simple passthrough)."""
        return cls()

    def __str__(self) -> str:
        return "ExtUIP(passthrough)"

    def __repr__(self) -> str:
        return self.__str__()

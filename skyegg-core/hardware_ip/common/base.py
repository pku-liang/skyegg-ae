from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List


@dataclass
class HWIP(ABC):
    """Abstract base class for hardware IP configurations."""

    def is_combinational(self) -> bool:
        """Check if this IP configuration is combinational (latency = 0)."""
        return self.get_latency() == 0

    def is_pipelined(self) -> bool:
        """Check if this IP configuration is pipelined (latency > 0)."""
        return self.get_latency() > 0

    @abstractmethod
    def get_latency(self) -> int:
        """Get the latency (number of pipeline stages) of this IP."""
        pass

    @abstractmethod
    def get_ip_name(self) -> str:
        """Generate an IP instance name."""
        pass

    @abstractmethod
    def gen_tcl(self) -> str:
        """Generate TCL script for IP creation."""
        pass

    @abstractmethod
    def gen_verilog(self, instance_name: str = "uut",
                    inputs: List[str] | None = None,
                    outputs: List[str] | None = None,
                    clock_signal: str = "clk") -> str:
        """Generate Verilog instantiation code."""
        pass

    @classmethod
    @abstractmethod
    def from_sched_attr_name(cls, lib_name: str, sched_attr_name: str, module_name: str):
        """Create IP instance from library name and scheduling attribute name."""
        pass

from dataclasses import dataclass
from typing import List

from ..common.base import HWIP


@dataclass
class DividerIP(HWIP):
    """Integer divider using the Altera lpm_divide megafunction (Quartus)."""

    config_name: str
    bitwidth: int
    latency: int
    module_name: str

    def get_latency(self) -> int:
        return self.latency

    def get_resource_name(self) -> str:
        return f"div_int_{self.bitwidth}b"

    def get_ip_name(self) -> str:
        return f"{self.get_resource_name()}_lat{self.latency}"

    @classmethod
    def from_sched_attr_name(cls, lib_name: str, sched_attr_name: str, module_name: str) -> 'DividerIP':
        """Parse Div_IP_{bitwidth}b / div_latency_{latency}."""
        if not lib_name.startswith('Div_IP_'):
            raise ValueError(f"Invalid lib_name: {lib_name}. Expected: 'Div_IP_{{bitwidth}}b'")
        try:
            bitwidth = int(lib_name[len('Div_IP_'):])
        except ValueError:
            raise ValueError(f"Invalid bitwidth in lib_name: {lib_name}")
        if not sched_attr_name.startswith('div_latency_'):
            raise ValueError(f"Invalid sched_attr_name: {sched_attr_name}. Expected: 'div_latency_{{latency}}'")
        try:
            latency = int(sched_attr_name[len('div_latency_'):])
        except ValueError:
            raise ValueError(f"Invalid latency value: {sched_attr_name}")
        return cls(config_name=sched_attr_name, bitwidth=bitwidth, latency=latency, module_name=module_name)

    def gen_tcl(self) -> str:
        """Quartus IP Tcl — none; lpm_divide is auto-resolved by Quartus."""
        return ""

    def gen_verilog(self, instance_name: str = "uut",
                    inputs: List[str] | None = None,
                    outputs: List[str] | None = None,
                    clock_signal: str = "clk") -> str:
        """Quartus Verilog instantiation — lpm_divide megafunction."""
        inputs = inputs or []
        outputs = outputs or []
        dividend = inputs[0] if len(inputs) > 0 else "numer"
        divisor = inputs[1] if len(inputs) > 1 else "denom"
        quotient = outputs[0] if len(outputs) > 0 else "quotient"

        remain_wire = f"{instance_name}_remain"
        return "\n".join([
            f"wire [{self.bitwidth - 1}:0] {remain_wire};",
            f"lpm_divide #(",
            f"    .LPM_WIDTHN({self.bitwidth}),",
            f"    .LPM_WIDTHD({self.bitwidth}),",
            f"    .LPM_PIPELINE({self.latency}),",
            '    .LPM_NREPRESENTATION("SIGNED"),',
            '    .LPM_DREPRESENTATION("SIGNED"),',
            "    .MAXIMIZE_SPEED(5)",
            f") {instance_name} (",
            f"    .numer({dividend}),",
            f"    .denom({divisor}),",
            f"    .quotient({quotient}),",
            f"    .remain({remain_wire}),",
            f"    .clock({clock_signal}), .clken(1'b1), .aclr(1'b0)",
            ");",
        ])

    def __str__(self) -> str:
        return f"DividerIP({self.get_ip_name()}, latency={self.latency})"

    def __repr__(self) -> str:
        return self.__str__()

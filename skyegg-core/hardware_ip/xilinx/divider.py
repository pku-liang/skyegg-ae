from dataclasses import dataclass
from typing import List

from ..common.base import HWIP


@dataclass
class DividerIP(HWIP):
    """Integer divider using Xilinx div_gen IP core (Vivado)."""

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
        """Vivado IP creation Tcl."""
        tcl_lines = [
            "# Create divider IP",
            f"create_ip -name div_gen -vendor xilinx.com -library ip -version 5.1 -module_name {self.module_name}",
            "",
            "# Set divider configuration",
            "set_property -dict [list \\",
        ]
        properties = [
            f"CONFIG.fractional_width {{{self.bitwidth}}}",
            f"CONFIG.latency_configuration {{Manual}}",
            f"CONFIG.latency {{{self.latency}}}",
            f"CONFIG.remainder_type {{Remainder}}",
        ]
        for i, prop in enumerate(properties):
            tcl_lines.append(f"  {prop} \\" if i < len(properties) - 1 else f"  {prop}")
        tcl_lines.append(f"] [get_ips {self.module_name}]")
        return "\n".join(tcl_lines)

    def gen_verilog(self, instance_name: str = "uut",
                    inputs: List[str] | None = None,
                    outputs: List[str] | None = None,
                    clock_signal: str = "clk") -> str:
        """Vivado Verilog instantiation (AXI-Stream div_gen)."""
        inputs = inputs or []
        outputs = outputs or []
        dividend = inputs[0] if len(inputs) > 0 else "dividend"
        divisor = inputs[1] if len(inputs) > 1 else "divisor"
        quotient = outputs[0] if len(outputs) > 0 else "quotient"

        lines = [f"wire [{2 * self.bitwidth - 1}:0] {quotient}_ext;"]
        lines.append(f"{self.module_name} {instance_name} (")
        if self.latency > 0:
            lines.append(f"    .aclk({clock_signal}),")
        lines += [
            "    .s_axis_dividend_tvalid(1'b1),",
            "    .s_axis_divisor_tvalid(1'b1),",
            f"    .s_axis_dividend_tdata({dividend}),",
            f"    .s_axis_divisor_tdata({divisor}),",
            "    .m_axis_dout_tvalid(/* */),",
            f"    .m_axis_dout_tdata({quotient}_ext)",
        ]
        lines.append(");")
        lines.append(f"assign {quotient} = {quotient}_ext[{2 * self.bitwidth - 1}:{self.bitwidth}];")
        return "\n".join(lines)

    def __str__(self) -> str:
        return f"DividerIP({self.get_ip_name()}, latency={self.latency})"

    def __repr__(self) -> str:
        return self.__str__()

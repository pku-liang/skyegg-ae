from dataclasses import dataclass
from typing import TYPE_CHECKING, List

from ..common.base import HWIP

if TYPE_CHECKING:
    from library import DSP48Configuration


@dataclass
class DSP48IP(HWIP):
    """Represents a DSP48 IP configuration with all attributes needed for instantiation."""

    config_name: str
    serialized_config: str
    uses_ad_path: bool
    uses_d_input: bool
    latency: int
    module_name: str
    ports_used: dict[str, bool]
    enabled_tiers: set[str]

    def get_latency(self) -> int:
        """Get the latency (number of pipeline stages) of this IP."""
        return self.latency

    def get_resource_name(self) -> str:
        """Generate a resource name based on configuration."""
        preadder_str = "preadd" if self.uses_ad_path else "nopreadd"
        return f"dsp48_{self.serialized_config}_{preadder_str}"

    def get_ip_name(self) -> str:
        """Generate an IP instance name."""
        return f"{self.get_resource_name()}_lat{self.latency}"

    @classmethod
    def from_sched_attr_name(cls, lib_name: str, sched_attr_name: str, module_name: str) -> 'DSP48IP':
        """Create DSP48IP instance from library name and scheduling attribute name."""
        if not lib_name.startswith('DSP48_'):
            raise ValueError(f"Invalid lib_name format: {lib_name}. Expected format: 'DSP48_{{config}}_{{expr}}'")

        parts = lib_name.split('_', 2)
        if len(parts) < 3:
            raise ValueError(f"Invalid lib_name format: {lib_name}. Expected format: 'DSP48_{{config}}_{{expr}}'")

        serialized_config = parts[1]
        if len(serialized_config) != 10:
            raise ValueError(f"Invalid serialized config length: {serialized_config}. Expected 10 characters.")

        from library import DSP48Configuration

        dsp48_config = DSP48Configuration.deserialize(serialized_config)

        timing_uses_ad_path = sched_attr_name.startswith('preadder_tier')
        timing_uses_direct_path = sched_attr_name.startswith(
            'no_preadder_tier'
        )
        if not timing_uses_ad_path and not timing_uses_direct_path:
            raise ValueError(
                f"Invalid DSP48 timing attribute name: {sched_attr_name}"
            )
        if timing_uses_ad_path != dsp48_config.uses_ad_path:
            raise ValueError(
                "DSP48 timing/configuration mismatch: "
                f"{sched_attr_name} does not match {serialized_config}"
            )

        if sched_attr_name.endswith('tier_0'):
            latency = 0
            enabled_tiers = set()
        elif sched_attr_name.startswith('preadder_tier'):
            enabled_tiers = set(sched_attr_name.split('_')[2:])
            latency = len(enabled_tiers)
        elif sched_attr_name.startswith('no_preadder_tier'):
            enabled_tiers = set(sched_attr_name.split('_')[3:])
            latency = len(enabled_tiers)
        else:
            raise ValueError(f"Invalid sched_attr_name format: {sched_attr_name}. Expected format: 'preadder_tier_{{numbers}}' or 'no_preadder_tier_{{numbers}}'")

        expression = parts[2] if len(parts) > 2 else ""
        ports_used = {
            "A": "A" in expression,
            "B": "B" in expression,
            "C": "C" in expression,
            "D": dsp48_config.uses_d_input,
        }

        config_name = f"dsp48_{serialized_config}_lat{latency}"

        return cls(
            config_name=config_name,
            serialized_config=serialized_config,
            uses_ad_path=dsp48_config.uses_ad_path,
            uses_d_input=dsp48_config.uses_d_input,
            latency=latency,
            module_name=module_name,
            ports_used=ports_used,
            enabled_tiers=enabled_tiers
        )

    def gen_dsp48_config(self) -> 'DSP48Configuration':
        """Generate DSP48Configuration object from serialized config string."""
        from library import DSP48Configuration
        return DSP48Configuration.deserialize(self.serialized_config)

    def gen_tcl(self) -> str:
        """Generate TCL script for creating DSP48 IP - returns empty string as we use primitive."""
        return ""

    def gen_verilog(self, instance_name: str = "uut",
                    inputs: List[str] | None = None,
                    outputs: List[str] | None = None,
                    clock_signal: str = "clk") -> str:
        inputs = inputs or []
        outputs = outputs or []
        inputs_copy = inputs.copy()
        input_a = inputs_copy.pop(0) if inputs_copy and self.ports_used["A"] else 'a'
        input_b = inputs_copy.pop(0) if inputs_copy and self.ports_used["B"] else 'b'
        input_c = inputs_copy.pop(0) if inputs_copy and self.ports_used["C"] else 'c'
        input_d = inputs_copy.pop(0) if inputs_copy and self.ports_used["D"] else 'd'
        output_p = outputs[0] if outputs else 'p'
        return self.gen_verilog_(instance_name, input_a, input_b, input_c, input_d, output_p, clock_signal)

    def _generate_dsp48_parameters(self) -> List[str]:
        """Generate DSP48E2 parameter configuration list."""
        dsp48_config = self.gen_dsp48_config()

        params = [
            f"    .AMULTSEL(\"{dsp48_config.AMULTSEL}\"),",
            "    .A_INPUT(\"DIRECT\"),",
            f"    .BMULTSEL(\"{dsp48_config.BMULTSEL}\"),",
            "    .B_INPUT(\"DIRECT\"),",
            f"    .PREADDINSEL(\"{dsp48_config.PREADDSEL}\"),",
            "    .RND(48'h000000000000),",
            "    .USE_MULT(\"MULTIPLY\"),",
            "    .USE_SIMD(\"ONE48\"),",
            "    .USE_WIDEXOR(\"FALSE\"),",
            "    .XORSIMD(\"XOR24_48_96\"),",
            "    .AUTORESET_PATDET(\"NO_RESET\"),",
            "    .AUTORESET_PRIORITY(\"RESET\"),",
            "    .MASK(48'h3fffffffffff),",
            "    .PATTERN(48'h000000000000),",
            "    .SEL_MASK(\"MASK\"),",
            "    .SEL_PATTERN(\"PATTERN\"),",
            "    .USE_PATTERN_DETECT(\"NO_PATDET\"),",
            "    .IS_ALUMODE_INVERTED(4'b0000),",
            "    .IS_CARRYIN_INVERTED(1'b0),",
            "    .IS_CLK_INVERTED(1'b0),",
            "    .IS_INMODE_INVERTED(5'b00000),",
            "    .IS_OPMODE_INVERTED(9'b000000000),",
            "    .IS_RSTALLCARRYIN_INVERTED(1'b0),",
            "    .IS_RSTALUMODE_INVERTED(1'b0),",
            "    .IS_RSTA_INVERTED(1'b0),",
            "    .IS_RSTB_INVERTED(1'b0),",
            "    .IS_RSTCTRL_INVERTED(1'b0),",
            "    .IS_RSTC_INVERTED(1'b0),",
            "    .IS_RSTD_INVERTED(1'b0),",
            "    .IS_RSTINMODE_INVERTED(1'b0),",
            "    .IS_RSTM_INVERTED(1'b0),",
            "    .IS_RSTP_INVERTED(1'b0),"
        ]

        register_config = self._calculate_register_config()
        params.extend([
            f"    .ACASCREG({register_config['areg']}),",
            f"    .ADREG({register_config['adreg']}),",
            "    .ALUMODEREG(0),",
            f"    .AREG({register_config['areg']}),",
            f"    .BCASCREG({register_config['breg']}),",
            f"    .BREG({register_config['breg']}),",
            "    .CARRYINREG(0),",
            "    .CARRYINSELREG(0),",
            f"    .CREG({register_config['creg']}),",
            f"    .DREG({register_config['dreg']}),",
            "    .INMODEREG(0),",
            f"    .MREG({register_config['mreg']}),",
            "    .OPMODEREG(0),",
            f"    .PREG({register_config['preg']}),"
        ])

        if params:
            params[-1] = params[-1].rstrip(',')

        return params

    def _calculate_register_config(self) -> dict[str, int]:
        """Calculate register configuration values based on enabled tiers."""
        preg = 1 if "6" in self.enabled_tiers else 0

        mreg = 1 if "5" in self.enabled_tiers else 0
        creg = 1 if "5" in self.enabled_tiers else 0

        breg = sum(1 for tier in ["3", "4"] if tier in self.enabled_tiers)

        dreg = 1 if self.uses_d_input and "3" in self.enabled_tiers else 0

        if self.uses_ad_path:
            areg = 1 if '3' in self.enabled_tiers else 0
            adreg = 1 if '4' in self.enabled_tiers else 0
        else:
            areg = sum(1 for tier in ["3", "4"] if tier in self.enabled_tiers)
            adreg = 0

        return {
            'preg': preg, 'mreg': mreg, 'creg': creg,
            'breg': breg, 'dreg': dreg, 'areg': areg, 'adreg': adreg
        }

    def gen_verilog_(self, instance_name: str = "uut",
                    input_a: str = "a", input_b: str = "b",
                    input_c: str = "c", input_d: str = "d",
                    output_p: str = "p",
                    clock_signal: str = "clk") -> str:
        """Generate Verilog instantiation code for the DSP48 primitive."""
        dsp48_config = self.gen_dsp48_config()

        inmode = f"5'b0{int(dsp48_config.INMODE3)}{int(dsp48_config.INMODE2)}00"
        opmode = f"9'b{dsp48_config.OPMODE8_7:02b}{dsp48_config.OPMODE6_4:03b}{dsp48_config.OPMODE3_2:02b}{dsp48_config.OPMODE1_0:02b}"
        alumode_val = f"4'b{dsp48_config.ALUMODE:04b}"

        verilog_lines = [f"DSP48E2 #("]
        verilog_lines.extend(self._generate_dsp48_parameters())
        verilog_lines.append(f") {instance_name} (")

        ports = []

        if self.latency > 0:
            ports.append(f"    .CLK({clock_signal}),")
            ports.append("    .CEA1(1'b1),")
            ports.append("    .CEA2(1'b1),")
            ports.append("    .CEAD(1'b1),")
            ports.append("    .CEALUMODE(1'b1),")
            ports.append("    .CEB1(1'b1),")
            ports.append("    .CEB2(1'b1),")
            ports.append("    .CEC(1'b1),")
            ports.append("    .CECARRYIN(1'b1),")
            ports.append("    .CECTRL(1'b1),")
            ports.append("    .CED(1'b1),")
            ports.append("    .CEINMODE(1'b1),")
            ports.append("    .CEM(1'b1),")
            ports.append("    .CEP(1'b1),")
            ports.append("    .RSTA(1'b0),")
            ports.append("    .RSTALLCARRYIN(1'b0),")
            ports.append("    .RSTALUMODE(1'b0),")
            ports.append("    .RSTB(1'b0),")
            ports.append("    .RSTC(1'b0),")
            ports.append("    .RSTCTRL(1'b0),")
            ports.append("    .RSTD(1'b0),")
            ports.append("    .RSTINMODE(1'b0),")
            ports.append("    .RSTM(1'b0),")
            ports.append("    .RSTP(1'b0),")

        ports.append(f"    .INMODE({inmode}),")
        ports.append(f"    .OPMODE({opmode}),")
        ports.append(f"    .ALUMODE({alumode_val}),")
        ports.append("    .CARRYINSEL(3'b000),")

        if self.ports_used.get("A", False):
            if "2" in self.enabled_tiers:
                a_signal = f"{instance_name}_a_reg2"
            elif "1" in self.enabled_tiers:
                a_signal = f"{instance_name}_a_reg1"
            else:
                a_signal = input_a
            ports.append("    .A({{{{14{{{0}[15]}}}}, {0}}}),".format(a_signal))
        else:
            ports.append("    .A(30'b0),")

        if self.ports_used.get("B", False):
            if "2" in self.enabled_tiers:
                b_signal = f"{instance_name}_b_reg2"
            elif "1" in self.enabled_tiers:
                b_signal = f"{instance_name}_b_reg1"
            else:
                b_signal = input_b
            ports.append("    .B({{{{2{{{0}[15]}}}}, {0}}}),".format(b_signal))
        else:
            ports.append("    .B(18'b0),")

        if self.ports_used.get("C", False):
            if "4" in self.enabled_tiers:
                c_signal = f"{instance_name}_c_reg4"
            elif "3" in self.enabled_tiers:
                c_signal = f"{instance_name}_c_reg3"
            elif "2" in self.enabled_tiers:
                c_signal = f"{instance_name}_c_reg2"
            elif "1" in self.enabled_tiers:
                c_signal = f"{instance_name}_c_reg1"
            else:
                c_signal = input_c
            ports.append("    .C({{{{32{{{0}[15]}}}}, {0}}}),".format(c_signal))
        else:
            ports.append("    .C(48'b0),")

        if self.ports_used.get("D", False):
            if "2" in self.enabled_tiers:
                d_signal = f"{instance_name}_d_reg2"
            elif "1" in self.enabled_tiers:
                d_signal = f"{instance_name}_d_reg1"
            else:
                d_signal = input_d
            ports.append("    .D({{{{11{{{0}[15]}}}}, {0}}}),".format(d_signal))
        else:
            ports.append("    .D(27'b0),")

        ports.append(f"    .P({output_p})")

        verilog_lines.extend(ports)
        verilog_lines.append(");")

        fabric_regs = []
        if self.enabled_tiers:
            fabric_regs.append("")

            for port in ['A', 'B', 'D']:
                if self.ports_used.get(port, False):
                    port_lower = port.lower()
                    reg_stages = []

                    if "1" in self.enabled_tiers:
                        reg_stages.append(f"reg [15:0] {instance_name}_{port_lower}_reg1;")
                    if "2" in self.enabled_tiers:
                        reg_stages.append(f"reg [15:0] {instance_name}_{port_lower}_reg2;")

                    if reg_stages:
                        fabric_regs.extend(reg_stages)
                        fabric_regs.append(f"always @(posedge {clock_signal}) begin")

                        input_signal = {"a": input_a, "b": input_b, "d": input_d}[port_lower]
                        if "1" in self.enabled_tiers and "2" in self.enabled_tiers:
                            fabric_regs.append(f"    {instance_name}_{port_lower}_reg1 <= {input_signal};")
                            fabric_regs.append(f"    {instance_name}_{port_lower}_reg2 <= {instance_name}_{port_lower}_reg1;")
                        elif "1" in self.enabled_tiers:
                            fabric_regs.append(f"    {instance_name}_{port_lower}_reg1 <= {input_signal};")
                        elif "2" in self.enabled_tiers:
                            fabric_regs.append(f"    {instance_name}_{port_lower}_reg2 <= {input_signal};")

                        fabric_regs.extend(["end", ""])

            if self.ports_used.get("C", False):
                reg_stages = []

                if "1" in self.enabled_tiers:
                    reg_stages.append(f"reg [15:0] {instance_name}_c_reg1;")
                if "2" in self.enabled_tiers:
                    reg_stages.append(f"reg [15:0] {instance_name}_c_reg2;")
                if "3" in self.enabled_tiers:
                    reg_stages.append(f"reg [15:0] {instance_name}_c_reg3;")
                if "4" in self.enabled_tiers:
                    reg_stages.append(f"reg [15:0] {instance_name}_c_reg4;")

                if reg_stages:
                    fabric_regs.extend(reg_stages)
                    fabric_regs.append(f"always @(posedge {clock_signal}) begin")

                    enabled_c_tiers = sorted([int(t) for t in self.enabled_tiers if t in ["1", "2", "3", "4"]])

                    for i, tier in enumerate(enabled_c_tiers):
                        if i == 0:
                            fabric_regs.append(f"    {instance_name}_c_reg{tier} <= {input_c};")
                        else:
                            prev_tier = enabled_c_tiers[i-1]
                            fabric_regs.append(f"    {instance_name}_c_reg{tier} <= {instance_name}_c_reg{prev_tier};")

                    fabric_regs.extend(["end", ""])


        if fabric_regs:
            return "\n".join(fabric_regs + verilog_lines)
        else:
            return "\n".join(verilog_lines)

    def __str__(self) -> str:
        return f"DSP48IP({self.get_ip_name()}, latency={self.latency})"

    def __repr__(self) -> str:
        return self.__str__()


def dsp_test():
    """Example usage of DSP48IP class."""
    print("=== DSP48IP Example Usage ===\n")

    print("1. Basic DSP48 multiply-add (A*A+C), tier 123:")
    dsp1 = DSP48IP.from_sched_attr_name(
        'DSP48_00AAB03100_A*A+C',
        'tier123',
        'dsp48_mult_add_0'
    )
    print(dsp1.gen_verilog())

    print("2. DSP48 with pre-adder (A*B+D), tier 34:")
    dsp2 = DSP48IP.from_sched_attr_name(
        'DSP48_10AAB03100_A*B+D',
        'tier34',
        'dsp48_preadd_mult_0'
    )
    print(dsp2.gen_verilog())

    print("3. Sparse tier configuration (tier 2-4-6):")
    dsp3 = DSP48IP.from_sched_attr_name(
        'DSP48_00AAB03100_A*B+C',
        'tier246',
        'dsp48_sparse_0'
    )
    print(dsp3.gen_verilog())

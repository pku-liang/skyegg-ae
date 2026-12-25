from dataclasses import dataclass
from typing import Any, List

from ..common.base import HWIP


PRECISION_CONFIGS = {
    16: {"type": "Half", "exp_width": 5, "frac_width": 11},
    32: {"type": "Single", "exp_width": 8, "frac_width": 24},
    64: {"type": "Double", "exp_width": 11, "frac_width": 53},
}


@dataclass
class FloatingPointIP(HWIP):
    """Floating point IP using Xilinx floating_point IP core (Vivado)."""

    config_name: str
    instruction: str
    bitwidth: int
    dsp_usage: str
    bram_usage: str
    latency: int
    module_name: str

    def get_latency(self) -> int:
        return self.latency

    def get_resource_name(self) -> str:
        return f"fp_{self.instruction}_{self.bitwidth}bit_{self.dsp_usage}_{self.bram_usage}"

    def get_ip_name(self) -> str:
        return f"{self.get_resource_name()}_lat{self.latency}"

    @classmethod
    def from_sched_attr_name(cls, lib_name: str, sched_attr_name: str, module_name: str) -> 'FloatingPointIP':
        """Parse FP_{precision}_{op} / lat{latency}_{dsp_usage}_{bram_usage}."""
        parts = lib_name.split('_', 2)
        if len(parts) != 3:
            raise ValueError(f"Invalid lib_name format: {lib_name}. Expected: 'FP_precision_operation'")
        _, precision_name, op_name = parts

        precision_to_bitwidth = {'f16': 16, 'f32': 32, 'f64': 64}
        if precision_name not in precision_to_bitwidth:
            raise ValueError(f"Unknown precision: {precision_name}. Expected: {list(precision_to_bitwidth)}")
        bitwidth = precision_to_bitwidth[precision_name]

        op_to_instruction = {
            'add': 'add_subtract', 'sub': 'add_subtract', 'mul': 'multiply', 'div': 'divide',
            'exp': 'exponential', 'log': 'logarithm', 'sqrt': 'square_root',
            'inv': 'reciprocal', 'rsqrt': 'rec_square_root',
        }
        if op_name not in op_to_instruction:
            raise ValueError(f"Unknown operation: {op_name}. Expected: {list(op_to_instruction)}")
        instruction = op_to_instruction[op_name]

        attr_parts = sched_attr_name.split('_')
        if len(attr_parts) < 3 or not attr_parts[0].startswith('lat'):
            raise ValueError(f"Invalid sched_attr_name: {sched_attr_name}. Expected: 'lat{{latency}}_{{dsp_usage}}_{{bram_usage}}'")
        latency = int(attr_parts[0][3:])
        dsp_usage = attr_parts[1].replace('-', '_')
        bram_usage = attr_parts[2].replace('-', '_')

        return cls(
            config_name=f"{instruction}_{bitwidth}bit_{dsp_usage}_{bram_usage}_lat{latency}",
            instruction=instruction,
            bitwidth=bitwidth,
            dsp_usage=dsp_usage,
            bram_usage=bram_usage,
            latency=latency,
            module_name=module_name,
        )

    def _get_precision_config(self) -> dict[str, Any]:
        return PRECISION_CONFIGS[self.bitwidth]

    def _get_operation_type(self) -> str:
        if self.instruction in ('add_subtract', 'multiply', 'divide'):
            return 'binary'
        elif self.instruction in ('exponential', 'logarithm', 'reciprocal', 'rec_square_root', 'square_root'):
            return 'unary'
        raise ValueError(f'Unknown operation type: {self.instruction}')

    def gen_tcl(self) -> str:
        """Vivado IP creation Tcl."""
        def to_vivado_name(name: str) -> str:
            return '_'.join(word.capitalize() for word in name.split('_'))

        precision_config = self._get_precision_config()
        operation_type = self._get_operation_type()

        vivado_instruction = to_vivado_name(self.instruction)
        vivado_dsp_usage = to_vivado_name(self.dsp_usage)
        vivado_bram_usage = to_vivado_name(self.bram_usage)

        tcl_lines = [
            f"# Create floating point IP: {self.module_name}",
            f"create_ip -name floating_point -vendor xilinx.com -library ip -version 7.1 -module_name {self.module_name}",
            "",
            f"# Customize IP configuration for {self.config_name}",
            f"set ip_obj [get_ips {self.module_name}]",
            "set valid_props [list_property $ip_obj]",
            "",
            "dict for {k v} {",
        ]
        config_dict = {
            "CONFIG.Operation_Type": vivado_instruction,
            "CONFIG.A_Precision_Type": precision_config['type'],
            "CONFIG.C_A_Exponent_Width": str(precision_config['exp_width']),
            "CONFIG.C_A_Fraction_Width": str(precision_config['frac_width']),
        }
        if operation_type == 'binary':
            config_dict.update({
                "CONFIG.B_Precision_Type": precision_config['type'],
                "CONFIG.C_B_Exponent_Width": str(precision_config['exp_width']),
                "CONFIG.C_B_Fraction_Width": str(precision_config['frac_width']),
            })
        config_dict.update({
            "CONFIG.Result_Precision_Type": precision_config['type'],
            "CONFIG.C_Result_Exponent_Width": str(precision_config['exp_width']),
            "CONFIG.C_Result_Fraction_Width": str(precision_config['frac_width']),
            "CONFIG.Flow_Control": "NonBlocking",
            "CONFIG.Has_RESULT_TREADY": "false",
            "CONFIG.Maximum_Latency": "false",
            **({"CONFIG.C_Latency": str(self.latency)} if not (self.instruction in ("add", "sub") and self.latency >= 12) else {}),
            "CONFIG.C_Rate": "1",
            "CONFIG.C_Mult_Usage": vivado_dsp_usage,
            "CONFIG.C_BRAM_Usage": vivado_bram_usage,
            **({"CONFIG.C_Latency": str(self.latency)} if (self.instruction in ("add", "sub") and self.latency >= 12) else {}),
        })
        for key, value in config_dict.items():
            tcl_lines.append(f"  {key:<35} {value}")
        tcl_lines.extend([
            "} {",
            "  if {[lsearch -exact $valid_props $k] >= 0} {",
            "    set_property $k $v $ip_obj",
            "  } else {",
            '    puts "Skipping $k (not configurable for this IP)"',
            "  }",
            "}",
            "",
        ])
        return "\n".join(tcl_lines)

    def gen_verilog(self, instance_name: str = "uut",
                    inputs: List[str] | None = None,
                    outputs: List[str] | None = None,
                    clock_signal: str = "clk") -> str:
        inputs = inputs or []
        outputs = outputs or []
        input_a = inputs[0] if len(inputs) > 0 else "a"
        input_b = inputs[1] if len(inputs) > 1 else "b"
        output_result = outputs[0] if len(outputs) > 0 else "result"
        return self.gen_verilog_(instance_name, input_a, input_b, output_result, clock_signal)

    def gen_verilog_(self, instance_name: str = "uut",
                    input_a: str = "a", input_b: str = "b",
                    output_result: str = "result",
                    clock_signal: str = "clk") -> str:
        """Vivado Verilog instantiation (AXI-Stream floating_point)."""
        operation_type = self._get_operation_type()
        lines = [f"{self.module_name} {instance_name} ("]
        if self.latency > 0:
            lines.append(f"    .aclk({clock_signal}),")
        lines.extend([
            "    .s_axis_a_tvalid(1'b1),",
            f"    .s_axis_a_tdata({input_a}),",
        ])
        if operation_type == 'binary':
            lines.extend([
                "    .s_axis_b_tvalid(1'b1),",
                f"    .s_axis_b_tdata({input_b}),",
            ])
        lines.extend([
            "    .m_axis_result_tvalid(/* */),",
            f"    .m_axis_result_tdata({output_result})",
        ])
        lines.append(");")
        return "\n".join(lines)

    def __str__(self) -> str:
        return f"FloatingPointIP({self.get_ip_name()}, latency={self.latency})"

    def __repr__(self) -> str:
        return self.__str__()


@dataclass
class FloatingPointAUXIP(HWIP):
    """Auxiliary floating point (sign negation / comparison) using Xilinx IP."""

    config_name: str
    bitwidth: int
    module_name: str

    def get_latency(self) -> int:
        return 0

    def get_resource_name(self) -> str:
        return f"fp_{self.bitwidth}"

    def get_ip_name(self) -> str:
        return f"{self.get_resource_name()}_{self.config_name}"

    @classmethod
    def from_sched_attr_name(cls, lib_name: str, sched_attr_name: str, module_name: str) -> 'FloatingPointAUXIP':
        """Parse FP_{Name}_{bitwidth}."""
        configs = lib_name.split('_')
        if len(configs) < 3:
            raise ValueError(f"Invalid lib_name format: {lib_name}. Expected: 'FP_{{Name}}_{{bitwidth}}'")
        return cls(config_name=configs[1], bitwidth=int(configs[2]), module_name=module_name)

    def _get_precision_config(self) -> dict[str, Any]:
        return PRECISION_CONFIGS[self.bitwidth]

    def gen_tcl(self) -> str:
        if self.config_name != 'Gt':
            return ""
        precision_config = self._get_precision_config()
        tcl_lines = [
            f"# Create floating point IP: {self.config_name}",
            f"create_ip -name floating_point -vendor xilinx.com -library ip -version 7.1 -module_name {self.module_name}",
            "",
            f"# Customize IP configuration for {self.config_name}",
            f"set ip_obj [get_ips {self.module_name}]",
            "set valid_props [list_property $ip_obj]",
            "",
            "dict for {k v} {",
        ]
        config_dict = {
            "CONFIG.Operation_Type": "Compare",
            "CONFIG.C_Compare_Operation": "Greater_Than",
            "CONFIG.A_Precision_Type": precision_config['type'],
            "CONFIG.C_A_Exponent_Width": str(precision_config['exp_width']),
            "CONFIG.C_A_Fraction_Width": str(precision_config['frac_width']),
            "CONFIG.B_Precision_Type": precision_config['type'],
            "CONFIG.C_B_Exponent_Width": str(precision_config['exp_width']),
            "CONFIG.C_B_Fraction_Width": str(precision_config['frac_width']),
            "CONFIG.Result_Precision_Type": "Custom",
            "CONFIG.C_Result_Exponent_Width": str(1),
            "CONFIG.C_Result_Fraction_Width": str(0),
            "CONFIG.Flow_Control": "NonBlocking",
            "CONFIG.Has_RESULT_TREADY": "false",
            "CONFIG.Maximum_Latency": "false",
            "CONFIG.C_Latency": "0",
            "CONFIG.C_Rate": "1",
        }
        for key, value in config_dict.items():
            tcl_lines.append(f"  {key:<35} {value}")
        tcl_lines.extend([
            "} {",
            "  if {[lsearch -exact $valid_props $k] >= 0} {",
            "    set_property $k $v $ip_obj",
            "  } else {",
            '    puts "Skipping $k (not configurable for this IP)"',
            "  }",
            "}",
            "",
        ])
        return "\n".join(tcl_lines)

    def gen_verilog(self, instance_name: str = "uut",
                    inputs: List[str] | None = None,
                    outputs: List[str] | None = None,
                    clock_signal: str = "clk") -> str:
        """Vivado Verilog instantiation."""
        inputs = inputs or []
        outputs = outputs or []
        input_a = inputs[0] if len(inputs) > 0 else "a"
        input_b = inputs[1] if len(inputs) > 1 else "b"
        output_result = outputs[0] if len(outputs) > 0 else "result"

        if self.config_name == 'Neg':
            return f"assign {output_result} = {{~{input_a}[{self.bitwidth - 1}], {input_a}[{self.bitwidth - 2}:0]}};"

        lines = [f"{self.module_name} {instance_name} ("]
        lines += [
            "    .s_axis_a_tvalid(1'b1),",
            f"    .s_axis_a_tdata({input_a}),",
            "    .s_axis_b_tvalid(1'b1),",
            f"    .s_axis_b_tdata({input_b}),",
            "    .m_axis_result_tvalid(/* */),",
            f"    .m_axis_result_tdata({output_result})",
        ]
        lines.append(");")
        return "\n".join(lines)

    def __str__(self) -> str:
        return f"FloatingPointAUXIP({self.get_ip_name()})"

    def __repr__(self) -> str:
        return self.__str__()

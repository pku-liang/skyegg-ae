from dataclasses import dataclass, field
from typing import List

from .base import HWIP


@dataclass
class LUTBasicOp(HWIP):
    """LUT-based combinational operation (arithmetic, logic, compare, shift)."""

    BINARY_OPS = {
        'add': '+', 'sub': '-', 'mul': '*', 'div': '/', 'rem': '%',
        'and': '&', 'or': '|', 'xor': '^', 'dshl': '<<', 'dshr': '>>',
        'lt': '<', 'le': '<=', 'gt': '>', 'ge': '>=', 'eq': '==', 'neq': '!='
    }
    UNARY_OPS = {'neg': '-'}

    config_name: str
    operation: str
    widths: str
    module_name: str
    is_binary: bool
    dsp_block_attr: str = field(default='USE_DSP="no"')

    def get_latency(self) -> int:
        return 0

    def get_ip_name(self) -> str:
        """Generate an IP instance name."""
        return f"lut_{self.operation}_{self.widths}"

    def gen_tcl(self) -> str:
        return ""

    def gen_verilog(self, instance_name: str = "uut",
                    inputs: List[str] | None = None,
                    outputs: List[str] | None = None,
                    clock_signal: str = "clk") -> str:
        """Generate Verilog instantiation code for LUT-based operations."""
        inputs = inputs or []
        outputs = outputs or []

        input_a = inputs[0] if len(inputs) > 0 else "a"
        input_b = inputs[1] if len(inputs) > 1 else "b"
        output_result = outputs[0] if len(outputs) > 0 else "result"

        if self.operation in self.UNARY_OPS:
            expr = f"{self.UNARY_OPS[self.operation]}{input_a}"
        elif self.operation in self.BINARY_OPS and self.is_binary:
            expr = f"{input_a} {self.BINARY_OPS[self.operation]} {input_b}"
        else:
            raise NotImplementedError(f'Unknown operation: {self.operation}')

        if self.dsp_block_attr:
            return f"(* {self.dsp_block_attr} *) assign {output_result} = {expr};"
        return f"assign {output_result} = {expr};"

    @classmethod
    def from_sched_attr_name(cls, lib_name: str, sched_attr_name: str, module_name: str) -> 'LUTBasicOp':
        """Create LUTBasicOp instance from library name (LUT_{operation}_{widths})."""
        if not lib_name.startswith('LUT_'):
            raise ValueError(f"Invalid lib_name format: {lib_name}. Expected: 'LUT_{{operation}}_{{widths}}'")
        parts = lib_name.split('_', 2)
        if len(parts) < 3:
            raise ValueError(f"Invalid lib_name format: {lib_name}. Expected: 'LUT_{{operation}}_{{widths}}'")
        operation, widths = parts[1], parts[2]

        if operation in cls.BINARY_OPS:
            is_binary = True
        elif operation in cls.UNARY_OPS:
            is_binary = False
        else:
            supported = list(cls.BINARY_OPS.keys()) + list(cls.UNARY_OPS.keys())
            raise ValueError(f"Unknown LUT operation: {operation}. Supported: {supported}")

        return cls(
            config_name=f"lut_{operation}_{widths}",
            operation=operation,
            widths=widths,
            module_name=module_name,
            is_binary=is_binary,
        )

    def __str__(self) -> str:
        return f"LUTBasicOp({self.get_ip_name()})"

    def __repr__(self) -> str:
        return self.__str__()

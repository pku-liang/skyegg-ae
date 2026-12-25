from dataclasses import dataclass, field
from typing import Callable, ClassVar, cast, List, Optional
import pathlib
import struct

from xdsl.context import Context
from xdsl.passes import ModulePass
from xdsl.dialects import builtin, func
from xdsl.dialects.builtin import StringAttr, IntegerAttr, ArrayAttr, Attribute, FunctionType, FloatAttr
from xdsl.dialects.arith import ConstantOp
from xdsl.ir import SSAValue, BlockArgument

from hardware_ip import HWIP, create_ip
from debug import DebugMode, dbg_print

class VerilogGenerator:
  """Worker class for generating Verilog code with mutable state."""
  
  value_to_wire: dict[tuple[SSAValue, int], tuple[str, int]] = {}
  constant_ops: set[SSAValue]
  clock_name: str
  module_name: str
  module_inputs: list[str]
  module_outputs: list[str]
  verilog_comments: list[str]
  verilog_ip: str
  verilog_pipeline_reg: str
  verilog_output: str
  tcl: set[str]
  wire_id: int
  submodule_id: int
  platform: str

  def __init__(self, platform: str = "xilinx"):
    self.value_to_wire = {}
    self.constant_ops = set()
    self.clock_name = "clk"
    self.module_name = ""
    self.module_inputs = []
    self.module_outputs = []
    self.verilog_comments = []
    self.verilog_ip = ""
    self.verilog_pipeline_reg = ""
    self.verilog_output = ""
    self.tcl = set()
    self.wire_id = 0
    self.submodule_id = 0
    self.platform = platform
  
  def set_clock_name(self, clock_name: str):
    self.clock_name = clock_name

  def set_module_name(self, module_name: str):
    self.module_name = module_name

  def clear_wire_mappings(self) -> None:
    """Clear all wire mappings for new function processing."""
    self.value_to_wire.clear()

  def append_comment(self, comment: str):
    self.verilog_comments.append(comment)

  @staticmethod
  def xdsl_type_to_bitwidth(var: builtin.FixedBitwidthType) -> int:
    return var.bitwidth
      
  def add_input_ports(self, args: tuple[BlockArgument[Attribute], ...]):
    self.module_inputs.append("input clk")
    for i, arg in enumerate(args):
      self.register_wire(arg, 0, force_name=f'in_{i}')
      arg_type = cast(builtin.FixedBitwidthType, arg.type)
      self.module_inputs.append(f"input [{self.xdsl_type_to_bitwidth(arg_type)-1}:0] in_{i}")
    self.wire_id += len(args)
  
  def add_output_ports(self, ports: ArrayAttr[Attribute]):
    for i, vout in enumerate(ports):
      self.module_outputs.append(f"output [{self.xdsl_type_to_bitwidth(cast(builtin.FixedBitwidthType, vout))-1}:0] out_{i}")

  def register_wire(self, ssa_value: SSAValue, cycle: int, force_name: Optional[str]) -> str:
    if force_name is None:
      wire_name = f'wire_v{self.wire_id}_c{cycle}'
      self.wire_id += 1
    else:
      wire_name = force_name
    self._set_wire_mapping(ssa_value, cycle, wire_name)
    return wire_name
  
  def register_constant(self, ssa_value: SSAValue) -> str:
    wire_name = f'wire_v{self.wire_id}'
    self.wire_id += 1
    self._set_wire_mapping(ssa_value, 0, wire_name)
    self.constant_ops.add(ssa_value)
    return wire_name

  def get_max_finish_cycle(self) -> int:
    """Get maximum finish cycle from wire mappings."""
    max_cycle = 0
    for (_, cycle) in self.value_to_wire.keys():
      max_cycle = max(max_cycle, cycle)
    return max_cycle
  
  def create_ip_from_attributes(self, lib_name: str, attr_name: str) -> HWIP:
    """Create the platform-appropriate IP instance from operation attributes."""
    module_name = str(lib_name) + '_' + str(attr_name.replace('-', '_'))
    return create_ip(lib_name, attr_name, module_name, self.platform)

  def resolve_input_wires(self, operands, cycle_start: int) -> list[str]:
    """Resolve input operands to wire names."""
    mod_inputs: list[str] = []
    for operand in operands:
      mod_inputs.append(self.get_wire_for_operand_pipeline(operand, cycle_start))
    return mod_inputs
  
  def get_wire_for_operand_pipeline(self, operand, cycle) -> str:
    if (cycle < 0):
      raise ValueError(f"Op not found: {operand}")
    wire = self.get_wire_for_operand(operand, cycle)
    if wire is not None:
      return wire
    else:
      wire_last_cycle = self.get_wire_for_operand_pipeline(operand, cycle - 1)
      wire_this_cycle = self.register_wire(operand, cycle, force_name=None)
      self.verilog_pipeline_reg += "\n".join([
        f"reg [{self.xdsl_type_to_bitwidth(operand.type)-1}:0] {wire_this_cycle}_reg;",
        f"always @(posedge {self.clock_name}) begin",
        f"    {wire_this_cycle}_reg <= {wire_last_cycle};",
        f"end",
        f"assign {wire_this_cycle} = {wire_this_cycle}_reg;",
        f""
      ])
      return wire_this_cycle

  def _clear_wire_mappings(self) -> None:
    """Clear all wire mappings for new function processing."""
    self.value_to_wire = {}

  def _set_wire_mapping(self, ssa_value: SSAValue, cycle: int, wire_name: str) -> None:
    """Set wire mapping for SSA value at specific cycle."""
    bitwidth = self.xdsl_type_to_bitwidth(cast(builtin.FixedBitwidthType, ssa_value.type))
    self.value_to_wire[(ssa_value, cycle)] = (wire_name, bitwidth)

  def get_wire_for_operand(self, operand: SSAValue, cycle: int) -> str | None:
    """Get wire name for operand at specified cycle."""
    if operand in self.constant_ops and cycle != 0:
      return self.get_wire_for_operand(operand, 0)
    result = self.value_to_wire.get((operand, cycle))
    return result[0] if result is not None else None

  def _get_max_finish_cycle(self) -> int:
    """Get maximum finish cycle from wire mappings."""
    max_cycle = 0
    for (_, cycle) in self.value_to_wire.keys():
      max_cycle = max(max_cycle, cycle)
    return max_cycle

  def generate_return_assignment(self, operands, func_op: func.FuncOp):
    """Generate return wire assignment."""
    max_finish_cycle = self._get_max_finish_cycle()
    
    for i, operand in enumerate(operands):
      return_wire = self.get_wire_for_operand_pipeline(operand, max_finish_cycle)
      self.verilog_output += f"assign out_{i} = {return_wire};\n"

  def instantiate_module(self, ip: HWIP,
                    inputs: List[str] = [], outputs: List[str] = [],
                    clock_signal: str = "clk"):
    instance_name = 'inst_' + str(self.submodule_id)
    self.verilog_ip += ip.gen_verilog(instance_name, inputs, outputs, clock_signal) + '\n\n'
    self.tcl.add(ip.gen_tcl())
    self.submodule_id += 1

  @staticmethod
  def indent_verilog(input_str: str):
    return '    ' + input_str.replace('\n', '\n    ')
  
  def dump_verilog(self) -> str:
    comments = '\n'.join(["// " + s for s in self.verilog_comments])
    port_list = ",\n    ".join(self.module_inputs + self.module_outputs)
    verilog_header = f"module {self.module_name} (\n    {port_list}\n);"
    verilog_wire_inst = ""
    wire_prefix = '(* multstyle="logic" *) ' if self.platform == "altera" else '(* use_dsp="no" *) '
    for (wire_name, bitwidth) in self.value_to_wire.values():
      if not wire_name.startswith('in_'):
        verilog_wire_inst += f"{wire_prefix}wire [{bitwidth - 1}:0] {wire_name};\n"
    return "\n".join([
      verilog_header, 
      self.indent_verilog(comments),
      self.indent_verilog(verilog_wire_inst), 
      self.indent_verilog(self.verilog_pipeline_reg), 
      self.indent_verilog(self.verilog_ip), 
      self.indent_verilog(self.verilog_output), 
      "endmodule\n"]
    )
  
  def dump_tcl(self) -> str:
    return "\n".join(self.tcl)
    

@dataclass(frozen=True)
class HardwareGenPass(ModulePass):
  """Verilog generation pass."""

  name: ClassVar[str] = "hwgen"
  artifact_path: str
  target_frequency: float
  platform: str = "xilinx"

  def apply(self, _ctx: Context, module_op: builtin.ModuleOp) -> None:
    """Generate Verilog from the optimized module."""
    dbg_print(DebugMode.COMMON, "Hardware Generation Pass: Generating Verilog...")

    verilog_modules: list[str] = []
    tcls: set[str] = set()
    is_altera = self.platform == "altera"

    artifact_path = pathlib.Path(self.artifact_path)
    artifact_path.mkdir(parents=True, exist_ok=True)

    clock_signal = 'clk'
    period = 1000.0 / self.target_frequency

    if is_altera:
        sdc = f"""# Clock definition
create_clock -name clk -period {period} [get_ports {clock_signal}]
"""
        constr_path = artifact_path / "timing_constraints.sdc"
    else:
        sdc = f"""# Clock definition
create_clock -name clk -period {period} [get_ports {clock_signal}]

set_input_delay -clock clk -min 0.0 [get_ports * -filter {{DIRECTION == IN && NAME !~ "*{clock_signal}*"}}]
set_input_delay -clock clk -max 0.0 [get_ports * -filter {{DIRECTION == IN && NAME !~ "*{clock_signal}*"}}]

set_output_delay -clock clk -min 0.0 [get_ports * -filter {{DIRECTION == OUT}}]
set_output_delay -clock clk -max 0.0 [get_ports * -filter {{DIRECTION == OUT}}]
"""
        constr_path = artifact_path / "timing_constraints.xdc"
    constr_path.write_text(sdc)

    for op in module_op.walk():
      if isinstance(op, func.FuncOp):
        verilog_module, tcl = self._generate_verilog_module(op, 'clk')
        verilog_modules.append(verilog_module)
        tcls.add(tcl)
        sym_name = cast(StringAttr, op.sym_name).data
        verilog_path = artifact_path / f"{sym_name}.v"
        tcl_path = artifact_path / f"{sym_name}.tcl"
        runme_path = artifact_path / f"runme_{sym_name}.tcl"

        if is_altera:
            runme = self._quartus_runme(sym_name, artifact_path, verilog_path, tcl_path, constr_path)
        else:
            runme = self._vivado_runme(sym_name, artifact_path, verilog_path, tcl_path, constr_path)

        verilog_path.write_text(verilog_module)
        tcl_path.write_text(tcl)
        runme_path.write_text(runme)

        dbg_print(DebugMode.COMMON, f"\nGenerated Verilog module for {sym_name}: verilog saved to {verilog_path}, tcl saved to {tcl_path}")

  def _quartus_runme(self, sym_name: str, artifact_path: pathlib.Path,
                     verilog_path: pathlib.Path, tcl_path: pathlib.Path,
                     constr_path: pathlib.Path) -> str:
    """Quartus runme Tcl: project + source IP tcl (runtime core gen) + flow."""
    return f"""# Automatically generated by SkyEgg, DO NOT modify

load_package flow
package require ::quartus::project

file mkdir {sym_name}
cd {sym_name}

project_new {sym_name} -overwrite -family "Agilex 7" -device AGFB027R24C2E1V
set_global_assignment -name TOP_LEVEL_ENTITY {sym_name}
set_global_assignment -name SYSTEMVERILOG_FILE {verilog_path.absolute()}
set_global_assignment -name SDC_FILE {constr_path.absolute()}
set_global_assignment -name NUM_PARALLEL_PROCESSORS 8
set_global_assignment -name DSP_BLOCK_BALANCING "logic elements"
set_global_assignment -name AUTO_DSP_RECOGNITION OFF

set_instance_assignment -name VIRTUAL_PIN ON -to clk
set_instance_assignment -name VIRTUAL_PIN ON -to {{in_*}}
set_instance_assignment -name VIRTUAL_PIN ON -to {{out_*}}

source {tcl_path.absolute()}

execute_module -tool syn
execute_module -tool fit
execute_module -tool sta
"""

  def _vivado_runme(self, sym_name: str, artifact_path: pathlib.Path,
                    verilog_path: pathlib.Path, tcl_path: pathlib.Path,
                    constr_path: pathlib.Path) -> str:
    """Vivado runme Tcl (original flow)."""
    return f"""# Automatically generated by SkyEgg, DO NOT modify

set_param general.maxThreads 8
create_project {sym_name} {artifact_path.absolute()}/{sym_name} -part xcku3p-ffvd900-1-i -force

source {tcl_path.absolute()}

add_files -norecurse {verilog_path.absolute()}
update_compile_order -fileset sources_1

set_property top {sym_name} [current_fileset]

add_files -fileset constrs_1 -norecurse {constr_path.absolute()}

set_property -name {{STEPS.SYNTH_DESIGN.ARGS.MORE OPTIONS}} -value {{-mode out_of_context}} -objects [get_runs synth_1]
launch_runs synth_1 -jobs 16
wait_on_runs synth_1

open_run synth_1

report_timing -max_paths 100000 -delay_type max -sort_by slack -file {artifact_path.absolute()}/vivado_timing_report_{sym_name}.rpt
report_utilization -hierarchical -file {artifact_path.absolute()}/vivado_resource_report_{sym_name}.rpt

exit
"""

  def _generate_verilog_module(self, func_op: func.FuncOp, clock_signal: str = 'clk') -> tuple[str, str]:
    """Generate Verilog module for a function."""
    generator = VerilogGenerator(self.platform)

    module_name = cast(StringAttr, func_op.sym_name).data
    generator.set_clock_name(clock_signal)
    generator.set_module_name(module_name)
    generator.add_input_ports(func_op.args)
    generator.add_output_ports(cast(FunctionType, func_op.function_type).outputs)
    generator.append_comment(f'Latency: {cast(IntegerAttr, func_op.attributes["skyegg.latency"]).value.data}')
    generator.append_comment(f'Runtime: {cast(FloatAttr, func_op.attributes["skyegg.schedule.runtime"]).value.data}')

    for op in func_op.walk():
      if op.name == "skyegg.impl":
        lib_name = cast(StringAttr, op.attributes["lib_name"]).data
        attr_name = cast(StringAttr, op.attributes["attr_name"]).data

        ip = generator.create_ip_from_attributes(lib_name, attr_name)
        
        latency = ip.get_latency()
        cycle_start = cast(IntegerAttr, op.attributes["cycle_start"]).value.data
        cycle_end = latency + cycle_start

        output_wires = [generator.register_wire(r, cycle_end, force_name=None) for r in op.results]

        input_wires = generator.resolve_input_wires(op.operands, cycle_start)

        generator.instantiate_module(ip, input_wires, output_wires, clock_signal)
      
      if op.name == "arith.constant":
        op = cast(ConstantOp, op)
        
        const_wire = generator.register_wire(op.result, 0, force_name=None)
        bitwidth = generator.xdsl_type_to_bitwidth(cast(builtin.FixedBitwidthType, op.result.type))
        
        const_value_str = ""
        if isinstance(op.value, IntegerAttr):
          const_value = cast(IntegerAttr, op.value).value.data
          if const_value < 0:
            const_value_str = f"assign {const_wire} = -{bitwidth}'d{abs(const_value)};\n"
          else:
            const_value_str = f"assign {const_wire} = {bitwidth}'d{const_value};\n"
        elif isinstance(op.value, FloatAttr):
          float_val = op.value.value.data
          if bitwidth == 32:
            ieee754_bytes = struct.pack('>f', float_val)
            ieee754_int = struct.unpack('>I', ieee754_bytes)[0]
            const_value_str = f"assign {const_wire} = {bitwidth}'h{ieee754_int:0{bitwidth//4}x};\n"
          elif bitwidth == 64:
            ieee754_bytes = struct.pack('>d', float_val)
            ieee754_int = struct.unpack('>Q', ieee754_bytes)[0]
            const_value_str = f"assign {const_wire} = {bitwidth}'h{ieee754_int:0{bitwidth//4}x};\n"
          else:
            raise NotImplementedError(f"Unsupported float bitwidth: {bitwidth}")
        else:
          raise NotImplementedError(f"Unsupported constant value type: {type(op.value)}")
        
        generator.verilog_output += const_value_str

      if op.name == 'func.return':
        generator.generate_return_assignment(op.operands, func_op)

    return generator.dump_verilog(), generator.dump_tcl()


def run_hwgen(
    target: str,
    ctx: Context,
    module: builtin.ModuleOp,
    artifact_path: str,
    target_frequency: float,
) -> None:
    if target not in ("xilinx", "altera"):
        raise ValueError(f"Unknown hardware target: {target!r}")
    HardwareGenPass(
        artifact_path=artifact_path,
        target_frequency=target_frequency,
        platform=target,
    ).apply(ctx, module)

from debug import DebugMode, dbg_print

from dataclasses import dataclass
from typing import ClassVar, Set, Dict

from xdsl.context import Context
from xdsl.passes import ModulePass
from xdsl.dialects import arith, builtin, affine, func, scf
from xdsl.ir import Region, Block, Operation, SSAValue, BlockArgument, OpResult


def collect_inputs(op_list: list[Operation]) -> list[SSAValue]:
  """Collect the inputs used by a list of operations."""
  inputs: list[SSAValue] = []
  defined_values: Set[SSAValue] = set()

  for op in op_list:
    for result in op.results:
      defined_values.add(result)

  for op in op_list:
    for operand in op.operands:
      if operand not in defined_values and operand not in inputs:
        if isinstance(operand, BlockArgument):
          inputs.append(operand)
        elif operand.owner not in op_list:
          inputs.append(operand)

  return inputs


def collect_outputs(op_list: list[Operation], block: Block) -> list[SSAValue]:
  """Collect the outputs produced by a list of operations."""
  outputs: list[SSAValue] = []
  op_results = set()

  for op in op_list:
    for result in op.results:
      op_results.add(result)

  for result in op_results:
    for user in result.uses:
      if user.operation not in op_list or isinstance(user.operation, func.ReturnOp) or isinstance(user.operation, affine.YieldOp):
        outputs.append(result)
        break

  return outputs

def clone_operation(op: Operation, value_map: Dict[SSAValue, SSAValue]) -> Operation:
  """Clone an operation with a value map."""
  return op.clone(value_mapper=value_map)

def extract_impl(op_list: list[Operation], block: Block, new_module: builtin.ModuleOp, min_op_count: int = 0):
  """Extract a list of operations into a standalone function."""
  OMIT_OP = [affine.YieldOp, func.ReturnOp, scf.YieldOp]

  useful_op_count = 0
  for op in op_list:
    if not isinstance(op, arith.ConstantOp) and not isinstance(op, arith.ExtUIOp) and not isinstance(op, arith.ExtFOp) and not isinstance(op, arith.ExtSIOp) and not isinstance(op, func.ReturnOp):
      useful_op_count += 1

  if useful_op_count > min_op_count:
    func_name = f"comp_{len(new_module.ops)}"
    dbg_print(DebugMode.COMMON, "extract ", len(op_list), " ops into function ", func_name)

    input_values = collect_inputs(op_list)
    output_values = collect_outputs(op_list, block)

    input_types = [val.type for val in input_values]
    output_types = [val.type for val in output_values]
    
    new_block = Block(arg_types=input_types)

    value_map: Dict[SSAValue, SSAValue] = {}
    for i, old_val in enumerate(input_values):
      value_map[old_val] = new_block.args[i]

    for op in op_list:
      omit = False
      for omit_op in OMIT_OP:
        if isinstance(op, omit_op):
          omit = True
          break
      if omit:
        continue
      cloned = clone_operation(op, value_map)
      new_block.add_op(cloned)
    
    return_values = [value_map.get(val, val) for val in output_values]
    return_op = func.ReturnOp(*return_values)
    new_block.add_op(return_op)
    func_type = builtin.FunctionType(builtin.ArrayAttr(input_types), builtin.ArrayAttr(output_types))
    new_func = func.FuncOp(func_name,  func_type, Region([new_block]))

    new_module.body.block.add_op(new_func)
  op_list.clear()


def extract_block(block: Block, new_module: builtin.ModuleOp, min_op_count: int = 3):
  """Extract a block into a standalone function."""

  if len(block.ops) < min_op_count:
    return

  op_list: list[Operation] = []

  BLACKLIST = [
    affine.ForOp,
    affine.IfOp,
    scf.IfOp,
  ]

  for op in block.ops:
    need_cut = False
    for black in BLACKLIST:
      if isinstance(op, black):
        need_cut = True
        break

    if need_cut:
      dbg_print(DebugMode.COMMON, "cut at op ", op.name)
      extract_impl(op_list, block, new_module, min_op_count)
      continue
    else:
      op_list.append(op)
  if len(op_list) > 0:
    extract_impl(op_list, block, new_module, min_op_count)
    


@dataclass(frozen=True)
class ExtractPass(ModulePass):
  """Extract basic blocks as standalone functions."""

  name: ClassVar[str] = "extract"

  def apply(self, ctx: Context, op: builtin.ModuleOp) -> None:
    """Apply the extraction pass to the module."""
    dbg_print(DebugMode.COMMON, "ExtractPass: Applying pass...")

    new_module = builtin.ModuleOp(ops=Region([Block()]))

    for block in op.walk_blocks():
      extract_block(block, new_module)


    
    op.detach_region(0)
    op.add_region(new_module.detach_region(0))



from debug import DebugMode, dbg_print

from typing import ClassVar
from xdsl.context import Context
from xdsl.passes import ModulePass
from xdsl.dialects import arith, builtin, llvm, memref, func, affine
from xdsl.ir import BlockArgument, Operation, SSAValue
from passes.dce import dce

def eliminate_memref(f: func.FuncOp) -> None:
  """Eliminate memref operations from a function."""

  dbg_print(DebugMode.COMMON, "EliminateMemrefPass: eliminating memref from function ", f.sym_name)

  return_op = f.get_return_op()
  assert isinstance(return_op, func.ReturnOp)
  return_values = set(return_op.arguments)

  LOAD_OP = [affine.LoadOp, memref.LoadOp, arith.IndexCastOp]
  STORE_OP = [affine.StoreOp, memref.StoreOp]
  ALLOCA_OP = [memref.AllocaOp]

  def is_load_op(op: Operation) -> bool:
    for op_type in LOAD_OP:
      if isinstance(op, op_type):
        return True
    return False

  def is_store_op(op: Operation) -> bool:
    for op_type in STORE_OP:
      if isinstance(op, op_type):
        return True
    return False

  for op in f.body.block.ops:
    if is_load_op(op):
      new_arg = f.body.block.insert_arg(op.results[0].type, 0)
      op.results[0].replace_by(new_arg)
      if op.results[0] in return_values:
        return_values.remove(op.results[0])
      op.detach()
      op.erase()
    elif is_store_op(op):
      value = op.value
      if not value in return_values:
        return_values.add(value)
      op.detach()
      op.erase()

  inputs = f.body.block.args
  def allow_return(arg: SSAValue) -> bool:
    return not (isinstance(arg.type, builtin.MemRefType) or isinstance(arg.type, builtin.IndexType) or isinstance(arg.owner, llvm.UndefOp) or arg in inputs)
  if any(not allow_return(arg) for arg in return_values):
    return_values = {arg for arg in return_values if allow_return(arg)}

  old_return_op = f.get_return_op()
  assert old_return_op is not None
  f.body.block.insert_op_before(func.ReturnOp(*return_values), old_return_op)
  old_return_op.detach()
  old_return_op.erase()
  f.update_function_type()
  dbg_print(DebugMode.COMMON, "EliminateMemrefPass: function type: ", f.function_type)


def remove_unused_args(f: func.FuncOp) -> None:
  """Remove unused arguments from a function."""

  for arg in f.args:
    if not arg.uses:
      f.body.block.erase_arg(arg)

  f.update_function_type()


class EliminateMemrefPass(ModulePass):
  """Eliminate memref operations."""

  name: ClassVar[str] = "eliminate-memref"

  def apply(self, ctx: Context, op: builtin.ModuleOp) -> None:
    """Apply the pass to the module."""
    
    dbg_print(DebugMode.COMMON, "EliminateMemrefPass: applying...")

    for f in op.ops:
      eliminate_memref(f)

    for f in op.ops:
      remove_unused_args(f)

    dce(op)

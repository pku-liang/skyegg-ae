from debug import DebugMode, dbg_print

from typing import ClassVar, List, Dict
from xdsl.context import Context
from xdsl.passes import ModulePass
from xdsl.dialects import builtin, arith, func
from xdsl.ir import Attribute, Operation, SSAValue, OpResult, Block
from passes.dce import dce
from passes.eliminate_mem import remove_unused_args


def is_ext_op(op: Operation) -> bool:
    """Check if operation is an extension operation."""
    return isinstance(op, (arith.ExtSIOp, arith.ExtUIOp, arith.ExtFOp))


def is_trunc_op(op: Operation) -> bool:
    """Check if operation is a truncation operation."""
    return isinstance(op, (arith.TruncIOp, arith.TruncFOp))


def is_binary_arith_op(op: Operation) -> bool:
    """Check if operation is a supported binary arithmetic operation."""
    return isinstance(op, (
        arith.AddiOp, arith.SubiOp, arith.MuliOp,
        arith.DivSIOp, arith.DivUIOp, arith.RemSIOp, arith.RemUIOp,
        arith.AndIOp, arith.OrIOp, arith.XOrIOp,
        arith.ShLIOp, arith.ShRSIOp, arith.ShRUIOp,
        arith.AddfOp, arith.SubfOp, arith.MulfOp, arith.DivfOp
    ))


def create_binary_op(op_type: type[Operation], lhs: SSAValue, rhs: SSAValue, expected_type: Attribute) -> Operation:
    """Create a new binary operation of the given type."""
    if op_type == arith.AddiOp:
        return arith.AddiOp(lhs, rhs, result_type=expected_type)
    elif op_type == arith.SubiOp:
        return arith.SubiOp(lhs, rhs, result_type=expected_type)
    elif op_type == arith.MuliOp:
        return arith.MuliOp(lhs, rhs, result_type=expected_type)
    elif op_type == arith.DivSIOp:
        return arith.DivSIOp(lhs, rhs, result_type=expected_type)
    elif op_type == arith.DivUIOp:
        return arith.DivUIOp(lhs, rhs, result_type=expected_type)
    elif op_type == arith.RemSIOp:
        return arith.RemSIOp(lhs, rhs, result_type=expected_type)
    elif op_type == arith.RemUIOp:
        return arith.RemUIOp(lhs, rhs, result_type=expected_type)
    elif op_type == arith.AndIOp:
        return arith.AndIOp(lhs, rhs, result_type=expected_type)
    elif op_type == arith.OrIOp:
        return arith.OrIOp(lhs, rhs, result_type=expected_type)
    elif op_type == arith.XOrIOp:
        return arith.XOrIOp(lhs, rhs, result_type=expected_type)
    elif op_type == arith.ShLIOp:
        return arith.ShLIOp(lhs, rhs, result_type=expected_type)
    elif op_type == arith.ShRSIOp:
        return arith.ShRSIOp(lhs, rhs, result_type=expected_type)
    elif op_type == arith.ShRUIOp:
        return arith.ShRUIOp(lhs, rhs, result_type=expected_type)
    elif op_type == arith.AddfOp:
        return arith.AddfOp(lhs, rhs, result_type=expected_type)
    elif op_type == arith.SubfOp:
        return arith.SubfOp(lhs, rhs, result_type=expected_type)
    elif op_type == arith.MulfOp:
        return arith.MulfOp(lhs, rhs, result_type=expected_type)
    elif op_type == arith.DivfOp:
        return arith.DivfOp(lhs, rhs, result_type=expected_type)
    else:
        raise ValueError(f"Unsupported operation type: {op_type}")

def build_constant_of_type(old_op: arith.ConstantOp, expected_type: Attribute, parent_block: Block) -> arith.ConstantOp:
    """Build a constant operation of the given type."""
    value = old_op.value
    if isinstance(value, builtin.IntegerAttr):
        new_constant = arith.ConstantOp.from_int_and_width(value.value.data, expected_type)
    elif isinstance(value, builtin.FloatAttr):
        new_constant = arith.ConstantOp(value, expected_type)
    else:
        raise ValueError(f"Unsupported constant value type: {type(value)}")
    parent_block.insert_op_before(new_constant, old_op)
    dbg_print(DebugMode.COMMON, f"create new constant: {new_constant}, from {value} of type {expected_type}")
    return new_constant

def build_ext_op_of_type(old_op: Operation, operand: SSAValue, expected_type: Attribute, parent_block: Block) -> Operation:
    """Build an extension operation of the given type."""
    new_op = None
    if isinstance(old_op, arith.ExtSIOp):
        new_op = arith.ExtSIOp(operand, expected_type)
    elif isinstance(old_op, arith.ExtUIOp):
        new_op = arith.ExtUIOp(operand, expected_type)
    elif isinstance(old_op, arith.ExtFOp):
        new_op = arith.ExtFOp(operand, expected_type)
    else:
        raise ValueError(f"Unsupported extension operation type: {type(old_op)}")
    parent_block.insert_op_before(new_op, old_op)
    return new_op


def build_binary_op_of_type(old_op: Operation, new_operands: List[SSAValue], expected_type: Attribute, parent_block: Block) -> Operation:
    """Build a binary operation of the given type."""
    new_op = create_binary_op(type(old_op), new_operands[0], new_operands[1], expected_type)
    parent_block.insert_op_before(new_op, old_op)
    return new_op

def modify_block_argument_of_type(old_arg: SSAValue, expected_type: Attribute, parent_block: Block) -> SSAValue:
    """Modify a block argument of the given type."""
    if old_arg.type == expected_type:
        return old_arg
    else:
        new_arg = parent_block.insert_arg(expected_type, 0)
        old_arg.replace_by(new_arg)
        parent_block.erase_arg(old_arg)
    return new_arg


def eliminate_ext_trunc_recursively(old_res: SSAValue, expected_type: Attribute, parent_block: Block) -> SSAValue:
    """Eliminate extension-operation-truncation patterns recursively."""
    
    old_op = old_res.owner
    new_res = None

    if isinstance(old_op, Operation):
        
        if isinstance(old_op, arith.ConstantOp):
            new_constant = build_constant_of_type(old_op, expected_type, parent_block)
            new_res = new_constant.results[0]
        elif is_ext_op(old_op):
            operand = old_op.operands[0]
            if operand.type != expected_type:
                operand = build_ext_op_of_type(old_op, operand, expected_type, parent_block).results[0]
            new_res = operand
        elif is_binary_arith_op(old_op):
            new_operands = []
            for operand in old_op.operands:
                new_operands.append(eliminate_ext_trunc_recursively(operand, expected_type, parent_block))
            new_binary = build_binary_op_of_type(old_op, new_operands, expected_type, parent_block)
            new_res = new_binary.results[0]
        else:
            dbg_print(DebugMode.COMMON, f"EliminateExtTruncPass: unsupported operation {old_op}")
            assert old_res.type == expected_type
            new_res = old_res
    else:
        new_res = modify_block_argument_of_type(old_res, expected_type, parent_block)

    assert new_res is not None
    return new_res

def remove_ext_trunc_from_return(return_op: func.ReturnOp, block: Block) -> None:
    """Remove the extension-return pattern from the return operation."""
    to_remove = set()
    for operand in return_op.operands:
        owner = operand.owner
        if isinstance(owner, Block) or is_ext_op(owner):
            to_remove.add(operand)

    if len(to_remove) > 0:
        operands = [operand for operand in return_op.operands if operand not in to_remove]
        new_return = func.ReturnOp(*operands)
        block.insert_op_before(new_return, return_op)
        return_op.detach()
        return_op.erase()


def eliminate_ext_trunc_patterns(func_op: func.FuncOp) -> None:
    """Eliminate extension-operation-truncation patterns in a function."""
    
    for op in func_op.body.walk():
        if is_trunc_op(op):
            trunc_op = op
            dbg_print(DebugMode.COMMON, f"EliminateExtTruncPass: eliminating truncation operation {trunc_op}")

            parent_block = trunc_op.parent_block()
            assert parent_block is not None

            new_value = eliminate_ext_trunc_recursively(trunc_op.operands[0], trunc_op.result_types[0], parent_block)
            assert new_value.type == trunc_op.result_types[0], f"New value type {new_value.type} does not match expected type {trunc_op.result_types[0]}"
            trunc_op.results[0].replace_by(new_value)
        elif isinstance(op, arith.CmpiOp):
            cmpi_op = op
            operand0 = eliminate_ext_trunc_recursively(cmpi_op.operands[0], builtin.IntegerType(16), cmpi_op.parent_block())
            operand1 = eliminate_ext_trunc_recursively(cmpi_op.operands[1], builtin.IntegerType(16), cmpi_op.parent_block())
            new_cmpi = arith.CmpiOp(operand0, operand1, cmpi_op.predicate.value.data)
            cmpi_op.parent_block().insert_op_before(new_cmpi, cmpi_op)
            cmpi_op.results[0].replace_by(new_cmpi.results[0])
    
    return_op = func_op.get_return_op()
    assert return_op is not None
    remove_ext_trunc_from_return(return_op, func_op.body.block)

def deduplicate_operations(func_op: func.FuncOp) -> None:
    """Deduplicate operations in a function."""
    operation_map: Dict[str, Operation] = {}

    def hash_op(op: Operation) -> str:
        op_str = op.name
        for operand in op.operands:
            hash_value = hash(operand)
            op_str += f"_{hash_value}"
        for attr in op.attributes:
            op_str += f"_{attr}"
        return op_str

    for op in func_op.body.walk():
        key = hash_op(op)
        if key in operation_map:
            op.results[0].replace_by(operation_map[key].results[0])
            op.detach()
            op.erase()
        else:
            operation_map[key] = op

class EliminateExtTruncPass(ModulePass):
    """Eliminate unnecessary type extensions and truncations."""
    
    name: ClassVar[str] = "eliminate-ext-trunc"
    
    def apply(self, ctx: Context, op: builtin.ModuleOp) -> None:
        """Apply the pass to the module."""
        dbg_print(DebugMode.COMMON, "EliminateExtTruncPass: applying...")
        
        for func_op in op.body.walk():
            if isinstance(func_op, func.FuncOp):
                eliminate_ext_trunc_patterns(func_op)
        
        for func_op in op.body.walk():
            if isinstance(func_op, func.FuncOp):
                deduplicate_operations(func_op)
        dce(op)

        for func_op in op.body.walk():
            if isinstance(func_op, func.FuncOp):
                useful_op_count = 0
                for oper in func_op.body.walk():
                    if not isinstance(oper, arith.ConstantOp) and not isinstance(oper, func.ReturnOp):
                        useful_op_count += 1
                if useful_op_count < 3:
                    func_op.detach()
                    func_op.erase()
        
        for func_op in op.body.walk():
            if isinstance(func_op, func.FuncOp):
                remove_unused_args(func_op)
        dbg_print(DebugMode.COMMON, "EliminateExtTruncPass: done")

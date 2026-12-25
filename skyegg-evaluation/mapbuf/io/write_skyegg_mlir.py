"""Build a static solution as xDSL IR using the SkyEgg MLIR contract."""

from __future__ import annotations

from io import StringIO
from typing import TYPE_CHECKING

from xdsl.dialects.builtin import (
    BoolAttr,
    Float32Type,
    FloatAttr,
    IntegerAttr,
    ModuleOp,
    StringAttr,
)
from xdsl.dialects.func import FuncOp, ReturnOp
from xdsl.ir import Block, Region, SSAValue
from xdsl.printer import Printer

from mapbuf.dialects.skyegg import SkyEggImplOp
from mapbuf.io.read_mlir import FunctionDFG

if TYPE_CHECKING:
    from mapbuf.static_dfg.cuts import CutSet
    from mapbuf.static_dfg.optimizer import StaticSolution


def emit_function(
    graph: FunctionDFG, cutset: CutSet, solution: StaticSolution
) -> FuncOp:
    original_values = {name: value for value, name in graph.value_names.items()}
    input_types = [original_values[name].type for name in graph.arguments]
    block = Block(arg_types=input_types)
    values: dict[str, SSAValue] = dict(zip(graph.arguments, block.args, strict=True))

    for node in graph.nodes.values():
        if not node.is_constant:
            continue
        assert node.operation is not None
        constant = node.operation.clone()
        block.add_op(constant)
        values[node.name] = constant.results[0]

    for root in graph.operators:
        cut = solution.selected.get(root)
        if cut is None:
            continue
        missing = [leaf for leaf in cut.leaves if leaf not in values]
        if missing:
            raise ValueError(f"selected cover is not topological at {root}: {missing}")
        implementation = cutset.implementations[cut]
        attr = implementation.attr
        if attr.name != implementation.lib.attrs()[implementation.attr_id].name:
            raise AssertionError("SkyEgg attr_id/attr_name invariant violated")
        impl = SkyEggImplOp(
            [values[leaf] for leaf in cut.leaves],
            [original_values[root].type],
            lib_name=implementation.lib.name,
            attr_id=implementation.attr_id,
            attr_name=attr.name,
            cycle_start=solution.start[root],
        )
        block.add_op(impl)
        values[root] = impl.results[0]

    return_values = [values[name] for name in graph.returns]
    block.add_op(ReturnOp(*return_values))
    function = FuncOp(
        graph.func.sym_name.data,
        (input_types, [value.type for value in return_values]),
        Region(block),
    )
    function.attributes["skyegg.optimized"] = BoolAttr.from_bool(True)
    function.attributes["skyegg.latency"] = IntegerAttr(solution.makespan, 32)
    function.attributes["skyegg.schedule.runtime"] = FloatAttr(
        solution.runtime, Float32Type()
    )
    return function


def emit_module(functions: list[tuple[FunctionDFG, CutSet, StaticSolution]]) -> str:
    module = ModuleOp(emit_function(*function) for function in functions)
    module.verify()
    stream = StringIO()
    Printer(stream=stream).print_op(module)
    return stream.getvalue() + "\n"

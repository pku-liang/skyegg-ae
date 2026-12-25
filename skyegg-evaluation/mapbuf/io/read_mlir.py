"""xDSL frontend for the integer, single-block static DFG input contract."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

class _SimpleAGraph:
    def __init__(self, strict=False, directed=True):
        self._nodes = {}
        self._edges = []
    def add_node(self, n, **attrs):
        self._nodes[n] = attrs
    def add_edge(self, u, v, **attrs):
        self._edges.append((u, v, attrs))

from xdsl.context import Context
from xdsl.dialects import arith, builtin, func
from xdsl.dialects.builtin import IntegerType, ModuleOp
from xdsl.dialects.func import FuncOp, ReturnOp
from xdsl.ir import BlockArgument, Operation, SSAValue
from xdsl.parser import Parser

from mapbuf.dialects.skyegg import SkyEgg


WHITELIST = {
    "arith.addi", "arith.subi", "arith.muli", "arith.divsi",
    "arith.shrsi", "arith.shrui", "arith.cmpi", "arith.extui",
    "arith.constant", "func.return",
}


@dataclass(frozen=True, order=True)
class TypedEdge:
    src: str
    src_result_index: int
    dst: str
    dst_operand_index: int


@dataclass
class DFGNode:
    name: str
    kind: str
    opcode: str
    result_type: str
    operands: tuple[str, ...] = ()
    operand_edges: tuple[TypedEdge, ...] = ()
    constant_value: int | None = None
    operation: Operation | None = None

    @property
    def is_operator(self) -> bool:
        return self.kind == "operator"

    @property
    def is_constant(self) -> bool:
        return self.kind == "constant"


@dataclass
class FunctionDFG:
    func: FuncOp
    graph: _SimpleAGraph
    nodes: dict[str, DFGNode]
    arguments: tuple[str, ...]
    operators: tuple[str, ...]
    returns: tuple[str, ...]
    return_edges: tuple[TypedEdge, ...]
    value_names: dict[SSAValue, str]

    def consumers(self, node: str) -> tuple[TypedEdge, ...]:
        edges: list[TypedEdge] = []
        for candidate in self.nodes.values():
            edges.extend(edge for edge in candidate.operand_edges if edge.src == node)
        edges.extend(edge for edge in self.return_edges if edge.src == node)
        return tuple(edges)


def _context() -> Context:
    context = Context(allow_unregistered=True)
    context.load_dialect(builtin.Builtin)
    context.load_dialect(arith.Arith)
    context.load_dialect(func.Func)
    context.load_dialect(SkyEgg)
    return context


def parse_mlir_module(filename: str | Path) -> ModuleOp:
    path = Path(filename)
    module = Parser(_context(), path.read_text(), path.name).parse_module()
    if not isinstance(module, ModuleOp):
        raise TypeError(f"{path}: expected builtin.module")
    return module


def _integer_type(value: SSAValue, where: str) -> str:
    if not isinstance(value.type, IntegerType):
        raise ValueError(f"{where}: floating-point/non-integer type {value.type} is unsupported")
    return str(value.type)


def _constant_value(op: Operation) -> int:
    value: Any = op.attributes.get("value")
    if value is None and hasattr(op, "value"):
        value = getattr(op, "value")
    for attr in (value, getattr(value, "value", None)):
        if isinstance(attr, int):
            return attr
        if hasattr(attr, "data"):
            return int(attr.data)
    return int(str(value).split()[0])


def function_to_agraph(function: FuncOp) -> FunctionDFG:
    if function.is_declaration:
        raise ValueError(f"{function.sym_name}: declarations are unsupported")
    blocks = tuple(function.body.blocks)
    if len(blocks) != 1:
        raise ValueError(f"{function.sym_name}: expected one basic block, got {len(blocks)}")

    graph = _SimpleAGraph(strict=False, directed=True)
    nodes: dict[str, DFGNode] = {}
    value_names: dict[SSAValue, str] = {}
    arguments: list[str] = []
    operators: list[str] = []

    for index, argument in enumerate(blocks[0].args):
        name = f"arg{index}"
        ty = _integer_type(argument, str(function.sym_name))
        nodes[name] = DFGNode(name, "argument", "arg", ty)
        value_names[argument] = name
        arguments.append(name)
        graph.add_node(name, kind="argument", opcode="arg", bitwidth=ty)

    return_op: ReturnOp | None = None
    op_index = 0
    for op in blocks[0].ops:
        if isinstance(op, ReturnOp):
            if return_op is not None:
                raise ValueError(f"{function.sym_name}: multiple terminators")
            return_op = op
            continue
        if op.name not in WHITELIST:
            raise ValueError(f"{function.sym_name}: unsupported operation {op.name}")
        if len(op.results) != 1:
            raise ValueError(f"{function.sym_name}: {op.name} must have one result")
        name = f"op{op_index}"
        op_index += 1
        result_ty = _integer_type(op.results[0], f"{function.sym_name}/{op.name}")
        operand_names: list[str] = []
        operand_edges: list[TypedEdge] = []
        for operand_index, operand in enumerate(op.operands):
            _integer_type(operand, f"{function.sym_name}/{op.name}")
            if operand not in value_names:
                raise ValueError(f"{function.sym_name}: non-topological SSA operand")
            src = value_names[operand]
            result_index = operand.index if not isinstance(operand, BlockArgument) else 0
            edge = TypedEdge(src, result_index, name, operand_index)
            operand_names.append(src)
            operand_edges.append(edge)
            graph.add_edge(src, name, key=operand_index,
                           src_result_index=result_index,
                           dst_operand_index=operand_index)
        kind = "constant" if op.name == "arith.constant" else "operator"
        node = DFGNode(
            name, kind, op.name, result_ty, tuple(operand_names), tuple(operand_edges),
            _constant_value(op) if kind == "constant" else None, op,
        )
        nodes[name] = node
        value_names[op.results[0]] = name
        if kind == "operator":
            operators.append(name)
        graph.add_node(name, kind=kind, opcode=op.name, bitwidth=result_ty)

    if return_op is None:
        raise ValueError(f"{function.sym_name}: missing func.return")
    returns: list[str] = []
    return_edges: list[TypedEdge] = []
    for index, value in enumerate(return_op.arguments):
        if value not in value_names:
            raise ValueError(f"{function.sym_name}: unknown return value")
        src = value_names[value]
        returns.append(src)
        result_index = value.index if not isinstance(value, BlockArgument) else 0
        edge = TypedEdge(src, result_index, "return", index)
        return_edges.append(edge)
        graph.add_node("return", kind="output", opcode="func.return")
        graph.add_edge(src, "return", key=index, src_result_index=result_index,
                       dst_operand_index=index)

    return FunctionDFG(function, graph, nodes, tuple(arguments), tuple(operators),
                       tuple(returns), tuple(return_edges), value_names)


def module_functions(module: ModuleOp) -> tuple[FuncOp, ...]:
    return tuple(op for op in module.ops if isinstance(op, FuncOp))

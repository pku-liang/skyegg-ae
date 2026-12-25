"""Operator singleton and curated DSP48E2 fused-cut generation."""

from __future__ import annotations

from dataclasses import dataclass

from mapbuf.io.read_mlir import FunctionDFG, TypedEdge
from mapbuf.utils.cuts import Cut

from .library import Implementation, OperatorLibrary


@dataclass(frozen=True)
class CutEdges:
    boundary: tuple[TypedEdge, ...]
    internal: tuple[TypedEdge, ...]


@dataclass
class CutSet:
    signal_to_cuts: dict[str, list[Cut]]
    implementations: dict[Cut, Implementation]
    edges: dict[Cut, CutEdges]


def _worst_input_delays(delays: tuple[float, ...]) -> tuple[float, ...]:
    """Assign every input the implementation's worst relevant port delay."""
    worst = max(delays, default=0.0)
    return tuple(worst for _ in delays)


def _predicate(node) -> str | None:
    op = node.operation
    if op is None or op.name != "arith.cmpi":
        return None
    value = getattr(op, "predicate", op.attributes.get("predicate"))
    text = str(getattr(value, "value", value)).lower()
    mapping = {"2": "lt", "3": "le", "4": "gt", "5": "ge", "0": "eq", "1": "neq"}
    for key, mapped in mapping.items():
        if text == key or mapped in text:
            return mapped
    raise ValueError(f"unsupported arith.cmpi predicate {value}")


def _add(cutset: CutSet, cut: Cut, implementation: Implementation,
         boundary: tuple[TypedEdge, ...], internal: tuple[TypedEdge, ...] = ()) -> None:
    cutset.signal_to_cuts.setdefault(cut.root, []).append(cut)
    cutset.implementations[cut] = implementation
    cutset.edges[cut] = CutEdges(boundary, internal)


def _singleton(graph: FunctionDFG, root: str, library: OperatorLibrary,
               cutset: CutSet) -> None:
    node = graph.nodes[root]
    operand_types = tuple(graph.nodes[name].result_type for name in node.operands)
    implementations = (library.divider(operand_types) if node.opcode == "arith.divsi"
                       else library.lut(node.opcode, operand_types, node.result_type,
                                        _predicate(node)))
    dsp_impls: tuple[Implementation, ...] = ()
    if node.opcode == "arith.muli" and len(node.operands) == 2:
        dsp_impls = library.dsp("(a*b)", "DSP48_00AAB00110_A*B", (0, 1))
    for implementation in (*implementations, *dsp_impls):
        attr = implementation.attr
        if attr.minimum_cycle > library.target_clock:
            continue
        cut = Cut(root, node.operands, impl=implementation.impl,
                  function=implementation.function,
                  input_delays=_worst_input_delays(attr.incoming_delay),
                  output_delay=attr.outgoing_delay, latency=attr.latency)
        _add(cutset, cut, implementation, node.operand_edges)
    if not cutset.signal_to_cuts.get(root):
        raise ValueError(
            f"no implementation for {root} ({node.opcode}, {node.result_type}) "
            f"at target clock {library.target_clock} ns"
        )


def _fanout_closed(graph: FunctionDFG, internal: str, root: str) -> bool:
    return all(edge.dst == root for edge in graph.consumers(internal))


def _fused_multiply_add(graph: FunctionDFG, root: str, library: OperatorLibrary,
                        cutset: CutSet) -> None:
    node = graph.nodes[root]
    if node.opcode != "arith.addi" or len(node.operands) != 2:
        return
    for mul_operand in (0, 1):
        mul_name = node.operands[mul_operand]
        mul = graph.nodes[mul_name]
        if mul.opcode != "arith.muli" or not _fanout_closed(graph, mul_name, root):
            continue
        c_operand = 1 - mul_operand
        leaves = (*mul.operands, node.operands[c_operand])
        boundary = (*mul.operand_edges, *node.operand_edges[c_operand:c_operand + 1])
        internal = (*node.operand_edges[mul_operand:mul_operand + 1],)
        implementations = library.dsp(
            "((a*b)+c)", "DSP48_00AAB03110_A*B+C", (0, 1, 2)
        )
        for implementation in implementations:
            attr = implementation.attr
            if attr.minimum_cycle > library.target_clock:
                continue
            cut = Cut(root, leaves, impl=implementation.impl,
                      function=implementation.function,
                      input_delays=_worst_input_delays(attr.incoming_delay),
                      output_delay=attr.outgoing_delay, latency=attr.latency)
            _add(cutset, cut, implementation, boundary, internal)
        break


def _fused_preadder_multiply(graph: FunctionDFG, root: str,
                             library: OperatorLibrary, cutset: CutSet) -> None:
    mul = graph.nodes[root]
    if mul.opcode != "arith.muli":
        return
    for pre_operand in (0, 1):
        pre_name = mul.operands[pre_operand]
        pre = graph.nodes[pre_name]
        if pre.opcode not in ("arith.addi", "arith.subi"):
            continue
        if not _fanout_closed(graph, pre_name, root):
            continue
        other = 1 - pre_operand
        if pre.opcode == "arith.addi":
            leaves = (pre.operands[0], mul.operands[other], pre.operands[1])
            boundary = (pre.operand_edges[0], mul.operand_edges[other],
                        pre.operand_edges[1])
            function = "((a+d)*b)"
            lib_name = "DSP48_10ADB00110_B*(A+D)"
        else:
            leaves = (pre.operands[1], mul.operands[other], pre.operands[0])
            boundary = (pre.operand_edges[1], mul.operand_edges[other],
                        pre.operand_edges[0])
            function = "((d-a)*b)"
            lib_name = "DSP48_11ADB00110_B*(-A+D)"
        internal = (mul.operand_edges[pre_operand],)
        for implementation in library.dsp(function, lib_name, (0, 1, 3), True):
            attr = implementation.attr
            if attr.minimum_cycle <= library.target_clock:
                cut = Cut(root, leaves, impl=implementation.impl,
                          function=implementation.function,
                          input_delays=_worst_input_delays(attr.incoming_delay),
                          output_delay=attr.outgoing_delay, latency=attr.latency)
                _add(cutset, cut, implementation, boundary, internal)
        break


def _fused_preadder_mac(graph: FunctionDFG, root: str,
                        library: OperatorLibrary, cutset: CutSet) -> None:
    post = graph.nodes[root]
    if post.opcode != "arith.addi":
        return
    for mul_operand in (0, 1):
        mul_name = post.operands[mul_operand]
        mul = graph.nodes[mul_name]
        if mul.opcode != "arith.muli" or not _fanout_closed(graph, mul_name, root):
            continue
        for pre_operand in (0, 1):
            pre_name = mul.operands[pre_operand]
            pre = graph.nodes[pre_name]
            if pre.opcode not in ("arith.addi", "arith.subi"):
                continue
            if not _fanout_closed(graph, pre_name, mul_name):
                continue
            other = 1 - pre_operand
            c_operand = 1 - mul_operand
            if pre.opcode == "arith.addi":
                leaves = (pre.operands[0], mul.operands[other],
                          post.operands[c_operand], pre.operands[1])
                boundary = (pre.operand_edges[0], mul.operand_edges[other],
                            post.operand_edges[c_operand], pre.operand_edges[1])
                function = "(((a+d)*b)+c)"
                lib_name = "DSP48_10ADB03110_B*(A+D)+C"
            else:
                leaves = (pre.operands[1], mul.operands[other],
                          post.operands[c_operand], pre.operands[0])
                boundary = (pre.operand_edges[1], mul.operand_edges[other],
                            post.operand_edges[c_operand], pre.operand_edges[0])
                function = "(((d-a)*b)+c)"
                lib_name = "DSP48_11ADB03110_B*(-A+D)+C"
            internal = (mul.operand_edges[pre_operand],
                        post.operand_edges[mul_operand])
            for implementation in library.dsp(function, lib_name, (0, 1, 2, 3), True):
                attr = implementation.attr
                if attr.minimum_cycle <= library.target_clock:
                    cut = Cut(root, leaves, impl=implementation.impl,
                              function=implementation.function,
                              input_delays=_worst_input_delays(attr.incoming_delay),
                              output_delay=attr.outgoing_delay,
                              latency=attr.latency)
                    _add(cutset, cut, implementation, boundary, internal)
            return


def generate_cuts(graph: FunctionDFG, library: OperatorLibrary) -> CutSet:
    cutset = CutSet({}, {}, {})
    for root in graph.operators:
        _singleton(graph, root, library, cutset)
    for root in graph.operators:
        _fused_multiply_add(graph, root, library, cutset)
        _fused_preadder_multiply(graph, root, library, cutset)
        _fused_preadder_mac(graph, root, library, cutset)
    return cutset

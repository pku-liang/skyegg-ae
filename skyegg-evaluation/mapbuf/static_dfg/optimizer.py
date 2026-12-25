"""MILP for joint active-cover mapping and static scheduling."""

from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter

from mapbuf.io.read_mlir import FunctionDFG, TypedEdge
from mapbuf.utils.cuts import Cut

from .cuts import CutSet


@dataclass(frozen=True)
class TargetTiming:
    clock_period: float
    net: float = 0.22
    setup: float = 0.30
    clock_to_q: float = 0.30


@dataclass
class StaticSolution:
    selected: dict[str, Cut]
    active: dict[str, bool]
    finish: dict[str, int]
    start: dict[str, int]
    registered_edges: dict[TypedEdge, bool]
    boundary_gaps: dict[tuple[Cut, int], int]
    return_gaps: dict[TypedEdge, int]
    makespan: int
    runtime: float


def _finish_expr(graph: FunctionDFG, finish, leaf: str):
    return finish[leaf] if graph.nodes[leaf].is_operator else 0


def _arrival_expr(graph: FunctionDFG, arrival, leaf: str):
    return arrival[leaf] if graph.nodes[leaf].is_operator else 0.0


def optimize_static_dfg(
    graph: FunctionDFG,
    cutset: CutSet,
    target: TargetTiming,
    *,
    timeout: float | None = None,
    verbose: bool = False,
) -> StaticSolution:
    from .ortools_scip import GRB, gp
    if target.clock_period <= 0:
        raise ValueError("clock period must be positive")
    if target.clock_to_q + target.net + target.setup > target.clock_period:
        raise ValueError("target clock cannot support an external register stage")

    started = perf_counter()
    model = gp.Model(f"static_dfg_{graph.func.sym_name}")
    model.Params.OutputFlag = int(verbose)
    model.Params.Threads = 1
    model.Params.Seed = 0
    if timeout is not None:
        model.Params.TimeLimit = timeout
    operators = graph.operators
    max_latency = max(cut.latency for cuts in cutset.signal_to_cuts.values() for cut in cuts)
    horizon = max(1, len(operators) * (max_latency + 1))
    active = {node: model.addVar(vtype=GRB.BINARY, name=f"Active_{node}")
              for node in operators}
    finish = {node: model.addVar(vtype=GRB.INTEGER, lb=0, ub=horizon,
                                 name=f"F_{node}") for node in operators}
    start = {node: model.addVar(vtype=GRB.INTEGER, lb=0, ub=horizon,
                                name=f"S_{node}") for node in operators}
    arrival = {node: model.addVar(vtype=GRB.CONTINUOUS, lb=0,
                                  ub=target.clock_period, name=f"A_{node}")
               for node in operators}
    select = {cut: model.addVar(vtype=GRB.BINARY,
                                name=f"Y_{cut.root}_{index}")
              for root, cuts in cutset.signal_to_cuts.items()
              for index, cut in enumerate(cuts)}
    makespan = model.addVar(vtype=GRB.INTEGER, lb=0, ub=horizon, name="C_max")

    # A Boolean exists for every non-constant typed operator/return use edge.
    register_edges: set[TypedEdge] = set()
    for node in graph.nodes.values():
        if node.is_operator:
            register_edges.update(
                edge for edge in node.operand_edges
                if not graph.nodes[edge.src].is_constant
            )
    register_edges.update(
        edge for edge in graph.return_edges
        if not graph.nodes[edge.src].is_constant
    )
    buffer = {edge: model.addVar(vtype=GRB.BINARY,
                                 name=(f"B_{edge.src}_{edge.src_result_index}_"
                                       f"{edge.dst}_{edge.dst_operand_index}"))
              for edge in sorted(register_edges)}

    output_roots = {root for root in graph.returns if graph.nodes[root].is_operator}
    consumers: dict[str, list] = {node: [] for node in operators}
    boundary_candidates: dict[TypedEdge, list] = {edge: [] for edge in register_edges}

    for root in operators:
        cuts = cutset.signal_to_cuts[root]
        model.addConstr(gp.quicksum(select[cut] for cut in cuts) == active[root],
                        name=f"onehot_{root}")
        selected_latency = gp.quicksum(cut.latency * select[cut] for cut in cuts)
        model.addConstr(start[root] == finish[root] - selected_latency,
                        name=f"start_finish_{root}")
        model.addConstr(finish[root] <= horizon * active[root])
        model.addConstr(start[root] <= horizon * active[root])
        model.addConstr(arrival[root] <= target.clock_period * active[root])
        if root in output_roots:
            model.addConstr(active[root] == 1, name=f"output_active_{root}")

        for cut in cuts:
            y = select[cut]
            edges = cutset.edges[cut]
            for index, leaf in enumerate(cut.leaves):
                if graph.nodes[leaf].is_operator:
                    model.addConstr(active[leaf] >= y)
                    consumers[leaf].append(y)
                if not graph.nodes[leaf].is_constant:
                    model.addConstr(
                        start[root] >= _finish_expr(graph, finish, leaf)
                        - horizon * (1 - y),
                        name=f"dependency_{root}_{id(cut)}_{index}",
                    )
                    edge = edges.boundary[index]
                    boundary_candidates[edge].append(y)
                    gap = start[root] - _finish_expr(graph, finish, leaf)
                    model.addConstr(
                        gap >= buffer[edge] - (horizon + 1) * (1 - y)
                    )
                    model.addConstr(
                        gap <= horizon * buffer[edge] + horizon * (1 - y)
                    )
            for edge in edges.internal:
                if edge in buffer:
                    model.addConstr(y + buffer[edge] <= 1,
                                    name=f"cut_buffer_conflict_{root}_{id(cut)}")

    for node in operators:
        rhs = (1 if node in output_roots else 0) + gp.quicksum(consumers[node])
        model.addConstr(active[node] <= rhs, name=f"actual_cover_{node}")

    for edge, terms in boundary_candidates.items():
        if edge.dst == "return":
            continue
        boundary_active = gp.quicksum(terms)
        model.addConstr(boundary_active <= 1, name=f"boundary_unique_{id(edge)}")
        model.addConstr(buffer[edge] <= boundary_active,
                        name=f"boundary_active_{id(edge)}")

    # Timing propagation is gated by both selection and per-use-edge register.
    cp = target.clock_period
    for root in operators:
        for cut in cutset.signal_to_cuts[root]:
            y = select[cut]
            for index, leaf in enumerate(cut.leaves):
                delay_in = cut.input_delays[index]
                leaf_arrival = _arrival_expr(graph, arrival, leaf)
                constant = graph.nodes[leaf].is_constant
                external = not graph.nodes[leaf].is_operator
                launch_arrival = (
                    target.clock_to_q if external else leaf_arrival
                )
                timing_m = 2 * cp + target.net + target.setup + target.clock_to_q + delay_in + cut.output_delay
                if constant:
                    if cut.latency == 0:
                        model.addConstr(
                            arrival[root] >= launch_arrival + target.net
                            + delay_in + cut.output_delay
                            - timing_m * (1 - y)
                        )
                    else:
                        model.addConstr(
                            launch_arrival + target.net + delay_in + target.setup
                            <= cp + timing_m * (1 - y)
                        )
                        model.addConstr(arrival[root] >= cut.output_delay - timing_m * (1 - y))
                    continue
                edge = cutset.edges[cut].boundary[index]
                b = buffer[edge]
                # Selected boundary without an external register.
                if cut.latency == 0:
                    model.addConstr(
                        arrival[root] >= launch_arrival + target.net + delay_in
                        + cut.output_delay - timing_m * (1 - y + b)
                    )
                else:
                    if external:
                        model.addConstr(
                            launch_arrival + target.net + delay_in + target.setup
                            <= cp + timing_m * (1 - y + b)
                        )
                    else:
                        model.addConstr(y <= b)
                    model.addConstr(arrival[root] >= cut.output_delay - timing_m * (1 - y))
                # Selected boundary with one or more external registers.
                model.addConstr(
                    launch_arrival + target.net + target.setup
                    <= cp + timing_m * (2 - y - b)
                )
                if cut.latency == 0:
                    model.addConstr(
                        arrival[root] >= target.clock_to_q + target.net + delay_in
                        + cut.output_delay - timing_m * (2 - y - b)
                    )
                else:
                    model.addConstr(
                        target.clock_to_q + target.net + delay_in + target.setup
                        <= cp + timing_m * (2 - y - b)
                    )

    # Output-use edges align all non-constant results to one makespan.
    for edge in graph.return_edges:
        source = graph.nodes[edge.src]
        if source.is_constant:
            continue
        source_finish = _finish_expr(graph, finish, edge.src)
        source_arrival = _arrival_expr(graph, arrival, edge.src)
        gap = makespan - source_finish
        b = buffer[edge]
        model.addConstr(makespan >= source_finish)
        model.addConstr(gap >= b)
        model.addConstr(gap <= horizon * b)
        timing_m = 2 * cp + target.net + target.setup + target.clock_to_q
        model.addConstr(source_arrival + target.net + target.setup
                        <= cp + timing_m * b)
        model.addConstr(source_arrival + target.net + target.setup
                        <= cp + timing_m * (1 - b))
        model.addConstr(target.clock_to_q + target.net
                        <= cp + timing_m * (1 - b))

    model.setObjective(makespan, GRB.MINIMIZE)
    model.optimize()
    if model.Status not in (GRB.OPTIMAL, GRB.TIME_LIMIT) or model.SolCount == 0:
        if model.Status == GRB.INFEASIBLE:
            model.computeIIS()
        raise RuntimeError(f"static DFG MILP failed for {graph.func.sym_name}: status {model.Status}")

    selected = {root: next(cut for cut in cutset.signal_to_cuts[root]
                           if model.value(select[cut]) > 0.5)
                for root in operators if model.value(active[root]) > 0.5}
    boundary_gaps: dict[tuple[Cut, int], int] = {}
    for cut in selected.values():
        for index, leaf in enumerate(cut.leaves):
            if not graph.nodes[leaf].is_constant:
                boundary_gaps[(cut, index)] = round(
                    model.value(start[cut.root]) - float(model.value(_finish_expr(graph, finish, leaf))
                                              if graph.nodes[leaf].is_operator else 0)
                )
    return_gaps = {
        edge: round(model.value(makespan) - (model.value(finish[edge.src])
                    if graph.nodes[edge.src].is_operator else 0))
        for edge in graph.return_edges if not graph.nodes[edge.src].is_constant
    }
    return StaticSolution(
        selected,
        {node: model.value(variable) > 0.5 for node, variable in active.items()},
        {node: round(model.value(variable)) for node, variable in finish.items()},
        {node: round(model.value(variable)) for node, variable in start.items()},
        {edge: model.value(variable) > 0.5 for edge, variable in buffer.items()},
        boundary_gaps,
        return_gaps,
        round(model.value(makespan)),
        perf_counter() - started,
    )

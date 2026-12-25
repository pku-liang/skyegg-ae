import os
from collections import deque
import copy
from enum import Enum
from graphlib import TopologicalSorter
import math
from typing import Dict, List, Optional, Set, Tuple, Any
from dataclasses import dataclass
from ortools.linear_solver import pywraplp
from ortools.sat.python import cp_model

from debug import DebugMode, dbg_print
from data_structures import ImplEGraph
from ir import Impl, Literal, Program, Expr
from library import FAKE_LIB_ATTR, Lib, LibManager, SchedAttr

def _env_enabled(name: str, default: bool = True) -> bool:
    """Read a conventional boolean environment switch."""
    fallback = "1" if default else "0"
    return os.environ.get(name, fallback).lower() not in {
        "0",
        "false",
        "off",
        "no",
    }


class SchedulerType(Enum):
    ILPSAT = "ILPSAT"
    CPSATFAST = "CPSATFAST"
    ASAP = "ASAP"

@dataclass
class ScheduleConfig:
    """Configuration for the scheduler."""
    scheduler: SchedulerType
    clock_period: float
    top_k: Optional[int] = 3
    prefer_dsp: bool = False
    

@dataclass
class ScheduleResult:
    """Result of scheduling for a single implementation node."""
    node_name: str
    impl_name: str
    start_time: int
    finish_time: int
    selected: bool
    impl_idx: int
    eclass: str


@dataclass
class SelSchedule:
    """Selection and scheduling result."""
    results: List[ScheduleResult]
    makespan: int
    program: Optional[Any] = None

    def display(self):
        """Display the scheduling results."""
        print(f"=== Scheduling Results (Makespan: {self.makespan}) ===")
        print("Selected implementations:")
        for result in self.results:
            if result.selected:
                print(f"  {result.eclass} :: {result.node_name}: {result.impl_name} {result.impl_idx}-th [{result.start_time}-{result.finish_time}]")
        if self.program:
            print("Selected program:")
            print(self.program)
        print()


type NodeId = Tuple[str, int]

class Scheduler:
    libm: LibManager
    
    def _attrs(self, impl_name: str) -> List[SchedAttr]:
        """Get the latencies of an implementation."""
        return self.libm.get_lib(impl_name).attrs()
    def _latest_cycle(self, impl_name: str, default: int) -> int:
        """Get the latest cycle of an implementation."""
        match impl_name:
            case "arg" | "lit":
                return 0
            case _:
                return default

    def _chaining_dependencies(self, clock_period: float, impl_egraph: ImplEGraph) -> List[Tuple[NodeId, NodeId, float]]:
        """Add chaining constraints that allow operations to execute in the same cycle if propagation delays permit."""


        graph = {}
        idx_graph = {}
        for node_name, node_info in impl_egraph.enodes.items():
            children = set()
            for child_idx, child_eclass in enumerate(node_info["children"]):
                for child_node_name in impl_egraph.eclasses[child_eclass]["enodes"]:
                    children.add(child_node_name)
                    idx_graph[(node_name, child_node_name)] = child_idx
            graph[node_name] = children
        
        
        topo_sorter = TopologicalSorter(graph)

        chains = {}
        max_delays: Dict[NodeId, Dict[NodeId, float]] = {}
        dependencies = []

        net_delay = 0.0 if self.libm.platform == "altera" else 0.22
        reg_boundary = 0.21 if self.libm.platform == "altera" else 0.3


        for op in topo_sorter.static_order():
            op_impl = impl_egraph.enodes[op]["impl"]
            for (attr_idx, attr) in enumerate(self._attrs(op_impl)):
                if attr.latency > 0:
                    chains[(op, attr_idx)] = {(op, attr_idx): 0.}
                    max_delays[(op, attr_idx)] = {(op, attr_idx): 0.}
                else:
                    chains[(op, attr_idx)] = {(op, attr_idx): max(attr.incoming_delay) + reg_boundary}
                    max_delays[(op, attr_idx)] = {(op, attr_idx): max(attr.incoming_delay) + reg_boundary}
                for pred in graph[op]:
                    pred_idx = idx_graph[(op, pred)]
                    pred_impl = impl_egraph.enodes[pred]["impl"]
                    for (pred_attr_idx, pred_attr) in enumerate(self._attrs(pred_impl)):
                        if pred_attr.latency > 0:
                            if pred_idx >= len(attr.incoming_delay):
                                raise ValueError(f"pred_idx {pred_idx} is out of range for attribute {attr.name} of implementation {op_impl}")
                            chains[(op, attr_idx)][(pred, pred_attr_idx)] = pred_attr.outgoing_delay + attr.incoming_delay[pred_idx] + net_delay
                            max_delays[(op, attr_idx)][(pred, pred_attr_idx)] = attr.incoming_delay[pred_idx] + pred_attr.outgoing_delay + net_delay
                            dbg_print(DebugMode.CHAINING, 
                                f"{op} {attr_idx}-th (sequential) <- {pred} {pred_attr_idx}-th = {attr.incoming_delay[pred_idx] + pred_attr.outgoing_delay} "
                                f"(delay={attr.incoming_delay[pred_idx] + pred_attr.outgoing_delay})"
                            )
                        else:
                            for origin, delay in chains[(pred, pred_attr_idx)].items():
                                if not origin in chains[(op, attr_idx)]:
                                    chains[(op, attr_idx)][origin] = 0.0
                                if not origin in max_delays[(op, attr_idx)]:
                                    max_delays[(op, attr_idx)][origin] = 0.0
                                
                                if pred_idx >= len(attr.incoming_delay):
                                    raise ValueError(f"pred_idx {pred_idx} is out of range for attribute {attr.name} of implementation {op_impl}")
                                chains[(op, attr_idx)][origin] = max(delay + pred_attr.outgoing_delay + attr.incoming_delay[pred_idx] + net_delay, chains[(op, attr_idx)][origin])
                                max_delays[(op, attr_idx)][origin] = max(max_delays[(op, attr_idx)][origin], chains[(op, attr_idx)][origin])
                                dbg_print(DebugMode.CHAINING, 
                                    f"{op} {attr_idx}-th (combinational) <- {origin[0]} {origin[1]}-th = {chains[(op, attr_idx)][origin]} "
                                    f"(delay={max_delays[(op, attr_idx)][origin]})"
                                )
                for origin, delay in max_delays[(op, attr_idx)].items():
                    if origin[0] != op:
                        true_delay = delay + reg_boundary
                        if true_delay >= clock_period:
                            dependencies.append((origin, (op, attr_idx), true_delay))

        return dependencies


    def _topk_chaining_dependencies(
        self,
        clock_period: float,
        impl_egraph: ImplEGraph,
        top_k: int,
    ) -> List[Tuple[NodeId, NodeId, float, Tuple[NodeId, ...]]]:
        if top_k <= 0:
            raise ValueError(f"top_k must be > 0, got {top_k}")
        graph: Dict[str, Set[str]] = {}
        pred_ports: Dict[str, List[Tuple[str, int]]] = {}
        for node_name, node_info in impl_egraph.enodes.items():
            children: Set[str] = set()
            ports: List[Tuple[str, int]] = []
            for child_idx, child_eclass in enumerate(node_info["children"]):
                for child_node_name in impl_egraph.eclasses[child_eclass]["enodes"]:
                    children.add(child_node_name)
                    ports.append((child_node_name, child_idx))
            graph[node_name] = children
            pred_ports[node_name] = ports

        topo_sorter = TopologicalSorter(graph)
        net_delay = 0.0 if self.libm.platform == "altera" else 0.22
        reg_boundary = 0.21 if self.libm.platform == "altera" else 0.3

        chains: Dict[NodeId, Dict[NodeId, List[Tuple[float, Tuple[NodeId, ...]]]]] = {}
        dependencies: List[Tuple[NodeId, NodeId, float, Tuple[NodeId, ...]]] = []

        for op in topo_sorter.static_order():
            op_impl = impl_egraph.enodes[op]["impl"]
            for attr_idx, attr in enumerate(self._attrs(op_impl)):
                target: NodeId = (op, attr_idx)
                candidates: Dict[NodeId, Dict[frozenset, Tuple[float, Tuple[NodeId, ...]]]] = {}
                if attr.latency > 0:
                    candidates[target] = {frozenset((target,)): (0.0, (target,))}
                else:
                    init_d = max(attr.incoming_delay) + reg_boundary
                    candidates[target] = {frozenset((target,)): (init_d, (target,))}

                for pred, pred_idx in pred_ports[op]:
                    pred_impl = impl_egraph.enodes[pred]["impl"]
                    for pred_attr_idx, pred_attr in enumerate(self._attrs(pred_impl)):
                        pred_id: NodeId = (pred, pred_attr_idx)
                        if pred_idx >= len(attr.incoming_delay):
                            raise ValueError(
                                f"pred_idx {pred_idx} is out of range for attribute {attr.name} of implementation {op_impl}"
                            )
                        if pred_attr.latency > 0:
                            d_new = pred_attr.outgoing_delay + attr.incoming_delay[pred_idx] + net_delay
                            path_new = (pred_id, target)
                            pset = frozenset(path_new)
                            bucket = candidates.setdefault(pred_id, {})
                            prev = bucket.get(pset)
                            if prev is None or d_new > prev[0]:
                                bucket[pset] = (d_new, path_new)
                        else:
                            for origin, entries in chains[pred_id].items():
                                bucket = candidates.setdefault(origin, {})
                                for d_prev, path_prev in entries:
                                    d_new = d_prev + pred_attr.outgoing_delay + attr.incoming_delay[pred_idx] + net_delay
                                    path_new = path_prev + (target,)
                                    pset = frozenset(path_new)
                                    prev = bucket.get(pset)
                                    if prev is None or d_new > prev[0]:
                                        bucket[pset] = (d_new, path_new)

                target_chains: Dict[NodeId, List[Tuple[float, Tuple[NodeId, ...]]]] = {}
                for origin, bucket in candidates.items():
                    kept = sorted(bucket.values(), key=lambda x: x[0], reverse=True)[:top_k]
                    target_chains[origin] = kept
                    if origin[0] != op:
                        for d, path_nodes in kept:
                            true_delay = d + reg_boundary
                            if true_delay >= clock_period:
                                dependencies.append((origin, target, true_delay, path_nodes))

                chains[target] = target_chains

        return dependencies

    def _reduce_topk_dependencies(self, dependencies, clock_period, *, max_relaxed_cycles=None):
        cycles = {path: int(self._cut_chain(delay, clock_period))
                  for _, _, delay, path in dependencies}
        for origin, target, delay, path in dependencies:
            bound = cycles[path]
            if max_relaxed_cycles is not None and bound > max_relaxed_cycles:
                yield origin, target, bound, path
                continue
            if bound <= 0:
                continue
            for i in range(1, len(path) - 1):
                if cycles.get(path[:i + 1], 0) + cycles.get(path[i:], 0) >= bound:
                    break
            else:
                yield origin, target, bound, path

    def _cut_chain(self, delay: float, clock_period: float) -> float:
        """Cut the chain to the nearest multiple of the clock period."""
        reg_boundary = 0.21 if self.libm.platform == "altera" else 0.3
        if clock_period - reg_boundary*2 <= 0:
            raise ValueError(f"Clock period {clock_period} is too small to cut the chain")
        if delay - clock_period <= 0:
            return 0
        else:
            return math.ceil((delay - clock_period) / (clock_period - reg_boundary*2))
    
    def run(self) -> SelSchedule:
        raise NotImplementedError("Scheduler run method not implemented")

def flatten(lst: List[List[Any]]) -> List[Any]:
    return [item for sublist in lst for item in sublist]

def recover_program(impl_egraph: ImplEGraph, results: List[ScheduleResult]) -> Program:
    program = Program()

    eclass_to_impl: Dict[str, Tuple[str, str, int]] = {}
    for result in results:
        if result.selected:
            eclass_to_impl[result.eclass] = (result.node_name, result.impl_name, result.impl_idx)
    id_to_expr: Dict[int, Expr] = {}
    
    eclass_to_expr: Dict[str, Expr] = {}

    def build_expr_for_eclass(eclass_name: str) -> Expr:
        """Recursively build the expression for the eclass."""
        if eclass_name in eclass_to_expr:
            return eclass_to_expr[eclass_name].as_symbol()
        if eclass_name not in eclass_to_impl:
            raise ValueError(f"Eclass {eclass_name} not found in results")
        
        impl_node_name, impl_name, impl_idx = eclass_to_impl[eclass_name]
        impl_node = impl_egraph.enodes[impl_node_name]

        expr: Expr
        if impl_name == "arg":
            expr = program.arg_raw()
        elif impl_name == "lit":
            expr = program.register(Literal())
        else:
            child_exprs = []
            for child_eclass in impl_node["children"]:
                child_exprs.append(build_expr_for_eclass(child_eclass))
            expr = program.register(Impl(impl_name, child_exprs))
        
        if expr.id is not None:
            id_to_expr[expr.id] = expr
        eclass_to_expr[eclass_name] = expr
        return expr
    
    for root_eclass in impl_egraph.root_eclasses:
        build_expr_for_eclass(root_eclass)
    
    return program

class ILPScheduler(Scheduler):
    """Implementation scheduler using Google OR-Tools ILP solver."""

    def __init__(self, impl_egraph: ImplEGraph, schedule_config: ScheduleConfig, libm: LibManager):
        self.impl_egraph = impl_egraph
        self.schedule_config = schedule_config
        self.libm = libm
        
        self.solver = pywraplp.Solver.CreateSolver('SCIP')
        if not self.solver:
            raise ValueError("No ILP solver found")
        
        self.eclass_finish: Dict[str, pywraplp.Variable] = {}
        self.eclass_selected: Dict[str, pywraplp.Variable] = {}
        
        self.impl_start: Dict[str, List[pywraplp.Variable]] = {}
        self.impl_finish: Dict[str, List[pywraplp.Variable]] = {}
        self.impl_selected: Dict[str, List[pywraplp.Variable]] = {}
        
        self.longest_latency: Optional[pywraplp.Variable] = None
        
        self._tight_bigm = _env_enabled("SKYEGG_SCIP_TIGHT_BIGM", default=False)
        self.max_time = self._calculate_max_time()
        self.big_m = (self.max_time + 10) if self._tight_bigm else (self.max_time * 10)

    def _calculate_max_time(self) -> int:
        """Calculate a reasonable upper bound for the schedule makespan."""
        if getattr(self, "_tight_bigm", False):
            eclass_min: Dict[str, int] = {}
            for node_info in self.impl_egraph.enodes.values():
                ec = node_info["eclass"]
                lat = min(attr.latency for attr in self._attrs(node_info["impl"]))
                if ec not in eclass_min or lat < eclass_min[ec]:
                    eclass_min[ec] = lat
            max_time = max(50, sum(eclass_min.values()))
            dbg_print(DebugMode.SCHEDULER, f"Calculated tight max_time: {max_time}")
            return max_time

        total_latency = 0
        for node_info in self.impl_egraph.enodes.values():
            latency = max([attr.latency for attr in self._attrs(node_info["impl"])])
            total_latency += latency
        
        max_time = max(100, total_latency * 2)
        dbg_print(DebugMode.SCHEDULER, f"Calculated max_time: {max_time} (total latency sum: {total_latency})")
        return max_time

    def _create_variables(self):
        """Create all the necessary variables for the scheduling problem."""
        for eclass_name in self.impl_egraph.eclasses:
            self.eclass_finish[eclass_name] = self.solver.IntVar(
                0, self.max_time, f"f_cls_{eclass_name}")
            self.eclass_selected[eclass_name] = self.solver.BoolVar(f"y_cls_{eclass_name}")
            
        for node_name, node_info in self.impl_egraph.enodes.items():
            latest = self._latest_cycle(node_info['impl'], self.max_time)
            self.impl_start[node_name] = []
            self.impl_finish[node_name] = []
            self.impl_selected[node_name] = []
            for attr in self._attrs(node_info["impl"]):
                self.impl_start[node_name].append(self.solver.IntVar(
                    0, latest, f"s_impl_{node_name}_{attr.name}"))
                self.impl_finish[node_name].append(self.solver.IntVar(
                    0, latest, f"f_impl_{node_name}_{attr.name}"))
                self.impl_selected[node_name].append(self.solver.BoolVar(f"y_impl_{node_name}_{attr.name}"))
                
        self.longest_latency = self.solver.IntVar(0, self.max_time, "longest_latency")

    def _set_objective(self):
        """Set the optimization objective: minimize makespan."""
        if self.impl_egraph.root_eclasses:
            for root_eclass in self.impl_egraph.root_eclasses:
                self.solver.Add(self.longest_latency >= self.eclass_finish[root_eclass])
                dbg_print(DebugMode.SCHEDULER, f"ILP: longest_latency >= f_cls_{root_eclass}")
                
                self.solver.Add(self.eclass_selected[root_eclass] == 1)
                dbg_print(DebugMode.SCHEDULER, f"ILP: y_cls_{root_eclass} = 1 (root eclass must be selected)")
                
            dbg_print(DebugMode.SCHEDULER, f"root eclasses: {[root_eclass for root_eclass in self.impl_egraph.root_eclasses]}, must be selected")
            
            obj_expr = self.longest_latency + 0.0001 * sum(flatten(self.impl_selected.values()))
            if self.schedule_config.prefer_dsp:
                lut_mul_terms = [
                    v
                    for n, vs in self.impl_selected.items()
                    if self.impl_egraph.enodes[n]["impl"].startswith("LUT_mul")
                    for v in vs
                ]
                obj_expr = obj_expr + 1e-6 * sum(lut_mul_terms)
            self.solver.Minimize(obj_expr)
            dbg_print(DebugMode.SCHEDULER, f"ILP Objective: minimize longest_latency + 0.0001 * sum(y_impl)")
        else:
            dbg_print("Warning: No root eclasses found for optimization")

    def _add_scheduling_constraints(self):
        """Add the scheduling constraints."""
        
        for eclass_name, eclass_info in self.impl_egraph.eclasses.items():
            if eclass_info["enodes"]:
                impl_sum = sum(flatten([self.impl_selected[node_name] for node_name in eclass_info["enodes"]]))
                self.solver.Add(impl_sum >= self.eclass_selected[eclass_name])
                dbg_print(DebugMode.SCHEDULER, f"ILP: sum(y_impl for impl in {eclass_info['enodes']}) >= y_cls_{eclass_name}")
                
                for node_name in eclass_info["enodes"]:
                    for finish, selected in zip(self.impl_finish[node_name], self.impl_selected[node_name]):
                        self.solver.Add(self.eclass_finish[eclass_name] <= finish) 

                        self.solver.Add(finish - self.eclass_finish[eclass_name] <= self.big_m * (1 - selected))
                        
                    dbg_print(DebugMode.SCHEDULER, f"ILP: f_cls_{eclass_name} <= f_impl_{node_name}")
                    dbg_print(DebugMode.SCHEDULER, f"ILP: f_impl_{node_name} - f_cls_{eclass_name} <= {self.big_m}*(1 - y_impl_{node_name})")  
                dbg_print(DebugMode.SCHEDULER, f"eclass {eclass_name} must select at least one implementation from {[node_name for node_name in eclass_info['enodes']]}")

        for node_name, node_info in self.impl_egraph.enodes.items():
            if node_info["children"]:
                for child_eclass in node_info["children"]:
                    for start, selected in zip(self.impl_start[node_name], self.impl_selected[node_name]):
                        self.solver.Add(start >= self.eclass_finish[child_eclass])
                        
                        self.solver.Add(selected <= self.eclass_selected[child_eclass])

                    dbg_print(DebugMode.SCHEDULER, f"ILP: s_impl_{node_name} >= f_cls_{child_eclass}")
                    dbg_print(DebugMode.SCHEDULER, f"ILP: y_impl_{node_name} <= y_cls_{child_eclass}")
                dbg_print(DebugMode.SCHEDULER, f"implementation {node_name} must start after all its children eclasses finish, children: {[child_eclass for child_eclass in node_info['children']]}")
        
        for node_name, node_info in self.impl_egraph.enodes.items():
            for attr, start, finish in zip(self._attrs(node_info["impl"]), self.impl_start[node_name], self.impl_finish[node_name]):
                self.solver.Add(finish - start == attr.latency)
            dbg_print(DebugMode.SCHEDULER, f"ILP: f_impl_{node_name} - s_impl_{node_name} = {[attr.latency for attr in self._attrs(node_info['impl'])]} (latency for {node_info['impl']})")
        
        self._add_chaining_constraints()

    def _add_chaining_constraints(self):
        clock_period = self.schedule_config.clock_period
        top_k = self.schedule_config.top_k
        if top_k is not None:
            dependencies = self._topk_chaining_dependencies(clock_period, self.impl_egraph, top_k)
            for (origin_op, origin_attr_idx), (op, attr_idx), min_cycles, path_nodes in self._reduce_topk_dependencies(
                dependencies, clock_period, max_relaxed_cycles=self.big_m - self.max_time
            ):
                eclass_name = self.impl_egraph.enodes[origin_op]["eclass"]
                path_penalty = sum(1 - self.impl_selected[n_op][n_attr] for n_op, n_attr in path_nodes)
                self.solver.Add(self.impl_start[op][attr_idx] >= self.eclass_finish[eclass_name] + min_cycles - self.big_m * path_penalty)
            return

        dependencies = self._chaining_dependencies(clock_period, self.impl_egraph)

        for (origin_op, origin_attr_idx), (op, attr_idx), delay in dependencies:
            min_cycles = self._cut_chain(delay, clock_period)
            eclass_name = self.impl_egraph.enodes[origin_op]["eclass"]
            self.solver.Add(self.impl_start[op][attr_idx] >= self.eclass_finish[eclass_name] + min_cycles - self.big_m * (1 - self.impl_selected[origin_op][origin_attr_idx]))
            
            dbg_print(
                DebugMode.SCHEDULER, 
                f"ILP Chaining: s_impl_{op}_ ({attr_idx}-th)>= f_impl_{origin_op} ({origin_attr_idx}-th) + {min_cycles} - {self.big_m}*(1-y_impl_{origin_op}_{origin_attr_idx})"
                f"(ccp_delay={delay:.3f}ns, clock={clock_period}ns)"
            )

    def run(self) -> SelSchedule:
        """Run the scheduler and return the selection and scheduling result."""
        dbg_print(DebugMode.SCHEDULER, "Starting ILP scheduling optimization...")
        
        if not self.impl_egraph.enodes:
            dbg_print(DebugMode.SCHEDULER, "No implementations to schedule")
            return SelSchedule(results=[], makespan=0)
        
        self._create_variables()
        
        self._add_scheduling_constraints()
        
        self._set_objective()
        
        dbg_print(DebugMode.SCHEDULER, f"Number of constraints = {self.solver.NumConstraints()}")
        dbg_print(DebugMode.SCHEDULER, f"Number of variables = {self.solver.NumVariables()}")
        
        scip_workers = max(1, int(os.environ.get("SKYEGG_SCIP_WORKERS", "1")))
        if scip_workers > 1:
            self.solver.SetNumThreads(scip_workers)
            self.solver.SetSolverSpecificParametersAsString(
                f"parallel/maxnthreads = {scip_workers}\nparallel/minnthreads = {scip_workers}\n"
            )
        scip_timeout = os.environ.get("SKYEGG_SCIP_TIMEOUT")
        if scip_timeout:
            t_val = float(scip_timeout)
            if t_val > 0:
                self.solver.SetTimeLimit(int(t_val * 1000))
        dbg_print(DebugMode.SCHEDULER, "Solving ILP optimization problem...")
        status = self.solver.Solve()
        
        if status == pywraplp.Solver.OPTIMAL:
            dbg_print(DebugMode.SCHEDULER, f"ILP Solver Status: OPTIMAL")
            dbg_print(DebugMode.SCHEDULER, f"ILP Objective Value: {self.solver.Objective().Value()}")
            return self._extract_solution()
        else:
            status_str = {pywraplp.Solver.FEASIBLE: "FEASIBLE", 
                         pywraplp.Solver.INFEASIBLE: "INFEASIBLE",
                         pywraplp.Solver.UNBOUNDED: "UNBOUNDED",
                         pywraplp.Solver.ABNORMAL: "ABNORMAL",
                         pywraplp.Solver.NOT_SOLVED: "NOT_SOLVED"}.get(status, "UNKNOWN")
            dbg_print(DebugMode.SCHEDULER, f"ILP Optimization failed with status: {status_str}")
            return SelSchedule(results=[], makespan=-1)

    def _extract_solution(self) -> SelSchedule:
        """Extract the solution from the solved model."""
        results = []

        solution_str = ""
        solution_str += "=== ILP Solution ===\n"
        makespan = int(self.longest_latency.solution_value()) if self.longest_latency else 0
        solution_str += f"Makespan: {makespan}\n"
        
        solution_str += "\nEnode start and finish times:\n"
        for node_name, node_info in self.impl_egraph.enodes.items():
            for (idx, (attr, start, finish, selected)) in enumerate(zip(self._attrs(node_info["impl"]), self.impl_start[node_name], self.impl_finish[node_name], self.impl_selected[node_name])):
                if selected.solution_value() > 0.5:
                    solution_str += f"  s_impl_{node_name}_{attr.name} = {start.solution_value()}, f_impl_{node_name}_{attr.name} = {finish.solution_value()}, idx = {idx}\n"

        solution_str += "\nEclass finish times:\n"
        for eclass_name in self.impl_egraph.eclasses:
            solution_str += f"  f_cls_{eclass_name} = {self.eclass_finish[eclass_name].solution_value()}, selected = {self.eclass_selected[eclass_name].solution_value()}\n"

        for node_name, node_info in self.impl_egraph.enodes.items():
            for (idx, (attr, start, finish, selected)) in enumerate(zip(self._attrs(node_info["impl"]), self.impl_start[node_name], self.impl_finish[node_name], self.impl_selected[node_name])):
                if selected.solution_value() > 0.5:
                    result = ScheduleResult(
                        node_name=node_name,
                        impl_name=node_info["impl"],
                        start_time=int(start.solution_value()),
                        finish_time=int(finish.solution_value()),
                        selected=selected.solution_value() > 0.5,
                        eclass=node_info["eclass"],
                        impl_idx=idx
                    )
                    results.append(result)

        dbg_print(DebugMode.SCHEDULER, solution_str)
        
        sel_schedule = SelSchedule(results=results, makespan=makespan)
        sel_schedule.program = recover_program(self.impl_egraph, results)
        dbg_print(DebugMode.SCHEDULER, f"Recovered program: {sel_schedule.program}")
        
        return sel_schedule

class ILPFASTScheduler(Scheduler):
    """The current ILP formulation expressed with native CP-SAT primitives."""

    def __init__(
        self,
        impl_egraph: ImplEGraph,
        schedule_config: ScheduleConfig,
        libm: LibManager,
    ):
        self.impl_egraph = impl_egraph
        self.schedule_config = schedule_config
        self.libm = libm
        self.model = cp_model.CpModel()

        self.eclass_finish: Dict[str, cp_model.IntVar] = {}
        self.eclass_selected: Dict[str, cp_model.IntVar] = {}
        self.impl_finish: Dict[str, List[cp_model.IntVar]] = {}
        self.impl_selected: Dict[str, List[cp_model.IntVar]] = {}
        self.longest_latency: Optional[cp_model.IntVar] = None

        self.asap_upper_bound: Optional[int] = None
        self._cached_chaining_dependencies: Optional[
            List[Tuple[NodeId, NodeId, float]]
        ] = None
        self.max_time = self._calculate_max_time()

    def _calculate_max_time(self) -> int:
        total_latency = 0
        for node_info in self.impl_egraph.enodes.values():
            total_latency += max(
                attr.latency for attr in self._attrs(node_info["impl"])
            )
        return max(100, total_latency * 2)

    def _eclass_latest(self) -> int:
        return min(
            self.max_time,
            self.asap_upper_bound
            if self.asap_upper_bound is not None
            else self.max_time,
        )

    def _create_variables(self) -> None:
        eclass_latest = self._eclass_latest()
        for eclass_name in self.impl_egraph.eclasses:
            self.eclass_finish[eclass_name] = self.model.NewIntVar(
                0, eclass_latest, f"f_cls_{eclass_name}"
            )
            self.eclass_selected[eclass_name] = self.model.NewBoolVar(
                f"y_cls_{eclass_name}"
            )

        for node_name, node_info in self.impl_egraph.enodes.items():
            latest = self._latest_cycle(node_info["impl"], self.max_time)
            self.impl_finish[node_name] = []
            self.impl_selected[node_name] = []
            for attr in self._attrs(node_info["impl"]):
                self.impl_finish[node_name].append(
                    self.model.NewIntVar(
                        attr.latency,
                        latest,
                        f"f_impl_{node_name}_{attr.name}",
                    )
                )
                self.impl_selected[node_name].append(
                    self.model.NewBoolVar(
                        f"y_impl_{node_name}_{attr.name}"
                    )
                )

        self.longest_latency = self.model.NewIntVar(
            0, eclass_latest, "longest_latency"
        )

    def _start_expr(self, node_name: str, attr_idx: int):
        attr = self._attrs(self.impl_egraph.enodes[node_name]["impl"])[attr_idx]
        return self.impl_finish[node_name][attr_idx] - attr.latency

    def _set_objective(self) -> None:
        if self.longest_latency is None:
            return
        for root_eclass in self.impl_egraph.root_eclasses:
            self.model.Add(
                self.longest_latency >= self.eclass_finish[root_eclass]
            )
            self.model.Add(self.eclass_selected[root_eclass] == 1)

        if self.schedule_config.prefer_dsp:
            lut_mul_terms = [
                v
                for n, vs in self.impl_selected.items()
                if self.impl_egraph.enodes[n]["impl"].startswith("LUT_mul")
                for v in vs
            ]
            self.model.Minimize(
                1_000_000 * self.longest_latency
                + 100 * sum(flatten(self.impl_selected.values()))
                + sum(lut_mul_terms)
            )
        else:
            self.model.Minimize(
                10000 * self.longest_latency
                + sum(flatten(self.impl_selected.values()))
            )

    def _add_scheduling_constraints(self) -> None:
        for eclass_name, eclass_info in self.impl_egraph.eclasses.items():
            if not eclass_info["enodes"]:
                continue
            choices = flatten(
                [
                    self.impl_selected[node_name]
                    for node_name in eclass_info["enodes"]
                ]
            )
            self.model.Add(
                sum(choices) == self.eclass_selected[eclass_name]
            )

            for node_name in eclass_info["enodes"]:
                for finish, selected in zip(
                    self.impl_finish[node_name],
                    self.impl_selected[node_name],
                ):
                    self.model.Add(
                        self.eclass_finish[eclass_name] == finish
                    ).OnlyEnforceIf(selected)

        for node_name, node_info in self.impl_egraph.enodes.items():
            if not node_info["children"]:
                continue
            for child_eclass in dict.fromkeys(node_info["children"]):
                for attr_idx, selected in enumerate(
                    self.impl_selected[node_name]
                ):
                    self.model.Add(
                        self._start_expr(node_name, attr_idx)
                        >= self.eclass_finish[child_eclass]
                    ).OnlyEnforceIf(selected)
                    self.model.Add(
                        self.eclass_selected[child_eclass] == 1
                    ).OnlyEnforceIf(selected)

        self._add_chaining_constraints()

    def _add_chaining_constraints(self) -> None:
        clock_period = self.schedule_config.clock_period
        top_k = self.schedule_config.top_k
        if top_k is not None:
            dependencies = self._topk_chaining_dependencies(clock_period, self.impl_egraph, top_k)
            for (origin_op, origin_attr_idx), (op, attr_idx), min_cycles, path_nodes in self._reduce_topk_dependencies(
                dependencies, clock_period
            ):
                origin_eclass = self.impl_egraph.enodes[origin_op]["eclass"]
                literals = [self.impl_selected[n_op][n_attr] for n_op, n_attr in path_nodes]
                self.model.Add(
                    self._start_expr(op, attr_idx)
                    >= self.eclass_finish[origin_eclass] + min_cycles
                ).OnlyEnforceIf(literals)
            return
        dependencies = self._cached_chaining_dependencies
        if dependencies is None:
            dependencies = self._chaining_dependencies(
                clock_period, self.impl_egraph
            )

        rows: Dict[Tuple[str, int, str, int], Tuple[int, float]] = {}
        for (origin_op, origin_attr_idx), (op, attr_idx), delay in dependencies:
            min_cycles = int(self._cut_chain(delay, clock_period))
            key = (origin_op, origin_attr_idx, op, attr_idx)
            previous = rows.get(key)
            if previous is None or min_cycles > previous[0]:
                rows[key] = (min_cycles, delay)

        for (
            origin_op,
            origin_attr_idx,
            op,
            attr_idx,
        ), (min_cycles, _) in rows.items():
            origin_eclass = self.impl_egraph.enodes[origin_op]["eclass"]
            self.model.Add(
                self._start_expr(op, attr_idx)
                >= self.eclass_finish[origin_eclass] + min_cycles
            ).OnlyEnforceIf(
                [
                    self.impl_selected[origin_op][origin_attr_idx],
                    self.impl_selected[op][attr_idx],
                ]
            )

    def _apply_asap_hint(
        self,
        asap_scheduler: "ASAPScheduler",
        asap_schedule: SelSchedule,
    ) -> None:
        if self.longest_latency is None:
            return
        upper_bound = asap_schedule.makespan
        if not 0 <= upper_bound <= self.max_time:
            return

        self.model.Add(self.longest_latency <= upper_bound)
        selected_choices = {
            (result.node_name, result.impl_idx)
            for result in asap_schedule.results
        }
        selected_eclasses = {result.eclass for result in asap_schedule.results}

        for eclass_name, selected in self.eclass_selected.items():
            self.model.AddHint(
                selected, 1 if eclass_name in selected_eclasses else 0
            )
            finish = asap_scheduler.f_cls.get(eclass_name)
            if (
                finish is not None
                and math.isfinite(finish)
                and 0 <= finish <= self._eclass_latest()
            ):
                self.model.AddHint(
                    self.eclass_finish[eclass_name], int(finish)
                )

        for node_name, selected_vars in self.impl_selected.items():
            for attr_idx, selected in enumerate(selected_vars):
                choice = (node_name, attr_idx)
                self.model.AddHint(
                    selected, 1 if choice in selected_choices else 0
                )
                finish = asap_scheduler.f_impl[node_name][attr_idx]
                if math.isfinite(finish) and 0 <= finish <= self.max_time:
                    self.model.AddHint(
                        self.impl_finish[node_name][attr_idx], int(finish)
                    )

        self.model.AddHint(self.longest_latency, upper_bound)

    def run(self) -> SelSchedule:
        dbg_print(
            DebugMode.SCHEDULER,
            "Starting native CP-SAT scheduling optimization...",
        )
        if not self.impl_egraph.enodes:
            return SelSchedule(results=[], makespan=0)

        asap_scheduler = None
        asap_schedule = None
        use_asap_assist = os.environ.get(
            "SKYEGG_ILP_ASAP_ASSIST", "1"
        ).lower() not in {"0", "false", "off", "no"}
        if use_asap_assist:
            try:
                asap_scheduler = ASAPScheduler(
                    self.impl_egraph, self.schedule_config, self.libm
                )
                asap_schedule = asap_scheduler.run()
                self._cached_chaining_dependencies = (
                    asap_scheduler.chaining_dependencies
                )
                if 0 <= asap_schedule.makespan <= self.max_time:
                    self.asap_upper_bound = asap_schedule.makespan
            except Exception as exc:
                dbg_print(
                    DebugMode.SCHEDULER,
                    f"ASAP assist failed; continuing with CP-SAT: {exc}",
                )

        self._create_variables()
        self._add_scheduling_constraints()
        self._set_objective()
        use_asap_hint = _env_enabled("SKYEGG_CPSAT_ASAP_HINT")
        if (
            use_asap_hint
            and asap_scheduler is not None
            and asap_schedule is not None
        ):
            self._apply_asap_hint(asap_scheduler, asap_schedule)
        elif not use_asap_hint:
            dbg_print(
                DebugMode.SCHEDULER,
                "Native CP-SAT ASAP AddHint disabled; keeping ASAP bounds",
            )

        solver = cp_model.CpSolver()
        solver.parameters.num_search_workers = max(
            1, int(os.environ.get("SKYEGG_CPSAT_WORKERS", "1"))
        )
        cpsat_timeout = os.environ.get("SKYEGG_CPSAT_TIMEOUT")
        if cpsat_timeout:
            t_val = float(cpsat_timeout)
            if t_val > 0:
                solver.parameters.max_time_in_seconds = t_val
        solver.parameters.random_seed = 0
        status = solver.Solve(self.model)
        if status != cp_model.OPTIMAL:
            dbg_print(
                DebugMode.SCHEDULER,
                f"Native CP-SAT failed with status: {solver.StatusName(status)}",
            )
            return SelSchedule(results=[], makespan=-1)
        return self._extract_solution(solver)

    def _extract_solution(self, solver: cp_model.CpSolver) -> SelSchedule:
        results: List[ScheduleResult] = []
        for node_name, node_info in self.impl_egraph.enodes.items():
            attrs = self._attrs(node_info["impl"])
            for attr_idx, (attr, finish, selected) in enumerate(
                zip(
                    attrs,
                    self.impl_finish[node_name],
                    self.impl_selected[node_name],
                )
            ):
                if solver.Value(selected):
                    finish_time = solver.Value(finish)
                    results.append(
                        ScheduleResult(
                            node_name=node_name,
                            impl_name=node_info["impl"],
                            start_time=finish_time - attr.latency,
                            finish_time=finish_time,
                            selected=True,
                            eclass=node_info["eclass"],
                            impl_idx=attr_idx,
                        )
                    )

        makespan = (
            solver.Value(self.longest_latency)
            if self.longest_latency is not None
            else 0
        )
        schedule = SelSchedule(results=results, makespan=makespan)
        schedule.program = recover_program(self.impl_egraph, results)
        return schedule


class ASAPScheduler(Scheduler):
    """Implementation scheduler using ASAP algorithm."""
    def __init__(self, impl_egraph: ImplEGraph, schedule_config: ScheduleConfig, libm: LibManager):
        self.impl_egraph = impl_egraph
        self.schedule_config = schedule_config
        self.libm = libm
        self.f_cls: Dict[str, float] = {}
        self.best_impl: Dict[str, Tuple[str, int]] = {}
        self.f_impl: Dict[str, List[float]] = {
            node_name: [float("inf")] * len(self._attrs(node_info["impl"]))
            for node_name, node_info in impl_egraph.enodes.items()
        }
        self.chaining_dependencies: List[Tuple[NodeId, NodeId, float]] = []


    def run(self) -> SelSchedule:
        dbg_print(DebugMode.SCHEDULER, "Starting ASAP scheduling...")

        graph = {}
        for node_name, node_info in self.impl_egraph.enodes.items():
            if node_info["eclass"] in graph:
                children = graph[node_info["eclass"]]
            else:
                children = set()
            for child_ecls in node_info["children"]:
                children.add(child_ecls)
            graph[node_info["eclass"]] = children
        
        topo_sorter = TopologicalSorter(graph)

        chaining_delays = self._chaining_dependencies(
            self.schedule_config.clock_period, self.impl_egraph
        )
        self.chaining_dependencies = chaining_delays
        back_chains: Dict[Tuple[str, int], List[Tuple[Tuple[str, int], float]]] = {}

        for pred, succ, delay in chaining_delays:
            cycle = self._cut_chain(delay, self.schedule_config.clock_period)
            if succ not in back_chains:
                back_chains[succ] = [(pred, cycle)]
            else:
                back_chains[succ].append((pred, cycle))

        dbg_print(DebugMode.SCHEDULER, f"Chaining delays: {back_chains}")

        for ecls in topo_sorter.static_order():
            
            best_impl = None
            best_finish = None
            for node_name in self.impl_egraph.eclasses[ecls]["enodes"]:
                enode = self.impl_egraph.enodes[node_name]
                if enode["impl"] in ["arg", "lit"]:
                    self.f_impl[node_name] = [0] * len(self._attrs(enode["impl"]))
                    best_impl = (node_name, 0)
                    best_finish = 0
                    break
                
                node_earliest = 0
                for child_ecls in enode["children"]:
                    if child_ecls in self.best_impl:
                        node_earliest = max(node_earliest, self.f_cls[child_ecls])
                    else:
                        dbg_print(DebugMode.SCHEDULER, f"Eclass {child_ecls} not found in f_cls, when determining {node_name} in {ecls}")
                        raise ValueError(f"Eclass {child_ecls} not found in f_cls, when determining {node_name} in {ecls}")
                
                for attr_idx, attr in enumerate(self._attrs(enode["impl"])):
                    attr_earlist = node_earliest
                    if (node_name, attr_idx) in back_chains:
                        for (pred_node, pred_idx), cycle in back_chains[(node_name, attr_idx)]:
                            pred_ecls = self.impl_egraph.enodes[pred_node]["eclass"]
                            if self.best_impl[pred_ecls] == (pred_node, pred_idx):
                                attr_earlist = max(attr_earlist, self.f_cls[pred_ecls] + cycle)
                    attr_finish = attr_earlist + attr.latency
                    self.f_impl[node_name][attr_idx] = attr_finish
                    if best_finish is None or best_finish > attr_finish:
                        best_finish = attr_finish
                        best_impl = (node_name, attr_idx)
            self.f_cls[ecls] = best_finish
            self.best_impl[ecls] = best_impl
            dbg_print(DebugMode.SCHEDULER, f"Eclass {ecls} best impl: {best_impl}, finish: {best_finish}")
        
        results = []

        eclass_queue = deque(self.impl_egraph.root_eclasses)
        selected_eclasses: Set[str] = set()

    
        while eclass_queue:
            eclass_name = eclass_queue.popleft()
            if eclass_name in selected_eclasses:
                continue
            else:
                selected_eclasses.add(eclass_name)
                if eclass_name not in self.best_impl:
                    raise KeyError(f"Eclass {eclass_name} not found in best_impl")
                node_name, attr_idx = self.best_impl[eclass_name]
            
                node_info = self.impl_egraph.enodes[node_name]
                finish_time = self.f_cls[eclass_name]
                start_time = finish_time - self._attrs(node_info["impl"])[attr_idx].latency
                
                result = ScheduleResult(
                    node_name=node_name,
                    impl_name=node_info["impl"],
                    start_time=int(start_time),
                    finish_time=int(finish_time),
                    selected=True,
                    eclass=eclass_name,
                    impl_idx=attr_idx
                )
                results.append(result)
                
                for child_ecls in node_info["children"]:
                    eclass_queue.append(child_ecls)
        
        makespan = 0
        if self.impl_egraph.root_eclasses:
            root_finish_times = []
            for root_eclass in self.impl_egraph.root_eclasses:
                if root_eclass in self.f_cls and self.f_cls[root_eclass] != float('inf'):
                    root_finish_times.append(self.f_cls[root_eclass])
            if root_finish_times:
                makespan = int(max(root_finish_times))
        
        dbg_print(DebugMode.SCHEDULER, f"\n=== ASAP Solution ===")
        dbg_print(DebugMode.SCHEDULER, f"Makespan: {makespan}")
        dbg_print(DebugMode.SCHEDULER, f"\nFinal timing values:")
        for eclass_name in sorted(self.impl_egraph.eclasses.keys()):
            if eclass_name in self.best_impl:
                dbg_print(DebugMode.SCHEDULER, 
                    f"  {eclass_name}: f_cls={self.f_cls[eclass_name]}, best_impl={self.best_impl[eclass_name]}")
        dbg_print(DebugMode.SCHEDULER, f"\nSelected implementations:")
        for result in results:
            node_info = self.impl_egraph.enodes[result.node_name]
            children_str = f" (depends on {node_info['children']})" if node_info['children'] else ""
            dbg_print(DebugMode.SCHEDULER, 
                f"  {result.eclass}::{result.node_name}: {result.impl_name} [{result.start_time}-{result.finish_time}]{children_str}")
        
        sel_schedule = SelSchedule(results=results, makespan=makespan)
        sel_schedule.program = recover_program(self.impl_egraph, results)
        
        return sel_schedule
        


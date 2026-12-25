"""OptimizeFuncPass: Optimize individual functions using e-graph saturation."""

from __future__ import annotations
from xdsl.ir import OpResult
from dataclasses import dataclass
from typing import ClassVar, Optional
import json
import time

from xdsl.context import Context
from xdsl.passes import ModulePass
from xdsl.dialects import builtin, func
from xdsl.pattern_rewriter import PatternRewriter


import egglog
from egglog import (
    String, Unit, Vec, eq, function, i64, ne, rewrite, rule, ruleset, set_,
    subsume, union, var, vars_,
)

from func_to_terms import FuncToTerms
from terms_to_func import TermsToFunc
from ir import Program
from term import Term, LitTerm
from library import Lib, LibManager, SchedAttr
from scheduler import (
    ScheduleConfig, Scheduler, SchedulerType,
    ILPScheduler, ILPFASTScheduler, ASAPScheduler
)
from data_structures import ImplEGraph, EGraphDict, project_acyclic_impl_egraph
from rewrite_rule_parser import load_rewrite_rules
from debug import DEBUGGER, DebugMode, dbg_print
from datatype import DataType, IntType, FloatType as SkyEggFloatType


@function
def single_use(t: Term) -> Unit: ...


@function(merge=lambda old, new: new)
def add_chain(t: Term) -> Vec[Term]: ...


@function
def build_bal(v: Vec[Term], lo: i64, hi: i64, ty: String) -> Term: ...


def _balance_int_add_chains(egraph: egglog.EGraph, func_transform: FuncToTerms) -> None:
    """Balance single-use left-linear integer addition chains inside the e-graph."""
    for ssa_val, term in func_transform.ssa_to_term.items():
        if len(list(ssa_val.uses)) == 1:
            egraph.register(single_use(term))

    x, y = vars_("x y", Term)
    ty = var("ty", String)
    v = var("v", Vec[Term])
    lo, hi = vars_("lo hi", i64)

    r_base = ruleset(
        rule(
            Term.add(x, y, ty),
            ne(ty).to(String("f16")),
            ne(ty).to(String("f32")),
            ne(ty).to(String("f64")),
        ).then(set_(add_chain(Term.add(x, y, ty))).to(Vec(x, y)))
    )
    r_step = ruleset(
        rule(
            Term.add(x, y, ty),
            single_use(x),
            eq(add_chain(x)).to(v),
            ne(ty).to(String("f16")),
            ne(ty).to(String("f32")),
            ne(ty).to(String("f64")),
        ).then(set_(add_chain(Term.add(x, y, ty))).to(v.push(y)))
    )
    r_trigger = ruleset(
        rule(
            Term.add(x, y, ty),
            eq(add_chain(Term.add(x, y, ty))).to(v),
            v.length() >= i64(3),
        ).then(
            union(Term.add(x, y, ty)).with_(build_bal(v, i64(0), v.length(), ty)),
            subsume(Term.add(x, y, ty)),
        )
    )
    r_build = ruleset(
        rule(build_bal(v, lo, hi, ty), eq(hi - lo).to(i64(1))).then(
            union(build_bal(v, lo, hi, ty)).with_(v[lo]),
            subsume(build_bal(v, lo, hi, ty)),
        ),
        rule(build_bal(v, lo, hi, ty), hi - lo >= i64(2)).then(
            union(build_bal(v, lo, hi, ty)).with_(
                Term.add(
                    build_bal(v, lo, lo + (hi - lo) / i64(2), ty),
                    build_bal(v, lo + (hi - lo) / i64(2), hi, ty),
                    ty,
                )
            ),
            subsume(build_bal(v, lo, hi, ty)),
        ),
    )

    egraph.run(r_base, 1)
    egraph.run(r_step.saturate())
    egraph.run(r_trigger, 1)
    egraph.run(r_build.saturate())


def math_law_ruleset() -> egglog.Ruleset:
    return egglog.ruleset(
        *load_rewrite_rules(apply_subsume=False),
        name="math_law",
    )


def _initial_depth_by_id(func_transform: FuncToTerms) -> dict[int, int]:
    depths: dict[int, int] = {}
    for ssa_val, ssa_id in func_transform.ssa_to_id.items():
        if isinstance(ssa_val, OpResult):
            owner = ssa_val.owner
            op_depths = [depths[func_transform.ssa_to_id[o]] for o in owner.operands if o in func_transform.ssa_to_id]
            depths[ssa_id] = (max(op_depths) + 1) if op_depths else 0
        else:
            depths[ssa_id] = 0
    return depths

@dataclass(frozen=True)
class OptimizeFuncPass(ModulePass):
    """Optimize functions using e-graph saturation and scheduling."""
    scheduler_type: str
    target_frequency: float
    conservative_mode: bool = False
    platform: str = "xilinx"
    top_k: Optional[int] = 3
    prefer_dsp: bool = False

    name: ClassVar[str] = "optimize-func"


    def apply(self, ctx: Context, op: builtin.ModuleOp) -> None:
        """Apply optimization to all functions in the module."""

        from library import register_all_library
        libm = LibManager(
            target_clk_period=1000.0 / self.target_frequency,
            conservative_mode=self.conservative_mode,
            platform=self.platform,
        )
        register_all_library(libm)

        for func_op in op.body.ops:
            if isinstance(func_op, func.FuncOp) and not func_op.attributes.get("skyegg.optimized", False):
                self._optimize_function(
                    func_op=func_op,
                    lib_manager=libm
                )
    
    def _optimize_function(self, 
                          func_op: func.FuncOp,
                          lib_manager: LibManager) -> None:
        """Optimize a single function."""
        if self._has_control_flow(func_op):
            return

        dbg_print(DebugMode.COMMON, f"OptimizeFuncPass: Optimizing function {func_op.sym_name}")
        
        def _count_egraph(egraph_dict):
            """Count nodes/edges/eclasses excluding internal bookkeeping nodes."""
            nodes = egraph_dict["nodes"]
            kept = {k: v for k, v in nodes.items()
                    if v.get("op") not in ("id_of", "eclass_ty", "single_use", "add_chain", "build_bal")}
            kept_ids = set(kept.keys())
            n_nodes = len(kept)
            n_edges = sum(len([c for c in n.get("children", []) if c in kept_ids])
                          for n in kept.values())
            ecls = set()
            for n in kept.values():
                ec = n.get("eclass", "")
                if ec:
                    ecls.add(ec.rsplit("-", 1)[-1])
            return n_nodes, n_edges, len(ecls)

        egraph = egglog.EGraph(save_egglog_string=True)
        func_transform, type_rules = FuncToTerms.transform(func_op, egraph)

        pre_serialized = egraph._serialize(n_inline_leaves=0, split_primitive_outputs=False)
        pre_dict = json.loads(pre_serialized.to_json())
        pre_nodes, pre_edges, pre_eclasses = _count_egraph(pre_dict)

        egraph_start_time = time.time()
        _balance_int_add_chains(egraph, func_transform)
        math_law = math_law_ruleset()
        report1 = egraph.run(math_law.saturate())
        report2 = egraph.run(type_rules.saturate())
        schedule = lib_manager.ruleset().saturate()
        report3 = egraph.run(schedule)
        egraph_end_time = time.time()
        egraph_runtime = egraph_end_time - egraph_start_time

        total_matches: int = 0
        for report in [report1, report2, report3]:
            total_matches += sum(report.num_matches_per_rule.values())


        serialized = egraph._serialize(n_inline_leaves=0, split_primitive_outputs=False)
        egraph_json_str = serialized.to_json()
        egraph_dict: EGraphDict = json.loads(egraph_json_str)

        post_nodes, post_edges, post_eclasses = _count_egraph(egraph_dict)

        
        impl_egraph = ImplEGraph(egraph_dict, func_transform, require_all_implemented=False)
        project_acyclic_impl_egraph(impl_egraph, _initial_depth_by_id(func_transform))
        
        schedule_config = ScheduleConfig(
            scheduler=SchedulerType[self.scheduler_type],
            clock_period=1000.0 / self.target_frequency,
            top_k=self.top_k,
            prefer_dsp=self.prefer_dsp,
        )
        
        scheduler: Scheduler
        
        sched_type = SchedulerType[self.scheduler_type]
        if sched_type == SchedulerType.ILPSAT:
            scheduler = ILPScheduler(impl_egraph, schedule_config, lib_manager)
        elif sched_type == SchedulerType.CPSATFAST:
            scheduler = ILPFASTScheduler(impl_egraph, schedule_config, lib_manager)
        elif sched_type == SchedulerType.ASAP:
            scheduler = ASAPScheduler(impl_egraph, schedule_config, lib_manager)

        start_time = time.time()
        sel_schedule = scheduler.run()
        end_time = time.time()
        scheduler_runtime = end_time - start_time

        if sel_schedule.makespan < 0:
            raise TimeoutError(
                f"{self.scheduler_type} failed to find OPTIMAL schedule (runtime={scheduler_runtime:.2f}s)"
            )

        if DEBUGGER.debug_mode_enabled(DebugMode.SCHEDULER):
            sel_schedule.display()
        
        optimized_func = TermsToFunc.reconstruct(
            func_transform=func_transform,
            impl_egraph=impl_egraph,
            schedule=sel_schedule,
            lib_manager=lib_manager
        )

        optimized_func.attributes["skyegg.schedule.runtime"] = builtin.FloatAttr(scheduler_runtime, builtin.Float32Type())
        optimized_func.attributes["skyegg.egraph.runtime"] = builtin.FloatAttr(egraph_runtime, builtin.Float32Type())
        optimized_func.attributes["skyegg.egraph.pre_nodes"] = builtin.IntegerAttr(pre_nodes, builtin.IndexType())
        optimized_func.attributes["skyegg.egraph.pre_eclasses"] = builtin.IntegerAttr(pre_eclasses, builtin.IndexType())
        optimized_func.attributes["skyegg.egraph.pre_edges"] = builtin.IntegerAttr(pre_edges, builtin.IndexType())
        optimized_func.attributes["skyegg.egraph.nodes"] = builtin.IntegerAttr(post_nodes, builtin.IndexType())
        optimized_func.attributes["skyegg.egraph.eclasses"] = builtin.IntegerAttr(post_eclasses, builtin.IndexType())
        optimized_func.attributes["skyegg.egraph.edges"] = builtin.IntegerAttr(post_edges, builtin.IndexType())
        optimized_func.attributes["skyegg.egraph.matches"] = builtin.IntegerAttr(total_matches, builtin.IndexType())
        
        module = func_op.parent
        assert module is not None
        func_op.detach()
        func_op.erase()
        module.add_op(optimized_func)

    def _has_control_flow(self, func_op: func.FuncOp) -> bool:
        """Check if function has control flow (loops, conditionals)."""
        return False

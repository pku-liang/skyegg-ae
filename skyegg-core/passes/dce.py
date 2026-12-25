from dataclasses import dataclass, field

from xdsl.context import Context
from xdsl.dialects.builtin import ModuleOp
from xdsl.dialects import arith, memref
from xdsl.ir import Operation, Region, SSAValue
from xdsl.ir.post_order import PostOrderIterator
from xdsl.passes import ModulePass
from xdsl.pattern_rewriter import (
    PatternRewriter,
    PatternRewriterListener,
    PatternRewriteWalker,
    RewritePattern,
)
from xdsl.traits import (
    IsTerminator,
    MemoryEffectKind,
    SymbolOpInterface,
    get_effects,
)


def would_be_trivially_dead(op: Operation):
    """Returns if the operation would be dead if all its results were dead."""

    dead = (
        not op.get_trait(IsTerminator)
        and (not op.get_trait(SymbolOpInterface))
        and result_only_effects(op)
    )
    return dead


def is_trivially_dead(op: Operation):
    """Returns if the operation has no observable effect."""
    return all(
        result.first_use is None for result in op.results
    ) and would_be_trivially_dead(op)


def result_only_effects(rootOp: Operation) -> bool:
    """Returns if we can ensure the operation would have no observable effect beyond its returned values."""
    effects = get_effects(rootOp)
    if isinstance(rootOp, arith.ExtSIOp) or isinstance(rootOp, memref.AllocaOp):
        effects = set()
    return effects is not None and all(
        e.kind == MemoryEffectKind.READ
        or (
            e.kind == MemoryEffectKind.ALLOC
            and isinstance(v := e.value, SSAValue)
            and rootOp.is_ancestor(v.owner)
        )
        for e in effects
    )


class RemoveUnusedOperations(RewritePattern):
    """Removes operations annotated with the `Pure` trait, where results have no uses."""

    def match_and_rewrite(self, op: Operation, rewriter: PatternRewriter):
        if is_trivially_dead(op) and op.parent is not None:
            rewriter.erase_op(op)


def dce(op: ModuleOp):
    """Removes operations annotated with the `Pure` trait, where results have no uses."""
    walker = PatternRewriteWalker(
        RemoveUnusedOperations(), apply_recursively=True, walk_reverse=True
    )
    walker.rewrite_module(op)

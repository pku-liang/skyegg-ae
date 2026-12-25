"""Direct transformation between xDSL FuncOp and SkyEgg Terms."""

from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional, Any, cast, Tuple

import egglog
from egglog import EGraph, Ruleset, Vec

from xdsl.ir import Operation, SSAValue, Block, Attribute
from xdsl.dialects.builtin import IntegerType, Float32Type, Float64Type, Float16Type, Signedness
from xdsl.dialects.arith import (
    AddfOp, SubfOp, MulfOp, DivfOp,
    AddiOp, SubiOp, MuliOp, DivSIOp,
    ConstantOp,
    RemSIOp, AndIOp, OrIOp, XOrIOp, ShLIOp, ShRSIOp, ShRUIOp, CmpiOp, CmpfOp, ExtUIOp,
    NegfOp
)
from xdsl.dialects.math import (
    TanhOp, ExpOp, SqrtOp, PowFOp, LogOp
)

from xdsl.dialects.builtin import IntegerAttr
from xdsl.dialects.func import FuncOp, ReturnOp

from term import Term, LitTerm, id_of, eclass_ty
from datatype import DataType, IntType, FloatType as SkyEggFloatType
from debug import DebugMode, dbg_print

@dataclass
class FuncToTerms:
    """Transform a FuncOp directly to Terms in an e-graph."""
    
    func: FuncOp
    egraph: EGraph
    next_id: int
    ssa_to_id: Dict[SSAValue, int]
    id_to_ssa: Dict[int, SSAValue]
    ssa_to_term: Dict[SSAValue, Term]
    term_to_ssa: Dict[Term, SSAValue]
    output_terms: List[Term]
    
    @classmethod
    def transform(cls, func: FuncOp, egraph: Optional[EGraph] = None) -> Tuple['FuncToTerms', Ruleset]:
        """Transform a FuncOp to Terms."""
        if egraph is None:
            egraph = EGraph(save_egglog_string=True)
        
        transformer = cls(
            func=func,
            egraph=egraph,
            next_id=0,
            ssa_to_id={},
            id_to_ssa={},
            ssa_to_term={},
            term_to_ssa={},
            output_terms=[]
        )
        
        ruleset = transformer._transform()
        return transformer, ruleset
    
    def _transform(self) -> Ruleset:
        """Perform the transformation from FuncOp to Terms."""
        block = self.func.body.block
        
        for i, arg in enumerate(block.args):
            term = Term.arg(egglog.i64(i), xdsl_type_to_egraph_ty_string(arg.type))
            term_ref = self.egraph.let(f"arg_{i}", term)
            self.ssa_to_term[arg] = term_ref
            self.term_to_ssa[term_ref] = arg
            arg_id = self._next_id()
            self.ssa_to_id[arg] = arg_id
            self.id_to_ssa[arg_id] = arg
            self.egraph.register(
                egglog.set_(id_of(term_ref)).to(
                    egglog.Vec(egglog.i64(arg_id))
                )
            )
        
        for op in block.ops:
            if isinstance(op, ReturnOp):
                for operand in op.arguments:
                    if operand in self.ssa_to_term:
                        self.output_terms.append(self.ssa_to_term[operand])
            else:
                self._transform_operation(op)
        
        e, x, y = egglog.vars_("e x y", Term)
        t = egglog.var("t", egglog.String)
        i = egglog.var("i", egglog.i64)
        l = egglog.var("l", LitTerm)
        
        type_rules = [
            (Term.lit(l, t), []),
            (Term.arg(i, t), []),
        ]
        
        binary_ops = ["add", "sub", "mul", "div", "pow", "rem", "and_", "or_", "xor", "dshl", "dshr", "lt", "le", "gt", "ge", "eq", "neq"]
        unary_ops = ["neg", "sqrt", "cbrt", "abs", "ceil", "exp", "log", "sin", "cos", "tan", 
                    "asin", "acos", "atan", "sinh", "cosh", "tanh", 'extu']
        
        for op in binary_ops:
            type_rules.append((getattr(Term, op)(x, y, t), []))
        
        for op in unary_ops:
            type_rules.append((getattr(Term, op)(x, t), []))

        rules = [egglog.rule(egglog.eq(e).to(term_pattern)).then(egglog.set_(eclass_ty(e)).to(t)) for term_pattern, _ in type_rules]
              
    
        return egglog.ruleset(*rules)
    
    def _transform_operation(self, op: Operation):
        """Transform a single operation to Terms."""

        if self.ssa_to_term.get(op.results[0], None) is not None:
            return
        
        operand_terms = []
        for operand in op.operands:
            if operand in self.ssa_to_term:
                operand_terms.append(self.ssa_to_term[operand])
            else:
                raise Exception(f"SSA value {operand} not found in ssa_to_term")
        
        term = self._operation_to_term(op, operand_terms)
        
        if term is not None:
            assert len(op.results) == 1
            for result in op.results:
                name_hint = f"op_{id(result)}"
                term_ref = self.egraph.let(name_hint, term)
                self.ssa_to_term[result] = term_ref
                self.term_to_ssa[term_ref] = result
                result_id = self._next_id()
                self.ssa_to_id[result] = result_id
                self.id_to_ssa[result_id] = result
                self.egraph.register(
                    egglog.set_(id_of(term_ref)).to(
                        egglog.Vec(egglog.i64(result_id))
                    )
                )

    
    def _operation_to_term(self, op: Operation, operand_terms: List[Term]) -> Optional[Term]:
        """Convert an operation to a Term."""
        ty_str = xdsl_type_to_egraph_ty_string(op.results[0].type)
        if isinstance(op, AddfOp) and len(operand_terms) == 2:
            return Term.add(operand_terms[0], operand_terms[1], ty_str)
        elif isinstance(op, SubfOp) and len(operand_terms) == 2:
            return Term.sub(operand_terms[0], operand_terms[1], ty_str)
        elif isinstance(op, MulfOp) and len(operand_terms) == 2:
            return Term.mul(operand_terms[0], operand_terms[1], ty_str)
        elif isinstance(op, DivfOp) and len(operand_terms) == 2:
            return Term.div(operand_terms[0], operand_terms[1], ty_str)
        elif isinstance(op, AddiOp) and len(operand_terms) == 2:
            return Term.add(operand_terms[0], operand_terms[1], ty_str)
        elif isinstance(op, SubiOp) and len(operand_terms) == 2:
            return Term.sub(operand_terms[0], operand_terms[1], ty_str)
        elif isinstance(op, MuliOp) and len(operand_terms) == 2:
            return Term.mul(operand_terms[0], operand_terms[1], ty_str)
        elif isinstance(op, DivSIOp) and len(operand_terms) == 2:
            return Term.div(operand_terms[0], operand_terms[1], ty_str)
        elif isinstance(op, RemSIOp) and len(operand_terms) == 2:
            return Term.rem(operand_terms[0], operand_terms[1], ty_str)
        elif isinstance(op, AndIOp) and len(operand_terms) == 2:
            return Term.and_(operand_terms[0], operand_terms[1], ty_str)
        elif isinstance(op, OrIOp) and len(operand_terms) == 2:
            return Term.or_(operand_terms[0], operand_terms[1], ty_str)
        elif isinstance(op, XOrIOp) and len(operand_terms) == 2:
            return Term.xor(operand_terms[0], operand_terms[1], ty_str)
        elif isinstance(op, ShLIOp) and len(operand_terms) == 2:
            return Term.dshl(operand_terms[0], operand_terms[1], ty_str)
        elif isinstance(op, ShRSIOp) and len(operand_terms) == 2:
            return Term.dshr(operand_terms[0], operand_terms[1], ty_str)
        elif isinstance(op, ShRUIOp) and len(operand_terms) == 2:
            return Term.dshr(operand_terms[0], operand_terms[1], ty_str)
        elif isinstance(op, CmpiOp) and len(operand_terms) == 2:
            return self._cmpi_to_term(op, operand_terms)
        elif isinstance(op, CmpfOp) and len(operand_terms) == 2:
            return self._cmpf_to_term(op, operand_terms)
        elif isinstance(op, ConstantOp):
            return self._constant_to_term(op)
        elif isinstance(op, ExtUIOp):
            return Term.extu(operand_terms[0], ty_str)
        elif isinstance(op, NegfOp):
            return Term.neg(operand_terms[0], ty_str)
        elif isinstance(op, ExpOp):
            return Term.exp(operand_terms[0], ty_str)
        elif isinstance(op, SqrtOp):
            return Term.sqrt(operand_terms[0], ty_str)
        elif isinstance(op, TanhOp):
            return Term.tanh(operand_terms[0], ty_str)
        elif isinstance(op, PowFOp):
            return Term.pow(operand_terms[0], operand_terms[1], ty_str)
        elif isinstance(op, LogOp):
            return Term.log(operand_terms[0], ty_str)
        
        raise ValueError(f"Operation {op.name} is not supported")
    
    
    def _cmpi_to_term(self, op: CmpiOp, operand_terms: List[Term]) -> Optional[Term]:
        """Convert a CmpiOp operation to a Term based on its predicate."""
        predicate = op.predicate
        
        pred_value = cast(IntegerAttr, predicate).value.data

        ty_str = egglog.String("i1")
        
        if pred_value == 0:
            return Term.eq(operand_terms[0], operand_terms[1], ty_str)
        elif pred_value == 1:
            return Term.neq(operand_terms[0], operand_terms[1], ty_str)
        elif pred_value == 2:
            return Term.lt(operand_terms[0], operand_terms[1], ty_str)
        elif pred_value == 3:
            return Term.le(operand_terms[0], operand_terms[1], ty_str)
        elif pred_value == 4:
            return Term.gt(operand_terms[0], operand_terms[1], ty_str)
        elif pred_value == 5:
            return Term.ge(operand_terms[0], operand_terms[1], ty_str)
        elif pred_value == 6:
            return Term.lt(operand_terms[0], operand_terms[1], ty_str)
        elif pred_value == 7:
            return Term.le(operand_terms[0], operand_terms[1], ty_str)
        elif pred_value == 8:
            return Term.gt(operand_terms[0], operand_terms[1], ty_str)
        elif pred_value == 9:
            return Term.ge(operand_terms[0], operand_terms[1], ty_str)
        else:
            raise ValueError(f"Unsupported CmpiOp predicate value: {pred_value}")
        
    def _cmpf_to_term(self, op: CmpfOp, operand_terms: List[Term]) -> Optional[Term]:
        """Convert a CmpfOp operation to a Term based on its predicate."""
        predicate = op.predicate

        pred_value = cast(IntegerAttr, predicate).value.data

        ty_str = egglog.String("i1")

        if pred_value == 1 or pred_value == 7 or pred_value == 8:
            return Term.eq(operand_terms[0], operand_terms[1], ty_str)
        elif pred_value == 2 or pred_value == 9:
            return Term.gt(operand_terms[0], operand_terms[1], ty_str)
        elif pred_value == 3 or pred_value == 10:
            return Term.ge(operand_terms[0], operand_terms[1], ty_str)
        elif pred_value == 4 or pred_value == 11:
            return Term.lt(operand_terms[0], operand_terms[1], ty_str)
        elif pred_value == 5 or pred_value == 12:
            return Term.le(operand_terms[0], operand_terms[1], ty_str)
        elif pred_value == 6 or pred_value == 13 or pred_value == 14:
            return Term.neq(operand_terms[0], operand_terms[1], ty_str)
        else:
            raise ValueError(f"Unsupported CmpfOp predicate value: {pred_value}")

    def _constant_to_term(self, op: ConstantOp) -> Optional[Term]:
        """Convert a constant operation to a Term."""
        if hasattr(op, 'value'):
            value = op.value
            if hasattr(value, 'value'):
                if hasattr(value.value, 'data'):
                    raw_value = value.value.data
                    result_type = op.results[0].type if op.results else None
                    if isinstance(result_type, (Float16Type, Float32Type, Float64Type)):
                        return Term.lit(LitTerm.float(egglog.f64(float(raw_value))), xdsl_type_to_egraph_ty_string(result_type))
                    elif isinstance(result_type, IntegerType):
                        return Term.lit(LitTerm.int(egglog.i64(int(raw_value))), xdsl_type_to_egraph_ty_string(result_type))
        return None

    def _next_id(self) -> int:
        self.next_id += 1
        return self.next_id
    
    def get_id_of_term(self, term: Term) -> Optional[int]:
        if term in self.term_to_ssa and self.term_to_ssa[term] in self.ssa_to_id:
            return self.ssa_to_id[self.term_to_ssa[term]]
        return None

def xdsl_type_to_egraph_ty_string(xdsl_type) -> egglog.String:
    skyegg_ty = xdsl_type_to_skyegg_type(xdsl_type)
    if skyegg_ty is None:
        raise ValueError(f'{xdsl_type} is not a valid type!')
    return egglog.String(str(skyegg_ty))


def xdsl_type_to_skyegg_type(xdsl_type) -> Optional[DataType]:
    """Convert an xDSL type to a SkyEgg DataType."""
    if isinstance(xdsl_type, (Float16Type, Float32Type, Float64Type)):
        if isinstance(xdsl_type, Float16Type):
            return SkyEggFloatType(SkyEggFloatType.Precision.HALF)
        elif isinstance(xdsl_type, Float32Type):
            return SkyEggFloatType(SkyEggFloatType.Precision.SINGLE)
        elif isinstance(xdsl_type, Float64Type):
            return SkyEggFloatType(SkyEggFloatType.Precision.DOUBLE)
    elif isinstance(xdsl_type, IntegerType):
        width = xdsl_type.width.data
        return IntType(width=width, signed=True)
    return None


def type_string_to_xdsl_type(ty_str: str) -> Optional[Attribute]:
    if ty_str.startswith("i"):
        width = int(ty_str[1:])
        return IntegerType[width, Signedness.SIGNLESS](width)
    elif ty_str.startswith("u"):
        width = int(ty_str[1:])
        return IntegerType[width, Signedness.UNSIGNED](width)
    elif ty_str.startswith("f"):
        width = int(ty_str[1:])
        if width == 16:
            return Float16Type()
        elif width == 32:
            return Float32Type()
        elif width == 64:
            return Float64Type()
        else:
            raise ValueError(f'{ty_str} is not a valid type!')
    else:
        return None

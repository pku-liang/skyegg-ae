from __future__ import annotations
from typing import Dict, Any, Optional, List

import egglog.runtime
from egglog.runtime import RuntimeExpr
from egglog import function, PyObject
from ir import *
from term import Term, LitTerm, id_of, eclass_ty
import egglog

class Transform:
    """Transform class for converting IR Program and library patterns to Egglog Term representation within an EGraph."""
    def __init__(self, program: Optional[Program] = None, egraph: Optional[egglog.EGraph] = None, is_pattern_mode: bool = False):
        if egraph is None:
            self.egraph = egglog.EGraph(save_egglog_string=True)
        else:
            self.egraph = egraph
        self.expr2term: Dict[int, Term] = {}
        self.term2expr: Dict[Term, int] = {}
        self.is_pattern_mode = is_pattern_mode
        if is_pattern_mode:
            self.vars: List[Term] = []
            self.var_count = 0
        if program:
            self.transform(program)


    def transform(self, program: Program):
        """Transform the entire IR Program, adding its expressions to the EGraph."""
        self.program = program
        self.expr2term.clear()
        self.term2expr.clear()
        for expr in program.exprs:
            if expr.id is not None:
                self._expr_to_term_ref(expr)

    def _expr_to_term_ref(self, expr: Expr) -> Term:
        """Get or create an EGraph reference for an IR Expr."""
        if expr.id is not None and expr.id in self.expr2term:
            return self.expr2term[expr.id]
        term_structure = self.as_term(expr, self.is_pattern_mode)
        
        if expr.id is None:
            expr.id = self.program.next_id
            self.program.exprs.append(Expr())
            self.program._incr_id()
        assert expr.id is not None
        if not self.is_pattern_mode:
            name_hint = expr.name if expr.name else f"expr_{expr.id}"
            term_ref = self.egraph.let(name_hint, term_structure)
            self.egraph.register(
                egglog.set_(id_of(term_ref)).to(
                    egglog.Vec(egglog.i64(expr.id))
                )
            )
        else:
            term_ref = term_structure
        self.expr2term[expr.id] = term_ref
        self.term2expr[term_ref] = expr.id
        return term_ref

    def as_term(self, expr: Expr, is_pattern_mode: bool) -> Term:
        """Convert an IR Expr to an egglog.Term structure."""
        match expr:
            case FloatLiteral(value=v):
                return Term.lit(LitTerm.float(egglog.f64(v)), egglog.String(str(expr.dtype)))
            case IntLiteral(value=v):
                return Term.lit(LitTerm.int(egglog.i64(v)), egglog.String(str(expr.dtype)))
            case APFixedLiteral(integer=i, fractional=f):
                return Term.lit(LitTerm.apfixed(egglog.i64(i), egglog.i64(f)), egglog.String(str(expr.dtype)))
            case ComplexLiteral(real=r, imag=i):
                raise NotImplementedError("Complex type not implemented!")
            case Arg(id=id_val):
                assert id_val is not None
                if is_pattern_mode:
                    var_name =  f"var_{self.var_count}"
                    self.var_count += 1
                    var = egglog.var(var_name, Term)
                    self.vars.append(var)
                    return var
                else:
                    assert expr.id is not None
                    return Term.arg(egglog.i64(expr.id), egglog.String(str(expr.dtype)))
            case Symbol(id=id_val):
                assert id_val is not None
                return self._expr_to_term_ref(expr)
            case Neg(expr=operand_expr):
                return Term.neg(self._expr_to_term_ref(operand_expr), egglog.String(str(expr.dtype)))
            case Sqrt(expr=operand_expr):
                return Term.sqrt(self._expr_to_term_ref(operand_expr), egglog.String(str(expr.dtype)))
            case Cbrt(expr=operand_expr):
                return Term.cbrt(self._expr_to_term_ref(operand_expr), egglog.String(str(expr.dtype)))
            case Exp(expr=operand_expr):
                return Term.exp(self._expr_to_term_ref(operand_expr), egglog.String(str(expr.dtype)))
            case Log(expr=operand_expr):
                return Term.log(self._expr_to_term_ref(operand_expr), egglog.String(str(expr.dtype)))
            case Sin(expr=operand_expr):
                return Term.sin(self._expr_to_term_ref(operand_expr), egglog.String(str(expr.dtype)))
            case Cos(expr=operand_expr):
                return Term.cos(self._expr_to_term_ref(operand_expr), egglog.String(str(expr.dtype)))
            case Tan(expr=operand_expr):
                return Term.tan(self._expr_to_term_ref(operand_expr), egglog.String(str(expr.dtype)))
            case Asin(expr=operand_expr):
                return Term.asin(self._expr_to_term_ref(operand_expr), egglog.String(str(expr.dtype)))
            case Acos(expr=operand_expr):
                return Term.acos(self._expr_to_term_ref(operand_expr), egglog.String(str(expr.dtype)))
            case Atan(expr=operand_expr):
                return Term.atan(self._expr_to_term_ref(operand_expr), egglog.String(str(expr.dtype)))
            case Sinh(expr=operand_expr):
                return Term.sinh(self._expr_to_term_ref(operand_expr), egglog.String(str(expr.dtype)))
            case Cosh(expr=operand_expr):
                return Term.cosh(self._expr_to_term_ref(operand_expr), egglog.String(str(expr.dtype)))
            case Tanh(expr=operand_expr):
                return Term.tanh(self._expr_to_term_ref(operand_expr), egglog.String(str(expr.dtype)))
            case Slice_(expr=operand_expr, lo=lo, hi=hi):
                return Term.slice_(self._expr_to_term_ref(operand_expr), egglog.i64(lo), egglog.i64(hi), egglog.String(str(expr.dtype)))
            case ExtU(expr=operand_expr, bitwidth=bitwidth):
                return Term.extu(self._expr_to_term_ref(operand_expr), egglog.String(str(expr.dtype)))

            case Add(left=l, right=r):
                return Term.add(self._expr_to_term_ref(l), self._expr_to_term_ref(r), egglog.String(str(expr.dtype)))
            case Sub(left=l, right=r):
                return Term.sub(self._expr_to_term_ref(l), self._expr_to_term_ref(r), egglog.String(str(expr.dtype)))
            case Mul(left=l, right=r):
                return Term.mul(self._expr_to_term_ref(l), self._expr_to_term_ref(r), egglog.String(str(expr.dtype)))
            case Div(left=l, right=r):
                return Term.div(self._expr_to_term_ref(l), self._expr_to_term_ref(r), egglog.String(str(expr.dtype)))
            case Pow(left=l, right=r):
                return Term.pow(self._expr_to_term_ref(l), self._expr_to_term_ref(r), egglog.String(str(expr.dtype)))
            case And(left=l, right=r):
                return Term.and_(self._expr_to_term_ref(l), self._expr_to_term_ref(r), egglog.String(str(expr.dtype)))
            case Or(left=l, right=r):
                return Term.or_(self._expr_to_term_ref(l), self._expr_to_term_ref(r), egglog.String(str(expr.dtype)))
            case Xor(left=l, right=r):
                return Term.xor(self._expr_to_term_ref(l), self._expr_to_term_ref(r), egglog.String(str(expr.dtype)))
            case DShl(left=l, right=r):
                return Term.dshl(self._expr_to_term_ref(l), self._expr_to_term_ref(r), egglog.String(str(expr.dtype)))
            case DShr(left=l, right=r):
                return Term.dshr(self._expr_to_term_ref(l), self._expr_to_term_ref(r), egglog.String(str(expr.dtype)))
            case Rem(left=l, right=r):
                return Term.rem(self._expr_to_term_ref(l), self._expr_to_term_ref(r), egglog.String(str(expr.dtype)))
            case Lt(left=l, right=r):
                return Term.lt(self._expr_to_term_ref(l), self._expr_to_term_ref(r), egglog.String(str(expr.dtype)))
            case Le(left=l, right=r):
                return Term.le(self._expr_to_term_ref(l), self._expr_to_term_ref(r), egglog.String(str(expr.dtype)))
            case Gt(left=l, right=r):
                return Term.gt(self._expr_to_term_ref(l), self._expr_to_term_ref(r), egglog.String(str(expr.dtype)))
            case Ge(left=l, right=r):
                return Term.ge(self._expr_to_term_ref(l), self._expr_to_term_ref(r), egglog.String(str(expr.dtype)))
            case Eq(left=l, right=r):
                return Term.eq(self._expr_to_term_ref(l), self._expr_to_term_ref(r), egglog.String(str(expr.dtype)))
            case Neq(left=l, right=r):
                return Term.neq(self._expr_to_term_ref(l), self._expr_to_term_ref(r), egglog.String(str(expr.dtype)))
            case _:
                raise NotImplementedError(f"Expr type {type(expr).__name__} not supported in as_term's match statement ({is_pattern_mode=}).")


    def as_litterm(self, expr: Expr) -> LitTerm:
        """Helper to recursively extract a LitTerm from a literal Expr."""
        match expr:
            case FloatLiteral(value=v):
                return LitTerm.float(egglog.f64(v))
            case IntLiteral(value=v):
                return LitTerm.int(egglog.i64(v))
            case APFixedLiteral(integer=i, fractional=f):
                return LitTerm.apfixed(egglog.i64(i), egglog.i64(f))
            case ComplexLiteral(real=r, imag=i):
                raise NotImplementedError("Complex type not implemented!")
            case _:
                raise NotImplementedError(f"Cannot extract LitTerm from non-Literal Expr type {type(expr).__name__}")
        raise TypeError(f"Cannot extract LitTerm from {type(expr).__name__}")


    def lookup_expr(self, term_ref: Term) -> Optional[int]:
        """Look up the original IR Expr id from an EGraph term reference."""
        return self.term2expr.get(term_ref, None) 
    
    def lookup_term(self, expr_id: int) -> Optional[Term]:
        """Look up the EGraph term reference from an IR Expr id."""
        return self.expr2term.get(expr_id, None)
    
    def extract(self, expr_id: int) -> Term:
        """Extract an EGraph term from an IR Expr id."""
        term_ref = self.lookup_term(expr_id)
        if term_ref is None:
            raise ValueError(f"No term found for expr_id {expr_id}")
        if self.is_pattern_mode:
            return term_ref
        else:
            return self.egraph.extract(term_ref)
    
    def extract_output(self) -> Term:
        """Extract the output term from the EGraph."""
        if len(self.program.outputs) > 0:
            output_ids = self.program.outputs
        else:
            raise ValueError("No outputs specified for program")
        if len(output_ids) != 1:
            raise ValueError(f"Expected exactly one output, got {len(output_ids)}")
        else:
            return self.extract(output_ids[0])

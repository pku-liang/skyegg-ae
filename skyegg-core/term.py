from __future__ import annotations
from typing import Callable, ClassVar, List, Dict, Any, Tuple, TypedDict
import egglog
from egglog import PyObject, StringLike, rule, set_, eq, EGraph, BoolLike, union, var, Bool, ruleset, rewrite, vars_, Vec
from abc import abstractmethod

class LitTerm(egglog.Expr):
    @egglog.method(egg_fn = "Int")
    @classmethod
    def int(cls, value: egglog.i64) -> LitTerm: ...

    @egglog.method(egg_fn = "Float")
    @classmethod
    def float(cls, value: egglog.f64) -> LitTerm: ...
    
    @egglog.method(egg_fn = "APFixed")
    @classmethod
    def apfixed(cls, integer: egglog.i64, fractional: egglog.i64) -> LitTerm: ...


class Term(egglog.Expr):
    @egglog.method(egg_fn = "Lit")
    @classmethod
    def lit(cls, lit: LitTerm, type: egglog.String) -> Term: ...

    @egglog.method(egg_fn = "Arg")
    @classmethod
    def arg(cls, index: egglog.i64, type: egglog.String) -> Term: ...

    @egglog.method(egg_fn = "Impl")
    @classmethod
    def impl(cls, name: StringLike, terms: egglog.Vec[Term], type: egglog.String) -> Term: ...

    @egglog.method(egg_fn = "Neg")
    @classmethod
    def neg(cls, expr: Term, type: egglog.String) -> Term: ...
    
    @egglog.method(egg_fn = "Sqrt")
    @classmethod
    def sqrt(cls, expr: Term, type: egglog.String) -> Term: ...

    @egglog.method(egg_fn = "Cbrt")
    @classmethod
    def cbrt(cls, expr: Term, type: egglog.String) -> Term: ...

    @egglog.method(egg_fn = "Abs")
    @classmethod
    def abs(cls, expr: Term, type: egglog.String) -> Term: ...   

    @egglog.method(egg_fn = "Ceil")
    @classmethod
    def ceil(cls, expr: Term, type: egglog.String) -> Term: ...

    @egglog.method(egg_fn = "Exp")
    @classmethod
    def exp(cls, expr: Term, type: egglog.String) -> Term: ...

    @egglog.method(egg_fn = "Log")
    @classmethod
    def log(cls, expr: Term, type: egglog.String) -> Term: ...   

    @egglog.method(egg_fn = "Sin")
    @classmethod
    def sin(cls, expr: Term, type: egglog.String) -> Term: ...

    @egglog.method(egg_fn = "Cos")
    @classmethod
    def cos(cls, expr: Term, type: egglog.String) -> Term: ...

    @egglog.method(egg_fn = "Tan")
    @classmethod
    def tan(cls, expr: Term, type: egglog.String) -> Term: ...

    @egglog.method(egg_fn = "Asin")
    @classmethod
    def asin(cls, expr: Term, type: egglog.String) -> Term: ...

    @egglog.method(egg_fn = "Acos")
    @classmethod
    def acos(cls, expr: Term, type: egglog.String) -> Term: ...  

    @egglog.method(egg_fn = "Atan")
    @classmethod
    def atan(cls, expr: Term, type: egglog.String) -> Term: ...      

    @egglog.method(egg_fn = "Sinh")
    @classmethod
    def sinh(cls, expr: Term, type: egglog.String) -> Term: ...

    @egglog.method(egg_fn = "Cosh")
    @classmethod
    def cosh(cls, expr: Term, type: egglog.String) -> Term: ...

    @egglog.method(egg_fn = "Tanh")
    @classmethod
    def tanh(cls, expr: Term, type: egglog.String) -> Term: ...
    
    @egglog.method(egg_fn = "Slice_")
    @classmethod
    def slice_(cls, expr: Term, lo: egglog.i64, hi: egglog.i64, type: egglog.String) -> Term: ...

    @egglog.method(egg_fn = "Add")
    @classmethod
    def add(cls, expr: Term, other: Term, type: egglog.String) -> Term: ...

    @egglog.method(egg_fn = "Sub")
    @classmethod
    def sub(cls, expr: Term, other: Term, type: egglog.String) -> Term: ...

    @egglog.method(egg_fn = "Mul")
    @classmethod
    def mul(cls, expr: Term, other: Term, type: egglog.String) -> Term: ...

    @egglog.method(egg_fn = "Div")
    @classmethod
    def div(cls, expr: Term, other: Term, type: egglog.String) -> Term: ...

    @egglog.method(egg_fn = "Pow")
    @classmethod
    def pow(cls, expr: Term, other: Term, type: egglog.String) -> Term: ...
    
    @egglog.method(egg_fn = "Rem")
    @classmethod
    def rem(cls, expr: Term, other: Term, type: egglog.String) -> Term: ...
    
    @egglog.method(egg_fn = "And")
    @classmethod
    def and_(cls, expr: Term, other: Term, type: egglog.String) -> Term: ...
    
    @egglog.method(egg_fn = "Xor")
    @classmethod
    def xor(cls, expr: Term, other: Term, type: egglog.String) -> Term: ...
    
    @egglog.method(egg_fn = "Or")
    @classmethod
    def or_(cls, expr: Term, other: Term, type: egglog.String) -> Term: ...
    
    @egglog.method(egg_fn = "DShl")
    @classmethod
    def dshl(cls, expr: Term, other: Term, type: egglog.String) -> Term: ...
    
    @egglog.method(egg_fn = "DShr")
    @classmethod
    def dshr(cls, expr: Term, other: Term, type: egglog.String) -> Term: ...
    
    @egglog.method(egg_fn = "Lt")
    @classmethod
    def lt(cls, expr: Term, other: Term, type: egglog.String) -> Term: ...
    
    @egglog.method(egg_fn = "Le")
    @classmethod
    def le(cls, expr: Term, other: Term, type: egglog.String) -> Term: ...
    
    @egglog.method(egg_fn = "Gt")
    @classmethod
    def gt(cls, expr: Term, other: Term, type: egglog.String) -> Term: ...
    
    @egglog.method(egg_fn = "Ge")
    @classmethod
    def ge(cls, expr: Term, other: Term, type: egglog.String) -> Term: ...
    
    @egglog.method(egg_fn = "Eq")
    @classmethod
    def eq(cls, expr: Term, other: Term, type: egglog.String) -> Term: ...
    
    @egglog.method(egg_fn = "Neq")
    @classmethod
    def neq(cls, expr: Term, other: Term, type: egglog.String) -> Term: ...

    @egglog.method(egg_fn = "ExtU")
    @classmethod
    def extu(cls, expr: Term, type: egglog.String) -> Term: ...

@egglog.function(egg_fn="id_of", merge=lambda old, new: old.append(new))
def id_of(term: Term) -> egglog.Vec[egglog.i64]: ...

@egglog.function
def eclass_ty(t: Term) -> egglog.String:
    ...

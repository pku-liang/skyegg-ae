from __future__ import annotations
from abc import abstractmethod
from typing import Any, Callable, Dict, List, Type, TypeVar, Union, TYPE_CHECKING, Optional, cast
from dataclasses import dataclass, make_dataclass
import warnings
from datatype import *

def unwrap(x: Optional[int]) -> int:
    if x is None:
        raise ValueError("Cannot unwrap None")
    return x

class Program:
    """A program is a collection of expressions."""
    exprs: List[Expr]
    next_id: int = 0
    args: List[int] = []
    outputs: List[int] = []
    
    def __init__(self, outputs: List[int] = []) -> None:
        self.exprs = []
        self.next_id = 0
        self.outputs = outputs

    def _incr_id(self) -> None:
        self.next_id += 1

    def _next_id(self) -> int:
        """Get the next unique id."""
        return self.next_id
    
    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, Program):
            return False
        return self.exprs == other.exprs
    
    def _type_of(self, idx: int) -> Optional[DataType]:
        """Get the type of the expression with the given id."""
        return self.exprs[idx].dtype
    
    def _insert(self, idx: int, expr: Expr):
        """Insert an expression at the given index."""
        if self.next_id <= idx:
            while self.next_id < idx:
                self.exprs.append(Expr())
                self._incr_id()
            self.exprs.append(expr)
            self._incr_id()
        else:
            self.exprs[idx] = expr
    
    def register(self, expr: Expr, name: Optional[str] = None, dtype: Optional[DataType] = None) -> Expr:
        """Add an expression to the program."""
        if expr.id is not None:
            return expr.as_symbol()
        
        expr.map_operands(lambda x: self.register(x))
            
        expr.id = self._next_id()
        if name is not None:
            expr = expr.named(name)
        if dtype is not None:
            expr = expr.typed(dtype)
        self.exprs.append(expr)
        self._incr_id()
        return expr.as_symbol()

    def arg_raw(self) -> Expr:
        expr = self.register(Arg(), dtype=None, name=None)
        self.args.append(unwrap(expr.id))
        return expr

    def arg(self, dtype: DataType, name: Optional[str] = None) -> Expr:
        """Add an argument to the program."""
        expr = self.register(Arg(), dtype=dtype, name=name)
        self.args.append(unwrap(expr.id))
        return expr

    def set_output(self, exprs: List[Expr]) -> None:
        """Set the outputs of the program."""
        self.outputs = [unwrap(expr.id) for expr in exprs]

    def query_type(self, id: int) -> Optional[DataType]:
        """Query the type of the expression with the given id."""
        return self.exprs[id].dtype

    def type_inference(self) -> None:
        """Conduct type inference on the program."""
        for expr in self.exprs:
            expr.type_inference(self)

    def __str__(self) -> str:
        body = "\n".join([str(expr) for expr in self.exprs])
        output = "" if len(self.outputs) == 0 else f"->({', '.join(['%'+str(id) for id in self.outputs])})"
        return f"(program\n{body}\n){output}"


UNARY_OPERATIONS = { 
    'Neg': 'Negation operation.',
    'Sqrt': 'Square root operation.',
    'Cbrt': 'Cube root operation.',
    'Abs': 'Absolute value operation.',
    'Ceil': 'Ceiling operation.',
    'Exp': 'Exponential operation.',
    'Log': 'Logarithm operation.',
    'Sin': 'Sine operation.',
    'Cos': 'Cosine operation.',
    'Tan': 'Tangent operation.',
    'Asin': 'Arc sine operation.',
    'Acos': 'Arc cosine operation.',
    'Atan': 'Arc tangent operation.',
    'Sinh': 'Hyperbolic sine operation.',
    'Cosh': 'Hyperbolic cosine operation.',
    'Tanh': 'Hyperbolic tangent operation.',
    'Slice_': {
        'attr': [('lo', 'int'), ('hi', 'int')],
        'doc': 'Slice operation.'
    },
    'ExtU': {
        'attr': [('bitwidth', 'int')],
        'doc': 'Unsigned extension operation'
    }
}

BINARY_OPERATIONS = {
    'Add': 'Addition operation.',
    'Sub': 'Subtraction operation.',
    'Mul': 'Multiplication operation.',
    'Div': 'Division operation.',
    'Pow': 'Power operation.',
    'And': 'Logical AND operation.',
    'Or': 'Logical OR operation.',
    'Xor': 'Logical XOR operation.',
    'DShl': 'Dynamic left shift operation.',
    'DShr': 'Dynamic right shift operation.',
    'Rem': 'Remainder operation.',
    'Lt': 'Less than comparison operation.',
    'Le': 'Less than or equal comparison operation.',
    'Gt': 'Greater than comparison operation.',
    'Ge': 'Greater than or equal comparison operation.',
    'Eq': 'Equality comparison operation.',
    'Neq': 'Not equal comparison operation.'
}

def type_inference(op: Expr, id: int, operands: List[Expr], program: Program) -> Optional[DataType]:
    opname = op.opname()
    match opname:
        case 'Arg' | 'Literal':
            return None
        case 'Symbol':
            return program.query_type(id)
        case 'Add' | 'Sub' | 'Mul' | 'Div' | 'Pow' | 'And' | 'Or' | 'Xor' | 'DShr' | 'DShl' | 'Rem':
            if len(operands) != 2:
                raise ValueError(f"Binary operation {opname} must have 2 operands")
            left = operands[0]
            right = operands[1]
            left.type_inference(program)
            right.type_inference(program)
            if left.dtype is None or right.dtype is None:
                return None
            if left.dtype != right.dtype:
                raise ValueError(f"Binary operation {opname} must have operands with the same type")
            return left.dtype
        case 'Exp' | 'Log' | 'Sqrt' | 'Neg':
            if len(operands) != 1:
                raise ValueError(f"Unary operation {opname} must have 1 operand")
            op = operands[0]
            op.type_inference(program)
            return op.dtype
        case 'Lt' | 'Le' | 'Gt' | 'Ge' | 'Eq' | 'Neq':
            if len(operands) != 2:
                raise ValueError(f"Compare operation {opname} must have 2 operands")
            left = operands[0]
            right = operands[1]
            left.type_inference(program)
            right.type_inference(program)
            if left.dtype is None or right.dtype is None:
                return None
            if left.dtype != right.dtype:
                raise ValueError(f"Compare operation {opname} must have operands with the same type")
            return IntType(1, True)
        case 'ExtU':
            if len(operands) != 1:
                raise ValueError(f"ExtU operation must have 1 operands")
            expr = operands[0]
            expr.type_inference(program)
            if expr.dtype is None:
                return None
            return IntType(cast(ExtU, op).bitwidth, True)
        case _:
            raise ValueError(f"Unimplemented type inference for {opname}")
    

class Expr:
    """Expr is a base class for all expressions."""

    dtype: Optional[DataType]
    id: Optional[int]
    name: Optional[str]

    def __init__(self) -> None:
        self.id = None
        self.name = None
        self.dtype = None
    
    def copy(self, that: Expr) -> Expr:
        self.id = that.id
        self.name = that.name
        self.dtype = that.dtype
        return self

    def __add__(self, other: Expr) -> Expr:
        return Add(self, as_expr(other))

    def __radd__(self, other: Expr) -> Expr:
        return Add(as_expr(other), self)

    def __mul__(self, other: Expr) -> Expr:
        return Mul(self, as_expr(other))

    def __rmul__(self, other: Expr) -> Expr:
        return Mul(as_expr(other), self)

    def __truediv__(self, other: Expr) -> Expr:
        return Div(self, as_expr(other))

    def __rtruediv__(self, other: Expr) -> Expr:
        return Div(as_expr(other), self)

    def __sub__(self, other: Expr) -> Expr:
        return Sub(self, as_expr(other))

    def __rsub__(self, other: Expr) -> Expr:
        return Sub(as_expr(other), self)

    def __pow__(self, other: Expr) -> Expr:
        return Pow(self, as_expr(other))

    def __neg__(self) -> Expr:
        return Neg(self)
    
    def __lt__(self, other: Expr) -> Expr:
        return Lt(self, as_expr(other))
    
    def __le__(self, other: Expr) -> Expr:
        return Le(self, as_expr(other))
    
    def __gt__(self, other: Expr) -> Expr:
        return Gt(self, as_expr(other))
    
    def __ge__(self, other: Expr) -> Expr:
        return Ge(self, as_expr(other))
    
    def __eq__(self, other: Expr) -> Expr:
        return Eq(self, as_expr(other))
    
    def __ne__(self, other: Expr) -> Expr:
        return Neq(self, as_expr(other))
    
    def __getitem__(self, key: slice) -> Expr:
        if key.start is None or key.stop is None or key.step is not None:
            raise ValueError("Slice must be [lo, hi]")
        return Slice_(self, key.start, key.stop)
    
    def __str__(self) -> str:
        raise NotImplementedError("__str__ must be implemented by subclasses")

    def opname(self) -> str:
        raise NotImplementedError("opname must be implemented by subclasses")

    def named(self, name: str) -> Expr:
        self.name = name
        return self

    def typed(self, dtype: DataType) -> Expr:
        self.dtype = dtype
        return self

    def ided(self, id: int) -> Expr:
        self.id = id
        return self

    def with_(self, name: Optional[str] = None, dtype: Optional[DataType] = None, id: Optional[int] = None) -> Expr:
        if name is not None:
            self.name = name
        if dtype is not None:
            self.dtype = dtype
        if id is not None:
            self.id = id
        return self
    
    def operands(self) -> List[Expr]:
        raise NotImplementedError("operands must be implemented by subclasses")

    def map_operands(self, f: Callable[[Expr], Expr]):
        """Map every operand of the expression to a new expression."""
        for operand in self.operands():
            operand = f(operand)

    def type_inference(self, program: Program):
        if self.dtype is None:
            origin_type = program._type_of(unwrap(self.id))
            if origin_type is None:
                self.dtype = type_inference(self, unwrap(self.id), self.operands(), program)
                program._insert(unwrap(self.id), self)
            else:
                self.dtype = origin_type
            if self.dtype is None:
                raise ValueError(f"Cannot infer type for {self}")
    
    def as_symbol(self) -> Expr:
        """Return a new symbol with the same id, name, and dtype."""
        return Symbol().copy(self)

    def expr_str(self, inner: str = "") -> str:
        """Get the string representation of the expression."""
        if self.dtype is not None:
            dtype_str = f":{self.dtype}"
        else:
            dtype_str = ":_"
        if self.id is None:
            id_name = ""
        else:
            id_name = f"%{self.id}"
            if self.name is not None:
                id_name += f"[{self.name}{dtype_str}]"
            else:
                id_name += f"[_{dtype_str}]"
        if inner != "" and id_name != "":
            inner = f" {inner}"
        return f"{inner}" if id_name == "" else f"({id_name}{inner})"

@dataclass
class Deleted(Expr):
    """Deleted expression."""
    def __post_init__(self):
        Expr.__init__(self)
    
    def __str__(self) -> str:
        return self.expr_str(f"deleted")
    
    def operands(self) -> List[Expr]:
        return []
    
    def opname(self) -> str:
        return "Deleted"

@dataclass
class Impl(Expr):
    """Implementation."""
    impl_name: str
    args: List[Expr]

    def __post_init__(self):
        Expr.__init__(self)
    
    def __str__(self) -> str:
        args_str = " ".join([str(arg) for arg in self.args])
        return self.expr_str(f"impl[{self.impl_name}] {args_str}")
    
    def operands(self) -> List[Expr]:
        return self.args
    
    def opname(self) -> str:
        return f"impl[{self.impl_name}]"


@dataclass
class Arg(Expr):
    """Argument."""
    def __post_init__(self):
        Expr.__init__(self)
    
    def __str__(self) -> str:
        return self.expr_str(f"arg")
    
    def operands(self) -> List[Expr]:
        return []
    
    def opname(self) -> str:
        return "Arg"

@dataclass
class Literal(Expr):
    """Literal is a base class for all literal expressions: - FloatLiteral - IntLiteral - APFixedLiteral - ComplexLiteral."""
    def __post_init__(self):
        Expr.__init__(self)
    
    def operands(self) -> List[Expr]:
        return []
    
    def opname(self) -> str:
        return "Literal"
    
    def __str__(self) -> str:
        return super().expr_str("lit")

@dataclass
class FloatLiteral(Literal):
    """Float literal expression."""
    value: float

    def __str__(self) -> str:
        return super().expr_str(f"{self.value}:{self.dtype}")

def float_lit(value: float, dtype: FloatType) -> FloatLiteral:
    lit = FloatLiteral(value)
    lit.dtype = dtype
    return lit

@dataclass
class IntLiteral(Literal):
    """Integer literal expression."""
    value: int

    def __str__(self) -> str:
        return self.expr_str(f"{self.value}:{self.dtype}")

def int_lit(value: int, dtype: IntType) -> IntLiteral:
    lit = IntLiteral(value)
    lit.dtype = dtype
    return lit

@dataclass
class APFixedLiteral(Literal):
    """APFixed literal expression."""
    integer: int
    fractional: int

    def __str__(self) -> str:
        return self.expr_str(f"{self.integer}.{self.fractional}:{self.dtype}")

def ap_fixed_lit(integer: int, fractional: int, dtype: APFixedType) -> APFixedLiteral:
    lit = APFixedLiteral(integer, fractional)
    lit.dtype = dtype
    return lit

@dataclass
class ComplexLiteral(Literal):
    """Complex literal expression."""
    real: Literal
    imag: Literal

    def __str__(self) -> str:
        return self.expr_str(f"(complex {self.real} {self.imag})")

def complex_lit(real: Literal, imag: Literal) -> ComplexLiteral:
    raise NotImplementedError("Complex not implemented!")


@dataclass
class UnaryOp(Expr):
    """UnaryOp is a base class for all unary operations: - Neg - Sqrt - Cbrt - Abs - Ceil - Exp - Log - Sin - Cos - Tan - Asin - Acos - Atan - Sinh - Cosh - Tanh - Slice[Lo,Hi]."""
    def __post_init__(self):
        Expr.__init__(self)

@dataclass
class BinaryOp(Expr):
    """BinaryOp is a base class for all binary operations: - Add - Sub - Mul - Div - Pow."""
    def __post_init__(self):
        Expr.__init__(self)


for op_name, value in UNARY_OPERATIONS.items():
    match value:
        case str():
            doc = value
            fields = [('expr', 'Expr')]
        case dict():
            doc = value['doc']
            fields = [('expr', 'Expr')] + value['attr']
        case _:
            raise ValueError(f"Invalid value for {op_name}: {value}")
    globals()[op_name] = make_dataclass(
        op_name,
        fields=fields,
        bases=(UnaryOp, Expr),
        frozen=False,
        namespace={'__doc__': doc}
    )

for op_name, value in BINARY_OPERATIONS.items():
    match value:
        case str():
            doc = value
        case dict():
            doc = value['doc']
        case _:
            raise ValueError(f"Invalid value for {op_name}: {value}")
    globals()[op_name] = make_dataclass(
        op_name,
        fields=[('left', 'Expr'), ('right', 'Expr')],
        bases=(BinaryOp, Expr),
        frozen=False,
        namespace={'__doc__': doc}
    )
    

for op_name, value in UNARY_OPERATIONS.items():
    op_class = globals()[op_name]
    def make_unary_str(op_name=op_name, attrs=[]):
        def __str__(self):
            attr_str = " ".join([f'{getattr(self, attr[0])}' for attr in attrs])
            attr_str = f'[{attr_str}]' if attr_str else ''
            return self.expr_str(f"({op_name.lower()}{attr_str} {self.expr})")
        return __str__
    def make_unary_operands(op_name=op_name):
        def operands(self):
            return [getattr(self, "expr")]
        return operands
    def make_unary_map_operands(op_name=op_name):
        def map_operands(self, f: Callable[[Expr], Expr]):
            self.expr = f(self.expr)
        return map_operands
    def make_unary_opname(op_name=op_name):
        def opname(self):
            return op_name
        return opname
    match value:
        case dict():
            attrs = value['attr']
        case _:
            attrs = []
    setattr(op_class, "__str__", make_unary_str(op_name, attrs))
    setattr(op_class, "operands", make_unary_operands(op_name))
    setattr(op_class, "map_operands", make_unary_map_operands(op_name))
    setattr(op_class, "opname", make_unary_opname(op_name))

for op_name, value in BINARY_OPERATIONS.items() :
    op_class = globals()[op_name]
    def make_binary_str(op_name=op_name, attrs=[]):
        def __str__(self):
            attr_str = " ".join([f'{getattr(self, attr)}' for attr in attrs])
            attr_str = f'[{attr_str}]' if attr_str else ''
            return self.expr_str(f"({op_name.lower()}{attr_str} {self.left} {self.right})")
        return __str__
    def make_binary_operands(op_name=op_name):
        def operands(self):
            return [getattr(self, "left"), getattr(self, "right")]
        return operands
    def make_binary_map_operands(op_name=op_name):
        def map_operands(self, f: Callable[[Expr], Expr]):
            self.left = f(self.left)
            self.right = f(self.right)
        return map_operands
    def make_binary_opname(op_name=op_name):
        def opname(self):
            return op_name
        return opname
    match value:
        case dict():
            attrs = value['attr']
        case _:
            attrs = []
    setattr(op_class, "__str__", make_binary_str(op_name, attrs))
    setattr(op_class, "operands", make_binary_operands(op_name))
    setattr(op_class, "map_operands", make_binary_map_operands(op_name))
    setattr(op_class, "opname", make_binary_opname(op_name))

for op_name, value in UNARY_OPERATIONS.items():
    def make_unary_helper(op_name=op_name, attrs=[]):
        def helper(x: Union[Expr, float, int], *attrs) -> Expr:
            """Create a {op_name} operation."""
            return globals()[op_name](as_expr(x), *attrs)
        helper.__name__ = op_name.lower()
        helper.__doc__ = f"Create a {op_name} operation."
        return helper
    match value:
        case dict():
            attrs = [attr[0] for attr in value['attr']]
        case _:
            attrs = []
    globals()[op_name.lower()] = make_unary_helper(op_name, attrs)

for op_name, value in BINARY_OPERATIONS.items():
    def make_binary_helper(op_name=op_name, attrs=[]):
        def helper(left: Union[Expr, float, int], right: Union[Expr, float, int]) -> Expr:
            """Create a {op_name} operation."""
            return globals()[op_name](as_expr(left), as_expr(right), *attrs)
        helper.__name__ = op_name.lower()
        helper.__doc__ = f"Create a {op_name} operation."
        return helper
    match value:
        case dict():
            attrs = [attr[0] for attr in value['attr']]
        case _:
            attrs = []
    globals()[op_name.lower()] = make_binary_helper(op_name, attrs)


@dataclass
class Symbol(Expr):
    """Variable."""
    def __post_init__(self):
        Expr.__init__(self)

    def __str__(self) -> str:
        return self.expr_str("")
    
    def operands(self) -> List[Expr]:
        return []

    def opname(self) -> str:
        return "Symbol"


def as_expr(x: Union[Expr, float, int]) -> Expr:
    """Convert a value to an Expr."""
    if isinstance(x, Expr):
        return x
    if isinstance(x, float):
        warnings.warn(f"Converting float to Expr with default dtype {FloatType(FloatType.Precision.DOUBLE)}", UserWarning)
        return float_lit(x, FloatType(FloatType.Precision.DOUBLE))
    if isinstance(x, int):
        warnings.warn(f"Converting int to Expr with default dtype {IntType(32, False)}", UserWarning)
        return int_lit(x, IntType(32, False))
    raise TypeError(f"Cannot convert {type(x)} to Expr")


if TYPE_CHECKING:

    @dataclass
    class Add(Expr):
        left: Expr
        right: Expr
        def __init__(self, left: Expr, right: Expr) -> None: ...
    
    @dataclass
    class Sub(Expr):
        left: Expr
        right: Expr
        def __init__(self, left: Expr, right: Expr) -> None: ...
    
    @dataclass
    class Mul(Expr):
        left: Expr
        right: Expr
        def __init__(self, left: Expr, right: Expr) -> None: ...
    
    @dataclass
    class Div(Expr):
        left: Expr
        right: Expr
        def __init__(self, left: Expr, right: Expr) -> None: ...
    
    @dataclass
    class Pow(Expr):
        left: Expr
        right: Expr
        def __init__(self, left: Expr, right: Expr) -> None: ...
    
    @dataclass
    class Neg(Expr):
        expr: Expr
        def __init__(self, expr: Expr) -> None: ...
    
    @dataclass
    class Sqrt(Expr):
        expr: Expr
        def __init__(self, expr: Expr) -> None: ...
    
    @dataclass
    class Cbrt(Expr):
        expr: Expr
        def __init__(self, expr: Expr) -> None: ...
    
    @dataclass
    class Exp(Expr):
        expr: Expr
        def __init__(self, expr: Expr) -> None: ... 
    
    @dataclass
    class Log(Expr):
        expr: Expr
        def __init__(self, expr: Expr) -> None: ...
    
    @dataclass
    class Sin(Expr):
        expr: Expr
        def __init__(self, expr: Expr) -> None: ...
    
    @dataclass
    class Cos(Expr):
        expr: Expr
        def __init__(self, expr: Expr) -> None: ...
    
    @dataclass
    class Tan(Expr):
        expr: Expr
        def __init__(self, expr: Expr) -> None: ...
    
    @dataclass
    class Asin(Expr):
        expr: Expr
        def __init__(self, expr: Expr) -> None: ...
    
    @dataclass
    class Acos(Expr):
        expr: Expr
        def __init__(self, expr: Expr) -> None: ...
    
    @dataclass
    class Atan(Expr):
        expr: Expr
        def __init__(self, expr: Expr) -> None: ...
    
    @dataclass
    class Sinh(Expr):
        expr: Expr
        def __init__(self, expr: Expr) -> None: ... 
    
    @dataclass
    class Cosh(Expr):
        expr: Expr
        def __init__(self, expr: Expr) -> None: ...
    
    @dataclass 
    class Tanh(Expr):
        expr: Expr
        def __init__(self, expr: Expr) -> None: ...
    
    @dataclass
    class Slice_(Expr):
        expr: Expr
        lo: int
        hi: int
        def __init__(self, expr: Expr, lo: int, hi: int) -> None: ...

    @dataclass
    class And(Expr):
        left: Expr
        right: Expr
        def __init__(self, left: Expr, right: Expr) -> None: ...

    @dataclass
    class Or(Expr):
        left: Expr
        right: Expr
        def __init__(self, left: Expr, right: Expr) -> None: ...
        
    @dataclass
    class Xor(Expr):
        left: Expr
        right: Expr
        def __init__(self, left: Expr, right: Expr) -> None: ...
        
    @dataclass
    class DShl(Expr):
        left: Expr
        right: Expr
        def __init__(self, left: Expr, right: Expr) -> None: ...

    @dataclass
    class DShr(Expr):
        left: Expr
        right: Expr
        def __init__(self, left: Expr, right: Expr) -> None: ...
        
    @dataclass
    class Rem(Expr):
        left: Expr
        right: Expr
        def __init__(self, left: Expr, right: Expr) -> None: ...
    
    @dataclass
    class Lt(Expr):
        left: Expr
        right: Expr
        def __init__(self, left: Expr, right: Expr) -> None: ...
    
    @dataclass
    class Le(Expr):
        left: Expr
        right: Expr
        def __init__(self, left: Expr, right: Expr) -> None: ...
    
    @dataclass
    class Gt(Expr):
        left: Expr
        right: Expr
        def __init__(self, left: Expr, right: Expr) -> None: ...
    
    @dataclass
    class Ge(Expr):
        left: Expr
        right: Expr
        def __init__(self, left: Expr, right: Expr) -> None: ...
    
    @dataclass
    class Eq(Expr):
        left: Expr
        right: Expr
        def __init__(self, left: Expr, right: Expr) -> None: ...
    
    @dataclass
    class Neq(Expr):
        left: Expr
        right: Expr
        def __init__(self, left: Expr, right: Expr) -> None: ...

    @dataclass
    class ExtU(Expr):
        expr: Expr
        bitwidth: int
        def __init__(self, expr: Expr, bitwidth: int) -> None: ...


    def add(self, left: Expr, right: Expr) -> Expr: ...
    def sub(self, left: Expr, right: Expr) -> Expr: ...
    def mul(self, left: Expr, right: Expr) -> Expr: ...
    def div(self, left: Expr, right: Expr) -> Expr: ...
    def pow(self, left: Expr, right: Expr) -> Expr: ...
    def neg(self, expr: Expr) -> Expr: ...
    def sqrt(self, expr: Expr) -> Expr: ...
    def cbrt(self, expr: Expr) -> Expr: ...
    def exp(self, expr: Expr) -> Expr: ...
    def log(self, expr: Expr) -> Expr: ...
    def sin(self, expr: Expr) -> Expr: ...
    def cos(self, expr: Expr) -> Expr: ...
    def tan(self, expr: Expr) -> Expr: ... 
    def asin(self, expr: Expr) -> Expr: ...
    def acos(self, expr: Expr) -> Expr: ...
    def atan(self, expr: Expr) -> Expr: ...
    def sinh(self, expr: Expr) -> Expr: ...
    def cosh(self, expr: Expr) -> Expr: ...
    def tanh(self, expr: Expr) -> Expr: ...
    def slice_(self, expr: Expr, lo: int, hi: int) -> Expr: ...
    def and_(self, left: Expr, right: Expr) -> Expr: ...
    def or_(self, left: Expr, right: Expr) -> Expr: ...
    def xor(self, left: Expr, right: Expr) -> Expr: ...
    def dshl(self, left: Expr, right: Expr) -> Expr: ...
    def dshr(self, left: Expr, right: Expr) -> Expr: ...
    def rem(self, left: Expr, right: Expr) -> Expr: ...
    def lt(self, left: Expr, right: Expr) -> Expr: ...
    def le(self, left: Expr, right: Expr) -> Expr: ...
    def gt(self, left: Expr, right: Expr) -> Expr: ...
    def ge(self, left: Expr, right: Expr) -> Expr: ...
    def eq(self, left: Expr, right: Expr) -> Expr: ...
    def neq(self, left: Expr, right: Expr) -> Expr: ...
    def extu(self, expr: Expr, bitwidth: int) -> Expr: ...
    

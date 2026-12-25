from debug import DebugMode, dbg_print
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, TypeVar, cast, Union

from datatype import DataType, IntType, FloatType
from functools import reduce
from ir import Program, int_lit, float_lit, Add, Sub, Mul, Div, And, Or, Xor, Neg, DShl, DShr, Rem, Lt, Le, Gt, Ge, Eq, Neq, Exp, Log, Sqrt, ExtU
from transform import Transform
from term import Term, eclass_ty
from collections import deque
import itertools
import egglog
import sympy

import csv
import os

FP_MIN_CYCLE_EPSILON = 1e-2

T = TypeVar('T')
def unwrap_or_zero(x: Optional[T]) -> T:
    return x if x is not None else cast(T, 0)

def unwrap(x: Optional[T]) -> T:
    return x if x is not None else cast(T, 0)

@dataclass(frozen=True)
class SchedAttr:
    """Scheduling attributes for a library."""

    name: str
    resources: Dict[str, int]
    latency: int
    minimum_cycle: float
    incoming_delay: List[float]
    outgoing_delay: float

FAKE_LIB_ATTR: SchedAttr = SchedAttr(
        name="fake",
        resources={},
        latency=0,
        minimum_cycle=0.0,
        incoming_delay=[0.0],
        outgoing_delay=0.0,
    )

@dataclass
class Lib:
    """A implementation library: - pattern: describe the functionality of the implmentation - resources: describe the resources required by the implementation, for example, {"DSP48E2": 1} means the implementation requires 1 DSP48E2."""

    name: str
    pattern: Any
    sched_attr: List[SchedAttr]

    def as_rewrite_rule(self) -> egglog.RewriteOrRule:
        self.pattern.type_inference()
        transform = Transform(self.pattern, is_pattern_mode=True)
        lhs = transform.extract_output()
        variables = transform.vars
        output_ty = self.pattern.query_type(self.pattern.outputs[0])
        rhs = Term.impl(self.name, egglog.Vec(*variables), egglog.String(str(output_ty)))
        r = egglog.var('r', Term)
        conditions = [egglog.eq(r).to(lhs)]

        for id, var in enumerate(variables):
            expect_ty = self.pattern.query_type(self.pattern.args[id])
            fact = egglog.eq(eclass_ty(var)).to(egglog.String(str(expect_ty)))
            conditions.append(fact)
        
        return egglog.rule(*conditions).then(
            egglog.union(r).with_(rhs)
        )

    def attrs(self) -> List[SchedAttr]:
        assert self.sched_attr is not None
        return self.sched_attr
        
    def __str__(self) -> str:
        return f"{self.as_rewrite_rule()}"

FAKE_LIB = Lib(name="FAKE_LIB", pattern=None, sched_attr=[FAKE_LIB_ATTR])

def sched_attr_meets_target(target_clk_period: float, sched_attr: SchedAttr, platform: str = "xilinx") -> bool:
    minimum_clk_requirements = max(
        sched_attr.minimum_cycle,
        *sched_attr.incoming_delay,
        sched_attr.outgoing_delay,
    )
    comb_margin = 0.0 if platform == "altera" else 0.65
    return minimum_clk_requirements <= target_clk_period * 0.95 and (
        sched_attr.latency != 0 or minimum_clk_requirements + comb_margin <= target_clk_period
    )

class LibManager:
    """Maintain a set of libraries to be used by the synthesizer."""

    libs: List[Lib]
    name_to_id: Dict[str, int]
    target_clk_period: float
    conservative_mode: bool
    platform: str

    def __init__(self, target_clk_period: float, conservative_mode: bool = False, platform: str = "xilinx"):
        self.libs = []
        self.name_to_id = {}
        self.target_clk_period = target_clk_period
        self.conservative_mode = conservative_mode
        self.platform = platform

    def register(self, lib: Lib):
        if lib.name in self.name_to_id:
            raise ValueError(f"Library name {lib.name} is already registered.")
        
        sched_attr_queue: deque[SchedAttr] = deque()

        def chaining_delay(sched_attr: SchedAttr) -> float:
            return max(sched_attr.incoming_delay) + sched_attr.latency * self.target_clk_period + sched_attr.outgoing_delay

        for sched_attr in lib.sched_attr:
            if sched_attr_meets_target(self.target_clk_period, sched_attr, self.platform):
                while not len(sched_attr_queue) == 0:
                    last = sched_attr_queue.pop()
                    if chaining_delay(sched_attr) > chaining_delay(last):
                        sched_attr_queue.append(last)
                        break
                sched_attr_queue.append(sched_attr)
            else:
                pass
        
        if len(sched_attr_queue) == 0:
            raise ValueError(f"No sched_attr available for library {lib.name}")

        lib.sched_attr = list(sched_attr_queue)
    
        self.libs.append(lib)
        self.name_to_id[lib.name] = len(self.libs) - 1

    def get_lib(self, name: str) -> Lib:
        if name not in self.name_to_id:
            assert name == "arg" or name == "lit"
            return FAKE_LIB
        return self.libs[self.name_to_id[name]]
    
    def rules(self) -> List[egglog.RewriteOrRule]:
        return [lib.as_rewrite_rule() for lib in self.libs]
    
    def ruleset(self) -> egglog.Ruleset:
        ruleset = egglog.ruleset(None)
        for lib in self.libs:
            rewrite_rule = lib.as_rewrite_rule()
            ruleset.append(rewrite_rule)
        return ruleset
    
    def __str__(self) -> str:
        return "\n".join([str(lib) for lib in self.libs])

class DSP48Configuration:
    INMODE2: bool
    INMODE3: bool
    PREADDSEL: str
    AMULTSEL: str
    BMULTSEL: str
    OPMODE8_7: int
    OPMODE6_4: int
    OPMODE3_2: int
    OPMODE1_0: int

    ALUMODE: int

    def __init__(
        self,
        INMODE2: bool = False,
        INMODE3: bool = False,
        PREADDSEL: str = 'A',
        AMULTSEL: str = 'A',
        BMULTSEL: str = 'B',
        OPMODE8_7: int = 3,
        OPMODE6_4: int = 3,
        OPMODE3_2: int = 1,
        OPMODE1_0: int = 1,
        ALUMODE: int = 0
    ):
        """Initialize DSP48 configuration with default values for multiply-add."""
        self.INMODE2 = INMODE2
        self.INMODE3 = INMODE3
        self.PREADDSEL = PREADDSEL
        self.AMULTSEL = AMULTSEL
        self.BMULTSEL = BMULTSEL
        self.OPMODE8_7 = OPMODE8_7
        self.OPMODE6_4 = OPMODE6_4
        self.OPMODE3_2 = OPMODE3_2
        self.OPMODE1_0 = OPMODE1_0
        self.ALUMODE = ALUMODE

    @property
    def uses_ad_path(self) -> bool:
        return self.AMULTSEL == "AD" or self.BMULTSEL == "AD"

    @property
    def uses_d_input(self) -> bool:
        return self.uses_ad_path and self.INMODE2

    def is_valid(self):
        return (
            self.PREADDSEL in {'A', 'B'} and
            self.AMULTSEL in {'A', 'AD'} and
            self.BMULTSEL in {'B', 'AD'} and
            self.OPMODE8_7 in {0, 3} and
            self.OPMODE6_4 in range(7) and
            self.OPMODE3_2 in {0, 1, 2, 3} and
            self.OPMODE1_0 in {0, 1, 2, 3} and
            self.ALUMODE in {0, 1, 2, 3} and
            not (self.OPMODE6_4 == 4 and 
                (self.OPMODE8_7 != 0 or 
                 self.OPMODE3_2 != 2 or 
                 self.OPMODE1_0 != 0)) and 
            not ((self.OPMODE3_2 == 1 or self.OPMODE1_0 == 1) and 
            not (self.OPMODE3_2 == 1 and self.OPMODE1_0 == 1))
        )
    
    def is_valid_simple(self):
        return (
            self.is_valid() and
            self.OPMODE8_7 in {0, 3} and
            self.OPMODE6_4 in {0, 3} and
            self.OPMODE3_2 in {0, 1, 3} and
            self.OPMODE1_0 in {0, 1}
        )

    def preadder(self, A, B, D):
        D_ = 0 if not self.INMODE2 else D
        if self.INMODE3:
            if self.PREADDSEL == 'A':
                return D_ - A
            else:
                return D_ - B
        else:
            if self.PREADDSEL == 'A':
                return D_ + A
            else:
                return D_ + B
    
    def multiplier(self, A, B, PREADD):
        MA = A if self.AMULTSEL == 'A' else PREADD
        MB = B if self.BMULTSEL == 'B' else PREADD
        return MA * MB

    def alu(self, C, M):
        match self.OPMODE8_7:
            case 0:
                W_ = sympy.Integer(0)
            case 3:
                W_ = C
            case _:
                raise ValueError(f'Invalid OPMODE8_7: {self.OPMODE8_7}')
        match self.OPMODE6_4:
            case 0:
                Z_ = sympy.Integer(0)
            case 3:
                Z_ = C
            case _:
                raise ValueError(f'Invalid OPMODE6_4: {self.OPMODE6_4}')
        match self.OPMODE3_2:
            case 0:
                Y_ = sympy.Integer(0)
            case 1:
                Y_ = M
            case 3:
                Y_ = C
            case _:
                raise ValueError(f'Invalid OPMODE3_2: {self.OPMODE3_2}')
        match self.OPMODE1_0:
            case 0:
                X_ = sympy.Integer(0)
            case 1:
                X_ = M
            case _:
                raise ValueError(f'Invalid OPMODE1_0: {self.OPMODE1_0}')

        W_add_X_add_Y = W_ + X_ if self.OPMODE3_2 == 1 else W_ + X_ + Y_  

        match self.ALUMODE:
            case 0:
                return Z_ + W_add_X_add_Y
            case 1:
                return Z_ - W_add_X_add_Y
            case 2:
                return -Z_ + W_add_X_add_Y - sympy.Integer(1)
            case 3:
                return -Z_ - W_add_X_add_Y - sympy.Integer(1)
            case _:
                raise ValueError(f'Invalid ALUMODE: {self.ALUMODE}')

    def exec(self, A, B, C, D):
        preadd = self.preadder(A, B, D)
        M = self.multiplier(A, B, preadd)
        return self.alu(C, M)

    def serialize(self) -> str:
        amult = 'A' if self.AMULTSEL == 'A' else 'D'
        bmult = 'B' if self.BMULTSEL == 'B' else 'D'
        return f"{int(self.INMODE2)}{int(self.INMODE3)}{self.PREADDSEL[0]}{amult}{bmult}{self.OPMODE8_7}{self.OPMODE6_4}{self.OPMODE3_2}{self.OPMODE1_0}{self.ALUMODE}"

    @classmethod
    def deserialize(cls, s: str) -> 'DSP48Configuration':
        if len(s) != 10:
            raise ValueError(f"Expected 10-character string, got {len(s)}")
        return cls(
            INMODE2=bool(int(s[0])),
            INMODE3=bool(int(s[1])),
            PREADDSEL=s[2],
            AMULTSEL='A' if s[3] == 'A' else 'AD',
            BMULTSEL='B' if s[4] == 'B' else 'AD',
            OPMODE8_7=int(s[5]),
            OPMODE6_4=int(s[6]),
            OPMODE3_2=int(s[7]),
            OPMODE1_0=int(s[8]),
            ALUMODE=int(s[9])
        )


def expr_from_sympy(A, B, C, D, sym_expr):
    """Convert a sympy expression to a SkyEgg expression over inputs A/B/C/D."""
    if isinstance(sym_expr, sympy.Symbol):
        name = sym_expr.name
        if name == 'A': return A
        if name == 'B': return B
        if name == 'C': return C
        if name == 'D': return D
        raise ValueError(f"Unknown symbol {name}")

    if isinstance(sym_expr, sympy.Add):
        args = [expr_from_sympy(A, B, C, D, a) for a in sym_expr.args]
        return reduce(lambda x, y: x + y, args)

    if isinstance(sym_expr, sympy.Mul):
        args = [expr_from_sympy(A, B, C, D, a) for a in sym_expr.args]
        return reduce(lambda x, y: x * y, args)

    if isinstance(sym_expr, sympy.Pow):
        base = expr_from_sympy(A, B, C, D, sym_expr.base)
        if sym_expr.exp == 2:
            return base * base
        raise ValueError("Only power of 2 is supported")

    if sym_expr.is_Number:
        return int_lit(int(sym_expr), IntType(16, True))

    raise ValueError(f"Unsupported expression type: {type(sym_expr)}")


def _dsp48_lib_gen(libm: LibManager, resources_dir: str, catch_errors: bool = False):
    """Generate DSP48 library patterns."""

    csv_path = os.path.join(os.path.dirname(__file__), '..', resources_dir, 'dsp_timing.csv')
    dsp_timing_data: Dict[tuple[bool, int], List[SchedAttr]] = {}
    
    try:
        with open(csv_path, 'r') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                has_preadder = row['has_preadder'].lower() == 'true'
                
                tiers = row['tiers']
                if libm.conservative_mode and tiers != "2_3_4_5_6":
                    continue
                if tiers:
                    if tiers == '0':
                        tier_list = ['0']
                        latency = 0
                    else:
                        tier_list = tiers.split('_')
                        latency = len(tier_list)
                else:
                    latency = 0
                
                if latency == 0:
                    direct_delays = []
                    for col in ['direct_path_A_to_P_delay_ns', 'direct_path_B_to_P_delay_ns', 'direct_path_C_to_P_delay_ns', 'direct_path_D_to_P_delay_ns']:
                        if col in row and row[col].strip():
                            delay = float(row[col])
                        else:
                            delay = 0.0
                        direct_delays.append(delay)
                    incoming_delays = direct_delays
                    outgoing_delay = 0.0
                else:
                    input_delays = []
                    for col in ['input_timing_A_delay_ns', 'input_timing_B_delay_ns', 'input_timing_C_delay_ns', 'input_timing_D_delay_ns']:
                        if col in row and row[col].strip():
                            delay = float(row[col])
                        else:
                            delay = 0.0
                        input_delays.append(delay)
                    incoming_delays = input_delays
                    outgoing_delay = float(row['output_timing_delay_ns']) if row.get('output_timing_delay_ns') and row['output_timing_delay_ns'].strip() else 0.0
                
                min_cycle_delay = float(row['min_cycle_timing_delay_ns']) if row.get('min_cycle_timing_delay_ns') else 0.0
                
                if tiers == '0' and has_preadder:
                    sched_attr_name = 'preadder_tier_0'
                elif tiers == '0' and not has_preadder:
                    sched_attr_name = 'no_preadder_tier_0'
                else:
                    prefix = 'preadder' if has_preadder else 'no_preadder'
                    sched_attr_name = prefix + '_tier_' + tiers
                
                sched_attr = SchedAttr(
                    name=sched_attr_name,
                    resources={"DSP48E2": 1},
                    latency=latency,
                    minimum_cycle=min_cycle_delay,
                    incoming_delay=incoming_delays,
                    outgoing_delay=outgoing_delay
                )
                
                key = (has_preadder, latency)
                if key not in dsp_timing_data:
                    dsp_timing_data[key] = []
                dsp_timing_data[key].append(sched_attr)
    except FileNotFoundError:
        print(f"Warning: DSP48 CSV file not found at {csv_path}. Using default timing values.")
        return
    
    def contain_mul(sym_expr) -> bool:
        return _contain_mul(sym_expr)

    def _contain_mul(sym_expr) -> bool:
        """Recursively check if a sympy expression contains multiplication between variables."""
        if isinstance(sym_expr, sympy.Mul):
            non_const_args = [arg for arg in sym_expr.args if not arg.is_Number]
            if len(non_const_args) >= 2:
                return True
            return any(_contain_mul(arg) for arg in sym_expr.args)
        elif isinstance(sym_expr, sympy.Add):
            return any(_contain_mul(arg) for arg in sym_expr.args)
        elif isinstance(sym_expr, sympy.Pow):
            return (sym_expr.exp > 1 and not sym_expr.base.is_Number) or _contain_mul(sym_expr.base)
        else:
            return False

    def contain_symbol(sym_expr, target_symbol) -> bool:
        """Recursively check if a sympy expression contains a specific symbol."""
        if isinstance(sym_expr, sympy.Symbol):
            return sym_expr == target_symbol
        elif isinstance(sym_expr, (sympy.Add, sympy.Mul)):
            return any(contain_symbol(arg, target_symbol) for arg in sym_expr.args)
        elif isinstance(sym_expr, sympy.Pow):
            return contain_symbol(sym_expr.base, target_symbol) or contain_symbol(sym_expr.exp, target_symbol)
        else:
            return False

    params = [
        [False, True],
        [False, True],
        ['A', ],
        ['A', 'AD'],
        ['B', 'AD'],
        [0, 3],
        range(7),
        [0, 1, 2, 3],
        [0, 1, 2, 3],
        [0, 1, 2, 3]
    ]

    registered_ccodes: set[str] = set()
    for config in itertools.product(*params):
        dsp48 = DSP48Configuration(
            INMODE2=config[0],
            INMODE3=config[1],
            PREADDSEL=config[2],
            AMULTSEL=config[3],
            BMULTSEL=config[4],
            OPMODE8_7=config[5],
            OPMODE6_4=config[6],
            OPMODE3_2=config[7],
            OPMODE1_0=config[8],
            ALUMODE=config[9]
        )
        if dsp48.is_valid_simple():
            testdsp48 = Program()
            a_ = sympy.Symbol('A')
            b_ = sympy.Symbol('B')
            c_ = sympy.Symbol('C')
            d_ = sympy.Symbol('D')
            p_ = dsp48.exec(a_, b_, c_, d_)
            if isinstance(p_, sympy.Integer) or isinstance(p_, sympy.Symbol):
                continue
            if not contain_mul(p_):
                continue
            
            a_used = contain_symbol(p_, a_)
            b_used = contain_symbol(p_, b_)
            c_used = contain_symbol(p_, c_)
            d_used = contain_symbol(p_, d_)
            
            a = testdsp48.arg(dtype=IntType(16, True)) if a_used else None
            b = testdsp48.arg(dtype=IntType(16, True)) if b_used else None
            c = testdsp48.arg(dtype=IntType(16, True)) if c_used else None
            d = testdsp48.arg(dtype=IntType(16, True)) if d_used else None
            
            p = expr_from_sympy(a, b, c, d, p_)
            result = testdsp48.register(p)
            testdsp48.set_output([result])
            lib_has_preadder = dsp48.uses_ad_path
            if dsp48.uses_d_input and not d_used:
                continue
            
            timing_attrs = []
            for (csv_has_preadder, latency), sched_attrs in dsp_timing_data.items():
                if csv_has_preadder == lib_has_preadder:
                    for sched_attr in sched_attrs:
                        if sched_attr.incoming_delay and len(sched_attr.incoming_delay) == 4:
                            adapted_incoming_delays = []
                            port_used = [a_used, b_used, c_used, d_used]
                            for i, used in enumerate(port_used):
                                if used:
                                    adapted_incoming_delays.append(sched_attr.incoming_delay[i])
                        else:
                            print(f"Warning: Expected 4-port timing data but got {len(sched_attr.incoming_delay) if sched_attr.incoming_delay else 0} ports for DSP configuration {sched_attr.name}.")

                        adapted_attr = SchedAttr(
                            name=sched_attr.name,
                            resources=sched_attr.resources,
                            latency=sched_attr.latency,
                            minimum_cycle=sched_attr.minimum_cycle,
                            incoming_delay=adapted_incoming_delays,
                            outgoing_delay=sched_attr.outgoing_delay
                        )
                        timing_attrs.append(adapted_attr)
            
            ccode = sympy.ccode(p_).replace(' ', '')
            if not timing_attrs:
                msg = f'No valid timing_attrs found for {ccode}'
                if catch_errors:
                    print(f"Warning: {msg} (skipping)")
                    continue
                raise ValueError(msg)

            if ccode not in registered_ccodes:
                libname = 'DSP48_' + dsp48.serialize() + '_' + ccode
                dsp48lib = Lib(
                    name=libname,
                    pattern=testdsp48,
                    sched_attr=timing_attrs,
                )
                libm.register(dsp48lib)
                registered_ccodes.add(ccode)


def DSP48_lib_gen_xilinx(libm: LibManager):
    """DSP48 library patterns from Xilinx timing (skyegg-profile/xilinx/out/dsp_timing.csv)."""
    _dsp48_lib_gen(libm, 'skyegg-profile/xilinx/out')


def TennmMac_lib_gen_altera(libm: LibManager):
    """Altera DSP patterns from tennn_mac timing (skyegg-profile/altera/out/dsp_timing.csv)."""
    csv_path = os.path.join(os.path.dirname(__file__), '..', 'skyegg-profile/altera/out', 'dsp_timing.csv')
    dsp_timing_data: Dict[tuple[bool, int], List[SchedAttr]] = {}
    try:
        with open(csv_path) as csvfile:
            for row in csv.DictReader(csvfile):
                has_preadder = row['has_preadder'].lower() == 'true'
                tiers = row['tiers']
                latency = 0 if tiers == '0' else len(tiers.split('_'))
                if libm.conservative_mode and tiers != "1_2_3":
                    continue

                if latency == 0:
                    direct_delays = []
                    for col in ['direct_path_A_to_P_delay_ns', 'direct_path_B_to_P_delay_ns',
                                'direct_path_C_to_P_delay_ns', 'direct_path_D_to_P_delay_ns']:
                        direct_delays.append(float(row[col]) if row[col].strip() else 0.0)
                    incoming = direct_delays
                    outgoing = 0.0
                else:
                    input_delays = []
                    for col in ['input_timing_A_delay_ns', 'input_timing_B_delay_ns',
                                'input_timing_C_delay_ns', 'input_timing_D_delay_ns']:
                        input_delays.append(float(row[col]) if row[col].strip() else 0.0)
                    incoming = input_delays
                    outgoing = float(row['output_timing_delay_ns']) if row['output_timing_delay_ns'].strip() else 0.0

                min_cycle = float(row['min_cycle_timing_delay_ns']) if row['min_cycle_timing_delay_ns'] else 0.0
                prefix = 'preadder' if has_preadder else 'no_preadder'
                name = f'{prefix}_tier_{tiers}' if tiers != '0' else f'{prefix}_tier_0'
                attr = SchedAttr(name=name, resources={"DSP": 1}, latency=latency,
                                 minimum_cycle=min_cycle, incoming_delay=incoming, outgoing_delay=outgoing)
                dsp_timing_data.setdefault((has_preadder, latency), []).append(attr)
    except FileNotFoundError:
        print(f"Warning: Altera DSP CSV file not found at {csv_path}. Using default timing values.")
        return

    a_, b_, c_, d_ = (sympy.Symbol(p) for p in 'ABCD')
    patterns = [
        ("TennmMac_m18x18_full_nopreadder_AxB",      False, a_ * b_,         ["A", "B"], 0.5),
        ("TennmMac_m18x18_sumof2_nopreadder_AxBpCxD", False, a_ * b_ + c_ * d_, ["A", "B", "C", "D"], 1.0),
        ("TennmMac_m18x18_full_preadder_ApDxB",       True,  (a_ + d_) * b_,  ["A", "B", "D"], 0.5),
    ]
    for libname, pat_preadder, p_, port_names, dsp_blocks in patterns:
        prog = Program()
        used = {name: name in port_names for name in "ABCD"}
        a = prog.arg(dtype=IntType(16, True)) if used["A"] else None
        b = prog.arg(dtype=IntType(16, True)) if used["B"] else None
        c = prog.arg(dtype=IntType(16, True)) if used["C"] else None
        d = prog.arg(dtype=IntType(16, True)) if used["D"] else None
        result = prog.register(expr_from_sympy(a, b, c, d, p_))
        prog.set_output([result])

        timing_attrs = []
        for (csv_preadder, _), sched_attrs in dsp_timing_data.items():
            if csv_preadder != pat_preadder:
                continue
            for sched_attr in sched_attrs:
                adapted = [sched_attr.incoming_delay[i] for i, name in enumerate("ABCD") if used[name]]
                timing_attrs.append(SchedAttr(
                    name=sched_attr.name, resources={"DSP": dsp_blocks},
                    latency=sched_attr.latency, minimum_cycle=sched_attr.minimum_cycle,
                    incoming_delay=adapted, outgoing_delay=sched_attr.outgoing_delay,
                ))
        if not timing_attrs:
            print(f"Warning: no altera timing data for {libname} (preadder={pat_preadder}); skipping")
            continue
        libm.register(Lib(name=libname, pattern=prog, sched_attr=timing_attrs))


def _floating_point_lib_gen(libm: LibManager, resources_dir: str, fp_precisions: List[tuple]):
    csv_path = os.path.join(os.path.dirname(__file__), '..', resources_dir, 'fp_timing.csv')
    timing_data: Dict[tuple[str, int, int, str, str], SchedAttr] = {}

    try:
        with open(csv_path, 'r') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                key = (row['instruction'], int(row['bitwidth']), int(row['latency']), row['dsp_usage'], row['bram_usage'])
                latency = int(row['latency'])

                if latency == 0:
                    incoming_delays = []
                    if row['direct_path_A_to_P_delay_ns'].strip():
                        incoming_delays.append(float(row['direct_path_A_to_P_delay_ns']))
                    if row['direct_path_B_to_P_delay_ns'].strip():
                        incoming_delays.append(float(row['direct_path_B_to_P_delay_ns']))
                    outgoing_delay = 0.0
                else:
                    incoming_delays = []
                    if row['input_timing_A_delay_ns'].strip():
                        incoming_delays.append(float(row['input_timing_A_delay_ns']))
                    if row['input_timing_B_delay_ns'].strip():
                        incoming_delays.append(float(row['input_timing_B_delay_ns']))
                    if row.get('input_timing_C_delay_ns', '').strip():
                        incoming_delays.append(float(row['input_timing_C_delay_ns']))

                    if not incoming_delays:
                        incoming_delays = [0.0]
                    outgoing_delay = float(row['output_timing_P_delay_ns']) if row['output_timing_P_delay_ns'].strip() else 0.0

                min_cycle_delay = float(row['min_cycle_timing_delay_ns']) if row['min_cycle_timing_delay_ns'] else 0.0

                timing_data[key] = SchedAttr(
                    name='lat' + str(latency) + '_' + row['dsp_usage'].replace('_', '-') + '_' + row['bram_usage'].replace('_', '-'),
                    resources={"FloatingPointUnit": 1},
                    latency=latency,
                    minimum_cycle=min_cycle_delay,
                    incoming_delay=incoming_delays,
                    outgoing_delay=outgoing_delay
                )
    except FileNotFoundError:
        print(f"Warning: CSV file not found at {csv_path}. Using default timing values.")
        timing_data = {}
    
    def get_available_latencies(instruction: str, bitwidth: int) -> List[int]:
        """Get all available latencies for a given instruction and bitwidth."""
        available_latencies = sorted({
            key[2]
            for key in timing_data.keys()
            if key[0] == instruction and key[1] == bitwidth
        })
        return available_latencies

    def get_all_timing_attrs(instruction: str, bitwidth: int, latency: int) -> List[SchedAttr]:
        """Get all timing attributes for different DSP/BRAM configurations for specific instruction, bitwidth, and latency."""
        attrs = []
        for key, attr in timing_data.items():
            if key[0] == instruction and key[1] == bitwidth and key[2] == latency:
                attrs.append(attr)
        if not attrs:
            raise ValueError(f'Failed to get timing attrs for {instruction}, @ {bitwidth}b, latency {latency}')
        return attrs

    def get_conservative_timing_attr(instruction: str, bitwidth: int) -> SchedAttr:
        feasible_attrs = []
        for key, attr in timing_data.items():
            if key[0] == instruction and key[1] == bitwidth and sched_attr_meets_target(libm.target_clk_period, attr, libm.platform):
                feasible_attrs.append(attr)

        if not feasible_attrs:
            raise ValueError(
                f'No feasible conservative FP implementation for {instruction}, @ {bitwidth}b, '
                f'clock {libm.target_clk_period}ns'
            )

        min_cycle = min(attr.minimum_cycle for attr in feasible_attrs)
        best_cycle_attrs = [
            attr
            for attr in feasible_attrs
            if abs(attr.minimum_cycle - min_cycle) <= FP_MIN_CYCLE_EPSILON
        ]

        return max(
            best_cycle_attrs,
            key=lambda attr: (
                attr.latency,
                attr.name,
            ),
        )
    
    for precision, precision_name, bitwidth in fp_precisions:
        fp_dtype = FloatType(precision)
        
        unary_ops = [
            ("exp", lambda x: Exp(x), "exponential"),
            ("log", lambda x: Log(x), "logarithm"), 
            ("sqrt", lambda x: Sqrt(x), "square_root"),
            ("inv", lambda x, dt=fp_dtype: Div(float_lit(1.0, dt), x), "reciprocal"),
            ("rsqrt", lambda x, dt=fp_dtype: Div(float_lit(1.0, dt), Sqrt(x)), "rec_square_root")
        ]
        
        for op_name, op_func, csv_instruction in unary_ops:
            available_latencies = get_available_latencies(csv_instruction, bitwidth)
            if available_latencies:
                try:
                    fp_prog = Program()
                    x = fp_prog.arg(dtype=fp_dtype)
                    result_expr = op_func(x)
                    result = fp_prog.register(result_expr)
                    fp_prog.set_output([result])

                    if libm.conservative_mode:
                        sched_attrs = [get_conservative_timing_attr(csv_instruction, bitwidth)]
                    else:
                        sched_attrs = []
                        for latency in available_latencies:
                            sched_attrs.extend(get_all_timing_attrs(csv_instruction, bitwidth, latency))

                    fp_lib = Lib(
                        name=f'FP_{precision_name}_{op_name}',
                        pattern=fp_prog,
                        sched_attr=sched_attrs
                    )
                    libm.register(fp_lib)
                except Exception as e:
                    dbg_print(DebugMode.COMMON, f"Skipped {precision_name}_{op_name}: {e}")
        
        binary_ops = [
            ("add", lambda x, y: Add(x, y), "add_subtract"),
            ("sub", lambda x, y: Sub(x, y), "add_subtract"), 
            ("mul", lambda x, y: Mul(x, y), "multiply"),
            ("div", lambda x, y: Div(x, y), "divide")
        ]
        
        for op_name, op_func, csv_instruction in binary_ops:
            available_latencies = get_available_latencies(csv_instruction, bitwidth)
            if available_latencies:
                try:
                    fp_prog = Program()
                    x = fp_prog.arg(dtype=fp_dtype)
                    y = fp_prog.arg(dtype=fp_dtype)
                    result_expr = op_func(x, y)
                    result = fp_prog.register(result_expr)
                    fp_prog.set_output([result])

                    if libm.conservative_mode:
                        sched_attrs = [get_conservative_timing_attr(csv_instruction, bitwidth)]
                    else:
                        sched_attrs = []
                        for latency in available_latencies:
                            sched_attrs.extend(get_all_timing_attrs(csv_instruction, bitwidth, latency))

                    fp_lib = Lib(
                        name=f'FP_{precision_name}_{op_name}',
                        pattern=fp_prog,
                        sched_attr=sched_attrs
                    )
                    libm.register(fp_lib)
                except Exception as e:
                    dbg_print(DebugMode.COMMON, f"Skipped {precision_name}_{op_name}: {e}")

        ternary_ops = [
            ("fma", lambda x, y, z: Add(Mul(x, y), z), "multiply_add"),
        ]

        for op_name, op_func, csv_instruction in ternary_ops:
            available_latencies = get_available_latencies(csv_instruction, bitwidth)
            if available_latencies:
                try:
                    fp_prog = Program()
                    x = fp_prog.arg(dtype=fp_dtype)
                    y = fp_prog.arg(dtype=fp_dtype)
                    z = fp_prog.arg(dtype=fp_dtype)
                    result_expr = op_func(x, y, z)
                    result = fp_prog.register(result_expr)
                    fp_prog.set_output([result])

                    if libm.conservative_mode:
                        sched_attrs = [get_conservative_timing_attr(csv_instruction, bitwidth)]
                    else:
                        sched_attrs = []
                        for latency in available_latencies:
                            sched_attrs.extend(get_all_timing_attrs(csv_instruction, bitwidth, latency))

                    fp_lib = Lib(
                        name=f'FP_{precision_name}_{op_name}',
                        pattern=fp_prog,
                        sched_attr=sched_attrs
                    )
                    libm.register(fp_lib)
                except Exception as e:
                    dbg_print(DebugMode.COMMON, f"Skipped {precision_name}_{op_name}: {e}")


FP_PRECISIONS_ALL = [
    (FloatType.Precision.HALF, "f16", 16),
    (FloatType.Precision.SINGLE, "f32", 32),
    (FloatType.Precision.DOUBLE, "f64", 64),
]

FP_PRECISIONS_F32 = [
    (FloatType.Precision.SINGLE, "f32", 32),
]


def floating_point_lib_gen_xilinx(libm: LibManager):
    """Floating-point library patterns from Xilinx timing (skyegg-profile/xilinx/out/fp_timing.csv)."""
    _floating_point_lib_gen(libm, 'skyegg-profile/xilinx/out', FP_PRECISIONS_ALL)


def floating_point_lib_gen_altera(libm: LibManager):
    """Floating-point library patterns from Altera timing (skyegg-profile/altera/out/fp_timing.csv)."""
    _floating_point_lib_gen(libm, 'skyegg-profile/altera/out', FP_PRECISIONS_F32)


def _lut_lib_gen(libm: LibManager, resources_dir: str):
    """Generate LUT-based library patterns from timing data."""
    csv_path = os.path.join(os.path.dirname(__file__), '..', resources_dir, 'lut_timing.csv')
    lut_timing_data: Dict[tuple[str, str], SchedAttr] = {}
    
    try:
        with open(csv_path, 'r') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                operation = row['operation']
                widths = row['widths']
                
                incoming_delays = []
                if row['A_to_P_max_delay_ns']:
                    incoming_delays.append(float(row['A_to_P_max_delay_ns']))
                if row['B_to_P_max_delay_ns']:
                    incoming_delays.append(float(row['B_to_P_max_delay_ns']))
                
                key = (operation, widths)
                lut_timing_data[key] = SchedAttr(
                    name=f'lut_{operation}_{widths}',
                    resources={"LUT": 1},
                    latency=0,
                    minimum_cycle=0.0,
                    incoming_delay=incoming_delays,
                    outgoing_delay=0.0
                )
    except FileNotFoundError:
        print(f"Warning: LUT timing CSV file not found at {csv_path}. Using default timing values.")
        return
    
    operation_map = {
        'add': (Add, True),
        'sub': (Sub, True),
        'mul': (Mul, True),
        'div': (Div, True),
        'rem': (Rem, True),
        'and': (And, True),
        'or': (Or, True),
        'xor': (Xor, True),
        'dshl': (DShl, True),
        'dshr': (DShr, True),
        'neg': (Neg, False),
        'lt': (Lt, True),
        'le': (Le, True),
        'gt': (Gt, True),
        'ge': (Ge, True),
        'eq': (Eq, True),
        'neq': (Neq, True),
    }
    
    for (operation, widths), sched_attr in lut_timing_data.items():
        if operation in operation_map:
            op_constructor, is_binary = operation_map[operation]
            
            width = int(widths.split('_')[0])
            try:
                lut_prog = Program()
                
                if is_binary:
                    arg_a = lut_prog.arg(dtype=IntType(width, True))
                    arg_b = lut_prog.arg(dtype=IntType(width, True))
                    result_expr = op_constructor(arg_a, arg_b)
                else:
                    arg_a = lut_prog.arg(dtype=IntType(width, True))
                    result_expr = op_constructor(arg_a)
                
                result = lut_prog.register(result_expr)
                lut_prog.set_output([result])
                
                lut_lib = Lib(
                    name=f'LUT_{operation}_{widths}',
                    pattern=lut_prog,
                    sched_attr=[sched_attr]
                )
                libm.register(lut_lib)
                
            except Exception as e:
                dbg_print(DebugMode.COMMON, f"Skipped LUT {operation}_{widths}: {e}")
        else:
            dbg_print(DebugMode.COMMON, f"Warning: Unknown LUT operation '{operation}' - skipping")


def lut_lib_gen_xilinx(libm: LibManager):
    """LUT library patterns from Xilinx timing (skyegg-profile/xilinx/out/lut_timing.csv)."""
    _lut_lib_gen(libm, 'skyegg-profile/xilinx/out')


def lut_lib_gen_altera(libm: LibManager):
    """LUT library patterns from Altera timing (skyegg-profile/altera/out/lut_timing.csv)."""
    _lut_lib_gen(libm, 'skyegg-profile/altera/out')


def extu_lib_gen_xilinx(libm: LibManager):
    """Generate ExtU (Extend Unsigned) library patterns with no input or output delay."""
    try:
        extu_prog = Program()
        
        input_arg = extu_prog.arg(dtype=IntType(1, True))
        
        result_expr = ExtU(input_arg, bitwidth=16)
        
        result = extu_prog.register(result_expr)
        extu_prog.set_output([result])
        
        sched_attr = SchedAttr(
            name='extu_1_16',
            resources={},
            latency=0,
            minimum_cycle=0.0,
            incoming_delay=[0.15],
            outgoing_delay=0.0
        )
        
        extu_lib = Lib(
            name='ExtU_1_16',
            pattern=extu_prog,
            sched_attr=[sched_attr]
        )
        
        libm.register(extu_lib)
        
    except Exception as e:
        dbg_print(DebugMode.COMMON, f"Skipped ExtU 1_to_16: {e}")


def extu_lib_gen_altera(libm: LibManager):
    """ExtU is pure fabric (no platform-specific timing) — reuse the Xilinx definition."""
    extu_lib_gen_xilinx(libm)


def _div_int_lib_gen(libm: LibManager, resources_dir: str):
    """Generate integer division library patterns from timing data."""
    csv_path = os.path.join(os.path.dirname(__file__), '..', resources_dir, 'div_int.csv')
    div_timing_data: List[SchedAttr] = []
    
    try:
        with open(csv_path, 'r') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                latency = int(row['latency'])
                config_name = row['config_name']
                
                def parse_float(value_str):
                    return float(value_str) if value_str.strip() else 0.0
                
                incoming_delays = []
                if row['input_timing_A_delay_ns'].strip():
                    incoming_delays.append(parse_float(row['input_timing_A_delay_ns']))
                if row['input_timing_B_delay_ns'].strip():
                    incoming_delays.append(parse_float(row['input_timing_B_delay_ns']))
                
                if latency == 0:
                    incoming_delays = []
                    if row['direct_path_A_to_P_delay_ns'].strip():
                        incoming_delays.append(parse_float(row['direct_path_A_to_P_delay_ns']))
                    if row['direct_path_B_to_P_delay_ns'].strip():
                        incoming_delays.append(parse_float(row['direct_path_B_to_P_delay_ns']))
                
                if not incoming_delays:
                    incoming_delays = [0.0]
                
                outgoing_delay = parse_float(row['output_timing_delay_ns']) if latency > 0 else 0.0
                min_cycle_delay = parse_float(row['min_cycle_timing_delay_ns'])
                
                div_timing_data.append(SchedAttr(
                    name=config_name,
                    resources={"DivisionUnit": 1},
                    latency=latency,
                    minimum_cycle=min_cycle_delay,
                    incoming_delay=incoming_delays,
                    outgoing_delay=outgoing_delay
                ))
    except FileNotFoundError:
        print(f"Error: Integer division CSV file not found at {csv_path}. Using default timing values.")
        return
    
    bitwidth = 16
    int_dtype = IntType(bitwidth, True)
    
    try:
        div_prog = Program()
        
        dividend = div_prog.arg(dtype=int_dtype)
        divisor = div_prog.arg(dtype=int_dtype)
        
        result_expr = Div(dividend, divisor)
        
        result = div_prog.register(result_expr)
        div_prog.set_output([result])
        
        if libm.conservative_mode:
            feasible_attrs = [
                attr
                for attr in div_timing_data
                if sched_attr_meets_target(libm.target_clk_period, attr, libm.platform)
            ]
            if not feasible_attrs:
                raise ValueError(
                    f'No feasible conservative integer division implementation, '
                    f'clock {libm.target_clk_period}ns'
                )

            min_cycle = min(attr.minimum_cycle for attr in feasible_attrs)
            best_cycle_attrs = [
                attr
                for attr in feasible_attrs
                if abs(attr.minimum_cycle - min_cycle) <= FP_MIN_CYCLE_EPSILON
            ]
            sched_attrs = [max(
                best_cycle_attrs,
                key=lambda attr: (
                    attr.latency,
                    attr.name,
                ),
            )]
        else:
            sched_attrs = list(div_timing_data)
        
        div_lib = Lib(
            name=f'Div_IP_{bitwidth}',
            pattern=div_prog,
            sched_attr=sched_attrs
        )
        
        libm.register(div_lib)
        
    except Exception as e:
        dbg_print(DebugMode.COMMON, f"Skipped integer division {bitwidth}bit_signed: {e}")


def div_int_lib_gen_xilinx(libm: LibManager):
    """Integer division library patterns from Xilinx timing (skyegg-profile/xilinx/out/div_int.csv)."""
    _div_int_lib_gen(libm, 'skyegg-profile/xilinx/out')


def div_int_lib_gen_altera(libm: LibManager):
    """Integer division library patterns from Altera timing (skyegg-profile/altera/out/div_int.csv)."""
    _div_int_lib_gen(libm, 'skyegg-profile/altera/out')


def auxfloat_lib_gen_xilinx(libm: LibManager):
    """Generate ExtU (Extend Unsigned) library patterns with no input or output delay."""
    try:
        fp_precisions = [
            (FloatType.Precision.HALF, "f16", 16),
            (FloatType.Precision.SINGLE, "f32", 32),
            (FloatType.Precision.DOUBLE, "f64", 64)
        ]

        for (precision, _, bitwidth) in fp_precisions:
            negf_prog = Program()

            input_arg = negf_prog.arg(dtype=FloatType(precision))
            
            result_expr = Neg(input_arg)
            
            result = negf_prog.register(result_expr)
            negf_prog.set_output([result])
            
            sched_attr = SchedAttr(
                name=f'fpaux_negf_{bitwidth}',
                resources={},
                latency=0,
                minimum_cycle=0.0,
                incoming_delay=[0.1],
                outgoing_delay=0.0
            )
        
            negf_lib = Lib(
                name=f'FPAUX_Neg_{bitwidth}',
                pattern=negf_prog,
                sched_attr=[sched_attr]
            )
            
            libm.register(negf_lib)

        for (precision, _, bitwidth) in fp_precisions:
            gt_prog = Program()

            a = gt_prog.arg(dtype=FloatType(precision))
            b = gt_prog.arg(dtype=FloatType(precision))
            
            gt_expr = Gt(a, b)
            
            result = gt_prog.register(gt_expr)
            gt_prog.set_output([result])
            
            sched_attr = SchedAttr(
                name=f'fpaux_gt_{bitwidth}',
                resources={},
                latency=0,
                minimum_cycle=0.0,
                incoming_delay=[0.1, 0.1],
                outgoing_delay=0.0
            )
        
            gt_lib = Lib(
                name=f'FPAUX_Gt_{bitwidth}',
                pattern=gt_prog,
                sched_attr=[sched_attr]
            )
            
            libm.register(gt_lib)

    except Exception as e:
        dbg_print(DebugMode.COMMON, f"Skipped op: {e}")


def auxfloat_lib_gen_altera(libm: LibManager):
    """Auxiliary float ops (negf, gt) are pure fabric — reuse the Xilinx definition."""
    auxfloat_lib_gen_xilinx(libm)


def register_all_library(libm: LibManager):
    """Register all timing libraries for the selected platform."""
    if libm.platform == "xilinx":
        return register_all_xilinx(libm)
    elif libm.platform == "altera":
        return register_all_altera(libm)
    raise ValueError(f"Unknown platform: {libm.platform}")


def register_all_xilinx(libm: LibManager):
    DSP48_lib_gen_xilinx(libm)
    floating_point_lib_gen_xilinx(libm)
    lut_lib_gen_xilinx(libm)
    extu_lib_gen_xilinx(libm)
    div_int_lib_gen_xilinx(libm)
    auxfloat_lib_gen_xilinx(libm)


def register_all_altera(libm: LibManager):
    TennmMac_lib_gen_altera(libm)
    floating_point_lib_gen_altera(libm)
    lut_lib_gen_altera(libm)
    extu_lib_gen_altera(libm)
    div_int_lib_gen_altera(libm)
    auxfloat_lib_gen_altera(libm)


if __name__ == "__main__":
    libm = LibManager(target_clk_period=2.5)
    floating_point_lib_gen_xilinx(libm)
    


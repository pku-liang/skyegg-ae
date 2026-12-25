from __future__ import annotations
from typing import Optional
from dataclasses import dataclass
from enum import Enum, auto


@dataclass(frozen=True)
class DataType:
    """The type of the data."""

@dataclass(frozen=True)
class IntType(DataType):
    """Integer type with configurable width and signedness."""
    width: int
    signed: bool = False
    
    def __post_init__(self):
        if self.width <= 0:
            raise ValueError(f"Integer width must be positive, got {self.width}")
    
    def __str__(self) -> str:
        prefix = "i" if self.signed else "u"
        return f"{prefix}{self.width}"


@dataclass(frozen=True)
class FloatType(DataType):
    """Floating point type with standard precisions."""
    class Precision(Enum):
        HALF = auto()
        SINGLE = auto()
        DOUBLE = auto()
    
    precision: Precision
    
    def __str__(self) -> str:
        if self.precision == FloatType.Precision.HALF:
            return "f16"
        elif self.precision == FloatType.Precision.SINGLE:
            return "f32"
        elif self.precision == FloatType.Precision.DOUBLE:
            return "f64"
        else:
            return f"float<{self.precision}>"


class QuantizationMode(Enum):
    """Quantization mode: This dictates the behavior when greater precision is generated than can be defined by smallest fractional bit in the variable used to store the result."""
    AP_RND = auto()
    AP_RND_ZERO = auto()
    AP_RND_MIN_INF = auto()
    AP_RND_INF = auto()
    AP_RND_CONV = auto()
    AP_TRN = auto()
    AP_TRN_ZERO = auto()

class OverflowMode(Enum):
    """Overflow mode: This dictates the behavior when the result of an operation exceeds the maximum (or minimum in the case of negative numbers) possible value that can be stored in the variable used to store the result."""
    AP_SAT = auto()
    AP_SAT_ZERO = auto()
    AP_SAT_SYM = auto()
    AP_WRAP = auto()
    AP_WRAP_SM = auto()


@dataclass(frozen=True)
class APFixedType(DataType):
    """Arbitrary Precision Fixed-Point type."""
    width: int
    int_width: int
    signed: bool = False
    quant_mode: QuantizationMode = QuantizationMode.AP_TRN
    overflow_mode: OverflowMode = OverflowMode.AP_WRAP
    
    def __post_init__(self):
        if self.width <= 0:
            raise ValueError(f"Width must be positive, got {self.width}")
        if self.int_width < 0:
            raise ValueError(f"Integer width cannot be negative, got {self.int_width}")
        if self.int_width > self.width:
            raise ValueError(f"Integer width ({self.int_width}) cannot exceed total width ({self.width})")
    
    @property
    def frac_width(self) -> int:
        """Number of bits used for the fractional part."""
        return self.width - self.int_width
    
    def __str__(self) -> str:
        prefix = "ap_" + ("s" if self.signed else "u")
        return f"{prefix}fixed<{self.width},{self.int_width}>"


